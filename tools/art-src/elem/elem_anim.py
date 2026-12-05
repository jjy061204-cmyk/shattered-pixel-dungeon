# 뱀파이어 64x64 동작 v2
#  - 머리카락·리본은 몸에서 떼어 낸 별도 층. 뿌리에서 끝으로 갈수록 크게, 물결이 끝으로 전해지듯 줄 단위로 밀어
#    (늘어나지 않고 도트가 또렷한 채로) 흔들림
#  - 이동할 때는 몸과 얼굴을 원통처럼 돌려 진행 방향을 바라보는 3/4 모습으로 걸음
import sys, math
sys.path.insert(0, '/home/claude/work/hd'); sys.path.insert(1, '/home/claude/work/chibi')
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator
import final_base as FB
from scipy import ndimage as ndi
from extra import draw, sprite_at, sword, GLASS, GLASS_EMPTY, ZZ
from anim64 import scroll

F = 64
FEET = (32.0, 62.0)
SMOOTH = 3.0
BASE = np.array(Image.open('elem64_base.png').convert('RGBA'))

def V(x, y): return np.array([x, y], float)

# ── 층 나누기 ──
def poly_mask(pts):
    m = np.zeros((F, F), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool) & (BASE[..., 3] > 0)

# 양쪽으로 늘어진 굵은 드릴 머리 (리본 아래 뿌리부터 끝까지)
HAIR_L = poly_mask([(15, 12), (21, 14), (22, 22), (20, 30), (20, 40), (19, 48), (16, 54), (11, 57), (6, 54), (3, 46), (3, 36), (6, 28), (9, 20)])
HAIR_R = poly_mask([(42, 12), (48, 13), (53, 19), (57, 28), (59, 38), (59, 46), (56, 52), (50, 55), (46, 52), (45, 44), (44, 34), (43, 26), (41, 18)])
RIB = poly_mask([(38, 5), (46, 7), (47, 13), (42, 15), (38, 11)]) & ~HAIR_R
ROOT = {'L': (16, 56), 'R': (16, 54), 'rib': (6, 15)}     # 뿌리 y, 끝 y

def layer(mask):
    L = np.zeros_like(BASE); L[mask] = BASE[mask]; return L

LAYERS = {'L': layer(HAIR_L), 'R': layer(HAIR_R), 'rib': layer(RIB)}
BODY = BASE.copy()
under = HAIR_L | HAIR_R | RIB
# 몸 윤곽(머리·몸통·치마) 안쪽의 머리카락은 몸 층에 어둡게 남겨 뒷머리처럼 깔고, 바깥으로 늘어진 드릴만 떼어 냄
_bm = np.zeros((F, F), np.uint8)
cv2.ellipse(_bm, (31, 19), (13, 13), 0, 0, 360, 1, -1)
cv2.fillPoly(_bm, [np.array([(21, 29), (42, 29), (45, 46), (19, 46)], np.int32)], 1)
cv2.fillPoly(_bm, [np.array([(18, 44), (46, 44), (55, 56), (9, 56)], np.int32)], 1)
BODY_REGION = _bm.astype(bool)
_in = under & BODY_REGION
BODY[_in, :3] = (BODY[_in, :3].astype(float) * 0.8).astype(np.uint8)
BODY[under & ~BODY_REGION] = 0

# ── 관절점 ──
REST = {
    'top': (31, 7), 'head': (31, 18), 'face': (31, 24), 'neck': (31, 30), 'rose': (42, 10),
    'shL': (25, 33), 'shR': (38, 33), 'elL': (23, 39), 'elR': (40, 39), 'haL': (29, 44), 'haR': (34, 44),
    'chest': (31, 38), 'hip': (31, 45),
    'kL': (30, 55), 'kR': (34, 55), 'fL': (30, 62), 'fR': (34, 62),
    'dL2': (11, 54), 'dL1': (19, 56), 'dR1': (45, 56), 'dR2': (53, 54),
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
            cx[y] = cx[y]*(1 - w) + 31.0*w; R[y] = R[y]*(1 - w) + 13.0*w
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
# 3/4에서: 가까운 쪽(왼쪽) 머리카락은 앞에, 먼 쪽(오른쪽) 머리카락·리본은 몸 뒤로 숨음
TURN_SHIFT = {'L': (3, 0), 'R': (-5, 0), 'rib': (-5, 0)}

# ── 눈 ──
EYE_COLS = set(FB.EYES.values())
_ys, _xs = np.where(BASE[..., 3] > 0)
EYES = [(x, y) for (x, y) in FB.EYES]
SKIN = (250, 228, 220); LASH = (120, 70, 56)
BLINK_SKIN = (246, 218, 208); BLINK_LASH = (112, 64, 52)   # 대기 중 깜빡임용: 얼굴빛에 맞춘 눈꺼풀 색, 속눈썹 선

def close_eyes(fr, prim, g, half=False, happy=False):
    """눈마다(얼굴이 기울어 두 눈 높이가 다름) 따로: 감음=가운데 줄에 속눈썹 선, 반쯤=아래 한 줄만 남김, 웃음=^ 모양"""
    hoff = prim.get('face', V(0, 0))
    def put(x, y, c):
        q = fwd(V(x, y) + hoff, g); X, Y = int(round(q[0])), int(round(q[1]))
        if 0 <= X < F and 0 <= Y < F: fr[Y, X] = c + (255,)
    for side in (0, 1):
        pts = [(x, y) for (x, y) in EYES if (x < 32) == (side == 0)]
        ys = sorted({y for _, y in pts}); top, mid, bot = ys[0], ys[1], ys[-1]
        xs = sorted({x for x, y in pts if y == mid})
        for (x, y) in pts:
            if half and y == bot: continue
            put(x, y, SKIN)
        if happy:
            put(xs[0], bot, LASH); put(xs[1], mid, LASH); put(xs[2], bot, LASH)
        else:
            for x in xs: put(x, mid, LASH)
            put(xs[0] - 1 if side == 0 else xs[-1] + 1, mid, LASH)

# ── 한 장 그리기 ──
def render(prim, g, hair, dress=None, blink=False, half=False, turned=False, turn=None, happy=False):
    f = turn if turn is not None else (1.0 if turned else 0.0)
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
    if (blink or half or happy) and f < 0.3: close_eyes(fr, prim, g, half=half, happy=happy)
    a = fr[..., 3] > 0
    # 돌리거나 비틀 때 안쪽에 생긴 빈칸은 가장 가까운 색으로 메움 (검은 구멍 방지)
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        fr[holes] = fr[iy[holes], ix[holes]]
        a = fr[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    fr[ring] = (16, 10, 18, 255)
    return fr

def upper(dx, dy, head=None):
    o = {n: V(dx, dy) for n in UPPER}
    if head is not None:
        for n in HEAD: o[n] = V(dx, dy) + head
    return o

def hand_at(prim, g, h='haR', rest=REST):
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
    dress = simulate(poses, REST, wind=wind)
    global SKIN, LASH
    keep = (SKIN, LASH)
    if eyes: SKIN, LASH = BLINK_SKIN, BLINK_LASH
    out = [render(p, g, h, d, blink=(eyes.get(i) == 'closed'), half=(eyes.get(i) == 'half'))
           for i, ((p, g), h, d) in enumerate(zip(poses, hairs, dress))]
    SKIN, LASH = keep
    return out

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

# ── 숲의 완드 ──
WOOD = (184, 122, 62); WOOD_L = (222, 168, 100); WOOD_D = (92, 56, 30); LEAF = (84, 176, 70); LEAF_L = (150, 220, 110); GEM = (110, 236, 150); GEM_L = (220, 255, 220)
def wand(hx, hy, ang, L=11):
    """손(hx,hy)에서 ang 방향으로 뻗은 나무 완드: 굽은 끝에 초록 보석, 양옆에 작은 잎"""
    a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    pts = {}
    for t in np.arange(-2.5, L + 0.01, 0.35):
        x, y = hx + d[0]*t, hy + d[1]*t
        if t < L - 2: pts[(x + n[0]*0.9, y + n[1]*0.9)] = WOOD_D
        pts[(x, y)] = WOOD_L if t > L*0.5 else WOOD
    tx, ty = hx + d[0]*(L + 1.2), hy + d[1]*(L + 1.2)
    for k in (-1.6, 1.6):          # 잎
        for u in (0.6, 1.4):
            pts[(tx - d[0]*1.5 + n[0]*k*u, ty - d[1]*1.5 + n[1]*k*u)] = LEAF if u > 1 else LEAF_L
    for (ox, oy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        pts[(tx + ox - 0.5, ty + oy - 0.5)] = GEM
    pts[(tx - 0.5, ty - 0.5)] = GEM_L
    return pts

def burst(fr, cx, cy, r, phase=0.0, cols=((200, 255, 170), (110, 230, 120), (60, 170, 80))):
    """완드 끝에서 터지는 초록 정령빛: 가운데 밝은 점, 둘레에 잎 조각 같은 점"""
    pts = {}
    for i in range(10):
        a = phase + i*math.pi/5
        rr = r*(0.75 if i % 2 else 1.0)
        pts[(cx + rr*math.cos(a), cy + rr*math.sin(a))] = cols[1] if i % 2 else cols[0]
        if r > 2.5: pts[(cx + (rr - 1.2)*math.cos(a), cy + (rr - 1.2)*math.sin(a))] = cols[2]
    for (ox, oy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        pts[(cx + ox, cy + oy)] = (255, 255, 236) if (ox, oy) == (0, 0) else cols[0]
    draw(fr, pts, outline=False)

def attack():
    """22~27: 모은 두 손으로 완드를 쥐고 어깨 뒤로 젖힘 → 머리 위로 세워 빛을 모음 → 앞으로 내리며 → 대상을 겨눠 정령빛을 터뜨림 → 빛이 흩어짐 → 제자리"""
    specs = [  # 몸, 손, 회전, 이동, 눌림, 완드 각도, 빛(반지름), 머리카락, 바라봄
        (V(-1, 1), V(3, -3), -5, (-1, 1), 0.96, -72, 0, sway(W=1.0, A=0.5, ph=0.3), 0.6),
        (V(0, -1), V(4, -6), -3, (0, -1), 1.02, -84, 1.5, sway(W=1.4, A=0.6, ph=0.9, lift=-0.6), 0.6),
        (V(1, 0), V(6, -4), 4, (1, 0), 1.0, -38, 2.0, sway(W=-2.2, A=1.0, ph=1.8, lift=-1.0), 0.6),
        (V(2, 1), V(7, -2), 8, (2, 0), 0.97, -6, 3.5, sway(W=-3.0, A=1.4, ph=2.8, lift=-1.0), 0.6),
        (V(1, 1), V(6, -1), 5, (1, 0), 0.98, 4, 5.0, sway(W=-1.8, A=1.4, ph=3.8, lift=-0.3), 0.6),
        (V(0, 0), V(2, 0), 1, (0, 0), 1.0, 50, 0, sway(W=0.6, A=1.0, ph=5.2), 0.3),
    ]
    poses = []
    for body, hoff, rot, sh, sq, *_ in specs:
        o = upper(body[0], body[1]); o['hip'] = body*0.5
        o['haR'] = hoff + body; o['haL'] = hoff + body; o['elR'] = (hoff + body)*0.5; o['elL'] = (hoff + body)*0.5
        poses.append((o, (float(rot), sh, sq)))
    dress = simulate([({}, G0)]*2 + poses, REST, loop=False,
                     wind=[V(0, 0)]*2 + [V(1, 0), V(2, -1), V(-4, -1), V(-4, 0), V(-2, 0), V(0, 0)])[2:]
    out = []
    for i, ((p, g), d, spec) in enumerate(zip(poses, dress, specs)):
        ang, rad, hs, face = spec[5], spec[6], spec[7], spec[8]
        fr = render(p, g, {'LR': hs, 'rib': sway(W=hs['W']*0.8, A=hs['A'], ph=hs['ph'] + 0.5)}, d, turn=face)
        rest = turned_body(face)[1]
        h = (hand_at(p, g, 'haR', rest) + hand_at(p, g, 'haL', rest))/2
        draw(fr, wand(h[0], h[1], ang, L=13))
        # 쥔 손을 완드 위에 다시 그림
        draw(fr, {(h[0] - 1, h[1]): (250, 226, 214), (h[0], h[1]): (250, 226, 214), (h[0], h[1] + 1): (226, 196, 186), (h[0] - 1, h[1] + 1): (226, 196, 186)}, outline=False)
        if rad:
            a = math.radians(ang); tip = (h[0] + math.cos(a)*14.5, h[1] + math.sin(a)*14.5)
            burst(fr, tip[0], tip[1], rad, phase=i*0.4)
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
    dress = simulate(poses, REST, wind=[V(1.5, 1.0)]*4)
    return [render(p, g, h, d) for (p, g), h, d in zip(poses, hairs, dress)]

def fly():
    poses = []; hairs = []
    for i in range(2):
        o = upper(0, 0); o['fL'] = V(2, -5); o['fR'] = V(-2, -5); o['kL'] = V(1, -3); o['kR'] = V(-1, -3)
        o['haL'] = V(-5, -5 - i); o['haR'] = V(5, -5 - i); o['elL'] = V(-3, -3); o['elR'] = V(3, -3)
        poses.append((o, (3.0, (0, -5 - i), 1.0)))
        hairs.append({'LR': sway(out=2.2 + 0.6*i, lift=-2.0 - i, A=0.8, ph=i*2.5)})
    dress = simulate(poses, REST, wind=[V(0, -2.5), V(0, -3.5)])
    out = []
    for (p, g), h, d in zip(poses, hairs, dress):
        d = dict(d)
        for k, v in (('dL2', V(-2, -2)), ('dR2', V(2, -2)), ('dL1', V(-1, -2)), ('dR1', V(1, -2))): d[k] = d[k] + v
        out.append(render(p, g, h, d))
    return out

def read():
    out = []
    for i in range(3):
        target = V(*REST['neck']) + V(2, 13)
        o = upper(0, 0, head=V(1, 1 + min(i, 2)))
        k = 0.5 if i == 0 else 1.0
        o['haR'] = (target + V(4, 0) - V(*REST['haR']))*k; o['haL'] = (target + V(-4, 0) - V(*REST['haL']))*k
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        g = (-2.0, (0, 0), 1.0)
        fr = render(o, g, {'LR': sway(W=0.6*i, A=0.5, ph=i*1.5)})
        if i > 0:
            t = fwd(V(*REST['neck']) + V(2, 13), g)
            scroll(fr, t[0] + 1, t[1] - 1 + (i - 1))
        out.append(fr)
    return out

WISP = (["..w..", ".wGw.", "wGWGw", ".wGw.", "..w.."], {'w': (90, 210, 110), 'G': (170, 255, 170), 'W': (255, 255, 240)})
WISP_S = ([".w.", "wWw", ".w."], WISP[1])

def spirit():
    """고유 대기 1: 작은 숲의 정령빛이 나타나 둘레를 한 바퀴 돌고, 눈으로 좇다가 두 손에 받아 들고 방긋 웃음 → 반짝이며 흩어짐"""
    steps = [  # 정령 위치, 크기, 머리, 손, 눈, 머리카락
        ((52, 36), 0, V(0.5, 0), None, None, sway(A=0.6, ph=0)),
        ((53, 27), 1, V(1, -0.5), None, None, sway(A=0.6, ph=1)),
        ((47, 16), 2, V(1, -1), None, None, sway(A=0.7, ph=2)),
        ((34, 6), 2, V(0, -1.5), None, None, sway(A=0.7, ph=3, lift=-0.4)),
        ((20, 10), 2, V(-1, -1), None, None, sway(A=0.7, ph=4)),
        ((12, 22), 2, V(-1, 0), V(0, -2), None, sway(A=0.7, ph=5)),
        ((22, 34), 2, V(-0.5, 0.5), V(0, -4), None, sway(A=0.8, ph=6)),
        ((32, 37), 2, V(0, 1), V(0, -5), 'happy', sway(A=0.8, ph=7)),
        ((32, 36), 3, V(0, 0.5), V(0, -5), 'happy', sway(A=0.9, ph=8, lift=-0.5)),
        ((32, 34), 4, V(0, 0), V(0, -3), None, sway(A=0.8, ph=9)),
    ]
    out = []
    for (wx, wy), sz, hd, hand, eye, hs in steps:
        o = upper(0, 0, head=hd)
        if hand is not None:
            o['haL'] = hand + V(1, 0); o['haR'] = hand + V(-1, 0); o['elL'] = hand*0.5; o['elR'] = hand*0.5
        fr = render(o, G0, {'LR': hs}, happy=(eye == 'happy'))
        if sz == 0: draw(fr, {(wx, wy): (200, 255, 190)}, outline=False)
        elif sz == 1: draw(fr, sprite_at(WISP_S[0], WISP_S[1], wx, wy), outline=False)
        elif sz == 2:
            draw(fr, sprite_at(WISP[0], WISP[1], wx, wy), outline=False)
        elif sz == 3:
            burst(fr, wx, wy, 2.0)
        else:
            for (dx, dy) in ((-5, -3), (5, -4), (-3, 4), (4, 3), (0, -7)):
                draw(fr, sprite_at(WISP_S[0], WISP_S[1], wx + dx, wy + dy), outline=False)
        out.append(fr)
    return out

def curtsy():
    """고유 대기 2: 두 손으로 치맛자락을 살짝 집어 올리고 무릎을 굽혀 공손히 인사 → 고개를 들며 방긋"""
    steps = [  # 손(치마 쪽), 몸 낮춤, 머리, 눈, 치마 들림, 머리카락
        (0.5, 0.0, V(0, 0), None, 0.0, sway(A=0.5, ph=0)),
        (1.0, 0.0, V(0, 0.5), None, 0.6, sway(A=0.5, ph=1)),
        (1.0, 1.5, V(0, 1.5), 'half', 1.0, sway(lift=0.6, A=0.6, ph=2)),
        (1.0, 3.0, V(0, 3.0), 'closed', 1.2, sway(lift=1.4, W=0.4, A=0.6, ph=3)),
        (1.0, 3.0, V(0, 3.0), 'closed', 1.2, sway(lift=1.6, W=0.4, A=0.5, ph=4)),
        (1.0, 1.5, V(0, 1.0), 'happy', 1.0, sway(lift=-0.8, A=0.8, ph=5)),
        (0.6, 0.0, V(0, -0.5), 'happy', 0.5, sway(lift=-1.4, out=0.6, A=0.9, ph=6)),
        (0.2, 0.0, V(0, 0), None, 0.0, sway(lift=0.5, A=0.7, ph=7)),
    ]
    out = []
    for k, dip, hd, eye, lift, hs in steps:
        o = upper(0, dip*0.6, head=hd + V(0, dip*0.6))
        o['haL'] = V(-4, 3)*k + V(0, dip*0.6); o['haR'] = V(4, 3)*k + V(0, dip*0.6)
        o['elL'] = o['haL']*0.5; o['elR'] = o['haR']*0.5
        o['hip'] = V(0, dip*0.8); o['kL'] = V(-1, dip*0.5); o['kR'] = V(1, dip*0.5)
        d = {'dL2': V(-1.0*lift, -1.6*lift), 'dL1': V(-0.5*lift, -1.0*lift), 'dR1': V(0.5*lift, -1.0*lift), 'dR2': V(1.0*lift, -1.6*lift)}
        g = (0.0, (0.0, dip*0.3), 1.0 - 0.012*dip)
        fr = render(o, g, {'LR': hs}, d, blink=(eye == 'closed'), half=(eye == 'half'), happy=(eye == 'happy'))
        out.append(fr)
    return out

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate),
          ('fly', fly), ('read', read), ('spirit', spirit), ('curtsy', curtsy), ('stop', stop), ('blink', blink)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn(); index[name] = list(range(len(allf), len(allf) + len(fr))); allf += fr
        print(name, index[name])
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save('elementalist_hd.png')
    def gif(fn, seq, dur):
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(allf[i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(fn, save_all=True, append_images=ims[1:], duration=dur, loop=0)
    I = index['idle']; B = index['blink']
    dbl = lambda L: [x for x in L for _ in (0, 1)]
    gif('e_idle.gif', dbl(I) + dbl(I[:5]) + [B[0], B[1], B[2], I[6]] + dbl(I[7:]) + dbl(I), 83)
    gif('e_walk.gif', index['run']*5, 70)
    gif('e_attack.gif', [0, 0, 0] + index['attack'] + [0, 0, 0, 0], 70)
    gif('e_die.gif', [0, 0] + index['die'] + [index['die'][-1]]*6, 90)
    gif('e_special.gif', index['spirit'] + [0, 0] + index['curtsy'] + [0, 0], 160)
    gif('e_misc.gif', index['operate']*2 + index['fly']*3 + index['read'] + index['stop'], 130)
    # 한눈에 보는 판
    cols = 12; rows = (len(allf) + cols - 1)//cols
    sheet = Image.new('RGBA', (cols*F*3, rows*F*3), (40, 38, 46, 255))
    for i, f in enumerate(allf):
        sheet.alpha_composite(Image.fromarray(f).resize((F*3, F*3), Image.NEAREST), ((i % cols)*F*3, (i//cols)*F*3))
    sheet.save('e_sheet.png')
