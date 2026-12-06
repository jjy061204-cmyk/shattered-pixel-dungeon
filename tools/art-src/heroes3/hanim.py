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
    def __init__(self, base, parts, order, upper, eyes=None, hide=None, headed=()):
        """parts: {이름: 칸 마스크}, order: 그리는 순서(뒤→앞), upper: 'upper' 이동에 같이 움직이는 부위
        eyes(img, state) → img : 눈 반쯤/감음, hide: 숨길 수 있는 칸 (손에 든 소품 등)"""
        self.base = base; self.A0 = base[..., 3] > 0
        self.parts = {n: self.A0 & m for n, m in parts.items()}
        self.order = order; self.upper = set(upper); self.eyes = eyes
        self.headed = set(headed)      # 머리에 붙은 부위(리본·머리카락): 'head' 이동을 같이 받음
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
        off = dict(off)
        for h, c in (('hemL', 'coatL'), ('hemR', 'coatR'), ('footL', 'legL'), ('footR', 'legR')):   # 자락 끝·발은 따로 안 정하면 자락·다리와 같이
            if h not in off and c in off: off[h] = off[c]
        HM = self.hide if hide else np.zeros((F, F), bool)
        for name in self.order:
            dx, dy = off.get(name, (0, 0)); dx += ga[0]; dy += ga[1]
            if name in self.upper: dx += up[0]; dy += up[1]
            if name in self.headed:
                hd = off.get('head', (0, 0)); dx += hd[0]; dy += hd[1]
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
           ({'upper': (0, 1), 'coatL': (0, 1), 'coatR': (0, 1)}, None),
           ({'upper': (0, 2), 'coatL': (0, 2), 'coatR': (0, 2), 'legL': (-1, 0), 'legR': (1, 0)}, 'closed'),
           ({'upper': (0, 3), 'coatL': (-1, 2), 'coatR': (1, 2), 'legL': (-1, 0), 'legR': (1, 0)}, 'closed'),
           ({'upper': (0, 4), 'head': (1, 0), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0)}, 'closed'),
           ({'upper': (0, 4), 'head': (1, 1), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0)}, 'closed'),
           ({'upper': (0, 4), 'head': (1, 1), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0)}, 'closed'),
           ({'upper': (0, 4), 'head': (1, 1), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0)}, 'closed')]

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


# ═══ 정령사(이미 받아들여진 동작)와 같은 박자의 대기·걸음·멈춤 ═══
#  걸음: 통통 튀는 걸음 — 몸 전체가 0,-2,-3,-1칸으로 튀어 오르고, 윗몸은 앞으로 1칸, 머리는 한 박자 늦게,
#        공중에 뜬 발이 앞으로 1~2칸·위로 2~3칸, 자락 끝은 발보다 한 박자 늦게, 머리카락 마디는 아래일수록 뒤로·늦게
def _wave(t, n, amps, lag, phase=0.0):
    return [int(round(amps[k] * math.sin(2 * math.pi * t / n + phase - lag * k))) for k in range(len(amps))]

def idle2(R, hairL=(), hairR=(), hems=('hemL', 'hemR'), extra=None):
    ids, offs = [], []
    breath = [0, 0, 1, 1, 1, 1, 0, 0]
    head = [0, 0, 0, 0, 0, 0, 1, 0]          # 숨을 내쉬고 올라올 때 머리가 한 박자 늦게
    for t in range(8):
        o = {'upper': (0, breath[t]), 'head': (0, head[t])}
        sway = int(round(0.6 * math.sin(2 * math.pi * t / 8 - 1.6)))
        for h in hems: o[h] = (sway if h.endswith('L') else -sway, 0)
        wl = _wave(t, 8, [0, 0.3, 0.6][:len(hairL)], 0.6)
        wr = _wave(t, 8, [0, 0.3, 0.6][:len(hairR)], 0.6, 1.2)
        for k, n in enumerate(hairL): o[n] = (wl[k], 0)
        for k, n in enumerate(hairR): o[n] = (-wr[k], 0)
        offs.append(o)
        ids.append(R.add(R.compose(o, extra=(lambda img, t=t: extra(img, t)) if extra else None)))
    return ids, offs

WALK_BOB = [0, -1, -1, 0, 0, -1, -1, 0]          # 1칸만 살짝 (원작 영웅처럼)
WALK_HEAD = [0, 0, 0, 0, 0, 0, 0, 0]
WALK_FOOT_L = [(0, 0), (1, -1), (1, -1), (0, 0), (0, 0), (-1, 0), (-1, 0), (0, 0)]   # 발은 앞으로 1칸, 1칸만 들림
WALK_FOOT_R = [(0, 0), (-1, 0), (-1, 0), (0, 0), (0, 0), (1, -1), (1, -1), (0, 0)]
WALK_HEM = [0, 0, -1, -1, 0, 0, -1, -1]          # 자락 끝은 발보다 한 박자 늦게 1칸만
WALK_MID = [0, 0, 0, 0, 0, 0, 0, 0]

def run2(R, hairL=(), hairR=(), extra=None, swing=None, lag=None, maxhop=3):
    """swing: {부위: [8칸 x 흔들림]}, lag: {부위: 머리처럼 한 박자 늦게 따라오는 부위들}"""
    ids = []
    for t in range(8):
        o = {'all': (0, max(WALK_BOB[t], -maxhop)), 'upper': (0, 0), 'head': (0, WALK_HEAD[t]),
             'legL': WALK_FOOT_L[t], 'legR': WALK_FOOT_R[t],
             'hemL': (WALK_HEM[t], 0), 'hemR': (WALK_HEM[t], 0), 'coatL': (WALK_MID[t], 0), 'coatR': (WALK_MID[t], 0)}
        trail = [0, 0, -1]
        w = _wave(t, 4, [0, 0.3, 0.5], 0.9)
        for k, n in enumerate(hairL): o[n] = (trail[k] + w[k], WALK_HEAD[t] if k == 0 else 0)
        for k, n in enumerate(hairR): o[n] = (trail[k] + w[k], WALK_HEAD[t] if k == 0 else 0)
        for n, xs in (swing or {}).items(): o[n] = (xs[t], o.get(n, (0, 0))[1])
        for n in (lag or ()): o[n] = (o.get(n, (0, 0))[0], WALK_HEAD[t])
        ids.append(R.add(R.compose(o, extra=(lambda img, t=t: extra(img, t)) if extra else None)))
    return ids

def stop2(R, hairL=(), hairR=(), extra=None):
    seq = [([0, 0, 1], 0, 0), ([0, 0, 0], 0, 0), ([0, 0, 0], 0, 0), ([0, 0, 0], 0, 0)]
    ids = []
    for tips, hem, h in seq:
        o = {'hemL': (hem, 0), 'hemR': (hem, 0), 'head': (0, h)}
        for k, n in enumerate(hairL): o[n] = (tips[k], 0)
        for k, n in enumerate(hairR): o[n] = (tips[k], 0)
        ids.append(R.add(R.compose(o, extra=extra)))
    return ids


# ═══ 원작 녹픽던식 걸음: 다리는 위아래로만, 몸은 다리와 함께 1칸 들썩 ═══
SPD_BODY = [0, -1, -1, 0, 0, -1, -1, 0]       # 한쪽 다리를 들 때 몸도 1칸 올라감 (디딘 다리 위로)
SPD_LEG_L = [0, -1, -2, 0, 0, 0, 0, 0]        # 왼발 들었다 내림 (앞뒤로는 안 움직임)
SPD_LEG_R = [0, 0, 0, 0, 0, -1, -2, 0]
def run_spd(R, extra=None, coats=('coatL', 'coatR', 'hemL', 'hemR')):
    ids = []
    for t in range(8):
        b = SPD_BODY[t]
        o = {'upper': (0, b), 'legL': (0, SPD_LEG_L[t]), 'legR': (0, SPD_LEG_R[t])}
        for c in coats: o[c] = (0, b)
        ids.append(R.add(R.compose(o, extra=(lambda img, t=t: extra(img, t)) if extra else None)))
    return ids


# ═══ 걸음 v7: 다른 영웅(정령사·뱀파이어)처럼 '몸이 가볍게 튀고 머리카락·자락이 뒤로 날리는' 걸음,
#     다리는 거의 그대로 두고 발끝(부츠)만 번갈아 1칸 들림 ═══
V7_BOB = [0, -1, -2, -1, 0, -1, -2, -1]        # 몸 전체가 부드럽게 1~2칸 튐 (발은 땅에)
V7_HEAD = [0, 1, 1, 0, 0, 1, 1, 0]             # 튀어 오를 때 머리는 한 박자 늦게
V7_FOOT_L = [0, -1, -1, 0, 0, 0, 0, 0]         # 발끝만 1칸 (땅 기준)
V7_FOOT_R = [0, 0, 0, 0, 0, -1, -1, 0]
V7_HEM = [-1, -1, 0, -1, -1, -1, 0, -1]        # 자락 끝은 뒤로 1칸 쏠린 채 늦게 살짝
def run_v7(R, hairL=(), hairR=(), lag=(), extra=None, feet=('footL', 'footR')):
    ids = []
    for t in range(8):
        b = V7_BOB[t]
        o = {'all': (0, b), 'upper': (1, 0), 'head': (0, V7_HEAD[t]),
             'hemL': (V7_HEM[t], 0), 'hemR': (V7_HEM[t], 0),
             feet[0]: (0, V7_FOOT_L[t] - b), feet[1]: (0, V7_FOOT_R[t] - b)}
        trail = [0, -1, -1]
        w = _wave(t, 4, [0, 0.4, 0.7], 0.9)
        for k, n in enumerate(hairL): o[n] = (trail[k] + w[k], V7_HEAD[t] if k == 0 else 0)
        for k, n in enumerate(hairR): o[n] = (trail[k] + w[k], V7_HEAD[t] if k == 0 else 0)
        for n in lag: o[n] = (0, V7_HEAD[t])
        ids.append(R.add(R.compose(o, extra=(lambda img, t=t, b=b: extra(img, t, b)) if extra else None)))
    return ids


# ═══ 걸음 v8: 정령사 걸음을 바탕으로 — 다리는 따로 안 움직이고 몸 전체가 통통 이동하며,
#     머리는 한 박자 늦게, 리본은 그다음 박자에 톡, 머리카락은 뒤로 살짝 날리며 흔들리고, 자락은 앞뒤로 한 번 산들 ═══
V8_BOB = [0, -1, -2, -1, 0, -1, -2, -1]          # 몸 전체 (정령사 0,-2,-3,-1 보다 작게)
V8_HEAD = [0, 1, 0, 0, 0, 1, 0, 0]               # 튀어 오를 때 머리가 한 박자 늦게 (정령사와 같음)
V8_BOW = [0, 0, 1, 0, 0, 0, 1, 0]                # 리본은 그다음 박자에 (정령사와 같음)
V8_HEM = [-1, 0, 1, 1, 1, 0, -1, -1]             # 자락 끝: 정령사 치맛단 흔들림의 절반
V8_MID = [0, 0, 0, 1, 1, 0, 0, -1]               # 자락 허리 쪽 (정령사와 같음)
def run_v8(R, hairL=(), hairR=(), bows=(), lag=(), swing=None, extra=None):
    """hairL/hairR: 뿌리→끝 순서의 머리카락 마디 (머리에 붙은 부위), bows: 리본·장식, lag: 한 박자 늦게 들썩이는 소품(배낭 등)"""
    ids = []
    for t in range(8):
        o = {'all': (0, V8_BOB[t]), 'upper': (1, 0), 'head': (0, V8_HEAD[t]),
             'hemL': (V8_HEM[t], 0), 'hemR': (V8_HEM[t], 0), 'coatL': (V8_MID[t], 0), 'coatR': (V8_MID[t], 0)}
        trail = [0, -1, -1, -2]
        w = _wave(t, 4, [0, 0.3, 0.6, 0.8], 0.9)
        for k, n in enumerate(hairL): o[n] = (trail[k] + w[k], 0)
        for k, n in enumerate(hairR): o[n] = (trail[k] + w[k], 0)
        for n in bows: o[n] = (0, V8_BOW[t])
        for n in lag: o[n] = (0, V8_HEAD[t])
        for n, xs in (swing or {}).items(): o[n] = (xs[t], o.get(n, (0, 0))[1])
        ids.append(R.add(R.compose(o, extra=(lambda img, t=t: extra(img, t, V8_BOB[t])) if extra else None)))
    return ids

def stop_v8(R, hairL=(), hairR=(), bows=(), extra=None):
    """멈춤: 머리카락 끝이 앞으로 쏠렸다 돌아오고, 자락이 1칸 앞→뒤로 가라앉고, 리본이 한 번 톡 (정령사와 같음, 작게)"""
    seq = [([0, 0, 1, 1], 1, 1), ([0, 0, 0, 1], 0, 0), ([0, 0, 0, 0], -1, 0), ([0, 0, 0, 0], 0, 0)]
    ids = []
    for tips, hem, bw in seq:
        o = {'hemL': (hem, 0), 'hemR': (hem, 0)}
        for k, n in enumerate(hairL): o[n] = (tips[k], 0)
        for k, n in enumerate(hairR): o[n] = (tips[k], 0)
        for n in bows: o[n] = (0, bw)
        ids.append(R.add(R.compose(o, extra=extra)))
    return ids


# ═══ 걸음 v9: 정령사 걸음의 짜임을 그대로 — 몸 전체가 통통(0,-1,-2,-1), 그 사이 발을 번갈아 내딛음 ═══
#   디디는 발: 차고 오르며 들려 앞으로(1,-1) → 앞으로 내려 디딤(1,0) → 몸이 지나가며 제자리, 버티는 발은 몸과 함께
#   (정령사 발 (1,-2)(2,-3)(1,-1)의 1/2~1/3 크기. 버티는 발까지 뒤로 밀면 두 다리가 한 덩어리로 붙어 보여서 디디는 발만)
#   윗몸 앞으로 1칸, 머리는 한 박자 늦게, 리본·옆머리는 그다음 박자,
#   머리카락은 뒤로 날리며 물결, 자락은 앞뒤로 1칸 — 모두 정령사와 같은 박자
V9_BOB = [0, -1, -2, -1, 0, -1, -2, -1]
V9_STEP = [(0, 0), (1, -1), (1, -1), (1, 0)]
V9_PUSH = [(0, 0), (0, 0), (0, 0), (0, 0)]
V9_LEG_L = V9_STEP + V9_PUSH
V9_LEG_R = V9_PUSH + V9_STEP

def walk_rig(R, legL, legR):
    """걸음 전용 Rig: 다리를 '코트 아래로 보이는 진짜 다리·부츠' 칸으로만 다시 나눔 (다른 동작은 원래 Rig 그대로)"""
    legs = (legL | legR) & R.A0
    old = np.zeros((F, F), bool)
    parts = {}
    for n, m in R.parts.items():
        if n in ('legL', 'legR', 'footL', 'footR'): old |= m
        else: parts[n] = m & ~legs
    parts['torso'] = parts['torso'] | (old & ~legs)          # 예전 다리 칸 중 코트·앞치마는 몸통으로
    parts['legL'] = legL & R.A0
    parts['legR'] = legR & R.A0 & ~legL
    order = [n for n in R.order if n not in ('footL', 'footR')]
    i = order.index('legL'); order[i:i + 2] = ['legR', 'legL']    # 화면 왼쪽 다리가 앞쪽(가까운) 다리라 위에 그림
    return Rig(R.base, parts, order, list(R.upper), eyes=R.eyes, hide=R.hide, headed=tuple(R.headed))

def run_v9(R, out, hairL=(), hairR=(), bows=(), lag=(), swing=None, extra=None, top=None):
    """R: walk_rig로 나눈 걸음용 Rig, out: 프레임을 넣을 원래 Rig
    top: 밑그림 맨 윗줄 — 튀어 오를 때 머리(모자)가 틀 밖으로 나가 테두리가 잘리지 않을 만큼만 머리를 늦춤"""
    ids = []
    for t in range(8):
        b = V9_BOB[t]; hd = V8_HEAD[t]
        if top is not None: hd = max(hd, 1 - (top + b))
        o = {'all': (0, b), 'upper': (1, 0), 'head': (0, hd), 'legL': V9_LEG_L[t], 'legR': V9_LEG_R[t],
             'hemL': (V8_HEM[t], 0), 'hemR': (V8_HEM[t], 0), 'coatL': (V8_MID[t], 0), 'coatR': (V8_MID[t], 0)}
        trail = [0, -1, -1, -2]
        w = _wave(t, 4, [0, 0.3, 0.6, 0.8], 0.9)
        for k, n in enumerate(hairL): o[n] = (trail[k] + w[k], 0)
        for k, n in enumerate(hairR): o[n] = (trail[k] + w[k], 0)
        for n in bows: o[n] = (0, V8_BOW[t])
        for n in lag: o[n] = (0, V8_HEAD[t])
        for n, xs in (swing or {}).items(): o[n] = (xs[t], o.get(n, (0, 0))[1])
        ids.append(out.add(R.compose(o, extra=(lambda img, t=t: extra(img, t, V9_BOB[t])) if extra else None)))
    return ids
