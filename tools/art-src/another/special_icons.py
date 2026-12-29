# 특수 전직 검성·대마법사의 아이콘 (12-29): hero_icons 204(검성)·205~208(검막·심검·파공참·만검귀종)·209(대마법사),
#  talent_icons 505~507(무극의 응수·겹겹의 검막·검의 극의)·508~510(원소의 공명·흐르는 술식·만상의 극의), 버프 128 실린 마력(127은 '아이콘 없음' 자리라 옮김)·129 원소 구슬
#  python3 special_icons.py [확인.png] [write]
import os, sys
from PIL import Image
from icons8 import *
import icons8
icons8.PAL['saint'] = ((16, 34, 84), (70, 128, 214), (150, 206, 255), (240, 250, 255)); icons8.PAL['prism'] = ((44, 20, 70), (170, 96, 208), (246, 176, 176), (255, 246, 208)); icons8.PAL['sun'] = ((92, 40, 6), (232, 138, 26), (255, 196, 58), (255, 244, 176))
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets')
def P(m, pts): return (m, 'poly', pts)
def line(m, *p, w=1.0): return (m, 'line', list(p), w)
def ell(m, x, y, r): return (m, 'ell', [(x - r, y - r), (x + r, y + r)])
def at(r, d, cx=8, cy=8): a = math.radians(d); return (cx + r * math.cos(a), cy + r * math.sin(a))
def lsw(tip, hilt, **k): return sword(tip, hilt, mat=k.get('mat', 'saint'), w=k.get('w', 2.4), gw=k.get('gw', 5), hl=k.get('hl', 2.4))
FIVE = ('fire', 'gold', 'teal', 'arc', 'violet')
def orbs(r, z, off=-90, mats=FIVE): return [ell(m, *at(r, off + 72 * j), z) for j, m in enumerate(mats)]
HERO = {
 205: [P('arc2', arc(8, 8, 7.8, 0, 359, 1.9, False))] + [P('white', arc(8, 8, 7.8, a, a + 70, 2.0)) for a in (-60, 60, 180)] + lsw((8, 2.9), (8, 9.4), w=2.4, gw=5, hl=2.2),
 206: [P('saint', [(.4, 8), (4, 4), (8, 2.6), (12, 4), (15.6, 8), (12, 12), (8, 13.4), (4, 12)]), P('white', [(2.8, 8), (5.4, 5.6), (8, 4.8), (10.6, 5.6), (13.2, 8), (10.6, 10.4), (8, 11.2), (5.4, 10.4)]), ell('arc2', 8, 8, 3.1), line('white', (8, 4.6), (8, 11.4), w=1.1)],
 207: [P('saint', arc(3.4, 12.6, 13, -92, 2, 5.4)), P('white', arc(3.4, 12.6, 9.4, -84, -6, 1.5)), line('arc', (1.2, 9.2), (3.4, 7), w=1.0), line('arc', (3.6, 12.4), (6.6, 9.4), w=1.0), line('arc', (6.8, 14.8), (9, 12.6), w=1.0)],
 208: lsw((3, 11.6), (3, 4.6), w=1.9, gw=4, hl=2) + lsw((13, 11.6), (13, 4.6), w=1.9, gw=4, hl=2) + lsw((8, 14.8), (8, 5.4), w=2.8, gw=5.6, hl=2.8),
}
FRAMED = {204: ((28, 48, 96), [P('gold', arc(8, 8.4, 7.4, 112, 236, 2.2)), P('gold', arc(8, 8.4, 7.4, -56, 68, 2.2))] + lsw((8, .4), (8, 10.4), w=3.2, gw=6.4, hl=3)),
          209: ((58, 34, 78), [P('prism', star(8, 8, 5.4, 2.4, 5))] + orbs(5.9, 1.9) + [ell('white', 8, 8, 1.5)])}
TAL = {
 505: [line('red', (15, 1.2), (8.6, 7.6), w=2.0)] + lsw((9.4, 6.4), (3.4, 12.4), w=2.4, gw=5, hl=2.6) + [P('sun', star(9.2, 6.6, 4.6, 1.3, 4, -45)), P('white', star(9.2, 6.6, 2.2, .9, 4, -45))],
 506: [P('arc2', shield(8, 8.2, 14.6, 15))] + lsw((3.8, 3.2), (3.8, 9), w=1.7, gw=3.4, hl=1.6) + lsw((12.2, 3.2), (12.2, 9), w=1.7, gw=3.4, hl=1.6) + lsw((8, 2.4), (8, 11), w=2.2, gw=4.2, hl=2.2),
 507: [P('gold', star(8, 7.6, 7.8, 3.6, 8))] + lsw((8, 1.6), (8, 11), w=2.6, gw=6, hl=2.8),
 508: orbs(5.6, 2.3) + [P('white', star(8, 8, 3.8, 1.3, 4))],
 509: [P('fire', arc(8, 8, 7.4, 100, 262, 2.8, False)), P('arc', arc(8, 8, 7.4, -80, 82, 2.8, False)), P('fire', [(6.2, .4), (6.2, 5.6), (10.6, 2.8)]), P('arc', [(9.8, 15.6), (9.8, 10.4), (5.4, 13.2)]), ell('gold', 8, 8, 2.3)],
 510: [P(m, [at(3, -90 + 72 * j - 26), at(7.9, -90 + 72 * j), at(3, -90 + 72 * j + 26)]) for j, m in enumerate(FIVE)] + [ell('prism', 8, 8, 3.7), ell('white', 8, 8, 1.8)],
}
LARGE = {128: [P('red', star(8, 8, 7.4, 2.9, 4)), P('white', star(8, 8, 4, 1.7, 4))], 129: orbs(5.4, 2.1) + [ell('white', 8, 8, 1.8)]}
C = {'.': None, 'B': (246, 98, 144), 'b': (200, 44, 96), 'W': (255, 255, 255), 'r': (246, 128, 36), 'y': (255, 212, 64), 'g': (52, 200, 170), 'a': (104, 186, 252), 'v': (170, 130, 240)}
SMALL = {128: ['...B...', '...B...', '..BWB..', 'BBWWWBb', '..BWb..', '...b...', '...b...'], 129: ['..rr...', '..rr...', 'vv...yy', 'vv.W.yy', '.......', '.aa.gg.', '.aa.gg.']}
def grid(g): im = Image.new('RGBA', (7, 7), (0, 0, 0, 0)); [im.putpixel((x, y), C[ch] + (255,)) for y, r in enumerate(g) for x, ch in enumerate(r) if C[ch]]; return im
def main():
    big = [(i, framed(s, bg)) for i, (bg, s) in FRAMED.items()] + [(i, paint(s, True)) for i, s in HERO.items()]; tal = [(i, paint(s, True)) for i, s in TAL.items()]; lar = [(i, paint(s, False)) for i, s in LARGE.items()]; sm = [(i, grid(g)) for i, g in SMALL.items()]
    #배틀메이지의 버프 아이콘은 원래 그림(127번 칸)을 그대로 옮김
    for L, f, c, z in ((lar, 'large_buffs', 16, 16), (sm, 'buffs', 18, 7)):
        im = Image.open(os.path.join(A, 'interfaces', f + '.png')).convert('RGBA'); x, y = 127 % c * z, 127 // c * z; t = im.crop((x, y, x + z, y + z))
        if t.getbbox(): L[0] = (128, t)
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            o = Image.new('RGBA', (720, 210), (58, 58, 70, 255)); x = y = 4
            for k, (i, t) in enumerate(big + tal + lar + sm): o.alpha_composite(t.resize((64, 64), 0), (4 + k % 10 * 70, 4 + k // 10 * 100))
            o.save(a)
    if 'write' not in sys.argv: return
    for f, L, c, w, h in (('interfaces/hero_icons', big, 8, 16, 16), ('interfaces/talent_icons', tal, 32, 16, 16), ('interfaces/large_buffs', lar, 16, 16, 256), ('interfaces/buffs', sm, 18, 7, 64)):
        p = os.path.join(A, f + '.png'); im = Image.open(p).convert('RGBA')
        if 'buffs' in f and im.height < h: q = Image.new('RGBA', (im.width, h), (0, 0, 0, 0)); q.paste(im, (0, 0)); im = q
        for i, t in L: x, y = i % c * w, i // c * w; im.paste((0, 0, 0, 0), (x, y, x + w, y + w)); im.alpha_composite(t, (x, y))
        if 'buffs' in f: x, y = 127 % c * w, 127 // c * w; im.paste((0, 0, 0, 0), (x, y, x + w, y + w))
        im.save(p)
main()
