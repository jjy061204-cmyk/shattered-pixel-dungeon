# 기사단장의 네 번째 유파 '서부 쌍검술' 아이콘 (12-26): hero_icons 187(전직)·188~190(가위 베기·칼날 던지기·회오리 베기), talent_icons 481~483(양손의 조율·공명하는 칼날·되돌아오는 칼날)
#  python3 twin_icons.py [확인.png] [write]
import os, sys
from PIL import Image
from icons8 import *
import icons8
icons8.PAL['sea'] = ((6, 44, 54), (24, 124, 132), (70, 196, 188), (196, 252, 240))
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces')
def line(m, *p, w=1.0): return (m, 'line', list(p), w)
def poly(m, *p): return (m, 'poly', list(p))
def P(m, pts): return (m, 'poly', pts)
def ell(m, x0, y0, x1, y1): return (m, 'ell', [(x0, y0), (x1, y1)])
HERO = {
 188: sword((12.6, 0.8), (4.8, 11), mat='steel', grip='sea', w=2.0, gw=4.2) + sword((3.4, 0.8), (11.2, 11), mat='sea', grip='gold', w=2.0, gw=4.2) + [P('white', star(8, 6.6, 3.2, 1.1, 4))],
 189: [P('sea', arc(8, 8, 7.6, 150, 262, 2.2)), P('sea', arc(8, 8, 7.6, -30, 82, 2.2))] + sword((13.4, 2.6), (5.8, 10.2), w=2.2, gw=4.6),
 190: [P('sea', arc(8, 8, 7.8, -128, 26, 3.4)), P('steel', arc(8, 8, 7.8, 52, 206, 3.4)), P('white', star(8, 8, 3.6, 1.2, 4))],
}
FRAMED = {187: ((14, 56, 70), sword((2.4, 1.6), (6.2, 11.2), mat='steel', grip='gold', w=2.0, gw=4.0, hl=2.8) + sword((13.6, 1.6), (9.8, 11.2), mat='sea', grip='gold', w=2.0, gw=4.0, hl=2.8))}
TAL = {
 481: sword((4.6, 0.8), (4.6, 10.8), w=2.2, gw=5) + sword((11.4, 6), (11.4, 11.4), mat='sea', w=2.2, gw=5) + [poly('hot', (11.4, 0.4), (14.6, 4.2), (8.2, 4.2))],
 482: sword((3.4, 1.4), (3.4, 11), w=2.0, gw=4.4) + sword((12.6, 1.4), (12.6, 11), mat='sea', w=2.0, gw=4.4) + [P('hot', star(8, 6.4, 3.8, 1.4, 4))],
 483: sword((11.8, 1.4), (4.6, 8.6), w=2.1, gw=4.6) + [P('sea', arc(8.4, 8.4, 6.8, -10, 130, 2.4, False)), poly('sea', (5.6, 10.6), (5, 15.8), (1.4, 12))],
}
def main():
    tiles = [(i, paint(s)) for i, s in HERO.items()] + [(i, framed(s, bg)) for i, (bg, s) in FRAMED.items()]; tals = [(i, paint(s)) for i, s in TAL.items()]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            L = [t for _, t in tiles + tals]; o = Image.new('RGBA', (18 * len(L), 18), (60, 62, 70, 255)); [o.alpha_composite(t, (18 * j + 1, 1)) for j, t in enumerate(L)]; o.resize((o.width * 12, o.height * 12), 0).save(a)
    if 'write' not in sys.argv: return
    for f, c, L in (('hero_icons', 8, tiles), ('talent_icons', 32, tals)):
        p = os.path.join(UI, f + '.png'); im = Image.open(p).convert('RGBA')
        for i, t in L: x, y = i % c * 16, i // c * 16; im.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); im.alpha_composite(t, (x, y))
        im.save(p)
main()
