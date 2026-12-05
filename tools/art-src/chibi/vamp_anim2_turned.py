# 뱀파이어 64x64 동작 v2
#  - 머리카락·리본은 몸에서 떼어 낸 별도 층. 뿌리에서 끝으로 갈수록 크게, 물결이 끝으로 전해지듯 줄 단위로 밀어
#    (늘어나지 않고 도트가 또렷한 채로) 흔들림
#  - 이동할 때는 몸과 얼굴을 원통처럼 돌려 진행 방향을 바라보는 3/4 모습으로 걸음
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator
import make64
from extra import draw, sprite_at, sword, GLASS, GLASS_EMPTY, ZZ
from anim64 import scroll

F = 64
FEET = (32.0, 62.0)
SMOOTH = 3.0
BASE = np.array(Image.open('vamp64_base.png').convert('RGBA'))

def V(x, y): return np.array([x, y], float)

# ── 층 나누기 ──
def poly_mask(pts):
    m = np.zeros((F, F), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool) & (BASE[..., 3] > 0)

HAIR_L = poly_mask([(18, 17), (22, 17), (23, 30), (21, 33), (22, 38), (21, 42), (17, 45), (16, 49), (13, 52), (6, 52),
                    (5, 44), (8, 36), (9, 32), (14, 28), (15, 20)])
HAIR_R = poly_mask([(37, 19), (39, 19), (41, 29), (46, 30), (51, 31), (55, 35), (57, 40), (58, 45), (56, 50), (50, 51),
                    (45, 50), (42, 47), (41, 40), (40, 33), (37, 28)])
RIB = poly_mask([(40, 15), (46, 16), (48, 22), (47, 30), (42, 30), (40, 24)]) & ~HAIR_R
ROOT = {'L': (18, 52), 'R': (21, 51), 'rib': (16, 30)}     # 뿌리 y, 끝 y

def layer(mask):
    L = np.zeros_like(BASE); L[mask] = BASE[mask]; return L

LAYERS = {'L': layer(HAIR_L), 'R': layer(HAIR_R), 'rib': layer(RIB)}
BODY = BASE.copy()
under = HAIR_L | HAIR_R | RIB
# 몸 윤곽(머리·몸통·드레스) 안쪽의 머리카락은 몸 층에 그대로 남겨 두어 뒷머리처럼 깔고(살짝 어둡게),
# 윤곽 바깥으로 늘어진 머리카락만 떼어 냄 → 흔들려도 빈 자리가 생기지 않음
_bm = np.zeros((F, F), np.uint8)
cv2.ellipse(_bm, (30, 21), (12, 13), 0, 0, 360, 1, -1)
cv2.fillPoly(_bm, [np.array([(20, 30), (41, 30), (43, 48), (19, 48)], np.int32)], 1)
cv2.fillPoly(_bm, [np.array([(19, 47), (43, 47), (57, 63), (7, 63)], np.int32)], 1)
BODY_REGION = _bm.astype(bool)
_in = under & BODY_REGION
BODY[_in, :3] = (BODY[_in, :3].astype(float) * 0.82).astype(np.uint8)
BODY[under & ~BODY_REGION] = 0
# 눈은 휘거나 돌릴 때 뭉개지므로 몸 그림에서 지우고(주변 피부색으로 메움), 프레임마다 정해진 모양으로 직접 찍음
_eye = np.zeros((F, F), np.uint8)
for _y in range(24, 28):
    for _x in range(26, 36):
        _r, _g, _b = [int(v) for v in BODY[_y, _x, :3]]
        if (_r - max(_g, _b) > 40) or (0.3*_r + 0.59*_g + 0.11*_b < 105): _eye[_y, _x] = 255
_inp = cv2.inpaint(cv2.cvtColor(BODY[..., :3], cv2.COLOR_RGB2BGR), _eye, 2, cv2.INPAINT_TELEA)
BODY[_eye > 0, :3] = cv2.cvtColor(_inp, cv2.COLOR_BGR2RGB)[_eye > 0]

# ── 관절점 ──
REST = {
    'top': (30, 10), 'head': (30, 22), 'face': (30, 27), 'neck': (30, 32), 'rose': (41, 13),
    'shL': (25, 35), 'shR': (37, 35), 'elL': (22, 41), 'elR': (40, 41), 'haL': (22, 47), 'haR': (41, 47),
    'chest': (31, 40), 'hip': (31, 47),
    'kL': (29, 55), 'kR': (35, 55), 'fL': (29, 62), 'fR': (36, 62),
    'dL2': (13, 57), 'dL1': (20, 60), 'dR1': (44, 60), 'dR2': (52, 57),
}
HEAD = ('top', 'head', 'face', 'rose')
UPPER = HEAD + ('neck', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'chest')
SEC = {'dL2': ('hip', 0.26, 0.35), 'dL1': ('hip', 0.32, 0.2), 'dR1': ('hip', 0.32, 0.2), 'dR2': ('hip', 0.26, 0.35)}
ORDER = ['dL2', 'dL1', 'dR1', 'dR2']

# ── 몸 전체 변형 ──
def fwd(p, g):
    rot, sh, sq = g
    x, y = p[0] - FEET[0], (p[1] - FEET[1]) * sq
    a = math.radians(rot)
    return V(x*math.cos(a) - y*math.sin(a) + FEET[0] + sh[0], x*math.sin(a) + y*math.cos(a) + FEET[1] + sh[1])

def inv_grid(g):
    rot, sh, sq = g
    yy, xx = np.mgrid[0:F, 0:F]
    pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(float)
    p = pts - np.array(sh, float) - np.array(FEET)
    a = math.radians(rot); c, s = math.cos(-a), math.sin(-a)
    p = np.stack([p[:, 0]*c - p[:, 1]*s, p[:, 0]*s + p[:, 1]*c], 1)
    p[:, 1] /= sq
    return p + np.array(FEET)

def inv_pt(q, g):
    rot, sh, sq = g
    x, y = q[0] - sh[0] - FEET[0], q[1] - sh[1] - FEET[1]
    a = math.radians(-rot)
    x, y = x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a)
    return V(x + FEET[0], y/sq + FEET[1])

def remap(img, sp):
    mx = sp[:, 0].reshape(F, F).astype(np.float32); my = sp[:, 1].reshape(F, F).astype(np.float32)
    return cv2.remap(img, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def warp_body(img, rest, off, g):
    names = list(rest)
    P = np.array([rest[n] for n in names], float)
    Q = P.copy()
    for i, n in enumerate(names):
        if n in off: Q[i] = Q[i] + off[n]
    lo, hi = -24, F + 24
    border = [(x, y) for x in np.linspace(lo, hi, 6) for y in (lo, hi)] + [(x, y) for x in (lo, hi) for y in np.linspace(lo, hi, 6)[1:-1]]
    src = np.vstack([P, border]); dst = np.vstack([Q, border])
    rbf = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=SMOOTH)
    p = inv_grid(g)
    return remap(img, p + rbf(p))

# ── 머리카락 흔들림 ──
def sway(A=0.0, ph=0.0, W=0.0, Ay=0.0, ph2=0.0, lift=0.0, k=2.4, out=0.0):
    """끝으로 갈수록(s: 0 뿌리 → 1 끝) 커지는 가로 흔들림 + 끝쪽 세로 출렁임
       A: 물결 크기, ph: 물결 위상, W: 한쪽으로 쏠림, out: 바깥쪽으로 퍼짐(왼쪽 층은 -, 오른쪽 층은 +)"""
    return dict(A=A, ph=ph, W=W, Ay=Ay, ph2=ph2, lift=lift, k=k, out=out)

def hair_layer(key, prm, head_off, g, shift=(0, 0)):
    L = LAYERS[key]
    y0, y1 = ROOT[key]
    side = -1 if key == 'L' else 1
    p = inv_grid(g) - head_off - np.array(shift, float)
    y = p[:, 1]
    s = np.clip((y - y0) / (y1 - y0), 0, 1)
    dx = prm['A'] * s**1.5 * np.sin(prm['ph'] - prm['k']*s) + prm['W'] * s**1.3 + side * prm['out'] * s**1.4
    dy = prm['Ay'] * s**2 * np.sin(prm['ph2']) + prm['lift'] * s**2
    # 끝이 옆으로 갈수록 살짝 들림 (줄 길이 유지)
    dy = dy - 0.12 * np.abs(dx) * s
    sp = np.stack([p[:, 0] - dx, p[:, 1] - dy], 1)
    return remap(L, sp)

def over(dst, src):
    m = src[..., 3] > 0
    dst[m] = src[m]
    return dst

# ── 드레스 자락 스프링 ──
def simulate(poses, rest, loop=True, wind=None, sub=4):
    n = len(poses); pos = {}; vel = {}
    def target(k, prim, g, i):
        par, stiff, wk = SEC[k]
        ppos = fwd(V(*rest[par]) + prim.get(par, V(0, 0)), g)
        rel = V(*rest[k]) - V(*rest[par])
        a = math.radians(g[0])
        rel = V(rel[0]*math.cos(a) - rel[1]*math.sin(a)*g[2], rel[0]*math.sin(a) + rel[1]*math.cos(a)*g[2])
        t = ppos + rel
        if wind is not None: t = t + wind[i] * wk
        return t
    for k in ORDER: pos[k] = target(k, poses[0][0], poses[0][1], 0); vel[k] = V(0, 0)
    out = [None]*n
    for c in range(4 if loop else 1):
        for i in range(n):
            prim, g = poses[i]
            for _ in range(sub):
                for k in ORDER:
                    t = target(k, prim, g, i)
                    vel[k] = (vel[k] + (t - pos[k]) * SEC[k][1]) * 0.62
                    pos[k] = pos[k] + vel[k] / sub * 2.2
                    d = pos[k] - t; L = np.hypot(*d)
                    if L > 2.6: pos[k] = t + d * (2.6 / L)
            if c == (3 if loop else 0):
                out[i] = {k: inv_pt(pos[k], g) - V(*rest[k]) for k in ORDER}
    return out

# ── 3/4 돌린 모습 (걷기용) ──
TURN = math.radians(30)
def cyl_params(img):
    a = img[..., 3] > 0
    cx = np.zeros(F); R = np.zeros(F)
    for y in range(F):
        xs = np.where(a[y])[0]
        if len(xs): cx[y] = (xs.min() + xs.max()) / 2; R[y] = (xs.max() - xs.min()) / 2 + 0.8
        else: cx[y] = 31; R[y] = 1
    cx = cv2.GaussianBlur(cx.reshape(-1, 1), (1, 0), 2.0).ravel(); R = cv2.GaussianBlur(R.reshape(-1, 1), (1, 0), 2.0).ravel()
    # 머리는 공처럼: 얼굴 중심과 머리 반지름으로
    for y in range(F):
        if y <= 31:
            w = 1.0 if y <= 28 else (31 - y) / 3
            cx[y] = cx[y]*(1 - w) + 30.5*w; R[y] = R[y]*(1 - w) + 14.0*w
    return cx, R

def turn_img(img, cx, R, th=TURN):
    yy, xx = np.mgrid[0:F, 0:F].astype(float)
    c = cx[yy.astype(int)]; r = R[yy.astype(int)]
    u = np.clip((xx - c) / r, -1, 1)
    # 허리 아래(드레스)는 덜 돌림: 넓은 치맛단이 늘어나 보이지 않게
    thr = th * (1 - 0.65*np.clip((yy - 44) / 10, 0, 1))
    phi = np.arcsin(u) - thr
    phi = np.where(phi < -math.pi/2, -math.pi - phi, phi)   # 뒤쪽은 거울처럼
    xs = c + r * np.sin(phi)
    inside = np.abs(xx - c) <= r
    xs = np.where(inside, xs, -100)
    sp = np.stack([xs.ravel(), yy.ravel()], 1)
    return remap(img, sp)

def turn_pt(p, cx, R, th=TURN):
    y = int(round(np.clip(p[1], 0, F-1))); c, r = cx[y], R[y]
    u = np.clip((p[0] - c) / r, -1, 1)
    thr = th * (1 - 0.65*min(1, max(0, (y - 44) / 10)))
    return (c + r * math.sin(min(math.pi/2, math.asin(u) + thr)), p[1])

CX, RR = cyl_params(BODY)
_TCACHE = {}
def turned_body(f):
    """f: 0 정면 ~ 1 3/4 옆모습"""
    f = round(f, 2)
    if f not in _TCACHE:
        th = TURN * f
        _TCACHE[f] = (turn_img(BODY, CX, RR, th), {k: turn_pt(v, CX, RR, th) for k, v in REST.items()})
    return _TCACHE[f]
BODY_T, REST_T = turned_body(1.0)
RT = REST_T      # 모든 동작은 진행 방향을 바라보는 3/4 모습이 기본
FACE = 1.0
# 3/4에서: 가까운 쪽(왼쪽) 머리카락은 앞에, 먼 쪽(오른쪽) 머리카락·리본은 몸 뒤로 숨음
TURN_SHIFT = {'L': (2, 0), 'R': (-7, 0), 'rib': (-6, 0)}

# ── 눈 ── (기준: 3/4 모습의 먼 쪽 눈 = 위에 속눈썹 선, 그 아래 세로로 긴 붉은 눈동자)
EYE_NEAR = (27, 25)     # 가까운 쪽 눈동자의 왼쪽 위 칸 (정면 그림 좌표)
EYE_FAR = (33, 25)      # 먼 쪽 눈동자의 위 칸
C_L = (30, 16, 30); C_LB = (92, 60, 70); C_K = (44, 24, 38); C_W = (252, 244, 246); C_SK = (246, 232, 234)
NEAR_IRIS = [[(190, 14, 36), (255, 122, 126)], [(216, 26, 46), (150, 8, 28)], [(164, 10, 30), (118, 8, 36)]]
FAR_IRIS = [(120, 8, 38), (206, 18, 36), (176, 10, 28)]

def stamp_eyes(fr, prim, g, f, state='open'):
    """보내 주신 걷기 그림의 눈 그대로: 가까운 눈은 가로 3칸·세로 2칸의 붉은 눈동자(가운데 위 반짝임, 바깥 눈꼬리 한 칸),
       먼 눈은 위에 바깥으로 뻗는 속눈썹 선 + 세로 2칸의 가는 눈동자. 두 눈의 높이는 같은 두 줄"""
    hoff = prim.get('face', V(0, 0))
    def at(p):
        q = turn_pt(p, CX, RR, TURN*f) if f > 0 else p
        return fwd(V(q[0], q[1]) + hoff, g)
    qn, qf = at(EYE_NEAR), at(EYE_FAR)
    nx, ny = int(round(qn[0])), int(round(qn[1]))
    fx, fy = nx + int(round(qf[0] - qn[0])), ny + int(round(qf[1] - qn[1]))
    def P(x, y, c):
        if 0 <= x < F and 0 <= y < F: fr[y, x] = tuple(c) + (255,)
    NX = [nx - 1, nx, nx + 1]                       # 가까운 눈: 바깥(왼쪽) → 안쪽
    N0 = [(190, 12, 34), (255, 112, 112), (150, 8, 26)]
    N1 = [(170, 10, 30), (220, 30, 50), (140, 6, 22)]
    FM, FR = (122, 8, 38), (202, 16, 34)            # 먼 눈: 위 칸(짙음), 아래 칸(밝음)
    FL = [fx, fx + 1, fx + 2]                       # 먼 눈 속눈썹: 안쪽 → 바깥(오른쪽)
    if state == 'open':
        for X, c in zip(NX, N0): P(X, ny, c)
        for X, c in zip(NX, N1): P(X, ny + 1, c)
        P(nx - 2, ny, C_K)
        for i, X in enumerate(FL): P(X, fy - 1, C_LB if i == 0 else C_L)
        P(fx - 1, fy, C_K); P(fx, fy, FM); P(fx, fy + 1, FR); P(fx - 1, fy + 1, C_W)
    elif state == 'half':
        for i, X in enumerate(NX): P(X, ny, C_L if i < 2 else C_LB)
        for X, c in zip(NX, N1): P(X, ny + 1, c)
        P(nx - 2, ny, C_K)
        for X in FL: P(X, fy - 1, C_SK)
        for i, X in enumerate(FL): P(X, fy, C_LB if i == 0 else C_L)
        P(fx - 1, fy, C_SK); P(fx, fy + 1, FR); P(fx - 1, fy + 1, C_W)
    else:   # closed: 눈 아랫줄에 속눈썹 선 하나씩
        for X in NX: P(X, ny, C_SK)
        P(nx - 2, ny, C_SK)
        for i, X in enumerate([nx - 2] + NX): P(X, ny + 1, C_L if i < 3 else C_LB)
        for X in FL: P(X, fy - 1, C_SK)
        P(fx - 1, fy, C_SK); P(fx, fy, C_SK)
        for i, X in enumerate(FL): P(X, fy + 1, C_LB if i == 0 else C_L)

# ── 한 장 그리기 ──
def render(prim, g, hair, dress=None, blink=False, half=False, turned=False, turn=None):
    f = turn if turn is not None else (1.0 if turned else FACE)
    if f > 0: body_img, rest = turned_body(f)
    else: body_img, rest = BODY, REST
    off = dict(prim)
    if dress: off.update(dress)
    body = warp_body(body_img, rest, off, g)
    head_off = prim.get('head', V(0, 0))
    fr = np.zeros_like(body)
    layers = {}
    for key in ('L', 'R', 'rib'):
        sh = (TURN_SHIFT[key][0]*f, TURN_SHIFT[key][1]*f)
        prm = hair.get(key, hair.get('LR', sway()))
        if key == 'rib': prm = hair.get('rib', sway(A=prm['A']*0.6, ph=prm['ph'], W=prm['W']*0.6))
        layers[key] = hair_layer(key, prm, head_off, g, sh)
    if f >= 0.5:
        over(fr, layers['R']); over(fr, layers['rib']); over(fr, body); over(fr, layers['L'])
    else:
        over(fr, body); over(fr, layers['rib']); over(fr, layers['R']); over(fr, layers['L'])
    stamp_eyes(fr, prim, g, f, 'closed' if blink else ('half' if half else 'open'))
    a = fr[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    fr[ring] = (16, 10, 18, 255)
    return fr

def upper(dx, dy, head=None):
    o = {n: V(dx, dy) for n in UPPER}
    if head is not None:
        for n in HEAD: o[n] = V(dx, dy) + head
    return o

def hand_at(prim, g, h='haR', rest=None):
    if rest is None: rest = RT
    return fwd(V(*rest[h]) + prim.get(h, V(0, 0)), g)

G0 = (0.0, (0.0, 0.0), 1.0)

# ───────── 동작 ─────────
def idle(eyes=None):
    """숨쉬기 + 산들바람. eyes: {프레임 번호: 'half'/'closed'} (깜빡임 장면을 따로 뽑을 때)"""
    eyes = eyes or {}
    poses = []; hairs = []; wind = []
    for k in range(8):
        t = k/8*2*math.pi
        b = (1 - math.cos(t))/2
        o = upper(0, 1.4*b, head=V(0.5*math.sin(t), 0.4*b))
        o['shL'] = V(0, 1.8*b); o['shR'] = V(0, 1.8*b); o['hip'] = V(0, 0.6*b)
        o['haL'] = V(0, 1.2*b); o['haR'] = V(0, 1.2*b)
        poses.append((o, (0.0, (0.0, 0.0), 1.0 - 0.012*b)))
        hairs.append({'L': sway(A=1.3, ph=t, Ay=0.5, ph2=t + 1.2), 'R': sway(A=1.3, ph=t - 0.7, Ay=0.5, ph2=t + 0.5),
                      'rib': sway(A=1.2, ph=t + 0.4, k=2.0)})
        wind.append(V(0.8*math.sin(t + 0.6), 0))
    dress = simulate(poses, RT, wind=wind)
    return [render(p, g, h, d, blink=(eyes.get(i) == 'closed'), half=(eyes.get(i) == 'half'))
            for i, ((p, g), h, d) in enumerate(zip(poses, hairs, dress))]

def blink():
    """58~60: 대기 5·6번째 장의 깜빡임 판 (반쯤 감음 → 감음 → 반쯤 뜸)"""
    return [idle({5: 'half'})[5], idle({5: 'closed'})[5], idle({6: 'half'})[6]]

def walk():
    poses = []; hairs = []; wind = []
    for k in range(8):
        t = k/8*2*math.pi; sn = math.sin(t); cs = math.cos(t); bob = abs(sn)
        o = upper(0.6*cs, 0, head=V(0.4, -0.6*bob))
        o['fL'] = V(4.5*sn, -5*max(0, sn)); o['fR'] = V(-4.5*sn, -5*max(0, -sn))
        o['kL'] = V(2.5*sn, -3*max(0, sn)); o['kR'] = V(-2.5*sn, -3*max(0, -sn))
        o['hip'] = V(0.8*sn, 0)
        o['shL'] = o['shL'] + V(0, 0.8*sn); o['shR'] = o['shR'] + V(0, -0.8*sn)
        o['haL'] = o['haL'] + V(-4*sn, -1.5*bob); o['haR'] = o['haR'] + V(4*sn, -1.5*bob)
        o['elL'] = o['elL'] + V(-2*sn, -0.8*bob); o['elR'] = o['elR'] + V(2*sn, -0.8*bob)
        g = (3.0 + 1.5*bob, (0.0, -3.0*bob), 1.0 - 0.03*(1 - bob))
        poses.append((o, g))
        # 뒤로 날리며(W) 걸음마다 끝이 튀어 오르고(2배 주기) 좌우로 물결
        hairs.append({'L': sway(A=1.2, ph=t - 0.6, W=-2.4, Ay=1.4, ph2=2*t - 1.6),
                      'R': sway(A=1.2, ph=t - 1.1, W=-2.0, Ay=1.4, ph2=2*t - 2.0),
                      'rib': sway(A=1.0, ph=t, W=-2.2, Ay=0.8, ph2=2*t - 1.2, k=2.0)})
        wind.append(V(-1.8 - 0.5*bob, -0.4*bob))
    dress = simulate(poses, REST_T, wind=wind)
    out = []
    for i, ((p, g), h, d) in enumerate(zip(poses, hairs, dress)):
        t = i/8*2*math.pi; sn = math.sin(t)
        d = dict(d)
        d['dL1'] = d['dL1'] + V(1.0*sn, -1.4*max(0, sn)); d['dR1'] = d['dR1'] + V(1.0*sn, -1.4*max(0, -sn))
        out.append(render(p, g, h, d, turned=True))
    return out

def die():
    import make64 as M
    frames = []
    o = upper(0, 3); o['haL'] = V(-4, -6); o['haR'] = V(4, -6); o['kL'] = V(-2, 2); o['kR'] = V(2, 2); o['hip'] = V(0, 3)
    frames.append(render(o, (-10.0, (0.0, 0.0), 0.9), {'L': sway(lift=-3, out=1.5), 'R': sway(lift=-3, out=1.5)}, half=True))
    for deg, k in ((30, 1.0), (58, 1.3), (84, 1.0)):
        img = render({'haL': V(-3, -4), 'haR': V(3, -4)}, G0,
                     {'L': sway(lift=2.5*k, W=1.0*k, A=0.8, ph=deg/20), 'R': sway(lift=2.5*k, W=1.0*k, A=0.8, ph=deg/25)}, blink=True)
        frames.append(M.fall(img, deg))
    img = render({}, G0, {'L': sway(out=2, lift=-1.5), 'R': sway(out=2, lift=-1.5)}, blink=True)
    f = M.fall(img, 90); f = np.roll(f, -2, axis=0); f[-2:] = 0
    frames.append(f)
    img = render({}, G0, {'L': sway(out=3.2, lift=0.5), 'R': sway(out=3.2, lift=0.5)}, blink=True)
    frames.append(M.fall(img, 90))
    return frames

def smear(fr, h, a0, a1, L, col=(220, 236, 255)):
    """칼끝이 지나간 부채꼴 자리에 남는 은빛 잔상: 칼끝 쪽 바깥 테두리는 하얗고, 안쪽·오래된 쪽일수록 푸르게 옅어짐"""
    pts = {}
    steps = max(6, int(abs(a1 - a0) / 3))
    for i in range(steps + 1):
        t = i / steps                          # 0 = 오래된 쪽, 1 = 지금 칼 위치
        a = math.radians(a0 + (a1 - a0) * t)
        depth = 2.0 + L*0.55*t                 # 최근일수록 두꺼움 (칼 길이의 절반 넘게 채운 부채꼴)
        r = L + 0.6
        while r > L + 0.6 - depth:
            k = (L + 0.6 - r) / depth           # 0 바깥 ~ 1 안쪽
            if k < 0.25 and t > 0.3: c = (255, 255, 255)
            elif k < 0.55: c = col if t > 0.45 else (176, 198, 236)
            else: c = (140, 160, 210) if t > 0.5 else (110, 126, 176)
            pts[(h[0] + r*math.cos(a), h[1] + r*math.sin(a))] = c
            r -= 0.7
    draw(fr, pts, outline=False)

def attack():
    """22~27: 대상 쪽으로 몸을 돌려 칼을 뒤로 끌어 웅크림 → 머리 위로 치켜듦 → 앞으로 뛰어들며 크게 내려벰(잔상) →
       끝까지 휘둘러 내림(잔상) → 반동 → 자세를 되찾음. 머리카락·드레스가 칼 궤적을 따라 휘날림"""
    specs = [  # 몸 오프셋, 손 오프셋, 회전, 이동, 눌림, 칼 각도, 칼 길이, 잔상 시작 각도, 머리카락, 바라봄
        (V(-1, 1), V(-6, 0), -4, (-1, 1), 0.95, 160, 12, None, sway(W=0.8, A=0.5, ph=0.3), 1.0),
        (V(-2, -1), V(-3, -13), -9, (-2, -1), 1.02, -110, 13, None, sway(W=1.8, A=0.6, ph=0.8, lift=-0.6), 1.0),
        (V(1, 0), V(5, -14), 5, (1, 0), 1.0, -65, 12, -118, sway(W=-2.6, A=1.0, ph=1.8, lift=-1.0), 1.0),
        (V(2, 1), V(4, -6), 10, (2, 0), 0.97, 25, 10, -65, sway(W=-3.4, A=1.4, ph=2.8, lift=-1.0), 1.0),
        (V(2, 1), V(2, 4), 12, (2, 0), 0.95, 72, 11, 25, sway(W=-2.2, A=1.6, ph=3.8, lift=-0.3), 1.0),
        (V(0, 0), V(1, 2), 3, (0, 0), 1.0, 100, 11, None, sway(W=0.6, A=1.0, ph=5.2), 1.0),
    ]
    poses = []
    for body, hoff, rot, sh, sq, *_ in specs:
        o = upper(body[0], body[1]); o['haR'] = hoff + body; o['elR'] = (hoff + body)*0.55; o['hip'] = body*0.5
        o['haL'] = V(-2, -2) + body*0.5 if rot > 0 else V(1, 0)
        poses.append((o, (float(rot), sh, sq)))
    dress = simulate([({}, G0)]*2 + poses, RT, loop=False,
                     wind=[V(0, 0)]*2 + [V(1, 0), V(2, -1), V(-4, -1), V(-4, 0), V(-2, 0), V(0, 0)])[2:]
    out = []
    for (p, g), d, spec in zip(poses, dress, specs):
        ang, L, sm, hs, face = spec[5], spec[6], spec[7], spec[8], spec[9]
        fr = render(p, g, {'LR': hs, 'rib': sway(W=hs['W']*0.8, A=hs['A'], ph=hs['ph'] + 0.5)}, d, turn=face)
        h = hand_at(p, g, rest=turned_body(face)[1])
        if sm is not None: smear(fr, h, sm, ang, L)
        draw(fr, sword(h[0], h[1], ang, L=L))
        out.append(fr)
    return out

def stop():
    """54~57: 멈추면 몸은 바로 정면 대기 자세로 서고, 머리카락·드레스만 관성으로 앞으로 쏠렸다 되돌아와 가라앉음"""
    seq = [  # 머리카락 쏠림, 물결, 드레스 쏠림
        (2.4, 0.8, V(1.6, -0.6)),
        (1.2, 1.0, V(0.8, -0.2)),
        (-0.6, 0.8, V(-0.5, 0)),
        (0.2, 0.5, V(0.2, 0)),
    ]
    out = []
    for i, (w, a, dr) in enumerate(seq):
        d = {'dL2': dr*1.2, 'dL1': dr*0.8, 'dR1': dr*0.8, 'dR2': dr*1.2}
        out.append(render({}, G0, {'LR': sway(W=w, A=a, ph=1.0 + i*1.3, lift=-0.4*abs(w))}, d))
    return out

def operate():
    poses = []; hairs = []
    for i in range(4):
        o = upper(2, 3); o['hip'] = V(1, 2); o['kL'] = V(1, 2); o['kR'] = V(1, 2)
        o['haR'] = V(6, 9 if i % 2 == 0 else 4); o['haL'] = V(4, 4 if i % 2 == 0 else 9)
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        poses.append((o, (7.0, (0, 0), 0.9)))
        hairs.append({'LR': sway(W=1.8, A=0.6, ph=i*1.6)})
    dress = simulate(poses, RT, wind=[V(1.5, 1.0)]*4)
    return [render(p, g, h, d) for (p, g), h, d in zip(poses, hairs, dress)]

def fly():
    poses = []; hairs = []
    for i in range(2):
        o = upper(0, 0); o['fL'] = V(2, -5); o['fR'] = V(-2, -5); o['kL'] = V(1, -3); o['kR'] = V(-1, -3)
        o['haL'] = V(-5, -5 - i); o['haR'] = V(5, -5 - i); o['elL'] = V(-3, -3); o['elR'] = V(3, -3)
        poses.append((o, (3.0, (0, -5 - i), 1.0)))
        hairs.append({'LR': sway(out=2.2 + 0.6*i, lift=-2.0 - i, A=0.8, ph=i*2.5)})
    dress = simulate(poses, RT, wind=[V(0, -2.5), V(0, -3.5)])
    out = []
    for (p, g), h, d in zip(poses, hairs, dress):
        d = dict(d)
        for k, v in (('dL2', V(-2, -2)), ('dR2', V(2, -2)), ('dL1', V(-1, -2)), ('dR1', V(1, -2))): d[k] = d[k] + v
        out.append(render(p, g, h, d))
    return out

def read():
    out = []
    for i in range(3):
        target = V(*RT['neck']) + V(2, 13)
        o = upper(0, 0, head=V(1, 1 + min(i, 2)))
        k = 0.5 if i == 0 else 1.0
        o['haR'] = (target + V(4, 0) - V(*RT['haR']))*k; o['haL'] = (target + V(-4, 0) - V(*RT['haL']))*k
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        g = (-2.0, (0, 0), 1.0)
        fr = render(o, g, {'LR': sway(W=0.6*i, A=0.5, ph=i*1.5)})
        if i > 0:
            t = fwd(V(*RT['neck']) + V(2, 13), g)
            scroll(fr, t[0] + 1, t[1] - 1 + (i - 1))
        out.append(fr)
    return out

def wine():
    neck = V(*RT['neck']); headp = V(*RT['head'])
    chest = neck + V(5, 9); mouth = V(RT['face'][0] + 4, RT['face'][1] + 8)
    steps = [  # 손 목표, 머리 오프셋, 눈, 빈 잔, 잔 기울기, 잔 돌림, 머리카락
        (None, V(0, 0), False, False, 0, 0, sway(A=0.6, ph=0)),
        (chest + V(0, 3), V(0, 0), False, False, 0, 0, sway(A=0.6, ph=1)),
        (chest, V(0, 0), False, False, 0, 0, sway(A=0.6, ph=2)),
        (mouth, V(0, -1), False, False, -1, 0, sway(W=-0.8, A=0.8, ph=3, lift=-0.6)),
        (mouth, V(-0.5, -1.5), 'closed', True, -1, 0, sway(W=-1.2, A=0.8, ph=4, lift=-0.8)),
        (chest, V(0, 0.5), 'closed', True, 0, 0, sway(W=0.6, A=1.0, ph=5.2)),
        (chest, V(0, 0), 'half', True, 0, 1, sway(W=0.2, A=0.8, ph=6.2)),
        (chest, V(0, 0), False, True, 0, -1, sway(A=0.6, ph=7.2)),
    ]
    out = []
    for tgt, hd, eye, empty, tilt, swirl, hs in steps:
        o = upper(0, 0, head=hd)
        if tgt is not None:
            o['haR'] = tgt - V(*RT['haR']); o['elR'] = o['haR']*0.5
        fr = render(o, G0, {'LR': hs}, blink=(eye == 'closed'), half=(eye == 'half'))
        h = hand_at(o, G0)
        gl = GLASS_EMPTY if empty else GLASS
        grid = gl[0]
        if swirl: grid = [grid[0], ("WRRrW" if swirl > 0 else "WrRRW")] + grid[2:]
        draw(fr, sprite_at(grid, gl[1], h[0] + tilt, h[1] - 4))
        out.append(fr)
    return out

def doze():
    headp = V(*RT['head'])
    steps = [  # 머리 오프셋, 눈, Z, 깸, 머리카락
        (V(0, 0), 'half', None, False, sway(A=0.4, ph=0)),
        (V(0, 1), 'closed', None, False, sway(W=0.4, A=0.4, ph=1)),
        (V(0.5, 2), 'closed', [('z', 11, -8)], False, sway(W=0.8, A=0.5, ph=2)),
        (V(1, 3.5), 'closed', [('z', 12, -10)], False, sway(W=1.3, A=0.5, ph=3)),
        (V(1, 4.5), 'closed', [('z', 12, -11), ('Z', 15, -15)], False, sway(W=1.6, A=0.5, ph=4)),
        (V(1, 3.5), 'closed', [('Z', 14, -13)], False, sway(W=1.2, A=0.6, ph=5)),
        (V(1, 5), 'closed', [('Z', 15, -16)], False, sway(W=1.8, A=0.5, ph=6)),
        (V(0, -1.5), None, None, True, sway(lift=-2.6, out=1.6, A=1.0, ph=1)),
        (V(0, 0), None, None, False, sway(lift=0.8, A=1.2, ph=3)),
    ]
    out = []
    for hd, eye, z, jolt, hs in steps:
        o = {n: hd for n in HEAD}; o['neck'] = hd*0.3
        o['shL'] = V(0, hd[1]*0.25); o['shR'] = V(0, hd[1]*0.25)
        g = (0.0, (0.0, -1.0) if jolt else (0.0, 0.0), 1.0)
        fr = render(o, g, {'LR': hs}, blink=(eye == 'closed'), half=(eye == 'half'))
        if z:
            for (ch, zx, zy) in z:
                draw(fr, sprite_at(ZZ[ch][0], ZZ[ch][1], headp[0] + zx, headp[1] + zy))
        if jolt:
            draw(fr, sprite_at(["W", "W", "W", ".", "W"], {'W': (255, 255, 255)}, headp[0] + 12, headp[1] - 9))
        out.append(fr)
    return out

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate),
          ('fly', fly), ('read', read), ('wine', wine), ('doze', doze), ('stop', stop), ('blink', blink)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn(); index[name] = list(range(len(allf), len(allf) + len(fr))); allf += fr
        print(name, index[name])
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save('vampire_hd.png')
    Image.fromarray(s).save('v_strip.png')
    def gif(fn, seq, dur):
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(allf[i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(fn, save_all=True, append_images=ims[1:], duration=dur, loop=0)
    I = index['idle']; B = index['blink']
    dbl = lambda L: [x for x in L for _ in (0, 1)]
    idle_seq = dbl(I) + dbl(I[:5]) + [B[0], B[1], B[2], I[6]] + dbl(I[7:]) + dbl(I)
    gif('v_idle.gif', idle_seq, 83)
    print('idle_seq', idle_seq)
    gif('v_walk.gif', index['run']*5, 70)
    gif('v_attack.gif', [0, 0, 0] + index['attack'] + [0, 0, 0, 0], 70)
    gif('v_stop.gif', index['run']*2 + index['stop'] + index['idle'], 90)
    gif('v_die.gif', [0, 0] + index['die'] + [index['die'][-1]]*6, 90)
    w, d = index['wine'], index['doze']
    gif('v_special.gif', [w[0], w[1], w[2], w[3], w[4], w[4], w[4], w[5], w[5], w[6], w[7], w[6], w[7], w[2], w[1], w[0],
                          0, 0, d[0], d[1], d[2], d[3], d[4], d[5], d[4], d[5], d[6], d[6], d[7], d[8], d[8]], 160)
    gif('v_misc.gif', index['operate']*2 + index['fly']*3 + index['read'] + [index['read'][-1]]*4, 130)
