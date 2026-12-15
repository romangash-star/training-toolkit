"""The open-data scene on /advanced/: the strip of Israeli towns from tools/israel_scene.py, plus a railway under the road
with a small train that travels from north (right) to south (left) and loops. Writes the SVG into advanced/index.html
between <!--scene--> and <!--/scene-->. Run from the repo root: python tools/town_scenes.py
(this file reuses the drawing of israel_scene.py without changing it; run this one, not that one, for the page)"""
import re

src = open('tools/israel_scene.py', encoding='utf8').read()
src = src[:src.index("p = 'advanced/index.html'")]   # drawing only, no writing
ns = {}
exec(compile(src, 'israel_scene.py', 'exec'), ns)
o, W, G, sky = ns['o'], ns['W'], ns['G'], ns['sky']
H = 496
x = []
def R(X, y, w, h, f, e=''): x.append(f'<rect x="{X:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}"{e}/>')

# ---- the railway: grass, ballast, sleepers and one rail (seen from the side)
R(0, 420, W, 76, '#9CC98A')
R(0, 472, W, 14, '#C8BBA6')
x.append('<path d="' + ''.join(f'M{i} 478h10v6h-10z' for i in range(4, W, 22)) + '" fill="#8A6A45"/>')
R(0, 474, W, 3.5, '#6B7A90'); R(0, 486, W, 10, '#8FBF7F')
# little bushes along the line, between the road and the rails
x.append('<path d="' + ''.join(f'M{i} 432q6 -10 12 0q6 -8 12 0z' for i in range(30, W, 190)) + '" fill="#5E9A5C"/>')

# ---- the train: a locomotive with a round nose to the left (it travels south) and two double-deck cars
def car(X, w, nose=False):
    s = []
    if nose: s.append(f'<path d="M{X+w} 2V30H{X+4}Q{X-4} 30 {X-2} 20L{X+10} 6Q{X+14} 2 {X+22} 2z" fill="#F7F9FC" stroke="#9AA9BE" stroke-width="1.2"/>')
    else: s.append(f'<rect x="{X}" y="2" width="{w}" height="28" rx="3" fill="#F7F9FC" stroke="#9AA9BE" stroke-width="1.2"/>')
    s.append(f'<rect x="{X+(6 if nose else 2)}" y="21" width="{w-(8 if nose else 4)}" height="5" fill="#2F5DA8"/>')
    s.append(f'<rect x="{X+(10 if nose else 2)}" y="18" width="{w-(12 if nose else 4)}" height="2" fill="#C4552F"/>')
    if nose:
        s.append(f'<path d="M{X+4} 16L{X+13} 7H{X+26}V16z" fill="#1E3F78"/>')
        s.append(f'<path d="M{X+32} 7h10v9h-10zM{X+48} 7h10v9h-10zM{X+64} 7h10v9h-10zM{X+80} 7h10v9h-10z" fill="#CFE3F0"/>')
        s.append(f'<circle cx="{X+2}" cy="24" r="1.8" fill="#F0B95A"/>')
    else:
        s.append('<path d="' + ''.join(f'M{X+6+i*14} 6h10v5h-10zM{X+6+i*14} 13h10v4h-10z' for i in range(int((w-8)//14))) + '" fill="#CFE3F0"/>')
    for wx in (X+12, X+24, X+w-24, X+w-12): s.append(f'<circle cx="{wx}" cy="32" r="4" fill="#33404F"/>')
    return ''.join(s)
train = ('<g class="train"><g transform="scale(1.35)">' + car(0, 96, True) + '<rect x="96" y="14" width="5" height="8" fill="#6B7A90"/>'
         + car(101, 92) + '<rect x="193" y="14" width="5" height="8" fill="#6B7A90"/>' + car(198, 92) + '</g></g>')
x.append(f'<g transform="translate(0 425)">{train}</g>')

svg = f'<svg viewBox="0 0 {W} {H}" aria-hidden="true" preserveAspectRatio="xMidYMax slice">{sky}{"".join(o)}{"".join(x)}</svg>'
p = 'advanced/index.html'
raw = open(p, 'rb').read().decode('utf8')
raw, n = re.subn(r'(<!--scene-->).*?(<!--/scene-->)', lambda m: m[1] + svg + m[2], raw, flags=re.S); assert n == 1
open(p, 'wb').write(raw.encode('utf8')); print(len(svg) // 1024, 'KB')
