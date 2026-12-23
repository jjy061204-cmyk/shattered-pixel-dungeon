# 4성 소환수 정밀 도트 엔진 (12-22 밤)
#  - 부위를 칸 좌표의 곡선 모양(다각형·굵기 있는 팔다리·깃털)으로 적고, 8배 크기에서 입체 명암을 계산한 뒤
#    칸마다 가장 많이 덮은 부위 하나를 골라 7단 빛깔 사다리로 딱딱하게 찍음 → 번짐 없는 도트
#  - 동작은 관절(변환)을 바꿔 장마다 처음부터 다시 찍으므로 그림을 돌릴 때 생기는 깨짐이 없음
#  - 얼굴은 글자 격자(stamp)로 한 칸씩 손으로 찍음
import math
import numpy as np, cv2
from PIL import Image
S = 8

def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def ramp(*c): return [hx(x) for x in c]     # 외곽선, 아주 짙음, 그늘, 바탕, 밝음, 빛, 반짝

def cr(pts, closed=True, n=10):
    # Catmull-Rom 곡선. 점에 세 번째 값 's'가 있으면 그 점은 뾰족하게
    P = [(p[0], p[1]) for p in pts]; sh = [len(p) > 2 and p[2] == 's' for p in pts]
    N = len(P); out = []
    rng = range(N if closed else N - 1)
    for i in rng:
        p1, p2 = P[i], P[(i+1) % N]
        p0 = P[(i-1) % N] if (closed or i > 0) else p1
        p3 = P[(i+2) % N] if (closed or i + 2 < N) else p2
        if sh[i]: p0 = p1
        if sh[(i+1) % N]: p3 = p2
        for k in range(n):
            t = k / n; t2 = t*t; t3 = t2*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    if not closed: out.append(P[-1])
    return out

def cr_r(pts, n=6):
    # 굵기 있는 곡선 (x, y, r)
    c = cr([(p[0], p[1]) for p in pts], closed=False, n=n)
    r = []
    for i in range(len(pts) - 1):
        for k in range(n):
            t = k / n; t = t
            r.append(pts[i][2]*(1-t) + pts[i+1][2]*t)
    r.append(pts[-1][2])
    return [(x, y, q) for (x, y), q in zip(c, r)]

class At:
    def __init__(self, c, m): self.c, self.m = c, m
    def __enter__(self): self.old = self.c.T; self.c.T = self.old @ self.m; return self.c
    def __exit__(self, *a): self.c.T = self.old

PX, PY = 16, 18      # 둘레 여유 (휘두르는 무기·이펙트가 잘리지 않게, 시트로 묶을 때 다시 잘라 냄)
class Canvas:
    L = np.array([-0.46, -0.72, 0.52]); L = L / np.linalg.norm(L)
    def __init__(self, W, H):
        W += 2*PX; H += PY
        self.W, self.H = W, H
        self.pid = np.zeros((H*S, W*S), np.int32)
        self.lum = np.zeros((H*S, W*S), np.float32)
        self.parts = [None]
        self.T = np.eye(3)
        self.stamps = []
        self.glow = []
        yy, xx = np.mgrid[0:H*S, 0:W*S].astype(np.float32)
        self.xx, self.yy = (xx + 0.5) / S - PX, (yy + 0.5) / S - PY
        self.last = None; self.lastpid = 0

    # ── 관절 변환: 옮기기·돌리기(도, 시계 방향 +)·늘이기, 축 (px, py)
    def at(self, dx=0, dy=0, rot=0, px=0, py=0, sx=1, sy=1):
        a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
        A = np.array([[1, 0, px+dx], [0, 1, py+dy], [0, 0, 1.0]])
        R = np.array([[ca*sx, -sa*sy, 0], [sa*sx, ca*sy, 0], [0, 0, 1.0]])
        B = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1.0]])
        return At(self, A @ R @ B)
    def tp(self, x, y):
        v = self.T @ np.array([x, y, 1.0]); return v[0] + PX, v[1] + PY

    def _fill(self, polys):
        m = np.zeros((self.H*S, self.W*S), np.uint8)
        for p in polys:
            q = np.array([self.tp(x, y) for x, y in p]) * S * 16
            cv2.fillPoly(m, [np.round(q - 8).astype(np.int32)], 1, shift=4)
        return m

    # ── 모양
    def poly(self, pts, mat, smooth=True, **k):
        return self._put(self._fill([cr(pts) if smooth else [(p[0], p[1]) for p in pts]]), mat, **k)
    def limb(self, pts, mat, n=6, **k):
        c = cr_r(pts, n) if len(pts) > 1 else [pts[0], pts[0]]
        polys = []
        for (x0, y0, r0), (x1, y1, r1) in zip(c[:-1], c[1:]):
            P = [(x0 + r0*math.cos(a), y0 + r0*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20, endpoint=False)]
            P += [(x1 + r1*math.cos(a), y1 + r1*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20, endpoint=False)]
            polys.append([tuple(v[0]) for v in cv2.convexHull(np.array(P, np.float32))])
        return self._put(self._fill(polys), mat, **k)
    def ell(self, cx, cy, rx, ry, mat, ang=0, **k):
        a0 = math.radians(ang); P = []
        for a in np.linspace(0, 2*math.pi, 40, endpoint=False):
            u, v = rx*math.cos(a), ry*math.sin(a)
            P.append((cx + u*math.cos(a0) - v*math.sin(a0), cy + u*math.sin(a0) + v*math.cos(a0)))
        return self._put(self._fill([P]), mat, **k)
    def feather(self, x, y, ang, ln, wd, mat, tip=None, curve=0.0, shaft=True, tk=.68, **k):
        # 깃털 하나: (x,y)에서 ang 방향으로. tip: 끝 빛깔 재질
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        def P(t, s): return (x + ux*ln*t + nx*(s*wd + curve*ln*t*t), y + uy*ln*t + ny*(s*wd + curve*ln*t*t))
        k.setdefault('R', wd); k.setdefault('shadow', 0.16)
        self.poly([P(0, -.35), P(.35, -.85), P(.75, -.95), P(1, -.15) + ('s',), P(.8, .75), P(.4, .9), P(0, .4)], mat, **k)
        if tip is not None:
            self.poly([P(tk, -1.3), P(1.1, -1.2), P(1.1, 1.2), P(tk+.08, 1.3), P(tk+.02, 0)], tip, clip=True, R=wd, line=False, shadow=0)
        if shaft:
            self.line([P(.08, 0.05), P(.5, 0.02), P(.85, 0)], .22, +0.22)

    # ── 바로 앞 부위 위의 무늬: 밝히거나(+) 어둡히는(-) 선·덩어리
    def line(self, pts, w, dl, soft=False):
        if len(pts[0]) == 2: pts = [(x, y, w) for x, y in pts]
        if not soft: pts = [(x, y, max(r, .3) * 1.35) for x, y, r in pts]
        c = cr_r(pts, 6); polys = []
        for (x0, y0, r0), (x1, y1, r1) in zip(c[:-1], c[1:]):
            d = math.hypot(x1-x0, y1-y0) + 1e-6; nx, ny = -(y1-y0)/d, (x1-x0)/d
            polys.append([(x0+nx*r0, y0+ny*r0), (x1+nx*r1, y1+ny*r1), (x1-nx*r1, y1-ny*r1), (x0-nx*r0, y0-ny*r0)])
        self._mod(self._fill(polys), dl, soft)
    def blob(self, pts, dl, soft=True):
        self._mod(self._fill([cr(pts)]), dl, soft)
    def _mod(self, m, dl, soft):
        m = m.astype(np.float32)
        if soft: m = cv2.GaussianBlur(m, (0, 0), S*0.6)
        self.lum += np.where((self.last > 0) & (self.pid == self.lastpid), m*dl, 0)

    def _put(self, m, mat, R=3.0, pat=None, lb=0.0, line=True, shadow=0.22, flat=None, w=1.0, clip=False, gain=1.0, under=False, amb=None, glow=False):
        if clip: m = m & (self.last > 0)
        if under: m = m & (self.pid == 0)
        if not m.any(): self.last = m if not clip else self.last; return m
        ys, xs = np.where(m); pad = 3*S
        y0, y1 = max(0, ys.min()-pad), min(m.shape[0], ys.max()+pad+1); x0, x1 = max(0, xs.min()-pad), min(m.shape[1], xs.max()+pad+1)
        sub = m[y0:y1, x0:x1]
        # 이 부위가 아래 것에 드리우는 그늘
        if shadow > 0:
            sh = cv2.GaussianBlur(np.roll(np.roll(sub.astype(np.float32), int(1.1*S), 0), int(0.5*S), 1), (0, 0), S*0.75)
            self.lum[y0:y1, x0:x1] -= sh * shadow * (sub == 0)
        if flat is not None:
            l = np.full(sub.shape, flat, np.float32)
        else:
            pm = np.pad(sub, 2)
            d = cv2.distanceTransform(pm, cv2.DIST_L2, 5)[2:-2, 2:-2] / S
            q = np.clip(d / R, 0, 1); h = np.sqrt(np.clip(1 - (1-q)**2, 0, 1)) * R
            h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), max(0.8, R*0.22*S))
            gy, gx = np.gradient(h * S); gx, gy = gx/1.0, gy/1.0
            nz = 1.0 / np.sqrt(gx*gx + gy*gy + 1)
            nl = (-gx*self.L[0] - gy*self.L[1] + self.L[2]) * nz
            l = 0.50 + gain * 0.55 * (nl - 0.50)
        l = l + lb
        if pat is not None:
            Ti = np.linalg.inv(self.T); X, Y = self.xx[y0:y1, x0:x1], self.yy[y0:y1, x0:x1]
            l = l + pat(Ti[0, 0]*X + Ti[0, 1]*Y + Ti[0, 2], Ti[1, 0]*X + Ti[1, 1]*Y + Ti[1, 2])
        i = len(self.parts); self.parts.append(dict(mat=mat, line=line, w=w, glow=glow, flat=flat is not None))
        b = sub > 0
        self.pid[y0:y1, x0:x1][b] = i
        self.lum[y0:y1, x0:x1][b] = l[b]
        if not clip: self.last = m; self.lastpid = i
        return m

    # ── 글자 격자 도장 (칸 단위). pos는 변환을 거친 뒤 칸에 맞춤
    def stamp(self, x, y, grid, pal, flip=False):
        X, Y = self.tp(x, y); self.stamps.append((int(math.floor(X+.5)), int(math.floor(Y+.5)), grid, pal, flip))

    # ── 칸으로 줄여 찍기
    def render(self, M, outline=True, tidy=True):
        H, W = self.H, self.W
        n = len(self.parts); best = np.zeros((H, W)); bi = np.zeros((H, W), int); cov = np.zeros((H, W)); bl = np.zeros((H, W))
        for i in range(1, n):
            m = (self.pid == i)
            if not m.any(): continue
            c = m.reshape(H, S, W, S).sum((1, 3)).astype(float)
            s = np.where(m, self.lum, 0).reshape(H, S, W, S).sum((1, 3))
            cov += c; ww = c * self.parts[i]['w']; up = ww > best
            best[up] = ww[up]; bi[up] = i; bl[up] = (s[up] / np.maximum(c[up], 1))
        on = cov >= S*S*0.42
        bi[~on] = 0
        th = np.array([0.20, 0.36, 0.545, 0.70, 0.85])   # 1..6단 경계
        tone = np.digitize(bl, th) + 1
        # 외톨이 칸 정리: 같은 부위 이웃 넷 가운데 셋 이상이 같은 단이면 따라감
        if tidy:
            t2 = tone.copy()
            for y in range(1, H-1):
                for x in range(1, W-1):
                    if not on[y, x]: continue
                    nb = [tone[y+dy, x+dx] for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)) if bi[y+dy, x+dx] == bi[y, x]]
                    if len(nb) >= 3 and tone[y, x] not in nb:
                        t2[y, x] = max(set(nb), key=nb.count)
            tone = t2
        # 부위 경계: 위에 얹힌 부위 옆의 아래 부위 칸을 두 단 어둡게
        dark = np.zeros((H, W), int)
        for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
            nb = np.roll(np.roll(bi, dy, 0), dx, 1)
            up = (nb > bi) & (bi > 0)
            for y, x in zip(*np.where(up)):
                if self.parts[nb[y, x]]['line'] and not self.parts[bi[y, x]]['flat']: dark[y, x] = 2
        tone = np.maximum(1, tone - dark)
        out = np.zeros((H, W, 4), np.uint8)
        for y, x in zip(*np.where(on)):
            c = M[self.parts[bi[y, x]]['mat']]; out[y, x, :3] = c[min(tone[y, x], len(c)-1)]; out[y, x, 3] = 255
        ax = out[..., 3] > 0
        for (X, Y, g, pal, fl) in self.stamps:
            for j, row in enumerate(g):
                if fl: row = row[::-1]
                for i, ch in enumerate(row):
                    if ch in '. ': continue
                    yy, xx = Y + j, X + i
                    if 0 <= yy < H and 0 <= xx < W: out[yy, xx, :3] = pal[ch]; out[yy, xx, 3] = 255; bi[yy, xx] = max(1, bi[yy, xx])
        if outline:
            a = out[..., 3] > 0; o2 = out.copy()
            for y in range(H):
                for x in range(W):
                    if a[y, x]: continue
                    cand = [(y+dy, x+dx) for dx, dy in ((0,1),(0,-1),(1,0),(-1,0)) if 0 <= y+dy < H and 0 <= x+dx < W and a[y+dy, x+dx]]
                    cand = [q for q in cand if not self.parts[bi[q]]['glow']]
                    if cand:
                        q = cand[0]; o2[y, x, :3] = M[self.parts[bi[q]]['mat']][0]; o2[y, x, 3] = 255
            out = o2
        al = M.get('_alpha')          # 반투명 재질 (슬라임): 재질 이름 → 투명도, 외곽선은 그대로 진하게
        if al:
            for y, x in zip(*np.where(on)):
                v = al.get(self.parts[bi[y, x]]['mat'])
                if v and out[y, x, 3] == 255 and tone[y, x] > 1: out[y, x, 3] = v
        return out

# ── 무늬
def _h(i): return (np.sin(i*127.1 + 3.7) * 43758.5453) % 1.0
def fur(ang=90, k=1.0, amp=0.16, ln=3.2, wd=1.1):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def f(x, y):
        u = (x*ca + y*sa) / ln * k; v = (-x*sa + y*ca) / wd * k
        i = np.floor(v); u2 = u + _h(i)*3.0; j = np.floor(u2); t = u2 - j
        return ((_h(i*1.7 + j*5.3) - 0.5) * (1 - 0.6*t)) * 2 * amp
    return f
def scallop(s=3.0, amp=0.26, ang=90):
    # 칸이 또렷한 비늘·깃 무늬: 줄마다 엇갈린 반달
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def f(x, y):
        u = (x*ca + y*sa) / s; v = (-x*sa + y*ca) / (s*1.05)
        j = np.floor(u); vv = v + 0.5*(j % 2); i = np.floor(vv)
        du, dv = u - j, vv - i - 0.5
        e = du - 0.95*np.sqrt(np.clip(1 - (2*dv)**2, 0, 1))
        return np.where(e > -0.12, -amp, np.where(e > -0.45, amp*0.55, 0.0))
    return f
def scales(s=2.2, amp=0.2, ang=90):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def f(x, y):
        u = (x*ca + y*sa) / s; v = (-x*sa + y*ca) / s
        j = np.floor(u); vv = v + 0.5*(j % 2); i = np.floor(vv)
        du, dv = u - j, vv - i - 0.5
        r = np.sqrt((du*0.9)**2 + (dv*1.15)**2)
        return np.where(r > 0.80, -amp, amp*(0.55 - r))
    return f
def folds(pts, amp=0.18, k=1.0):
    # pts = (꼭지 x, y): 거기서 부챗살로 퍼지는 천 주름
    px, py = pts
    def f(x, y):
        a = np.arctan2(x - px, y - py); r = np.hypot(x-px, y-py)
        return amp * np.sin(a * 14 * k + np.sin(r*0.25)*0.6) * np.clip(r/12, 0.15, 1)
    return f
def noise(amp=0.12, s=2.0, seed=0):
    def f(x, y):
        i, j = np.floor(x/s + seed), np.floor(y/s)
        return (_h(i*1.37 + j*7.91) - 0.5)*2*amp
    return f
def grad(x0, y0, x1, y1, a, b):
    d2 = (x1-x0)**2 + (y1-y0)**2
    return lambda x, y: a + (b-a)*np.clip(((x-x0)*(x1-x0) + (y-y0)*(y1-y0))/d2, 0, 1)
def add(*fs): return lambda x, y: sum(f(x, y) for f in fs)

def big(a, k=10, bg=(58, 54, 66)):
    im = Image.fromarray(a).resize((a.shape[1]*k, a.shape[0]*k), 0)
    b = Image.new('RGBA', im.size, bg + (255,)); b.alpha_composite(im); return b
