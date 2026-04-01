# Site Éveil Solaire

Squelette de site vitrine statique, minimaliste, sans framework front et avec très peu de JavaScript.

## Structure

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
