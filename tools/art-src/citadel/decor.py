"""왕도의 덧그림 — 구역 하나를 통째로 덮는 그림 두 장씩 (custom_tiles/citadel_{street,square}_{low,high}.png)
 low  = 바닥·벽 앞면 위, 캐릭터 아래: 성벽 앞면(원작 감옥 벽을 밝게)과 성문·깃발, 던전 입구의 그을린 자국, 광장의 돌고리
 high = 벽 윗면 위: 지붕의 용마루·굴뚝·다락창, 성벽 위 흉벽 (빛깔은 모두 tiles.py 와 같은 사다리)
 python3 decor.py write"""
import math, sys
from PIL import Image
from tiles import P, T, E, RED, SLATE, STONE, WOOD, lerp, stone, wallset, lum, h
from layout import street, square

def stonefront(c):                                                          # 원작 감옥 벽 앞면 그대로, 밝은 돌로
    t = T(P, c, 5); q = t.load()
    for y in range(16):
        for x in range(16):
            p = q[x, y]
            if p[3]: q[x, y] = (stone(p) if p[:3] in wallset or lum(p) > 60 else (34, 34, 44)) + (255,)
    return t
def battlement(x0, w, y0, hh, im):                                          # 성벽 윗면: 넓은 돌판과 아래쪽 흉벽
    px = im.load()
    for y in range(y0 * 16, (y0 + hh) * 16):
        for x in range(x0 * 16, (x0 + w) * 16):
            r = y // 8; xx = (x + (r % 2) * 8) % 16
            v = .5 if y % 8 and xx else .3
            v += .06 if (x * 7 + y * 11) % 19 == 0 else 0
            px[x, y] = lerp(STONE, v) + (255,)
    b = (y0 + hh) * 16
    for x in range(x0 * 16, (x0 + w) * 16):
        up = x % 8 < 5
        for y in range(b - 7, b):
            if up: px[x, y] = lerp(STONE, .95 if y == b - 7 else .78 if x % 8 < 4 else .5) + (255,)
            elif y < b - 3: px[x, y] = lerp(STONE, .12) + (255,)
            else: px[x, y] = lerp(STONE, .7) + (255,)
def banner(im, x, y):                                                       # 왕가의 깃발 (푸른 바탕에 금빛 해)
    px = im.load()
    for j in range(12):
        for i in range(8):
            if j > 9 and abs(i - 3.5) < (j - 9) * 1.4: continue
            c = h('2f4f9a') if 0 < i < 7 else h('d8a83c')
            if j == 0: c = h('6e4a2c')
            if 2 <= i <= 5 and 3 <= j <= 6 and not (i in (2, 5) and j in (3, 6)): c = h('ffd257')
            px[x + i, y + j] = (c if (i + j) % 9 or j < 2 else tuple(int(v * .8) for v in c)) + (255,)
def gate(im, cx, cy, shut):                                                 # 세 칸 너비 성문
    px = im.load(); x0, y0 = (cx - 1) * 16, cy * 16 - 14
    for y in range(30):
        for x in range(48):
            dx = abs(x - 23.5); arch = dx < 11 and (y > 11 or (dx / 11) ** 2 + ((11 - y) / 9) ** 2 < 1)
            rim = dx < 15 and (y > 9 or (dx / 15) ** 2 + ((10 - y) / 12) ** 2 < 1)
            if arch:
                c = lerp([h('0c0c12'), h('1c1a22'), h('2e2a30')], y / 30)
                if shut:
                    if int(x) % 5 == 1: c = h('8a8e98') if (y % 6) else h('b8bcc4')
                    elif y % 6 == 0: c = h('6a6e78')
            elif rim:
                a = int((math.atan2(11 - y, x - 23.5) if y < 11 else y / 5) * 4); c = lerp(STONE, .85 if a % 2 else .62)
            else: continue
            px[x0 + x, y0 + y] = c + (255,)
def gates(lo, hi, cx, cy, shut):                                             # 성문: 벽 앞면 칸은 low, 흉벽에 걸치는 아치는 high
    t = Image.new('RGBA', lo.size); gate(t, cx, cy, shut); lo.alpha_composite(t)
    b = ((cx - 1) * 16, cy * 16 - 14, (cx + 2) * 16, cy * 16); hi.alpha_composite(t.crop(b), b[:2])
HOUSES = [(1, 6, 8, 6, 'S'), (24, 6, 8, 6, 'S'), (34, 6, 8, 6, '#'), (34, 15, 8, 6, 'S'), (24, 28, 8, 6, 'S'), (1, 37, 11, 8, 'S'), (31, 37, 11, 8, '#')]
SQUARE = [(0, 4, 4, 6), (0, 10, 4, 6), (0, 16, 4, 6), (27, 4, 4, 6), (27, 10, 4, 6), (27, 16, 4, 6), (0, 22, 7, 8), (7, 22, 7, 8), (17, 22, 7, 8), (24, 22, 7, 8)]
def roof(im, x, y, w, hh, ramp, seed):
    px = im.load(); X0, Y0, X1, Y1 = x * 16, y * 16, (x + w) * 16, (y + hh) * 16; my = (Y0 + Y1) // 2 - 4
    for yy in range(Y0, Y1):                                                # 용마루를 기준으로 뒤쪽 지붕은 그늘
        for xx in range(X0, X1):
            if yy < my: px[xx, yy] = (20, 14, 30, 58)
            elif yy < my + 5: px[xx, yy] = lerp(ramp, (.95, .8, .62, .45, .1)[yy - my] - (.2 if xx % 8 == 7 else 0)) + (255,)
            elif yy > Y1 - 6: px[xx, yy] = (20, 14, 30, 12 + (yy - Y1 + 6) * 9)
    def chimney(cx, cy):
        for j in range(14):
            for i in range(9):
                c = lerp(STONE, .9 if j < 3 else .55 if (i + (j // 3) * 4) % 7 and j % 3 else .25)
                if j < 3 and 2 <= i <= 6 and j == 1: c = (28, 24, 28)
                if i > 6 and j > 2: c = lerp(STONE, .2)
                px[cx + i, cy + j] = c + (255,)
        for i in range(9): px[cx + i, cy + 14] = (20, 14, 30, 110)
    chimney(X0 + 20 + seed * 13 % max(1, w * 16 - 60), my - 10)
    for k in range(2 if w > 8 else 1):                                      # 다락창
        cx, cy = X0 + (30 + seed * 29 + k * 70) % max(1, w * 16 - 34) + 8, my + 14
        for j in range(13):
            for i in range(14):
                if j < 6 and abs(i - 6.5) > j + 1.5: continue
                c = lerp(ramp, .9) if j < 6 and abs(i - 6.5) > j - 1 else h('e9dcbc') if 2 <= i <= 11 else None
                if c is None: continue
                if 5 <= i <= 8 and 6 <= j <= 10: c = h('f0c060') if (i + j) % 4 else h('ffe9a0')
                if j == 12: c = WOOD[1]
                px[cx + i, cy + j] = c + (255,)

def blank(rows): return Image.new('RGBA', (len(rows[0]) * 16, len(rows) * 16))
def scorch(im, cx, cy, r):                                                  # 던전 입구에서 번진 어둠
    px = im.load()
    for y in range(max(0, (cy - r) * 16), (cy + r + 1) * 16):
        for x in range((cx - r) * 16, (cx + r + 1) * 16):
            if not (0 <= x < im.width and 0 <= y < im.height): continue
            dx, dy = x / 16 - cx - .5, (y / 16 - cy - .5) * 1.15; d = math.hypot(dx, dy); a = math.atan2(dy, dx)
            e = r * (.72 + .16 * math.sin(a * 5 + 1) + .1 * math.sin(a * 9))
            q = int((1 - d / e) * 5) if d < e else -1
            if q >= 0 and (x // 2 + y // 2) % 2 <= q: px[x, y] = (24, 10, 36, 40 + q * 26)
def street_art():
    rows = street(); lo, hi = blank(rows), blank(rows); W = len(rows[0])
    scorch(lo, 21, 43, 5)
    for x in range(W):
        lo.paste(stonefront(4 if rows[2][x] == 'W' else 0), (x * 16, 32))
    for x in (7, 13, 18, 24, 29, 35): banner(lo, x * 16 + 4, 33)
    battlement(0, W, 0, 2, hi)
    gates(lo, hi, 21, 2, False)
    for x in (18, 24):                                                      # 무너진 돌담
        for y in (42, 43):
            t = T(P, 9, 9); q = t.load()
            for j in range(16):
                for i in range(16):
                    p = q[i, j]; q[i, j] = (stone(p) if p[:3] != (0, 0, 0) else lerp(STONE, .3 + ((i * 5 + j * 3) % 7) / 30)) + (255,)
            hi.paste(t, (x * 16, y * 16))
        hi.paste(hi.crop((x * 16, 42 * 16, x * 16 + 16, 42 * 16 + 8)), (x * 16, 41 * 16 + 8))
    for i, (x, y, w, hh, c) in enumerate(HOUSES): roof(hi, x, y, w, hh, SLATE if c == 'S' else RED, i * 3 + 1)
    return lo, hi
def square_art():
    rows = square(); lo, hi = blank(rows), blank(rows); W = len(rows[0]); px = lo.load()
    cx, cy = 15 * 16 + 8, 13 * 16 + 8
    for y in range(5 * 16, 22 * 16):                                        # 광장 가운데의 돌고리와 여덟 살 해 문양
        for x in range(5 * 16, 26 * 16):
            d = math.hypot(x - cx, y - cy); a = math.atan2(y - cy, x - cx)
            on = 70 < d < 76 or 84 < d < 87 or (22 < d < 66 and abs(((a / math.pi * 4) % 1) - .5) > .5 - (.16 * (1 - d / 70) + .012)) or 16 < d < 20
            if on: px[x, y] = lerp(STONE, .86 if (x + y) % 3 else .72) + (120,)
    for x in range(W): lo.paste(stonefront(4 if rows[4][x] == 'W' else 0), (x * 16, 64)) if 4 <= x <= 26 else None
    for x in (5, 8, 11, 18, 21 + 1, 25): banner(lo, x * 16 + 4, 65)
    battlement(0, W, 0, 4, hi)
    gates(lo, hi, 15, 4, True)
    for i, (x, y, w, hh) in enumerate(SQUARE): roof(hi, x, y, w, hh, RED, i * 5 + 2)
    return lo, hi

if __name__ == '__main__':
    for n, (lo, hi) in (('street', street_art()), ('square', square_art())):
        if 'write' in sys.argv: lo.save(E + 'custom_tiles/citadel_%s_low.png' % n); hi.save(E + 'custom_tiles/citadel_%s_high.png' % n)
