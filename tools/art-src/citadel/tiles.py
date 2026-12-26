"""왕도 타일 (environment/tiles_citadel.png) — 원작 감옥 시트의 짜임(벽·문·물가·겹)을 그대로 두고 빛깔을 낮의 거리로 옮긴 것.
 바닥 = 감옥 돌바닥을 밝은 자갈길로, 통·널빤지 = 원작 하수도, 꽃덤불·풀 = 원작 드워프 도시, 석상·문 = 원작 감옥
 새로 찍은 것은 집뿐: 벽 앞면(돌 기단·회벽·나무 기둥·창)과 벽 윗면의 검은 자리를 채운 기와
 python3 tiles.py [write] [확인.png] — 확인 그림은 CitadelMaps 의 배치를 원작 겹 규칙대로 붙인 것"""
import os, re, sys
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../'); E = R + 'core/src/main/assets/environment/'
def load(n): return Image.open(E + n).convert('RGBA')
P, S, C = load('tiles_prison.png'), load('tiles_sewers.png'), load('tiles_city.png')
T = lambda im, c, r: im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
lum = lambda p: (p[0] * 3 + p[1] * 6 + p[2]) / 10
def lerp(ramp, t):
    t = max(0, min(.9999, t)) * (len(ramp) - 1); i = int(t); f = t - i
    return tuple(round(a + (b - a) * f) for a, b in zip(ramp[i], ramp[i + 1]))
h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
ROAD = [h(x) for x in ('55504c', '6a645e', '877f74', '9a9184', 'aaa192')]
STONE = [h(x) for x in ('4a4640', '6c665c', '938b7c', 'b5ab98', 'd2c8b2')]
RED = [h(x) for x in ('5a2620', '7a352a', '9c4a36', 'b86246', 'd0805c')]
SLATE = [h(x) for x in ('27344a', '38495f', '4d627a', '667d94', '869cb0')]
STRAW = [h(x) for x in ('5a4524', '7a6034', '9c7e48', 'b8995e', 'd0b47a')]
PLASTER = [h(x) for x in ('b09c78', 'cbb890', 'ddcca6', 'e9dcbc')]
WOOD = [h(x) for x in ('3a2618', '543822', '6e4a2c', '8a6240')]
floorset = {p[:3] for c in (0, 6, 12) for p in set(T(P, c, 0).getdata()) if p[3]}
fl, fh = min(map(lum, floorset)), max(map(lum, floorset))
wallset = {p[:3] for p in set(T(P, 0, 3).getdata()) | set(T(P, 0, 5).getdata()) | set(T(P, 3, 9).getdata()) | set(T(P, 15, 9).getdata()) if p[3] and p[:3] != (0, 0, 0)}
road = lambda p: lerp(ROAD, (lum(p) - fl) / (fh - fl) * .95)
stone = lambda p: lerp(STONE, (lum(p) - 45) / 150)

def shingle(x, y, ramp):
    r = y // 4; k = y % 4; xx = (x + (r % 2) * 2) % 4                       # 네 칸 폭 기와, 줄마다 반 칸 엇갈림
    v = (.62, .5, .42, .12)[k] - (.18 if xx == 3 and k < 3 else 0) + (.1 if xx == 0 and k == 0 else 0)
    if ((x // 4) * 7 + r * 5) % 11 == 0: v += .1
    return lerp(ramp, v) + (255,)
def roofed(im, ramp):                                                       # 검은 자리 = 기와, 돌 테두리 = 처마
    o = im.copy(); px = o.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if not p[3]: continue
            if p[:3] == (0, 0, 0): px[x, y] = shingle(x, y, ramp)
            else: px[x, y] = lerp(ramp, .28 + (lum(p) - 45) / 150 * .72) + (p[3],)
    return o
def front(kind, open_r, open_l, alt):                                       # 집 앞면
    o = Image.new('RGBA', (16, 16)); px = o.load()
    for y in range(16):
        for x in range(16):
            if y < 2: c = lerp(STRAW if kind == 'shop' else STONE, .8 - y * .3)
            elif y == 2: c = WOOD[0]
            elif y < 12:
                c = lerp(PLASTER, .72 + (.12 if (x * 5 + y * 3 + alt * 7) % 13 == 0 else 0) - (.14 if (x * 3 + y * 7 + alt * 5) % 11 == 0 else 0) - (.4 if y == 3 else 0))
            else:                                                           # 돌 기단
                r = (y - 12) // 2; xx = (x + r * 3 + alt * 2) % 6
                c = lerp(STONE, .25 if xx == 5 or y == 15 else .55 + (.14 if (y - 12) % 2 == 0 else 0))
            px[x, y] = c + (255,)
    def beam(x0, y0, w, hh):
        for y in range(y0, y0 + hh):
            for x in range(x0, x0 + w): px[x, y] = lerp(WOOD, .7 if (x == x0 and w <= hh) or (y == y0 and w > hh) else .4) + (255,)
    beam(0, 11, 16, 1)
    if kind != 'window' and not alt: beam(7, 3, 2, 8)
    if kind == 'plain' and alt:
        for i in range(8): px[4 + i, 10 - i] = WOOD[2] + (255,); px[5 + i, 10 - i] = WOOD[1] + (255,)
    if kind == 'window':
        beam(4, 4, 8, 7)
        for y in range(5, 10):
            for x in range(5, 11):
                if x in (7, 8) and x == 8 - alt * 0 or y == 7: continue
                px[x, y] = (h('ffe9a0') if (x + y) % 5 < 2 else h('f0c060')) + (255,)
        for y in range(4, 11):
            for x in (2, 3, 12, 13): px[x, y] = (h('4e7a56') if y % 2 else h('3c6246')) + (255,)
    if open_l: beam(0, 3, 2, 9)
    if open_r: beam(14, 3, 2, 9)
    return o

def bg(im, c, r, src, fc=0):                                                # 다른 시트의 물건: 그 시트 바닥과 같은 칸은 우리 바닥으로
    t, f = T(im, c, r), T(im, fc, 0); o = t.copy(); px, tp, fp, my = o.load(), t.load(), f.load(), T(src, 0, 0).load()
    fs = {p[:3] for p in f.getdata()}
    for y in range(16):
        for x in range(16):
            if tp[x, y][3] and tp[x, y][:3] in fs: px[x, y] = my[x, y]
    return o

def build():
    o = P.copy(); px = o.load()
    for y in range(256):
        for x in range(256):
            p = px[x, y]
            if not p[3]: continue
            if p[:3] in floorset and y < 144: px[x, y] = road(p) + (p[3],)
            elif p[:3] in wallset and (48 <= y < 144): px[x, y] = stone(p) + (p[3],)
    # 물가: 감옥의 돌 테두리를 밝은 돌로
    for y in range(32, 48):
        for x in range(256):
            p = px[x, y]
            if p[3]: px[x, y] = lerp(STONE, (lum(p) - 40) / 160) + (p[3],)
    put = lambda im, c, r: o.paste(im, (c * 16, r * 16))
    base = T(o, 0, 0)
    # 풀 돋은 자갈길 (감옥의 핏자국 자리)
    for c, seed in ((1, 3), (7, 8)):
        t = T(o, 0 if c == 1 else 6, 0); q = t.load()
        for i in range(9):
            x, y = (seed * 5 + i * 7) % 15, (seed * 3 + i * 5 + i * i) % 14
            q[x, y] = h('5f8a45') + (255,); q[x, y + 1] = h('4a6e38') + (255,)
            if i % 3 == 0: q[x + 1, y] = h('86a856') + (255,)
        put(t, c, 0)
    # 널빤지 (원작 하수도의 EMPTY_SP)
    for c in (4, 10): put(T(S, c, 0), c, 0)
    # 풀밭: 자갈길 위에 원작 도시의 풀잎 + 바탕 풀빛
    for c in (2, 8):
        t = T(o, 0, 0); q = t.load()
        for y in range(16):
            for x in range(16):
                v = ((x * 7 + y * 13 + c) % 17) / 17; q[x, y] = lerp([h('4f7a3c'), h('5f8c46'), h('6f9c50')], v) + (255,)
        for i in range(10): x, y = (i * 11 + c) % 15, (i * 7 + c * 3) % 14; q[x, y] = h('8fb864') + (255,); q[x, y + 1] = h('3f6632') + (255,)
        put(t, c, 0)
    grass = T(o, 2, 0).load()
    for (c, r) in ((2, 4), (5, 4), (3, 4), (6, 4), (10, 7), (13, 7), (11, 7), (14, 7)):       # 꽃덤불 (원작 도시)
        t = T(C, c, r); q = t.load()
        for y in range(16):
            for x in range(16):
                p = q[x, y]
                if p[3] and p[2] > p[1] - 4 and lum(p) < 90 and not (p[1] > p[0] + 18 and p[1] > p[2] + 10): q[x, y] = grass[x, y]
        put(t, c, r)
    for (c, r) in ((10, 14), (11, 14), (13, 14), (14, 14)): put(T(C, c, r), c, r)
    # 통 (원작 하수도)
    for (c, r) in ((10, 4), (2, 8), (11, 4), (3, 8)): put(bg(S, c, r, o, 0 if c in (10, 2) else 4), c, r)
    for c in (10, 11): put(T(S, c, 15 - 0) if False else T(S, c - 8, 15), c - 8, 15)
    # 집 앞면
    for alt, r in ((0, 5), (1, 6)):
        for s in range(4):
            put(front('plain', s & 1, s & 2, alt), s, r); put(front('window', s & 1, s & 2, alt), 4 + s, r)
            put(front('plain', s & 1, s & 2, alt), 8 + s, r)
    for c in (0, 4): put(front('plain', 0, 0, c // 4), c, 3)
    for c in (1, 5): put(front('window', 0, 0, c // 5), c, 3)
    # 지붕
    for c in range(16): put(roofed(T(P, c, 9), RED), c, 9); put(roofed(T(P, c, 9), SLATE), c, 10); put(roofed(T(P, c, 9), RED), c, 11)
    for s in range(4): put(roofed(T(P, s, 12), RED), s, 12); put(roofed(T(P, s, 12), SLATE), 4 + s, 12); put(roofed(T(P, s, 12), RED), 8 + s, 12)
    for c in range(16):                                                     # 옆으로 난 문 위 지붕 (문짝은 그대로)
        t = T(P, c, 13); q = t.load()
        for y in range(16):
            for x in range(16):
                p = q[x, y]
                if not p[3]: continue
                if p[:3] == (0, 0, 0): q[x, y] = shingle(x, y, RED)
                elif p[:3] in wallset: q[x, y] = lerp(RED, .28 + (lum(p) - 45) / 150 * .72) + (p[3],)
        put(t, c, 13)
    return o

def mock(sheet, rows, path, sc=2, decor=None):
    W, H = len(rows[0]), len(rows); water = Image.open(E + 'water0.png').convert('RGBA').crop((0, 0, 32, 32)); out = Image.new('RGBA', (W * 16, H * 16))
    g = lambda x, y: rows[y][x] if 0 <= x < W and 0 <= y < H else '#'
    wall = lambda c: c in '#SWB'
    G = lambda i: ((i) % 16, (i) // 16)
    for y in range(H):
        for x in range(W):
            c = g(x, y); at = (x * 16, y * 16); alt = (x * 7 + y * 13) % 5 == 0
            fl = {'.': 0, ',': 1, '"': 2, '_': 4}.get(c, 4 if c in 'cib2' and '_' in (g(x - 1, y), g(x + 1, y), g(x, y - 1), g(x, y + 1)) else 0)
            if c in '~T':
                out.alpha_composite(water.crop((x % 2 * 16, y % 2 * 16, x % 2 * 16 + 16, y % 2 * 16 + 16)), at)
                n = sum(b for b, q in ((1, g(x, y - 1)), (2, g(x + 1, y)), (4, g(x, y + 1)), (8, g(x - 1, y))) if q not in '~T_#SW'); out.alpha_composite(T(sheet, n, 2), at)
            elif not wall(c): out.alpha_composite(T(sheet, fl, 0), at)
            if c == '<': out.alpha_composite(T(sheet, 0, 1), at)
            if c == 'E': out.alpha_composite(T(sheet, 12, 3), at)
            if c == 'L': out.alpha_composite(T(sheet, 13, 3), at)
            if c == 'O': out.alpha_composite(T(sheet, 0, 8), at)
            if c == 'b': out.alpha_composite(T(sheet, 3 if fl == 4 else 2, 8), at)
            if c == 'x': out.alpha_composite(T(sheet, 9, 7), at)
            if c == 'h': out.alpha_composite(T(sheet, 10, 7), at)
            if c == 'D': out.alpha_composite(T(sheet, 4 if wall(g(x, y - 1)) and wall(g(x, y + 1)) else 0, 7), at)
            if wall(c) and not wall(g(x, y + 1)):
                s = (0 if wall(g(x + 1, y)) else 1) + (0 if wall(g(x - 1, y)) else 2); out.alpha_composite(T(sheet, (12 if c == 'B' else 4 if c == 'W' else 0) + s, 6 if alt else 5), at)
    if decor: out.alpha_composite(decor[0])
    for y in range(H):
        for x in range(W):
            c = g(x, y); at = (x * 16, y * 16); b = g(x, y + 1)
            if wall(c) and wall(b):
                n = (0 if wall(g(x + 1, y)) else 1) + (0 if wall(g(x + 1, y + 1)) else 2) + (0 if wall(g(x - 1, y + 1)) else 4) + (0 if wall(g(x - 1, y)) else 8)
                out.alpha_composite(T(sheet, n, 11 if 'B' in (c, b) else 10 if c == 'S' else 9), at)
            elif not wall(c) and wall(b):
                n = (0 if wall(g(x + 1, y + 1)) else 1) + (0 if wall(g(x - 1, y + 1)) else 2); out.alpha_composite(T(sheet, (8 if b == 'B' else 4 if b == 'S' else 0) + n, 12), at)
            elif b in 'Obxh': out.alpha_composite(T(sheet, {'O': 0, 'b': 2, 'x': 9, 'h': 10}[b], 15 if b in 'Ob' else 14), at)
    if decor: out.alpha_composite(decor[1])
    out.resize((out.width * sc, out.height * sc), 0).convert('RGB').save(path)

if __name__ == '__main__':
    im = build()
    from layout import street, square
    for a in sys.argv[1:]:
        if a == 'write': im.save(E + 'tiles_citadel.png')
        elif a.endswith('sheet.png'): b = Image.new('RGBA', im.size, (60, 0, 60, 255)); b.alpha_composite(im); b.resize((768, 768), 0).save(a)
        else:
            import decor
            mock(im, square() if 'square' in a else street(), a, decor=decor.square_art() if 'square' in a else decor.street_art())
