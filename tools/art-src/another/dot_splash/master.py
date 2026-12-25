# 마스터 선택 화면 '끝없는 카지노 회랑' (12-26) — 예전 배경(겹겹이 멀어지는 금빛 아치·붉은 융단)을 인물과 같은 도트 굵기로 다시 그림. 검은 옷이 묻히지 않게 회랑 끝이 가장 밝음
# 실행: python3 master.py [write] → splashes/gambler_master.png
from base import *
R = random.Random(21)
VX, VY = 100., 45.
gold, glt, gdk, gdd = (214, 158, 66), (255, 220, 128), (150, 98, 44), (92, 56, 36)
SUIT = {'D': ['...#...', '..###..', '.#####.', '#######', '.#####.', '..###..', '...#...'], 'S': ['...#...', '..###..', '.#####.', '#######', '#######', '##.#.##', '...#...', '..###..'],
        'H': ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'], 'C': ['..###..', '..###..', '##.#.##', '#######', '##.#.##', '...#...', '..###..']}
def suit(k, x, y, c, lt=None):
    rows = SUIT[k]
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '#': px(x + i, y + j, lt if lt and (j == 0 or rows[j - 1][i] != '#') else c)

def scene():
    # ── 회랑 끝: 금빛 불빛
    d = np.hypot(XX + .5 - VX, (YY + .5 - 40) * .9); img[:] = pick([(255, 240, 190), (255, 220, 142), (246, 186, 96), (222, 142, 74), (184, 98, 66), (140, 64, 62)], np.clip((d - 8) / 34., 0, 1))
    # ── 아치 여섯 겹 (먼 것부터). s = 가까운 정도
    def arch(s): return 17 * s, VY - 5 * s, VY + 21 * s                                  # 반너비, 아치가 시작하는 높이, 바닥
    LAY = (1., 1.32, 1.75, 2.35, 3.2, 4.4)
    ax = np.abs(XX + .5 - VX); slope = 21 / 17.; line_y = VY + ax * slope; floor = (YY + .5 > line_y) & (YY + .5 > VY + 21)     # 벽 밑변은 소실점으로 모임
    for n, s in enumerate(LAY):
        hw, sp, fy = arch(s); q = np.where(YY + .5 < sp, np.hypot(XX + .5 - VX, YY + .5 - sp), ax); wall = (q >= hw) & ~floor; near = n / 5.
        # 벽: 포도줏빛 비단 벽지와 짙은 마름모
        c = mix((150, 62, 68), (64, 24, 52), min(1, near * 1.05)); put(wall, c)
        w = max(3, int(round(4.2 * s))); m = np.abs(((ax - hw) % (2 * w)) - w) / w + np.abs(((YY - 2) % (2 * w)) - w) / w; put(wall & (m < .42), mul(c, 1.20)); put(wall & (np.abs(m - 1) < .8 / w), mul(c, .82))
        k = 1.2 + ax * .035; put(wall & (YY + .5 > line_y - k * 2.2), gdd); put(wall & (YY + .5 > line_y - k * 1.8) & (YY + .5 < line_y - k * .6), gdk)               # 굽도리
        # 금테 아치: 홈 하나와 안쪽 보랏빛 줄, 전구
        t = 1.6 + s * 1.15; up = YY + .5 < fy; band = (q >= hw) & (q < hw + t) & up & ~floor; f = (q - hw) / t; lit = np.where(YY + .5 < sp, -(XX + .5 - VX) * .5 - (YY + .5 - sp) * .8, -(XX + .5 - VX) * .6) / np.maximum(q, 1)
        put(band, gold); put(band & (f > .66), gdk); put(band & (f < .30), glt); put(band & (lit < -.25) & (f < .30), gold); put(band & (lit < -.25) & (f >= .30), gdk)
        put((q >= hw + t) & (q < hw + t + 1) & wall & up, gdd)
        if s > 1.2: put((q >= hw - 1.05) & (q < hw) & up, (174, 104, 236) if s < 3 else (150, 84, 216))
        if s > 1.6:                                                                      # 전구 줄
            r = hw + t * .52; g = 3.2 + s * 1.1; pts = [(VX + r * math.cos(math.radians(v)), sp - r * math.sin(math.radians(v))) for v in np.linspace(0, 180, int(math.pi * r / g))] + [(VX + z * r, y) for z in (-1, 1) for y in np.arange(sp + g, fy - 3 * s, g)]
            for k, (x, y) in enumerate(pts): box(int(x), int(y), int(x) + (2 if s > 3 else 1), int(y) + (2 if s > 3 else 1), (255, 250, 214) if k % 2 == 0 else (255, 226, 140))
        for z in (-1, 1):                                                                # 기둥 받침
            x0 = VX + z * (hw + t / 2.); g = t / 2. + 1 + s * .3; h = 2 * s; box(round(x0 - g), round(fy - h), round(x0 + g), round(fy + 1), gold); box(round(x0 - g), round(fy - h), round(x0 + g), round(fy - h) + 1, glt); box(round(x0 - g), round(fy), round(x0 + g), round(fy + 1), gdd)
    # ── 바닥: 어두운 대리석 체크. 기둥 받침은 바닥 위에 남김
    foot = np.zeros((H, W), bool)
    for s in LAY:
        hw, sp, fy = arch(s); t = 1.6 + s * 1.15; foot |= (np.abs(ax - hw - t / 2.) < t / 2. + 1 + s * .3) & (YY + .5 > fy - 2 * s) & (YY + .5 < fy + 1)
    for y in range(int(VY + 21), H):
        z = 60. / (y + .5 - VY)
        for x in range(W):
            if not floor[y, x] or foot[y, x]: continue
            k, m = int(math.floor((x + .5 - VX) * z / 17.)), int(math.floor(z * 5.6)); base_ = (74, 40, 62) if (k + m) % 2 else (40, 26, 46); px(x, y, mul(base_, 1.0 + .9 * max(0, 1 - (y - 66) / 22.)))
    # ── 붉은 융단: 금테와 마름모
    for y in range(int(VY + 21), H):
        z = (y + .5 - VY) / 60.; hw = 33 * z + 2
        for x in range(int(VX - hw), int(VX + hw) + 1):
            e = hw - abs(x + .5 - VX)
            if e < 0: continue
            lum = 1.0 + .45 * max(0, 1 - (y - 66) / 24.); c = (150, 34, 50); g1, g2 = 1.6 * z + .5, 4.0 * z + .8
            v = (1 / z) * 5.2; dm = abs((x + .5 - VX) / (9 * z)) + abs((v % 2) - 1) * 1.15
            if e < g1: c = (112, 24, 44)
            elif e < g2: c = gold if x < VX else (190, 134, 58)
            elif dm < .55: c = gold
            elif dm < .95: c = (112, 24, 44)
            px(x, y, mul(c, lum))
    # ── 양옆 낮은 단: 어두운 대리석 윗면과 금테 (슬롯머신·룰렛 탁자·칩이 올라앉음)
    for a, b_ in ((0, 58), (142, W)):
        box(a, 100, b_, 108, (58, 34, 54)); [box(x, 100, min(b_, x + 8), 108, (74, 44, 66)) for x in range(a, b_, 16)]; box(a, 100, b_, 101, (96, 60, 80)); box(a, 108, b_, 110, gold); box(a, 108, b_, 109, glt); box(a, 110, b_, H, (52, 24, 40))
        box(b_ - 1 if a == 0 else a, 100, b_ if a == 0 else a + 1, 110, gdk)
    # ── 왼쪽: 슬롯머신
    x, y = 8, 50; red, rlt, rdk = (170, 40, 58), (222, 84, 88), (104, 24, 48)
    box(x + 2, y + 2, x + 33, y + 55, (24, 14, 28)); box(x, y + 6, x + 31, y + 54, red); box(x, y + 6, x + 2, y + 54, rlt); box(x + 27, y + 6, x + 31, y + 54, rdk)
    for j, (a, b_) in enumerate(((8, 23), (5, 26), (3, 28), (2, 29), (1, 30), (1, 30), (0, 31), (0, 31))): box(x + a, y - 4 + j, x + b_, y - 3 + j, glt if j == 0 else gold if j < 6 else gdk)
    suit('D', x + 12, y - 4, (170, 40, 58), (222, 84, 88)); [px(x + 4 + k * 4, y + 1, (255, 250, 214)) for k in range(6) if k not in (2, 3)]
    box(x + 2, y + 8, x + 29, y + 25, gdk); box(x + 2, y + 8, x + 29, y + 9, glt); box(x + 2, y + 8, x + 3, y + 25, glt); box(x + 4, y + 10, x + 27, y + 23, (34, 22, 38))
    for k in range(3):
        a = x + 6 + k * 7; box(a, y + 11, a + 6, y + 22, (240, 232, 214)); box(a, y + 11, a + 6, y + 13, (176, 164, 160)); box(a, y + 20, a + 6, y + 22, (176, 164, 160)); art(['#####', '#####', '...##', '..##.', '..##.', '..##.'], a, y + 14, {'#': (206, 46, 56)})
    box(x + 4, y + 16, x + 5, y + 17, (255, 80, 70)); box(x + 26, y + 16, x + 27, y + 17, (255, 80, 70))
    for k, c in enumerate(((255, 206, 92), (120, 206, 226), (190, 120, 240))): box(x + 5 + k * 7, y + 28, x + 10 + k * 7, y + 31, c); box(x + 5 + k * 7, y + 28, x + 10 + k * 7, y + 29, mix(c, (255, 255, 255), .5)); box(x + 5 + k * 7, y + 31, x + 10 + k * 7, y + 32, mul(c, .55))
    box(x + 1, y + 26, x + 30, y + 27, gold); box(x + 1, y + 33, x + 30, y + 34, gdk); suit('S', x + 12, y + 36, gold, glt); box(x + 5, y + 46, x + 26, y + 51, gdd); box(x + 6, y + 47, x + 25, y + 50, (28, 18, 30)); box(x + 5, y + 51, x + 26, y + 52, glt)
    for k in range(9): px(x + 7 + k * 2, y + 49 - k % 2, glt if k % 3 else gold)
    box(x - 1, y + 53, x + 32, y + 56, gdk); box(x - 1, y + 53, x + 32, y + 54, gold); box(x + 32, y + 16, x + 34, y + 27, (190, 184, 200)); box(x + 32, y + 16, x + 33, y + 27, (240, 238, 246)); box(x + 31, y + 25, x + 35, y + 29, gdk); box(x + 31, y + 12, x + 36, y + 16, (214, 48, 56)); box(x + 32, y + 12, x + 34, y + 14, (255, 150, 140))
    # ── 오른쪽: 룰렛 탁자
    cx, cy = 172, 78; e, dist, an = oval(cx, cy, 27, 8.5)
    box(cx - 26, cy, cx + 27, cy + 11, (0, 0, 0)) if False else None
    body = (np.abs(XX + .5 - cx) < 29) & (YY >= cy) & (YY < cy + 12 + np.sqrt(np.clip(1 - ((XX + .5 - cx) / 29.) ** 2, 0, 1)) * 5); put(body, (92, 50, 44)); put(body & (np.abs(XX + .5 - cx) > 20), (62, 32, 38)); put(body & ((XX - cx) % 9 == 0), (54, 28, 34)); put(body & (XX < cx - 12) & (XX > cx - 20), (124, 72, 54))
    lip = (np.abs(XX + .5 - cx) < 29) & (YY + .5 - cy < 12 + np.sqrt(np.clip(1 - ((XX + .5 - cx) / 29.) ** 2, 0, 1)) * 5) & (YY + .5 - cy > 10 + np.sqrt(np.clip(1 - ((XX + .5 - cx) / 29.) ** 2, 0, 1)) * 5); put(lip, gold)
    box(cx - 5, cy + 16, cx + 6, 103, (70, 38, 40)); box(cx - 5, cy + 16, cx - 2, 103, (112, 64, 50)); box(cx - 15, 101, cx + 16, 104, (92, 50, 44)); box(cx - 15, 101, cx + 16, 102, gold); 
    e2, d2, _ = oval(cx, cy, 30, 10.5); put(e2 < 1, (128, 74, 54)); put((e2 < 1) & (YY < cy - 3), (98, 54, 46)); put(np.abs(d2(1)) < .8, gold)
    put(e < 1, gdk); k = np.floor((an / (2 * math.pi) + .5) * 28).astype(int); ringm = (e < .95) & (e > .62); put(ringm, (34, 24, 36)); put(ringm & (k % 2 == 0), (190, 40, 50)); put(ringm & (k == 7), (52, 140, 84)); put(np.abs(dist(.96)) < .5, glt); put(np.abs(dist(.62)) < .5, gold); put(e < .58, (150, 92, 58)); put((e < .58) & (XX < cx - 3), (178, 114, 68)); put(e < .2, gold)
    box(cx - 1, cy - 8, cx + 2, cy + 1, gold); box(cx - 1, cy - 8, cx, cy + 1, glt); box(cx - 2, cy - 10, cx + 3, cy - 7, glt); box(cx - 2, cy - 8, cx + 3, cy - 7, gold); box(cx - 6, cy - 3, cx + 7, cy - 2, gold); px(cx - 7, cy - 3, glt); px(cx + 7, cy - 3, glt); box(cx + 14, cy + 3, cx + 16, cy + 5, (255, 255, 255))
    # 칩 더미
    for a, b_, n, c in ((146, 104, 6, (190, 46, 58)), (153, 106, 9, (222, 172, 78)), (160, 107, 4, (84, 74, 168)), (42, 106, 5, (222, 172, 78)), (49, 107, 3, (190, 46, 58))):
        for j in range(n): y0 = b_ - j * 2; box(a, y0, a + 7, y0 + 2, c); box(a, y0 + 1, a + 7, y0 + 2, mul(c, .6)); [box(a + 1 + i * 2 + (j % 2), y0, a + 2 + i * 2 + (j % 2), y0 + 1, (250, 240, 220)) for i in (0, 2)]
        box(a, y0 - 1, a + 7, y0, mul(c, 1.3)); box(a + 2, y0 - 1, a + 5, y0, (250, 240, 220))
    # ── 빛
    light(100, 40, 88, (64, 34, 10), .42, 5); light(24, 68, 22, (50, 22, 20), .3, 3); vignette(.34, .26)
if __name__ == '__main__':
    scene(); finish('master', 'gambler_master.png', 'master', dx=0, shade=(18, 2.6))
