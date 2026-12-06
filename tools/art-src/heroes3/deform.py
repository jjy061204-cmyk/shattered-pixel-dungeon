# 세밀한 도트 영웅 동작 2: 부위를 딱딱하게 통째로 옮기지 않고, 부드러운 '휨 지도'로 그림을 조금씩 휘어 움직임
#  - 부위 마스크를 흐리게 퍼뜨린 무게로 섞어서, 경계가 찢어지거나 덩어리가 따로 노는 일이 없음
#  - 머리카락·코트 자락은 뿌리에서 0, 끝으로 갈수록 크게 → 흩날리고 휘는 느낌
#  - 다리는 엉덩이에서 0, 발로 갈수록 크게 → 무릎이 굽는 느낌
#  - 몸 기울기는 발에서 0, 머리로 갈수록 크게 → 몸 전체가 앞으로 숙거나 젖힘
#  - 칸마다 옮길 거리를 반올림해 원본 칸을 그대로 가져옴(색을 섞지 않음)
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

F = 64
YY, XX = np.mgrid[0:F, 0:F].astype(float)
RING = (16, 10, 18)

def smooth(a, lo, hi):
    """a가 lo→hi로 갈 때 0→1 (부드럽게)"""
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)

def soft(mask, s=1.2):
    m = ndi.gaussian_filter(mask.astype(float), s)
    return np.clip(m / max(m.max(), 1e-6), 0, 1)

def ring(a, color=None):
    color = color or RING
    al = a[..., 3] >= 200
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = tuple(color) + (255,); return a

def put(img, x, y, c, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F:
        if a >= 255 or img[y, x, 3] == 0:
            img[y, x, :3] = c; img[y, x, 3] = 255 if a >= 255 else max(int(img[y, x, 3]), a)
        else:
            k = a / 255
            img[y, x, :3] = [int(img[y, x, i] * (1 - k) + c[i] * k) for i in range(3)]

def spark(img, cx, cy, r=2, c=(255, 240, 180)):
    put(img, cx, cy, (255, 255, 255))
    for d in range(1, r + 1):
        cc = (255, 255, 255) if d == 1 and r > 1 else c
        for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(img, cx + sx * d, cy + sy * d, cc)

class Body:
    def __init__(self, base, regions, eyes=None, hide=None, ytop=7, yhip=47, yfeet=63, line=RING):
        """regions: {이름: (마스크, 뿌리y, 끝y)} — 끝으로 갈수록 크게 움직임 (뿌리y=끝y면 통째로)"""
        self.base = base; self.A = base[..., 3] > 0
        self.eyes = eyes; self.line = line
        self.ytop, self.yhip, self.yfeet = ytop, yhip, yfeet
        self.R = {}
        for n, (m, r0, r1) in regions.items():
            w = soft(m & self.A)
            if r1 != r0:
                g = np.clip((YY - r0) / (r1 - r0), 0, 1) if r1 > r0 else np.clip((r0 - YY) / (r0 - r1), 0, 1)
                w = w * (0.15 + 0.85 * g)
            self.R[n] = w
        self.hide = hide
        if hide is not None and hide.any():     # 손에 든 소품을 감췄을 때 비는 자리를 둘레 색으로 메운 밑그림
            b = base.copy(); keep = self.A & ~hide
            _, (iy, ix) = ndi.distance_transform_edt(~keep, return_indices=True)
            fill = hide & self.A
            b[fill] = base[iy[fill], ix[fill]]
            self.base_hidden = b
        else:
            self.base_hidden = base
        self.frames = []

    # ── 휨 지도 만들기 ──
    def field(self, lean=0.0, bob=0.0, squash=0.0, parts=None, shift=(0, 0)):
        """lean: 머리 꼭대기가 앞(+x)으로 기우는 칸 수 (발은 그대로)
        bob: 윗몸이 내려앉는 칸 수 (엉덩이 위는 통째로, 다리 쪽으로 갈수록 0 → 무릎이 굽음)
        squash: 무릎을 굽혀 윗몸이 내려앉는 칸 수 (다리만 눌림)
        parts: {부위: (dx, dy)} 부위 무게만큼 더함, shift: 전체 이동"""
        dx = np.zeros((F, F)); dy = np.zeros((F, F))
        # 기울기: 발에서 0, 목(턱 아래)까지 커지고, 머리는 통째로 (얼굴이 비틀리지 않게)
        dx += lean * smooth(self.yfeet - np.maximum(YY, 30), 0, self.yfeet - 30)
        dy += bob * smooth(self.yhip + 6 - YY, 0, 10)
        # 무릎 굽히기: 엉덩이 위는 통째로 내려앉고, 다리만 발 쪽으로 눌림 (머리는 찌그러지지 않음)
        dy += squash * np.clip((self.yfeet - YY) / (self.yfeet - self.yhip), 0, 1)
        for n, (px, py) in (parts or {}).items():
            if n in self.R:
                dx += px * self.R[n]; dy += py * self.R[n]
        dx += shift[0]; dy += shift[1]
        return dx, dy

    def warp(self, dx, dy, eye=None, hide=False, extra=None, under=None, flip=False):
        src = self.base_hidden if hide else self.base
        if eye and self.eyes: src = self.eyes(src.copy(), eye)
        # np.round는 .5를 짝수로 보내서 칸이 두 번씩 찍힘 → 항상 같은 쪽으로 반올림
        sx = np.floor(XX - dx + 0.5).astype(int); sy = np.floor(YY - dy + 0.5).astype(int)
        ok = (sx >= 0) & (sx < F) & (sy >= 0) & (sy < F)
        out = np.zeros((F, F, 4), np.uint8)
        out[ok] = src[sy[ok], sx[ok]]
        if under:
            u = np.zeros((F, F, 4), np.uint8); under(u)
            m = (out[..., 3] == 0) & (u[..., 3] > 0); out[m] = u[m]
        if extra: extra(out)
        if flip: out = out[:, ::-1].copy()
        return out

    def at(self, dx, dy, x, y):
        """밑그림의 한 점이 휜 뒤에 놓이는 자리 (소품을 손에 붙여 그릴 때)"""
        xi, yi = int(np.clip(round(x), 0, F - 1)), int(np.clip(round(y), 0, F - 1))
        return x + dx[yi, xi], y + dy[yi, xi]

    def add(self, img):
        self.frames.append(ring(img, self.line)); return len(self.frames) - 1

    def frame(self, eye=None, hide=False, extra=None, under=None, flip=False, **kw):
        dx, dy = self.field(**kw)
        return self.add(self.warp(dx, dy, eye=eye, hide=hide, extra=(lambda o: extra(o, dx, dy)) if extra else None,
                                  under=under, flip=flip))

    def sheet(self, cols=None):
        n = len(self.frames)
        if cols is None:
            s = np.zeros((F, F * n, 4), np.uint8)
            for i, f in enumerate(self.frames): s[:, i * F:(i + 1) * F] = f
        else:
            rows = (n + cols - 1) // cols
            s = np.zeros((F * rows, F * cols, 4), np.uint8)
            for i, f in enumerate(self.frames): s[(i // cols) * F:(i // cols + 1) * F, (i % cols) * F:(i % cols + 1) * F] = f
        return Image.fromarray(s)

    # ── 공용 동작 ──
    def idle(self, trail=(), extra=None):
        """숨쉬기 8장: 내쉴 때 윗몸이 1칸 내려앉고(허리에서 부드럽게), 머리는 반 박자 늦게.
        trail: 끝이 산들거리는 부위(머리카락·자락) — 부위마다 위상을 조금씩 늦춤"""
        ids, fields = [], []
        for t in range(8):
            p = 2 * np.pi * t / 8
            b = 0.5 + 0.55 * np.sin(p)            # 0~1 사이 부드럽게 → 반올림하면 1칸 내려앉음
            parts = {'head': (0, 0.55 * np.sin(p - 0.8) + 0.45 - b)}
            for k, n in enumerate(trail):
                parts[n] = (0.9 * np.sin(p - 1.2 - 0.5 * k), 0.4 * np.sin(p - 0.6 - 0.5 * k))
            kw = dict(bob=b, parts=parts)
            fields.append(kw)
            ids.append(self.frame(extra=(lambda o, dx, dy, t=t: extra(o, dx, dy, t)) if extra else None, **kw))
        return ids, fields

    def blink(self, kw, extra=None):
        return [self.frame(eye=e, extra=extra, **kw) for e in ('half', 'closed', 'half')]

    def walk(self, trail=(), swing=None, extra=None, lean=1.2):
        """걸음 8장 (진행 방향 = 오른쪽): 몸이 앞으로 1칸 남짓 숙고, 디딜 때마다 1칸 내려앉음.
        다리는 엉덩이에서 휘어 발끝이 앞뒤로 1~2칸 오가고, 앞으로 나가는 발은 2칸 들림.
        머리카락·자락은 뒤로 날리며 펄럭이고, swing 부위(손·소품)는 다리와 반대로 흔들림"""
        ids = []
        for t in range(8):
            p = 2 * np.pi * t / 8
            xl = 1.6 * np.sin(p); xr = -xl
            ll = 2.2 * max(0.0, np.cos(p)) ; lr = 2.2 * max(0.0, -np.cos(p))
            down = 1.0 if t in (1, 5) else (0.4 if t in (0, 4) else 0.0)
            parts = {'legL': (xl, -ll), 'legR': (xr, -lr), 'head': (0.4, 0.5 * np.sin(2 * p - 1.0))}
            for k, n in enumerate(trail):
                parts[n] = (-1.6 - 0.8 * np.sin(2 * p + 0.6 * k), 0.6 * np.sin(2 * p - 0.5 - 0.6 * k))
            for n, s in (swing or {}).items():
                parts[n] = (s * -np.sin(p), 0.5 * abs(np.sin(p)))
            ids.append(self.frame(extra=(lambda o, dx, dy, t=t: extra(o, dx, dy, t)) if extra else None,
                                  lean=lean + 0.4 * np.sin(2 * p), bob=down, parts=parts))
        return ids

    def stop(self, trail=(), extra=None):
        """멈춤 4장: 숙였던 몸이 바로 서고, 날리던 자락·머리카락이 관성으로 앞으로 쏠렸다 가라앉음"""
        ids = []
        for (ln, tr, b) in ((0.8, 1.4, 0.6), (-0.3, 0.9, 0.3), (0.0, -0.4, 0.0), (0.0, 0.0, 0.0)):
            parts = {n: (tr, 0.3 * tr) for n in trail}
            ids.append(self.frame(extra=extra, lean=ln, bob=b, parts=parts))
        return ids

    def fly(self, trail=(), extra=None):
        return [self.frame(extra=extra, parts={**{n: (-0.8, 1.0) for n in trail}, 'legL': (0, -1), 'legR': (0, -1.4)}),
                self.frame(extra=extra, parts={**{n: (-1.2, 0.2) for n in trail}, 'legL': (0, -1.6), 'legR': (0, -0.8)})]

    def die(self, trail=(), extra=None, n=8):
        """쓰러짐: 움찔 → 무릎이 꺾이며 몸이 내려앉음(다리는 눌리고 벌어짐) → 앞으로 숙이며 고개를 떨굼 → 정지"""
        seq = [dict(lean=-1.2, bob=0, squash=0, eye=None, legs=0, head=(0, 0)),
               dict(lean=-0.6, bob=0, squash=2, eye=None, legs=0.5, head=(0, 0)),
               dict(lean=0.3, bob=0, squash=4, eye='closed', legs=1.2, head=(0.5, 0.5)),
               dict(lean=1.0, bob=0, squash=6, eye='closed', legs=2, head=(1, 1)),
               dict(lean=1.6, bob=0, squash=7.5, eye='closed', legs=2.5, head=(1.5, 1.5)),
               dict(lean=2.0, bob=0, squash=8, eye='closed', legs=2.8, head=(2, 2.5)),
               dict(lean=2.0, bob=0, squash=8, eye='closed', legs=2.8, head=(2, 3)),
               dict(lean=2.0, bob=0, squash=8, eye='closed', legs=2.8, head=(2, 3))][:n]
        ids = []
        for k, s in enumerate(seq):
            parts = {'legL': (-s['legs'], 0), 'legR': (s['legs'], 0), 'head': s['head']}
            for j, nme in enumerate(trail): parts[nme] = (-0.5 * k / 2, 0.6 * k)
            ids.append(self.frame(eye=s['eye'], extra=(lambda o, dx, dy, k=k: extra(o, dx, dy, k)) if extra else None,
                                  hide=k >= 2, lean=s['lean'], bob=s['bob'], squash=s['squash'], parts=parts))
        return ids
