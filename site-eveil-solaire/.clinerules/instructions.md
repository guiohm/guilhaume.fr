## Site Éveil Solaire — règles Cline

### Objectif du projet

- Construire et maintenir un site vitrine statique simple, minimaliste et épuré.
- Garder un HTML sémantique clair, facilement éditable à la main.
- Garder un CSS léger et un minimum de JavaScript.
- Ne pas introduire de framework ou de chaîne de build sans demande explicite.

### Sources importantes

- Contenu éditorial source : `content/source-editoriale.md`
- Fichiers publics servis : `pub/`
- Notes projet / déploiement : `README.md`

### Workflow de travail

- Privilégier les modifications un fichier à la fois.
- Pour les changements importants, commencer par un plan court puis avancer séquentiellement.
- Vérifier localement avant de conclure lorsqu’un changement peut être testé.

### Tests locaux et Playwright

- Pour tester le site, préférer un serveur HTTP local plutôt que `file://`.
- Commande recommandée :

```bash
python -m http.server 8130 --directory /home/guiohm/git/perso/guilhaume.fr/site-eveil-solaire/pub
```

- URL locale recommandée : `http://127.0.0.1:8130`
- `file://` peut servir ponctuellement, mais HTTP local reste le mode par défaut.

### Point de vigilance Cline

- Un problème historique a déjà existé avec les patches multi-fichiers dans l’intégration Cline/éditeur.
- Tant que ce point n’a pas été revalidé sereinement avec Cline 3.77.0+, rester prudent et préférer les patches mono-fichier.

### Fin de tâche et mémoire projet

- Avant de conclure une tâche significative, vérifier s’il faut mettre à jour `.clinerules/instructions.md`, `content/decisions.md`, `content/todo.md` ou `README.md`.
- Ne mettre à jour la mémoire projet que si l’information est réellement durable et utile, afin d’éviter la sur-documentation.

### Proposition de commit

- Quand une tâche aboutit à un état propre et durable, proposer dans la réponse finale s’il est pertinent de faire un commit.
- Si un commit est recommandé, proposer le périmètre, un message de commit et, si utile, une commande `git`.
- Si un commit est recommandé, préférer afficher la commande complète sous la forme `git add ... && git commit -m "..."`.
- Ne pas faire de commit automatique.
- Préfixer les messages de commit par `eveil-solaire: `.

### Notes opérationnelles pour Cline

- Cette section peut accueillir des notes courtes, stables et utiles à Cline, même si elles ne relèvent pas directement de la documentation humaine du projet.
- Éviter d’y stocker des notes temporaires, des journaux de tâche ou des détails trop fins.
- Test minimal de patch multi-fichiers réussi le 2026-04-02 sur `.clinerules/instructions.md` et `content/todo.md`.
- Continuer à rester prudent et à revalider cela sur des changements plus substantiels.
