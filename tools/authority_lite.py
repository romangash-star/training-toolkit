"""Build assets/authorities-lite.js from advanced/files/authorities.js: only code, name and kind,
for the authority picker in assets/profile.js (the full file is 330KB). Run again after authority_index.py."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(ROOT, 'advanced', 'files', 'authorities.js'), encoding='utf-8').read()
K = {'עירייה': 'c', 'מועצה מקומית': 'l', 'מועצה אזורית': 'r'}
rows = [[int(c), n, K.get(t, 'c')] for c, n, t in re.findall(r'^\[(\d+),"([^"]*)","([^"]*)"', s, re.M)]
rows.sort(key=lambda r: r[1])
out = ('/* Built by tools/authority_lite.py from advanced/files/authorities.js. [code, name, kind]; kind: c עירייה, l מועצה מקומית, r מועצה אזורית */\n'
       'window.AUTH_LITE=' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')
open(os.path.join(ROOT, 'assets', 'authorities-lite.js'), 'w', encoding='utf-8', newline='\n').write(out)
print(len(rows), 'authorities')
