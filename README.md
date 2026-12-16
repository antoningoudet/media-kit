# Kit média — @antonin_gdt

Kit média en ligne d'Antonin Goudet, avec les stats Instagram mises à jour automatiquement.

- **Page** : `index.html` (DA WattsUp « Volt »), publiée par GitHub Pages
- **Stats** : `data/stats.json`, écrit chaque jour par le workflow n8n « Media kit — Sync stats Instagram » (API Meta, Unified Login)
- **Déploiement** : `.github/workflows/deploy.yml`, relancé à chaque commit sur `main`

Les textes du kit (valeurs, formats, tarifs, partenaires) sont directement dans `index.html`.

## Version anglaise

- La langue suit le navigateur : `fr*` → français, toute autre langue → anglais (nombres et dates au format de la locale, ex. en-GB / en-US).
- Sélecteur FR / EN dans l'en-tête ; `?lang=en` ou `?lang=fr` force la langue (lien à envoyer à une marque) et le choix est mémorisé.
- Traductions : dictionnaire `EN` (texte français → anglais) dans le premier `<script>` de `index.html`. Si tu modifies un texte français, mets à jour sa clé dans ce dictionnaire, sinon il restera en français dans la version anglaise.
- Les légendes des reels Instagram et les noms de séries restent en français.
