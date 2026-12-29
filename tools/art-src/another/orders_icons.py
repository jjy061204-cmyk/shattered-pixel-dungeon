# 월광학파·태양학파·배틀메이지의 아이콘 (12-29): hero_icons 201~203(전직), 버프 121~127(달 넷·작은 태양·흑점·실린 마력), 피해 숫자 옆 아이콘 93 달·94 태양
#  python3 orders_icons.py [확인.png] [write]
import os, sys
from PIL import Image
from icons8 import *
import icons8
icons8.PAL['moon'] = ((30, 36, 72), (130, 146, 190), (206, 214, 236), (255, 251, 232)); icons8.PAL['mdim'] = ((18, 22, 48), (40, 48, 88), (56, 66, 112), (78, 90, 140))
icons8.PAL['sun'] = ((92, 40, 6), (232, 138, 26), (255, 196, 58), (255, 244, 176)); icons8.PAL['bat'] = ((70, 8, 34), (200, 44, 96), (246, 98, 144), (255, 196, 214)); icons8.PAL['soot'] = ((14, 6, 6), (40, 16, 12), (66, 26, 16), (108, 44, 20))
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets')
def ell(m, x, y, r): return (m, 'ell', [(x - r, y - r), (x + r, y + r)])
def P(m, pts): return (m, 'poly', pts)
def cres(m, x, y, r, off): return [ell(m, x, y, r), (None, 'ell', [(x + off - r * .86, y - off * .5 - r * .86), (x + off + r * .86, y - off * .5 + r * .86)])]
def rays(m, x, y, n, r0, r1, w): return [P(m, [(x + r0 * math.cos(a - w), y + r0 * math.sin(a - w)), (x + r1 * math.cos(a), y + r1 * math.sin(a)), (x + r0 * math.cos(a + w), y + r0 * math.sin(a + w))]) for a in [i * 2 * math.pi / n - math.pi / 2 for i in range(n)]]
HERO = {
 201: ((20, 24, 58), cres('moon', 7.4, 8.4, 6.6, 4.4) + [P('moon', star(12.6, 4, 2.6, .8, 4)), P('moon', star(12.2, 10.6, 1.8, .6, 4))]),
 202: ((96, 44, 12), rays('sun', 8, 8, 8, 5, 8, .34) + [ell('sun', 8, 8, 4.7)]),
 203: ((64, 14, 36), [P('paper', [(1.6, 6), (8, 7.4), (14.4, 6), (14.4, 14), (8, 15.4), (1.6, 14)]), P('wood', [(7.4, 7.2), (8.6, 7.2), (8.6, 15.2), (7.4, 15.2)])] + sword((13.8, .8), (5.6, 9), mat='bat', w=2.6, gw=5.6, hl=2.8)),
}
def half(m, d): return [ell('mdim', 8, 8, 6.4)] + d
LARGE = {
 121: half(0, [P('moon', [(8 + 6.4 * math.cos(v), 8 + 6.4 * math.sin(v)) for v in [(-90 + 18 * i) * math.pi / 180 for i in range(11)]] + [(8 + 2.6 * math.cos(v), 8 + 6.4 * math.sin(v)) for v in [(90 - 18 * i) * math.pi / 180 for i in range(11)]])]),
 122: half(0, [P('moon', [(8 + 6.4 * math.cos(v), 8 + 6.4 * math.sin(v)) for v in [(-90 + 18 * i) * math.pi / 180 for i in range(11)]])]),
 123: [ell('moon', 8, 8, 6.4), ell('mdim', 6.2, 6.6, 1.1), ell('mdim', 9.8, 9.4, 1.4), ell('mdim', 7, 11, .9)],
 124: half(0, [P('moon', [(8 - 6.4 * math.cos(v), 8 + 6.4 * math.sin(v)) for v in [(-90 + 18 * i) * math.pi / 180 for i in range(11)]] + [(8 - 4 * math.cos(v), 8 + 6.4 * math.sin(v)) for v in [(90 - 18 * i) * math.pi / 180 for i in range(11)]])]),
 125: rays('sun', 8, 8, 8, 4.8, 7.8, .34) + [ell('sun', 8, 8, 4.4)],
 126: rays('sun', 8, 8, 10, 5.4, 7.8, .26) + [ell('sun', 8, 8, 5.6), ell('soot', 8, 8, 4.2)],
 127: [P('bat', star(8, 8, 7.4, 2.9, 4)), P('white', star(8, 8, 4, 1.7, 4))],
}
C = {'.': None, 'M': (255, 251, 232), 'm': (196, 206, 232), 'd': (56, 66, 112), 'S': (255, 244, 176), 's': (255, 196, 58), 'o': (232, 138, 26), 'k': (40, 16, 12), 'B': (246, 98, 144), 'b': (200, 44, 96), 'W': (255, 255, 255), '#': (0, 0, 0)}
SMALL = {
 121: ['..dmM..', '.dddmM.', 'dddddMM', 'dddddMM', 'dddddMM', '.dddmM.', '..dmM..'],
 122: ['..dMM..', '.ddMMM.', 'dddMMMM', 'dddMMMm', 'dddMMMm', '.ddMMm.', '..dmm..'],
 123: ['..MMM..', '.MMMMM.', 'MMmMMMM', 'MMMMMMm', 'MMMMmMm', '.MmMMm.', '..mmm..'],
 124: ['..Mdd..', '.Mdddd.', 'mMddddd', 'mdddddd', 'mMddddd', '.Mdddd.', '..Mdd..'],
 125: ['o..s..o', '..sSs..', '.sSSSs.', 'sSSSSss', '.sSSso.', '..sso..', 'o..o..o'],
 126: ['o.sss.o', '.skkks.', 'skkkkks', 'skkkkko', 'skkkkko', '.okkko.', 'o.ooo.o'],
 127: ['...B...', '...B...', '..BWB..', 'BBWWWBb', '..BWb..', '...b...', '...b...'],
}
TEXT = {
 93: ['..###..', '.#MM##.', '#Mm#...', '#Mm#.#.', '#Mm###.', '#mMmm#.', '.#mm##.', '..###..'],
 94: ['.#.#.#.', '#s#s#s#', '.#sSs#.', '#sSSSs#', '.#sSo#.', '#s#o#o#', '.#.#.#.', '.......'],
}
def grid(g): im = Image.new('RGBA', (len(g[0]), len(g)), (0, 0, 0, 0)); [im.putpixel((x, y), C[ch] + (255,)) for y, r in enumerate(g) for x, ch in enumerate(r) if C[ch] is not None]; return im
def main():
    big = [(i, framed(s, bg)) for i, (bg, s) in HERO.items()]; lar = [(i, paint(s, False)) for i, s in LARGE.items()]; sm = [(i, grid(g)) for i, g in SMALL.items()]; tx = [(i, grid(g)) for i, g in TEXT.items()]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            o = Image.new('RGBA', (720, 210), (58, 58, 70, 255)); x = 4
            for i, t in big + lar: o.alpha_composite(t.resize((64, 64), 0), (x, 4)); x += 70
            x = 4
            for i, t in sm + tx: o.alpha_composite(t.resize((t.width * 10, t.height * 10), 0), (x, 90)); x += 78
            o.save(a)
    if 'write' not in sys.argv: return
    for f, L, c, w, h in (('interfaces/hero_icons', big, 8, 16, 16), ('interfaces/large_buffs', lar, 16, 16, 16), ('interfaces/buffs', sm, 18, 7, 7), ('effects/text_icons', tx, 18, 7, 8)):
        p = os.path.join(A, f + '.png'); im = Image.open(p).convert('RGBA')
        for i, t in L: x, y = i % c * w, i // c * h; im.paste((0, 0, 0, 0), (x, y, x + w, y + h)); im.alpha_composite(t, (x, y))
        im.save(p)
main()
