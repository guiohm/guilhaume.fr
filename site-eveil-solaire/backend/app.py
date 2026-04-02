from flask import Flask, request, jsonify
from flask_cors import CORS
from html import escape
from itsdangerous import BadSignature, URLSafeSerializer
from collections import defaultdict, deque
from mailer import ALERT_MAIL_SUBJECT, send_alert_email, send_contact_email
import logging
import os
import re
import time

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-contact-form-secret-change-me"

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MAX_NOM_LENGTH = 120
MAX_EMAIL_LENGTH = 120
MAX_MESSAGE_LENGTH = 5000
MIN_FORM_FILL_SECONDS = 3
CSRF_TOKEN_TTL_SECONDS = 60 * 30
TOKEN_RATE_LIMIT_MAX_REQUESTS = 20
TOKEN_RATE_LIMIT_WINDOW_SECONDS = 60
CONTACT_RATE_LIMIT_MAX_REQUESTS = 5
CONTACT_RATE_LIMIT_WINDOW_SECONDS = 15 * 60
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").strip().upper() or "INFO"
ALERT_LOG_LEVEL = os.environ.get("ALERT_LOG_LEVEL", "WARNING").strip().upper() or "WARNING"
ALERT_RATE_LIMIT_MAX_EMAILS = 5
ALERT_RATE_LIMIT_WINDOW_SECONDS = 15 * 60

csrf_serializer = URLSafeSerializer(app.config["SECRET_KEY"], salt="contact-form")
rate_limit_buckets = defaultdict(deque)
alert_buckets = defaultdict(deque)

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("eveil_solaire.contact")


class EmailAlertHandler(logging.Handler):
    def emit(self, record):
        try:
            now = time.time()
            bucket = alert_buckets[record.levelname]

            while bucket and (now - bucket[0]) > ALERT_RATE_LIMIT_WINDOW_SECONDS:
                bucket.popleft()

            if len(bucket) >= ALERT_RATE_LIMIT_MAX_EMAILS:
                return

            bucket.append(now)

            subject = f"{ALERT_MAIL_SUBJECT} [{record.levelname}]"
            message = self.format(record)
            send_alert_email(subject=subject, message=message)
        except Exception:
            logging.getLogger("eveil_solaire.alerts").exception("alert_email_failed")


alert_handler = EmailAlertHandler(level=getattr(logging, ALERT_LOG_LEVEL, logging.WARNING))
alert_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
logger.addHandler(alert_handler)


def sanitize_single_line(value):
    # Nettoie un champ prévu pour une seule ligne :
    # - convertit les valeurs nulles/non texte en chaîne
    # - remplace les caractères de contrôle (dont retour ligne) par des espaces
    # - compacte les espaces successifs
    # - supprime les espaces en début/fin
    # - échappe le HTML pour éviter la réinjection si la valeur est réaffichée
    value = re.sub(r"[\x00-\x1f\x7f]+", " ", str(value or ""))
    value = re.sub(r"\s+", " ", value).strip()
    return escape(value, quote=False)


def sanitize_multiline(value):
    # Nettoie un champ texte multi-lignes :
    # - normalise tous les retours ligne en \n
    # - supprime les caractères de contrôle non utiles
    # - compacte les espaces et tabulations à l'intérieur de chaque ligne
    # - limite les sauts de ligne consécutifs à un paragraphe vide
    # - supprime les espaces en début/fin du bloc
    # - échappe le HTML pour éviter la réinjection si le message est réaffiché
    value = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+", "", value)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in value.split("\n")]
    value = "\n".join(lines)
    value = re.sub(r"\n{3,}", "\n\n", value).strip()
    return escape(value, quote=False)


def build_csrf_token():
    return csrf_serializer.dumps({"issued_at": int(time.time())})


def is_valid_csrf_token(token):
    try:
        payload = csrf_serializer.loads(token)
    except BadSignature:
        return False

    issued_at = payload.get("issued_at")
    if not isinstance(issued_at, int):
        return False

    return (time.time() - issued_at) <= CSRF_TOKEN_TTL_SECONDS


def get_client_ip():
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or "unknown"


def is_rate_limited(scope, limit, window_seconds):
    now = time.time()
    client_ip = get_client_ip()
    bucket = rate_limit_buckets[f"{scope}:{client_ip}"]

    while bucket and (now - bucket[0]) > window_seconds:
        bucket.popleft()

    if len(bucket) >= limit:
        retry_after = max(1, int(window_seconds - (now - bucket[0])))
        logger.warning(
            "rate_limit scope=%s ip=%s retry_after=%s",
            scope,
            client_ip,
            retry_after,
        )
        return True, retry_after

    bucket.append(now)
    return False, None

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://127.0.0.1:8130",
                "http://localhost:8130",
            ]
        }
    },
)

@app.get("/api/health")
def health():
    logger.debug("healthcheck ok")
    return jsonify({"status": "ok"})


@app.get("/api/contact/token")
def contact_token():
    logger.debug("token_request ip=%s", get_client_ip())
    limited, retry_after = is_rate_limited(
        "contact_token",
        TOKEN_RATE_LIMIT_MAX_REQUESTS,
        TOKEN_RATE_LIMIT_WINDOW_SECONDS,
    )
    if limited:
        return jsonify({
            "ok": False,
            "error": "Trop de demandes de jeton de sécurité. Réessayez dans un instant.",
            "retry_after": retry_after,
        }), 429

    logger.debug("token_issued ip=%s", get_client_ip())
    return jsonify({"ok": True, "csrf_token": build_csrf_token()})

@app.post("/api/contact")
def contact():
    client_ip = get_client_ip()
    logger.info("contact_request_received ip=%s", client_ip)

    limited, retry_after = is_rate_limited(
        "contact_submit",
        CONTACT_RATE_LIMIT_MAX_REQUESTS,
        CONTACT_RATE_LIMIT_WINDOW_SECONDS,
    )
    if limited:
        return jsonify({
            "ok": False,
            "error": "Trop de tentatives depuis cette connexion. Merci de réessayer plus tard ou depuis une autre connexion si besoin.",
            "retry_after": retry_after,
        }), 429

    data = request.get_json(silent=True) or request.form

    nom = sanitize_single_line(data.get("nom"))
    email = sanitize_single_line(data.get("email")).lower()
    message = sanitize_multiline(data.get("message"))
    website = sanitize_single_line(data.get("website"))
    form_started_at = sanitize_single_line(data.get("form_started_at"))
    csrf_token = sanitize_single_line(data.get("csrf_token"))

    if not csrf_token or not is_valid_csrf_token(csrf_token):
        logger.warning("invalid_csrf ip=%s", client_ip)
        return jsonify({
            "ok": False,
            "error": "Le jeton de sécurité est invalide ou expiré."
        }), 400

    if website:
        logger.warning("honeypot_triggered ip=%s", client_ip)
        return jsonify({
            "ok": False,
            "error": "Envoi bloqué."
        }), 400

    try:
        elapsed_seconds = time.time() - (int(form_started_at) / 1000)
    except (TypeError, ValueError):
        logger.warning("invalid_form_timestamp ip=%s raw=%r", client_ip, form_started_at)
        return jsonify({
            "ok": False,
            "error": "Le formulaire est invalide."
        }), 400

    if elapsed_seconds < MIN_FORM_FILL_SECONDS:
        logger.warning("submitted_too_fast ip=%s elapsed=%.3f", client_ip, elapsed_seconds)
        return jsonify({
            "ok": False,
            "error": "Merci de prendre quelques secondes avant d'envoyer le formulaire."
        }), 400

    if not nom or not email or not message:
        logger.info("missing_required_fields ip=%s", client_ip)
        return jsonify({
            "ok": False,
            "error": "Champs requis manquants"
        }), 400

    if len(nom) < 2:
        return jsonify({
            "ok": False,
            "error": "Le nom doit contenir au moins 2 caractères."
        }), 400

    if len(nom) > MAX_NOM_LENGTH:
        return jsonify({
            "ok": False,
            "error": f"Le nom ne doit pas dépasser {MAX_NOM_LENGTH} caractères."
        }), 400

    if len(email) > MAX_EMAIL_LENGTH:
        return jsonify({
            "ok": False,
            "error": f"L’e-mail ne doit pas dépasser {MAX_EMAIL_LENGTH} caractères."
        }), 400

    if not EMAIL_RE.match(email):
        return jsonify({
            "ok": False,
            "error": "Merci de renseigner une adresse e-mail valide."
        }), 400

    if len(message) < 10:
        return jsonify({
            "ok": False,
            "error": "Le message doit contenir au moins 10 caractères."
        }), 400

    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify({
            "ok": False,
            "error": f"Le message ne doit pas dépasser {MAX_MESSAGE_LENGTH} caractères."
        }), 400

    try:
        send_contact_email(
            nom=nom,
            email=email,
            message=message,
            ip_source=client_ip,
            user_agent=sanitize_single_line(request.headers.get("User-Agent") or "inconnu"),
        )
        logger.info("contact_email_sent ip=%s email=%s", client_ip, email)
    except Exception:
        logger.exception("contact_email_failed ip=%s email=%s", client_ip, email)
        return jsonify({
            "ok": False,
            "error": "Le message n'a pas pu être transmis pour le moment. Merci de réessayer plus tard."
        }), 502

    logger.info("contact_request_succeeded ip=%s email=%s", client_ip, email)
    return jsonify({
        "ok": True,
        "message": "Votre message a bien été transmis.",
        "data": {
            "nom": nom,
            "email": email,
            "message": message,
        }
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
