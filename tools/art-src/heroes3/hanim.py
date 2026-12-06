# 세밀한 도트 영웅(64x64) 동작 공용 도구: 밑그림을 부위별로 '정수 칸'만 옮겨 프레임을 만듦 (늘이거나 비틀지 않음)
import math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

F = 64
RING = (16, 10, 18)
YY, XX = np.mgrid[0:F, 0:F]

def ring(a):
    al = a[..., 3] >= 200     # 반투명 잔상·김에는 테두리를 두르지 않음
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = RING + (255,); return a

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

class Rig:
    def __init__(self, base, parts, order, upper, eyes=None, hide=None):
        """parts: {이름: 칸 마스크}, order: 그리는 순서(뒤→앞), upper: 'upper' 이동에 같이 움직이는 부위
        eyes(img, state) → img : 눈 반쯤/감음, hide: 숨길 수 있는 칸 (손에 든 소품 등)"""
        self.base = base; self.A0 = base[..., 3] > 0
        self.parts = {n: self.A0 & m for n, m in parts.items()}
        self.order = order; self.upper = set(upper); self.eyes = eyes
        self.hide = hide if hide is not None else np.zeros((F, F), bool)
        tot = sum(m.sum() for m in self.parts.values())
        assert tot == self.A0.sum(), ('부위가 겹치거나 빠짐', tot, self.A0.sum())
        self.frames = []

    def compose(self, off, eye=None, extra=None, hide=False, under=None, src=None):
        img0 = self.base if src is None else src
        if eye and self.eyes: img0 = self.eyes(img0.copy(), eye)
        out = np.zeros((F, F, 4), np.uint8); cover = np.zeros((F, F), bool)
        if under: under(out)
        ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0))
        HM = self.hide if hide else np.zeros((F, F), bool)
        for name in self.order:
            dx, dy = off.get(name, (0, 0)); dx += ga[0]; dy += ga[1]
            if name in self.upper: dx += up[0]; dy += up[1]
            m = self.parts[name] & ~HM
            ys, xs = np.where(m); ny, nx = ys + dy, xs + dx
            ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
            out[ny[ok], nx[ok]] = img0[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
        inside = np.zeros_like(cover)
        ys0, xs0 = np.where(self.A0 & ~HM); ny0, nx0 = ys0 + ga[1] + up[1], xs0 + ga[0] + up[0]
        ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
        gap = ndi.binary_closing(cover, np.ones((3, 3))) & ~cover & inside
        if gap.any():
            _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
            out[gap] = out[iy[gap], ix[gap]]
        if extra: extra(out)
        return out

    def add(self, img):
        self.frames.append(ring(img)); return len(self.frames) - 1

    # ── 공용 동작 ──
    def idle(self, extra=None, sway=('hairb', 'coatL', 'coatR')):
        ids, offs = [], []
        for t in range(8):
            ph = 2 * math.pi * t / 8
            b = 1 if math.sin(ph) > 0.35 else 0
            hb = 1 if math.sin(ph - 0.9) > 0.35 else 0
            off = {'upper': (0, b), 'head': (0, hb - b)}
            s = int(round(0.6 * math.sin(ph - 1.4)))
            if 'hairb' in sway: off['hairb'] = (int(round(0.6 * math.sin(ph - 1.6))), hb - b)
            if 'coatL' in sway: off['coatL'] = (s, 0)
            if 'coatR' in sway: off['coatR'] = (-s, 0)
            offs.append(off)
            ids.append(self.add(self.compose(off, extra=(lambda o, t=t: extra(o, t)) if extra else None)))
        return ids, offs

    def blink(self, off, extra=None):
        return [self.add(self.compose(off, eye=e, extra=extra)) for e in ('half', 'closed', 'half')]

    # 걸음 (8장): 앞발 디딤 → 내려앉음(뒷발 들림) → 지나감(뒷발 2칸 들려 앞으로) → 솟음 → 반대 발
    WALK = [((1, 0), (-1, 0), 0), ((1, 0), (-1, -1), 1), ((0, 0), (0, -2), 0), ((-1, 0), (1, -1), 0),
            ((-1, 0), (1, 0), 0), ((-1, -1), (1, 0), 1), ((0, -2), (0, 0), 0), ((1, -1), (-1, 0), 0)]
    def run(self, extra=None, lean=1, swing=None):
        """swing: {부위: 세기} — 걸음에 맞춰 앞뒤로 흔들리는 소품(손·등불 등). 세기>0이면 왼발과 같은 쪽"""
        ids = []
        for t, (l, r, down) in enumerate(self.WALK):
            flap = 1 if t % 4 in (1, 2) else 0
            off = {'upper': (0, down), 'head': (lean, 0), 'legL': l, 'legR': r,
                   'hairb': (-1 - flap, 0), 'coatL': (-1 - flap, down), 'coatR': (-1, down - flap)}
            for name, k in (swing or {}).items():
                off[name] = (int(round(k * l[0])), 0)
            ids.append(self.add(self.compose(off, extra=(lambda o, t=t: extra(o, t)) if extra else None)))
        return ids

    def stop(self, extra=None):
        return [self.add(self.compose({'coatL': (cl, 0), 'coatR': (cr, 0), 'hairb': (hb, 0), 'head': (0, h)},
                                      extra=extra))
                for (cl, cr, hb, h) in ((1, 1, 1, 1), (1, 0, 1, 0), (0, 0, 0, 0), (0, 0, 0, 0))]

    def fly(self, extra=None):
        return [self.add(self.compose({'legL': (0, -1), 'legR': (0, -1), 'coatL': (-1, -1), 'coatR': (1, 0), 'hairb': (-1, 0)}, extra=extra)),
                self.add(self.compose({'legL': (0, -2), 'legR': (0, -1), 'coatL': (-1, 0), 'coatR': (1, -1), 'hairb': (-1, 1)}, extra=extra))]

    DIE = [({'all': (-1, 0)}, None),
           ({'upper': (-1, 2), 'coatL': (0, 1), 'coatR': (0, 1), 'legL': (-1, 0), 'legR': (1, 0)}, None),
           ({'upper': (0, 4), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0)}, 'closed'),
           ({'upper': (0, 6), 'coatL': (-2, 4), 'coatR': (2, 4), 'legL': (-3, 0), 'legR': (3, 0)}, 'closed'),
           ({'upper': (0, 7), 'head': (1, 1), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0)}, 'closed'),
           ({'upper': (0, 7), 'head': (2, 2), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0)}, 'closed'),
           ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0)}, 'closed'),
           ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0)}, 'closed')]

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

    def review(self, table, path, k=2):
        rows = list(table); W = max(len(set(table[r])) for r in rows)
        rv = Image.new('RGBA', (W * F * k, len(rows) * F * k), (225, 225, 232, 255))
        for j, r in enumerate(rows):
            seen = []
            for fi in table[r]:
                if fi in seen: continue
                seen.append(fi)
            for i, fi in enumerate(seen):
                rv.alpha_composite(Image.fromarray(self.frames[fi]).resize((F * k, F * k), Image.NEAREST), (i * F * k, j * F * k))
        rv.save(path)
