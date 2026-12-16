#!/usr/bin/env python3
"""Génère en/index.html (version anglaise) à partir de index.html.

Lancé par le workflow de déploiement : rien à faire à la main.
Les traductions viennent du dictionnaire `EN` du premier <script> de index.html.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / 'index.html').read_text()
EN = json.loads(re.search(r'var EN = (\{.*?\});\n', src).group(1))


def key(x):
    return re.sub(r'\s+', ' ', x).strip()


def tr(raw):
    k = key(html.unescape(raw))
    if k not in EN:
        return raw
    lead, trail = re.match(r'^\s*', raw).group(0), re.search(r'\s*$', raw).group(0)
    return lead + html.escape(EN[k], quote=False) + trail


def text(m):
    if m.group(1):  # <script> / <style> : inchangés
        return m.group(1)
    return '>' + tr(m.group(2)) + '<'


out = re.sub(r'(?s)(<script.*?</script>|<style.*?</style>)|>([^<]+)<', text, src)
out = re.sub(r'(\b(?:alt|title|aria-label|content)=")([^"]*)(")',
             lambda m: m.group(1) + html.escape(EN.get(key(html.unescape(m.group(2))), html.unescape(m.group(2)))) + m.group(3)
             if key(html.unescape(m.group(2))) in EN else m.group(0), out)
out = out.replace('Collaboration%20avec%20%40antonin_gdt', 'Collaboration%20with%20%40antonin_gdt')
out = out.replace('Partenariat%20ambassadeur', 'Ambassador%20partnership')
out = out.replace('<html lang="fr">', '<html lang="en" data-page-lang="en">', 1)
out = out.replace('<head>', '<head>\n<base href="../">', 1)
(ROOT / 'en').mkdir(exist_ok=True)
(ROOT / 'en' / 'index.html').write_text(out)
print('en/index.html :', len(EN), 'traductions')
