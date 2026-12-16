# Kit média — @antonin_gdt

Kit média en ligne d'Antonin Goudet, avec les stats Instagram mises à jour automatiquement.

- **Page** : `index.html` (DA WattsUp « Volt »), publiée par GitHub Pages
- **Stats** : `data/stats.json`, écrit chaque jour par le workflow n8n « Media kit — Sync stats Instagram » (API Meta, Unified Login)
- **Déploiement** : `.github/workflows/deploy.yml`, relancé à chaque commit sur `main`

Les textes du kit (valeurs, formats, tarifs, partenaires) sont directement dans `index.html`.

## Version anglaise — `/en/`

- `en/index.html` est généré au déploiement par `tools/build_en.py` (pas versionné) : textes traduits dans le HTML, donc aperçus de lien en anglais.
- La racine `/` redirige vers `/en/` si le navigateur n'est pas en français ; `/en/` reste toujours en anglais (lien à envoyer aux marques). Le sélecteur FR / EN mémorise le choix.
- Nombres et dates au format de la locale du navigateur (en-GB, en-US…).
- Traductions : dictionnaire `EN` (texte français → anglais) dans le premier `<script>` de `index.html`. Si tu modifies un texte français, mets à jour sa clé, sinon il restera en français sur `/en/`.
- Les légendes des reels Instagram et les noms de séries restent en français.
