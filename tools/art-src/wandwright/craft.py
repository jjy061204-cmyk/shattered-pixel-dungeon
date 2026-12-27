# 막대 장인(마법사 세 번째 전직, 12-28)의 그림 — 원작 마법 막대 13종의 도트를 자루(베이스)·장식·마법(끝)으로 나눠 짝지음
#   sprites/items_craft.png 1024x432 : 16칸 x 64열. 앞의 1521칸 = 자루 13 x 마법 13 x 장식 9(없음+8) — 번호 자루*117 + 마법*9 + 장식
#                                       25번째 줄부터 부품만 : 자루 13 · 마법 13 (한 줄), 장식 8 (다음 줄)
#   items.png 55줄 15칸 세공 도구 상자, hero_icons 127 전직, talent_icons 484~486 특성
#  차례는 items/wands/WandPart 의 차례와 같음.   python3 craft.py [write] [확인.png]
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
sys.path.insert(0, os.path.join(HERE, '..', 'another'))
KEYS = ['missile', 'fire', 'frost', 'lightning', 'disint', 'prism', 'corrosion', 'earth', 'blast', 'corrupt', 'ward', 'regrow', 'transf']
ORN = ['missile', 'fire', 'lightning', 'earth', 'blast', 'corrupt', 'regrow', 'transf']
H = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + ((int(s[6:8], 16),) if len(s) > 6 else (255,))
SRC = Image.open(A + 'sprites/items.png').convert('RGBA'); raw = lambda k: np.array(SRC.crop((KEYS.index(k) * 16, 13 * 16, KEYS.index(k) * 16 + 16, 14 * 16)))
OUT = (0, 0, 0, 102)
# ── 자루: 대각선 한 줄마다 빛·바탕·그늘 세 칸 (y=5~12, x = 12-y …)
SH = {'missile': '997838 886a2e 634b1c', 'fire': 'ff7667 ea0000 6b0000', 'lightning': 'e6e6e6 b3b3b3 999999', 'disint': '160e2a 000014 000000', 'corrosion': 'b7b0a5 86817e 6a6662', 'earth': '805500 4d3608 33250a',
      'blast': 'e5e5e5 999999 666666', 'corrupt': '464646 2d2d2d 0e0e0e', 'ward': 'b7b0a5 86817e 6a6662', 'regrow': 'b8e5a1 7cc576 598059', 'transf': 'cc3d6d 9e005d 661f48'}
def shaft(k):
    p = {}
    for y in range(4, 13):
        x0 = 12 - y; c = [H(s) for s in SH[k].split()] if k in SH else None
        if k == 'frost': src = raw(k); c = [tuple(src[min(y, 11), 12 - min(y, 11) + j]) for j in range(3)] if y > 4 else [H('28c2c2'), H('26b5b5'), H('24abab')]
        if k == 'prism': src = raw(k); yy = max(y, 5); c = [tuple(src[yy, 12 - yy + j]) for j in range(3)] if yy < 12 else [tuple(src[11, 1 + j]) for j in range(3)]
        if k == 'blast' and y in (6, 9): c = [H('b0b0b0'), H('4c4c4c'), H('333333')]
        if k == 'corrupt' and y in (6, 9, 11): c = [H('2d2d2d'), H('0e0e0e'), H('1e1e1e')]
        if k == 'ward' and y in (11, 12): c = [H('fdfdfe'), H('b3a0eb'), H('a188eb')]
        if k == 'earth' and y in (7,): c = [H('9a6c14'), H('4d3608'), H('33250a')]
        for j in range(3):
            if x0 + j >= 1: p[(x0 + j, y)] = c[j]
    return p
# ── 끝(마법): y=0~4 줄. L·D는 자루의 빛·그늘을 따름
def rows(s, pal):
    p = {}
    for y, r in enumerate(s):
        for x, c in enumerate(r):
            if c in pal: p[(x + 7, y)] = pal[c]
    return p
def tip(k, base):
    L, D = [H(s) for s in SH.get(base, '2edbdb 24abab 1d8c8c' if base == 'frost' else 'e6e6e6 cccccc a0a0a0').split()][::2]
    if k == 'missile': return rows(['.......', '...LLL.', '..LwrD.', '..LrRD.'], dict(L=L, D=D, w=H('ffffff'), r=H('ff0000'), R=H('790000')))
    if k == 'fire': return rows(['....y..', '...aoa.', '..awrd.', '..ared.'], dict(a=H('ff7667'), w=H('ffffff'), r=H('ff0000'), d=H('6b0000'), e=H('a00000'), y=H('ffd24a'), o=H('ff9a3c')))
    if k == 'frost': return rows(['.......', '...aa..', '..abcd.', '..eced.', '....ed.'], dict(a=H('2edbdb'), b=H('9cffff'), c=H('2bcfcf'), d=H('26b8b8'), e=H('28c2c2')))
    if k == 'lightning': src = raw(k); return {(x, y): tuple(src[y, x]) for y in range(1, 6) for x in range(8, 14) if tuple(src[y, x]) != OUT and src[y, x, 3] and (x, y) not in ((8, 4), (8, 5), (9, 5))}
    if k == 'disint': return rows(['.......', '....ab.', '...cde.', '..feg..', '..gi...'], dict(a=H('9a7ce0'), b=H('5a45a0'), c=H('745bc4'), d=H('47366d'), e=H('342853'), f=H('5d478f'), g=H('342853'), i=H('110b20')))
    if k == 'prism': return rows(['.....p.', '....ywb', '...rwwb', '..rywb.', '..og...'], dict(w=H('ffffffe8'), p=H('f0c8ffd0'), y=H('fff4b0e0'), b=H('a8d4ffe0'), r=H('ffb0b8e0'), o=H('ffd8a8d8'), g=H('b8f8c8d8')))
    if k == 'corrosion': return rows(['.......', '....ab.', '...cde.', '..ghi..', '..jk...'], dict(a=H('ab653f'), b=H('ce7a4c'), c=H('da8252'), d=H('ba6e44'), e=H('b76c43'), g=H('ca794c'), h=H('f0a068'), i=H('a5623d'), j=H('955837'), k=H('c57549')))
    if k == 'earth': return rows(['....a..', '...aym.', '..aymd.', '..mdYd.', '...md..'], dict(a=H('9a6c14'), y=H('fff568'), Y=H('aba000'), m=H('805500'), d=H('4d3608')))
    if k == 'blast': return rows(['.......', '...aa..', '..abac.', '..aaac.', '...cc..'], dict(a=H('1a1a1a'), b=H('fefefe'), c=H('000000')))
    if k == 'corrupt': return rows(['....s..', '...vVs.', '..vwVk.', '..Vvsk.', '...kk..'], dict(v=H('8a3cc8'), V=H('4a1870'), w=H('e0a8ff'), k=H('140820'), s=H('2a1040')))
    if k == 'ward': src = raw(k); return {(x, y): tuple(src[y, x]) for y in range(1, 6) for x in range(9, 14) if tuple(src[y, x]) != OUT and src[y, x, 3]}
    if k == 'regrow': return rows(['.....l.', '.lm.lm.', '..md.m.', '..lmd..', '..md...'], dict(l=H('d4f8a4'), m=H('6cc060'), d=H('3c8040')))
    if k == 'transf': return rows(['.......', '...aaa.', '..awkd.', '..akKd.'], dict(a=H('cc3d6d'), w=H('ffffff'), k=H('2f2f2f'), K=H('000000'), d=H('661f48')))
# ── 장식: 자루를 감는 띠
BAND = {'missile': ((4, 7, 10), 'ffffff b8cccc 808080'), 'fire': ((4, 6, 8, 10), 'ffff58 c8b600 807500'), 'lightning': ((5, 8), 'ffc850 d08020 804808'), 'earth': ((5, 9, 10), 'fff568 aba000 80791a'),
        'blast': ((4, 5, 10), 'ffe890 c89c30 80601a'), 'regrow': ((5, 8, 11), 'e4ffb8 5cb04c 2a6a34'), 'transf': ((4, 7, 10), 'ffd24a e0305c 8a1c3c')}
def ornament(k):
    p = {}
    if k in BAND:
        ys, c = BAND[k]; c = [H(s) for s in c.split()]
        for y in ys:
            for j in range(3):
                if 12 - y + j >= 1: p[(12 - y + j, y)] = c[j]
        if k == 'lightning': p[(6, 4)] = p[(5, 7)] = c[0]; p[(10, 6)] = p[(7, 9)] = c[2]              # 바깥으로 휘어 나온 지침 끝
        if k == 'regrow': p[(6, 4)] = p[(3, 7)] = c[0]; p[(7, 9)] = c[2]                               # 새긴 잎
    if k == 'corrupt':                                                                                # 자루에 매단 작은 해골
        for (y, r) in enumerate(['wwg', 'kwk', '.g.']):
            for x, c in enumerate(r):
                if c != '.': p[(x + 5, y + 6)] = {'w': H('ffffff'), 'g': H('bfbfbf'), 'k': H('000000')}[c]
        p[(4, 7)] = H('ffffff'); p[(8, 7)] = H('bfbfbf')
    return p
def finish(p):
    o = np.zeros((16, 16, 4), np.uint8)
    for (x, y), c in p.items():
        if 0 <= x < 14 and 0 <= y < 14: o[y, x] = c
    m = o[..., 3] > 0; d = np.zeros_like(m)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): d |= np.roll(np.roll(m, dy, 0), dx, 1) & (np.abs(np.arange(16) - 6.5) < 7)[None] & (np.abs(np.arange(16) - 6.5) < 7)[:, None]
    o[d & ~m] = OUT; return o
def wand(b, m, orn):
    p = shaft(b)
    if m == 'ward': p = {q: c for q, c in p.items() if q[1] > 5 or (q[1] == 5 and q[0] == 7)}; p[(7, 5)] = p.get((7, 5), H('fdfdfe'))      # 보석이 자루 위에 떠 있음
    p.update(ornament(orn) if orn else {})
    if m == 'ward': p = {q: c for q, c in p.items() if not (q[1] <= 5 and q[0] >= 8)}
    p.update(tip(m, b)); return finish(p)
def part_base(k): return finish(shaft(k))
def part_tip(k): return finish({(x - 4, y + 4): c for (x, y), c in tip(k, 'corrosion').items()})
def part_orn(k):
    g = {q: (120, 116, 110, 70) for q in shaft('corrosion')}; g.update(ornament(k)); return finish(g)

def main():
    o = np.zeros((432, 1024, 4), np.uint8); cell = lambda i, im: o.__setitem__((slice(i // 64 * 16, i // 64 * 16 + 16), slice(i % 64 * 16, i % 64 * 16 + 16)), im)
    for b, B in enumerate(KEYS):
        for m, M in enumerate(KEYS):
            for r in range(9): cell(b * 117 + m * 9 + r, wand(B, M, ORN[r - 1] if r else None))
    for i, k in enumerate(KEYS): cell(24 * 64 + i, part_base(k)); cell(24 * 64 + 13 + i, part_tip(k))
    for i, k in enumerate(ORN): cell(25 * 64 + i, part_orn(k))
    from icons8 import paint, framed, star, arc, sword
    P = lambda m, pts: (m, 'poly', pts); LN = lambda m, *p, w=1.: (m, 'line', list(p), w)
    kit = paint([P('mud', [(1.2, 6.2), (14.8, 6.2), (14.8, 14.6), (1.2, 14.6)]), P('wood', [(1.2, 6.2), (14.8, 6.2), (14.8, 9.2), (1.2, 9.2)]), LN('gold', (6, 9.2), (10, 9.2), w=2.2), LN('wood', (3.4, 7), (6.2, 1.6), w=1.9), P('red', star(6.8, 1.9, 1.9, 1.2, 4)), LN('steel', (12.6, 7), (10.4, 1.2), w=1.7), LN('ice', (8.8, 7), (8.6, 3.6), w=1.7)])
    hero = framed([LN('wood', (3.4, 12.8), (10.2, 6), w=2.4), P('arc', star(11.8, 4.2, 3.4, 1.9, 4)), LN('gold', (5.2, 8.4), (8.0, 11.2), w=1.5), P('hot', star(4, 4.2, 1.9, .7, 4))], (40, 34, 74))
    tal = [paint([LN('wood', (2.6, 13.6), (11.6, 4.6), w=2.6), LN('gold', (3.6, 9.2), (7.2, 12.8), w=1.9), LN('rose', (6.8, 6), (10.4, 9.6), w=1.9), P('white', star(12.4, 3.6, 2.8, 1.2, 4))]),
           paint([LN('wood', (2.6, 13), (6.8, 5.6), w=2.), P('fire', star(7.2, 4.6, 2.5, 1.4, 4)), LN('steel', (9.2, 13), (13.4, 5.6), w=2.), P('arc', star(13.4, 4.6, 2.5, 1.4, 4)), P('hot', arc(8, 9.6, 6.2, 200, 340, 1.7))]),
           paint([P('mud', [(1.4, 9.4), (14.6, 9.4), (13.4, 15), (2.6, 15)]), LN('ice', (4.6, 9.6), (6.6, 4.4), w=1.9), LN('wood', (8.6, 9.6), (9.4, 3.2), w=1.9), P('rose', star(12.2, 6.4, 2.5, 1.6, 4)), P('hot', star(3, 3.4, 2.2, .8, 4))])]
    if 'write' in sys.argv:
        Image.fromarray(o).save(A + 'sprites/items_craft.png')
        def paste(f, x, y, t): im = Image.open(A + f).convert('RGBA'); im.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); im.alpha_composite(t, (x, y)); im.save(A + f)
        paste('sprites/items.png', 14 * 16, 54 * 16, kit); paste('interfaces/hero_icons.png', 127 % 8 * 16, 127 // 8 * 16, hero)
        for j, t in enumerate(tal): paste('interfaces/talent_icons.png', (484 + j) % 32 * 16, (484 + j) // 32 * 16, t)
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            W = Image.new('RGBA', (17 * 16, 17 * 18), (74, 70, 64, 255)); im = Image.fromarray(o)
            for b in range(13):
                W.alpha_composite(Image.fromarray(part_base(KEYS[b])), (0, 17 * b + 17)); W.alpha_composite(Image.fromarray(part_tip(KEYS[b])), (17 * b + 17, 0))
                for m in range(13): i = b * 117 + m * 9 + (b * 3 + m) % 9; W.alpha_composite(im.crop((i % 64 * 16, i // 64 * 16, i % 64 * 16 + 16, i // 64 * 16 + 16)), (17 * m + 17, 17 * b + 17))
            for i, k in enumerate(ORN): W.alpha_composite(Image.fromarray(part_orn(k)), (17 * i + 17, 17 * 14 + 4)); W.alpha_composite(Image.fromarray(wand('corrosion', 'missile', k)), (17 * i + 17, 17 * 15 + 4))
            for i, t in enumerate([kit, hero] + tal): W.alpha_composite(t, (17 * i + 17 * 10, 17 * 15 + 4))
            W.resize((W.width * 5, W.height * 5), 0).save(a)
main()
