# 흡혈귀의 성 벽 장식·책장·문 (32x32, 문은 32x40)
import math, random
from hd import *
from castle_hd import *

LEAD = (22, 17, 26, 255)
OUT = (12, 10, 16, 255)

def arch(x0, x1, ys, r_k=0.62, y_bot=None):
    """뾰족 아치 모양: x0~x1, 아치가 시작하는 행 ys, 아래로 y_bot까지 곧게"""
    W = x1 - x0 + 1
    r = r_k * W
    c1 = x0 + r - 0.5          # 왼쪽 호의 중심 (오른쪽에 있음)
    c2 = x1 + 1 - r + 0.5 - 1  # 오른쪽 호의 중심
    m = set()
    top = int(ys - r) - 1
    for y in range(top, (y_bot if y_bot is not None else ys) + 1):
        for x in range(x0, x1 + 1):
            if y >= ys:
                m.add((x, y)); continue
            px_, py_ = x + 0.5, y + 0.5
            d1 = math.hypot(px_ - (x0 + r), py_ - ys)
            d2 = math.hypot(px_ - (x1 + 1 - r), py_ - ys)
            if d1 <= r and d2 <= r:
                m.add((x, y))
    return m

def edge_of(m, d):
    return {p for p in m if (p[0] + d[0], p[1] + d[1]) not in m}

# ───────────────────────── 스테인드글라스 창 ─────────────────────────

def window_on(cv):
    outer = arch(7, 24, 18, 0.56, 27)
    inner = arch(10, 21, 19, 0.56, 26)
    frame = outer - inner
    for (x, y), c in bevel(frame, STONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((8, 14), (9, 12), (12, 10), (15, 9), (16, 9), (19, 10), (22, 12), (23, 14), (7, 21), (24, 21)):
        if (x, y) in frame:
            cv.put(x, y, STONE[3])
    # 유리: 두 창마다 가장자리 푸른 띠 + 가운데 세로로 이어진 붉은 마름모 보석, 가로 납줄 4줄마다
    for (x, y) in inner:
        lx = x - 10 if x < 16 else x - 17          # 창 안 가로 위치 0~4
        if y % 4 == 3 and y > 19:
            cv.put(x, y, LEAD); continue
        if lx in (0, 4):
            c = GLASSB[2] if (y // 4) % 2 else GLASSV[2]
        else:
            k = (y - 20) % 4                        # 마름모: 가운데 칸만 넓게
            if lx == 2 or (k in (1,) and lx in (1, 3)):
                c = GLASSR[3] if k != 1 else GLASSR[4]
                if k == 1 and lx == 2: c = GOLD[5]
            else:
                c = GLASSV[1]
        if y <= 17:
            c = GLASSB[3] if lx in (0, 4) else (GLASSV[3] if lx != 2 else GLASSB[4])
        if (x - 1, y) not in inner or (x, y - 1) not in inner:
            c = darken(c, 0.55)
        cv.put(x, y, c)
    # 가운데 창살 + 두 창의 뾰족한 머리 + 장미창
    for y in range(19, 27):
        cv.put(15, y, STONE[6]); cv.put(16, y, STONE[4])
    for (x, y) in ((11, 19), (12, 18), (13, 18), (14, 19), (17, 19), (18, 18), (19, 18), (20, 19)):
        cv.put(x, y, STONE[5])
    rose = ell(16, 14.6, 2.7, 2.7)
    for (x, y) in rose:
        cv.put(x, y, STONE[5])
    for (x, y, c) in ((15, 14, GLASSR[4]), (16, 14, GLASSR[3]), (15, 15, GLASSR[3]), (16, 15, GLASSR[2]),
                      (15, 13, GLASSV[4]), (16, 13, GLASSV[3]), (14, 15, GLASSV[3]), (17, 15, GLASSV[2]),
                      (14, 14, GLASSV[4]), (17, 14, GLASSV[3]), (15, 16, GLASSV[2]), (16, 16, GLASSV[1])):
        cv.put(x, y, c)
    # 달빛 반짝임
    for (x, y) in ((11, 21), (12, 20), (18, 21), (19, 20), (13, 13), (14, 12)):
        cv.put(x, y, (226, 234, 255, 255))
    # 창턱
    for x in range(6, 26):
        cv.put(x, 27, STONE[8] if x < 25 else STONE[6])
        cv.put(x, 28, STONE[5] if x < 25 else STONE[4])
        cv.put(x, 29, darken(cv.get(x, 29), 0.6))
    cv.put(6, 28, STONE[6])

# ───────────────────────── 성배 문장 태피스트리 ─────────────────────────

GRAIL = [  # 11x12 성배: 위가 넓은 잔 + 가는 대 + 받침 (숫자 = 금 램프 밝기)
    "45555555543",
    ".455555543.",
    ".2RRRRRRR2.",
    "..45555543.",
    "...455543..",
    "....454....",
    ".....4.....",
    ".....4.....",
    "....454....",
    "...45554...",
    "..4555554..",
    "..2222222..",
]

def tapestry_on(cv):
    # 쇠 막대와 둥근 끝 장식
    for x in range(6, 26):
        cv.put(x, 11, IRON[6] if x < 20 else IRON[4]); cv.put(x, 12, IRON[2])
    for (cx, lit) in ((5, True), (26, False)):
        for (dx, dy, t) in ((0, -1, 5), (-1, 0, 5), (0, 0, 7 if lit else 5), (1, 0, 4), (0, 1, 3)):
            cv.put(cx + dx, 11 + dy, IRON[t])
    # 천: 위는 막대에 감기고, 아래는 가운데가 V자로 파인 제비꼬리
    cloth = set()
    for y in range(13, 31):
        for x in range(8, 24):
            if y >= 26:
                k = y - 26
                if 15 - k <= x <= 16 + k:
                    continue
                if y >= 29 and (x < 8 + (y - 28) * 0 or x > 23):
                    continue
            cloth.add((x, y))
    for (x, y) in cloth:
        f = (x - 8) % 5           # 세로 주름: 마루(밝게) → 비탈 → 골(어둡게)
        t = (5, 4, 4, 3, 2)[f]
        if y == 13: t = 5
        if x == 23: t = 2
        if (x, y + 1) not in cloth: t -= 1
        cv.put(x, y, CRIM[clamp(t, CRIM)])
    # 금 테두리 + 모서리 장식
    for (x, y) in cloth:
        if (x in (9, 22) and 14 <= y <= 26) or (y == 14 and 9 <= x <= 22):
            cv.put(x, y, GOLD[4] if (x == 9 or y == 14) else GOLD[2])
    for k in range(0, 5):
        for (x, y, c) in ((9 + k, 26 + k, GOLD[3]), (22 - k, 26 + k, GOLD[2])):
            if (x, y) in cloth: cv.put(x, y, c)
    for (x, y) in ((10, 15), (21, 15)):
        cv.put(x, y, GOLD[5])
    # 성배 문장 (가운데)
    for dy, r in enumerate(GRAIL):
        for dx, ch in enumerate(r):
            if ch == '.': continue
            c = CRIM[6] if ch == 'R' else GOLD[int(ch)]
            if ch == 'R' and dx < 4: c = CRIM[7]
            cv.put(10 + dx, 15 + dy, c)
    # 꼬리 끝 금술 (두 끝에 늘어진 술)
    for (x0, x1) in ((8, 14), (17, 23)):
        for x in range(x0, x1 + 1):
            y = max(yy for (xx, yy) in cloth if xx == x) + 1
            if x % 2 == 0:
                cv.put(x, y, GOLD[3]); cv.put(x, y + 1, GOLD[1])
    # 벽에 드리운 그림자 (오른쪽·아래)
    for y in range(14, 31):
        for x in (24, 25):
            c = cv.get(x, y)
            if c in STONE and (x == 24 or y > 15): cv.put(x, y, tone(STONE, c, -2 if x == 24 else -1))

# ───────────────────────── 책장 ─────────────────────────

BOOKS = [ramp('2a0a12', '4a1420', '70202e', '8e3040'), ramp('0e2016', '183626', '24503a', '336a4c'),
         ramp('121a34', '1e2c52', '2c4274', '40598e'), ramp('2a1c10', '442e1a', '5e4226', '7a5834'),
         ramp('1e1424', '34223e', '4c3258', '664676'), ramp('16141a', '24222a', '34323c', '48464f')]

def book(cv, x, y_bot, w, h, col, seed, lean=0):
    R = BOOKS[col]
    for k in range(h):
        y = y_bot - k
        shift = int(round(lean * k / max(h - 1, 1)))
        for i in range(w):
            t = 2 if i == 0 else (1 if i < w - 1 else 0)
            if i == 0 and w >= 3: t = 3
            cv.put(x + i + shift, y, R[t])
    # 책등 금박 띠 두 줄
    for yy in (y_bot - 1, y_bot - h + 2):
        if h >= 6:
            for i in range(w):
                shift = int(round(lean * (y_bot - yy) / max(h - 1, 1)))
                cv.put(x + i + shift, yy, GOLD[3] if i == 0 else GOLD[2])

def shelf_face(variant, open_l=False, open_r=False):
    cv = Canvas()
    near_band(cv, open_l, open_r, wood=True)
    # 책장 안쪽(어두운 뒤판)
    for y in range(8, 32):
        for x in range(T):
            cv.put(x, y, WOOD[0] if (x + y) % 7 else WOOD[1])
    # 선반 두 칸
    for (y0, y1) in ((8, 9), (19, 20), (30, 31)):
        for x in range(T):
            cv.put(x, y0, WOOD[5] if y0 != 8 else WOOD[3])
            cv.put(x, y1, WOOD[3] if y1 != 31 else WOOD[1])
    rnd = random.Random(40 + variant)
    layouts = {
        0: [  # (x, w, h, 색, 기울기) 아래 선반 바닥 행 기준
            (18, [(1, 3, 8, 0, 0), (4, 2, 7, 1, 0), (6, 3, 8, 2, 0), (9, 2, 6, 3, 0), (12, 3, 8, 4, 0), (15, 2, 7, 0, 0),
                  (17, 3, 8, 5, 0), (20, 2, 7, 1, 0), (22, 3, 6, 3, 2), (27, 3, 8, 2, 0)]),
            (29, [(0, 2, 7, 3, 0), (2, 3, 8, 2, 0), (5, 2, 8, 0, 0), (7, 3, 7, 4, 0), (12, 3, 8, 1, 0), (15, 2, 6, 5, 0),
                  (17, 3, 8, 0, 0), (20, 3, 8, 2, 0), (23, 2, 7, 3, 0), (25, 3, 8, 4, 0), (28, 3, 7, 1, 0)]),
        ],
        1: [
            (18, [(0, 3, 8, 2, 0), (3, 2, 7, 0, 0), (5, 3, 8, 1, 0), (8, 2, 7, 4, 0), (10, 3, 5, 3, 2),
                  (19, 3, 8, 0, 0), (22, 2, 7, 5, 0), (24, 3, 8, 2, 0), (27, 2, 6, 3, 0), (29, 3, 8, 4, 0)]),
            (29, [(1, 3, 8, 4, 0), (4, 2, 7, 1, 0), (6, 3, 8, 0, 0), (9, 3, 8, 2, 0), (12, 2, 7, 3, 0),
                  (20, 3, 8, 1, 0), (23, 2, 7, 0, 0), (25, 3, 8, 5, 0), (28, 2, 7, 2, 0), (30, 2, 8, 3, 0)]),
        ],
    }[variant]
    for (yb, books) in layouts:
        for (x, w, h, col, lean) in books:
            book(cv, x, yb, w, h, col, rnd.random(), lean)
    if variant == 0:
        # 아래 칸에 눕혀 쌓은 책 두 권
        for (y, col) in ((28, 3), (29, 0)):
            for x in range(9, 12 + (y - 28)):
                cv.put(x, y, BOOKS[col][2 if x == 9 else 1])
    else:
        # 위 칸: 해골 하나, 아래 칸: 촛대 대신 모래시계
        sk = [".233.", "23443", "24343", "1L1L1", ".212.", ".1.1."]
        for dy, r in enumerate(sk):
            for dx, ch in enumerate(r):
                if ch == '.': continue
                c = LEAD if ch == 'L' else BONE[int(ch) + 1]
                cv.put(13 + dx, 13 + dy, c)
        hg = ["2222", ".43.", "..4.", ".44.", "4444", "2222"]
        for dy, r in enumerate(hg):
            for dx, ch in enumerate(r):
                if ch == '.': continue
                cv.put(15 + dx, 23 + dy, WOOD[5] if ch == '2' else (GOLD[4] if ch == '4' else GOLD[2]))
    # 열린 끝: 옆판
    if open_l:
        for y in range(8, 32):
            cv.put(0, y, WOOD[6]); cv.put(1, y, WOOD[4])
    if open_r:
        for y in range(8, 32):
            cv.put(31, y, WOOD[1]); cv.put(30, y, WOOD[3])
    return cv

# ───────────────────────── 옆문 위 벽면 (문 통로 윗부분) ─────────────────────────

def doorway_on(cv):
    hole = arch(9, 22, 19, 0.6, 31)
    ring = arch(7, 24, 18, 0.6, 31) - hole
    for (x, y), c in bevel(ring, STONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((8, 15), (11, 12), (15, 10), (16, 10), (20, 12), (23, 15), (7, 22), (24, 22), (7, 27), (24, 27)):
        if (x, y) in ring: cv.put(x, y, STONE[3])
    for (x, y) in hole:
        d = y - 12
        cv.put(x, y, (8, 6, 10, 255) if d < 6 else BLACK)

# ───────────────────────── 문 (32x40: 위 8줄은 윗칸) ─────────────────────────

def door_frame(cv):
    """뾰족 아치 돌문틀"""
    outer = arch(3, 28, 14, 0.62, 39)
    inner = arch(7, 24, 16, 0.62, 39)
    frame = outer - inner
    for (x, y), c in bevel(frame, STONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((5, 10), (8, 6), (12, 3), (19, 3), (23, 6), (26, 10), (4, 18), (27, 18), (4, 25), (27, 25),
                   (4, 32), (27, 32)):
        for dx in (0, 1, 2):
            p = (x + dx if x < 16 else x - dx, y)
            if p in frame: cv.put(p[0], p[1], STONE[3])
    # 문턱
    for x in range(4, 28):
        cv.put(x, 39, STONE[7] if x < 27 else STONE[5])
    return inner

def wood_leaf(cv, inner):
    for (x, y) in inner:
        if y >= 39: continue
        k = (x - 7) % 4
        t = 4 if k == 1 else (5 if k == 0 else (4 if k == 2 else 2))
        if k == 3: t = 1                                       # 판자 틈
        if h2(11, x, y // 3) < 0.12 and k in (1, 2): t -= 1     # 나뭇결
        cv.put(x, y, WOOD[clamp(t, WOOD)])
    # 안쪽 테 그늘 (문짝이 들어가 앉음)
    for (x, y) in inner:
        if y < 39 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
            cv.put(x, y, WOOD[0])
    # 쇠 띠 경첩 둘 (왼쪽 끝 고리 장식) + 징
    for yb in (17, 31):
        for x in range(8, 24):
            cv.put(x, yb, IRON[5] if x < 18 else IRON[4]); cv.put(x, yb + 1, IRON[2])
        for (x, y) in ((8, yb - 1), (9, yb - 2), (8, yb + 2), (9, yb + 3)):
            cv.put(x, y, IRON[4])
        for x in (11, 15, 19, 22):
            cv.put(x, yb, IRON[7])

def door_closed():
    cv = Canvas(32, 40)
    inner = door_frame(cv)
    wood_leaf(cv, inner)
    # 둥근 쇠고리 손잡이
    for (x, y, c) in ((20, 23, IRON[6]), (21, 23, IRON[5]), (19, 24, IRON[6]), (22, 24, IRON[3]), (19, 25, IRON[5]),
                      (22, 25, IRON[3]), (20, 26, IRON[4]), (21, 26, IRON[2]), (20, 22, IRON[7]), (21, 22, IRON[4])):
        cv.put(x, y, c)
    return cv

def door_open():
    cv = Canvas(32, 40)
    inner = door_frame(cv)
    for (x, y) in inner:
        if y >= 39: continue
        cv.put(x, y, BLACK)
    # 통로 너머 바닥이 어렴풋이
    for y in range(33, 39):
        for x in range(8, 24):
            if (x, y) in inner:
                k = (y - 32) / 7.0
                c = FLOOR[clamp(int(k * 4), FLOOR)]
                cv.put(x, y, c if (x + y) % 5 else FLOOR[1])
    # 안쪽으로 젖힌 문짝 (왼편, 비스듬히 보임)
    for y in range(9, 39):
        for x in range(7, 11):
            if (x, y) in inner:
                t = 4 if x == 8 else (3 if x == 9 else (2 if x == 10 else 5))
                cv.put(x, y, WOOD[t])
    for yb in (17, 31):
        for x in range(7, 11):
            if (x, yb) in inner: cv.put(x, yb, IRON[4])
    return cv

def door_locked():
    cv = door_closed()
    # 무거운 쇠 자물쇠 (빗장 + 금 열쇠 구멍)
    for x in range(9, 23):
        cv.put(x, 24, IRON[6] if x < 17 else IRON[4]); cv.put(x, 25, IRON[3])
    lock = rect(13, 22, 18, 29)
    for (x, y), c in bevel(lock, IRON, 5).items():
        cv.put(x, y, c)
    for (x, y) in ((14, 20), (14, 21), (15, 19), (16, 19), (17, 20), (17, 21)):
        cv.put(x, y, IRON[6] if x < 16 else IRON[4])
    cv.put(15, 24, GOLD[5]); cv.put(16, 24, GOLD[3]); cv.put(15, 25, GOLD[2]); cv.put(16, 25, GOLD[1])
    cv.put(15, 26, GOLD[1])
    return cv

def door_crystal():
    cv = Canvas(32, 40)
    inner = door_frame(cv)
    for (x, y) in inner:
        if y >= 39: continue
        # 결정면: 비스듬한 면마다 밝기
        f = ((x * 2 + y) // 5 + (x - y * 2) // 7) % 4
        t = (2, 3, 4, 3)[f]
        cv.put(x, y, CRYS[t])
    for (x, y) in inner:
        if y < 39 and ((x - 1, y) not in inner or (x, y - 1) not in inner):
            cv.put(x, y, CRYS[0])
    for (x, y) in ((12, 14), (13, 13), (12, 22), (18, 26), (19, 25), (16, 9), (11, 31)):
        cv.put(x, y, CRYS[5])
    return cv

def doors():
    return {'closed': door_closed().img(), 'open': door_open().img(), 'locked': door_locked().img(),
            'crystal': door_crystal().img()}

def side_door():
    leaf = Canvas(12, 28)
    for y in range(28):
        for x in range(12):
            t = 4 if x in (1, 2, 5, 6, 9) else (3 if x in (3, 7, 10) else 2)
            if x == 0: t = 5
            if x == 11: t = 1
            if x in (4, 8): t = 1
            leaf.put(x, y, WOOD[t])
    for yb in (4, 21):
        for x in range(12):
            leaf.put(x, yb, IRON[5] if x < 7 else IRON[3]); leaf.put(x, yb + 1, IRON[2])
        leaf.put(2, yb, IRON[7]); leaf.put(9, yb, IRON[6])
    for x in range(12):
        leaf.put(x, 0, WOOD[6] if x < 11 else WOOD[3])
    lc = Canvas(12, 28)
    for y in range(28):
        for x in range(12):
            f = ((x * 2 + y) // 4 + (x - y) // 5) % 3
            lc.put(x, y, CRYS[(3, 4, 2)[f]] if 0 < x < 11 else CRYS[1 if x else 3])
    lc.put(4, 6, CRYS[5]); lc.put(6, 15, CRYS[5])
    lock = Canvas(8, 10)
    for (x, y) in rect(1, 3, 6, 9):
        lock.put(x, y, IRON[5] if x < 4 else IRON[3])
    for (x, y) in ((2, 1), (2, 2), (3, 0), (4, 0), (5, 1), (5, 2)):
        lock.put(x, y, IRON[6])
    lock.put(3, 5, GOLD[5]); lock.put(4, 5, GOLD[3]); lock.put(3, 6, GOLD[2])
    for y in range(3, 10):
        lock.put(0, y, OUT); lock.put(7, y, OUT)
    return {'leaf': leaf.img(), 'leaf_crystal': lc.img(), 'lock': lock.img(), 'jamb': (STONE[7], STONE[4])}

def threshold():
    cv = floor(0)
    for y in range(0, 5):
        for x in range(8, 24):
            t = 7 if y == 0 else (6 if y < 3 else 4)
            if x == 8: t += 1
            if x == 23: t -= 2
            cv.put(x, y, STONE[clamp(t, STONE)])
    for x in range(8, 24):
        cv.put(x, 5, darken(cv.get(x, 5), 0.55))
    return cv.img()

# ───────────────────────── 보스 층 출구 (아치 + 계단 / 내린 쇠창살) ─────────────────────────

def exit_face(locked):
    cv = Canvas()
    near_band(cv)
    ashlar(cv)
    hole = arch(9, 22, 17, 0.6, 31)
    ring = arch(7, 24, 16, 0.6, 31) - hole
    for (x, y), c in bevel(ring, STONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in hole:
        cv.put(x, y, BLACK)
    # 내려가는 계단 (가까울수록 밝음)
    for (a, lv) in ((29, 4), (26, 3), (23, 2), (20, 1)):
        for x in range(10, 22):
            if (x, a) in hole:
                cv.put(x, a, STONE[lv + 1]); cv.put(x, a + 1, STONE[lv])
    if locked:
        for (x, y) in hole:
            if x in (10, 13, 16, 19, 21) or y in (16, 22, 28):
                cv.put(x, y, IRON[5] if x < 16 else IRON[3])
        for x in (10, 13, 16, 19, 21):
            cv.put(x, 31, IRON[7])
    return cv.img()

def exits():
    return exit_face(False), exit_face(True)

# ───────────────────────── 보스 층 달빛 창 (벽 위에 덧그리는 따로 된 그림, 바깥은 투명) ─────────────────────────

def boss_window(red=False):
    cv = Canvas()
    outer = arch(5, 26, 17, 0.55, 28)
    inner = arch(8, 23, 18, 0.55, 27)
    frame = outer - inner
    for (x, y), c in bevel(frame, STONE, 6).items():
        cv.put(x, y, c)
    for (x, y) in ((6, 14), (8, 11), (11, 8), (15, 7), (16, 7), (20, 8), (23, 11), (25, 14), (5, 21), (26, 21), (5, 25), (26, 25)):
        if (x, y) in frame:
            cv.put(x, y, STONE[3])
    G1, G2 = (GLASSB, GLASSV) if not red else (GLASSR, GLASSR)
    for (x, y) in inner:
        a, b = (x + y) % 4, (x - y) % 4
        if a == 0 or b == 0:
            cv.put(x, y, LEAD); continue
        cell = ((x + y) // 4 + (x - y) // 4) % 2
        lv = 4 if y < 14 else (3 if y < 21 else 2)
        c = (G1[lv], G2[clamp(lv - 1, G2)])[cell] if not red else (GLASSR[lv], GLASSR[clamp(lv - 1, GLASSR)])[cell]
        if (x - 1, y) not in inner or (x, y - 1) not in inner:
            c = darken(c, 0.55)
        cv.put(x, y, c)
    # 창살 둘 + 뾰족한 머리 셋 + 꼭대기 원창
    for xm in (13, 18):
        for y in range(18, 28):
            cv.put(xm, y, STONE[6]); cv.put(xm + 1, y, STONE[4])
    for (x, y) in ((9, 18), (10, 17), (11, 17), (12, 18), (15, 17), (16, 16), (17, 17), (20, 18), (21, 17), (22, 17), (23, 18)):
        cv.put(x, y, STONE[5])
    rose = ell(16, 12.5, 3.2, 3.2)
    for (x, y) in rose:
        cv.put(x, y, STONE[5])
    hot = (255, 236, 236, 255) if red else (232, 240, 255, 255)
    core = GLASSR if red else GLASSV
    for (x, y, k) in ((15, 12, 4), (16, 12, 3), (15, 13, 3), (16, 13, 2), (14, 12, 3), (17, 13, 2), (15, 11, 4), (16, 14, 2)):
        cv.put(x, y, core[k])
    for (x, y) in ((10, 20), (11, 19), (15, 20), (16, 19), (20, 20), (21, 19), (12, 9), (13, 8)):
        cv.put(x, y, hot)
    for x in range(4, 28):
        cv.put(x, 28, STONE[8] if x < 27 else STONE[6])
        cv.put(x, 29, STONE[5] if x < 27 else STONE[4])
    cv.put(4, 29, STONE[6])
    for x in range(5, 27):
        cv.put(x, 30, (0, 0, 0, 90))
    return cv.img()
