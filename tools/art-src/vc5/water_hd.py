# 흡혈귀의 성 핏물 (128x128, 칸 하나에 32텍셀 → 4x4칸마다 되풀이). 위아래·좌우가 이어지게
import math, random
from PIL import Image
from hd import vnoise, h2, zoom

P = 128

B = [(18, 2, 5), (30, 4, 9), (43, 6, 13), (58, 10, 19), (75, 15, 26), (96, 23, 35), (122, 34, 45)]
GLINT = [(158, 50, 60), (204, 98, 102), (240, 170, 164)]

def pnoise(seed, cell):
    return vnoise(seed, P, cell)

def sample(n, x, y):
    """주기 P인 잡음을 실수 좌표에서 (쌍선형)"""
    x %= P; y %= P
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    x1, y1 = (x0 + 1) % P, (y0 + 1) % P
    a = n[y0][x0] * (1 - fx) + n[y0][x1] * fx
    b = n[y1][x0] * (1 - fx) + n[y1][x1] * fx
    return a * (1 - fy) + b * fy

def build(seed=7):
    n1 = pnoise(seed, 16); n2 = pnoise(seed + 1, 32); n3 = pnoise(seed + 2, 8)
    w1 = pnoise(seed + 3, 32); w2 = pnoise(seed + 4, 32)
    # 1) 바탕: 끈적하게 휘감긴 얼룩 세 단 (얕은 곳 밝게, 깊은 곳 어둡게)
    lvl = [[0] * P for _ in range(P)]
    for y in range(P):
        for x in range(P):
            wx = x + 7 * w1[y][x]; wy = y + 5 * w2[y][x]
            d = 0.55 * sample(n1, wx, wy) + 0.35 * sample(n2, wx, wy) + 0.10 * n3[y][x]
            lvl[y][x] = 2 if d < -0.28 else (3 if d < 0.22 else 4)
    for _ in range(2):
        new = [row[:] for row in lvl]
        for y in range(P):
            for x in range(P):
                cnt = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx or dy:
                            v = lvl[(y + dy) % P][(x + dx) % P]
                            cnt[v] = cnt.get(v, 0) + 1
                best = max(cnt, key=cnt.get)
                if cnt.get(lvl[y][x], 0) <= 2 and cnt[best] >= 5:
                    new[y][x] = best
        lvl = new
    out = [[B[lvl[y][x]] for x in range(P)] for y in range(P)]
    # 얼룩 경계: 밝은 쪽 위 테는 한 단 더 밝게, 그 위 어두운 쪽은 한 단 더 어둡게 (볼록한 물결)
    for y in range(P):
        for x in range(P):
            v = lvl[y][x]; up = lvl[(y - 1) % P][x]
            if up < v:
                out[y][x] = B[v + 1]
                out[(y - 1) % P][x] = B[max(1, up - 1)]
    # 2) 물결 빛줄기: 고르게 흩어진 짧은 곡선 (가운데가 가장 밝고, 바로 아래는 그늘)
    rnd = random.Random(seed)
    cols, rows = 8, 10
    streaks = []
    for gy in range(rows):
        for gx in range(cols):
            if rnd.random() < 0.18: continue
            cx = gx * (P // cols) + rnd.randint(0, P // cols - 1)
            cy = gy * (P // rows) + rnd.randint(0, P // rows - 2)
            L = rnd.choice((5, 6, 7, 8, 9, 11))
            bend = rnd.choice((-1, 0, 1, 1))
            streaks.append((cx, cy, L, bend))
    for (cx, cy, L, bend) in streaks:
        for k in range(L):
            t = (k - (L - 1) / 2.0) / max(1.0, (L - 1) / 2.0)        # -1 ~ 1
            y = cy + int(round(bend * (t * t)))
            x = cx + k
            mid = abs(t) < 0.35
            c = B[6] if mid else B[5]
            out[y % P][x % P] = c
            if abs(t) < 0.8:
                out[(y + 1) % P][x % P] = B[2]
        if L >= 8 and rnd.random() < 0.55:
            gx = cx + L // 2
            gy = cy + (0 if bend == 0 else 0)
            out[gy % P][gx % P] = GLINT[2]
            out[gy % P][(gx - 1) % P] = GLINT[1]; out[gy % P][(gx + 1) % P] = GLINT[0]
    # 3) 거품과 엉긴 핏덩이 (드물게)
    def bubble(cx, cy, r):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = math.hypot(dx, dy)
                X, Y = (cx + dx) % P, (cy + dy) % P
                if r - 0.6 <= d <= r + 0.4:
                    out[Y][X] = B[6] if (dx + dy) < 0 else B[4]
                elif d < r - 0.6:
                    out[Y][X] = B[2]
        out[(cy - r + 1) % P][(cx - r + 1) % P] = GLINT[2]
    for (cx, cy, r) in ((20, 30, 2), (24, 34, 1), (88, 14, 2), (61, 77, 1), (105, 96, 2), (100, 100, 1), (40, 110, 1),
                        (74, 52, 1)):
        bubble(cx, cy, r)
    for (cx, cy) in ((70, 40), (14, 84), (118, 58), (46, 22)):
        for (dx, dy, c) in ((0, 0, B[0]), (1, 0, B[0]), (2, 0, B[1]), (-1, 1, B[1]), (0, 1, B[0]), (1, 1, B[0]),
                            (2, 1, B[0]), (3, 1, B[1]), (0, 2, B[1]), (1, 2, B[1]), (0, -1, B[4]), (1, -1, B[5])):
            out[(cy + dy) % P][(cx + dx) % P] = c
    im = Image.new('RGBA', (P, P))
    px = im.load()
    for y in range(P):
        for x in range(P):
            c = out[y][x]
            px[x, y] = (c[0], c[1], c[2], 255)
    return im

if __name__ == '__main__':
    im = build()
    im.save('water_blood_hd.png')
    big = Image.new('RGBA', (P * 2, P * 2))
    for y in range(2):
        for x in range(2):
            big.paste(im, (x * P, y * P))
    zoom(big, 3).save('water_hd_prev.png')
    print('ok')
