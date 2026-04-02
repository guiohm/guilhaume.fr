# TODO

- [ ] Concevoir un formulaire de contact sobre avec backend Flask dédié.
- [ ] Définir l'architecture cible : endpoint POST `/contact`, envoi d'email via le serveur mail local, logs séparés.
- [ ] Prévoir les protections anti-spam de première version : honeypot, délai minimal, rate limiting, validation stricte côté serveur.
- [ ] Prévoir une adresse dédiée de réception / expédition pour le formulaire (`contact@...` ou `no-reply@...`) afin d'éviter d'exposer ou de lier directement la boîte perso.
- [ ] Vérifier les impacts sur les pages légales et la politique de confidentialité avant mise en production du formulaire.
- [ ] Garder l'architecture assez modulaire pour permettre plus tard une demande de rendez-vous ou prise de RDV, sans surconcevoir dès maintenant.

