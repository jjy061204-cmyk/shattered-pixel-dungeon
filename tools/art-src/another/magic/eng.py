# 마도사 마법·기사단장 검격 이펙트 공용 엔진 (12-26, 사용자 요청: 영혼의 마법궁 때처럼 원작 도트 이펙트 느낌으로)
#  원작 도트와 같은 굵기(1배)로 찍음 — 좌표 두 단위 = 게임 한 칸(도트 하나). 크게 그린 밝기판을 칸마다 '평균+가장 밝은 곳'으로 줄여 가는 선도 끊기지 않게 하고(thrower/arcane_fx.py와 같은 방식), 여섯 단 빛깔로 찍음
#  빛깔은 맑고 비침(단마다 불투명도가 다름) → 게임에서 보통 겹치기 + 빛 섞기로 두 번 그림. 돌·칼 같은 물건은 solid로 또렷하게
#  방향이 있는 그림은 돌리지 않고 0~90도를 나눠 따로 찍고 게임에서 뒤집음 (C.rot, spells.py의 dirs)
import math, numpy as np, cv2
cv2.setNumThreads(1)
LAD = dict(
 arcane=['1a78ff', '1f94ff', '30b0ff', '4cccff', '88e8ff', 'e4fbff'], fire=['c81c08', 'e83c0c', 'ff6414', 'ff9428', 'ffcc50', 'fff4c0'],
 ice=['3c94e0', '54b0f0', '74c8fc', '9cdcff', 'c8f0ff', 'f8ffff'], storm=['e09010', 'f4ac14', 'ffc828', 'ffe04c', 'fff290', 'fffde4'],
 earth=['a86420', 'c47c28', 'dc9838', 'f0b450', 'ffd484', 'fff4d0'], steel=['7488ac', '8ca0c0', 'a8b8d4', 'c4d2e8', 'e2ecf8', 'ffffff'],
 wind=['2f5f5c', '47807a', '66a59a', '92c8bc', 'c8eae0', 'f8fffc'], star=['3048d8', '4464f0', '6a8cff', '9cb8ff', 'ffe08c', 'fffdea'],
 eclipse=['4a1488', '6c20b4', '943ce0', 'bc6cf8', 'e0b0ff', 'fdf4ff'], void=['06030a', '100818', '1e0e30', '341a50', '6c34a0', 'd8a0ff'], dust=['37322b', '554d41', '776d5e', '9a8f7c', 'bcb29c', 'e2dac8'], cloud=['1c202a', '2e3442', '464e62', '667086', '8e98ae', 'c0c8da'], sand=['5c4424', '7e6032', 'a27e44', 'c49e58', 'debe7a', 'f4dea6'],
 rock=['2c221c', '4a3c32', '6c5a4a', '8e7862', 'b29a7c', 'd8c8a8'],
 luna=['3c4c8c', '5c70b4', '889cd4', 'b8c8ee', 'e6ecfc', 'fffcec'], sol=['d86808', 'f08c10', 'ffb020', 'ffd040', 'ffec90', 'fffff0'], battle=['a0144c', 'cc2460', 'f04880', 'ff7ca4', 'ffb8cc', 'fff4f6'],
 grand=['8a50d0', 'c070e0', 'f29ac0', 'ffc890', 'fff0b4', 'ffffff'],
 gold=['c88410', 'dc9c18', 'f0b828', 'ffd048', 'ffe88c', 'fffce0'], amber=['e06810', 'f08018', 'fc9c28', 'ffb848', 'ffdc88', 'fff8dc'],
 water=['0c5488', '1074a8', '1c98c4', '40bcd8', '98e2ec', 'f4fffe'], sea=['0c7c90', '159ca8', '28bcba', '58d8cc', 'a4f2e4', 'f0fffb'], moon=['6838d8', '8050ec', '9c70fc', 'b896ff', 'd8c4ff', 'fcf8ff'], blade=['5890cc', '70a8dc', '90c0ec', 'b0d6f8', 'd8eefc', 'ffffff'],
 iron=['2a3448', '4c5c78', '7888a4', 'a4b2c8', 'd0dae8', 'ffffff'], hilt=['4a2c08', '7c500f', 'b07c1c', 'e0ac34', 'fcd868', 'fff8d0'], frost=['285c98', '4484c0', '6cb0e4', '9cd6fa', 'd0f2ff', 'ffffff'])
ALP = (.20, .26, .33, .42, .54, .70); CUT = (.13, .27, .42, .57, .72, .87); LW = 1.45; LMIN = 1.75
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
ease = lambda t, p=2.: 1 - (1 - min(1., max(0., t))) ** p
clamp = lambda t: min(1., max(0., t))
R_ = np.random.RandomState(7).rand(4096); RA = lambda i, s=0: float(R_[(i * 31 + s * 977) % 4096])     # 언제나 같은 '아무 값'
pol = lambda r, a: (r * math.cos(a), r * math.sin(a))
class C:
    def __init__(s, w, h=None, ss=4): s.w, s.h, s.ss = w, h or w, ss; s.v = np.zeros((s.h * ss, s.w * ss), np.float32); s.g = np.zeros((s.h // 2, s.w // 2), np.float32); s.deg = 0.; s.mir = 1.; s.z = 1.; s.o = (s.w / 2, s.h / 2); s.at()
    def at(s, x=0, y=0, rot=0, sx=1., sy=None): s.T = (x, y, rot, sx, sx if sy is None else sy); return s
    def P(s, pts):
        a = np.asarray(pts, float).reshape(-1, 2); x, y, r, sx, sy = s.T; c, d = math.cos(r), math.sin(r); u, v = a[:, 0] * c - a[:, 1] * d, a[:, 0] * d + a[:, 1] * c
        return s._base(u * sx + x, v * sy + y) * s.ss
    def rot(s, deg, mirror=False, ox=None, oy=None): s.deg = math.radians(deg); s.mir = -1. if mirror else 1.; s.o = (s.w / 2 if ox is None else ox, s.h / 2 if oy is None else oy); return s
    def _base(s, u, v):
        """붙잡는 점(o)이 (0,0)인 그림 좌표 → 뒤집고 돌려 칸 좌표로"""
        c, d = math.cos(s.deg), math.sin(s.deg); u, v = u * s.z, v * s.mir * s.z; return np.stack([u * c - v * d + s.o[0], u * d + v * c + s.o[1]], 1)
    def _roi(s, p, m):
        H, W = s.v.shape; x0, y0 = np.floor(p.min(0) - m).astype(int); x1, y1 = np.ceil(p.max(0) + m).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        return None if x1 <= x0 or y1 <= y0 else (x0, y0, x1, y1)
    def _put(s, r, m, b): q = s.v[r[1]:r[3], r[0]:r[2]]; np.maximum(q, m.astype(np.float32) * (b / 255.), out=q)
    def poly(s, pts, b):
        if b <= .02: return s
        p = s.P(pts); r = s._roi(p, 2)
        if r: m = np.zeros((r[3] - r[1], r[2] - r[0]), np.uint8); cv2.fillPoly(m, [np.round((p - r[:2]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); s._put(r, m, b)
        return s
    def line(s, pts, w, b, closed=False):
        if b <= .02 or w <= .05: return s
        k = min(1., .55 + w * .5); w = max(LMIN, w * LW); p = s.P(pts); th = max(1, int(round(w * s.ss))); r = s._roi(p, th + 2)
        if r: m = np.zeros((r[3] - r[1], r[2] - r[0]), np.uint8); cv2.polylines(m, [np.round((p - r[:2]) * 16).astype(np.int32)], closed, 255, th, cv2.LINE_AA, 4); s._put(r, m, b * k)
        return s
    def trail(s, pts, w0, w1, b0, b1):                               # 앞(0)에서 뒤(1)로 굵기와 밝기가 변하는 선
        n = len(pts) - 1
        for i in range(n): u = (i + .5) / n; s.line(pts[i:i + 2], w0 + (w1 - w0) * u, b0 + (b1 - b0) * u)
        return s
    def ring(s, r, w, b, a0=0., a1=2 * math.pi, cx=0, cy=0, n=0):
        if r <= .3 or a1 - a0 < .02: return s
        k = n or max(8, int(r * abs(a1 - a0) / 1.5)); return s.line([(cx + r * math.cos(a0 + (a1 - a0) * i / k), cy + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)], w, b)
    def disc(s, x, y, r, b): return s.poly([(x + r * math.cos(i * .3142), y + r * math.sin(i * .3142)) for i in range(20)], b) if r > .1 else s
    def glow(s, x, y, r, b, p=1.6, sy=1.):                           # 뒤에 아주 옅게 깔리는 빛 (세 단)
        if b <= .02 or r < .5: return s
        q = s.P([(x, y)])[0] / s.ss / 2; Y, X = np.mgrid[0:s.h // 2, 0:s.w // 2]; d = np.hypot((X + .5 - q[0]) / s.T[3], (Y + .5 - q[1]) / s.T[4] / sy) / (r / 2); np.maximum(s.g, (np.clip(1 - d, 0, 1) ** p * b).astype(np.float32), out=s.g)
        return s
    def field(s, v): np.maximum(s.v, v.astype(np.float32), out=s.v); return s
    def grid(s):
        x, y, r, sx, sy = s.T; Y, X = np.mgrid[0:s.h * s.ss, 0:s.w * s.ss]; u, v = (X + .5) / s.ss - s.o[0], (Y + .5) / s.ss - s.o[1]; c, d = math.cos(s.deg), math.sin(s.deg); u, v = (u * c + v * d) / s.z, (-u * d + v * c) * s.mir / s.z
        u, v = (u - x) / sx, (v - y) / sy; c, d = math.cos(-r), math.sin(-r); return u * c - v * d, u * d + v * c
    def spark(s, x, y, R, b, rot=0., w=.16):                         # 네 갈래 별빛
        if R < .3: return s
        p = []
        for i in range(8): r = R if i % 2 == 0 else R * w; a = rot + i * math.pi / 4; p.append((x + r * math.cos(a), y + r * math.sin(a)))
        return s.poly(p, b)
    def star(s, x, y, R, b, rot=0., n=5, inner=.45): return s.poly([(x + (R if i % 2 == 0 else R * inner) * math.cos(rot - math.pi / 2 + i * math.pi / n), y + (R if i % 2 == 0 else R * inner) * math.sin(rot - math.pi / 2 + i * math.pi / n)) for i in range(2 * n)], b)
    def shard(s, x, y, a, L, w, b, back=.45): c, d = math.cos(a), math.sin(a); return s.poly([(x + c * L, y + d * L), (x - d * w, y + c * w), (x - c * L * back, y - d * L * back), (x + d * w, y - c * w)], b) if L > .2 else s
    def moon(s, R, wd, a0, a1, b, cx=0, cy=0, tail=.35, skew=.62):    # 초승달 참격: a0 꼬리 → a1 머리, 바깥 날이 밝음
        n = 26
        if abs(a1 - a0) < .04 or wd <= .1: return s
        for k, (f, q) in enumerate(((1., .42), (.72, .62), (.42, .82), (.2, 1.))):
            o, i_ = [], []
            for i in range(n + 1):
                u = i / n; th = wd * f * math.sin(math.pi * min(1, u ** (1 / skew) * .97 + .015)) ** .8; a = a0 + (a1 - a0) * u; o.append((cx + R * math.cos(a), cy + R * math.sin(a))); i_.append((cx + (R - th) * math.cos(a), cy + (R - th) * math.sin(a)))
            for i in range(n): u = (i + .5) / n; s.poly([o[i], o[i + 1], i_[i + 1], i_[i]], b * q * (tail + (1 - tail) * u ** .7))
        return s
    def level(s):
        q = s.ss * 2; v = s.v.reshape(s.h // 2, q, s.w // 2, q); m = v.mean((1, 3)) * .52 + v.max((1, 3)) * .48; return np.where((v > .08).mean((1, 3)) < .26, 0, m)
    def out(s, lad, k=1., solid=False):
        v = s.level(); o = np.zeros((s.h // 2, s.w // 2, 4), np.uint8); L = LAD[lad] if isinstance(lad, str) else lad
        for i in range(6): o[v >= CUT[i]] = hx(L[i]) + (int(255 * (.94 * min(1, k) if solid else min(1, ALP[i] * k))),)
        if s.g.max() > .02: g = np.ceil(np.clip(s.g - .1, 0, 1) * 3) / 3; m = np.zeros_like(o); m[..., :3] = hx(L[1]); m[..., 3] = g * 44 * k; o = np.where(o[..., 3:] > 0, o, m)
        return o
def over(a, b):
    """b를 a 위에"""
    A, B = a.astype(float), b.astype(float); bA = B[..., 3:] / 255; aA = A[..., 3:] / 255; oA = bA + aA * (1 - bA); o = np.zeros_like(A); m = oA[..., 0] > 0
    o[..., :3] = np.where(oA > 0, (B[..., :3] * bA + A[..., :3] * aA * (1 - bA)) / np.maximum(oA, 1e-6), 0); o[..., 3:] = oA * 255; return np.round(o).astype(np.uint8)
# ── 룬 글자: 가로 -1~1 · 세로 -1.6~1.6의 획
GLY = [[[(0, -1.6), (0, 1.6)], [(0, -1.4), (1, -.4)], [(0, 0), (1, -.9)]], [[(-.8, 1.6), (-.8, -1.6), (.8, -.4), (-.8, .5)]], [[(-.9, -1.6), (.9, 1.6)], [(.9, -1.6), (-.9, 1.6)]],
       [[(0, 1.6), (0, -1.6)], [(-1, -.6), (0, -1.6), (1, -.6)]], [[(-.8, -1.6), (-.8, 1.6)], [(.8, -1.6), (.8, 1.6)], [(-.8, -.5), (.8, .5)]], [[(.8, -1.6), (-.7, 0), (.8, 1.6)]],
       [[(-.8, 1.6), (-.8, -1.6), (.8, -.8), (.8, 1.6)]], [[(0, -1.6), (.9, 0), (0, 1.6), (-.9, 0), (0, -1.6)]], [[(0, -1.6), (0, 1.6)], [(-.9, .3), (.9, -.7)]], [[(-.8, -1.6), (.8, -.6), (-.8, .5), (.8, 1.6)]]]
def glyph(c, k, x, y, s, a, b, w=.8):
    """작은 룬은 두세 칸짜리 획으로"""
    if s < 3.4:
        p, q = math.cos(a), math.sin(a); z = 2.1; f = lambda u, v: (x + u * p - v * q, y + u * q + v * p); c.line([f(0, -z), f(0, z)], 1., b)
        if k % 3 == 0: c.line([f(0, -z), f(z, -z * .2)], 1., b)
        elif k % 3 == 1: c.line([f(-z, z * .4), f(z, z * .4)], 1., b * .9)
        return
    p, q = math.cos(a), math.sin(a)
    for st in GLY[k % len(GLY)]: c.line([(x + (u * p - v * q) * s, y + (u * q + v * p) * s) for u, v in st], w, b)
def bolt(p, q, seed, amp=.16, depth=4):
    """들쭉날쭉한 번개 길"""
    L = [p, q]; r = np.random.RandomState(seed); d = math.hypot(q[0] - p[0], q[1] - p[1]) * amp
    for _ in range(depth):
        M = [L[0]]
        for a, b in zip(L, L[1:]): nx, ny = -(b[1] - a[1]), b[0] - a[0]; n = math.hypot(nx, ny) or 1; k = (r.rand() - .5) * 2 * d; M += [((a[0] + b[0]) / 2 + nx / n * k, (a[1] + b[1]) / 2 + ny / n * k), b]
        L = M; d *= .52
    return L
def zap(c, p, q, seed, w=1.6, b=1., amp=.16, forks=2, glow=.42):
    L = bolt(p, q, seed, amp); c.line(L, w * 3.4, b * glow); c.line(L, w * 1.9, b * .66); c.line(L, w * .9, b); r = np.random.RandomState(seed + 5)
    for i in range(forks):
        k = r.randint(3, len(L) - 3); a = math.atan2(q[1] - p[1], q[0] - p[0]) + (r.rand() - .5) * 2.2; l = math.hypot(q[0] - p[0], q[1] - p[1]) * (.16 + .16 * r.rand()); F = bolt(L[k], (L[k][0] + math.cos(a) * l, L[k][1] + math.sin(a) * l), seed + 9 + i, .22, 3); c.line(F, w * 1.6, b * .4); c.line(F, w * .7, b * .8)
def burst(c, t, n, r0, r1, L, w, b, seed=0, spin=0., p=2.2, kind='shard'):
    """사방으로 튀는 조각·빛"""
    f = 1 - t
    for i in range(n):
        a = (i + .7 * RA(i, seed)) / n * 2 * math.pi + spin * t; d = r0 + (r1 - r0) * (.6 + .4 * RA(i, seed + 1)) * ease(t, p); z = (.6 + .4 * RA(i, seed + 2))
        x, y = pol(d, a)
        if kind == 'shard': c.shard(x, y, a, L * z * f ** .6, w * z * f ** .6, b * f ** .35)
        elif kind == 'spark': c.spark(x, y, L * z * f ** .5 * (1 if (i + int(t * 12)) % 3 else .55), b * f ** .3)
        else: c.disc(x, y, w * z * f ** .5, b * f ** .4)
def motes(c, t, n, R, up, b, seed=0, sz=.9):
    """떠오르는 빛가루"""
    for i in range(n):
        q = (t + RA(i, seed)) % 1; a = RA(i, seed + 1) * 2 * math.pi; r = R * math.sqrt(RA(i, seed + 2)); x, y = r * math.cos(a) + 2 * math.sin(q * 5 + i), r * math.sin(a) - up * q; z = math.sin(math.pi * q)
        c.spark(x, y, 2.6 * z, b * z) if i % 4 == 0 else c.disc(x, y, sz * (.5 + .5 * z), b * z * .85)
def flame(c, x, y, h, w, sway, b):
    """갈래진 불길 한 자락: (x, y)에서 위로"""
    for k, q in ((1., .42), (.72, .64), (.46, .84), (.24, 1.)):
        H, W = h * (.35 + .65 * k), w * k; L, R = [], []
        for i in range(9): u = i / 8; wd = W * math.sin(math.pi * min(1, .32 + .68 * u)) * (1 - u) ** .25; cx = x + sway * u * u + math.sin(u * 4.2 + sway) * w * .16 * u; L.append((cx - wd, y - H * u)); R.append((cx + wd, y - H * u))
        c.poly(L + R[::-1], b * q)

def _noise(n=256, seed=3):
    r = np.random.RandomState(seed); o = np.zeros((n, n), np.float32); w = 0
    for k, a in ((8, 1.), (16, .6), (32, .36), (64, .2)): g = r.rand(k, k).astype(np.float32); g = np.pad(g, 2, mode='wrap'); z = cv2.resize(g, None, fx=n // k, fy=n // k, interpolation=cv2.INTER_CUBIC); q = 2 * (n // k); o += a * z[q:q + n, q:q + n]; w += a
    o /= w; return (o - o.min()) / (o.max() - o.min())
NZ = _noise()
def nz(x, y):
    """이어지는 구름결 (한 바퀴 = 1)"""
    n = 256; x, y = (x % 1) * n, (y % 1) * n; i, j = x.astype(int) % n, y.astype(int) % n; u, v = x - np.floor(x), y - np.floor(y); a, b = (i + 1) % n, (j + 1) % n; return (NZ[j, i] * (1 - u) + NZ[j, a] * u) * (1 - v) + (NZ[b, i] * (1 - u) + NZ[b, a] * u) * v
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
# ── 그림마다 함께 쓰는 것
TAU = 2 * math.pi
def like(c): e = C(c.w, c.h, c.ss); e.deg, e.mir, e.z, e.o = c.deg, c.mir, c.z, c.o; return e
SOLID = ('rock', 'hilt', 'iron', 'frost', 'dust', 'void', 'cloud', 'sand')
def two(c, lad1, k1, draw2, lad2, k2=1.): e = like(c); draw2(e); return over(c.out(lad1, k1), e.out(lad2, k2, lad2 in SOLID))
def crystal(c, x, y, a, L, w, b):
    """면이 나뉜 얼음 결정"""
    if L < 1: return
    p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); c.poly([T(L, 0), T(L * .68, w), T(0, w * .7), T(0, 0)], b * .40); c.poly([T(L, 0), T(L * .68, -w), T(0, -w * .7), T(0, 0)], b * .70); c.line([T(0, 0), T(L, 0)], .6, b); c.line([T(L * .68, w), T(L, 0), T(L * .68, -w)], .6, b * .95)
def stone(c, x, y, r, rot, b=1., n=8, seed=0):
    V = [(r * (.82 + .3 * RA(j, seed)) * math.cos(rot + j * TAU / n), r * (.82 + .3 * RA(j, seed)) * math.sin(rot + j * TAU / n)) for j in range(n)]; c.poly([(x + u, y + v) for u, v in V], .3 * b)
    for j in range(n):                                                                    # 모서리마다 면을 나눠 왼쪽 위에서 빛을 받음
        p, q = V[j], V[(j + 1) % n]; m = (p[0] + q[0] - p[1] * 0, p[1] + q[1]); l = -(m[0] + m[1]) / (math.hypot(*m) or 1) * .7; c.poly([(x + p[0], y + p[1]), (x + q[0], y + q[1]), (x + q[0] * .45, y + q[1] * .45), (x + p[0] * .45, y + p[1] * .45)], b * (.44 + .34 * l))
