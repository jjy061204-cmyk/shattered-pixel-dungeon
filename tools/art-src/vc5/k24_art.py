# 지하 묘지(11~12층) 24칸 시트 묶음
import math, random
from PIL import Image
from hd import *
import c24
from c24 import (ramp, tone, darken, mix, clamp, BLACK, CLEAR, WOOD, IRON, LEAF, BONE, GOLD, CRYS, T, H0,
                 near_band, internal, overhang, face_ends, brick_floor, mortar_set, moss_top, MARBLE)
import c24_art as CA
import c24_wall as CW
import c24_obj as CO

CFLOOR = ramp('141210', '1d1a17', '27231f', '312c27', '3c3630', '47413a', '544d45', '625a51')
CFLOORW = ramp('121410', '1a1d17', '23271f', '2d3128', '373c31', '42483b', '4f5547', '5d6454')
CSTONE = ramp('0c0d0b', '161915', '20241e', '2b3028', '373d33', '454c40', '555d4f', '677062', '7b8475', '929b8b')
CMARBLE = ramp('0f110f', '1b1e1a', '292d27', '393e36', '4b5147', '5f665a', '757c6f', '8c9385', 'a4ab9c', 'bec4b6')
WEB = (206, 206, 194)
OUT = (10, 12, 10, 255)
SK_D = (16, 13, 11, 255)

def use():
    c24.set_mat(stone=CSTONE, floor=CFLOOR, floorw=CFLOORW, wood=WOOD, wooden_tops=False, moss=True)

# ───────────────────────── 바닥: 엇갈려 깐 큰 벽돌 (세 줄) ─────────────────────────

def running():
    L = []
    for (y0, off, ws) in ((0, 0, (10, 14)), (8, 7, (13, 11)), (16, 3, (11, 13))):
        x = off
        for w in ws:
            L.append((x % T, y0, w, 8))
            x += w
    return [(x, y, w, h, x + w > T) for (x, y, w, h) in L]

def floor(v=0):
    use()
    det = {0: {}, 1: {1: dict(crack=((3, 2), 4)), 4: dict(chip=(0, 0))},
           2: {2: dict(base=-1, chip=(9, 6)), 3: dict(crack=((5, 1), 5))}}[v]
    return brick_floor(v, layout=running, details=det)

# ───────────────────────── 뼈·이끼·버섯 ─────────────────────────

def bone(o, x0, y0, x1, y1, base=4):
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    d = {}
    for i in range(n + 1):
        t = i / float(max(n, 1))
        x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
        d[(x, y)] = BONE[base]
    for (x, y) in ((x0, y0), (x1, y1)):
        for (dx, dy, k) in ((0, -1, 1), (0, 1, -1), (-1 if x == x0 else 1, 0, 0)):
            d[(x + dx, y + dy)] = BONE[clamp(base + k, BONE)]
    for p, c in d.items():
        o.px(p[0], p[1], c)

SKULL = [".344.", "34553", "4L4L4", ".343.", ".2.2."]

def skull(o, x, y, dim=0):
    for dy, r in enumerate(SKULL):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(x + dx, y + dy, SK_D if ch == 'L' else BONE[clamp(int(ch) - dim, BONE)])

def bones_tile(v):
    cv = floor(0 if v == 0 else 1)
    o = Obj(T, T)
    if v == 0:
        o.shadow(11, 15.5, 6, 1.2, 70)
        bone(o, 5, 14, 13, 16); bone(o, 15, 6, 19, 10, 3)
        skull(o, 16, 15)
        for (x, y) in ((6, 6), (8, 7), (10, 7)):
            o.px(x, y, BONE[4]); o.px(x, y + 1, BONE[3])
    else:
        o.shadow(12, 12.5, 7, 1.2, 70)
        bone(o, 3, 9, 10, 7); bone(o, 11, 18, 20, 19, 3); bone(o, 13, 4, 14, 11, 3)
        for (x, y) in ((5, 19), (6, 20), (19, 6)):
            o.px(x, y, BONE[3])
    o.outline((20, 17, 14, 200))
    im = cv.img(); im.alpha_composite(o.img())
    return im

def mushroom(o, x, y, cap=1):
    """창백한 버섯: 둥근 갓(위 밝게, 아래 테 그늘) + 짧은 대"""
    o.px(x, y, BONE[3])
    w = 3 if cap else 2
    for dx in range(w):
        o.px(x - (w // 2) + dx, y - 1, BONE[2] if dx in (0, w - 1) else BONE[4])
    for dx in range(w):
        o.px(x - (w // 2) + dx, y - 2, BONE[6] if dx == 0 else BONE[5])

def moss_tile(v):
    cv = floor(0 if v == 0 else 1)
    M = mortar_set(running)
    CA.moss(cv, 80 + v, 0.05 if v == 0 else 0.25, M)
    o = Obj(T, T)
    for (x, y, c) in ([(5, 10, 1), (8, 11, 0), (17, 18, 1), (19, 19, 0), (11, 22, 0)] if v == 0 else
                      [(14, 8, 1), (17, 9, 0), (5, 20, 0)]):
        mushroom(o, x, y, c)
    o.outline((16, 14, 12, 220))
    im = cv.img(); im.alpha_composite(o.img())
    return im

# ───────────────────────── 묘석 ─────────────────────────

SWORD = ["...22...", "...22...", "....2...", ".222222.", "...22...", "...22...", "...22...", "...22...",
         "...22...", "...22...", "...22...", "....2..."]

def grave(mark):
    use()
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, CFLOOR[1])
    for (x, y), c in bevel(rect(1, 1, 22, 22), CSTONE, 5).items():
        cv.put(x, y, c)
    for x in range(3, 21):
        cv.put(x, 3, CSTONE[3]); cv.put(x, 20, CSTONE[6])
    for y in range(3, 21):
        cv.put(3, y, CSTONE[3]); cv.put(20, y, CSTONE[6])
    nz = vnoise(7 + (mark == 'skull'), T, 6)
    for y in range(2, 22):
        for x in range(2, 22):
            c = cv.get(x, y)
            if c in CSTONE and nz[y][x] > 0.55: cv.put(x, y, tone(CSTONE, c, -1))
    for (x, y) in ((2, 21), (3, 21), (2, 20), (21, 2), (21, 3)):
        cv.put(x, y, LEAF[3])
    if mark == 'sword':
        cells = {(8 + dx, 4 + dy) for dy, r in enumerate(SWORD) for dx, ch in enumerate(r) if ch != '.'}
    else:
        rows = ["..XXXX..", ".XXXXXX.", "XX..X..X", "XX..X..X", "XXXXXXXX", ".XX..XX.", "..XXXX..", "..X.X.X."]
        cells = {(8 + dx, 5 + dy) for dy, r in enumerate(rows) for dx, ch in enumerate(r) if ch == 'X'}
    for (x, y) in cells:
        cv.put(x, y, CSTONE[2] if (x - 1, y) not in cells or (x, y - 1) not in cells else CSTONE[3])
    for (x, y) in cells:
        for (dx, dy) in ((1, 0), (0, 1)):
            if (x + dx, y + dy) not in cells:
                cv.put(x + dx, y + dy, CSTONE[7])
    for x in (6, 7, 9, 10, 12, 14, 15, 17):
        cv.put(x, 17, CSTONE[3])
    return cv.img()

# ───────────────────────── 계단·우물·받침대·낭떠러지 ─────────────────────────

def pedestal():
    use()
    cv = floor(0)
    for (x, y) in {(x + 1, y + 1) for x in range(3, 21) for y in range(4, 22)} - {(x, y) for x in range(3, 21) for y in range(4, 22)}:
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    for (x, y), c in bevel(rect(3, 4, 20, 21), CSTONE, 5).items():
        cv.put(x, y, c)
    for (x, y), c in bevel(rect(5, 6, 18, 19), CSTONE, 6).items():
        cv.put(x, y, c)
    for x in range(5, 19):
        cv.put(x, 20, CSTONE[3])
    for (x, y) in ((11, 11), (12, 11), (10, 12), (13, 12), (11, 13), (12, 13)):
        cv.put(x, y, CSTONE[3])
    for (x, y) in ((4, 20), (5, 20), (19, 5)):
        cv.put(x, y, LEAF[3])
    return cv.img()

def chasm_grave():
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    for x in range(T):
        cv.put(x, 0, CSTONE[6]); cv.put(x, 1, CSTONE[5])
        for y in range(2, 6):
            cv.put(x, y, darken(CSTONE[4], 0.8 - (y - 2) * 0.15))
        if x % 12 in (0, 11):
            for y in range(0, 4): cv.put(x, y, CSTONE[2])
    return cv.img()

def floor_tiles():
    use()
    F = {}
    F['FLOOR'] = floor(0).img(); F['FLOOR_ALT1'] = floor(1).img(); F['FLOOR_ALT2'] = floor(2).img()
    F['FLOOR_DECO'] = bones_tile(0); F['FLOOR_DECO_ALT'] = bones_tile(1)
    F['GRASS'] = moss_tile(0); F['GRASS_ALT'] = moss_tile(1)
    F['EMBERS'] = CA.embers_tile(0, floor).img(); F['EMBERS_ALT'] = CA.embers_tile(1, floor).img()
    F['FLOOR_SP'] = grave('sword'); F['FLOOR_SP_ALT'] = grave('skull')
    st = CA.stairs_up(CSTONE, runner=False)
    for (x, y) in ((1, 4), (2, 4), (1, 5), (22, 15), (21, 16)):
        st.put(x, y, LEAF[3])
    F['ENTRANCE'] = st.img(); F['EXIT'] = CA.stairs_down(floor(0), CSTONE, runner=False).img()
    F['WELL'] = CA.well(True, floor(0), CSTONE).img(); F['EMPTY_WELL'] = CA.well(False, floor(0), CSTONE).img()
    F['PEDESTAL'] = pedestal()
    cf = CA.chasm_floor(floor(0), CFLOOR)
    F['CHASM_FLOOR'] = cf.img(); F['CHASM_FLOOR_SP'] = chasm_grave(); F['CHASM_WATER'] = CA.chasm_water().img()
    return F

WATER_EDGE = CA.WATER_EDGE

# ───────────────────────── 벽면: 이끼 낀 막돌 ─────────────────────────

RUBBLE = [(6, 11, [(2, 8), (10, 7), (17, 9)]), (12, 17, [(7, 10), (17, 6), (23, 8)]), (18, 23, [(0, 7), (7, 10), (17, 7)])]

def rubble(cv, alt=False):
    R = CSTONE
    for y in range(6, T):
        for x in range(T):
            cv.put(x, y, R[2])
    k = 0
    for ci, (y0, y1, stones) in enumerate(RUBBLE):
        for (x0, w) in stones:
            k += 1
            t = (5, 6, 5, 4, 6, 5, 5, 4, 6)[k - 1] - (1 if alt and k == 6 else 0)
            h = y1 - y0 + (1 if ci == 2 else 0)
            for dy in range(h - 1 if ci < 2 else h - 1):
                for dx in range(w - 1):
                    v = t
                    if dy == 0: v += 1
                    elif dx == 0: v += 1
                    if dy == h - 2: v -= 1
                    elif dx == w - 2: v -= 1
                    if dx in (0, w - 2) and dy in (0, h - 2): v = 2
                    cv.put((x0 + dx) % T, y0 + dy, R[clamp(v, R)])
            if alt and k == 2:
                for i in range(4):
                    cv.put((x0 + 3 + i % 2) % T, y0 + 1 + i, R[clamp(t - 2, R)])
    nz = vnoise(41 + alt, T, 6)
    for y in range(6, T):
        for x in range(T):
            if cv.get(x, y) == R[2] and nz[y][x] > (0.3 if not alt else 0.05):
                cv.put(x, y, LEAF[3] if h2(9, x, y) < 0.5 else LEAF[2])
    if alt:
        for (x, y0, n) in ((5, 7, 7), (14, 9, 6), (20, 13, 6)):
            for y in range(y0, y0 + n):
                c = cv.get(x, y)
                if c in R: cv.put(x, y, tone(R, c, -1))
    for x in range(T):
        cv.put(x, 6, tone(R, cv.get(x, 6), -3)); cv.put(x, 7, tone(R, cv.get(x, 7), -1))
        cv.put(x, T - 1, R[1])

def wall_face(alt=False, open_l=False, open_r=False):
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    moss_top(cv)
    rubble(cv, alt)
    face_ends(cv, open_l, open_r)
    return cv

def skull_niche_on(cv):
    hole = {(x, y) for y in range(9, 21) for x in range(8, 16)
            if y >= 13 or ((x + 0.5 - 12) / 4.0) ** 2 + ((y + 0.5 - 13) / 4.0) ** 2 <= 1}
    ring = {(x, y) for y in range(7, 22) for x in range(6, 18)
            if y >= 13 or ((x + 0.5 - 12) / 6.0) ** 2 + ((y + 0.5 - 13) / 6.0) ** 2 <= 1} - hole
    CW.frame_stone(cv, ring, CSTONE, 6, ((7, 10), (9, 8), (12, 7), (15, 8), (17, 10)))
    for (x, y) in hole:
        cv.put(x, y, (10, 9, 8, 255) if y < 17 else (16, 14, 12, 255))
    for x in range(8, 16):
        cv.put(x, 20, CSTONE[6]); cv.put(x, 21, CSTONE[4])
    o = Obj(T, T)
    big = ["..344..", ".34554.", "3455543", "4LL5LL4", "3445443", ".33L33.", "..2.2.."]
    for dy, r in enumerate(big):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(9 + dx, 13 + dy, SK_D if ch == 'L' else BONE[clamp(int(ch) + 1 - (1 if dy > 4 else 0), BONE)])
    o.px(11, 14, BONE[6])
    o.outline((12, 10, 9, 255))
    im = cv.img(); im.alpha_composite(o.img())
    return im

def epitaph_on(cv):
    for (x, y), c in bevel(rect(5, 8, 18, 21), CSTONE, 7).items():
        cv.put(x, y, c)
    inner = {(x, y) for x in range(7, 17) for y in range(10, 20) if y >= 12 or ((x + 0.5 - 12) / 5.0) ** 2 + ((y + 0.5 - 12) / 2.4) ** 2 <= 1}
    for (x, y) in inner:
        cv.put(x, y, CSTONE[6])
    for (x, y) in inner:
        if (x - 1, y) not in inner or (x, y - 1) not in inner: cv.put(x, y, CSTONE[4])
        if (x + 1, y) not in inner or (x, y + 1) not in inner: cv.put(x, y, CSTONE[8])
    for (x, y) in ((10, 11), (11, 11), (12, 11), (13, 11), (10, 12), (12, 12), (13, 12), (11, 13), (12, 13)):
        cv.put(x, y, CSTONE[3])
    rnd = random.Random(3)
    for y in (15, 17):
        x = 8
        while x < 16:
            w = rnd.randint(1, 2)
            for k in range(w):
                if x + k < 16: cv.put(x + k, y, CSTONE[3])
            x += w + 1
    for x in range(6, 20):
        cv.put(x, 22, darken(cv.get(x, 22), 0.6))
    for (x, y) in ((5, 20), (5, 21), (6, 21), (18, 8), (17, 8)):
        cv.put(x, y, LEAF[3])
    return cv.img()

def loculi_face(alt, open_l=False, open_r=False):
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    moss_top(cv)
    R = CSTONE
    for y in range(6, T):
        for x in range(T):
            cv.put(x, y, R[5])
    for (y0, y1) in ((6, 7), (14, 15), (22, 23)):
        for x in range(T):
            cv.put(x, y0, R[7] if y0 != 6 else R[3]); cv.put(x, y1, R[4] if y1 != 23 else R[1])
    for xp in (0, 12):
        for y in range(6, T):
            cv.put(xp, y, R[6]); cv.put(xp + 1, y, R[4])
    for (x0, y0) in ((2, 8), (14, 8), (2, 16), (14, 16)):
        for y in range(y0, y0 + 6):
            for x in range(x0, x0 + 10):
                cv.put(x, y, (12, 11, 9, 255) if y < y0 + 4 else (20, 18, 15, 255))
    o = Obj(T, T)
    if not alt:
        skull(o, 2, 9); skull(o, 6, 9, 1); skull(o, 15, 17); skull(o, 19, 17, 1)
        bone(o, 15, 11, 22, 12, 4); bone(o, 15, 13, 21, 13, 3); bone(o, 3, 20, 10, 20, 4)
    else:
        for (cx, R2) in ((16.5, IRON), (20.5, WOOD)):
            for (x, y), c in sphere(ell(cx, 11.0, 2.0, 2.3), R2, 5, cx - 0.6, 10.2, 2.0, 2.3).items():
                o.px(x, y, c)
            o.px(int(cx), 8, R2[6])
        skull(o, 3, 9); skull(o, 7, 9, 1); skull(o, 14, 17); skull(o, 18, 17, 1)
        bone(o, 2, 20, 10, 21, 4)
    o.outline((10, 9, 8, 255))
    im = cv.img(); im.alpha_composite(o.img())
    if open_l:
        for y in range(6, T): im.putpixel((0, y), R[7])
    if open_r:
        for y in range(6, T): im.putpixel((T - 1, y), R[2])
    return im

def doorway_on(cv):
    hole = CW.round_arch(7, 16, 14, T - 1)
    ring = CW.round_arch(5, 18, 14, T - 1) - hole
    CW.frame_stone(cv, ring, CSTONE, 6, ((6, 10), (8, 8), (12, 7), (16, 8), (18, 10), (5, 17), (18, 17)))
    for (x, y) in hole:
        cv.put(x, y, (8, 8, 7, 255) if y < 13 else BLACK)
    return cv.img()

def face(kind, open_l, open_r):
    use()
    if kind in ('wall', 'wall_alt'):
        return wall_face(kind == 'wall_alt', open_l, open_r).img()
    if kind in ('shelf_a', 'shelf_b'):
        return loculi_face(kind == 'shelf_b', open_l, open_r)
    cv = wall_face(False, open_l, open_r)
    return {'deco': skull_niche_on, 'deco_alt': epitaph_on, 'door': doorway_on}[kind](cv)

# ───────────────────────── 묘지 문 (둥근 아치, 쇠징 박은 문 + 쇠창살 창) ─────────────────────────

DH = CW.DH

def crypt_frame(cv):
    outer = CW.round_arch(2, 21, 11, DH - 1)
    inner = CW.round_arch(5, 18, 12, DH - 1)
    CW.frame_stone(cv, outer - inner, CSTONE, 6, ((3, 7), (6, 4), (9, 2), (14, 2), (17, 4), (20, 7), (3, 15), (20, 15), (3, 22), (20, 22)))
    for (x, y) in ((11, 1), (12, 1), (11, 2), (12, 2)):
        cv.put(x, y, CSTONE[8] if x == 11 else CSTONE[6])
    for x in range(3, 21):
        cv.put(x, DH - 1, CSTONE[7] if x < 20 else CSTONE[5])
    for (x, y) in ((2, DH - 3), (3, DH - 2), (21, DH - 4)):
        cv.put(x, y, LEAF[3])
    return inner

def cdoor(kind):
    cv = Canvas(T, DH)
    inner = crypt_frame(cv)
    if kind == 'open':
        for (x, y) in inner:
            if y < DH - 1: cv.put(x, y, BLACK)
        for y in range(DH - 6, DH - 1):
            for x in range(6, 18):
                if (x, y) in inner:
                    cv.put(x, y, CFLOOR[clamp((y - (DH - 7)) * 4 // 6, CFLOOR)] if (x + y) % 4 else CFLOOR[1])
        for y in range(8, DH - 1):
            for x in range(5, 8):
                if (x, y) in inner: cv.put(x, y, WOOD[{5: 3, 6: 2, 7: 1}[x]])
        return cv
    if kind == 'crystal':
        for (x, y) in inner:
            if y >= DH - 1: continue
            f = ((x * 2 + y) // 4 + (x - y * 2) // 5) % 4
            cv.put(x, y, CRYS[(2, 3, 4, 3)[f]])
        for (x, y) in inner:
            if y < DH - 1 and ((x - 1, y) not in inner or (x, y - 1) not in inner): cv.put(x, y, CRYS[0])
        for (x, y) in ((9, 10), (10, 9), (9, 17), (14, 20)):
            cv.put(x, y, CRYS[5])
        return cv
    for (x, y) in inner:
        if y >= DH - 1: continue
        k = (x - 5) % 4
        t = (3, 3, 2, 1)[k]
        if h2(21, x, y // 3) < 0.12 and k < 2: t -= 1
        cv.put(x, y, WOOD[clamp(t, WOOD)])
    for (x, y) in inner:
        if y < DH - 1 and ((x - 1, y) not in inner or (x, y - 1) not in inner): cv.put(x, y, WOOD[0])
    for y in (10, 18, 25):
        for x in range(7, 18, 3):
            if (x, y) in inner: cv.put(x, y, IRON[7]); cv.put(x + 1, y + 1, IRON[2])
    for y in range(12, 17):
        for x in range(9, 15):
            cv.put(x, y, (6, 6, 6, 255) if x not in (10, 12) and y != 14 else IRON[5 if x < 12 else 4])
    for x in range(8, 16):
        cv.put(x, 11, IRON[4]); cv.put(x, 17, IRON[3])
    for y in range(11, 18):
        cv.put(8, y, IRON[5]); cv.put(15, y, IRON[3])
    for (x, y, c) in ((15, 21, IRON[6]), (16, 21, IRON[4]), (15, 22, IRON[5]), (16, 22, IRON[3])):
        cv.put(x, y, c)
    if kind == 'locked':
        for x in range(6, 18):
            cv.put(x, 20 + (1 if (x // 2) % 2 else 0), IRON[6] if x % 2 else IRON[4])
        for (x, y), c in bevel(rect(10, 19, 13, 24), IRON, 5).items():
            cv.put(x, y, c)
        for (x, y) in ((10, 17), (10, 18), (11, 16), (12, 16), (13, 17), (13, 18)):
            cv.put(x, y, IRON[6] if x < 12 else IRON[4])
        cv.put(11, 21, GOLD[4]); cv.put(11, 22, GOLD[1])
    return cv

# ───────────────────────── 물건 ─────────────────────────

def mourner():
    M = CMARBLE
    o = Obj(T, 34)
    o.shadow(13.5, 32.8, 9, 1.6)
    CO.plinth(o, 5, 18, 29, 33, M)
    robe = poly([(8, 11), (16, 11), (17, 19), (18.5, 29), (5.5, 29), (7, 19)])
    d = {}
    for (x, y) in robe:
        hw = 4.0 + (y - 11) * 0.3
        f = (x + 0.5 - 12) / hw
        ridge = math.cos(f * math.pi * 2.2 + 0.3)
        t = 5 + (1 if ridge > 0.5 else (-1 if ridge < -0.5 else 0)) + (1 if f < -0.5 else (-1 if f > 0.45 else 0))
        d[(x, y)] = M[clamp(t, M)]
    o.paint(d)
    for x in range(5, 19):
        o.px(x, 28, M[4] if (x // 2) % 2 else M[5])
    o.paint(cyl(poly([(7.5, 16), (16.5, 16), (15.5, 21), (8.5, 21)]), M, 5))
    for y in range(16, 22):
        o.px(11, y, M[3]); o.px(12, y, M[3])
    o.paint(sphere(ell(12, 16, 1.6, 1.9), M, 7, 11.4, 15.2, 1.6, 1.9))
    hood = poly([(7.5, 11), (8, 6), (9.5, 3.5), (12, 2.8), (14.5, 3.5), (16, 6), (16.5, 11), (14.5, 12.5), (9.5, 12.5)])
    o.paint(sphere(hood, M, 5, 10.2, 6.0, 4.2, 5.2))
    o.paint({p: M[1] if p[1] < 9 else M[2] for p in ell(12.6, 8.6, 2.1, 2.4)})
    o.px(12, 10, M[3])
    for y in range(5, 11):
        o.px(8 if y > 6 else 9, y, M[7])
    o.outline(OUT)
    return o.img()

def sarcophagus():
    M = CMARBLE
    o = Obj(T, 26)
    o.shadow(13, 25, 11, 1.5)
    for (x, y), c in bevel(rect(1, 13, 22, 24), M, 5).items():
        o.px(x, y, c)
    for (x0, x1) in ((3, 10), (13, 20)):
        for x in range(x0, x1 + 1):
            o.px(x, 15, M[3]); o.px(x, 21, M[7])
        for y in range(15, 22):
            o.px(x0, y, M[3]); o.px(x1, y, M[7])
    for x in range(1, 23):
        o.px(x, 24, M[2]); o.px(x, 23, M[4])
    for (x, y), c in bevel(poly([(3, 2), (20, 2), (23, 9), (0, 9)]), M, 7).items():
        o.px(x, y, c)
    for x in range(0, 23):
        o.px(x, 10, M[8] if x < 22 else M[6]); o.px(x, 11, M[5] if x < 22 else M[4]); o.px(x, 12, M[2])
    sk = [".4554.", "455553", "5LL5L3", "445443", ".4343."]
    for dy, r in enumerate(sk):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            o.px(9 + dx, 3 + dy, M[2] if ch == 'L' else M[int(ch) + 3])
    for (x, y) in ((1, 23), (2, 23), (1, 22), (21, 14), (22, 15), (19, 3), (4, 9)):
        o.px(x, y, LEAF[3])
    for (x, y) in ((16, 16), (17, 17), (17, 18), (18, 19)):
        o.px(x, y, M[2])
    o.outline(OUT)
    return o.img()

def skull_pile():
    o = Obj(T, 22)
    o.shadow(12.5, 21, 10, 1.5)
    bone(o, 4, 10, 9, 6, 3); bone(o, 16, 6, 20, 11, 3)
    rows = [((9, 3),), ((6, 7), (13, 7)), ((3, 11), (9, 11), (15, 11)), ((0, 15), (6, 15), (12, 15), (18, 15))]
    for ri, row in enumerate(rows):
        for (x, y) in row:
            dim = 1 if ri < 2 else 0
            sk = ["..344..", ".34554.", "3455543", "4LL5LL4", "3445443", ".33L33."]
            for dy, r in enumerate(sk):
                for dx, ch in enumerate(r):
                    if ch == '.': continue
                    o.px(x + dx, y + dy, SK_D if ch == 'L' else BONE[clamp(int(ch) - dim - (1 if dy > 4 else 0), BONE)])
            o.px(x + 2, y + 1, BONE[6 - dim])
    bone(o, 2, 21, 9, 21, 4); bone(o, 15, 21, 22, 20, 4)
    o.outline((12, 10, 8, 255))
    return o.img()

def web(v):
    o = Obj(T, 32)
    rnd = random.Random(70 + v)
    def strand(x0, y0, x1, y1, a):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / float(n)
            x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
            if 0 <= x < T and 0 <= y < 32:
                c = o.get(x, y)
                o.px(x, y, (WEB[0], WEB[1], WEB[2], min(235, (c[3] if c else 0) + a)), body=False)
    centers = [(12, 14, 10), (5, 25, 6)] if v == 0 else [(11, 13, 10), (19, 24, 6)]
    for (cx, cy, r) in centers:
        sp = 7
        angs = [k * math.tau / sp + rnd.uniform(-0.12, 0.12) for k in range(sp)]
        for a in angs:
            strand(cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r * 1.05, 105)
        for ring in range(3, int(r), 4):
            prev = None
            for k in range(sp + 1):
                a = angs[k % sp]
                x, y = cx + math.cos(a) * ring, cy + math.sin(a) * ring * 1.05
                if prev: strand(prev[0], prev[1], x, y, 80)
                prev = (x, y)
    for x in ([3, 17, 21] if v == 0 else [4, 9, 20]):
        for y in range(rnd.randint(1, 6), 30):
            xx = x + int(round(math.sin(y * 0.4 + x) * 0.7))
            c = o.get(xx, y)
            o.px(xx, y, (WEB[0], WEB[1], WEB[2], min(230, (c[3] if c else 0) + 70)), body=False)
    for (x, y) in ((12, 15), (6, 24), (19, 23)):
        o.px(x, y, (230, 228, 216, 240), body=False)
    return o.img()

def torn_web(v):
    o = Obj(T, T)
    rnd = random.Random(90 + v)
    for k in range(6):
        x, y = rnd.randint(2, 21), rnd.randint(2, 8)
        for i in range(rnd.randint(6, 15)):
            if 0 <= x < T and 0 <= y < T: o.px(x, y, (WEB[0], WEB[1], WEB[2], 150), body=False)
            y += 1; x += rnd.choice((-1, 0, 0, 1))
    for (x, y) in ((7, 21), (8, 21), (17, 20), (12, 22)):
        o.px(x, y, (WEB[0], WEB[1], WEB[2], 200), body=False)
    return o.img()

def objects():
    use()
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
    B.floor_tiles = floor_tiles; B.carpet_edges = lambda: None; B.WATER_EDGE = WATER_EDGE
    B.face = face
    B.internal = lambda b, w: (use(), internal(b, w).img())[1]
    B.overhang = lambda b, w: (use(), overhang(b, w).img())[1]
    B.WOODEN_TOPS = False
    B.doors = lambda: (use(), {k: cdoor(k).img() for k in ('closed', 'open', 'locked', 'crystal')})[1]
    B.side_door = lambda: (use(), CW.side_door(dark=True))[1]
    B.threshold = lambda: (use(), CW.threshold(floor, CSTONE))[1]
    B.exits = lambda: (use(), CW.exit_faces(lambda: wall_face(False), CSTONE, round_=True))[1]
    B.objects = objects
    return B
