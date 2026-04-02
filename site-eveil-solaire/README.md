# Site Éveil Solaire

Squelette de site vitrine statique, minimaliste, sans framework front et avec très peu de JavaScript.

## Structure

- `backend/` : backend Flask minimal utilisé pour le développement du futur formulaire de contact
- `pub/` : tout ce qui est public et servi par le serveur web
- `content/` : contenu source et documents de travail
- `README.md` : notes projet et déploiement
- `.clinerules/instructions.md` : règles et workflow Cline spécifiques à ce dépôt

## Développement local

Tu peux prévisualiser le dossier `pub/` avec n'importe quel serveur HTTP local simple.

Exemple Python :

```bash
cd pub
python -m http.server 8000
```

Puis ouvrir `http://localhost:8000`.

## Backend Flask de développement

Un backend Flask minimal est présent dans `backend/` pour amorcer le traitement du futur formulaire de contact.

### Fichiers

- `backend/app.py` : application Flask de développement
- `backend/mailer.py` : envoi local des e-mails du formulaire via SMTP sur `127.0.0.1:25`
- `backend/requirements.txt` : dépendances Python figées pour ce backend

### Installation

Depuis la racine du projet, créer et activer un environnement virtuel Python :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### Lancer le backend

Depuis la racine du projet, avec l'environnement virtuel activé :

```bash
python backend/app.py
```

Le backend écoute par défaut sur `http://127.0.0.1:5000`.

### Script de démarrage dev

Un script racine `start-dev-server` permet de lancer le serveur statique et le backend Flask de dev en une seule commande.

```bash
./start-dev-server
```

Ce script :

- active `.venv`
- lance `pub/` sur `http://127.0.0.1:8130`
- lance Flask sur `http://127.0.0.1:5000`
- force `MAIL_TRANSPORT=console` pour le dev local

### Endpoints disponibles en dev

- `GET /api/health` : vérification rapide que le serveur Flask répond
- `GET /api/contact/token` : fournit un jeton de sécurité pour le formulaire
- `POST /api/contact` : endpoint de test pour le futur formulaire

### Envoi e-mail du formulaire

Le backend prend en charge deux modes d’envoi via la variable d’environnement `MAIL_TRANSPORT` :

- `console` : affiche le message en console, utile en développement local sans SMTP
- `smtp` : transmet le message au SMTP local du serveur sur `127.0.0.1:25`

Par défaut, `MAIL_TRANSPORT=smtp`.

Pour le développement local sans SMTP, il faut donc définir explicitement `MAIL_TRANSPORT=console`.

Exemples :

```bash
MAIL_TRANSPORT=console python backend/app.py
MAIL_TRANSPORT=smtp python backend/app.py
```

### Logs du backend

Le backend utilise le logging standard Python avec un niveau configurable via `LOG_LEVEL`.

Exemples :

```bash
LOG_LEVEL=INFO python backend/app.py
LOG_LEVEL=DEBUG MAIL_TRANSPORT=console python backend/app.py
```

En pratique :

- `INFO` : événements métier importants
- `WARNING` : signaux de sécurité et rejets
- `DEBUG` : traces plus verbeuses, notamment sur les jetons et le transport mail

### Alertes e-mail backend

Le logger du backend peut aussi envoyer des alertes e-mail à partir d’un niveau configurable via `ALERT_LOG_LEVEL`.

Par défaut :

- `ALERT_LOG_LEVEL=WARNING`
- destination : `eveil-solaire-alert@guilhaume.fr`

Le mécanisme applique aussi une limitation simple pour éviter le bruit : au maximum **5 alertes par 15 minutes et par niveau de log**.

Exemple :

```bash
ALERT_LOG_LEVEL=WARNING MAIL_TRANSPORT=smtp python backend/app.py
ALERT_LOG_LEVEL=ERROR MAIL_TRANSPORT=smtp python backend/app.py
```

### Tests backend

Une petite base de tests ciblés est disponible dans `backend/test_app.py`.

Depuis la racine du projet, avec l’environnement virtuel activé :

```bash
pytest backend/test_app.py
```

Les tests couvrent actuellement les points essentiels :

- soumission valide
- rejet du honeypot
- rejet d’un jeton invalide
- rate limiting de la route contact
- validation d’e-mail invalide

Configuration actuellement prévue :

- `From` : `eveil-solaire-backend@guilhaume.fr`
- `To` : `eveil-solaire-contact-form@guilhaume.fr`
- `Reply-To` : e-mail saisi dans le formulaire

Le mail contient aussi les métadonnées utiles suivantes :

- IP source
- User-Agent
- date/heure serveur

Exemple de test rapide avec `curl` :

```bash
curl -X POST http://127.0.0.1:5000/api/contact \
  -H "Content-Type: application/json" \
  -d '{"nom":"Test","email":"test@example.com","message":"Bonjour"}'
```

### Usage local conseillé

Pour le travail courant, garder :

- le site statique servi depuis `pub/` via un petit serveur HTTP local
- le backend Flask lancé séparément sur le port `5000`

Cette séparation permet de conserver un site public simple dans `pub/`, tout en préparant progressivement la partie formulaire côté backend.

## Déploiement

Idée simple si le dépôt est synchronisé directement sur le serveur :

- le dépôt Git vit dans un dossier serveur
- nginx pointe sa racine vers `.../site-eveil-solaire/pub`
- un `git pull` met à jour le site public

Exemple conceptuel de racine nginx :

```nginx
root /chemin/vers/site-eveil-solaire/pub;
index index.html;
```

## Remarques

- Les contacts dans les pages publiques sont volontairement laissés à compléter.
- Les pages légales sont des modèles de départ, pas un conseil juridique.
- Le contenu source complet est conservé dans `content/site-internet.md`.
