# 수정 광맥(11~14층) 24칸 타일 묶음
#  - 서늘한 잿빛 보라 암반, 벽을 뚫고 자란 보라·푸른 수정, 드워프 갱도의 나무 지지대
import math, random
from PIL import Image
from hd import *
import c24
from c24 import (ramp, tone, darken, mix, clamp, BLACK, CLEAR, WOOD, IRON, GOLD, T, H0, near_band, internal, overhang,
                 face_ends)
import c24_art as CA
import c24_wall as CW
import c24_obj as CO

ROCK = ramp('0b0a10', '151420', '1f1d2c', '29273a', '34314a', '403c58', '4d4867', '5b5577', '6b6488', '7d769a')
FLOOR = ramp('111118', '18181f', '1f2029', '282833', '30313d', '3a3b48', '454655', '525363')
FLOORW = ramp('101219', '171a21', '1e222b', '262b35', '2e3440', '373e4b', '424a58', '4e5767')
CV = ramp('170c2a', '27164a', '3b2272', '55319e', '7448c6', '9c78e4', 'c8b4f8', 'f0eaff')   # 보라 수정
CB = ramp('0a1729', '102a4a', '1a4478', '2864a6', '3f8acb', '6cb2e6', 'a8dcf6', 'e8f8ff')   # 푸른 수정
LICH = ramp('0d2026', '123540', '17505a', '1f7376', '3aa39a', '72d4c2', 'c6fff0')            # 빛 이끼
OUT = (9, 8, 14, 255)

def use():
    c24.set_mat(stone=ROCK, floor=FLOOR, floorw=FLOORW, wood=WOOD, wooden_tops=True)

# ───────────────────────── 바닥: 매끄러운 암반 판 (보로노이, 24칸마다 이어짐) ─────────────────────────

def _cells(seed, n):
    r = random.Random(seed)
    pts = []
    for i in range(n):
        pts.append((r.uniform(0, T), r.uniform(0, T), r.choice((3, 4, 4, 5))))
    return pts

def _wrapd(ax, ay, bx, by):
    dx = abs(ax - bx); dy = abs(ay - by)
    dx = min(dx, T - dx); dy = min(dy, T - dy)
    return dx * dx + dy * dy * 1.25

def slab_floor(seed=0, n=4, R=None):
    """암반 판: 칸마다 가장 가까운 점을 정하고, 다른 판과 맞닿은 곳은 틈, 위·왼쪽 테는 밝게"""
    R = R or FLOOR
    pts = _cells(301 + seed, n)
    own = [[0] * T for _ in range(T)]
    for y in range(T):
        for x in range(T):
            best, bi = 1e9, 0
            for i, (px, py, _) in enumerate(pts):
                d = _wrapd(x + 0.5, y + 0.5, px, py)
                if d < best: best, bi = d, i
            own[y][x] = bi
    nz = mix_noise(77 + seed)
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            i = own[y][x]
            base = pts[i][2]
            up = own[(y - 1) % T][x] != i; lf = own[y][(x - 1) % T] != i
            dn = own[(y + 1) % T][x] != i; rt = own[y][(x + 1) % T] != i
            if dn or rt:
                t = 2 if h2(seed, x // 2, y // 2) < 0.75 else base - 1
            elif up or lf:
                t = base + (1 if h2(seed + 9, x, y) < 0.7 else 0)
            else:
                t = base + (1 if nz[y][x] > 0.45 else (-1 if nz[y][x] < -0.5 else 0))
                q = h2(seed, x, y)
                if q < 0.04: t -= 1
                elif q > 0.975: t += 1
            cv.put(x, y, R[clamp(t, R)])
    return cv

def floor(v=0):
    use()
    cv = slab_floor({0: 0, 1: 3, 2: 5}[v])
    if v == 1:
        for (x, y) in ((6, 14), (16, 5), (19, 18)):
            pebble(cv, x, y)
    if v == 2:
        x, y = 4, 9
        for i in range(9):
            if cv.get(x, y) not in (FLOOR[1],):
                cv.put(x, y, FLOOR[1]); cv.put(x, y + 1, FLOOR[4])
            x += 1; y += (1 if i % 3 == 1 else 0)
    return cv

def pebble(cv, x, y):
    cv.put(x, y, FLOOR[6]); cv.put(x + 1, y, FLOOR[5]); cv.put(x, y + 1, FLOOR[4]); cv.put(x + 1, y + 1, FLOOR[2])
    cv.put(x + 2, y + 1, FLOOR[1]); cv.put(x, y + 2, FLOOR[1]); cv.put(x + 1, y + 2, FLOOR[1])

# ───────────────────────── 수정 (육각 기둥 결정) ─────────────────────────

def prism(bx, by, h, w, lean=0.0):
    """밑변 가운데(bx, by), 높이 h, 반폭 w 인 결정. (마스크, 등줄기 함수)"""
    tipx = bx + lean
    sh = max(1.0, min(h * 0.45, w * 1.3))
    pts = [(tipx, by - h), (bx + w + lean * 0.35, by - h + sh), (bx + w, by + 0.6), (bx - w, by + 0.6),
           (bx - w + lean * 0.35, by - h + sh)]
    m = poly(pts)
    def ridge_x(y):
        t = (y - (by - h)) / max(h, 1)
        return tipx + (bx - tipx) * t + w * 0.18
    return m, ridge_x

def crystal(o, bx, by, h, w, R, lean=0.0, glow=False, body=True):
    m, rx = prism(bx, by, h, w, lean)
    d = {}
    ys = [y for (_, y) in m]
    top = min(ys) if ys else by
    for (x, y) in m:
        r = rx(y + 0.5)
        if x + 0.5 < r - 0.6: t = 5
        elif x + 0.5 < r + 0.6: t = 6
        else: t = 3
        if y >= by - 1: t -= 1                   # 밑동은 바닥에 묻혀 어두움
        if (x - 1, y) not in m and t == 5: t = 4
        if (x + 1, y) not in m: t = 2
        d[(x, y)] = R[clamp(t, R)]
    if isinstance(o, Obj):
        o.paint(d, body)
    else:
        for p, c in d.items(): o.put(p[0], p[1], c)
    tx = int(round(bx + lean)); ty = int(top)
    put = (lambda x, y, c: o.px(x, y, c, body)) if isinstance(o, Obj) else o.put
    put(tx, ty, R[7]); put(tx, ty + 1, R[6])
    if glow and h > 6:
        put(int(round(rx(top + h * 0.55))) - 1, int(top + h * 0.55), R[7])
    return m

def shards_tile(v):
    cv = floor(0 if v == 0 else 1)
    o = Obj(T, T)
    if v == 0:
        spots = [(6, 9, 5, 1.4, CV, -0.8), (8, 10, 3, 1.0, CV, 0.6), (17, 18, 4, 1.2, CB, 0.5), (15, 19, 2, 0.8, CB, -0.4)]
    else:
        spots = [(14, 7, 4, 1.2, CB, 0.4), (5, 17, 5, 1.4, CV, -0.6), (7, 18, 3, 1.0, CV, 0.7), (19, 15, 2, 0.8, CV, 0)]
    for (x, y, h, w, R, l) in spots:
        o.shadow(x + 1, y + 0.5, w + 1.2, 1.1, 120)
        crystal(o, x, y, h, w, R, l)
    o.outline(OUT)
    im = cv.img(); im.alpha_composite(o.img())
    # 흩어진 작은 조각
    for (x, y, R) in ([(12, 4, CB), (20, 10, CV), (3, 20, CB)] if v == 0 else [(10, 12, CV), (21, 3, CB)]):
        im.putpixel((x, y), R[6]); im.putpixel((x + 1, y), R[4])
    return im

# ───────────────────────── 빛 이끼 (긴 풀 아닌 낮은 풀) ─────────────────────────

def lichen_tile(v):
    """빛 이끼: 바닥 틈에 낀 작은 덩이들. 가운데가 은은히 빛나고 둘레로 번짐"""
    cv = floor(v)
    spots = [(5, 6, 3.2, 2.2), (15, 4, 2.4, 1.7), (18, 15, 3.6, 2.4), (8, 18, 2.6, 1.8), (12, 11, 1.8, 1.3)] if v == 0 else \
            [(4, 14, 3.4, 2.3), (13, 7, 3.0, 2.0), (19, 19, 2.4, 1.6), (20, 5, 1.8, 1.3), (10, 20, 2.0, 1.4)]
    for (cx, cy, rx, ry) in spots:
        for (x, y) in ell(cx, cy, rx + 1.2, ry + 1.0):
            X, Y = x % T, y % T
            d = ((x + 0.5 - cx) / (rx + 1.2)) ** 2 + ((y + 0.5 - cy) / (ry + 1.0)) ** 2
            old = cv.get(X, Y)
            if d > 0.62:
                if h2(21 + v, X, Y) < 0.5: cv.put(X, Y, mix(old, LICH[2], 0.35))
            else:
                t = 2 if d > 0.3 else 3
                if h2(23 + v, X, Y) < 0.25: t += 1
                cv.put(X, Y, mix(old, LICH[t], 0.7))
        cv.put(int(cx) % T, int(cy) % T, LICH[5])
        if rx > 2.5: cv.put((int(cx) + 1) % T, int(cy) % T, LICH[6])
    return cv.img()

# ───────────────────────── 정동 바닥 (특수방): 결정면 마름모 ─────────────────────────

def geode_floor(v=0):
    """정동 바닥: 깎인 결정면을 맞붙인 바닥. 면마다 빛 받는 쪽이 달라 은은하게 반짝임"""
    R = CV
    pts = _cells(640 + v * 13, 7)
    own = [[0] * T for _ in range(T)]
    for y in range(T):
        for x in range(T):
            best, bi = 1e9, 0
            for i, (px, py, _) in enumerate(pts):
                d = _wrapd(x + 0.5, y + 0.5, px, py)
                if d < best: best, bi = d, i
            own[y][x] = bi
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            i = own[y][x]
            px, py, b = pts[i]
            dx = ((x + 0.5 - px + T / 2) % T) - T / 2; dy = ((y + 0.5 - py + T / 2) % T) - T / 2
            # 면 하나를 두 쪽으로: 빛 쪽(왼쪽 위)은 밝게
            t = (b - 2) + (1 if dx + dy < 0 else 0)
            if own[(y + 1) % T][x] != i or own[y][(x + 1) % T] != i: t = 1
            elif own[(y - 1) % T][x] != i or own[y][(x - 1) % T] != i: t = b - 1
            cv.put(x, y, R[clamp(t, R)])
    for (x, y) in ((4, 3), (15, 9), (9, 17), (20, 20)):
        if cv.get(x, y) != R[1]: cv.put(x, y, R[5])
    return cv.img()

# ───────────────────────── 계단·우물·받침대·낭떠러지 ─────────────────────────

def ladder_up():
    """오르는 곳: 바위틈에 걸친 드워프 갱도 사다리"""
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    # 바위 가장자리
    for y in range(T):
        for (x, t) in ((0, 2), (1, 6), (2, 5), (3, 3), (20, 3), (21, 5), (22, 4), (23, 2)):
            cv.put(x, y, ROCK[t] if not (y % 7 == 6 and x in (1, 2, 21, 22)) else ROCK[3])
    for y in range(T):
        for x in range(4, 20):
            k = y / T
            cv.put(x, y, darken(ROCK[3], 0.25 + 0.55 * k))
    # 사다리 기둥 둘 + 가로대
    for y in range(T):
        for (x, t) in ((6, 5), (7, 4), (16, 4), (17, 2)):
            cv.put(x, y, WOOD[t])
        cv.put(5, y, WOOD[1]); cv.put(18, y, WOOD[0])
    for y0 in (2, 8, 14, 20):
        for x in range(8, 16):
            cv.put(x, y0, WOOD[6] if x < 12 else WOOD[5]); cv.put(x, y0 + 1, WOOD[3]); cv.put(x, y0 + 2, (0, 0, 0, 255))
        cv.put(6, y0, IRON[6]); cv.put(17, y0, IRON[4])
    return cv

def hole_down(fl):
    """내려가는 곳: 암반에 뚫린 구멍과 아래로 걸린 사다리"""
    cv = fl
    hole = ell(12, 12.5, 9.5, 8.8)
    rim = ell(12, 12.5, 11.0, 10.2) - hole
    for (x, y), c in bevel(rim, ROCK, 5, grain=0.1, seed=5).items():
        cv.put(x, y, c)
    for (x, y) in hole:
        d = (y - 4) / 17.0
        cv.put(x, y, BLACK if d > 0.35 else darken(ROCK[2], 0.6 - d))
    for (x, y) in hole:
        if (x, y - 1) not in hole: cv.put(x, y, ROCK[1])
    for y in range(6, 22):
        for (x, t) in ((8, 4), (9, 3), (15, 3), (16, 2)):
            if (x, y) in hole:
                k = max(0.15, 1.0 - (y - 6) / 16.0)
                cv.put(x, y, darken(WOOD[t], k))
    for y0 in (7, 11, 15):
        for x in range(10, 15):
            if (x, y0) in hole:
                cv.put(x, y0, darken(WOOD[5], max(0.2, 1.0 - (y0 - 6) / 14.0)))
    return cv

def pedestal():
    cv = floor(0)
    for (x, y) in {(x + 1, y + 1) for x in range(3, 21) for y in range(4, 21)} - rect(3, 4, 20, 20):
        c = cv.get(x, y)
        if c: cv.put(x, y, darken(c, 0.55))
    for (x, y), c in bevel(rect(3, 4, 20, 20), ROCK, 5).items():
        cv.put(x, y, c)
    for (x, y), c in bevel(rect(5, 6, 18, 18), ROCK, 6).items():
        cv.put(x, y, c)
    # 가운데 정동 결정 박힘
    g = ell(12, 12, 4.6, 4.0)
    for (x, y), c in bevel(g, CV, 3).items():
        cv.put(x, y, c)
    for (x, y) in ((10, 10), (11, 9)):
        cv.put(x, y, CV[7])
    cv.put(13, 13, CV[1]); cv.put(14, 12, CV[2])
    return cv.img()

def well(full):
    cv = CA.well(full, floor(0), ROCK)
    if not full:
        return cv.img()
    return cv.img()

def floor_tiles():
    use()
    F = {}
    F['FLOOR'] = floor(0).img(); F['FLOOR_ALT1'] = floor(1).img(); F['FLOOR_ALT2'] = floor(2).img()
    F['FLOOR_DECO'] = shards_tile(0); F['FLOOR_DECO_ALT'] = shards_tile(1)
    F['GRASS'] = lichen_tile(0); F['GRASS_ALT'] = lichen_tile(1)
    F['EMBERS'] = CA.embers_tile(0, floor).img(); F['EMBERS_ALT'] = CA.embers_tile(1, floor).img()
    F['FLOOR_SP'] = geode_floor(0); F['FLOOR_SP_ALT'] = geode_floor(1)
    F['ENTRANCE'] = ladder_up().img(); F['EXIT'] = hole_down(floor(0)).img()
    F['WELL'] = well(True); F['EMPTY_WELL'] = well(False)
    F['PEDESTAL'] = pedestal()
    F['CHASM_FLOOR'] = CA.chasm_floor(floor(0), FLOOR).img()
    sp = Canvas.of(geode_floor(0))
    F['CHASM_FLOOR_SP'] = CA.chasm_floor(sp, CV).img()
    F['CHASM_WATER'] = CA.chasm_water().img()
    return F

# 맑은 지하수 물가 (물빛과 맞춤)
WATER_EDGE = {'wet': (14, 22, 34), 'lit': [(52, 92, 128, 255), (84, 136, 172, 255)], 'dark': (10, 18, 30, 255)}

# ───────────────────────── 벽면: 울퉁불퉁한 바위 + 박힌 수정 ─────────────────────────

def rock_face(cv, seed=0):
    """6~23행: 바위덩이 (가로로 이어지는 보로노이), 덩이마다 위·왼쪽 밝게"""
    r = random.Random(500 + seed)
    pts = [(r.uniform(0, T), r.uniform(6, T + 4), r.choice((4, 5, 5, 6))) for _ in range(6)]
    def own(x, y):
        best, bi = 1e9, 0
        for i, (px, py, _) in enumerate(pts):
            dx = abs(x + 0.5 - px); dx = min(dx, T - dx)
            d = dx * dx * 0.8 + (y + 0.5 - py) ** 2
            if d < best: best, bi = d, i
        return bi
    O = {(x, y): own(x, y) for x in range(T) for y in range(6, T + 2)}
    nz = vnoise(31 + seed, T, 4)
    for y in range(6, T):
        for x in range(T):
            i = O[(x, y)]
            base = pts[i][2]
            up = y > 6 and O[(x, y - 1)] != i
            lf = O[((x - 1) % T, y)] != i
            dn = O[(x, y + 1)] != i
            rt = O[((x + 1) % T, y)] != i
            if dn or rt: t = 1
            elif up: t = base + 2
            elif lf: t = base + 1
            else:
                t = base + (1 if nz[y][x] > 0.5 else (-1 if nz[y][x] < -0.45 else 0))
            cv.put(x, y, ROCK[clamp(t, ROCK)])
    # 처마 밑 그늘, 발치 어둠
    for x in range(T):
        cv.put(x, 6, tone(ROCK, cv.get(x, 6), -3)); cv.put(x, 7, tone(ROCK, cv.get(x, 7), -1))
        cv.put(x, T - 1, ROCK[1])

def wall_face(alt=False, open_l=False, open_r=False):
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    rock_face(cv, 1 if alt else 0)
    if alt:
        o = Obj(T, T)
        crystal(o, 17, 20, 6, 1.6, CB, 0.8)
        crystal(o, 14, 21, 4, 1.2, CB, -0.6)
        o.outline(OUT)
        paste_obj(cv, o)
    face_ends(cv, open_l, open_r)
    return cv

def paste_obj(cv, o):
    im = o.img(); p = im.load()
    for y in range(T):
        for x in range(T):
            a = p[x, y][3]
            if a == 255: cv.put(x, y, p[x, y])
            elif a > 0:
                c = cv.get(x, y)
                if c: cv.put(x, y, darken(c, 1 - a / 400.0))

def crystal_vein_face(R, alt, open_l=False, open_r=False):
    """WALL_DECO: 바위를 뚫고 나온 큰 수정 무리 (빛남)"""
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r)
    rock_face(cv, 2 if not alt else 3)
    o = Obj(T, T)
    if not alt:
        spec = [(8, 22, 12, 2.6, -1.5), (13, 22, 15, 3.0, 0.6), (18, 22, 9, 2.2, 2.0), (4, 22, 6, 1.6, -1.6)]
    else:
        spec = [(6, 22, 9, 2.2, -1.0), (12, 22, 13, 2.8, 0.3), (17, 21, 10, 2.4, 1.2), (20, 22, 5, 1.4, 1.5)]
    for (x, y, h, w, l) in spec:
        crystal(o, x, y, h, w, R, l, glow=True)
    o.outline(OUT)
    # 수정 둘레 바위에 비친 빛
    m = o.body
    for (x, y) in list(m):
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            X, Y = x + dx, y + dy
            if (X, Y) not in m and 7 < Y < T and 0 <= X < T:
                c = cv.get(X, Y)
                if c in ROCK: cv.put(X, Y, mix(c, R[4], 0.35))
    paste_obj(cv, o)
    face_ends(cv, open_l, open_r)
    return cv

def timber_face(variant, open_l=False, open_r=False):
    """BOOKSHELF: 드워프 갱도 나무 지지대 (a: 걸린 등불, b: 광석 선반)"""
    use()
    cv = Canvas()
    near_band(cv, open_l, open_r, wood=True)
    rock_face(cv, 4 + variant)
    # 기둥 둘
    for y in range(6, T):
        for (x, t) in ((2, 5), (3, 6), (4, 4), (5, 2), (18, 5), (19, 6), (20, 4), (21, 2)):
            cv.put(x, y, WOOD[t] if not (y % 6 == 3 and x in (3, 19)) else WOOD[4])
        cv.put(1, y, OUT); cv.put(22, y, OUT)
    # 위 가로대
    for x in range(1, 23):
        cv.put(x, 6, WOOD[2]); cv.put(x, 7, WOOD[6] if x < 20 else WOOD[5]); cv.put(x, 8, WOOD[5]); cv.put(x, 9, WOOD[3])
        cv.put(x, 10, OUT if x in (1, 22) or 5 < x < 18 else cv.get(x, 10))
    for (x, y) in ((3, 8), (20, 8)):
        cv.put(x, y, IRON[6]); cv.put(x, y + 1, IRON[3])
    if variant == 0:
        # 쇠고리에 걸린 등불 (수정 조각을 넣은 드워프 등)
        cv.put(11, 10, IRON[4]); cv.put(12, 10, IRON[3]); cv.put(11, 11, IRON[5]); cv.put(12, 12, IRON[4])
        for (x, y), c in bevel(rect(9, 13, 14, 19), IRON, 3).items():
            cv.put(x, y, c)
        for (x, y) in rect(10, 14, 13, 18):
            cv.put(x, y, CB[5] if (x + y) % 3 else CB[6])
        cv.put(11, 15, CB[7]); cv.put(12, 16, CB[7])
        for (x, y) in ((8, 15), (15, 15), (8, 17), (15, 17), (11, 20), (12, 21)):
            c = cv.get(x, y)
            if c in ROCK: cv.put(x, y, mix(c, CB[5], 0.45))
    else:
        # 광석 선반: 가로 널빤지 위에 수정 원석
        for x in range(6, 18):
            cv.put(x, 16, WOOD[6]); cv.put(x, 17, WOOD[4]); cv.put(x, 18, WOOD[1])
        o = Obj(T, T)
        crystal(o, 9, 15, 5, 1.6, CV, -0.5)
        crystal(o, 13, 15, 4, 1.4, CB, 0.4)
        crystal(o, 16, 15, 3, 1.0, CV, 0.6)
        o.outline(OUT)
        paste_obj(cv, o)
        for x in range(6, 18):
            cv.put(x, 19, darken(cv.get(x, 19), 0.5))
    face_ends(cv, open_l, open_r)
    return cv

def face(kind, open_l, open_r):
    if kind == 'wall': return wall_face(False, open_l, open_r).img()
    if kind == 'wall_alt': return wall_face(True, open_l, open_r).img()
    if kind == 'deco': return crystal_vein_face(CV, False, open_l, open_r).img()
    if kind == 'deco_alt': return crystal_vein_face(CB, True, open_l, open_r).img()
    if kind == 'shelf_a': return timber_face(0, open_l, open_r).img()
    if kind == 'shelf_b': return timber_face(1, open_l, open_r).img()
    if kind == 'door':
        cv = wall_face(False, open_l, open_r)
        mine_doorway_on(cv)
        return cv.img()
    raise ValueError(kind)

# ───────────────────────── 문: 갱도 나무 문틀 (24x30, 위 6줄은 윗칸) ─────────────────────────

DH = CW.DH

def mine_frame(cv, y_top=5):
    """기둥 둘과 가로대, 안쪽 문 구멍 칸 집합을 돌려줌"""
    for y in range(y_top, DH):
        for (x, t) in ((3, 5), (4, 6), (5, 4), (6, 2), (17, 5), (18, 6), (19, 4), (20, 2)):
            cv.put(x, y, WOOD[t])
        cv.put(2, y, OUT); cv.put(21, y, OUT)
    for x in range(2, 22):
        cv.put(x, y_top, OUT if x in (2, 21) else WOOD[2])
        cv.put(x, y_top + 1, WOOD[6] if x < 18 else WOOD[5]); cv.put(x, y_top + 2, WOOD[5]); cv.put(x, y_top + 3, WOOD[3])
    for (x, y) in ((4, y_top + 2), (19, y_top + 2)):
        cv.put(x, y, IRON[6]); cv.put(x, y + 1, IRON[3])
    return rect(7, y_top + 4, 16, DH - 2)

def mine_doorway_on(cv):
    for y in range(8, T):
        for (x, t) in ((4, 5), (5, 6), (6, 4), (7, 2), (16, 5), (17, 6), (18, 4), (19, 2)):
            cv.put(x, y, WOOD[t])
    for x in range(4, 20):
        cv.put(x, 8, WOOD[6] if x < 17 else WOOD[5]); cv.put(x, 9, WOOD[4]); cv.put(x, 10, WOOD[2])
    for y in range(11, T):
        for x in range(8, 16):
            cv.put(x, y, (8, 7, 12, 255) if y < 14 else BLACK)

def mine_door(kind):
    cv = Canvas(T, DH)
    hole = mine_frame(cv)
    if kind == 'open':
        for (x, y) in hole: cv.put(x, y, BLACK)
        for y in range(DH - 6, DH - 1):
            for x in range(7, 17):
                cv.put(x, y, FLOOR[clamp((y - (DH - 7)) * 4 // 6, FLOOR)])
        for y in range(10, DH - 1):
            for x in (7, 8):
                cv.put(x, y, WOOD[3 if x == 7 else 2])
    elif kind == 'crystal':
        for (x, y) in hole:
            f = ((x * 2 + y) // 4 + (x - y * 2) // 5) % 4
            cv.put(x, y, CB[(2, 3, 4, 3)[f]])
        for (x, y) in hole:
            if (x - 1, y) not in hole or (x, y - 1) not in hole: cv.put(x, y, CB[1])
        for (x, y) in ((9, 12), (10, 11), (9, 19), (14, 22), (13, 10)):
            cv.put(x, y, CB[6])
    else:
        # 널빤지 문 + 쇠띠
        for (x, y) in hole:
            k = (x - 7) % 3
            t = (5, 4, 2)[k]
            if h2(17, x, y // 3) < 0.12 and k < 2: t -= 1
            cv.put(x, y, WOOD[t])
        for (x, y) in hole:
            if (x - 1, y) not in hole or (x, y - 1) not in hole: cv.put(x, y, WOOD[0])
        for yb in (12, 23):
            for x in range(7, 17):
                cv.put(x, yb, IRON[5] if x < 13 else IRON[4]); cv.put(x, yb + 1, IRON[2])
            for x in (8, 11, 14):
                cv.put(x, yb, IRON[7])
        cv.put(14, 18, IRON[6]); cv.put(15, 18, IRON[4]); cv.put(14, 19, IRON[3])
        if kind == 'locked':
            for (x, y), c in bevel(rect(10, 16, 13, 21), IRON, 5).items():
                cv.put(x, y, c)
            for (x, y) in ((10, 14), (10, 15), (11, 13), (12, 13), (13, 14), (13, 15)):
                cv.put(x, y, IRON[6] if x < 12 else IRON[4])
            cv.put(11, 18, GOLD[5]); cv.put(12, 18, GOLD[3]); cv.put(11, 19, GOLD[2])
    for x in range(3, 21):
        cv.put(x, DH - 1, ROCK[6] if x < 19 else ROCK[4])
    return cv

def exit_faces():
    out = []
    for locked in (False, True):
        cv = wall_face(False)
        mine_doorway_on(cv)
        for (a, lv) in ((22, 4), (20, 3), (18, 2), (16, 1)):
            for x in range(8, 16):
                cv.put(x, a, ROCK[lv + 1]); cv.put(x, a + 1, ROCK[lv])
        if locked:
            for y in range(11, T):
                for x in range(8, 16):
                    if x in (9, 12, 15) or y in (14, 19):
                        cv.put(x, y, IRON[5] if x < 12 else IRON[3])
        out.append(cv.img())
    return tuple(out)

# ───────────────────────── 물건 ─────────────────────────

def thicket(v):
    """결정 덤불 (긴 풀 대신): 굵기와 기울기가 제각각인 결정 무리. 높이 30 (위 6줄은 윗칸)"""
    H = 30
    o = Obj(T, H)
    o.shadow(12, H - 2.5, 10.5, 2.4, 110)
    if v == 0:
        spec = [(12, 25, 3.0, CV, 0.4), (6, 17, 2.4, CV, -2.6), (18, 19, 2.6, CB, 2.4), (3, 9, 1.6, CB, -1.8),
                (21, 10, 1.6, CV, 1.6), (9, 11, 1.8, CB, -0.6), (15, 13, 1.8, CV, 1.0)]
    else:
        spec = [(10, 22, 2.8, CB, -0.8), (16, 26, 3.0, CV, 1.0), (4, 14, 2.0, CV, -2.2), (20, 15, 2.2, CB, 2.0),
                (13, 10, 1.8, CV, 0.2), (7, 9, 1.4, CV, -0.8), (22, 7, 1.2, CB, 1.2)]
    spec.sort(key=lambda s: -s[1])
    for (x, h, w, R, l) in spec:
        crystal(o, x, H - 2 - (1 if h < 12 else 0), h, w, R, l, glow=h > 14)
    o.outline(OUT)
    return o.img()

def broken_thicket(v):
    o = Obj(T, T)
    r = random.Random(90 + v)
    for i, x in enumerate([4, 8, 12, 16, 20] if v == 0 else [3, 7, 11, 15, 19, 21]):
        R = CV if (i + v) % 3 else CB
        h = r.choice((2, 3, 3, 4))
        crystal(o, x, T - 3 - r.randint(0, 3), h, 1.2, R, r.uniform(-0.5, 0.5))
    o.outline(OUT)
    im = o.img()
    for (x, y, R) in ((6, 12, CV), (14, 9, CB), (18, 15, CV), (10, 17, CB), (3, 10, CB)):
        im.putpixel((x, y), R[6]); im.putpixel((x + 1, y), R[3])
    return im

def pillar():
    """수정 기둥 (REGION_DECO): 바닥에서 솟은 굵은 결정 다발. 높이 40"""
    H = 40
    o = Obj(T, H)
    o.shadow(12, H - 3, 10, 2.6, 120)
    crystal(o, 7, H - 3, 18, 3.0, CV, -2.0, glow=True)
    crystal(o, 17, H - 3, 22, 3.2, CV, 1.6, glow=True)
    crystal(o, 12, H - 2, 34, 4.4, CV, 0.0, glow=True)
    crystal(o, 4, H - 2, 8, 1.8, CB, -1.4)
    crystal(o, 20, H - 2, 9, 1.8, CB, 1.6)
    o.outline(OUT)
    return o.img()

def cart():
    """광차 (REGION_DECO_ALT): 수정 원석을 실은 드워프 광차"""
    o = Obj(T, T)
    o.shadow(12, 21.5, 10, 2, 120)
    body = poly([(2, 10), (22, 10), (20, 19), (4, 19)])
    o.paint(bevel(body, IRON, 4, grain=0.08, seed=3))
    for x in range(3, 22):
        o.px(x, 10, IRON[7] if x < 18 else IRON[5])
        o.px(x, 11, IRON[2])
    for x in (6, 12, 18):
        for y in range(12, 19):
            o.px(x, y, IRON[6] if y < 16 else IRON[5])
    for (cx,) in ((7,), (17,)):
        w = ell(cx, 20.5, 2.6, 2.6)
        o.paint(bevel(w, IRON, 3))
        o.px(cx, 20, IRON[7])
    crystal(o, 7, 10, 6, 1.8, CV, -0.6)
    crystal(o, 12, 10, 8, 2.2, CB, 0.3, glow=True)
    crystal(o, 17, 10, 5, 1.6, CV, 0.8)
    o.outline(OUT)
    return o.img()

def gnoll_statue():
    """STATUE: 수정에 갇혀 굳은 놀"""
    H = 34
    o = Obj(T, H)
    o.shadow(12, H - 2.5, 9, 2, 120)
    # 받침 결정
    base = poly([(3, H - 6), (21, H - 6), (20, H - 2), (4, H - 2)])
    o.paint(bevel(base, ROCK, 5))
    # 놀 윤곽 (돌빛)
    sil = ell(12, 10, 4.2, 4.6) | rect(8, 13, 16, 25) | poly([(9, 7), (8, 2), (11, 6)]) | poly([(15, 6), (16, 2), (13, 6)])
    sil |= poly([(12, 9), (19, 11), (12, 13)])
    o.paint(bevel(sil, ROCK, 5, grain=0.06, seed=4))
    o.px(14, 9, ROCK[1]); o.px(15, 9, ROCK[2])
    # 덮어씌운 수정 껍질 (반투명 느낌: 결정을 겹침)
    crystal(o, 6, H - 6, 20, 2.6, CV, 1.0)
    crystal(o, 18, H - 6, 16, 2.4, CB, -0.8)
    crystal(o, 12, H - 6, 8, 3.0, CV, 0)
    o.outline(OUT)
    return o.img()

def dwarf_statue():
    """STATUE_SP: 곡괭이를 든 드워프 광부 석상"""
    H = 34
    o = Obj(T, H)
    o.shadow(12, H - 2.5, 9, 2, 120)
    base = rect(4, H - 7, 19, H - 3)
    o.paint(bevel(base, ROCK, 6))
    body = ell(12, 10, 3.6, 3.6) | rect(8, 13, 16, 26) | poly([(8, 13), (6, 22), (9, 22)]) | poly([(16, 13), (18, 22), (15, 22)])
    o.paint(bevel(body, ROCK, 6, grain=0.05, seed=8))
    beard = poly([(9, 11), (15, 11), (14, 18), (12, 20), (10, 18)])
    o.paint(bevel(beard, ROCK, 7))
    hat = poly([(8, 9), (16, 9), (15, 6), (12, 4), (9, 6)])
    o.paint(bevel(hat, IRON, 5))
    o.px(12, 4, CB[6]); o.px(12, 5, CB[4])
    pick = line(18, 4, 18, 26)
    o.paint({p: WOOD[4] for p in pick})
    o.paint({p: IRON[6] for p in line(15, 5, 22, 3)})
    o.outline(OUT)
    return o.img()

def objects():
    use()
    fl = floor(0).img()
    return {'alchemy': (CO.cauldron(), fl), 'barricade': (CO.barricade(), fl),
            'high_grass': (thicket(0), fl), 'furrowed': (broken_thicket(0), fl),
            'high_grass_alt': (thicket(1), fl), 'furrowed_alt': (broken_thicket(1), fl),
            'statue': (gnoll_statue(), fl), 'statue_sp': (dwarf_statue(), fl),
            'region_deco': (pillar(), fl), 'region_deco_alt': (cart(), fl)}

class Bundle:
    pass

def bundle():
    use()
    B = Bundle()
    B.floor_tiles = floor_tiles; B.carpet_edges = lambda: None; B.WATER_EDGE = WATER_EDGE
    B.face = face
    B.internal = lambda b, w: (use(), internal(b, w).img())[1]
    B.overhang = lambda b, w: (use(), overhang(b, w).img())[1]
    B.WOODEN_TOPS = True
    B.doors = lambda: (use(), {k: mine_door(k).img() for k in ('closed', 'open', 'locked', 'crystal')})[1]
    B.side_door = lambda: (use(), CW.side_door(dark=True))[1]
    B.threshold = lambda: (use(), CW.threshold(floor, ROCK))[1]
    B.exits = lambda: (use(), exit_faces())[1]
    B.objects = objects
    return B
