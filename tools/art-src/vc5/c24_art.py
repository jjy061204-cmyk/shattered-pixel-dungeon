# 흡혈귀의 성 24칸 시트 묶음
import math, random
from PIL import Image
from hd import *
import c24
from c24 import *
import c24_wall as CW
import c24_obj as CO

def use():
    c24.set_mat()

def pebble(cv, cx, cy, rx, ry, R=FLOOR, base=5):
    m = ell(cx, cy, rx, ry)
    for (x, y) in m:
        if (x + 1, y + 1) not in m:
            c = cv.get(x + 1, y + 1)
            if c is not None: cv.put(x + 1, y + 1, darken(c, 0.6))
    for (x, y), c in bevel(m, R, base).items():
        cv.put(x, y, c)

def broken_bricks():
    cv = floor(0)
    for (hx, hy, hw, hh) in ((7, 3, 4, 2.4), (15, 13, 3.4, 2.2)):
        m = ell(hx, hy, hw / 2.0, hh / 2.0)
        for (x, y) in m:
            cv.put(x, y, FLOOR[0] if (x, y + 1) in m else FLOOR[1])
        for (x, y) in m:
            if (x, y + 1) not in m: cv.put(x, y + 1, FLOOR[5])
    for (x, y, k) in ((9, 5, 1), (10, 6, 1), (13, 12, 2), (12, 11, 2)):
        cv.put(x, y, FLOOR[1])
    for (px_, py_, w, h, b) in ((3.5, 10.5, 2.4, 1.8, 5), (11.5, 7.5, 1.8, 1.6, 4), (20.5, 20.5, 2.4, 2.0, 5), (18.5, 8.5, 1.6, 1.6, 4), (5.5, 20.5, 1.8, 1.6, 5)):
        pebble(cv, px_, py_, w / 2.0 + 0.3, h / 2.0 + 0.3, FLOOR, b)
    return cv

def blood_stain():
    cv = floor(1)
    blob = set()
    for (cx, cy, rx, ry) in ((11.5, 11.5, 6, 4.2), (8, 13.5, 3.8, 3), (15, 9, 3.8, 2.6), (13.5, 15, 3, 2.3)):
        blob |= ell(cx, cy, rx, ry)
    edge = {p for p in blob if any((p[0] + dx, p[1] + dy) not in blob for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for p in edge:
        if h2(9, p[0], p[1]) < 0.35: blob.discard(p)
    for (cx, cy, rx, ry) in ((20.5, 18.5, 1.2, 1.0), (3.5, 7, 1.1, 0.9), (19, 4.5, 0.8, 0.8)):
        blob |= ell(cx, cy, rx, ry)
    for (x, y) in blob:
        c = cv.get(x, y)
        inner = all((x + dx, y + dy) in blob for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        k = 0.42 if inner else 0.62
        t = BLOOD[2]
        cv.put(x, y, (int(c[0] * k + t[0] * (1 - k) * 0.9), int(c[1] * k * 0.8 + t[1] * (1 - k)), int(c[2] * k * 0.8 + t[2] * (1 - k)), 255))
    return cv

def petal(cv, x, y, kind):
    pts = {0: [(0, 0), (1, 0), (2, 0), (1, 1)], 1: [(0, 0), (0, 1), (1, 1), (2, 1)], 2: [(1, 0), (2, 0), (0, 1), (1, 1)], 3: [(0, 0), (1, 0)]}[kind]
    for (dx, dy) in pts:
        if (dx, dy + 1) not in pts:
            c = cv.get(x + dx, y + dy + 1)
            if c is not None: cv.put(x + dx, y + dy + 1, darken(c, 0.65))
    for i, (dx, dy) in enumerate(pts):
        cv.put(x + dx, y + dy, CRIM[6] if i == 0 else CRIM[3])

def moss(cv, seed, thr, M=None):
    M = M or mortar_set()
    nz = vnoise(seed, T, 6); nz2 = vnoise(seed + 50, T, 3)
    for (x, y) in M:
        if nz[y][x] > thr and nz2[y][x] > -0.1:
            cv.put(x, y, LEAF[3] if h2(seed, x, y) < 0.6 else LEAF[2])
            for (dx, dy) in ((0, -1), (1, 0)):
                X, Y = (x + dx) % T, (y + dy) % T
                if (X, Y) not in M and h2(seed + 1, X, Y) < 0.35:
                    cv.put(X, Y, LEAF[4])

def petals_tile(v):
    cv = floor(0 if v == 0 else 1)
    moss(cv, 40 + v, 0.35 if v == 0 else 0.5)
    spots = [(4, 4, 0), (15, 9, 2), (6, 16, 1), (18, 19, 0)] if v == 0 else [(8, 7, 2), (17, 16, 0), (4, 19, 1)]
    for (x, y, k) in spots:
        petal(cv, x, y, k)
    return cv

def embers_tile(v, floor_fn=None):
    cv = (floor_fn or floor)(0 if v == 0 else 1)
    soot = set()
    for (cx, cy, rx, ry) in ([(9, 10.5, 7, 4.5), (16.5, 16.5, 5, 3.8)] if v == 0 else [(13, 8, 6, 4), (7, 18, 4.5, 3)]):
        soot |= ell(cx, cy, rx, ry)
    nz = vnoise(70 + v, T, 3)
    for (x, y) in soot:
        if 0 <= x < T and 0 <= y < T and nz[y][x] > -0.35:
            c = cv.get(x, y)
            k = 0.5 if nz[y][x] > 0.2 else 0.7
            g = (c[0] + c[1] + c[2]) // 3
            cv.put(x, y, (int(g * k * 0.95), int(g * k * 0.92), int(g * k), 255))
    for (x, y) in ([(7, 9), (11, 12), (16, 16), (19, 18), (5, 13)] if v == 0 else [(11, 7), (15, 10), (6, 17), (9, 19)]):
        for (dx, dy, t) in ((0, 0, 3), (1, 0, 2), (0, 1, 1)):
            cv.put(x + dx, y + dy, ASH[t])
    for (x, y, big) in ([(8, 10, 1), (17, 17, 0), (12, 8, 0)] if v == 0 else [(14, 8, 1), (8, 18, 0), (17, 11, 0)]):
        cv.put(x, y, FIRE[4] if big else FIRE[3])
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cv.put(x + dx, y + dy, FIRE[2] if big else FIRE[1])
    return cv

def stairs_up(R=STONE, runner=True):
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    steps = [(1, 3), (5, 4), (9, 4), (13, 5), (17, 6)]      # 디딤판 2줄 + 챌판 2줄
    for (y0, t) in steps:
        rows = [t, t + 1, t - 3, t - 2]
        for k, tt in enumerate(rows):
            y = y0 + k
            for x in range(4, 20):
                c = R[clamp(tt + (1 if x < 6 else 0) - (1 if x > 17 else 0), R)]
                if runner and 8 <= x <= 15:
                    ct = {0: 4, 1: 5, 2: 2, 3: 3}[k] + (t - 6) // 2
                    c = CRIM[clamp(ct, CRIM)]
                    if x in (8, 15): c = GOLD[2] if k < 2 else GOLD[1]
                cv.put(x, y, c)
        if runner:
            for x in range(7, 17):
                cv.put(x, y0, GOLD[3] if x not in (7, 16) else GOLD[5])
    for y in range(21, T):
        for x in range(4, 20):
            cv.put(x, y, R[clamp(6 if y == 21 else (5 if y < 23 else 3), R)])
            if runner and 8 <= x <= 15: cv.put(x, y, CRIM[4] if y == 21 else CRIM[3])
    for x in range(4, 20):
        cv.put(x, 0, R[1])
    for y in range(T):
        for (x, t) in ((0, 2), (1, 7), (2, 6), (3, 3), (20, 3), (21, 6), (22, 5), (23, 2)):
            cv.put(x, y, R[3] if (y % 6 == 5 and x in (1, 2, 21, 22)) else R[t])
    return cv

def stairs_down(fl, R=STONE, runner=True):
    cv = fl
    x0, x1, y0, y1 = 2, 21, 2, 22
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cv.put(x, y, BLACK)
    for (a, b, lv) in ((19, 22, 5), (15, 18, 4), (11, 14, 3), (8, 10, 2), (5, 7, 1)):
        for y in range(a, b + 1):
            for x in range(x0 + 2, x1 - 1):
                t = lv + (1 if y == a else 0) - (1 if y == b else 0)
                c = R[clamp(t, R)]
                if runner and 8 <= x <= 15:
                    c = CRIM[clamp(lv - (0 if y == a else 1), CRIM)]
                cv.put(x, y, c)
        if runner and lv >= 3:
            for x in range(8, 16):
                cv.put(x, b, GOLD[lv - 1])
    for y in range(y0 - 2, y1 + 2):
        for x in range(x0 - 2, x1 + 3):
            if x0 <= x <= x1 and y0 <= y <= y1: continue
            if y > y1 + 1 or y < 0 or x < 0 or x >= T: continue
            if y < y0: t = 6 if y == y0 - 2 else 7
            elif y > y1: t = 4
            elif x < x0: t = 6 if x == x0 - 2 else 7
            else: t = 4 if x == x1 + 1 else 3
            cv.put(x, y, R[t])
    for x in range(x0, x1 + 1):
        cv.put(x, y0, R[1])
    for y in range(y0, y1 + 1):
        cv.put(x0, y, R[1]); cv.put(x1, y, R[0])
    return cv

def well(full, fl, R=STONE):
    cv = fl
    outer = ell(12, 12.4, 10.2, 9.4)
    inner = ell(12, 12.0, 7.0, 6.3)
    ring = outer - inner
    for (x, y) in {(x + 1, y + 1) for (x, y) in outer} - outer:
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    for (x, y), c in bevel(ring, R, 6).items():
        cv.put(x, y, c)
    for (x, y) in ring:
        if (x, y + 1) in inner or (x + 1, y) in inner: cv.put(x, y, R[4])
        if (x, y - 1) in inner: cv.put(x, y, R[8])
    for a in range(6):
        ang = a * math.pi / 3 + 0.3
        for rr in (8, 9):
            x = int(round(12 + math.cos(ang) * rr)); y = int(round(12.4 + math.sin(ang) * rr * 0.92))
            if (x, y) in ring: cv.put(x, y, R[3])
    for (x, y) in inner:
        cv.put(x, y, CLEAR if full else BLACK)
    if full:
        for (x, y) in inner:
            if (x, y - 1) not in inner: cv.put(x, y, (0, 0, 0, 160))
    else:
        for (x, y) in inner:
            d = ((x + 0.5 - 12) / 7.0) ** 2 + ((y + 0.5 - 12) / 6.3) ** 2
            cv.put(x, y, (BLACK if y < 11 else (12, 8, 10, 255)) if d > 0.5 else ((24, 14, 16, 255) if h2(3, x, y) > 0.2 else (34, 18, 20, 255)))
        for (x, y) in ((10, 13), (11, 14), (12, 14), (13, 13)):
            cv.put(x, y, (12, 6, 8, 255))
    return cv

def pedestal():
    cv = floor(0)
    for (x, y) in {(x + 1, y + 1) for x in range(2, 22) for y in range(3, 22)} - {(x, y) for x in range(2, 22) for y in range(3, 22)}:
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    for (x, y), c in bevel(rect(2, 3, 21, 21), STONE, 5).items():
        cv.put(x, y, c)
    for (x, y), c in bevel(rect(4, 5, 19, 19), STONE, 6).items():
        cv.put(x, y, c)
    for x in range(4, 20):
        cv.put(x, 20, STONE[3])
    for x in range(6, 18):
        cv.put(x, 6, GOLD[4]); cv.put(x, 18, GOLD[2])
    for y in range(6, 19):
        cv.put(6, y, GOLD[3]); cv.put(17, y, GOLD[2])
    for (x, y), c in bevel(ell(12, 12, 5.4, 4.6), CRIM, 4).items():
        cv.put(x, y, c)
    for (x, y) in ((9, 10), (10, 9)):
        cv.put(x, y, CRIM[6])
    for (x, y) in ((7, 7), (16, 7), (7, 17), (16, 17)):
        cv.put(x, y, GOLD[5])
    return cv

def chasm_floor(fl, R):
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        cv.put(x, 0, R[5]); cv.put(x, 1, R[3])
        for y in range(2, 5):
            cv.put(x, y, darken(fl.get(x, (y * 3) % T), 0.6 - (y - 2) * 0.13))
    for (x, y) in ((4, 5), (4, 6), (14, 5), (14, 6), (14, 7), (20, 5)):
        cv.put(x, y, darken(R[3], 0.35))
    return cv

def chasm_carpet():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        sag = 1 if (x % 12) in range(3, 9) else 0
        for y in range(0, 5 + sag):
            t = 5 if y == 0 else (4 if y < 2 else 3)
            if y >= 4 + sag: t = 2
            if (x % 12) in (0, 11): t -= 1
            cv.put(x, y, CRIM[t])
        cv.put(x, 5 + sag, GOLD[3] if x % 2 == 0 else GOLD[2])
        if x % 3 == 0:
            for y in range(6 + sag, 8 + sag):
                cv.put(x, y, GOLD[2] if y < 7 + sag else GOLD[1])
    return cv

def chasm_water():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        cv.put(x, 0, CLEAR); cv.put(x, 1, CLEAR)
        if x % 5 in (1, 3):
            ln = 3 + (x * 5) % 7
            for y in range(2, 2 + ln):
                cv.put(x, y, CLEAR if y < ln else (0, 0, 0, 120))
    return cv

def floor_tiles():
    use()
    F = {}
    F['FLOOR'] = floor(0).img(); F['FLOOR_ALT1'] = floor(1).img(); F['FLOOR_ALT2'] = floor(2).img()
    F['FLOOR_DECO'] = broken_bricks().img(); F['FLOOR_DECO_ALT'] = blood_stain().img()
    F['GRASS'] = petals_tile(0).img(); F['GRASS_ALT'] = petals_tile(1).img()
    F['EMBERS'] = embers_tile(0).img(); F['EMBERS_ALT'] = embers_tile(1).img()
    F['FLOOR_SP'] = carpet().img(); F['FLOOR_SP_ALT'] = carpet(True).img()
    F['ENTRANCE'] = stairs_up().img(); F['EXIT'] = stairs_down(floor(0)).img()
    F['WELL'] = well(True, floor(0)).img(); F['EMPTY_WELL'] = well(False, floor(0)).img()
    F['PEDESTAL'] = pedestal().img()
    F['CHASM_FLOOR'] = chasm_floor(floor(0), FLOOR).img(); F['CHASM_FLOOR_SP'] = chasm_carpet().img()
    F['CHASM_WATER'] = chasm_water().img()
    return F

def carpet_edges():
    use()
    return {b: carpet(False, b).img() for b in range(1, 16)}

WATER_EDGE = {'wet': (30, 4, 10), 'lit': [(104, 26, 38, 255), (138, 44, 54, 255)], 'dark': (24, 3, 8, 255)}

def face(kind, open_l, open_r):
    use()
    if kind in ('wall', 'wall_alt'):
        return wall_face(kind == 'wall_alt', open_l, open_r).img()
    if kind in ('shelf_a', 'shelf_b'):
        return CW.shelf_face(0 if kind == 'shelf_a' else 1, open_l, open_r).img()
    cv = wall_face(False, open_l, open_r)
    {'deco': CW.window_on, 'deco_alt': CW.tapestry_on, 'door': CW.doorway_on}[kind](cv)
    return cv.img()

def objects():
    use()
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
    B.floor_tiles = floor_tiles; B.carpet_edges = carpet_edges; B.WATER_EDGE = WATER_EDGE
    B.face = face
    B.internal = lambda b, w: (use(), internal(b, w).img())[1]
    B.overhang = lambda b, w: (use(), overhang(b, w).img())[1]
    B.WOODEN_TOPS = True
    B.doors = lambda: (use(), CW.doors())[1]
    B.side_door = lambda: (use(), CW.side_door())[1]
    B.threshold = lambda: (use(), CW.threshold())[1]
    B.exits = lambda: (use(), CW.exit_faces(lambda: wall_face(False)))[1]
    B.objects = objects
    return B
