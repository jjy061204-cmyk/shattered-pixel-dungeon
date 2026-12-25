# 마도사 선택 화면 '탑 꼭대기의 연구실' (12-26) — 예전 채색화의 방(세 짝 아치 창·촛불 책상·혼천의·널마루)을 도트로 다시 그림
# 실행: python3 magus.py [write] → splashes/magus.png
from base import *
import base
R = random.Random(5)
wood, wdk, wlt = (92, 66, 58), (58, 40, 42), (128, 94, 74)

def window(cx, hw, top, sill):
    """아치 창: 돌 테 → 밤하늘 → 창살"""
    d = np.where(YY < top + hw, np.hypot(XX + .5 - cx, YY - (top + hw)), np.abs(XX + .5 - cx)); inn = (d < hw) & (YY < sill); rim = (d < hw + 3) & ~inn & (YY < sill)
    bricks(rim, (120, 116, 140), 4, 4, int(cx), .72, .07, 1.14); put(rim & (d < hw + 1), (62, 56, 82)); put(rim & (d >= hw + 2) & (XX < cx), (150, 148, 170))
    sky = pick([(26, 34, 82), (34, 50, 106), (46, 74, 134), (64, 104, 160), (92, 140, 184), (134, 178, 202), (182, 210, 212)], np.clip((YY - 6) / 60., 0, 1) ** 1.05); put(inn, sky)
    return inn

def scene():
    # ── 돌벽과 널벽
    img[:] = 0; bricks(np.ones((H, W), bool), (86, 78, 102), 10, 5, 3, .80, .06, 1.07)
    low = YY >= 56
    for x in range(W):
        c = mul((80, 60, 62), .92 + .05 * ((x // 6) * 5 % 4)); c = mul(c, .66) if x % 6 == 0 else mul(c, 1.12) if x % 6 == 1 else c
        for y in range(56, 72): px(x, y, c)
    box(0, 55, W, 56, wlt); box(0, 56, W, 57, wood); box(0, 57, W, 58, wdk)
    # ── 창 셋
    inn = np.zeros((H, W), bool)
    for cx, hw, top in ((57, 13, 15), (143, 13, 15), (100, 21, 3)): inn |= window(cx, hw, top, 65)
    # 달과 별
    d = np.hypot(XX + .5 - 58, YY + .5 - 28); put(inn & (d < 9), mix((46, 74, 134), (200, 220, 230), .35)); put(inn & (d < 7), (226, 234, 226)); put(inn & (d < 7) & (np.hypot(XX - 55.5, YY - 25.5) > 6.2), (190, 208, 214))
    for x, y in ((55, 27), (59, 30), (57, 24)): box(x, y, x + 2, y + 1, (196, 212, 214))
    for _ in range(46):
        x, y = R.randrange(40, 160), R.randrange(5, 44)
        if inn[y, x] and np.hypot(x - 58, y - 28) > 11: px(x, y, (232, 240, 248) if R.random() < .45 else (132, 164, 206))
    for x, y in ((86, 12), (118, 17), (147, 26), (138, 36)):
        for a, b, c in ((0, 0, (255, 255, 255)), (1, 0, (150, 184, 220)), (-1, 0, (150, 184, 220)), (0, 1, (150, 184, 220)), (0, -1, (150, 184, 220))):
            if inn[y + b, x + a]: px(x + a, y + b, c)
    # 달빛 받은 구름 (둥근 덩어리 몇 개, 윗면이 밝음)
    def cloud(blobs, body, lit):
        m = np.zeros((H, W), bool)
        for x, y, r in blobs: m |= np.hypot((XX + .5 - x) * .62, YY + .5 - y) < r
        up = m & ~np.roll(m, 1, 0); m2 = m & inn; put(m2, body); put((up | np.roll(up, 1, 0) & m) & inn, lit)
    cloud([(44, 41, 3), (51, 39, 4), (60, 42, 4), (69, 40, 3)], (108, 146, 190), (190, 214, 226))
    cloud([(130, 30, 3), (138, 28, 3.4), (146, 31, 2.6)], (62, 92, 148), (112, 150, 194)); cloud([(140, 47, 3), (150, 45, 4), (157, 48, 3)], (122, 160, 198), (202, 222, 228))
    cloud([(80, 22, 2.6), (87, 24, 2.2)], (54, 82, 142), (98, 136, 186)); cloud([(114, 32, 3), (121, 35, 3.6), (106, 36, 2.6)], (84, 122, 174), (156, 188, 214)); cloud([(80, 45, 3.4), (89, 47, 3.4)], (120, 158, 196), (204, 224, 230))
    # 먼 산과 도시의 뾰족탑
    for x in range(40, 160):
        a = 55 + 4 * math.sin(x * .11) + 2.4 * math.sin(x * .31 + 1); b = 60 + 2.5 * math.sin(x * .17 + 2)
        for y in range(int(a), 66):
            if inn[y, x]: px(x, y, (92, 128, 170) if y < int(a) + 1 else (70, 102, 148))
        for y in range(int(b), 66):
            if inn[y, x]: px(x, y, (44, 62, 104))
    for x, t, w in ((52, 53, 2), (63, 50, 3), (137, 51, 3), (149, 54, 2), (81, 54, 2), (119, 52, 3)):
        for y in range(t, 66):
            for i in range(w):
                if inn[y, x + i]: px(x + i, y, (36, 50, 90))
        px(x + w // 2, t - 1, (36, 50, 90)); px(x + w // 2, t - 2, (36, 50, 90)); px(x + w // 2, t + 3, (255, 214, 130))
    # 창살
    bar, blt = (50, 40, 58), (92, 84, 112)
    for cx, hw, top in ((57, 13, 15), (143, 13, 15), (100, 21, 3)):
        xs = (cx - 1,) if hw < 20 else (cx - 8, cx + 7)
        for x in xs:
            for y in range(top, 65):
                if inn[y, x]: px(x, y, bar)
        for y in range(top + hw, 65, 13):
            for x in range(cx - hw, cx + hw):
                if inn[y, x]: px(x, y, bar)
                if inn[y - 1, x] and x not in xs: px(x, y - 1, mix(tuple(img[y - 1, x]), blt, .35))
        box(cx - hw - 4, 65, cx + hw + 4, 67, (152, 150, 172)); box(cx - hw - 4, 67, cx + hw + 4, 68, (92, 88, 112)); box(cx - hw - 3, 68, cx + hw + 3, 69, (56, 50, 74))
    # ── 천장 들보
    def beam(x0, y0, x1, y1, w):
        n = abs(x1 - x0)
        for k in range(n + 1):
            x = x0 + (k if x1 > x0 else -k); y = y0 + (y1 - y0) * k / float(n)
            for j in range(w): px(x, y + j, wlt if j == 0 else wdk if j >= w - 2 else mul(wood, .92 + .10 * ((x // 5 + j) % 3 == 0)))
    beam(0, 32, 56, -8, 7); beam(199, 32, 143, -8, 7)
    box(0, 0, W, 3, wood); box(0, 3, W, 4, wdk); box(0, 0, W, 1, mul(wood, .8))
    for x in (27, 168): box(x, 0, x + 6, 72, wood); box(x, 0, x + 1, 72, wlt); box(x + 4, 0, x + 6, 72, wdk); [box(x + 1, y, x + 4, y + 1, mul(wood, .82)) for y in range(7, 72, 9)]
    # ── 널마루: 가운데로 모이는 널, 줄마다 이음매
    for y in range(72, H):
        t = (y - 72) / 41.; z = 1 + t * 1.15
        for x in range(W):
            u = (x - 99.5) / (9.5 * z); k = int(math.floor(u)); f = u - k; v = 1 / (y - 72 + 14.) * 700; seam = y > 78 and int(v + k * 5.3) // 11 != int(1 / (y - 73 + 14.) * 700 + k * 5.3) // 11
            c = mul((98, 72, 68), .86 + .07 * ((k * 7) % 4)); px(x, y, mul(c, .60) if (f < .11 and y > 75) or seam else mul(c, 1.13) if f < .24 else mul(c, .94) if (x * 3 + y * 7 + k) % 17 == 0 else c)
    box(0, 71, W, 72, (44, 32, 42)); box(0, 70, W, 71, wood)
    # 창으로 든 달빛
    for x0, w in ((38, 18), (146, 18)):
        s = -1 if x0 < 100 else 1
        for y in range(77, 104):
            for i in range(w + (y - 77) // 4):
                x = x0 + i + s * (y - 77) // 2 - (y - 77) // 8
                if 0 <= x < W and (i - (y - 77) // 8) % 10 != 4: img[y, x] = np.minimum(255, img[y, x] * np.array([1.05, 1.20, 1.42]) + np.array([4, 12, 24])).astype(int)
    # ── 둥근 융단: 남빛 바탕에 금빛 고리와 여덟 갈래 별
    e, dist, an = oval(100, 84.5, 43, 11)
    put(e < 1, (50, 34, 66)); put(dist(1) < -1, (96, 46, 76)); put(e < .84, (64, 48, 104)); put(e < .56, (96, 46, 76))
    put((e > .60) & (e < .80) & (np.cos(an * 16) > .80), (190, 172, 196)); gold = (214, 164, 88)
    put(np.abs(dist(.84)) < .56, gold); put(np.abs(dist(.56)) < .56, gold)
    for x in range(56, 145, 2):                                                         # 앞쪽 술
        y = 84.5 + 11 * math.sqrt(max(0, 1 - ((x + .5 - 100) / 43.) ** 2)); px(x, int(y), (190, 150, 110)) if y > 88 else None
    # ── 책상: 양피지·책·촛불·잉크병
    box(2, 62, 50, 65, (142, 100, 74)); box(2, 62, 50, 63, (180, 132, 92)); box(2, 65, 50, 66, wdk); box(4, 66, 48, 72, (104, 72, 58)); box(4, 71, 48, 72, wdk)
    for x in (6, 22, 38): box(x, 67, x + 9, 70, (124, 88, 66)); box(x, 67, x + 9, 68, (150, 108, 78)); px(x + 4, 69, (236, 190, 96))
    for x in (4, 44): box(x, 72, x + 4, 88, (104, 72, 58)); box(x, 72, x + 1, 88, (142, 100, 74)); box(x + 3, 72, x + 4, 88, wdk)
    box(8, 72, 44, 84, (30, 22, 34)); box(8, 82, 44, 84, wood)
    for k, (w, c) in enumerate(((15, (54, 88, 118)), (13, (138, 58, 58)), (14, (72, 104, 78)))):
        y = 59 - k * 3; x = 3 + k % 2; box(x, y, x + w, y + 3, c); box(x, y, x + w, y + 1, mul(c, 1.35)); box(x + w - 2, y + 1, x + w, y + 2, (232, 220, 190)); box(x + 3, y, x + 4, y + 3, (220, 172, 88))
    box(28, 60, 42, 62, (232, 216, 180)); box(28, 60, 42, 61, (250, 240, 212)); box(27, 61, 29, 63, (200, 178, 140)); [px(x, 61, (150, 124, 100)) for x in range(31, 41, 2)]
    art(['.......w', '......ww', '.....wwg', '.....wwg', '....wwg.', '....wg..', '...wg...', '...w....', '..kkk...', '.tttttd.', 'tTttttdd', 'tTtttddd', 'tttttddd'], 42, 49, dict(w=(242, 242, 250), g=(178, 186, 210), k=(40, 30, 44), t=(150, 62, 74), T=(232, 150, 150), d=(98, 38, 58)))
    box(20, 60, 27, 62, (150, 112, 62)); box(20, 60, 27, 61, (226, 180, 98)); box(22, 51, 25, 60, (244, 232, 204)); box(24, 51, 25, 60, (204, 184, 156)); box(21, 54, 22, 57, (244, 232, 204))
    art(['..r..', '.ro..', '.roo.', 'royor', 'oywyo', '.ywy.', '..k..'], 21, 44, dict(r=(232, 112, 50), o=(255, 168, 66), y=(255, 220, 116), w=(255, 252, 226), k=(70, 50, 50)))
    # 벽에 붙인 도면
    for x, y, w, h in ((3, 34, 11, 13), (15, 30, 10, 12), (7, 19, 9, 11), (180, 14, 12, 14), (184, 32, 11, 13)):
        box(x, y, x + w, y + h, (212, 196, 162)); box(x, y, x + w, y + 1, (238, 226, 194)); box(x + w - 1, y, x + w, y + h, (164, 144, 118)); box(x, y + h - 1, x + w, y + h, (164, 144, 118)); px(x + w // 2, y, (196, 74, 62))
        if w % 2:                                                                       # 마법진 도면
            q = w // 2; cy = y + h // 2; ink = (112, 98, 128); d = np.hypot(XX - (x + q), YY - cy); put(np.abs(d - (q - 1.6)) < .5, ink); px(x + q, cy, (196, 74, 62)); [px(x + q + i, cy + j, ink) for i, j in ((0, -1), (0, 1), (-1, 0), (1, 0))]
        else: [box(x + 2, y + 3 + k * 2, x + w - 2 - k % 2 * 2, y + 4 + k * 2, (142, 122, 108)) for k in range((h - 4) // 2)]
    # ── 혼천의: 놋쇠 고리 셋과 받침
    g, gl, gd = (204, 150, 72), (252, 212, 126), (122, 80, 48); cx, cy, r = 184, 60, 13
    box(cx - 1, 72, cx + 2, 90, g); box(cx - 1, 72, cx, 90, gl); box(cx + 1, 72, cx + 2, 90, gd); box(cx - 3, 78, cx + 4, 80, g); box(cx - 3, 78, cx + 4, 79, gl); box(cx - 8, 90, cx + 9, 92, g); box(cx - 8, 90, cx + 9, 91, gl); box(cx - 10, 92, cx + 11, 93, gd)
    def ring(rx, ry, rot, back):
        for k in range(260):
            a = k * 2 * math.pi / 260; x, y = rx * math.cos(a), ry * math.sin(a); X, Y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
            if back == (math.sin(a) < 0): px(round(cx + X), round(cy + Y), gd if back else gl if Y < -2 or X < -5 else g)
    for b in (True, False):
        for q in ((r, r, 0), (r, 4.2, -.45), (r - 2, 3.6, .9)): ring(*q, back=b)
        if b:
            for j, w in ((-4, 2), (-3, 4), (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5), (3, 4), (4, 2)): box(cx - w + 1, cy + j, cx + w, cy + j + 1, (70, 124, 168)); box(cx - w + 1, cy + j, cx - w + 3, cy + j + 1, (150, 204, 224))
            for a, b2 in ((0, -2), (1, -2), (2, -1), (1, 0), (-1, 2), (0, 2), (2, 3)): px(cx + a, cy + b2, (110, 164, 118))
    # ── 오른쪽 낮은 책장
    box(152, 74, 170, 96, wdk); box(152, 74, 170, 75, wlt); box(151, 73, 171, 74, (150, 110, 82)); box(152, 84, 170, 85, wood); box(152, 95, 170, 96, wood)
    for row, y1 in ((0, 84), (1, 95)):
        x = 153
        while x < 169:
            w = R.choice((2, 2, 3)); h = R.choice((7, 8, 6)); c = R.choice(((132, 58, 60), (56, 86, 124), (80, 108, 80), (158, 118, 64), (104, 72, 122)))
            if x + w > 169: break
            box(x, y1 - h, x + w, y1, c); box(x, y1 - h, x + 1, y1, mul(c, 1.35)); box(x, y1 - h + 2, x + w, y1 - h + 3, (222, 178, 96)); x += w
    box(155, 67, 160, 73, (96, 176, 196)); box(155, 67, 156, 73, (190, 236, 240)); box(156, 64, 159, 67, (170, 214, 222)); box(156, 63, 159, 64, (142, 100, 74)); box(163, 69, 168, 73, (190, 96, 132)); box(163, 69, 164, 73, (244, 170, 190)); box(164, 66, 167, 69, (226, 178, 194)); box(164, 65, 167, 66, (142, 100, 74))
    # ── 빛: 촛불은 따뜻하게, 창 둘레는 서늘하게
    light(23, 47, 40, (120, 62, 12), .62, 5); light(23, 47, 14, (110, 66, 20), .5, 3); light(100, 34, 52, (10, 26, 44), .7, 4, mask=~inn); light(184, 58, 22, (50, 30, 8), .4, 3)
    vignette(.34, .24)
if __name__ == '__main__':
    scene(); finish('magus', 'magus.png', 'magus', dx=0, shade=(17, 2.6))
