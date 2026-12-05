# 흡혈귀의 성 24x24 타일 재질 (원작 16칸보다 1.5배 촘촘하게, 원작처럼 또렷한 줄눈·윤곽 + 단계 명암)
import random, math
from hd import *

def rgb(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

def ramp(*hs):
    return [rgb(h) for h in hs]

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
MARBLE = ramp('100e14', '1e1b24', '2e2a35', '403b49', '545060', '6a6577', '817c8e', '9994a6', 'b3aebe', 'cdc9d6')
BLACK = (0, 0, 0, 255)
CLEAR = (0, 0, 0, 0)
LEAD = (22, 17, 26, 255)
OUT = (12, 10, 16, 255)

MAT = {}

def set_mat(**kw):
    MAT.clear()
    MAT.update(stone=STONE, floor=FLOOR, floorw=FLOORW, wood=WOOD, wooden_tops=True)
    MAT.update(kw)

def tone(R, c, d):
    if c in R:
        return R[clamp(R.index(c) + d, R)]
    return c

def darken(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3] if len(c) > 3 else 255)

def mix(c, t, k):
    return (int(c[0] * (1 - k) + t[0] * k), int(c[1] * (1 - k) + t[1] * k), int(c[2] * (1 - k) + t[2] * k), 255)

# ───────────────────────── 벽돌 바닥 ─────────────────────────

def herring():
    """헤링본 12x6 벽돌, 24칸마다 되풀이. (x0, y0, w, h, 칸을 넘는지)"""
    L = []
    for k in range(4):
        L.append((6 * k, 6 * k, 12, 6))
        L.append((6 * k, 6 * k + 6, 6, 12))
    return [(x, y, w, h, x + w > T or y + h > T) for (x, y, w, h) in L]

def brick(cv, x0, y0, w, h, R, t, pit=None, crack=None, chip=None):
    """벽돌 하나 (줄눈 제외 w x h): 위·왼쪽 한 줄 밝게, 아래·오른쪽 한 줄 어둡게, 귀퉁이는 둥글게"""
    for dy in range(h):
        for dx in range(w):
            v = t
            if dy == 0: v += 1
            elif dx == 0: v += 1 if dy < h - 1 else 0
            if dy == h - 1: v -= 1
            elif dx == w - 1: v -= 1
            if (dx in (0, w - 1)) and (dy in (0, h - 1)):
                v = t - 1
            cv.put((x0 + dx) % T, (y0 + dy) % T, R[clamp(v, R)])
    if pit:
        px_, py_ = pit
        cv.put((x0 + px_) % T, (y0 + py_) % T, R[clamp(t - 1, R)])
        cv.put((x0 + px_ + 1) % T, (y0 + py_) % T, R[clamp(t - 1, R)])
    if crack:
        (cx, cy), n = crack
        for i in range(n):
            X, Y = (x0 + cx + (i % 2)) % T, (y0 + cy + i) % T
            cv.put(X, Y, R[clamp(t - 2, R)])
    if chip:
        cx, cy = chip
        cv.put((x0 + cx) % T, (y0 + cy) % T, R[1])

def brick_floor(variant=0, layout=None, details=None, R=None, warm='mat', seed=0):
    R = R or MAT['floor']
    W = MAT['floorw'] if warm == 'mat' else warm
    layout = layout or herring
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, R[1])
    rv = random.Random(seed * 31 + variant * 7 + 3)
    for i, (x0, y0, w, h, cross) in enumerate(layout()):
        t = (3, 4)[i % 2] if cross else rv.choice((3, 4, 4, 4, 5))
        RR = W if h2(seed + 9, i, 0 if cross else variant) < 0.25 else R
        d = (details or {}).get(i, {})
        pit = None
        if not cross and h2(seed + 4, i, variant) < 0.25:
            pit = (2 + (i * 3) % max(1, w - 4), 2 if h > 3 else 1)
        brick(cv, x0, y0, w - 1, h - 1, RR, t + d.get('base', 0), pit=pit, crack=d.get('crack'), chip=d.get('chip'))
    return cv

def floor(v=0):
    det = {0: {}, 1: {3: dict(crack=((2, 2), 3)), 6: dict(chip=(4, 0))},
           2: {1: dict(base=-1, crack=((1, 3), 4)), 4: dict(chip=(0, 4)), 5: dict(base=-1)}}[v]
    return brick_floor(v, details=det)

def mortar_set(layout=None):
    layout = layout or herring
    cells = set()
    for (x0, y0, w, h, c) in layout():
        for dy in range(h - 1):
            for dx in range(w - 1):
                cells.add(((x0 + dx) % T, (y0 + dy) % T))
    return {(x, y) for y in range(T) for x in range(T) if (x, y) not in cells}

# ───────────────────────── 진홍 카펫 ─────────────────────────

MEDAL = ["..3..", ".353.", "35R53", ".353.", "..3.."]
FLEUR = [".6.", "656", ".6."]

def carpet_field(worn=False):
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            a, b = (x - y) % T, (x + y) % T
            if a == 0 or b == 0:
                c = GOLD[3]
            elif a in (1, T - 1) or b in (1, T - 1):
                c = CRIM[1]
            elif a in (3, T - 3) or b in (3, T - 3):
                c = CRIM[2]
            else:
                d = min(min(a, T - a), min(b, T - b))
                c = CRIM[4] if d >= 6 else CRIM[3]
            cv.put(x, y, c)
    def stamp(rows, cx, cy, pal):
        h = len(rows) // 2
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch != '.':
                    cv.put((cx + dx - h) % T, (cy + dy - h) % T, pal[ch])
    gp = {'3': GOLD[2], '5': GOLD[4], 'R': CRIM[7]}
    stamp(MEDAL, 0, 0, gp); stamp(MEDAL, 12, 12, gp)
    fp = {'6': CRIM[6], '5': CRIM[5]}
    stamp(FLEUR, 12, 0, fp); stamp(FLEUR, 0, 12, fp)
    if worn:
        for (x, y) in ell(17, 7, 3.4, 2.4):
            c = cv.get(x, y)
            if c in (CRIM[3], CRIM[4]):
                cv.put(x, y, CRIM[2] if h2(3, x, y) < 0.5 else CRIM[3])
        for (x, y) in ((5, 19), (6, 19), (7, 20), (5, 20)):
            cv.put(x, y, CRIM[2])
    return cv

def carpet(worn=False, bits=0):
    """bits: 1 위, 2 오른쪽, 4 아래, 8 왼쪽이 카펫 밖"""
    cv = carpet_field(worn)
    if not bits:
        return cv
    fl = floor(0)
    up, rt, dn, lf = bits & 1, bits & 2, bits & 4, bits & 8
    E = T - 1
    for y in range(T):
        for x in range(T):
            best = None
            for (on, d, s) in ((up, y, 'u'), (dn, E - y, 'd'), (lf, x, 'l'), (rt, E - x, 'r')):
                if on and (best is None or d < best[0]):
                    best = (d, s)
            if best is None or best[0] > 5:
                continue
            d, s = best
            lit = s in ('u', 'l')
            if d == 0:
                c = fl.get(x, y)
                if not lit: c = darken(c, 0.55)
            elif d == 1: c = CRIM[2] if lit else CRIM[1]
            elif d == 2: c = GOLD[4] if lit else GOLD[2]
            elif d == 3: c = CRIM[2]
            elif d == 4: c = GOLD[3] if lit else GOLD[2]
            else: c = CRIM[1]
            cv.put(x, y, c)
    for k in range(4):
        c = 6 * k + 3
        if up and not (lf and c < 6) and not (rt and c > 18): cv.put(c, 3, GOLD[5])
        if dn and not (lf and c < 6) and not (rt and c > 18): cv.put(c, E - 3, GOLD[4])
        if lf and not (up and c < 6) and not (dn and c > 18): cv.put(3, c, GOLD[5])
        if rt and not (up and c < 6) and not (dn and c > 18): cv.put(E - 3, c, GOLD[4])
    def corner(cx, cy):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cv.put(cx + dx, cy + dy, GOLD[4] if (dx < 0 or dy < 0) else GOLD[2])
        cv.put(cx, cy, CRIM[6])
    if up and lf: corner(3, 3)
    if up and rt: corner(E - 3, 3)
    if dn and lf: corner(3, E - 3)
    if dn and rt: corner(E - 3, E - 3)
    return cv

# ───────────────────────── 벽 윗면 테두리 (폭 6) ─────────────────────────
NEAR = [4, 7, 7, 8, 9, 3]     # 벽면 칸 0~5행: 0 안쪽 → 4 앞 모서리 → 5 턱 밑 그늘
FAR = [8, 7, 7, 6, 5, 2]      # 겹침 칸 12~17행
VL = [8, 7, 7, 6, 5, 2]       # 왼쪽 띠 0~5열
VR = [2, 5, 6, 7, 7, 7]       # 오른쪽 띠 18~23열
BW = 6
H0 = T // 2                   # 겹침 칸에서 띠가 시작하는 행 (12)
VX = T - BW                   # 오른쪽 띠 시작 열 (18)

def band_px(kind, x, y, wood=False):
    R = MAT['stone']
    if kind == 'near': i = y; t = NEAR[i]; joint = x % 12 == 11 and 0 < i < 4
    elif kind == 'far': i = y - H0; t = FAR[i]; joint = x % 12 == 11 and 0 < i < 5
    elif kind == 'vl': i = x; t = VL[i]; joint = y % 12 == 11 and 0 < i < 5
    else: i = x - VX; t = VR[i]; joint = y % 12 == 11 and 0 < i < 5
    if wood:
        W = MAT['wood']
        t = {9: 7, 8: 6, 7: 5, 6: 5, 5: 4, 4: 3, 3: 2, 2: 1}.get(t, t)
        if joint: return W[1]
        g = h2(77, x, y // 3) if kind in ('vl', 'vr') else h2(77, x // 3, y)
        return W[clamp(t - (1 if g < 0.15 else 0), W)]
    if joint: return R[3]
    if kind in ('near', 'far') and x % 12 == 0 and 0 < i < 4: t += 1
    if kind in ('vl', 'vr') and y % 12 == 0 and 0 < i < 5: t += 1
    return R[clamp(t, R)]

def near_band(cv, open_l=False, open_r=False, wood=False):
    for y in range(BW):
        for x in range(T):
            cv.put(x, y, band_px('near', x, y, wood))
    R = MAT['wood'] if wood else MAT['stone']
    if open_l:
        for y in range(5):
            for x in range(BW):
                if x / 5.0 + y / 4.0 < 1.0:
                    cv.put(x, y, band_px('vl', x, y, wood))
        cv.put(0, 5, R[4])
    if open_r:
        for y in range(5):
            for x in range(VX, T):
                if (5 - (x - VX)) / 5.0 + y / 4.0 < 1.0:
                    cv.put(x, y, band_px('vr', x, y, wood))
        cv.put(T - 1, 5, R[1])

def far_band(cv, open_l=False, open_r=False, wood=False):
    for y in range(H0, H0 + BW):
        for x in range(T):
            cv.put(x, y, band_px('far', x, y, wood))
    if open_r:
        for y in range(H0, H0 + BW):
            for x in range(VX, T):
                if (x - VX) + (y - H0) > 5:
                    cv.put(x, y, band_px('vr', x, y, wood))
        for y in range(H0 + BW, T):
            for x in range(VX, T):
                cv.put(x, y, band_px('vr', x, y, wood))
    if open_l:
        for y in range(H0, H0 + BW):
            for x in range(BW):
                if x < y - H0:
                    cv.put(x, y, band_px('vl', x, y, wood))
        for y in range(H0 + BW, T):
            for x in range(BW):
                cv.put(x, y, band_px('vl', x, y, wood))

def v_band(cv, side, cut=None, wood=False):
    xs = range(BW) if side == 'l' else range(VX, T)
    for y in range(T):
        for x in xs:
            if cut is not None and y > cut:
                continue
            if cut is not None and y >= H0:
                v = y - H0
                if side == 'r':
                    k = 'vr' if (x - VX) + v < 5 else 'far'
                else:
                    k = 'vl' if x > v else 'far'
                cv.put(x, y, band_px(k, x, y, wood))
            else:
                cv.put(x, y, band_px('vl' if side == 'l' else 'vr', x, y, wood))

def internal(bits, wood=False):
    wood = wood and MAT.get('wooden_tops', True)
    cv = Canvas()
    for y in range(T):
        for x in range(T):
            cv.put(x, y, BLACK)
    if bits & 1 or bits & 2:
        v_band(cv, 'r', None if bits & 2 else H0 + BW - 1, wood)
    if bits & 8 or bits & 4:
        v_band(cv, 'l', None if bits & 4 else H0 + BW - 1, wood)
    return cv

def overhang(bits, wood=False):
    wood = wood and MAT.get('wooden_tops', True)
    cv = Canvas()
    far_band(cv, open_l=bool(bits & 2), open_r=bool(bits & 1), wood=wood)
    for y in range(H0 + BW, T):
        for x in range(T):
            if cv.get(x, y) is None:
                cv.put(x, y, BLACK)
    if MAT.get('moss'):
        moss_top(cv, H0)
    return cv

def moss_top(cv, y0=0):
    for x in range(T):
        n = math.sin(x * 0.9) + math.sin(x * 0.37 + 1.3)
        if n > 1.0:
            cv.put(x, y0 + 1, LEAF[4] if x % 2 else LEAF[3])
            if n > 1.4: cv.put(x, y0, LEAF[5]); cv.put(x, y0 + 2, LEAF[3])

# ───────────────────────── 벽면: 처마 띠 + 마름돌 두 단 + 굽돌 ─────────────────────────

COURSES = [(9, 15, (4, 16), 2), (16, 21, (10, 22), 1)]   # (위 행, 줄눈 행, 이음매, 윗면 빛 줄 수)

def ashlar(cv, alt=False, R=None):
    R = R or MAT['stone']
    for x in range(T):
        cv.put(x, 6, R[1])
        k = x % 3
        cv.put(x, 7, R[6] if k == 0 else (R[5] if k == 1 else R[2]))
        cv.put(x, 8, R[2] if k < 2 else R[1])
    tones = [[6, 5], [5, 6]]
    for ci, (y0, y1, joints, top) in enumerate(COURSES):
        for y in range(y0, y1 + 1):
            for x in range(T):
                cv.put(x, y, R[2])
        js = sorted(joints)
        for b in range(len(js)):
            a = js[b] + 1
            e = js[(b + 1) % len(js)] + (T if b == len(js) - 1 else 0)
            w = e - a; h = y1 - y0
            t = tones[ci][b] - (1 if alt and (ci, b) == (1, 0) else 0)
            for dy in range(h):
                for dx in range(w):
                    v = t
                    if dy < top: v += 2 - dy if top == 2 else 1
                    elif dx == 0: v += 1
                    if dy == h - 1: v -= 1
                    elif dx == w - 1: v -= 1
                    cv.put((a + dx) % T, y0 + dy, R[clamp(v, R)])
            if alt and (ci, b) == (0, 1):
                for i in range(4):
                    cv.put((a + 4 + (i % 2)) % T, y0 + 1 + i, R[clamp(t - 2, R)])
            if alt and (ci, b) == (1, 0):
                cv.put((a + w - 1) % T, y0, R[2]); cv.put((a + w - 2) % T, y0, R[2]); cv.put((a + w - 1) % T, y0 + 1, R[2])
    for x in range(T):
        j = x % 12 == 6
        cv.put(x, 21, R[6] if not j else R[3])
        cv.put(x, 22, R[4] if not j else R[2])
        cv.put(x, 23, R[1])
        cv.put(x, 9, tone(R, cv.get(x, 9), -2))
        cv.put(x, 10, tone(R, cv.get(x, 10), -1))

def face_ends(cv, open_l, open_r, R=None):
    R = R or MAT['stone']
    for y in range(6, T - 1):
        if open_l:
            c = cv.get(0, y)
            if c != R[2]: cv.put(0, y, tone(R, c, 2))
        if open_r:
            c = cv.get(T - 1, y)
            cv.put(T - 1, y, tone(R, c, -2) if c != R[2] else R[1])

def wall_face(alt=False, open_l=False, open_r=False):
    cv = Canvas()
    near_band(cv, open_l, open_r)
    ashlar(cv, alt)
    face_ends(cv, open_l, open_r)
    return cv

set_mat()
