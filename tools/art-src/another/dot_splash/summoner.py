# 소환사 선택 화면 '이차원의 서고' (12-26) — 예전 배경(양옆으로 멀어지는 책장·이차원으로 난 둥근 돌문·바닥 소환진)을 인물과 같은 도트 굵기로 다시 그림
# 실행: python3 summoner.py [write] → splashes/summoner_robe.png
from base import *
R = random.Random(12)
VX, VY = 99.5, 44.                                                                      # 소실점

def scene():
    n1 = np.random.RandomState(4)
    # ── 뒷벽
    img[:] = 0; bricks(np.ones((H, W), bool), (62, 56, 84), 9, 5, 8, .74, .08, 1.10)
    # ── 바닥 돌판 (가운데로 모임)
    for y in range(74, H):
        for x in range(W):
            z = 60. / (y - VY); u = (x - VX) * z / 24.; v = z * 5.2; k, m = int(math.floor(u + .5)), int(math.floor(v)); f, g = u + .5 - k, v - m
            c = mul((66, 62, 96), .90 + .07 * ((k * 5 + m * 3) % 4)); e = (y - VY) / 60.
            px(x, y, mul(c, .62) if f * 24 / z < 1 or int(60. / (y + 1 - VY) * 5.2) != m else mul(c, 1.16) if f * 24 / z < 2 else c)
    # ── 돌문: 돌 테와 룬, 안쪽은 이차원의 성운
    cx, cy, r0, r1 = 100, 42, 31, 38; dx, dy = XX + .5 - cx, YY + .5 - cy; d = np.hypot(dx, dy); an = np.arctan2(dy, dx); up = YY < 76
    for r, k in ((r1 + 3, .72), (r1 + 1.6, .55)): img[(d < r) & up] = (img[(d < r) & up] * k).astype(int)
    seg = np.floor((an / (2 * math.pi) + .5) * 26).astype(int); f = ((an / (2 * math.pi) + .5) * 26) % 1; lit = -(dx * .5 + dy * .86) / np.maximum(d, 1)
    ring = (d >= r0) & (d < r1) & up
    for s in range(26):
        m = ring & (seg == s); c = mul((112, 104, 142), 1 + .07 * ((s * 7) % 3 - 1)); base_ = np.array([mul(c, 1 + .20 * v) for v in np.round(lit * 2) / 2.] if False else c)
        img[m] = np.clip(np.array(c) * (1 + .22 * np.round(lit[m] * 2)[:, None] / 2.), 0, 255).astype(int)
    put(ring & ((f < .10) | (d < r0 + 1.1)), (52, 46, 76)); put(ring & (d > r1 - 1.1) & (lit > .1), (164, 158, 190))
    for s in range(26):                                                                 # 룬
        a = ((s + .55) / 26. - .5) * 2 * math.pi; x, y = cx + math.cos(a) * 34.6, cy + math.sin(a) * 34.6
        if y > 73: continue
        for i, j in ((( 0, -1), (0, 0), (0, 1), (1, 0)), ((-1, 0), (0, 0), (0, -1), (1, 1)), ((0, -1), (0, 0), (0, 1), (-1, -1)), ((-1, 0), (0, 0), (1, 0), (0, 1)))[s % 4]: px(x + i, y + j, (170, 142, 255) if (i, j) != (0, 0) else (226, 208, 255))
    inn = (d < r0) & up
    # 소용돌이 성운: 중심에서 바깥으로 감기는 팔 둘 + 구름결
    def noise(sc, seed):
        g = np.random.RandomState(seed).rand(70, 70); x, y = XX / sc + 7, YY / sc + 5; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return g[j, i] * (1 - u) * (1 - v) + g[j, i + 1] * u * (1 - v) + g[j + 1, i] * (1 - u) * v + g[j + 1, i + 1] * u * v
    n = noise(9., 3) * .6 + noise(4.5, 5) * .4; arm = .5 + .5 * np.cos(2 * an - d * .20 + n * 2.6); t = .30 + .34 * arm + .30 * (n - .5) + .42 * np.clip(1 - d / 27., 0, 1) - .20 * (d > r0 - 3)
    put(inn, pick([(34, 22, 74), (54, 34, 116), (82, 54, 164), (112, 82, 208), (148, 118, 238), (186, 162, 252), (218, 204, 255)], np.clip(t, 0, 1), .5))
    for _ in range(40):
        a, q = R.random() * 6.283, math.sqrt(R.random()) * (r0 - 3); x, y = int(cx + math.cos(a) * q), int(cy + math.sin(a) * q)
        if y < 75: px(x, y, R.choice(((255, 255, 255), (206, 222, 255), (150, 206, 255))))
    for x, y in ((82, 24), (121, 20), (77, 50), (126, 55), (104, 14)):
        for i, j, c in ((0, 0, (255, 255, 255)), (1, 0, (190, 200, 255)), (-1, 0, (190, 200, 255)), (0, 1, (190, 200, 255)), (0, -1, (190, 200, 255))): px(x + i, y + j, c)
    # 문 앞 두 단
    for y, w, c in ((71, 44, (120, 112, 150)), (74, 50, (104, 98, 134))):
        box(100 - w, y, 100 + w, y + 1, mul(c, 1.28)); box(100 - w, y + 1, 100 + w, y + 3, mul(c, .72)); [box(x, y + 1, x + 1, y + 3, mul(c, .5)) for x in range(100 - w + 5, 100 + w, 11)]
    # ── 양옆 책장: 앞에서 문 쪽으로 멀어짐
    cols = ((62, 66, 124), (84, 58, 128), (44, 84, 122), (116, 58, 92), (64, 96, 104), (128, 100, 78), (52, 52, 100)); XF = 46; ROW = 8; V0, V1 = -.92, .70
    for side in (0, 1):
        for i in range(XF):
            x = i if side == 0 else W - 1 - i; dd = VX - i; z = VX / dd; near = 1 - i / float(XF)
            bay = z * 100 / 24.; edge = VX / (VX - i - 1) * 100 / 24.; post = int(bay) != int(edge) or i >= XF - 2; b = z * 100 / 5.0; bk = int(b); last = int(VX / max(1, dd - 1) * 100 / 5.0) != bk
            for y in range(H):
                v = (y + .5 - VY) / dd
                if v > V1 or v < V0: 
                    if v < V0: px(x, y, (26, 22, 40))
                    continue
                q = (v - V0) / (V1 - V0) * ROW; row = int(q); g = q - row; shade = .62 + .40 * (i / float(XF))
                h = random.Random(bk * 31 + row * 7 + side * 1000); c = cols[h.randrange(7)]; tall = .20 + h.random() * .22; cell = dd * (V1 - V0) / ROW
                if post: c = (92, 74, 96) if i < XF - 2 else (124, 104, 130); c = mul(c, .8 if side else 1)
                elif g * cell < 1.3: c = (112, 90, 108)
                elif g * cell < 2.4: c = (34, 28, 48)
                elif g < tall or h.random() < .07: c = (30, 24, 44)
                elif last: c = mul(c, .55)
                elif (g - tall) * cell < 1.1: c = mul(c, 1.45)
                elif .60 < g < .60 + 1.05 / cell and bk % 3: c = (206, 170, 104)
                px(x, y, mul(c, shade))
    # ── 바닥 소환진
    e, dist, an2 = oval(100, 87, 58, 14.5); fl = YY > 73; c1, c2, c3 = (112, 78, 214), (158, 128, 250), (214, 196, 255)
    glow = fl & (e < 1.04); img[glow] = np.clip(img[glow] + np.array([10, 4, 26]), 0, 255)
    for r, c, w in ((1., c2, .56), (.86, c1, .52), (.52, c2, .52)): put(fl & (np.abs(dist(r)) < w), c)
    put(fl & (e > .88) & (e < .975) & (np.cos(an2 * 22) > .72), c3)
    pts = [(100 + 58 * .86 * math.cos(k * math.pi / 3 + .52), 87 + 14.5 * .86 * math.sin(k * math.pi / 3 + .52)) for k in range(6)]
    for k in range(6): line(*pts[k], *pts[(k + 2) % 6], c1)
    for x, y in pts: put(fl & (np.hypot((XX + .5 - x) * .5, YY + .5 - y) < 1.3), c3)
    # ── 떠다니는 책과 매달린 등불
    for x, y, c, fl_ in ((47, 24, (78, 92, 190), 0), (138, 28, (170, 70, 104), 1), (48, 55, (134, 84, 186), 1), (137, 52, (62, 126, 156), 0)):   # 펼친 채 비스듬히 뜬 책
        art(['...kk.........', '.kkPPkk...kkk.', 'kcPPPPPkkkPPPk', 'kcPPPPPqPPPPPk', 'kCcPPPPqPPPPck', '.kCcPPPqPPPcCk', '.kgCcPPqPPcCCk', '..kCCccqccCCgk', '..kCCCCkCCCCk.', '...kkkCkCkkk..', '......kkk.....'], x, y,
            dict(k=(26, 18, 38), P=(236, 226, 202), q=(178, 164, 158), c=mul(c, 1.12), C=mul(c, .84), g=(226, 180, 100)), fl_)
    for x in (57, 142):
        box(x, 0, x + 1, 10, (104, 92, 112)); art(['...b...', '..bBb..', '.bBBBb.', '.kwwwk.', '.bwWwb.', '.bWWWb.', '.bwWwb.', '.kwwwk.', '.bBBBb.', '..bbb..', '...b...'], x - 3, 9, dict(k=(74, 58, 66), b=(132, 104, 84), B=(196, 160, 106), w=(108, 178, 244), W=(232, 248, 255))); light(x, 14, 15, (22, 56, 96), .6, 3)
    # ── 빛: 문에서 번지는 보랏빛
    light(100, 44, 74, (40, 22, 84), .55, 5, mask=~inn); light(100, 82, 50, (26, 14, 56), .42, 4, sq=2.8, mask=fl)
    vignette(.30, .22)
if __name__ == '__main__':
    scene(); finish('summoner', 'summoner_robe.png', 'summoner', dx=0, shade=(22, 3))
