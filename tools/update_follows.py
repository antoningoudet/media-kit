#!/usr/bin/env python3
"""Mise à jour mensuelle de data/follows.json (abonnés gagnés par reel).

L'API Instagram ne donne pas les abonnés gagnés par reel : on les relève dans
les statistiques web d'Instagram, https://www.instagram.com/insights/media/<pk>/,
avec le navigateur où @antonin_gdt est connecté.

  python3 tools/update_follows.py plan
      Affiche en JSON les reels à relever : ceux des 120 derniers jours,
      les épisodes partenaires, le top 10 des abonnés gagnés et les nouveaux
      reels trouvés dans data/stats.json. Chaque entrée donne l'URL à ouvrir.

  python3 tools/update_follows.py apply resultats.json
      resultats.json = {"<id du reel>": {"views": n, "saves": n, "follows": n}, ...}
      Fusionne les valeurs dans data/follows.json, ajoute les nouveaux reels,
      met la date du jour, puis liste les vignettes manquantes du top 3.

Script à lancer dans chaque page de statistiques (outil JavaScript du navigateur) :
"""
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLLOWS = ROOT / 'data' / 'follows.json'
STATS = ROOT / 'data' / 'stats.json'
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'

# Épisodes affichés dans la section Partenaires (Paris Bike Co puis Pyrène).
PARTNER_IDS = ['17864895405631858', '18054244751593024', '18094932764230151',
               '17956818818942859', '18090278894284413', '17907675174664919']

EXTRACT_JS = (
    "(() => { const t = document.body.innerText.split('\\n').map(s => s.trim()).filter(Boolean); "
    "const num = s => (s && /\\d/.test(s)) ? +s.replace(/[^0-9]/g, '') : null; "
    "const at = (labels, skip) => { for (const l of labels) { const i = t.indexOf(l); if (i >= 0) return num(t[i + skip]); } return null; }; "
    "return { url: location.pathname, views: at(['Views', 'Vues'], 2), saves: at(['Saves', 'Enregistrements'], 1), "
    "follows: at(['Follows', 'Abonnements'], 1) }; })()"
)
__doc__ += '\n  ' + EXTRACT_JS + '\n'


def pk(shortcode):
    n = 0
    for c in shortcode:
        n = n * 64 + ALPHABET.index(c)
    return str(n)


def clean(caption):
    c = (caption or '').split('\n')[0]
    c = re.sub(r'[\U0001F000-\U0001FAFF☀-➿️‍]', '', c)
    c = re.sub(r'#\S+', '', c)
    return re.sub(r'\s+', ' ', c).strip()[:80] or 'Reel'


def shortcode(permalink):
    m = re.search(r'/(?:reel|p)/([A-Za-z0-9_-]+)', permalink or '')
    return m.group(1) if m else None


def new_reels(data):
    """Reels de data/stats.json publiés depuis 'since' et absents de follows.json."""
    known = {r['id'] for r in data['reels']}
    out = []
    if not STATS.exists():
        return out
    for r in json.loads(STATS.read_text()).get('reels_90d', []):
        sc = shortcode(r.get('permalink'))
        day = (r.get('timestamp') or '')[:10]
        if r.get('id') in known or not sc or day < data['since']:
            continue
        out.append({'id': r['id'], 'sc': sc, 'pk': pk(sc), 'date': day, 'title': clean(r.get('caption')),
                    'views': r.get('views', 0), 'saves': r.get('saves', 0), 'follows': 0})
    return out


def plan():
    data = json.loads(FOLLOWS.read_text())
    cutoff = (date.today() - timedelta(days=120)).isoformat()
    top10 = {r['id'] for r in sorted(data['reels'], key=lambda r: -r['follows'])[:10]}
    todo = [r for r in data['reels'] if r['date'] >= cutoff or r['id'] in PARTNER_IDS or r['id'] in top10]
    todo += new_reels(data)
    print(json.dumps({'count': len(todo), 'extract_js': EXTRACT_JS,
                      'reels': [{'id': r['id'], 'title': r['title'],
                                 'url': f"https://www.instagram.com/insights/media/{r['pk']}/"} for r in todo]},
                     ensure_ascii=False, indent=1))


def apply(path):
    data = json.loads(FOLLOWS.read_text())
    results = json.loads(Path(path).read_text())
    data['reels'] += new_reels(data)
    by = {r['id']: r for r in data['reels']}
    updated, skipped = 0, []
    for rid, vals in results.items():
        r = by.get(rid)
        if not r or vals.get('follows') is None:
            skipped.append(rid)
            continue
        for k in ('views', 'saves', 'follows'):
            if isinstance(vals.get(k), int):
                r[k] = vals[k]
        updated += 1
    data['reels'].sort(key=lambda r: r['date'], reverse=True)
    data['updated_at'] = datetime.now(timezone.utc).astimezone().date().isoformat()
    FOLLOWS.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    top3 = sorted(data['reels'], key=lambda r: -r['follows'])[:3]
    thumbs = {}
    if STATS.exists():
        thumbs = {r['id']: r.get('thumbnail_url') for r in json.loads(STATS.read_text()).get('reels_90d', [])}
    missing = [{'id': r['id'], 'sc': r['sc'], 'thumbnail_url': thumbs.get(r['id'])}
               for r in top3 if not (ROOT / 'assets' / 'reels' / f"{r['id']}.jpg").exists()]
    print(json.dumps({'updated': updated, 'skipped': skipped, 'total_reels': len(data['reels']),
                      'total_follows': sum(r['follows'] for r in data['reels']),
                      'top3': [(r['title'], r['follows']) for r in top3],
                      'missing_thumbnails': missing}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'plan':
        plan()
    elif len(sys.argv) >= 3 and sys.argv[1] == 'apply':
        apply(sys.argv[2])
    else:
        print(__doc__)
