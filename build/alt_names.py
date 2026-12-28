"""Add the brand's other names to every Winery JSON-LD block (idempotent)."""
import re, json, glob
NAMES = ["Quinta da Vinha dos Padres", "Vinho dos Padres", "Padres Wine"]
def fix(o):
    if isinstance(o, dict):
        if o.get('@type') == 'Winery':
            cur = o.get('alternateName', [])
            cur = [cur] if isinstance(cur, str) else cur
            o['alternateName'] = cur + [n for n in NAMES if n not in cur]
        for v in o.values(): fix(v)
    elif isinstance(o, list):
        for v in o: fix(v)
for f in glob.glob('site/*.html'):
    h = open(f, encoding='utf-8').read(); o = h
    def rep(m):
        txt = m.group(1)
        if 'Winery' not in txt: return m.group(0)
        d = json.loads(txt); before = json.dumps(d, ensure_ascii=False); fix(d)
        if json.dumps(d, ensure_ascii=False) == before: return m.group(0)
        compact = '": "' not in txt
        out = json.dumps(d, ensure_ascii=False, separators=(',', ':') if compact else None)
        return '<script type="application/ld+json">' + out + '</script>'
    h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', rep, h, flags=re.S)
    if h != o: open(f, 'w', encoding='utf-8').write(h); print('alt names:', f)
