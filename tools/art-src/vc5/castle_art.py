# 흡혈귀의 성 32x32 시트 묶음: build4가 부르는 함수들
import random
from PIL import Image
from hd import *
from castle_hd import *
import placeholder as PH
import castle_wall as CW
import castle_obj as CO

WOODEN_TOPS = True

def light(c, d=1, R=FLOOR):
    return tone(R, c, d)

# ───────────────────────── 바닥 꾸밈 ─────────────────────────

def pebble(cv, cx, cy, w, h, R=FLOOR, base=5, shadow=True):
    """작은 돌 부스러기: 빛 받은 윗면 + 아래 그림자"""
    m = ell(cx, cy, w / 2.0, h / 2.0)
    if shadow:
        for (x, y) in m:
            if (x + 1, y + 1) not in m:
                c = cv.get(x + 1, y + 1)
                if c is not None:
                    cv.put(x + 1, y + 1, darken(c, 0.6))
    for (x, y), c in bevel(m, R, base).items():
        cv.put(x, y, c)

def broken_bricks(v):
    cv = floor(0 if v == 0 else 2)
    r = random.Random(17 + v)
    # 깨진 벽돌 하나: 갈라진 금 몇 줄 + 떨어져 나간 조각(줄눈보다 깊은 구멍)
    holes = [(9, 4, 5, 3), (20, 17, 4, 3)] if v == 0 else [(13, 22, 5, 3)]
    for (hx, hy, hw, hh) in holes:
        m = ell(hx, hy, hw / 2.0, hh / 2.0)
        for (x, y) in m:
            cv.put(x, y, FLOOR[0] if (x, y + 1) in m else FLOOR[1])
        # 구멍 아래 가장자리는 빛을 받는 깨진 면
        for (x, y) in m:
            if (x, y + 1) not in m:
                cv.put(x, y + 1, FLOOR[5])
        # 구멍에서 뻗는 금
        for k in range(2):
            x, y = hx + r.choice((-2, 2)), hy + r.choice((-1, 1))
            for _ in range(r.randint(3, 5)):
                x += r.choice((-1, 1)); y += r.choice((-1, 0, 1))
                c = cv.get(x % T, y % T)
                if c is not None and c not in (FLOOR[0], FLOOR[1]):
                    cv.put(x % T, y % T, FLOOR[1])
    for (px_, py_, w, h, b) in ([(4, 13, 3, 2, 5), (15, 9, 2, 2, 4), (26, 26, 3, 3, 5), (24, 11, 2, 2, 4), (7, 27, 2, 2, 5)]
                                if v == 0 else [(6, 6, 3, 2, 5), (24, 8, 2, 2, 4), (19, 26, 3, 2, 5), (9, 15, 2, 2, 4)]):
        pebble(cv, px_ + 0.5, py_ + 0.5, w, h, FLOOR, b)
    return cv

def blood_stain(v):
    cv = floor(1)
    r = random.Random(5 + v)
    blob = set()
    for (cx, cy, rx, ry) in [(15, 15, 8, 5.5), (10, 18, 5, 4), (20, 12, 5, 3.5), (18, 20, 4, 3)]:
        blob |= ell(cx, cy, rx, ry)
    # 가장자리를 들쭉날쭉하게
    edge = {p for p in blob if any((p[0] + dx, p[1] + dy) not in blob for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for p in list(edge):
        if h2(9, p[0], p[1]) < 0.35:
            blob.discard(p)
    drops = [(27, 24, 1.6, 1.3), (4, 9, 1.4, 1.2), (25, 6, 1.0, 1.0), (6, 26, 1.0, 1.0)]
    for (cx, cy, rx, ry) in drops:
        blob |= ell(cx, cy, rx, ry)
    for (x, y) in blob:
        c = cv.get(x, y)
        inner = all((x + dx, y + dy) in blob for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        k = 0.42 if inner else 0.62
        tint = BLOOD[2]
        cv.put(x, y, (int(c[0] * k + tint[0] * (1 - k) * 0.9), int(c[1] * k * 0.8 + tint[1] * (1 - k)),
                      int(c[2] * k * 0.8 + tint[2] * (1 - k)), 255))
    # 굳은 핏자국 위 희미한 윤기
    for (x, y) in ((12, 12), (13, 12), (18, 10)):
        c = cv.get(x, y); cv.put(x, y, (min(255, c[0] + 30), c[1] + 6, c[2] + 8, 255))
    return cv

def mortar_pixels():
    m = set()
    for y in range(T):
        for x in range(T):
            if brick_at(x, y) is None:
                m.add((x, y))
    return m

MORTAR = None

def moss(cv, seed, density):
    global MORTAR
    if MORTAR is None:
        MORTAR = mortar_pixels()
    nz = vnoise(seed, T, 8)
    nz2 = vnoise(seed + 50, T, 4)
    for (x, y) in MORTAR:
        if nz[y][x] > 0.3 - density and nz2[y][x] > -0.1:
            cv.put(x, y, LEAF[3] if h2(seed, x, y) < 0.6 else LEAF[2])
            # 벽돌 가장자리로 번진 이끼
            for (dx, dy) in ((0, -1), (1, 0)):
                X, Y = (x + dx) % T, (y + dy) % T
                if (X, Y) not in MORTAR and h2(seed + 1, X, Y) < 0.3 + density:
                    cv.put(X, Y, LEAF[4] if h2(seed + 2, X, Y) < 0.5 else LEAF[3])

def petal(cv, x, y, kind):
    """시든 장미 꽃잎 3~4칸: 진홍 + 밝은 끝 + 그림자"""
    shapes = {0: [(0, 0), (1, 0), (1, 1)], 1: [(0, 0), (0, 1), (1, 1), (2, 1)], 2: [(1, 0), (0, 1), (1, 1)],
              3: [(0, 0), (1, 0), (2, 0), (1, 1)]}
    pts = shapes[kind]
    for (dx, dy) in pts:
        X, Y = x + dx, y + dy
        if (dx, dy + 1) not in pts:
            c = cv.get(X, Y + 1)
            if c is not None and (dx, dy + 1) not in pts:
                cv.put(X, Y + 1, darken(c, 0.65))
    for i, (dx, dy) in enumerate(pts):
        cv.put(x + dx, y + dy, CRIM[4] if i == 0 else CRIM[3])
    cv.put(x + pts[0][0], y + pts[0][1], CRIM[6])

def petals_tile(v):
    cv = floor(0 if v == 0 else 2)
    moss(cv, 40 + v, 0.15 if v == 0 else 0.05)
    spots = [(5, 6, 0), (21, 4, 1), (13, 13, 2), (26, 15, 3), (8, 22, 1), (19, 25, 0), (28, 27, 2)] if v == 0 else \
            [(9, 9, 3), (22, 20, 0), (5, 25, 2), (17, 4, 1)]
    for (x, y, k) in spots:
        petal(cv, x, y, k)
    return cv

def embers_tile(v):
    cv = floor(0 if v == 0 else 2)
    r = random.Random(60 + v)
    soot = set()
    for (cx, cy, rx, ry) in ([(12, 14, 9, 6), (22, 22, 7, 5)] if v == 0 else [(17, 11, 8, 5), (9, 24, 6, 4)]):
        soot |= ell(cx, cy, rx, ry)
    nz = vnoise(70 + v, T, 4)
    for (x, y) in soot:
        if 0 <= x < T and 0 <= y < T and nz[y][x] > -0.35:
            c = cv.get(x, y)
            k = 0.5 if nz[y][x] > 0.2 else 0.7
            g = (c[0] + c[1] + c[2]) // 3
            cv.put(x, y, (int(g * k * 0.95), int(g * k * 0.92), int(g * k), 255))
    # 재 무더기(회색)와 불씨
    for (x, y) in ([(9, 12), (14, 16), (21, 21), (25, 24), (7, 17)] if v == 0 else [(15, 9), (20, 13), (8, 23), (12, 25)]):
        for (dx, dy, t) in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (-1, 0, 1), (1, 1, 1)):
            cv.put(x + dx, y + dy, ASH[t])
    for (x, y, big) in ([(11, 14, 1), (22, 23, 0), (16, 11, 0), (6, 19, 0)] if v == 0 else [(18, 11, 1), (10, 24, 0), (23, 15, 0)]):
        cv.put(x, y, FIRE[4] if big else FIRE[3])
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = cv.get(x + dx, y + dy)
            cv.put(x + dx, y + dy, FIRE[2] if big else FIRE[1])
    return cv

# ───────────────────────── 계단·우물·받침대 ─────────────────────────

def stairs_up():
    """진홍 카펫을 깐 오르는 돌계단. 양옆 돌난간, 디딤판 앞 모서리는 밝게, 챌판 위엔 코 밑 그늘"""
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    steps = [(1, 3), (7, 3), (13, 4), (19, 5), (25, 6)]   # (디딤판 첫 행, 밝기) 위가 높은(먼) 계단
    for (y0, t) in steps:
        rows = [t - 1, t, t + 1, t - 3, t - 2, t - 2]   # 디딤판 3줄 + 챌판 3줄
        for k, tt in enumerate(rows):
            y = y0 + k
            if y > 31: continue
            for x in range(5, 27):
                c = STONE[clamp(tt + (1 if x < 8 else 0) - (1 if x > 23 else 0), STONE)]
                if 10 <= x <= 21:
                    ct = {0: 3, 1: 4, 2: 5, 3: 1, 4: 2, 5: 3}[k] + (t - 5) // 2
                    c = CRIM[clamp(ct, CRIM)]
                    if x in (10, 21): c = GOLD[2] if k < 3 else GOLD[1]
                cv.put(x, y, c)
        # 디딤판과 챌판이 만나는 안쪽 모서리의 금 막대
        for x in range(9, 23):
            cv.put(x, y0, GOLD[3] if x not in (9, 22) else GOLD[5])
    # 맨 위는 위층의 어둠
    for x in range(5, 27):
        cv.put(x, 0, STONE[1])
    # 양옆 돌난간 (윗면이 밝고, 8줄마다 이음매)
    for y in range(T):
        for (x, t) in ((0, 2), (1, 6), (2, 8), (3, 7), (4, 4), (27, 3), (28, 6), (29, 7), (30, 6), (31, 2)):
            tt = t
            if y % 8 == 7 and 0 < x < 31 and x not in (4, 27): tt = 3
            cv.put(x, y, STONE[tt])
    for x in (4, 27):
        for y in range(T):
            cv.put(x + (1 if x == 4 else -1), y, darken(cv.get(x + (1 if x == 4 else -1), y), 0.7))
    return cv

def stairs_down():
    """바닥에 뚫린 계단 구멍: 돌테 안에서 카펫이 깔린 계단이 어둠 속으로 내려감"""
    cv = floor(0)
    x0, x1, y0, y1 = 3, 28, 3, 29
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cv.put(x, y, BLACK)
    # 안쪽 계단: 아래(가까운 쪽)일수록 밝고 위(깊은 쪽)일수록 어두움
    steps = [(24, 28, 5), (19, 23, 4), (14, 18, 3), (10, 13, 2), (7, 9, 1)]
    for (a, b, lv) in steps:
        for y in range(a, b + 1):
            for x in range(x0 + 2, x1 - 1):
                top = y == a
                t = lv + (1 if top else 0) - (1 if y == b else 0)
                c = STONE[clamp(t, STONE)]
                if 11 <= x <= 20:
                    c = CRIM[clamp(lv - (0 if top else 1), CRIM)]
                    if top and lv >= 3: c = CRIM[lv]
                cv.put(x, y, c)
        if lv >= 3:
            for x in range(10, 22):
                cv.put(x, b, GOLD[lv - 1])
    # 돌테 (위·왼쪽은 빛, 아래·오른쪽은 그늘)
    for y in range(y0 - 2, y1 + 3):
        for x in range(x0 - 2, x1 + 3):
            inside = x0 <= x <= x1 and y0 <= y <= y1
            if inside:
                continue
            d_top, d_bot, d_l, d_r = y0 - y, y - y1, x0 - x, x - x1
            if d_top > 0:
                t = 6 if d_top == 2 else 7
            elif d_bot > 0:
                t = 4 if d_bot == 1 else 3
            elif d_l > 0:
                t = 6 if d_l == 2 else 7
            else:
                t = 4 if d_r == 1 else 3
            cv.put(x, y, STONE[t])
    for x in range(x0, x1 + 1):
        cv.put(x, y0, STONE[1]); cv.put(x, y0 + 1, BLACK)
    for y in range(y0, y1 + 1):
        cv.put(x0, y, STONE[1]); cv.put(x1, y, STONE[0])
    # 돌테 모서리 이음매
    for (x, y) in ((x0 - 2, y0 - 2), (x1 + 2, y0 - 2), (x0 - 2, y1 + 2), (x1 + 2, y1 + 2)):
        cv.put(x, y, STONE[3])
    return cv

def well(full=True):
    cv = floor(0)
    outer = ell(16, 16.5, 13.5, 12.5)
    inner = ell(16, 16.0, 9.5, 8.5)
    ring = outer - inner
    # 바닥에 드리운 그림자
    for (x, y) in outer:
        if (x - 1, y - 1) not in outer:
            pass
    for (x, y) in {(x + 1, y + 1) for (x, y) in outer} - outer:
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    sh = bevel(ring, STONE, 6)
    for (x, y), c in sh.items():
        # 고리 윗면: 바깥쪽 위·왼쪽은 밝게, 안쪽 위는 어둡게(안으로 꺾이는 면)
        cv.put(x, y, c)
    for (x, y) in ring:
        if (x, y + 1) in inner or (x + 1, y) in inner:
            cv.put(x, y, STONE[4])
        if (x, y - 1) in inner:
            cv.put(x, y, STONE[8])
    # 돌 이음매 (여섯 조각)
    import math
    for a in range(6):
        ang = a * math.pi / 3 + 0.3
        for rr in range(10, 14):
            x = int(round(16 + math.cos(ang) * rr * 1.0)); y = int(round(16.5 + math.sin(ang) * rr * 0.92))
            if (x, y) in ring:
                cv.put(x, y, STONE[3])
    for (x, y) in inner:
        cv.put(x, y, CLEAR if full else BLACK)
    if not full:
        # 마른 바닥: 금 간 진흙과 말라붙은 핏자국
        for (x, y) in inner:
            d = ((x + 0.5 - 16) / 9.5) ** 2 + ((y + 0.5 - 16) / 8.5) ** 2
            if d > 0.55:
                cv.put(x, y, BLACK if y < 14 else (12, 8, 10, 255))
            else:
                cv.put(x, y, (24, 14, 16, 255) if h2(3, x, y) > 0.2 else (34, 18, 20, 255))
        for (x, y) in ((13, 17), (14, 18), (15, 18), (16, 19), (18, 17), (19, 16)):
            cv.put(x, y, (12, 6, 8, 255))
    else:
        # 물 위 안쪽 테 그림자 (물이 비치는 곳은 투명)
        for (x, y) in inner:
            if (x, y - 1) not in inner:
                cv.put(x, y, (0, 0, 0, 160))
    return cv

def pedestal():
    """돌 받침대 위 금술 달린 진홍 방석"""
    cv = floor(0)
    for (x, y) in {(x + 1, y + 1) for x in range(3, 29) for y in range(4, 30)} - set((x, y) for x in range(3, 29) for y in range(4, 30)):
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    base = rect(3, 4, 28, 29)
    for (x, y), c in bevel(base, STONE, 5).items():
        cv.put(x, y, c)
    top = rect(5, 6, 26, 26)
    for (x, y), c in bevel(top, STONE, 6).items():
        cv.put(x, y, c)
    for x in range(5, 27):
        cv.put(x, 27, STONE[3]); cv.put(x, 28, STONE[4])
    # 금 테두리
    for x in range(7, 25):
        cv.put(x, 8, GOLD[4]); cv.put(x, 24, GOLD[2])
    for y in range(8, 25):
        cv.put(7, y, GOLD[3]); cv.put(24, y, GOLD[2])
    cush = ell(16, 16, 7.5, 6.5)
    for (x, y), c in bevel(cush, CRIM, 4).items():
        cv.put(x, y, c)
    for (x, y) in ((12, 13), (13, 12), (14, 12)):
        cv.put(x, y, CRIM[6])
    for (x, y) in ((9, 10), (22, 10), (9, 22), (22, 22)):
        cv.put(x, y, GOLD[5]); cv.put(x, y + 1, GOLD[3])
    return cv

# ───────────────────────── 낭떠러지 ─────────────────────────

def chasm_floor():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    fl = floor(0)
    for x in range(T):
        # 바닥판 옆면: 벽돌 단면이 어둠 속으로
        cv.put(x, 0, FLOOR[5]); cv.put(x, 1, FLOOR[3])
        for y in range(2, 7):
            c = fl.get(x, (y * 3) % T)
            k = 0.62 - (y - 2) * 0.11
            cv.put(x, y, darken(c, k))
        cv.put(x, 4, darken(FLOOR[1], 0.6) if x % 8 == 3 else cv.get(x, 4))
    for (x, y) in ((5, 7), (5, 8), (6, 7), (19, 7), (19, 8), (19, 9), (27, 7)):
        cv.put(x, y, darken(FLOOR[3], 0.35))
    return cv

def chasm_carpet():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        sag = 1 if (x % 16) in range(4, 12) else 0
        for y in range(0, 7 + sag):
            t = 5 if y == 0 else (4 if y < 3 else 3)
            if y >= 5 + sag: t = 2
            if (x % 16) in (0, 15): t -= 1
            cv.put(x, y, CRIM[t])
        cv.put(x, 7 + sag, GOLD[3] if x % 2 == 0 else GOLD[2])
        if x % 3 == 0:
            for y in range(8 + sag, 11 + sag + (x % 2)):
                cv.put(x, y, GOLD[2] if y < 10 + sag else GOLD[1])
    return cv

def chasm_water():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        cv.put(x, 0, CLEAR); cv.put(x, 1, CLEAR)
        if x % 7 in (1, 2, 4):
            ln = 4 + (x * 5) % 9
            for y in range(2, 2 + ln):
                cv.put(x, y, CLEAR if y < 2 + ln - 2 else (0, 0, 0, 120))
    return cv

def use():
    import castle_hd as CH
    CH.set_mat()

def floor_tiles():
    use()
    F = {}
    F['FLOOR'] = floor(0).img(); F['FLOOR_ALT1'] = floor(1).img(); F['FLOOR_ALT2'] = floor(2).img()
    F['FLOOR_DECO'] = broken_bricks(0).img(); F['FLOOR_DECO_ALT'] = blood_stain(0).img()
    F['GRASS'] = petals_tile(0).img(); F['GRASS_ALT'] = petals_tile(1).img()
    F['EMBERS'] = embers_tile(0).img(); F['EMBERS_ALT'] = embers_tile(1).img()
    F['FLOOR_SP'] = carpet().img(); F['FLOOR_SP_ALT'] = carpet(True).img()
    F['ENTRANCE'] = stairs_up().img(); F['EXIT'] = stairs_down().img()
    F['WELL'] = well(True).img(); F['EMPTY_WELL'] = well(False).img()
    F['PEDESTAL'] = pedestal().img()
    F['CHASM_FLOOR'] = chasm_floor().img(); F['CHASM_FLOOR_SP'] = chasm_carpet().img(); F['CHASM_WATER'] = chasm_water().img()
    return F

def carpet_edges():
    return {b: carpet(False, b).img() for b in range(1, 16)}

WATER_RIMS = [lambda c: tone(FLOOR, c, 3) if c in FLOOR else tone(FLOORW, c, 3),
              lambda c: tone(FLOOR, c, -1) if c in FLOOR else tone(FLOORW, c, -1)]

# ───────────────────────── 벽면 ─────────────────────────

def face(kind, open_l, open_r):
    use()
    if kind in ('wall', 'wall_alt'):
        return wall_face(kind == 'wall_alt', open_l, open_r).img()
    if kind in ('shelf_a', 'shelf_b'):
        return CW.shelf_face(0 if kind == 'shelf_a' else 1, open_l, open_r).img()
    cv = wall_face(False, open_l, open_r)
    {'deco': CW.window_on, 'deco_alt': CW.tapestry_on, 'door': CW.doorway_on}[kind](cv)
    return cv.img()

def internal_img(bits, wood):
    use()
    return internal(bits, wood).img()

def overhang_img(bits, wood):
    use()
    return overhang(bits, wood).img()

doors = CW.doors
side_door = CW.side_door
threshold = CW.threshold
exits = CW.exits

def objects():
    fl = floor(0).img()
    cp = carpet(False, 15).img()
    return {'alchemy': (CO.cauldron(), fl), 'barricade': (CO.barricade(), fl),
            'high_grass': (CO.rose_bush(0), fl), 'furrowed': (CO.trampled(0), fl),
            'high_grass_alt': (CO.rose_bush(1), fl), 'furrowed_alt': (CO.trampled(1), fl),
            'statue': (CO.armor(), fl), 'statue_sp': (CO.lord_statue(), cp),
            'region_deco': (CO.blood_font(), fl), 'region_deco_alt': (CO.broken_column(), fl)}

class Bundle:
    pass

def bundle():
    use()
    B = Bundle()
    B.floor_tiles = floor_tiles; B.carpet_edges = carpet_edges; B.WATER_RIMS = WATER_RIMS; B.WATER_EDGE = WATER_EDGE
    B.face = face; B.internal = internal_img; B.overhang = overhang_img; B.WOODEN_TOPS = WOODEN_TOPS
    B.doors = doors; B.side_door = side_door; B.threshold = threshold; B.exits = exits; B.objects = objects
    return B

# 핏물 웅덩이 가장자리 색 (젖은 바닥, 빛 받은 물 테 둘, 그늘진 물 테)
WATER_EDGE = {'wet': (30, 4, 10), 'lit': [(104, 26, 38, 255), (138, 44, 54, 255)], 'dark': (24, 3, 8, 255)}
