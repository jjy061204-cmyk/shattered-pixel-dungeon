# 지하 묘지(11~12층) 32x32 시트 묶음: 큰 벽돌 바닥 · 묘석 · 이끼 낀 막돌 벽 · 해골 벽감 · 유골 선반
import math, random
from PIL import Image
from hd import *
import castle_hd as CH
from castle_hd import (ramp, tone, darken, clamp, bevel, block, rect, ell, poly, BLACK, CLEAR, WOOD, IRON, LEAF, BONE,
                       GOLD, CRYS, ASH, FIRE, BLOOD, T, near_band, far_band, v_band, internal, overhang, face_ends)
import castle_art as CA
import castle_wall as CW
import castle_obj as CO

CFLOOR = ramp('141210', '1d1a17', '27231f', '312c27', '3c3630', '47413a', '544d45', '625a51')
CFLOORW = ramp('121410', '1a1d17', '23271f', '2d3128', '373c31', '42483b', '4f5547', '5d6454')
CSTONE = ramp('0c0d0b', '161915', '20241e', '2b3028', '373d33', '454c40', '555d4f', '677062', '7b8475', '929b8b')
CMARBLE = ramp('0f110f', '1b1e1a', '292d27', '393e36', '4b5147', '5f665a', '757c6f', '8c9385', 'a4ab9c', 'bec4b6')
WEB = (206, 206, 194)
OUT = (10, 12, 10, 255)
DIRT = ramp('0e0b09', '17120e', '211a14')

def use():
    CH.set_mat(stone=CSTONE, floor=CFLOOR, floorw=CFLOORW, wood=WOOD, wooden_tops=False, moss=True)

# ───────────────────────── 바닥: 엇갈려 깐 큰 벽돌 ─────────────────────────

def running():
    L = []
    for c in range(3):
        y0 = [0, 11, 22][c]; hh = [11, 11, 10][c]
        off = [0, 9, 4][c]
        xs = [0, 13] if c != 1 else [0, 17]
        ws = [13, 19] if c != 1 else [17, 15]
        for b in range(2):
            L.append(((xs[b] + off) % 32, y0, ws[b], hh))
    return [(x, y, w, h, x + w > 32) for (x, y, w, h) in L]

def floor(v=0):
    use()
    det = {0: {}, 1: {1: dict(crack=(18, 13)), 4: dict(chips=((0, 0, 'tl'),))},
           2: {2: dict(base=-1, chips=((0, 0, 'br'),)), 3: dict(crack=(6, 25))}}[v]
    cv = CH.brick_floor(variant=v, details=det, layout=running)
    return cv

def brick_at(x, y):
    for i, (x0, y0, w, h, cross) in enumerate(running()):
        if (x - x0) % T < w - 1 and (y - y0) % T < h - 1:
            return i
    return None

# ───────────────────────── 뼈·이끼·버섯 ─────────────────────────

def bone(o, x0, y0, x1, y1, base=4):
    """긴 뼈: 양끝이 뭉툭한 마디. 위쪽을 밝게"""
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    d = {}
    for i in range(n + 1):
        t = i / float(max(n, 1))
        x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
        d[(x, y)] = BONE[base]
        d[(x, y + 1)] = BONE[base - 2]
    for (x, y) in ((x0, y0), (x1, y1)):
        for (dx, dy, k) in ((-1, -1, 1), (1, -1, 1), (-1, 1, -2), (1, 1, -2), (0, -1, 1), (0, 1, -1)):
            d[(x + dx, y + dy)] = BONE[clamp(base + k, BONE)]
    for p, c in d.items():
        o.px(p[0], p[1], c)

SKULL = [  # 6x6 해골 (정면)
    ".3443.",
    "345543",
    "4LL4L4",
    "34L443",
    ".3333.",
    ".2.2..",
]

def skull(o, x, y, R=BONE, dark=(18, 14, 12, 255)):
    for dy, r in enumerate(SKULL):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(x + dx, y + dy, dark if ch == 'L' else R[clamp(int(ch) - (0 if dy < 3 else 1), R)])
    o.px(x + 2, y + 1, R[min(len(R) - 1, 6)])

def bones_tile(v):
    cv = floor(0 if v == 0 else 1)
    o = Obj(32, 32)
    if v == 0:
        o.shadow(14, 20.5, 8, 1.5, 70)
        bone(o, 6, 19, 18, 22); bone(o, 20, 9, 25, 14, 3)
        skull(o, 21, 21)
        for (x, y) in ((8, 8), (10, 9), (12, 9), (14, 8)):        # 갈비뼈 조각
            o.px(x, y, BONE[4]); o.px(x, y + 1, BONE[3]); o.px(x + 1, y + 2, BONE[2])
    else:
        o.shadow(16, 16.5, 9, 1.5, 70)
        bone(o, 4, 12, 13, 10); bone(o, 15, 24, 27, 26, 3); bone(o, 17, 6, 19, 15, 3)
        for (x, y) in ((6, 25), (7, 26), (9, 27), (25, 8), (26, 9)):
            o.px(x, y, BONE[3])
    o.outline((20, 17, 14, 200))
    im = cv.img(); im.alpha_composite(o.img())
    return im

def mortar_set():
    return {(x, y) for y in range(T) for x in range(T) if brick_at(x, y) is None}

def mushroom(o, x, y, h=2, cap=2):
    """창백한 버섯: 짧은 대 + 둥근 갓(위·왼쪽 밝게, 갓 밑 그늘)"""
    for k in range(h):
        o.px(x, y - k, BONE[4]); o.px(x + 1, y - k, BONE[3])
    top = y - h
    for dx in range(-cap, cap + 2):
        o.px(x + dx, top, BONE[5] if dx < 1 else BONE[3])
        o.px(x + dx, top + 1 if dx in (-cap, cap + 1) else top, BONE[2] if dx in (-cap, cap + 1) else o.get(x + dx, top))
    for dx in range(-cap + 1, cap + 1):
        o.px(x + dx, top - 1, BONE[6] if dx < 1 else BONE[5])
    o.px(x, top - 1, BONE[6]); o.px(x - 1, top, BONE[6])

def moss_tile(v):
    cv = floor(0 if v == 0 else 1)
    M = mortar_set()
    nz = vnoise(80 + v, T, 8); nz2 = vnoise(130 + v, T, 4)
    for (x, y) in M:
        if nz[y][x] > (0.05 if v == 0 else 0.2) and nz2[y][x] > -0.2:
            cv.put(x, y, LEAF[3] if h2(v, x, y) < 0.55 else LEAF[2])
            for (dx, dy) in ((0, -1), (1, 0), (0, 1)):
                X, Y = (x + dx) % T, (y + dy) % T
                if (X, Y) not in M and h2(v + 3, X, Y) < 0.45:
                    cv.put(X, Y, LEAF[4] if h2(v + 4, X, Y) < 0.5 else LEAF[3])
    o = Obj(32, 32)
    spots = [(7, 13, 2, 2), (11, 14, 1, 1), (22, 24, 2, 2), (26, 25, 1, 1), (15, 30, 1, 1)] if v == 0 else \
            [(18, 11, 2, 2), (22, 12, 1, 1), (6, 27, 2, 1)]
    for (x, y, h, c) in spots:
        mushroom(o, x, y, h, c)
    o.outline((16, 14, 12, 220))
    im = cv.img(); im.alpha_composite(o.img())
    return im

def embers(v):
    old = CA.floor
    CA.floor = floor
    try:
        return CA.embers_tile(v).img()
    finally:
        CA.floor = old

# ───────────────────────── 묘석 ─────────────────────────

SWORD = [
    "....22....",
    "....22....",
    ".....2....",
    "..222222..",
    ".22222222.",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    "....22....",
    ".....2....",
]

def grave(mark):
    use()
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, CFLOOR[1])
    slab = rect(1, 1, 30, 30)
    for (x, y), c in bevel(slab, CSTONE, 5).items():
        cv.put(x, y, c)
    # 안쪽 테 (새긴 홈)
    for x in range(4, 28):
        cv.put(x, 4, CSTONE[3]); cv.put(x, 27, CSTONE[6])
    for y in range(4, 28):
        cv.put(4, y, CSTONE[3]); cv.put(27, y, CSTONE[6])
    # 얼룩·이끼
    nz = vnoise(7 + (mark == 'skull'), T, 8)
    for y in range(2, 30):
        for x in range(2, 30):
            c = cv.get(x, y)
            if c in CSTONE and nz[y][x] > 0.5:
                cv.put(x, y, tone(CSTONE, c, -1))
    for (x, y) in ((2, 28), (3, 28), (2, 27), (28, 3), (29, 3), (29, 4), (3, 29)):
        cv.put(x, y, LEAF[3])
    if mark == 'sword':
        # 새긴 홈: 홈 안은 어둡고, 아래·오른쪽 가장자리는 빛을 받음
        cells = {(11 + dx, 6 + dy) for dy, r in enumerate(SWORD) for dx, ch in enumerate(r) if ch != '.'}
        for (x, y) in cells:
            cv.put(x, y, CSTONE[2] if (x - 1, y) not in cells or (x, y - 1) not in cells else CSTONE[3])
        for (x, y) in cells:
            for (dx, dy) in ((1, 0), (0, 1)):
                if (x + dx, y + dy) not in cells:
                    cv.put(x + dx, y + dy, CSTONE[7])
    else:
        # 해골 새김 (홈은 어둡게, 아래 모서리는 밝게)
        for dy, r in enumerate(["..XXXX..", ".XXXXXX.", "XX..X..X", "XX..X..X", "XXXXXXXX", ".XX..XX.", "..XXXX..",
                                "..X.X.X.", ".......X"][:8]):
            for dx, ch in enumerate(r):
                if ch == 'X':
                    cv.put(12 + dx, 8 + dy * 2, CSTONE[3]); cv.put(12 + dx, 9 + dy * 2, CSTONE[3])
                elif ch == '.' and 1 < dy < 4 and dx in (2, 3, 5, 6):
                    cv.put(12 + dx, 8 + dy * 2, CSTONE[1]); cv.put(12 + dx, 9 + dy * 2, CSTONE[2])
    # 닳은 글씨 (짧은 홈 두 줄)
    for (y, xs) in ((24, (8, 9, 10, 12, 13, 16, 17, 18, 20, 22, 23)), (26, (10, 11, 13, 15, 16, 19, 20))):
        for x in xs:
            cv.put(x, y, CSTONE[3])
    return cv.img()

# ───────────────────────── 계단·우물·받침대 ─────────────────────────

def stairs_up():
    use()
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for (y0, t) in [(1, 3), (7, 3), (13, 4), (19, 5), (25, 6)]:
        rows = [t - 1, t, t + 1, t - 3, t - 2, t - 2]
        for k, tt in enumerate(rows):
            y = y0 + k
            if y > 31: continue
            for x in range(5, 27):
                tt2 = tt + (1 if x < 8 else 0) - (1 if x > 23 else 0)
                if k < 3 and h2(y0, x // 3, k) < 0.15: tt2 -= 1       # 닳아 패인 디딤판
                cv.put(x, y, CSTONE[clamp(tt2, CSTONE)])
    for x in range(5, 27):
        cv.put(x, 0, CSTONE[1])
    for y in range(T):
        for (x, t) in ((0, 2), (1, 6), (2, 8), (3, 7), (4, 4), (27, 3), (28, 6), (29, 7), (30, 6), (31, 2)):
            tt = t
            if y % 8 == 7 and 0 < x < 31 and x not in (4, 27): tt = 3
            cv.put(x, y, CSTONE[tt])
    for (x, y) in ((2, 5), (3, 5), (2, 6), (29, 20), (28, 21), (29, 21)):
        cv.put(x, y, LEAF[3])
    return cv.img()

def stairs_down():
    use()
    cv = Canvas()
    fl = floor(0)
    for y in range(T):
        for x in range(T):
            cv.put(x, y, fl.get(x, y))
    x0, x1, y0, y1 = 3, 28, 3, 29
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cv.put(x, y, BLACK)
    for (a, b, lv) in [(24, 28, 5), (19, 23, 4), (14, 18, 3), (10, 13, 2), (7, 9, 1)]:
        for y in range(a, b + 1):
            for x in range(x0 + 2, x1 - 1):
                t = lv + (1 if y == a else 0) - (1 if y == b else 0)
                cv.put(x, y, CSTONE[clamp(t, CSTONE)])
    for y in range(y0 - 2, y1 + 3):
        for x in range(x0 - 2, x1 + 3):
            if x0 <= x <= x1 and y0 <= y <= y1: continue
            d_top, d_bot, d_l = y0 - y, y - y1, x0 - x
            if d_top > 0: t = 6 if d_top == 2 else 7
            elif d_bot > 0: t = 4 if d_bot == 1 else 3
            elif d_l > 0: t = 6 if d_l == 2 else 7
            else: t = 4 if x - x1 == 1 else 3
            cv.put(x, y, CSTONE[t])
    for x in range(x0, x1 + 1):
        cv.put(x, y0, CSTONE[1]); cv.put(x, y0 + 1, BLACK)
    for y in range(y0, y1 + 1):
        cv.put(x0, y, CSTONE[1]); cv.put(x1, y, CSTONE[0])
    return cv.img()

def well(full):
    old = (CA.floor, CA.STONE)
    CA.floor = floor; CA.STONE = CSTONE
    try:
        return CA.well(full).img()
    finally:
        CA.floor, CA.STONE = old

def pedestal():
    use()
    cv = floor(0)
    for (x, y) in {(x + 1, y + 1) for x in range(4, 28) for y in range(5, 29)} - {(x, y) for x in range(4, 28) for y in range(5, 29)}:
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    for (x, y), c in bevel(rect(4, 5, 27, 28), CSTONE, 5).items():
        cv.put(x, y, c)
    for (x, y), c in bevel(rect(7, 8, 24, 25), CSTONE, 6).items():
        cv.put(x, y, c)
    for x in range(7, 25):
        cv.put(x, 26, CSTONE[3])
    # 가운데 새긴 촛농 자국과 작은 해골 문양
    for (x, y) in ((15, 15), (16, 15), (14, 16), (17, 16), (15, 17), (16, 17), (15, 18), (16, 18)):
        cv.put(x, y, CSTONE[3])
    for (x, y) in ((14, 16), (17, 16)):
        cv.put(x, y, CSTONE[2])
    for (x, y) in ((6, 27), (7, 27), (26, 6)):
        cv.put(x, y, LEAF[3])
    return cv.img()

def chasm_floor():
    use()
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    fl = floor(0)
    for x in range(T):
        cv.put(x, 0, CFLOOR[5]); cv.put(x, 1, CFLOOR[3])
        for y in range(2, 7):
            cv.put(x, y, darken(fl.get(x, (y * 3) % T), 0.62 - (y - 2) * 0.11))
    for (x, y) in ((6, 7), (6, 8), (20, 7), (20, 8), (20, 9), (28, 7)):
        cv.put(x, y, LEAF[1])
    return cv.img()

def chasm_grave():
    use()
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        cv.put(x, 0, CSTONE[6]); cv.put(x, 1, CSTONE[5])
        for y in range(2, 8):
            cv.put(x, y, darken(CSTONE[4], 0.8 - (y - 2) * 0.12))
        if x % 16 in (0, 15):
            for y in range(0, 6):
                cv.put(x, y, CSTONE[2])
    return cv.img()

def floor_tiles():
    use()
    F = {}
    F['FLOOR'] = floor(0).img(); F['FLOOR_ALT1'] = floor(1).img(); F['FLOOR_ALT2'] = floor(2).img()
    F['FLOOR_DECO'] = bones_tile(0); F['FLOOR_DECO_ALT'] = bones_tile(1)
    F['GRASS'] = moss_tile(0); F['GRASS_ALT'] = moss_tile(1)
    F['EMBERS'] = embers(0); F['EMBERS_ALT'] = embers(1)
    F['FLOOR_SP'] = grave('sword'); F['FLOOR_SP_ALT'] = grave('skull')
    F['ENTRANCE'] = stairs_up(); F['EXIT'] = stairs_down()
    F['WELL'] = well(True); F['EMPTY_WELL'] = well(False)
    F['PEDESTAL'] = pedestal()
    F['CHASM_FLOOR'] = chasm_floor(); F['CHASM_FLOOR_SP'] = chasm_grave(); F['CHASM_WATER'] = CA.chasm_water().img()
    return F

def carpet_edges():
    return None

WATER_RIMS = [lambda c: tone(CFLOOR, c, 3) if c in CFLOOR else tone(CFLOORW, c, 3),
              lambda c: tone(CFLOOR, c, -1) if c in CFLOOR else tone(CFLOORW, c, -1)]

# ───────────────────────── 벽면: 이끼 낀 막돌 ─────────────────────────

RUBBLE = [  # (위 행, 아래 행, [(시작 x, 폭)])
    (8, 15, [(3, 11), (14, 9), (23, 12)]),
    (16, 23, [(9, 14), (23, 10), (1, 8)]),
    (24, 31, [(0, 9), (9, 13), (22, 10)]),
]

def rubble(cv, alt=False):
    R = CSTONE
    for y in range(8, 32):
        for x in range(T):
            cv.put(x, y, R[2])
    k = 0
    for ci, (y0, y1, stones) in enumerate(RUBBLE):
        for si, (x0, w) in enumerate(stones):
            k += 1
            t = (5, 6, 5, 4, 6, 5, 5, 4, 6)[k - 1]
            h = y1 - y0 + (0 if ci < 2 else 1)
            chips, crack = (), None
            if alt and k == 2: crack = ((x0 + 4) % T, y0 + 1)
            if alt and k == 6: chips = ((0, 0, 'tr'),); t -= 1
            block(cv, x0, y0, w - 1, h - 1 if ci < 2 else h - 1, R, t, noise=CH.SNOISE, seed=200 + k + (30 if alt else 0),
                  period=T, top=2, left=1, bottom=1, right=1, grain=0.0, chips=chips, crack=crack)
            CH.mottle(cv, x0, y0, w - 1, h - 1, R, 300 + k)
            # 둥글게 닳은 모서리
            for (cx, cy) in ((x0, y0), (x0 + w - 2, y0), (x0, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
                cv.put(cx % T, cy, R[2])
    # 줄눈 이끼 + 물 스민 얼룩
    nz = vnoise(41 + alt, T, 8)
    for y in range(8, 32):
        for x in range(T):
            if cv.get(x, y) == R[2] and nz[y][x] > (0.25 if not alt else 0.0):
                cv.put(x, y, LEAF[3] if h2(9, x, y) < 0.5 else LEAF[2])
    if alt:
        for (x, y0, n) in ((7, 9, 9), (19, 12, 7), (27, 17, 8)):
            for y in range(y0, y0 + n):
                c = cv.get(x, y)
                if c in R: cv.put(x, y, tone(R, c, -1))
    for x in range(T):
        cv.put(x, 8, tone(R, cv.get(x, 8), -3)); cv.put(x, 9, tone(R, cv.get(x, 9), -2))
        cv.put(x, 10, tone(R, cv.get(x, 10), -1))
        cv.put(x, 31, R[1])

def wall_face(alt=False, open_l=False, open_r=False):
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    moss_top(cv)
    rubble(cv, alt)
    face_ends(cv, open_l, open_r)
    return cv

def moss_top(cv, y0=0):
    """갓돌 위 이끼 몇 덩이"""
    for x in range(T):
        n = CH.SNOISE[3][x]
        if n > 0.35:
            cv.put(x, y0 + 1, LEAF[4] if h2(2, x, 0) < 0.5 else LEAF[3])
            if n > 0.5: cv.put(x, y0 + 2, LEAF[3])
            if n > 0.6: cv.put(x, y0, LEAF[5])

def skull_niche_on(cv):
    hole = set()
    for y in range(12, 28):
        for x in range(10, 22):
            if y < 17:
                if (x + 0.5 - 16) ** 2 / 36.0 + (y + 0.5 - 17) ** 2 / 25.0 <= 1: hole.add((x, y))
            else:
                hole.add((x, y))
    ring = set()
    for y in range(10, 29):
        for x in range(8, 24):
            if y < 17:
                if (x + 0.5 - 16) ** 2 / 64.0 + (y + 0.5 - 17) ** 2 / 49.0 <= 1: ring.add((x, y))
            else:
                ring.add((x, y))
    ring -= hole
    for (x, y), c in bevel(ring, CSTONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((10, 13), (13, 11), (16, 10), (19, 11), (22, 13)):
        if (x, y) in ring: cv.put(x, y, CSTONE[3])
    for (x, y) in hole:
        cv.put(x, y, (10, 9, 8, 255) if y < 22 else (16, 14, 12, 255))
    # 벽감 바닥 + 해골
    for x in range(10, 22):
        cv.put(x, 27, CSTONE[6]); cv.put(x, 28, CSTONE[4])
    o = Obj(32, 32)
    big = [
        "..3444..",
        ".345543.",
        "34555543",
        "4LL54LL4",
        "4LL44LL3",
        "34443443",
        ".33L333.",
        "..3333..",
        "..2.2.2.",
    ]
    for dy, r in enumerate(big):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(12 + dx, 18 + dy, (14, 12, 10, 255) if ch == 'L' else BONE[clamp(int(ch) + 1 - (1 if dy > 5 else 0), BONE)])
    o.px(14, 19, BONE[6])
    o.outline((12, 10, 9, 255))
    im = cv.img(); im.alpha_composite(o.img())
    return im

def epitaph_on(cv):
    plate = rect(6, 10, 25, 28)
    for (x, y), c in bevel(plate, CSTONE, 7).items():
        cv.put(x, y, c)
    # 위가 둥근 비석 모양의 안쪽 판
    inner = {(x, y) for x in range(8, 24) for y in range(12, 27)
             if y >= 15 or ((x + 0.5 - 16) / 8.0) ** 2 + ((y + 0.5 - 15) / 3.4) ** 2 <= 1}
    for (x, y) in inner:
        cv.put(x, y, CSTONE[6] if h2(4, x, y) > 0.1 else CSTONE[5])
    for (x, y) in inner:
        if (x - 1, y) not in inner or (x, y - 1) not in inner: cv.put(x, y, CSTONE[4])
        if (x + 1, y) not in inner or (x, y + 1) not in inner: cv.put(x, y, CSTONE[8])
    # 위에 새긴 해골
    sk = [".XXXX.", "XXXXXX", "X..X.X", "XXXXXX", ".X.X.."]
    for dy, r in enumerate(sk):
        for dx, ch in enumerate(r):
            if ch == 'X': cv.put(13 + dx, 13 + dy, CSTONE[3])
            elif 1 < dy < 3: cv.put(13 + dx, 13 + dy, CSTONE[1])
    # 닳아 지워진 글씨 세 줄
    rnd = random.Random(3)
    for y in (20, 22, 24):
        x = 10
        while x < 22:
            w = rnd.randint(1, 3)
            for k in range(w):
                if x + k < 22:
                    cv.put(x + k, y, CSTONE[3]); cv.put(x + k, y + 1, CSTONE[7])
            x += w + rnd.randint(1, 2)
    for x in range(7, 27):
        cv.put(x, 29, darken(cv.get(x, 29), 0.6))
    for (x, y) in ((6, 27), (6, 28), (7, 28), (25, 10), (24, 10), (25, 11)):
        cv.put(x, y, LEAF[3])
    return cv.img()

def loculi_face(alt, open_l=False, open_r=False):
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    moss_top(cv)
    R = CSTONE
    for y in range(8, 32):
        for x in range(T):
            cv.put(x, y, R[5])
    # 칸막이 돌 (가로 선반 셋, 세로 기둥은 x=0과 16)
    for (y0, y1) in ((8, 10), (19, 21), (30, 31)):
        for x in range(T):
            for y in range(y0, y1 + 1):
                t = 7 if y == y0 else (5 if y < y1 else 3)
                cv.put(x, y, R[t])
    for xp in (0, 16):
        for y in range(8, 32):
            cv.put(xp, y, R[6]); cv.put(xp + 1, y, R[4])
    o = Obj(32, 32)
    def niche(x0, y0):
        for y in range(y0, y0 + 8):
            for x in range(x0, x0 + 14):
                cv.put(x, y, (12, 11, 9, 255) if y < y0 + 6 else (20, 18, 15, 255))
    for (x0, y0) in ((2, 11), (18, 11), (2, 22), (18, 22)):
        niche(x0, y0)
    if not alt:
        for (x, y) in ((3, 13), (9, 13), (6, 12)):
            skull(o, x, y)
        for (x, y) in ((19, 24), (25, 24)):
            skull(o, x, y)
        bone(o, 20, 16, 29, 17, 4); bone(o, 19, 18, 28, 18, 3)
        bone(o, 4, 28, 13, 27, 4)
    else:
        # 유골함(작은 항아리) 둘 + 해골 더미
        for (cx, R2) in ((22.5, IRON), (27.5, WOOD)):
            m = ell(cx, 15.5, 2.6, 3.0)
            for (x, y), c in sphere(m, R2, 5, cx - 0.8, 14.5, 2.6, 3.0).items():
                o.px(x, y, c)
            o.px(int(cx), 12, R2[6]); o.px(int(cx) - 1, 12, R2[4])
        for (x, y) in ((4, 13), (9, 13)):
            skull(o, x, y)
        for (x, y) in ((19, 24), (24, 24), (21, 22)):
            skull(o, x, y)
        bone(o, 3, 27, 12, 28, 4)
    o.outline((10, 9, 8, 255))
    im = cv.img(); im.alpha_composite(o.img())
    if open_l:
        for y in range(8, 32):
            im.putpixel((0, y), R[7])
    if open_r:
        for y in range(8, 32):
            im.putpixel((31, y), R[2])
    return im

def doorway_on(cv):
    hole = set(); ring = set()
    for y in range(10, 32):
        for x in range(6, 26):
            dy = y + 0.5 - 19
            if y >= 19 or (x + 0.5 - 16) ** 2 / 100.0 + dy * dy / 81.0 <= 1: ring.add((x, y))
            if 9 <= x <= 22 and (y >= 19 or (x + 0.5 - 16) ** 2 / 49.0 + dy * dy / 49.0 <= 1): hole.add((x, y))
    ring -= hole
    for (x, y), c in bevel(ring, CSTONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((8, 14), (11, 11), (16, 10), (20, 11), (23, 14), (6, 22), (25, 22)):
        if (x, y) in ring: cv.put(x, y, CSTONE[3])
    for (x, y) in hole:
        cv.put(x, y, (8, 8, 7, 255) if y < 18 else BLACK)
    return cv.img()

def face(kind, open_l, open_r):
    use()
    if kind in ('wall', 'wall_alt'):
        return wall_face(kind == 'wall_alt', open_l, open_r).img()
    if kind in ('shelf_a', 'shelf_b'):
        return loculi_face(kind == 'shelf_b', open_l, open_r)
    cv = wall_face(False, open_l, open_r)
    return {'deco': skull_niche_on, 'deco_alt': epitaph_on, 'door': doorway_on}[kind](cv)

def internal_img(bits, wood):
    use()
    return internal(bits, wood).img()

def overhang_img(bits, wood):
    use()
    cv = overhang(bits, wood)
    moss_top(cv, 16)
    return cv.img()

# ───────────────────────── 묘지 문 (둥근 아치, 쇠징 박은 검은 문 + 작은 쇠창살 창) ─────────────────────────

def round_arch(x0, x1, ys, y_bot):
    cx = (x0 + x1 + 1) / 2.0; rx = (x1 - x0 + 1) / 2.0
    m = set()
    for y in range(int(ys - rx) - 1, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y >= ys or ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - ys) / (rx * 0.9)) ** 2 <= 1:
                m.add((x, y))
    return m

def crypt_frame(cv):
    outer = round_arch(3, 28, 15, 39)
    inner = round_arch(7, 24, 16, 39)
    for (x, y), c in bevel(outer - inner, CSTONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((5, 10), (8, 6), (12, 4), (19, 4), (23, 6), (26, 10), (4, 20), (27, 20), (4, 29), (27, 29)):
        for dx in (0, 1):
            p = (x + dx if x < 16 else x - dx, y)
            if p in outer - inner: cv.put(p[0], p[1], CSTONE[3])
    # 쐐기돌 (가운데 맨 위)
    for (x, y) in ((15, 1), (16, 1), (15, 2), (16, 2), (15, 3), (16, 3)):
        cv.put(x, y, CSTONE[8] if x == 15 else CSTONE[6])
    for x in range(4, 28):
        cv.put(x, 39, CSTONE[7] if x < 27 else CSTONE[5])
    for (x, y) in ((3, 37), (4, 38), (28, 36)):
        cv.put(x, y, LEAF[3])
    return inner

def crypt_leaf(cv, inner):
    for (x, y) in inner:
        if y >= 39: continue
        k = (x - 7) % 6
        t = 3 if k in (1, 2, 3) else (4 if k == 0 else (2 if k == 4 else 1))
        if h2(21, x, y // 4) < 0.12 and k in (1, 2, 3): t -= 1
        cv.put(x, y, WOOD[clamp(t, WOOD)])
    for (x, y) in inner:
        if y < 39 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
            cv.put(x, y, WOOD[0])
    # 쇠징 줄
    for y in (14, 24, 34):
        for x in range(9, 24, 3):
            if (x, y) in inner:
                cv.put(x, y, IRON[7]); cv.put(x + 1, y + 1, IRON[2])
    # 작은 쇠창살 창
    for y in range(17, 23):
        for x in range(13, 19):
            cv.put(x, y, (6, 6, 6, 255) if x not in (14, 16) and y not in (19,) else IRON[5 if x < 16 else 4])
    for x in range(12, 20):
        cv.put(x, 16, IRON[4]); cv.put(x, 23, IRON[3])
    for y in range(16, 24):
        cv.put(12, y, IRON[5]); cv.put(19, y, IRON[3])

def cdoor(kind):
    cv = Canvas(32, 40)
    inner = crypt_frame(cv)
    if kind == 'open':
        for (x, y) in inner:
            if y < 39: cv.put(x, y, BLACK)
        for y in range(33, 39):
            for x in range(8, 24):
                if (x, y) in inner:
                    cv.put(x, y, CFLOOR[clamp(int((y - 32) / 7.0 * 4), CFLOOR)] if (x + y) % 5 else CFLOOR[1])
        for y in range(10, 39):
            for x in range(7, 11):
                if (x, y) in inner:
                    cv.put(x, y, WOOD[{7: 4, 8: 3, 9: 2, 10: 1}[x]])
        return cv
    if kind == 'crystal':
        for (x, y) in inner:
            if y >= 39: continue
            f = ((x * 2 + y) // 5 + (x - y * 2) // 7) % 4
            cv.put(x, y, CRYS[(2, 3, 4, 3)[f]])
        for (x, y) in inner:
            if y < 39 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
                cv.put(x, y, CRYS[0])
        for (x, y) in ((12, 14), (13, 13), (12, 22), (18, 26), (19, 25), (16, 9)):
            cv.put(x, y, CRYS[5])
        return cv
    crypt_leaf(cv, inner)
    for (x, y, c) in ((21, 28, IRON[6]), (22, 28, IRON[4]), (20, 29, IRON[6]), (23, 29, IRON[3]), (20, 30, IRON[5]),
                      (23, 30, IRON[3]), (21, 31, IRON[4]), (22, 31, IRON[2])):
        cv.put(x, y, c)
    if kind == 'locked':
        # 가로지른 쇠사슬 + 자물쇠
        for x in range(8, 24):
            cv.put(x, 27 + (1 if (x // 2) % 2 else 0), IRON[6] if x % 2 else IRON[4])
        for (x, y), c in bevel(rect(13, 26, 18, 32), IRON, 5).items():
            cv.put(x, y, c)
        for (x, y) in ((14, 24), (14, 25), (15, 23), (16, 23), (17, 24), (17, 25)):
            cv.put(x, y, IRON[6] if x < 16 else IRON[4])
        cv.put(15, 28, GOLD[4]); cv.put(16, 28, GOLD[2]); cv.put(15, 29, GOLD[1])
    return cv

def doors():
    return {k: cdoor(k).img() for k in ('closed', 'open', 'locked', 'crystal')}

side_door = CW.side_door

def threshold():
    use()
    cv = floor(0)
    for y in range(0, 5):
        for x in range(8, 24):
            t = 7 if y == 0 else (6 if y < 3 else 4)
            if x == 8: t += 1
            if x == 23: t -= 2
            cv.put(x, y, CSTONE[clamp(t, CSTONE)])
    for x in range(8, 24):
        cv.put(x, 5, darken(cv.get(x, 5), 0.55))
    return cv.img()

def exits():
    out = []
    for locked in (False, True):
        cv = wall_face(False)
        hole = round_arch(9, 22, 19, 31)
        ring = round_arch(7, 24, 18, 31) - hole
        for (x, y), c in bevel(ring, CSTONE, 6).items():
            cv.put(x, y, c)
        for (x, y) in hole:
            cv.put(x, y, BLACK)
        for (a, lv) in ((29, 4), (26, 3), (23, 2), (20, 1)):
            for x in range(10, 22):
                if (x, a) in hole:
                    cv.put(x, a, CSTONE[lv + 1]); cv.put(x, a + 1, CSTONE[lv])
        if locked:
            for (x, y) in hole:
                if x in (10, 13, 16, 19, 21) or y in (16, 22, 28):
                    cv.put(x, y, IRON[5] if x < 16 else IRON[3])
        out.append(cv.img())
    return tuple(out)

# ───────────────────────── 물건 ─────────────────────────

def mourner():
    """두건을 쓰고 고개 숙인 채 두 손을 모은 애도자 석상"""
    M = CMARBLE
    o = Obj(32, 46)
    o.shadow(18, 44.5, 12, 2.2)
    CO.plinth(o, 7, 24, 39, 44, M, top=7)
    # 긴 옷: 어깨에서 바닥으로 곧게 떨어지는 주름
    robe = poly([(11, 15), (20, 15), (22, 25), (24, 39), (7, 39), (9, 25)])
    d = {}
    for (x, y) in robe:
        hw = 4.5 + (y - 15) * 0.32
        f = (x + 0.5 - 15.5) / hw
        ridge = math.cos(f * math.pi * 2.2 + 0.3)
        t = 5 + (1 if ridge > 0.5 else (-1 if ridge < -0.5 else 0))
        t += 1 if f < -0.5 else (-1 if f > 0.45 else 0)
        d[(x, y)] = M[clamp(t, M)]
    o.paint(d)
    for x in range(7, 25):
        o.px(x, 38, M[4] if (x // 3) % 2 else M[5])
    # 모은 두 손과 소매
    sleeves = poly([(10, 21), (21, 21), (20, 27), (11, 27)])
    o.paint(cyl(sleeves, M, 5))
    for y in range(21, 28):
        o.px(15, y, M[3]); o.px(16, y, M[3])
    hands = ell(15.8, 21.0, 2.0, 2.4)
    o.paint(sphere(hands, M, 7, 15.0, 20.0, 2.0, 2.4))
    o.px(15, 22, M[5]); o.px(16, 19, M[8])
    # 두건 (고개를 숙여 얼굴은 그늘 속)
    hood = poly([(10.5, 15), (11, 8), (13, 5), (16, 4), (19, 5), (21, 8), (21.5, 15), (19, 17), (13, 17)])
    o.paint(sphere(hood, M, 5, 13.6, 8.0, 5.5, 7.0))
    face_ = ell(16.6, 11.6, 2.8, 3.2)
    o.paint({p: M[1] if p[1] < 12 else M[2] for p in face_})
    o.px(16, 13, M[3]); o.px(17, 14, M[3])
    for y in range(6, 15):
        o.px(11 if y > 8 else 12, y, M[7])
    o.outline(OUT)
    return o.img()

def sarcophagus():
    """뚜껑에 해골이 새겨진 돌관 (비스듬히 위에서)"""
    M = CMARBLE
    o = Obj(32, 34)
    o.shadow(17, 32.5, 14, 2.0)
    # 몸통 앞면: 테 두른 판 두 칸
    body = rect(2, 17, 29, 31)
    for (x, y), c in bevel(body, M, 5).items():
        o.px(x, y, c)
    for (x0, x1) in ((5, 14), (17, 26)):
        for x in range(x0, x1 + 1):
            o.px(x, 20, M[3]); o.px(x, 28, M[7])
        for y in range(20, 29):
            o.px(x0, y, M[3]); o.px(x1, y, M[7])
        for y in range(21, 28):
            for x in range(x0 + 1, x1):
                o.px(x, y, M[4] if (x + y) % 7 else M[5])
    for x in range(2, 30):
        o.px(x, 31, M[2]); o.px(x, 30, M[4])
    # 뚜껑: 깎은 모서리 + 윗면
    lid = poly([(4, 3), (27, 3), (30, 12), (1, 12)])
    for (x, y), c in bevel(lid, M, 7).items():
        o.px(x, y, c)
    for x in range(1, 31):
        o.px(x, 13, M[8] if x < 29 else M[6]); o.px(x, 14, M[6] if x < 29 else M[4])
        o.px(x, 15, M[4]); o.px(x, 16, M[2])
    # 해골 부조 (윗면 가운데): 볼록하게 빛과 그늘
    sk = [
        "..4554..",
        ".455554.",
        "45555553",
        "5LL55LL3",
        "45L54L43",
        ".44L443.",
        "..4343..",
    ]
    for dy, r in enumerate(sk):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(12 + dx, 4 + dy, M[2] if ch == 'L' else M[int(ch) + 3])
    # 이끼와 금
    for (x, y) in ((2, 30), (3, 30), (2, 29), (28, 18), (29, 19), (26, 4), (27, 5), (5, 12)):
        o.px(x, y, LEAF[3])
    for (x, y) in ((22, 21), (23, 22), (23, 23), (24, 24), (24, 25)):
        o.px(x, y, M[2])
    o.outline(OUT)
    return o.img()

def skull_pile():
    o = Obj(32, 30)
    o.shadow(16.5, 28.5, 13, 2.0)
    # 뒤에서 앞으로: 맨 위 → 가운데 → 아래 줄
    rows = [((13, 6),), ((8, 11), (17, 11)), ((4, 16), (12, 16), (20, 16)), ((1, 21), (9, 21), (17, 21), (25, 21))]
    bone(o, 5, 14, 12, 9, 3); bone(o, 22, 9, 27, 15, 3)
    for ri, row in enumerate(rows):
        for (x, y) in row:
            dim = 1 if ri < 2 else 0
            sk = [
                "..3443..",
                ".345543.",
                "34555543",
                "4LL54LL4",
                "4LL44LL3",
                "34443443",
                ".33L333.",
                "..2222..",
            ]
            for dy, r in enumerate(sk):
                for dx, ch in enumerate(r):
                    if ch == '.': continue
                    o.px(x + dx, y + dy, (14, 12, 10, 255) if ch == 'L' else BONE[clamp(int(ch) - dim - (1 if dy > 5 else 0), BONE)])
            o.px(x + 2, y + 1, BONE[6 - dim])
            # 해골 사이 그늘
            for dy in range(2, 7):
                if o.get(x + 8, y + dy) is None:
                    o.px(x + 8, y + dy, (24, 20, 16, 255))
    bone(o, 3, 27, 12, 28, 4); bone(o, 20, 28, 29, 26, 4)
    o.outline((12, 10, 8, 255))
    return o.img()

def web(v):
    """두껍게 겹친 거미줄: 바큇살 + 나선, 반투명"""
    o = Obj(32, 42)
    rnd = random.Random(70 + v)
    def strand(x0, y0, x1, y1, a):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / float(n)
            x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
            if 0 <= x < 32 and 0 <= y < 42:
                c = o.get(x, y)
                aa = min(235, (c[3] if c else 0) + a)
                o.px(x, y, (WEB[0], WEB[1], WEB[2], aa), body=False)
    centers = [(16, 20, 15), (8, 31, 9), (25, 30, 9)] if v == 0 else [(15, 18, 14), (24, 29, 10), (7, 29, 9)]
    for (cx, cy, r) in centers:
        spokes = 10
        pts = []
        for k in range(spokes):
            a = k * math.tau / spokes + rnd.uniform(-0.12, 0.12)
            ex, ey = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.05
            strand(cx, cy, ex, ey, 120)
            pts.append(a)
        for ring in range(2, int(r), 3):
            prev = None
            for k in range(spokes + 1):
                a = pts[k % spokes]
                x, y = cx + math.cos(a) * ring, cy + math.sin(a) * ring * 1.05
                if prev: strand(prev[0], prev[1], x, y, 90)
                prev = (x, y)
    # 늘어진 굵은 줄 (커튼처럼)
    for x in ([4, 11, 22, 28] if v == 0 else [5, 13, 20, 27]):
        top = rnd.randint(2, 8)
        for y in range(top, 40):
            xx = x + int(round(math.sin(y * 0.35 + x) * 0.8))
            c = o.get(xx, y)
            o.px(xx, y, (WEB[0], WEB[1], WEB[2], min(230, (c[3] if c else 0) + 70)), body=False)
    # 거미줄에 걸린 먼지 뭉치
    for (x, y) in ((16, 20), (15, 18), (9, 31), (25, 30)):
        o.px(x, y, (230, 228, 216, 240), body=False); o.px(x + 1, y, (190, 188, 176, 220), body=False)
    return o.img()

def torn_web(v):
    o = Obj(32, 32)
    rnd = random.Random(90 + v)
    for k in range(7):
        x0 = rnd.randint(2, 29); y0 = rnd.randint(2, 10)
        x, y = x0, y0
        for i in range(rnd.randint(8, 20)):
            if 0 <= x < 32 and 0 <= y < 32:
                o.px(x, y, (WEB[0], WEB[1], WEB[2], 150), body=False)
            y += 1; x += rnd.choice((-1, 0, 0, 1))
    for (x, y) in ((9, 28), (10, 28), (22, 27), (23, 28), (16, 29)):
        o.px(x, y, (WEB[0], WEB[1], WEB[2], 200), body=False)
    return o.img()

def objects():
    fl = floor(0).img()
    return {'alchemy': (CO.cauldron(), fl), 'barricade': (CO.barricade(), fl),
            'high_grass': (web(0), fl), 'furrowed': (torn_web(0), fl),
            'high_grass_alt': (web(1), fl), 'furrowed_alt': (torn_web(1), fl),
            'statue': (mourner(), fl), 'statue_sp': (CO.lord_statue(), fl),
            'region_deco': (sarcophagus(), fl), 'region_deco_alt': (skull_pile(), fl)}

class Bundle:
    pass

def bundle():
    use()
    B = Bundle()
    B.floor_tiles = floor_tiles; B.carpet_edges = carpet_edges; B.WATER_RIMS = WATER_RIMS; B.WATER_EDGE = WATER_EDGE
    B.face = face; B.internal = internal_img; B.overhang = overhang_img; B.WOODEN_TOPS = False
    B.doors = doors; B.side_door = side_door; B.threshold = threshold; B.exits = exits; B.objects = objects
    return B

# 핏물 웅덩이 가장자리 색 (젖은 바닥, 빛 받은 물 테 둘, 그늘진 물 테)
WATER_EDGE = {'wet': (30, 4, 10), 'lit': [(104, 26, 38, 255), (138, 44, 54, 255)], 'dark': (24, 3, 8, 255)}
