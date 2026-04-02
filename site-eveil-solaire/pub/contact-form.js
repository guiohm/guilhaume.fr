const form = document.querySelector("#contact-form");
const feedback = document.querySelector("#contact-feedback");
const startedAtField = document.querySelector("#contact-form-started-at");
const csrfTokenField = document.querySelector("#contact-csrf-token");

const sanitizeSingleLine = (value) => value.replace(/[\x00-\x1f\x7f]+/g, " ").replace(/\s+/g, " ").trim();

const sanitizeMultiline = (value) => value
  .replace(/\r\n/g, "\n")
  .replace(/\r/g, "\n")
  .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+/g, "")
  .split("\n")
  .map((line) => line.replace(/[ \t]+/g, " ").trim())
  .join("\n")
  .replace(/\n{3,}/g, "\n\n")
  .trim();

if (startedAtField) {
  startedAtField.value = String(Date.now());
}

const refreshCsrfToken = async () => {
  if (!form || !csrfTokenField) {
    return false;
  }

  try {
    const tokenUrl = new URL("/api/contact/token", form.action).toString();
    const response = await fetch(tokenUrl, { method: "GET" });
    const result = await response.json().catch(() => null);

    if (!response.ok || !result?.csrf_token) {
      throw new Error();
    }

    csrfTokenField.value = result.csrf_token;
    return true;
  } catch {
    csrfTokenField.value = "";
    return false;
  }
};

const validateContactForm = ({ nom, email, message }) => {
  if (!nom || !email || !message) {
    return "Merci de renseigner votre nom, votre e-mail et votre message.";
  }

  if (nom.length < 2) {
    return "Le nom doit contenir au moins 2 caractères.";
  }

  if (nom.length > 120) {
    return "Le nom ne doit pas dépasser 120 caractères.";
  }

  if (email.length > 120) {
    return "L’e-mail ne doit pas dépasser 120 caractères.";
  }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return "Merci de renseigner une adresse e-mail valide.";
  }

  if (message.length < 10) {
    return "Le message doit contenir au moins 10 caractères.";
  }

  if (message.length > 5000) {
    return "Le message ne doit pas dépasser 5000 caractères.";
  }

  return null;
};

const submitContactPayload = async (payload, allowRetry = true) => {
  const response = await fetch(form.action, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  const result = await response.json().catch(() => null);

  if (response.ok) {
    return result;
  }

  if (response.status === 429) {
    const retryAfter = Number(result?.retry_after || 0);
    const retryMessage = retryAfter > 0
      ? `Trop de tentatives. Merci de réessayer dans ${retryAfter} seconde${retryAfter > 1 ? "s" : ""}.`
      : "Trop de tentatives. Merci de réessayer plus tard.";
    throw new Error(retryMessage);
  }

  const errorMessage = result?.error || "Une erreur est survenue lors de l'envoi du message.";

  if (allowRetry && /jeton de sécurité/i.test(errorMessage)) {
    const tokenOk = await refreshCsrfToken();
    if (tokenOk) {
      const refreshedToken = sanitizeSingleLine((csrfTokenField?.value || "").toString());
      if (refreshedToken) {
        return submitContactPayload({ ...payload, csrf_token: refreshedToken }, false);
      }
    }
  }

  throw new Error(errorMessage);
};

if (form && feedback) {
  refreshCsrfToken();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const formData = new FormData(form);
    const nom = sanitizeSingleLine((formData.get("nom") || "").toString());
    const email = sanitizeSingleLine((formData.get("email") || "").toString()).toLowerCase();
    const message = sanitizeMultiline((formData.get("message") || "").toString());
    const website = sanitizeSingleLine((formData.get("website") || "").toString());
    const formStartedAt = Number((formData.get("form_started_at") || "").toString());
    let csrfToken = sanitizeSingleLine((formData.get("csrf_token") || "").toString());
    const elapsedMs = formStartedAt ? Date.now() - formStartedAt : 0;

    if (!csrfToken) {
      const tokenOk = await refreshCsrfToken();
      if (!tokenOk) {
        feedback.textContent = "Impossible d'initialiser la sécurité du formulaire pour le moment.";
        feedback.dataset.state = "error";
        return;
      }

      csrfToken = sanitizeSingleLine((csrfTokenField?.value || "").toString());
    }

    if (website) {
      feedback.textContent = "L'envoi du formulaire a été bloqué.";
      feedback.dataset.state = "error";
      return;
    }

    if (!formStartedAt || elapsedMs < 3000) {
      feedback.textContent = "Merci de patienter un instant avant d'envoyer le formulaire.";
      feedback.dataset.state = "error";
      return;
    }

    const validationError = validateContactForm({ nom, email, message });

    if (validationError) {
      feedback.textContent = validationError;
      feedback.dataset.state = "error";
      return;
    }

    feedback.textContent = "Envoi en cours…";
    feedback.dataset.state = "pending";

    try {
      const result = await submitContactPayload({
        nom,
        email,
        message,
        website,
        form_started_at: formStartedAt,
        csrf_token: csrfToken,
      });

      form.reset();
      if (startedAtField) {
        startedAtField.value = String(Date.now());
      }
      await refreshCsrfToken();
      feedback.textContent = result?.message || "Votre message a bien été envoyé.";
      feedback.dataset.state = "success";
    } catch (error) {
      feedback.textContent = error.message || "Impossible d'envoyer le message pour le moment.";
      feedback.dataset.state = "error";
    }
  });
}