# 흡혈귀의 성 32x32 타일: 재질 (헤링본 벽돌 바닥 · 테두리 있는 진홍 카펫 · 마름돌 벽 · 갓돌)
import random
from hd import *

def rgb(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

def ramp(*hs):
    return [rgb(h) for h in hs]

# ── 재질 램프 (어둠 → 밝음) ──
FLOOR = ramp('161216', '1f191e', '2a2128', '352a32', '40343c', '4c3e47', '5a4953', '69565f')
FLOORW = ramp('181216', '211a1d', '2c2126', '372a30', '43343a', '503e44', '5e4950', '6d565c')
STONE = ramp('0d0c11', '19171f', '26232e', '35313f', '464152', '585266', '6c657c', '827b93', '9a93ab', 'b4adc4')
CRIM = ramp('1f060b', '330a12', '4a0e1a', '631424', '7e1c2e', '9a283a', 'b83a48', 'd65e60')
GOLD = ramp('3a2812', '5c4119', '806024', 'a5833a', 'c8a656', 'e6cd86', 'f7ebc0')
WOOD = ramp('140c08', '20130d', '2e1c13', '3e271a', '503423', '64432e', '7a553b', '916a4b')
IRON = ramp('0b0b10', '17181f', '24252e', '343641', '474a57', '5e6271', '7a7f90', '9aa0b2', 'c2c8d8')
LEAF = ramp('0b140e', '122017', '1a2d20', '243d2a', '2f4f35', '3f6443', '527a52', '6a9364')
BONE = ramp('2e2a22', '4a4436', '6a6250', '8c846d', 'ada58c', 'cbc4aa', 'e4ded0')
ASH = ramp('1c1a1e', '2a272c', '3a363c', '4c474e', '625c63')
FIRE = ramp('5a1a10', '9a3418', 'd8681e', 'f6b24a', 'fff0b0')
BLOOD = ramp('1a0306', '2e050b', '4a0a12', '6a121c', '8e2230', 'b8404a')
GLASSR = ramp('2c0710', '5a0f1f', '8e1d33', 'c8384c', 'ef7a7a')
GLASSV = ramp('15122e', '2a2459', '453c8f', '6f66c4', 'a39cf0')
GLASSB = ramp('0d1a2e', '17345c', '24588f', '4a8ac4', '8cc4f0')
CRYS = ramp('0f3038', '1a4f5a', '2c7a80', '4fa8a6', '88d6cc', 'c8f6ee')
BLACK = (0, 0, 0, 255)
CLEAR = (0, 0, 0, 0)

MAT = {}

def set_mat(**kw):
    MAT.clear()
    MAT.update(stone=STONE, floor=FLOOR, floorw=FLOORW, wood=WOOD)
    MAT.update(kw)

def tone(R, c, d):
    """램프 안의 색 c를 d칸 밝게/어둡게 (램프 밖 색이면 그대로)"""
    if c in R:
        return R[clamp(R.index(c) + d, R)]
    return c

def darken(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3] if len(c) > 3 else 255)

# ───────────────────────── 바닥: 헤링본 벽돌 (16x8, 32칸마다 되풀이 → 칸 이음매가 안 보임) ─────────────────────────

FNOISE = mix_noise(11)

def herring():
    """(x0, y0, w, h, 칸을 넘는지)"""
    L = []
    for k in range(4):
        L.append((8 * k, 8 * k, 16, 8))
        L.append((8 * k, 8 * k + 8, 8, 16))
    return [(x, y, w, h, x + w > 32 or y + h > 32) for (x, y, w, h) in L]

def brick_floor(R=None, variant=0, seed=0, warm='mat', details=None, layout=None):
    R = R or MAT['floor']
    if warm == 'mat': warm = MAT['floorw']
    layout = layout or herring
    """벽돌마다 밝기·모서리 빛·그늘. 칸을 넘는 벽돌은 어느 대체 칸이든 같은 밝기라 이어짐"""
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, R[1] if h2(seed, x, y) < 0.85 else R[0])
    rv = random.Random(seed * 101 + variant * 7)
    for i, (x0, y0, w, h, cross) in enumerate(layout()):
        if cross:
            base = (3, 4)[i % 2]
        else:
            base = rv.choice((3, 3, 4, 4, 4, 5))
        RR = warm if (warm is not None and h2(seed + 9, i, 0 if cross else variant) < 0.25) else R
        d = (details or {}).get(i, {})
        block(cv, x0, y0, w - 1, h - 1, RR, base + d.get('base', 0), noise=FNOISE,
              seed=seed * 50 + i * 3 + (0 if cross else variant), period=T, top=1, left=1, bottom=1, right=1,
              grain=0.03, chips=d.get('chips', ()), crack=d.get('crack'))
        for (cx, cy) in ((x0, y0), (x0 + w - 2, y0), (x0, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
            c = cv.get(cx % T, cy % T)
            if c in RR:
                cv.put(cx % T, cy % T, RR[clamp(RR.index(c) - 1, RR)])
    return cv

def floor(v=0):
    det = {0: {}, 1: {3: dict(crack=(12, 18)), 6: dict(chips=((0, 0, 'tr'),))},
           2: {1: dict(base=-1, crack=(3, 11)), 4: dict(chips=((0, 0, 'bl'),)), 5: dict(base=-1)}}[v]
    return brick_floor(variant=v, details=det)

def brick_at(x, y):
    """(x, y)가 속한 헤링본 벽돌 번호, 줄눈이면 None"""
    for i, (x0, y0, w, h, cross) in enumerate(herring()):
        dx, dy = (x - x0) % T, (y - y0) % T
        if dx < w - 1 and dy < h - 1:
            return i
    return None

# ───────────────────────── 진홍 카펫: 금실 마름모 + 메달리온, 가장자리 테두리 ─────────────────────────

MEDAL = [
    "...3...",
    "..353..",
    ".35r53.",
    "35rRr53",
    ".35r53.",
    "..353..",
    "...3...",
]
FLEUR = [
    "..6..",
    ".656.",
    "65356",
    ".656.",
    "..6..",
]

def carpet_field(worn=False):
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            a, b = (x - y) % 32, (x + y) % 32
            if a == 0 or b == 0:
                c = GOLD[3]
            elif a in (1, 31) or b in (1, 31):
                c = CRIM[1]
            elif a in (4, 28) or b in (4, 28):
                c = CRIM[2]
            else:
                d = min(min(a, 32 - a), min(b, 32 - b))
                c = CRIM[4] if d >= 9 else CRIM[3]
            cv.put(x, y, c)
    def stamp(rows, cx, cy, pal):
        n = len(rows); h = n // 2
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch != '.':
                    cv.put((cx + dx - h) % T, (cy + dy - h) % T, pal[ch])
    gp = {'3': GOLD[2], '5': GOLD[4], 'r': CRIM[5], 'R': CRIM[7]}
    stamp(MEDAL, 0, 0, gp); stamp(MEDAL, 16, 16, gp)
    fp = {'6': CRIM[6], '5': CRIM[5], '3': GOLD[4]}
    stamp(FLEUR, 16, 0, fp); stamp(FLEUR, 0, 16, fp)
    if worn:
        for (x, y) in ell(23, 9, 4.6, 3.2):
            c = cv.get(x, y)
            if c in (CRIM[3], CRIM[4]):
                cv.put(x, y, CRIM[2] if h2(3, x, y) < 0.55 else CRIM[3])
        for (x, y) in ((7, 25), (8, 25), (9, 26), (10, 26), (6, 26), (8, 27)):
            cv.put(x, y, CRIM[2])
    return cv

def carpet(worn=False, bits=0):
    """bits: 1 위, 2 오른쪽, 4 아래, 8 왼쪽이 카펫 밖. 바깥 1줄은 바닥이 보이고 아래·오른쪽엔 카펫 그늘"""
    cv = carpet_field(worn)
    if not bits:
        return cv
    fl = floor(0)
    up, rt, dn, lf = bits & 1, bits & 2, bits & 4, bits & 8
    def side_of(x, y):
        best = None
        for (on, d, s) in ((up, y, 'u'), (dn, 31 - y, 'd'), (lf, x, 'l'), (rt, 31 - x, 'r')):
            if on and (best is None or d < best[0]):
                best = (d, s)
        return best
    for y in range(T):
        for x in range(T):
            b = side_of(x, y)
            if b is None or b[0] > 7:
                continue
            d, s = b
            if d == 0:
                c = fl.get(x, y)
                if s in ('d', 'r'):
                    c = darken(c, 0.55)
                cv.put(x, y, c)
                continue
            lit = s in ('u', 'l')
            if d == 1:
                c = CRIM[2] if lit else CRIM[1]
            elif d == 2:
                c = GOLD[4] if lit else GOLD[2]
            elif d in (3, 4, 5):
                c = CRIM[2]
            elif d == 6:
                c = GOLD[3] if lit else GOLD[2]
            else:
                c = CRIM[1]
            cv.put(x, y, c)
    def motif(cx, cy):
        cv.put(cx, cy, GOLD[5])
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cv.put(cx + dx, cy + dy, GOLD[3])
    for k in range(4):
        c = 8 * k + 4
        if up and not (lf and c < 8) and not (rt and c > 24): motif(c, 4)
        if dn and not (lf and c < 8) and not (rt and c > 24): motif(c, 27)
        if lf and not (up and c < 8) and not (dn and c > 24): motif(4, c)
        if rt and not (up and c < 8) and not (dn and c > 24): motif(27, c)
    def corner(cx, cy):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                edge = max(abs(dx), abs(dy)) == 2
                cv.put(cx + dx, cy + dy, GOLD[4] if edge and (dx < 0 or dy < 0) else (GOLD[2] if edge else CRIM[2]))
        cv.put(cx, cy, CRIM[6]); cv.put(cx - 1, cy - 1, CRIM[5])
    if up and lf: corner(4, 4)
    if up and rt: corner(27, 4)
    if dn and lf: corner(4, 27)
    if dn and rt: corner(27, 27)
    return cv

# ───────────────────────── 벽 윗면 테두리(갓돌) ─────────────────────────
# 띠 폭 8. 단면 밝기 (STONE 램프 번호)
NEAR = [4, 6, 7, 7, 7, 8, 9, 3]   # 벽면 칸 0~7행: 0 안쪽(검은 윗면) → 6 앞 모서리 → 7 턱 밑 그늘
FAR = [8, 7, 7, 7, 6, 6, 5, 2]    # 겹침 칸 16~23행: 0 먼 바깥 모서리 → 7 안쪽
VL = [8, 7, 7, 7, 6, 6, 5, 2]     # 왼쪽 띠 0~7열: 0 바깥 → 7 안쪽
VR = [2, 5, 6, 6, 7, 7, 7, 7]     # 오른쪽 띠 24~31열: 0 안쪽 → 7 바깥

SNOISE = mix_noise(31)

def cap_tone(t, x, y, R=STONE, joint=None, wood=False):
    if wood:
        g = h2(77, x, y // 3) if joint == 'v' else h2(77, x // 3, y)
        if g < 0.18: t -= 1
        return R[clamp(t, R)]
    n = SNOISE[y % 32][x % 32]
    if n > 0.62: t += 1
    elif n < -0.7: t -= 1
    return R[clamp(t, R)]

def band_px(kind, x, y, R=None, wood=False):
    """kind: near/far/vl/vr. x, y는 칸 안 좌표"""
    R = R or MAT['stone']
    WOOD = MAT['wood']
    if kind == 'near':
        i = y; t = NEAR[i]; joint = x % 16 == 15 and 0 < i < 7
    elif kind == 'far':
        i = y - 16; t = FAR[i]; joint = x % 16 == 15 and 0 < i < 7
    elif kind == 'vl':
        i = x; t = VL[i]; joint = y % 16 == 15 and 0 < i < 7
    else:
        i = x - 24; t = VR[i]; joint = y % 16 == 15 and 0 < i < 7
    if wood:
        t = {9: 7, 8: 6, 7: 5, 6: 5, 5: 4, 4: 3, 3: 2, 2: 1}.get(t, t)
        if joint: return WOOD[1]
        return cap_tone(t, x, y, WOOD, 'v' if kind in ('vl', 'vr') else 'h', True)
    if joint:
        return R[3]
    if kind in ('near', 'far') and x % 16 == 0 and 0 < i < 6: t += 1
    if kind in ('vl', 'vr') and y % 16 == 0 and 0 < i < 7: t += 1
    return cap_tone(t, x, y, R)

def near_band(cv, open_l=False, open_r=False, wood=False):
    for y in range(8):
        for x in range(T):
            cv.put(x, y, band_px('near', x, y, wood=wood))
    if open_l:
        for y in range(7):
            for x in range(8):
                if x / 7.0 + y / 6.0 < 1.0:
                    cv.put(x, y, band_px('vl', x, y, wood=wood))
        cv.put(0, 7, (MAT['wood'] if wood else MAT['stone'])[4])
    if open_r:
        for y in range(7):
            for x in range(24, 32):
                u = x - 24
                if (7 - u) / 7.0 + y / 6.0 < 1.0:
                    cv.put(x, y, band_px('vr', x, y, wood=wood))
        cv.put(31, 7, (MAT['wood'] if wood else MAT['stone'])[1])

def far_band(cv, open_l=False, open_r=False, wood=False):
    for y in range(16, 24):
        for x in range(T):
            cv.put(x, y, band_px('far', x, y, wood=wood))
    if open_r:
        for y in range(16, 24):
            for x in range(24, 32):
                u, v = x - 24, y - 16
                if u + v > 7:
                    cv.put(x, y, band_px('vr', x, y, wood=wood))
        for y in range(24, 32):
            for x in range(24, 32):
                cv.put(x, y, band_px('vr', x, y, wood=wood))
    if open_l:
        for y in range(16, 24):
            for x in range(8):
                if x < y - 16:
                    cv.put(x, y, band_px('vl', x, y, wood=wood))
        for y in range(24, 32):
            for x in range(8):
                cv.put(x, y, band_px('vl', x, y, wood=wood))

def v_band(cv, side, cut=None, wood=False):
    """세로 띠. cut이 있으면 그 행에서 이웃 칸의 먼 띠로 꺾여 들어감 (안쪽 모서리)"""
    xs = range(8) if side == 'l' else range(24, 32)
    for y in range(T):
        for x in xs:
            if cut is not None and y > cut:
                continue
            if cut is not None and y >= 16:
                v = y - 16
                if side == 'r':
                    k = 'vr' if (x - 24) + v < 7 else 'far'
                else:
                    k = 'vl' if x > v else 'far'
                cv.put(x, y, band_px(k, x, y, wood=wood))
            else:
                cv.put(x, y, band_px('vl' if side == 'l' else 'vr', x, y, wood=wood))

def internal(bits, wood=False):
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    wood = wood and MAT.get('wooden_tops', True)
    if bits & 1 or bits & 2:
        v_band(cv, 'r', None if bits & 2 else 23, wood)
    if bits & 8 or bits & 4:
        v_band(cv, 'l', None if bits & 4 else 23, wood)
    return cv

def overhang(bits, wood=False):
    cv = Canvas()
    wood = wood and MAT.get('wooden_tops', True)
    far_band(cv, open_l=bool(bits & 2), open_r=bool(bits & 1), wood=wood)
    for y in range(24, 32):
        for x in range(T):
            if cv.get(x, y) is None:
                cv.put(x, y, BLACK)
    return cv

# ───────────────────────── 벽면: 큰 마름돌 두 단 ─────────────────────────

COURSES = [(8, 19, (3, 21)), (20, 31, (12, 30))]   # (위 행, 아래 행(줄눈/바닥), 이음매 x)

def chisel(cv, x0, y0, w, h, seed, R=STONE):
    """돌결: 낮은 대비의 작은 얼룩 두어 개 (어두운 2칸 + 그 위 밝은 1칸)"""
    r = random.Random(seed)
    for _ in range(r.randint(1, 2)):
        x = x0 + r.randint(3, max(3, w - 5)); y = y0 + r.randint(3, max(3, h - 4))
        for (dx, dy, d) in ((0, 0, -1), (1, 0, -1), (0, -1, 1)):
            X, Y = (x + dx) % T, y + dy
            c = cv.get(X, Y)
            if c in R and y0 + 2 <= Y < y0 + h - 1:
                cv.put(X, Y, R[clamp(R.index(c) + d, R)])

def ashlar(cv, alt=False, R=STONE, tones=None, seed=0):
    tones = tones or [[5, 4], [4, 5]]
    for ci, (y0, y1, joints) in enumerate(COURSES):
        for y in range(y0, y1 + 1):
            for x in range(T):
                cv.put(x, y, R[2])
        js = sorted(joints)
        for b in range(len(js)):
            a = js[b] + 1
            e = js[(b + 1) % len(js)] + (T if b == len(js) - 1 else 0)
            w = e - a
            t = tones[ci][b]
            chips, crack = (), None
            if alt and (ci, b) == (0, 1): crack = ((a + 5) % T, y0 + 2)
            if alt and (ci, b) == (1, 0): chips = ((0, 0, 'tr'),); t -= 1
            if alt and (ci, b) == (1, 1): chips = ((0, 0, 'bl'),)
            block(cv, a, y0, w, y1 - y0, R, t, noise=SNOISE, seed=seed + ci * 7 + b + (40 if alt else 0), period=T,
                  top=2, left=1, bottom=1, right=1, grain=0.04, chips=chips, crack=crack)
            chisel(cv, a, y0, w, y1 - y0, seed + ci * 13 + b * 5 + (3 if alt else 0), R)
    for x in range(T):
        for (y, d) in ((8, -3), (9, -2), (10, -1)):
            cv.put(x, y, tone(R, cv.get(x, y), d))
        cv.put(x, 31, R[1])
        # 바닥 가까이는 때가 타서 어둡게
        for y in (28, 29, 30):
            if h2(91, x, y) < (0.35 if y == 28 else 0.8):
                cv.put(x, y, tone(R, cv.get(x, y), -1))

def face_ends(cv, open_l, open_r, R=None):
    R = R or MAT['stone']
    """벽이 끝나는 쪽 모서리: 왼쪽은 빛, 오른쪽은 그늘"""
    for y in range(8, 31):
        if open_l:
            c = cv.get(0, y)
            if c != R[2]: cv.put(0, y, tone(R, c, 2))
            c = cv.get(1, y)
            if c != R[2]: cv.put(1, y, tone(R, c, 1))
        if open_r:
            c = cv.get(31, y)
            cv.put(31, y, tone(R, c, -2) if c != R[2] else R[1])
            c = cv.get(30, y)
            if c != R[2]: cv.put(30, y, tone(R, c, -1))

def wall_face(alt=False, open_l=False, open_r=False):
    cv = Canvas()
    near_band(cv, open_l, open_r)
    ashlar2(cv, alt)
    face_ends(cv, open_l, open_r)
    return cv


def mottle(cv, x0, y0, w, h, R, seed, period=T):
    """돌 얼룩: 2~4칸짜리 밝은/어두운 덩어리 몇 개 (낱점 잡음 대신)"""
    r = random.Random(seed)
    for _ in range(max(1, (w * h) // 40)):
        cx = x0 + r.randint(2, max(2, w - 3)); cy = y0 + r.randint(2, max(2, h - 3))
        d = r.choice((-1, -1, 1))
        shape = r.choice(([(0, 0), (1, 0)], [(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (0, 1)]))
        for (dx, dy) in shape:
            X, Y = (cx + dx) % period, cy + dy
            c = cv.get(X, Y)
            if c in R and y0 + 1 < Y < y0 + h - 1:
                cv.put(X, Y, R[clamp(R.index(c) + d, R)])

COURSES2 = [(11, 19, (5, 23)), (20, 28, (14, 30))]

def ashlar2(cv, alt=False, R=None, tones=None, seed=0):
    R = R or MAT['stone']
    tones = tones or [[6, 5], [5, 6]]
    # 처마 띠: 8 그늘, 9 이빨(2칸 밝게/2칸 어둡게), 10 그늘
    for x in range(T):
        cv.put(x, 8, R[1])
        k = x % 4
        cv.put(x, 9, R[6] if k == 0 else (R[5] if k == 1 else R[2]))
        cv.put(x, 10, R[2] if k < 2 else R[1])
    for ci, (y0, y1, joints) in enumerate(COURSES2):
        for y in range(y0, y1 + 1):
            for x in range(T):
                cv.put(x, y, R[2])
        js = sorted(joints)
        for b in range(len(js)):
            a = js[b] + 1
            e = js[(b + 1) % len(js)] + (T if b == len(js) - 1 else 0)
            w = e - a
            t = tones[ci][b]
            chips, crack = (), None
            if alt and (ci, b) == (0, 1): crack = ((a + 6) % T, y0 + 1)
            if alt and (ci, b) == (1, 0): chips = ((0, 0, 'tr'),); t -= 1
            if alt and (ci, b) == (1, 1): chips = ((0, 0, 'bl'),)
            block(cv, a, y0, w, y1 - y0, R, t, noise=SNOISE, seed=seed + ci * 7 + b + (40 if alt else 0), period=T,
                  top=2, left=1, bottom=1, right=1, grain=0.0, chips=chips, crack=crack)
            mottle(cv, a, y0, w, y1 - y0, R, seed + ci * 13 + b * 5 + (3 if alt else 0))
    # 굽돌: 29 밝은 윗모서리, 30 앞면, 31 바닥 그늘
    for x in range(T):
        j = x % 16 == 9
        cv.put(x, 29, R[6] if not j else R[3])
        cv.put(x, 30, R[4] if not j else R[2])
        cv.put(x, 31, R[1])
    # 처마 바로 밑 그늘
    for x in range(T):
        cv.put(x, 11, tone(R, cv.get(x, 11), -2))
        cv.put(x, 12, tone(R, cv.get(x, 12), -1))

set_mat()
