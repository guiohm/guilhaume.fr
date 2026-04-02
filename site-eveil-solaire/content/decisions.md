# Décisions de projet

## Décisions prises

- Site statique simple
- HTML sémantique clair
- CSS léger
- Minimum de JavaScript
- Tout le contenu public est servi depuis `pub/`
- Le dépôt Git pourra être synchronisé directement sur le serveur
- Le contenu source éditorial reste dans `content/`
- Si un formulaire de contact est ajouté, il sera implémenté avec un backend Python basé sur Flask, en conservant un frontend très sobre sans framework.
- La protection anti-spam visée reposera sur plusieurs couches simples : honeypot, délai minimal avant soumission, rate limiting, validation stricte côté serveur et envoi d'email via le serveur mail local.
- Le choix Flask est privilégié pour sa maintenabilité et sa simplicité ; l'async n'est pas un besoin prioritaire à ce stade.

## À réévaluer plus tard

- Une page unique suffit-elle durablement ?
- Quand remplacer l'email public par un formulaire de contact Flask ?
- Faut-il intégrer une galerie / photo / symbole visuel ?
- Faut-il ajouter une page dédiée pour les séances ?
- Faut-il aller jusqu'à une demande de rendez-vous / réservation en ligne ?
