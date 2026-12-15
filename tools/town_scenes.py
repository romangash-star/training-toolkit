"""The open-data scene on /advanced/: the strip of Israeli towns from tools/israel_scene.py, plus a railway under the road
with a small train that travels from north (right) to south (left) and loops. Writes assets/town-scene.svg, the band that
site.js puts at the top of every page. Run from the repo root: python tools/town_scenes.py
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

STYLE = ('<style>.bus{animation:bus 34s linear infinite}.truck{animation:truck 46s linear infinite}.cl1{animation:drift 40s ease-in-out infinite alternate}'
         '.mill{transform-origin:320px 258px;animation:mill 16s linear infinite}.train{animation:train 30s linear infinite}'
         '@keyframes bus{from{transform:translateX(-140px)}to{transform:translateX(1640px)}}@keyframes truck{from{transform:translateX(1640px)}to{transform:translateX(-140px)}}'
         '@keyframes train{from{transform:translateX(1640px)}to{transform:translateX(-420px)}}@keyframes drift{to{transform:translateX(70px)}}@keyframes mill{to{transform:rotate(360deg)}}'
         '@media(prefers-reduced-motion:reduce){.bus,.truck,.cl1,.mill,.train{animation:none}.bus{transform:translateX(960px)}.truck{transform:translateX(420px)}.train{transform:translateX(640px)}}</style>')
# the top of the sky is cut off, so the band on every page stays short
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 138 {W} {H-138}" preserveAspectRatio="xMidYMax slice">'
       f'{STYLE}<rect x="0" y="138" width="{W}" height="{H-138}" fill="#E6EEF7"/>{sky}{"".join(o)}{"".join(x)}</svg>')
open('assets/town-scene.svg', 'w', encoding='utf8', newline='\n').write(svg); print(len(svg) // 1024, 'KB')
# home page: across the whole width, lower by a third (Roman, 15.12): the same drawing, scaled to the band
open('assets/town-scene-wide.svg', 'w', encoding='utf8', newline='\n').write(svg.replace('preserveAspectRatio="xMidYMax slice"', 'preserveAspectRatio="none"'))

# inner pages: one long, low street across the whole width (Roman, 15.12: "along the whole screen, not cut off").
# The drawing is laid side by side N times, every second copy mirrored, so each seam meets its own mirror image and
# never shows a cut; the bus, the truck and the train are taken out of the copies and drive along the whole street
# (a few of each, spread with negative delays, at the speed they have on the single drawing). The page shows the
# middle of it (object-fit:cover), so a phone sees the original drawing in the centre and a wide screen sees more street.
def take(s, cls):
    """cut '<g transform=...><g class="cls">...</g></g>' out of s; return (s without it, the cut group)"""
    i = s.index(f'<g class="{cls}">'); i = s.rindex('<g ', 0, i)       # the translate(...) wrapper
    j, depth = i, 0
    while True:
        a, b = s.find('<g', j), s.find('</g>', j)
        if a != -1 and a < b: depth += 1; j = a + 2
        else:
            depth -= 1; j = b + 4
            if depth == 0: break
    return s[:i] + s[j:], s[i:j]
body = f'<rect x="0" y="138" width="{W}" height="{H-138}" fill="#E6EEF7"/>{sky}{"".join(o)}{"".join(x)}'
body, bus = take(body, 'bus'); body, truck = take(body, 'truck'); body, trn = take(body, 'train')
N = 9                                   # 9 x 1600 = 14400: 2560 px wide at the band's 64 px height still fits
L = N * W
copies = ''.join(f'<use href="#s" transform="translate({W*(k+1)} 0) scale(-1 1)"/>' if k % 2 else f'<use href="#s" transform="translate({W*k} 0)"/>'
                 for k in range(N))
def fleet(group, cls, n, start, end, speed):
    dur = abs(end - start) / speed
    # --x: where each one stands still when the reader asked for reduced motion
    return ''.join(group.replace(f'class="{cls}"', f'class="{cls}" style="animation-delay:-{dur*k/n:.1f}s;--x:{start+(end-start)*k/n:.0f}px"') for k in range(n)), dur
f_bus, d_bus = fleet(bus, 'bus', 7, -140, L + 140, 1780 / 34)
f_trk, d_trk = fleet(truck, 'truck', 6, L + 140, -140, 1780 / 46)
f_trn, d_trn = fleet(trn, 'train', 4, L + 140, -420, 2060 / 30)
LSTYLE = ('<style>.bus{animation:bus %.0fs linear infinite}.truck{animation:truck %.0fs linear infinite}.mill{transform-origin:320px 258px;animation:mill 16s linear infinite}'
          '.train{animation:train %.0fs linear infinite}@keyframes bus{from{transform:translateX(-140px)}to{transform:translateX(%dpx)}}'
          '@keyframes truck{from{transform:translateX(%dpx)}to{transform:translateX(-140px)}}@keyframes train{from{transform:translateX(%dpx)}to{transform:translateX(-420px)}}'
          '@keyframes mill{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){.bus,.truck,.mill,.train{animation:none!important;transform:translateX(var(--x,0))}}</style>'
          ) % (d_bus, d_trk, d_trn, L + 140, L + 140, L + 140)
long = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 138 {L} {H-138}" preserveAspectRatio="xMidYMax slice">'
        f'{LSTYLE}<defs><g id="s">{body}</g></defs>{copies}{f_trn}{f_bus}{f_trk}</svg>')
open('assets/town-scene-long.svg', 'w', encoding='utf8', newline='\n').write(long); print(len(long) // 1024, 'KB (long)')
