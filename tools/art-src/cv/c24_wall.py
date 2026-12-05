# 흡혈귀의 성 24칸: 창·태피스트리·책장·옆문 통로·문·출구
import math, random
from hd import *
from c24 import *

def arch(x0, x1, ys, r_k=0.58, y_bot=None):
    """뾰족 아치: x0~x1, 아치가 시작하는 행 ys, 아래로 y_bot까지"""
    W = x1 - x0 + 1
    r = r_k * W
    m = set()
    for y in range(int(ys - r) - 1, (y_bot if y_bot is not None else ys) + 1):
        for x in range(x0, x1 + 1):
            if y >= ys:
                m.add((x, y)); continue
            px_, py_ = x + 0.5, y + 0.5
            if math.hypot(px_ - (x0 + r), py_ - ys) <= r and math.hypot(px_ - (x1 + 1 - r), py_ - ys) <= r:
                m.add((x, y))
    return m

def round_arch(x0, x1, ys, y_bot):
    cx = (x0 + x1 + 1) / 2.0; rx = (x1 - x0 + 1) / 2.0
    m = set()
    for y in range(int(ys - rx) - 1, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y >= ys or ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - ys) / (rx * 0.9)) ** 2 <= 1:
                m.add((x, y))
    return m

def frame_stone(cv, ring, R, base, joints=()):
    for (x, y), c in bevel(ring, R, base).items():
        cv.put(x, y, c)
    for p in joints:
        if p in ring:
            cv.put(p[0], p[1], R[3])

# ───────────────────────── 스테인드글라스 창 ─────────────────────────

def window_on(cv):
    outer = arch(5, 18, 15, 0.56, 20)
    inner = arch(7, 16, 16, 0.56, 20)
    frame_stone(cv, outer - inner, STONE, 6, ((6, 11), (8, 9), (11, 7), (12, 7), (15, 9), (17, 11), (5, 17), (18, 17)))
    for (x, y) in inner:
        lx = x - 7 if x < 12 else x - 13          # 창 안 가로 위치 0~3
        if y > 15 and y % 3 == 0:
            cv.put(x, y, LEAD); continue
        if lx in (0, 3):
            c = GLASSB[2] if (y // 3) % 2 else GLASSV[2]
        else:
            k = y % 3
            c = GLASSR[3] if k == 1 else (GLASSR[2] if k == 2 else GLASSV[1])
            if k == 1 and lx == 1: c = GOLD[5]
        if y <= 13:
            c = GLASSB[3] if lx in (0, 3) else GLASSV[3]
        if (x - 1, y) not in inner or (x, y - 1) not in inner:
            c = darken(c, 0.55)
        cv.put(x, y, c)
    for y in range(15, 21):
        cv.put(11, y, STONE[6]); cv.put(12, y, STONE[4])
    for (x, y) in ((8, 15), (9, 14), (10, 15), (13, 15), (14, 14), (15, 15)):
        cv.put(x, y, STONE[5])
    for (x, y, c) in ((11, 11, GLASSR[4]), (12, 11, GLASSR[3]), (11, 12, GLASSR[3]), (12, 12, GLASSR[2]),
                      (10, 12, STONE[5]), (13, 12, STONE[4]), (11, 10, STONE[6]), (12, 13, STONE[4])):
        cv.put(x, y, c)
    for (x, y) in ((8, 17), (9, 16), (14, 17), (10, 10)):
        cv.put(x, y, (226, 234, 255, 255))
    for x in range(4, 20):
        cv.put(x, 21, STONE[8] if x < 19 else STONE[6])
        cv.put(x, 22, STONE[5] if x < 19 else STONE[4])

# ───────────────────────── 성배 태피스트리 ─────────────────────────

GRAIL = [
    "45555543",
    ".4RRRR4.",
    ".455554.",
    "..4554..",
    "...44...",
    "...44...",
    "..4554..",
    ".455554.",
    ".222222.",
]

def tapestry_on(cv):
    for x in range(5, 19):
        cv.put(x, 9, IRON[6] if x < 15 else IRON[4]); cv.put(x, 10, IRON[2])
    for (x, y, t) in ((4, 9, 7), (4, 8, 5), (4, 10, 3), (19, 9, 5), (19, 8, 4), (19, 10, 2)):
        cv.put(x, y, IRON[t])
    cloth = set()
    for y in range(11, 23):
        for x in range(6, 18):
            if y >= 20 and 11 - (y - 20) <= x <= 12 + (y - 20):
                continue
            cloth.add((x, y))
    for (x, y) in cloth:
        f = (x - 6) % 4
        t = (5, 4, 3, 2)[f]
        if y == 11: t = 5
        if x == 17: t = 2
        if (x, y + 1) not in cloth: t -= 1
        cv.put(x, y, CRIM[clamp(t, CRIM)])
    for (x, y) in cloth:
        if (x in (7, 16) and 12 <= y <= 20) or (y == 12 and 7 <= x <= 16):
            cv.put(x, y, GOLD[4] if (x == 7 or y == 12) else GOLD[2])
    for k in range(3):
        for (x, y, c) in ((7 + k, 20 + k, GOLD[3]), (16 - k, 20 + k, GOLD[2])):
            if (x, y) in cloth: cv.put(x, y, c)
    for dy, r in enumerate(GRAIL):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            cv.put(8 + dx, 12 + dy + 1, CRIM[6] if ch == 'R' else GOLD[int(ch)])
    for (x, y) in ((6, 23), (17, 23)):
        cv.put(x, y, GOLD[3])
    for y in range(12, 23):
        c = cv.get(18, y)
        if c in STONE: cv.put(18, y, tone(STONE, c, -2))

# ───────────────────────── 책장 ─────────────────────────

BOOKS = [ramp('2a0a12', '4a1420', '70202e', '8e3040'), ramp('0e2016', '183626', '24503a', '336a4c'),
         ramp('121a34', '1e2c52', '2c4274', '40598e'), ramp('2a1c10', '442e1a', '5e4226', '7a5834'),
         ramp('1e1424', '34223e', '4c3258', '664676'), ramp('16141a', '24222a', '34323c', '48464f')]

def book(cv, x, y_bot, w, h, col, lean=0):
    R = BOOKS[col]
    for k in range(h):
        y = y_bot - k
        sh = int(round(lean * k / max(h - 1, 1)))
        for i in range(w):
            t = 3 if i == 0 else (1 if i < w - 1 else 0)
            if w == 2: t = 3 if i == 0 else 1
            cv.put(x + i + sh, y, R[t])
    if h >= 5:
        for i in range(w):
            cv.put(x + i, y_bot - 1, GOLD[3] if i == 0 else GOLD[2])

def shelf_face(variant, open_l=False, open_r=False):
    cv = Canvas()
    near_band(cv, open_l, open_r, wood=True)
    for y in range(6, T):
        for x in range(T):
            cv.put(x, y, WOOD[0])
    for (y0, y1) in ((6, 7), (14, 15), (22, 23)):
        for x in range(T):
            cv.put(x, y0, WOOD[5] if y0 != 6 else WOOD[3])
            cv.put(x, y1, WOOD[3] if y1 != 23 else WOOD[1])
    L = {0: [(13, [(0, 2, 5, 0), (2, 3, 6, 1), (5, 2, 5, 2), (7, 2, 4, 3), (9, 3, 6, 4), (12, 2, 5, 0), (14, 3, 6, 5),
                   (17, 2, 4, 3, 2), (21, 3, 6, 2)]),
             (21, [(1, 2, 5, 3), (3, 3, 6, 2), (6, 2, 6, 0), (8, 3, 5, 4), (13, 3, 6, 1), (16, 2, 5, 5), (18, 3, 6, 0),
                   (21, 2, 5, 3)])],
         1: [(13, [(0, 3, 6, 2), (3, 2, 5, 0), (5, 3, 6, 1), (8, 2, 5, 4), (15, 3, 6, 0), (18, 2, 5, 5), (20, 3, 6, 2)]),
             (21, [(0, 3, 6, 4), (3, 2, 5, 1), (5, 3, 6, 0), (8, 2, 6, 2), (16, 3, 6, 1), (19, 2, 5, 0), (21, 3, 6, 5)])]}[variant]
    for (yb, books) in L:
        for b in books:
            x, w, h, col = b[:4]
            book(cv, x, yb, w, h, col, b[4] if len(b) > 4 else 0)
    if variant == 0:
        for (y, col) in ((20, 3), (21, 0)):
            for x in range(10, 13 + (y - 20)):
                cv.put(x, y, BOOKS[col][2 if x == 10 else 1])
    else:
        sk = [".233.", "23443", "2L4L3", ".343.", ".2.2."]
        for dy, r in enumerate(sk):
            for dx, ch in enumerate(r):
                if ch == '.': continue
                cv.put(10 + dx, 9 + dy, LEAD if ch == 'L' else BONE[int(ch) + 1])
        hg = ["222", "434", ".4.", "444", "222"]
        for dy, r in enumerate(hg):
            for dx, ch in enumerate(r):
                if ch == '.': continue
                cv.put(11 + dx, 17 + dy, WOOD[5] if ch == '2' else (GOLD[4] if ch == '4' else GOLD[2]))
    if open_l:
        for y in range(6, T):
            cv.put(0, y, WOOD[6]); cv.put(1, y, WOOD[4])
    if open_r:
        for y in range(6, T):
            cv.put(T - 1, y, WOOD[1]); cv.put(T - 2, y, WOOD[3])
    return cv

# ───────────────────────── 옆문 위 벽면 ─────────────────────────

def doorway_on(cv):
    hole = arch(7, 16, 15, 0.6, T - 1)
    ring = arch(5, 18, 14, 0.6, T - 1) - hole
    frame_stone(cv, ring, STONE, 6, ((6, 11), (8, 8), (11, 7), (12, 7), (15, 8), (17, 11), (5, 18), (18, 18)))
    for (x, y) in hole:
        cv.put(x, y, (8, 6, 10, 255) if y < 13 else BLACK)

# ───────────────────────── 문 (24x30: 위 6줄은 윗칸) ─────────────────────────

DH = T + T // 4

def door_frame(cv):
    outer = arch(2, 21, 12, 0.58, DH - 1)
    inner = arch(5, 18, 13, 0.58, DH - 1)
    frame_stone(cv, outer - inner, STONE, 6, ((3, 8), (5, 5), (8, 2), (15, 2), (18, 5), (20, 8), (3, 15), (20, 15),
                                               (3, 22), (20, 22)))
    for x in range(3, 21):
        cv.put(x, DH - 1, STONE[7] if x < 20 else STONE[5])
    return inner

def wood_leaf(cv, inner):
    for (x, y) in inner:
        if y >= DH - 1: continue
        k = (x - 5) % 3
        t = (5, 4, 1)[k]
        if h2(11, x, y // 3) < 0.12 and k < 2: t -= 1
        cv.put(x, y, WOOD[t])
    for (x, y) in inner:
        if y < DH - 1 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
            cv.put(x, y, WOOD[0])
    for yb in (13, 23):
        for x in range(6, 18):
            cv.put(x, yb, IRON[5] if x < 13 else IRON[4]); cv.put(x, yb + 1, IRON[2])
        cv.put(6, yb - 1, IRON[4]); cv.put(6, yb + 2, IRON[4])
        for x in (8, 11, 14, 17):
            cv.put(x, yb, IRON[7])

def door_closed():
    cv = Canvas(T, DH)
    inner = door_frame(cv)
    wood_leaf(cv, inner)
    for (x, y, c) in ((15, 17, IRON[6]), (16, 17, IRON[4]), (14, 18, IRON[6]), (17, 18, IRON[3]), (14, 19, IRON[5]),
                      (17, 19, IRON[3]), (15, 20, IRON[4]), (16, 20, IRON[2])):
        cv.put(x, y, c)
    return cv

def door_open():
    cv = Canvas(T, DH)
    inner = door_frame(cv)
    for (x, y) in inner:
        if y < DH - 1: cv.put(x, y, BLACK)
    for y in range(DH - 6, DH - 1):
        for x in range(6, 18):
            if (x, y) in inner:
                c = FLOOR[clamp((y - (DH - 7)) * 4 // 6, FLOOR)]
                cv.put(x, y, c if (x + y) % 4 else FLOOR[1])
    for y in range(7, DH - 1):
        for x in range(5, 8):
            if (x, y) in inner:
                cv.put(x, y, WOOD[{5: 4, 6: 3, 7: 2}[x]])
    return cv

def door_locked():
    cv = door_closed()
    for x in range(7, 17):
        cv.put(x, 18, IRON[6] if x < 13 else IRON[4]); cv.put(x, 19, IRON[3])
    for (x, y), c in bevel(rect(10, 17, 13, 22), IRON, 5).items():
        cv.put(x, y, c)
    for (x, y) in ((10, 15), (10, 16), (11, 14), (12, 14), (13, 15), (13, 16)):
        cv.put(x, y, IRON[6] if x < 12 else IRON[4])
    cv.put(11, 19, GOLD[5]); cv.put(12, 19, GOLD[3]); cv.put(11, 20, GOLD[2])
    return cv

def door_crystal():
    cv = Canvas(T, DH)
    inner = door_frame(cv)
    for (x, y) in inner:
        if y >= DH - 1: continue
        f = ((x * 2 + y) // 4 + (x - y * 2) // 5) % 4
        cv.put(x, y, CRYS[(2, 3, 4, 3)[f]])
    for (x, y) in inner:
        if y < DH - 1 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
            cv.put(x, y, CRYS[0])
    for (x, y) in ((9, 11), (10, 10), (9, 17), (14, 20), (12, 7)):
        cv.put(x, y, CRYS[5])
    return cv

def doors():
    return {'closed': door_closed().img(), 'open': door_open().img(), 'locked': door_locked().img(),
            'crystal': door_crystal().img()}

def side_door(dark=False):
    leaf = Canvas(9, 21)
    for y in range(21):
        for x in range(9):
            t = 4 if x in (1, 4, 7) else (3 if x in (2, 5) else 1)
            if x == 0: t = 5
            if x == 8: t = 1
            if x in (3, 6): t = 2
            leaf.put(x, y, WOOD[t - (1 if dark else 0)])
    for yb in (3, 16):
        for x in range(9):
            leaf.put(x, yb, IRON[5] if x < 5 else IRON[3]); leaf.put(x, yb + 1, IRON[2])
        leaf.put(2, yb, IRON[7])
    for x in range(9):
        leaf.put(x, 0, WOOD[6] if x < 8 else WOOD[3])
    lc = Canvas(9, 21)
    for y in range(21):
        for x in range(9):
            f = ((x * 2 + y) // 4 + (x - y) // 5) % 3
            lc.put(x, y, CRYS[(3, 4, 2)[f]] if 0 < x < 8 else CRYS[1 if x else 3])
    lc.put(3, 5, CRYS[5]); lc.put(5, 12, CRYS[5])
    lock = Canvas(7, 8)
    for (x, y) in rect(1, 3, 5, 7):
        lock.put(x, y, IRON[5] if x < 3 else IRON[3])
    for (x, y) in ((2, 1), (2, 2), (3, 0), (4, 1), (4, 2)):
        lock.put(x, y, IRON[6])
    lock.put(3, 4, GOLD[5]); lock.put(3, 5, GOLD[2])
    for y in range(3, 8):
        lock.put(0, y, OUT); lock.put(6, y, OUT)
    return {'leaf': leaf.img(), 'leaf_crystal': lc.img(), 'lock': lock.img(),
            'jamb': (MAT['stone'][7], MAT['stone'][3], MAT['stone'][5])}

def threshold(floor_fn=None, R=None):
    R = R or STONE
    cv = (floor_fn or floor)(0)
    for y in range(0, 4):
        for x in range(6, 18):
            t = 7 if y == 0 else (6 if y < 2 else 4)
            if x == 6: t += 1
            if x == 17: t -= 2
            cv.put(x, y, R[clamp(t, R)])
    for x in range(6, 18):
        cv.put(x, 4, darken(cv.get(x, 4), 0.55))
    return cv.img()

def exit_faces(face_fn, R=None, round_=False):
    R = R or STONE
    out = []
    for locked in (False, True):
        cv = face_fn()
        if round_:
            hole = round_arch(7, 16, 15, T - 1); ring = round_arch(5, 18, 14, T - 1) - hole
        else:
            hole = arch(7, 16, 14, 0.6, T - 1); ring = arch(5, 18, 13, 0.6, T - 1) - hole
        frame_stone(cv, ring, R, 6)
        for (x, y) in hole:
            cv.put(x, y, BLACK)
        for (a, lv) in ((22, 4), (20, 3), (18, 2), (16, 1)):
            for x in range(8, 16):
                if (x, a) in hole:
                    cv.put(x, a, R[lv + 1]); cv.put(x, a + 1, R[lv])
        if locked:
            for (x, y) in hole:
                if x in (8, 10, 12, 14, 16) or y in (13, 18):
                    cv.put(x, y, IRON[5] if x < 12 else IRON[3])
        out.append(cv.img())
    return tuple(out)

# ───────────────────────── 보스 층 달빛 창 (벽 위에 덧그림, 바깥 투명) ─────────────────────────

def boss_window(red=False):
    cv = Canvas()
    outer = arch(4, 19, 13, 0.55, 21)
    inner = arch(6, 17, 14, 0.55, 20)
    frame_stone(cv, outer - inner, STONE, 6, ((5, 10), (7, 7), (11, 5), (12, 5), (16, 7), (18, 10), (4, 16), (19, 16)))
    G = GLASSR if red else GLASSB
    G2 = GLASSR if red else GLASSV
    for (x, y) in inner:
        if (x + y) % 3 == 0 or (x - y) % 3 == 0:
            cv.put(x, y, LEAD); continue
        lv = 4 if y < 11 else (3 if y < 16 else 2)
        c = G[lv] if ((x + y) // 3) % 2 else G2[clamp(lv - 1, G2)]
        if (x - 1, y) not in inner or (x, y - 1) not in inner:
            c = darken(c, 0.55)
        cv.put(x, y, c)
    for xm in (10, 13):
        for y in range(14, 21):
            cv.put(xm, y, STONE[6] if xm == 10 else STONE[4])
    for (x, y) in ((7, 14), (8, 13), (9, 14), (11, 13), (12, 12), (14, 14), (15, 13), (16, 14)):
        cv.put(x, y, STONE[5])
    for (x, y) in ell(12, 9.5, 2.3, 2.3):
        cv.put(x, y, STONE[5])
    core = GLASSR if red else GLASSV
    for (x, y, k) in ((11, 9, 4), (12, 9, 3), (11, 10, 3), (12, 10, 2)):
        cv.put(x, y, core[k])
    hot = (255, 236, 236, 255) if red else (232, 240, 255, 255)
    for (x, y) in ((7, 16), (8, 15), (11, 16), (15, 16), (9, 7)):
        cv.put(x, y, hot)
    for x in range(3, 21):
        cv.put(x, 21, STONE[8] if x < 20 else STONE[6])
        cv.put(x, 22, STONE[5] if x < 20 else STONE[4])
    return cv.img()
