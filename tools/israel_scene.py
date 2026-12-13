"""Draws the strip of Israeli towns on /advanced/ (north on the right, south on the left) and writes it into advanced/index.html
between <!--scene--> and <!--/scene-->. Run from the repo root: python tools/israel_scene.py"""
import re, random
random.seed(4)
W, H, G = 1600, 420, 350                        # G: the ground line
o = []
def add(*s): o.extend(s)
def R(x, y, w, h, f, e=''): add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}"{e}/>')
def P(d, f, e=''): add(f'<path d="{d}" fill="{f}"{e}/>')
def C(x, y, r, f, e=''): add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{f}"{e}/>')
def L(d, c, w, e=''): add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"{e}/>')
def win(x, y, w, h, cols, rows, f, ww=.5, hh=.5, lit='#F5C56B'):
    """windows as one path, with a few lit ones"""
    cw, ch = w / cols, h / rows; a = b = ''
    for i in range(cols):
        for j in range(rows):
            d = f'M{x+cw*i+cw*(1-ww)/2:.1f} {y+ch*j+ch*(1-hh)/2:.1f}h{cw*ww:.1f}v{ch*hh:.1f}h-{cw*ww:.1f}z'
            if random.random() < .12: b += d
            else: a += d
    P(a, f)
    if b: P(b, lit)
def tree(x, y, r=13, f='#4F8A55'): R(x-1.5, y-r, 3, r, '#7A5A3C'); C(x, y-r*1.7, r, f); C(x-r*.35, y-r*2, r*.45, '#6BA56C')
def cypress(x, y, h=44): P(f'M{x} {y-h}q{h*.17:.1f} {h*.5:.1f} {h*.1:.1f} {h}h-{h*.2:.1f}q-{h*.07:.1f} -{h*.5:.1f} {h*.1:.1f} -{h}z', '#2F6B4A')
def palm(x, y, h=56):
    L(f'M{x} {y}q4 -{h*.5:g} 0 -{h}', '#8A6A45', 4)
    for dx, dy in ((-22, 8), (22, 8), (-17, -8), (17, -8), (0, -15)): L(f'M{x} {y-h}q{dx*.5} {dy-9} {dx} {dy}', '#3F8A57', 4.5, ' stroke-linecap="round"')
def flag(x, y, h=30):
    R(x-1, y-h, 2, h, '#6B7A90'); R(x+1, y-h, 24, 16, '#fff'); R(x+1, y-h+2, 24, 2, '#2F5DA8'); R(x+1, y-h+12, 24, 2, '#2F5DA8')
    L(f'M{x+13} {y-h+4.6}l3 5h-6zM{x+13} {y-h+11.2}l3 -5h-6z', '#2F5DA8', .9)
# ---- far land, right to left: Hermon, Galilee, Carmel, plain, Jerusalem hills, desert
P(f'M1330 {G}L1440 150L1480 128L1520 140L1600 190V{G}z', '#A9BFD8'); P('M1440 150L1480 128L1520 140L1541 153L1518 160L1500 151L1482 164L1462 152L1428 168z', '#fff')
P(f'M1230 {G}Q1330 210 1440 236T1600 214V{G}z', '#9CC29A')
P(f'M1020 {G}Q1080 196 1180 190T1380 {G}z', '#7FB08A')
P(f'M300 {G}Q380 220 480 232T690 {G}z', '#C3C79A')
P(f'M0 236Q70 196 140 226T300 250Q360 280 400 {G}H0z', '#E6C48F'); P(f'M0 282Q90 244 190 276T380 {G}H0z', '#D9AE73')

# ---- the north: a Galilee town, stepped houses and a minaret
P(f'M1350 {G}Q1440 262 1600 250V{G}z', '#86B583')
for x, y, w, h, f in ((1556, 246, 44, 50, '#F3E3C8'), (1508, 258, 46, 46, '#FBF3E4'), (1460, 274, 46, 44, '#EAD2AE'), (1584, 290, 40, 60, '#FBF3E4'), (1532, 296, 48, 54, '#F0DCBC'), (1482, 304, 46, 46, '#FBF3E4'), (1436, 312, 42, 38, '#F3E3C8')):
    R(x, y, w, h, f); R(x, y, w, 3, '#CDB48C'); win(x+4, y+8, w-8, h-14, 3, 2, '#6F8CB5', .42, .55); R(x+w*.6, y-9, 9, 9, '#fff'); R(x+w*.2, y-5, 13, 5, '#3C5F92')
R(1418, 226, 13, 124, '#FBF3E4'); R(1413, 244, 23, 6, '#DCC7A0'); P('M1417 226q7.500 -20 15 0z', '#3E8B63'); R(1423.7, 198, 1.8, 14, '#C99A36')
P('M1392 318q21 -30 42 0z', '#3E8B63'); R(1392, 318, 42, 32, '#F0DCBC'); P('M1406 350v-14q7 -10 14 0v14z', '#7A5A3C')
for x in (1378, 1448, 1520, 1592): cypress(x, G, 36)

# ---- Haifa: terraces on the Carmel, a golden dome, and the port
for i in range(6): L(f'M{1176-i*9} {G-28-i*17}h{64+i*4}', '#B9DDB0', 4)
P(f'M1192 {G}L1202 {G-112}h12L1226 {G}z', '#EADFC6')
R(1180, 218, 56, 24, '#FFFDF5'); win(1182, 222, 52, 20, 6, 1, '#9AA9BE', .45, .8, '#9AA9BE'); R(1192, 202, 32, 16, '#FFFDF5'); P('M1194 202q0 -24 14 -28q14 4 14 28z', '#E2AC3A'); R(1207, 166, 2, 9, '#C99A36')
for x, y, w, h in ((1106, 226, 26, 40), (1138, 212, 24, 44), (1252, 238, 28, 44), (1286, 262, 28, 40), (1082, 262, 28, 42), (1120, 278, 30, 40), (1268, 298, 34, 40)):
    R(x, y, w, h, random.choice(('#FBF3E4', '#E9EEF6', '#F3E3C8'))); win(x+2, y+3, w-4, h-6, 3, 4, '#7E97BC')
for x in (1150, 1168, 1244, 1306, 1322): tree(x, G-30 if x < 1200 else G-14, 10)
P(f'M1030 {G}H1130V{G-14}H1030z', '#5C86BE')
for x in (1050, 1092): L(f'M{x} {G-12}V{G-92}M{x+18} {G-12}V{G-92}M{x-30} {G-84}H{x+34}M{x} {G-92}L{x+9} {G-112}L{x-28} {G-84}M{x+9} {G-112}L{x+33} {G-84}M{x} {G-46}h18', '#C4552F', 3.4)
for i, c in enumerate(('#C4552F', '#2F5DA8', '#E0A33A', '#3E8B63', '#2F5DA8', '#C4552F')): R(1034+i % 3*22, G-24-(i//3)*10, 20, 9, c)

# ---- a regional council: fields, water tower, barn and greenhouse
P(f'M800 {G}Q900 300 1030 318V{G}z', '#A9CF8F')
for i, c in enumerate(('#8DBD72', '#DDBB5C', '#8DBD72', '#C9D98B')): P(f'M{846+i*44} {G}L{884+i*36} {315-i*1.2:g}h22L{880+i*44} {G}z', c)
R(962, 236, 5, 100, '#8793A3'); R(990, 236, 5, 100, '#8793A3'); L('M964 300L992 262M992 300L964 262', '#8793A3', 2.5); R(952, 204, 53, 34, '#F2F5FA'); P('M948 204L978 188L1009 204z', '#C4552F'); R(952, 216, 53, 8, '#2F5DA8')
P('M898 338v-32l22 -15l22 15v32z', '#B4502F'); P('M893 308L920 288L947 308L943 312L920 295L897 312z', '#7F351E'); R(911, 316, 18, 22, '#F5E3D0'); L('M911 316l18 22M929 316l-18 22', '#B4502F', 2)
for i in range(3): P(f'M{836+i*20} 338v-10q10 -14 20 0v10z', '#EAF4F6', ' stroke="#9DB9C4" stroke-width="1.5"')
for x in (884, 1012, 1026): cypress(x, 338, 40)
add('<g transform="translate(862 326)">'); R(0, 2, 24, 10, '#3E8B63'); R(12, -8, 12, 11, '#CFE3F0', ' stroke="#3E8B63" stroke-width="2"'); C(5, 14, 4, '#33404F'); C(20, 12, 7, '#33404F'); C(20, 12, 3, '#E0A33A'); add('</g>')

# ---- Tel Aviv and Ramat Gan
def tower(x, y, w, f, g, cols, rows, dark=''):
    R(x, y, w, G-y, f); win(x+3, y+5, w-6, G-y-12, cols, rows, g, .62, .5)
    if dark: R(x+w*.72, y, w*.28, G-y, dark, ' opacity=".18"')
for x, y, w in ((556, 226, 30), (600, 206, 26), (716, 214, 30), (786, 232, 28), (520, 256, 30)): R(x, y, w, G-y, '#B9C9E0'); win(x+2, y+4, w-4, G-y-8, 4, 14, '#D9E4F3', .5, .4, '#FFE9B8')
tower(566, 120, 34, '#5F86BF', '#A9C4E6', 4, 22, '#1E3F78'); tower(606, 138, 36, '#7FA0CF', '#C9DCF2', 4, 20, '#1E3F78'); P(f'M648 {G}V152L684 132V{G}z', '#4A74BD'); win(651, 160, 30, G-168, 4, 19, '#A9C4E6', .62, .5)
# the round tall tower and the bourse
R(732, 70, 38, G-70, '#E9DCC8'); win(734, 80, 34, G-92, 5, 28, '#7E97BC', .6, .5); P('M732 70q19 -16 38 0z', '#C4552F'); R(750, 42, 2.4, 22, '#6B7A90'); R(760, 70, 10, G-70, '#8A6A45', ' opacity=".2"')
P(f'M694 {G}V176L709 160L724 176V{G}z', '#2F5DA8'); win(697, 182, 24, G-190, 3, 17, '#8FB2E0', .6, .5); P('M699 176L709 165L719 176L709 190z', '#DDEBFB')
tower(778, 148, 32, '#8FA9CC', '#DCE8F6', 4, 19, '#1E3F78')
# Bauhaus houses, shore
for x, w, h in ((538, 54, 48), (600, 60, 40), (668, 50, 50), (752, 58, 44)):
    R(x, G-h, w, h, '#FFFDF8'); n = h//14
    for j in range(n): R(x+5, G-h+6+j*14, w*.56, 5, '#6F8CB5'); P(f'M{x+w*.66:g} {G-h+4+j*14}h{w*.24:g}q6 4 0 8h-{w*.24:g}z', '#D8DEE8')
    R(x, G-h, w, 2.5, '#C9CFDA')
for x in (530, 596, 664, 740, 818): palm(x, G, 46)

# ---- Jerusalem: stone, walls, windmill, the string bridge
P(f'M290 {G}Q390 286 530 {G}z', '#D8CFA4')
L(f'M492 {G-6}L468 196', '#F7FAFE', 6, ' stroke-linecap="round"')
for i in range(9): L(f'M{469+i*1.6:.1f} {202+i*9}L{532-i*2} {G-12-i*1.5:.1f}M{469+i*1.6:.1f} {202+i*9}L{440-i*0.4:.1f} {G-10-i*2}', '#DCE6F2', 1.1)
for x, y, w, h in ((300, 280, 34, 48), (338, 262, 38, 60), (380, 274, 36, 54), (420, 284, 34, 44)):
    R(x, y, w, h, random.choice(('#E9D5AC', '#F0E0BE', '#DFC898')))
    for i in range(2):
        for j in range(h//20): xx, yy = x+6+i*(w-20), y+8+j*18; P(f'M{xx} {yy+10}v-6q4 -6 8 0v6z', '#8A6F49')
P('M356 262q10 -14 20 0z', '#C9B078')
R(282, 316, 190, 34, '#D9BF8C')
P('M282 316v-7'+''.join('h7v7h6v-7' for _ in range(14))+'h8v7z', '#D9BF8C'); L('M282 328H472M282 339H472', '#C2A36B', 1.4); P('M366 350v-17q11 -13 22 0v17z', '#7A5A3C')
R(398, 268, 17, 50, '#E6CFA0'); P('M396 268v-7h5v4h4v-4h4v4h4v-4h4v7z', '#E6CFA0'); P('M404 284v-5q2.500 -4 5 0v5z', '#7A5A3C')
P('M306 300l5 -44h18l5 44z', '#F5EAD2'); P('M309 256q11 -16 22 0z', '#6B7A90'); add('<g class="mill">'); L('M320 258L298 236M320 258L342 280M320 258L342 236M320 258L298 280', '#8A6A45', 3); add('</g>')
for x in (290, 352, 480): cypress(x, G, 40)
flag(428, 284, 30)

# ---- the south: a desert city, solar field, camel, and a strip of the Red Sea
P(f'M0 {G}V318Q36 312 66 {G}z', '#4A93C4')
for x, y, w in ((176, 250, 32), (214, 228, 34), (254, 262, 28)): R(x, y, w, G-y, random.choice(('#EBD9BB', '#F3E6CE'))); win(x+3, y+6, w-6, G-y-14, 3, 9, '#9A7B55', .5, .42)
P(f'M130 {G}v-34q18 -16 36 0v34z', '#E7CFA6'); P(f'M141 {G}v-18q7 -9 14 0v18z', '#8A6A45')
for i in range(3): P(f'M{76+i*21} {G-6}l7 -17h17l-7 17z', '#2B4F86', ' stroke="#A9C4E6" stroke-width="1.2"')
for x, h in ((22, 52), (52, 44), (168, 50), (250, 46)): palm(x, G, h)
P('M104 292q2 -13 9 -10q3 -9 9 -8q6 1 7 8q6 0 7 -11q1 -5 8 -3l1 4h-5q-1 16 -9 17v17h-2.500v-16h-14v16h-2.500v-16l-4 -2l-2 8z', '#A87A45')

# ---- city hall, trees, road, bins, traffic
R(0, G, W, 10, '#8FBF7F'); R(0, G+10, W, 8, '#E3DCCF'); R(0, G+18, W, 52, '#56606E'); L(f'M0 {G+44}H{W}', '#F2F0E8', 3, ' stroke-dasharray="26 20"'); R(0, G+66, W, 4, '#E3DCCF')
for x in (834, 1046, 1148, 1358, 270): tree(x, G+3, 9)
for x, c in ((640, '#E8872B'), (655, '#2F5DA8'), (670, '#3E8B63'), (1196, '#E8872B'), (1211, '#2F5DA8')): R(x, G-5, 12, 15, c); R(x-1, G-8, 14, 4, '#33404F')
bus = ('<g class="bus"><rect width="104" height="32" rx="4" fill="#3E8B63"/><path d="M6 6h14v12H6zM24 6h14v12H24zM42 6h14v12H42zM60 6h14v12H60z" fill="#CFE3F0"/><path d="M80 5h20v22H80z" fill="#CFE3F0"/><path d="M0 22h78v3H0z" fill="#F2B24C"/><circle cx="22" cy="33" r="7" fill="#222B36"/><circle cx="82" cy="33" r="7" fill="#222B36"/><circle cx="22" cy="33" r="3" fill="#B9C2CE"/><circle cx="82" cy="33" r="3" fill="#B9C2CE"/></g>')
truck = ('<g class="truck"><path d="M26 2h58l6 26H22z" fill="#F7F9FC" stroke="#9AA9BE" stroke-width="1.500"/><path d="M84 4l12 8v16H88z" fill="#E8872B"/><rect y="8" width="24" height="20" rx="3" fill="#E8872B"/><path d="M3 11h12v8H3z" fill="#CFE3F0"/><path d="M50 8l7 10h-14z" fill="none" stroke="#3E8B63" stroke-width="3"/><circle cx="16" cy="30" r="6.500" fill="#222B36"/><circle cx="76" cy="30" r="6.500" fill="#222B36"/></g>')
add(f'<g transform="translate(0 {G+20})">{bus}</g>', f'<g transform="translate(0 {G+36})">{truck}</g>')
cloud = lambda x, y, k: f'<path transform="translate({x} {y}) scale({k})" d="M0 22q-14 0 -14 -11t15 -10q6 -14 22 -11q14 2 16 13q14 -1 14 9t-13 10z" fill="#fff"/>'
sky = f'<g class="cl1">{cloud(1290, 60, 1.1)}{cloud(880, 96, .9)}{cloud(330, 70, 1.2)}</g><circle cx="168" cy="92" r="30" fill="#F7C566"/>'
svg = f'<svg viewBox="0 0 {W} {H}" aria-hidden="true" preserveAspectRatio="xMidYMax slice">{sky}{"".join(o)}</svg>'
p = 'advanced/index.html'; s = open(p, encoding='utf8').read()
s, n = re.subn(r'(<!--scene-->).*?(<!--/scene-->)', lambda m: m[1] + svg + m[2], s, flags=re.S); assert n == 1
open(p, 'w', encoding='utf8', newline='\n').write(s); print(len(svg) // 1024, 'KB')
