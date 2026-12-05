# 뱀파이어 성배 기술 이펙트 (반투명한 붉은 에너지): effects/vampire_fx.png (48x48 칸, 8장 x 19줄)
# 게임에서는 빛 섞기(더하기)로 그려서 바닥 위에 붉게 빛나는 반투명 에너지로 보임
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

S, N, F = 48, 8, 4
W = S * F

# 세기 → 색·투명도 (세기가 높을수록 하얗게 달아오름)
RAMP = [(0.93, (255, 228, 222), 255), (0.78, (255, 112, 108), 240), (0.62, (244, 50, 62), 215),
        (0.46, (212, 22, 42), 178), (0.32, (172, 10, 30), 135), (0.20, (130, 4, 22), 92), (0.10, (94, 0, 16), 50)]

class Cv:
    def __init__(self): self.a = np.zeros((W, W), np.float32)
    def _put(self, draw_fn, v):
        im = Image.new('L', (W, W), 0); draw_fn(ImageDraw.Draw(im))
        self.a = np.maximum(self.a, np.asarray(im, np.float32) / 255 * v)
    def line(self, pts, w, v=0.72):
        P = [(x * F, y * F) for x, y in pts]
        self._put(lambda d: d.line(P, fill=255, width=max(1, int(w * F)), joint='curve'), v)
        r = w * F / 2
        for x, y in (P[0], P[-1]): self._put(lambda d: d.ellipse([x - r, y - r, x + r, y + r], fill=255), v)
    def eline(self, pts, w, v=0.72, core=1.0):
        self.line(pts, w, v)
        if w >= 1.2: self.line(pts, max(0.6, w * 0.35), core)
    def dot(self, x, y, r, v=0.8):
        self._put(lambda d: d.ellipse([(x - r) * F, (y - r) * F, (x + r) * F, (y + r) * F], fill=255), v)
    def edot(self, x, y, r, v=0.7, core=1.0):
        self.dot(x, y, r, v)
        if r >= 1: self.dot(x - r * 0.2, y - r * 0.2, r * 0.45, core)
    def ring(self, cx, cy, rx, ry, w, v=0.72):
        self._put(lambda d: d.ellipse([(cx - rx) * F, (cy - ry) * F, (cx + rx) * F, (cy + ry) * F], outline=255, width=max(1, int(w * F))), v)
    def ering(self, cx, cy, rx, ry, w, v=0.72, core=1.0):
        self.ring(cx, cy, rx, ry, w, v)
        if w >= 1.2:
            k = (w - max(0.6, w * 0.35)) / 2
            self.ring(cx, cy, rx - k, ry - k, max(0.6, w * 0.35), core)
    def poly(self, pts, v=0.45):
        P = [(x * F, y * F) for x, y in pts]
        self._put(lambda d: d.polygon(P, fill=255), v)
    def eshape(self, pts, fill=0.42, edge=0.82, w=0.9):
        self.poly(pts, fill)
        self.line(list(pts) + [pts[0]], w, edge)
    def arc(self, cx, cy, rx, ry, a0, a1, w, v=0.72, core=1.0, n=40):
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        self.eline(pts, w, v, core)
    def blob(self, x, y, r, v=0.5):
        # 부드러운 덩어리 (안개)
        yy, xx = np.mgrid[0:W, 0:W]
        g = np.clip(1 - ((xx - x * F) ** 2 + (yy - y * F) ** 2) / (r * F) ** 2, 0, 1) ** 1.5 * v
        self.a = np.maximum(self.a, g.astype(np.float32))
    def get(self): return self.a.reshape(S, F, S, F).mean((1, 3))

def render(I, fade=1.0, glow=0.55, sigma=1.3):
    G = gaussian_filter(I, sigma) * glow * 1.6
    T = np.maximum(I, G) * fade
    out = np.zeros((S, S, 4), np.uint8)
    for th, col, al in reversed(RAMP):
        m = T >= th
        out[m, :3] = col; out[m, 3] = al
    return Image.fromarray(out, 'RGBA')

def lerp(a, b, t): return a + (b - a) * t
def ease(t): return 1 - (1 - t) ** 2
def fadeout(i, start): return 1.0 if i < start else max(0.0, 1 - (i - start + 1) / (N - start + 1))

def bat_pts(cx, cy, s, flap):
    # flap 1 = 날개 위로, -1 = 아래로
    ty = lerp(0.42, -0.6, (flap + 1) / 2)
    P = [(-1.0, ty), (-0.55, -0.2), (-0.16, -0.28), (-0.12, -0.5), (-0.04, -0.32), (0.04, -0.32), (0.12, -0.5), (0.16, -0.28), (0.55, -0.2), (1.0, ty),
         (0.82, ty * 0.3 + 0.18), (0.62, 0.05), (0.46, 0.26), (0.28, 0.1), (0.1, 0.36), (0, 0.26), (-0.1, 0.36), (-0.28, 0.1), (-0.46, 0.26), (-0.62, 0.05), (-0.82, ty * 0.3 + 0.18)]
    return [(cx + x * s, cy + y * s) for x, y in P]

def heart_pts(cx, cy, s):
    return [(cx + s * 16 * math.sin(t) ** 3 / 16, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
            for t in np.linspace(0, math.tau, 40)]

def eye_pts(cx, cy, w, h):
    top = [(cx + x, cy - h * math.sin(math.pi * (x + w) / (2 * w))) for x in np.linspace(-w, w, 24)]
    bot = [(cx + x, cy + h * 0.8 * math.sin(math.pi * (x + w) / (2 * w))) for x in np.linspace(w, -w, 24)]
    return top + bot

def fang_pts(x, y, h, w, up=False):
    s = -1 if up else 1
    return [(x - w, y), (x + w, y), (x + w * 0.2, y + s * h), (x - w * 0.15, y + s * h * 0.9)]

# 0 흡혈: 에너지 송곳니가 맞물리고 피가 빨려 듦
def f_bite(i):
    c = Cv(); t = [0, 0.4, 0.8, 1, 1, 1, 1, 1][i]
    if i <= 4:
        uy = lerp(9, 18, t); ly = lerp(39, 30, t)
        c.arc(24, uy - 2, 14, 7, 200, 340, 1.6)
        c.arc(24, ly + 2, 11, 5, 20, 160, 1.4)
        for x in (17, 31): c.eshape(fang_pts(x, uy + 1, 11, 3.2), 0.62, 0.95, 1.0)
        for x in (21, 27): c.eshape(fang_pts(x, ly - 1, 7, 2.4, True), 0.62, 0.95, 0.9)
    if i == 3:
        c.dot(24, 24, 4, 1.0); c.dot(24, 24, 7, 0.55)
    if i >= 3:
        tt = (i - 3) / 4; rnd = random.Random(4)
        for k in range(9):
            a = rnd.uniform(0, math.tau); r = lerp(4, 19, ease(tt)) * rnd.uniform(0.7, 1)
            c.edot(24 + math.cos(a) * r, 24 + math.sin(a) * r + 6 * tt * tt, rnd.choice([0.8, 1.2, 1.5]), 0.75)
    return render(c.get(), fadeout(i, 4))

# 1 핏빛 강하(이륙): 에너지 박쥐 날개가 펼쳐지며 솟구침
def wings(c, cx, cy, s, flap, membrane=0.3, bone=0.78):
    for sg in (-1, 1):
        sh = (cx + sg * 2 * s, cy - 1 * s)
        tip = (cx + sg * 21 * s, cy + lerp(4, -12, (flap + 1) / 2) * s)
        f1 = (cx + sg * 17 * s, cy + lerp(10, 2, (flap + 1) / 2) * s)
        f2 = (cx + sg * 11 * s, cy + lerp(12, 7, (flap + 1) / 2) * s)
        f3 = (cx + sg * 5 * s, cy + 11 * s)
        el = (cx + sg * 9 * s, cy + lerp(-2, -8, (flap + 1) / 2) * s)
        mem = [sh, el, tip, (lerp(tip[0], f1[0], 0.5) - sg * 1.5 * s, lerp(tip[1], f1[1], 0.5) - 0.5 * s), f1,
               (lerp(f1[0], f2[0], 0.5), lerp(f1[1], f2[1], 0.5) - 2 * s), f2, (lerp(f2[0], f3[0], 0.5), lerp(f2[1], f3[1], 0.5) - 2 * s), f3, (cx + sg * 1 * s, cy + 6 * s)]
        c.poly(mem, membrane)
        c.eline([sh, el, tip], 1.4 * max(0.6, s), bone)
        for f in (f1, f2, f3): c.line([el, f], 0.7 * max(0.7, s), bone * 0.8)
        c.line(mem[2:] + [mem[-1]], 0.6, bone * 0.7)
def f_wings(i):
    c = Cv()
    s = [0.45, 0.7, 0.92, 1, 1, 1, 0.97, 0.94][i]; yo = [8, 6, 3, 0, -2, -5, -8, -11][i]
    wings(c, 24, 22 + yo, s, [-0.6, 0.2, 1, 0.6, -0.2, 0.5, 1, 0.4][i])
    if i >= 2:
        for k, x in enumerate((15, 24, 33)):
            y0 = 33 + yo + (k % 2) * 3
            c.eline([(x, y0), (x, y0 + 3 + i)], 1.0, 0.55, 0.8)
    return render(c.get(), fadeout(i, 5))

# 2 핏빛 강하(착지): 충격파 고리와 솟는 가시
def f_slam(i):
    c = Cv(); t = i / 7; r = lerp(4, 21, ease(t))
    c.ering(24, 24, r, r * 0.8, lerp(3, 1, t))
    for k in range(10):
        a = math.tau * k / 10 + 0.3
        L = lerp(4, 9, math.sin(math.pi * min(1, t * 1.3))) + (k % 2) * 2
        b = (24 + math.cos(a) * r, 24 + math.sin(a) * r * 0.8)
        tp = (24 + math.cos(a) * (r + L), 24 + math.sin(a) * (r + L) * 0.8)
        px, py = -math.sin(a) * 1.8, math.cos(a) * 1.8
        c.eshape([(b[0] + px, b[1] + py), (b[0] - px, b[1] - py), tp], 0.6, 0.85, 0.6)
    if i <= 2: c.dot(24, 24, [7, 5, 3][i], 1.0); c.dot(24, 24, [10, 8, 6][i], 0.5)
    return render(c.get(), fadeout(i, 4))

# 3 안개 걸음: 붉은 안개가 소용돌이치며 흩어짐 (거꾸로 틀면 모여듦)
def f_mist(i):
    c = Cv(); t = i / 7; rnd = random.Random(11)
    for k in range(14):
        a = rnd.uniform(0, math.tau) + t * 1.2; dist = rnd.uniform(3, 15) * (0.3 + 0.7 * t)
        c.blob(24 + math.cos(a) * dist, 25 + math.sin(a) * dist * 0.75 - 4 * t, rnd.uniform(4, 7) * (0.8 + 0.6 * t), rnd.uniform(0.45, 0.7))
    for k in range(3):
        a0 = k * 120 + t * 160
        c.arc(24, 25 - 3 * t, 8 + 8 * t, (8 + 8 * t) * 0.7, a0, a0 + 90, 1.3, 0.75, 0.95)
    return render(c.get(), [1, 0.95, 0.9, 0.82, 0.72, 0.6, 0.45, 0.3][i], glow=0.7, sigma=1.6)

# 4 피의 재생: 핏빛 기운이 나선으로 오르고 심장이 고동침
def f_mend(i):
    c = Cv(); t = i / 7
    for k in range(10):
        ph = k / 10; yy = 42 - ((ph + t * 0.9) % 1.0) * 36
        a = (ph * 2 + t) * math.tau; x = 24 + math.cos(a) * 11; back = math.sin(a) < 0
        c.edot(x, yy, 0.9 if back else 1.4, 0.45 if back else 0.75)
    if 1 <= i <= 6:
        s = [0, 5, 6.5, 5.5, 7, 5.5, 5][i]
        c.eshape(heart_pts(24, 23, s), 0.55, 0.9, 1.0); c.dot(22, 21, s * 0.25, 1.0)
    return render(c.get(), [0.5, 0.8, 1, 1, 1, 1, 0.7, 0.4][i])

# 5 매혹의 시선: 하트 눈동자가 빛나는 눈
def f_charm(i):
    c = Cv(); h = [1, 5, 9, 10, 10, 10, 6, 2][i]
    c.eline(eye_pts(24, 24, 16, h) + [eye_pts(24, 24, 16, h)[0]], 1.3)
    if h >= 5:
        r = min(h - 2, 7); c.ering(24, 24, r, r, 1.1, 0.7)
        if h >= 9: c.eshape(heart_pts(24, 24, 3.2), 0.85, 1.0, 0.6)
        for x in (12, 18, 24, 30, 36):
            yb = 24 - h * math.sin(math.pi * (x - 8) / 32)
            c.line([(x, yb - 1), (x + (x - 24) * 0.12, yb - 4)], 0.8, 0.7)
    if 3 <= i <= 5:
        for k, (x, y) in enumerate(((8, 10), (40, 12), (9, 38), (39, 37))):
            c.eshape(heart_pts(x, y - (i - 3) * 2, 1.8), 0.6, 0.85, 0.6)
    return render(c.get(), [0.6, 1, 1, 1, 1, 1, 0.7, 0.4][i])

# 6 박쥐 떼: 에너지 박쥐들이 덮치고 할큄
def f_bats(i):
    c = Cv(); t = i / 7
    starts = [(-20, -12), (-22, 2), (-16, 14), (20, -14), (22, 8)]
    for k, (sx, sy) in enumerate(starts):
        p = min(1.25, t * 1.6 + k * 0.05)
        x = 24 + sx * (1 - p); y = 24 + sy * (1 - p) + math.sin((t * 3 + k) * 3) * 2
        c.eshape(bat_pts(x, y, 5.6, 1 if (i + k) % 2 else -1), 0.5, 0.85, 0.9)
    if 3 <= i <= 6:
        L = [6, 11, 13, 13][i - 3]
        for off in (-6, 0, 6): c.eline([(24 + off - L * 0.5, 24 - L), (24 + off + L * 0.5, 24 + L)], 1.5, 0.75)
    return render(c.get(), fadeout(i, 5))

# 7 피의 창 명중: 가시가 사방으로 터짐
def f_splash(i):
    c = Cv(); t = i / 7
    for k in range(8):
        a = math.tau * k / 8 + 0.2; L = lerp(6, 20, ease(t)) * (1 if k % 2 else 0.7); r0 = lerp(2, 8, t)
        b = (24 + math.cos(a) * r0, 24 + math.sin(a) * r0); tp = (24 + math.cos(a) * L, 24 + math.sin(a) * L)
        px, py = -math.sin(a) * 2.2 * (1 - t), math.cos(a) * 2.2 * (1 - t)
        c.eshape([(b[0] + px, b[1] + py), (b[0] - px, b[1] - py), tp], 0.6, 0.85, 0.6)
    if i <= 3: c.dot(24, 24, [7, 5, 4, 2][i], 1.0); c.dot(24, 24, [10, 8, 6, 4][i], 0.5)
    rnd = random.Random(3)
    for k in range(8):
        a = rnd.uniform(0, math.tau); r = 21 * ease(t) * rnd.uniform(0.5, 1)
        c.edot(24 + math.cos(a) * r, 24 + math.sin(a) * r + 4 * t * t, rnd.choice([0.7, 1.1]), 0.7)
    return render(c.get(), fadeout(i, 4))

# 8 핏빛 장막: 아래에서 솟은 에너지가 몸을 둥글게 감쌈
def f_veil(i):
    c = Cv(); frac = [0.25, 0.55, 0.85, 1, 1, 1, 1, 1][i]
    cx, cy, rx, ry = 24, 25, 17, 20
    top = cy + ry - 2 * ry * frac
    yy, xx = np.mgrid[0:W, 0:W] / F
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    inside = (e <= 1) & (yy >= top)
    shell = np.where(inside, np.clip((e - 0.55) / 0.45, 0, 1) ** 2 * 0.78 + 0.16, 0)
    c.a = np.maximum(c.a, shell.astype(np.float32))
    if frac < 1:
        for x in range(cx - rx + 2, cx + rx - 1, 4):
            if ((x - cx) / rx) ** 2 < 1: c.eline([(x, top - 2 - (x % 3)), (x, top + 1)], 1.0, 0.7)
    else:
        a0 = 200 + (i - 3) * 30
        c.arc(cx, cy, rx - 4, ry - 4, a0, a0 + 45, 1.4, 0.8)
    return render(c.get(), fadeout(i, 5))

# 9 공포의 눈: 세로 눈동자가 번뜩이고 가시 같은 빛이 뻗음
def f_dread(i):
    c = Cv(); h = [1, 6, 11, 12, 12, 12, 7, 2][i]
    if h > 3:
        for k in range(16):
            a = math.tau * k / 16; R0 = 14; R1 = R0 + (7 if k % 2 else 4) + (2 if i in (3, 5) else 0)
            c.line([(24 + math.cos(a) * R0 * 1.15, 24 + math.sin(a) * R0 * 0.8), (24 + math.cos(a) * R1 * 1.15, 24 + math.sin(a) * R1 * 0.8)], 1.0, 0.55)
    pts = eye_pts(24, 24, 17, h)
    c.poly(pts, 0.22); c.eline(pts + [pts[0]], 1.4)
    if h >= 6:
        r = min(h - 2, 9); c.ering(24, 24, r, r, 1.2, 0.75)
        c.poly([(24, 24 - r + 1), (25.6, 24), (24, 24 + r - 1), (22.4, 24)], 1.0)
    return render(c.get(), [0.6, 1, 1, 1, 1, 1, 0.65, 0.35][i])

# 10 피의 폭발: 핵이 부풀다 터지며 고리가 퍼짐
def f_nova(i):
    c = Cv(); t = i / 7
    if i <= 2:
        r = [5, 9, 14][i]; c.dot(24, 24, r, 0.6); c.dot(24, 24, r * 0.6, 0.85); c.dot(24, 24, r * 0.3, 1.0)
    else:
        r = lerp(15, 22, ease((i - 2) / 5)); w = [0, 0, 0, 5, 4, 3, 2.2, 1.6][i]
        c.ering(24, 24, r, r, w)
        c.ring(24, 24, r - w - 2, r - w - 2, 0.8, 0.45)
    for k in range(12):
        a = math.tau * k / 12; L = lerp(4, 23, ease(t))
        if i >= 1 and L < 23:
            c.eline([(24 + math.cos(a) * (L - 4), 24 + math.sin(a) * (L - 4)), (24 + math.cos(a) * L, 24 + math.sin(a) * L)], 1.0, 0.7)
    return render(c.get(), fadeout(i, 5))

# 11 진조의 포식: 커다란 에너지 아가리가 닫힘
def f_jaws(i):
    c = Cv(); t = [0, 0.5, 0.9, 1, 1, 1, 1, 1][i]
    uy = lerp(6, 19, t); ly = lerp(42, 29, t)
    c.arc(24, uy, 19, 12, 180, 360, 1.8); c.arc(24, ly, 19, 12, 0, 180, 1.8)
    for x, h, w in ((11, 5, 2), (17, 10, 2.8), (24, 5, 2), (31, 10, 2.8), (37, 5, 2)):
        c.eshape(fang_pts(x, uy, h, w), 0.55, 0.9, 0.7)
        c.eshape(fang_pts(x + (3 if x < 24 else -3 if x > 24 else 0), ly, h - 2, w * 0.9, True), 0.55, 0.9, 0.7)
    if i == 3:
        c.dot(24, 24, 5, 1.0); c.dot(24, 24, 9, 0.45)
    if i >= 3:
        tt = (i - 3) / 4; rnd = random.Random(21)
        for k in range(12):
            a = rnd.uniform(0, math.tau); r = lerp(4, 22, ease(tt)) * rnd.uniform(0.6, 1)
            c.edot(24 + math.cos(a) * r, 24 + math.sin(a) * r + 7 * tt * tt, rnd.choice([0.8, 1.3, 1.7]), 0.75)
    return render(c.get(), fadeout(i, 4))

# 12 박쥐 변신: 터지는 빛 속에서 박쥐들이 흩어져 날아오름
def f_batburst(i):
    c = Cv(); t = i / 7
    if i <= 2:
        c.dot(24, 26, [6, 9, 11][i], 0.5); c.dot(24, 26, [4, 5, 4][i], 0.9)
    for k, a in enumerate((-2.6, -1.9, -1.2, -0.5, 0.4, 2.7, 1.6)):
        dist = lerp(2, 22, ease(t)) * (0.8 + 0.1 * (k % 3))
        c.eshape(bat_pts(24 + math.cos(a) * dist, 25 + math.sin(a) * dist * 0.9 - 4 * t, 5 + 0.8 * (k % 2), 1 if (i + k) % 2 else -1), 0.5, 0.85, 0.9)
    return render(c.get(), fadeout(i, 5))

# 13 대흡혈: 사방의 핏빛 기운이 소용돌이치며 모여듦
def f_siphon(i):
    c = Cv(); t = i / 7
    for k in range(8):
        a0 = math.tau * k / 8; pts = []
        for tail in range(7):
            tt = max(0, t - tail * 0.035)
            r = lerp(22, 3, ease(min(1, tt * 1.15))); a = a0 + tt * 2.6
            pts.append((24 + math.cos(a) * r, 24 + math.sin(a) * r))
        c.line(pts, 1.0, 0.5); c.edot(pts[0][0], pts[0][1], 1.4, 0.8)
    cr = [0, 1, 2, 3, 4, 6, 8, 5][i]
    if cr: c.dot(24, 24, cr, 0.6); c.dot(24, 24, cr * 0.55, 0.95)
    return render(c.get(), [1, 1, 1, 1, 1, 1, 0.85, 0.45][i])

# 14 핏빛 검: 에너지가 칼날을 타고 올라 번뜩임
def f_blade(i):
    c = Cv(); a, b = (12, 40), (37, 8)
    p = [0.2, 0.45, 0.7, 0.9, 1, 1, 1, 1][i]
    e = (lerp(a[0], b[0], p), lerp(a[1], b[1], p))
    c.eline([a, e], 3.0, 0.62)
    c.eline([(7, 35), (17, 45)], 1.4, 0.5, 0.6)
    if i in (4, 5):
        L = 8 if i == 4 else 5
        c.eline([(b[0] - L, b[1]), (b[0] + L, b[1])], 1.0, 0.85); c.eline([(b[0], b[1] - L), (b[0], b[1] + L)], 1.0, 0.85)
        c.dot(b[0], b[1], 2, 1.0)
    if i >= 3:
        for k, q in enumerate((0.3, 0.55, 0.8)):
            x = lerp(a[0], b[0], q) + 3; y = lerp(a[1], b[1], q) + 3 + (i - 3) * (2 + k)
            if y < 46: c.edot(x, y, 1.1, 0.7)
    return render(c.get(), [1, 1, 1, 1, 1, 1, 0.65, 0.35][i])

# 15 생명 주입: 빛기둥이 솟고 바닥에 고리가 퍼짐
def f_infuse(i):
    c = Cv(); t = i / 7; w = [1.5, 4, 6.5, 7.5, 6.5, 5, 3.5, 2][i]
    yy, xx = np.mgrid[0:W, 0:W] / F
    col = np.clip(1 - np.abs(xx - 24) / w, 0, 1) * np.clip((41 - yy) / 4, 0, 1) * np.clip((yy - 2) / 10, 0, 1)
    c.a = np.maximum(c.a, (col * 0.95).astype(np.float32))
    rr = lerp(4, 20, ease(t)); c.ering(24, 41, rr, rr * 0.3, 1.2, 0.7)
    rnd = random.Random(9)
    for k in range(10):
        x = rnd.randint(7, 41); y = rnd.randint(18, 44) - t * rnd.randint(14, 28)
        if y > 3 and (i + k) % 3: c.line([(x - 1.2, y), (x + 1.2, y)], 0.6, 0.85); c.line([(x, y - 1.2), (x, y + 1.2)], 0.6, 0.85)
    return render(c.get(), [0.6, 0.85, 1, 1, 1, 0.85, 0.6, 0.35][i])

# 16 핏빛 사슬: 에너지 족쇄가 조여들고 고리 사슬이 붙음
def f_shackle(i):
    c = Cv(); r = [20, 15, 11, 9, 9, 9, 9, 9][i]
    for sx in (-1, 1):
        for k in range(3):
            x = 24 + sx * (r + 3 + k * 5); c.ring(x, 24 - (k % 2), 2.4, 1.8, 0.8, 0.65)
    c.ering(24, 24, r, r * 0.62, 2.2)
    for a in (45, 135, 225, 315):
        ra = math.radians(a); x, y = 24 + math.cos(ra) * r, 24 + math.sin(ra) * r * 0.62
        c.eshape([(x, y), (x + math.cos(ra) * 5 - math.sin(ra) * 2, y + math.sin(ra) * 5 + math.cos(ra) * 2),
                  (x + math.cos(ra) * 5 + math.sin(ra) * 2, y + math.sin(ra) * 5 - math.cos(ra) * 2)], 0.6, 0.85, 0.6)
    if i == 3:
        for a in range(0, 360, 60):
            ra = math.radians(a); c.eline([(24 + math.cos(ra) * 13, 24 + math.sin(ra) * 9), (24 + math.cos(ra) * 18, 24 + math.sin(ra) * 13)], 0.9, 0.85)
    return render(c.get(), [0.6, 1, 1, 1, 1, 0.75, 0.5, 0.3][i])

# 17 날아가는 것: 0 피의 창(오른쪽을 향함), 1~2 박쥐 날갯짓
def f_proj(i):
    c = Cv()
    if i == 0:
        c.eline([(5, 24), (35, 24)], 2.0, 0.6)
        c.eshape([(33, 19.5), (46, 24), (33, 28.5), (36, 24)], 0.75, 1.0, 0.7)
        for x, y in ((3, 21), (1, 26), (9, 28), (11, 20)): c.dot(x, y, 0.8, 0.55)
    elif i in (1, 2):
        c.eshape(bat_pts(24, 24, 11, 1 if i == 1 else -1), 0.5, 0.9, 1.2)
    else:
        return Image.new('RGBA', (S, S), (0, 0, 0, 0))
    return render(c.get())

# 18 비행 버프(핏빛 날개): 영웅 등 뒤에서 퍼덕이는 에너지 날개 (0~3 반복), 4~7 비어 있음
def f_aura(i):
    if i >= 4: return Image.new('RGBA', (S, S), (0, 0, 0, 0))
    c = Cv(); flap = [1, 0.2, -0.7, 0.2][i]
    wings(c, 24, 21 + [0, 1, 2, 1][i], 0.95, flap, 0.34, 0.8)
    for k, (x, y0) in enumerate(((17, 32), (24, 34), (31, 32))):
        y = y0 + ((i + k) % 4) * 2.5
        c.edot(x, y, 0.9, 0.6 - 0.1 * ((i + k) % 4))
    return render(c.get(), 0.9)

# 19 피의 참격: 오른쪽으로 날아가는 초승달 모양 핏빛 검기 (0~3 반복)
def f_slash(i):
    if i >= 4: return Image.new('RGBA', (S, S), (0, 0, 0, 0))
    c = Cv()
    # 바깥 호(두껍고 밝음)와 안쪽 호를 겹쳐 초승달
    for k, (r, w, val, sp) in enumerate(((19, 2.6, 0.8, 72), (17.2, 3.0, 0.72, 55), (15.4, 2.6, 0.6, 36))):
        c.arc(14 - (19 - r) * 0.3, 24, r * 0.75, r, -sp, sp, w, val, 1.0 if k == 0 else 0.85)
    # 끝이 가늘어지는 꼬리 물결
    for k in range(3):
        y0 = 24 + (k - 1) * 9; ph = i * 0.9 + k
        pts = [(2 + q * 2.2, y0 + math.sin(ph + q * 0.7) * 1.4) for q in range(6)]
        c.line(pts, 0.9, 0.45)
    for k in range(5):
        a = math.radians(-60 + k * 30 + i * 7)
        c.edot(14 + math.cos(a) * 16, 24 + math.sin(a) * 20, 0.9, 0.7)
    return render(c.get(), 1.0, glow=0.6, sigma=1.3)

ROWS = [f_bite, f_wings, f_slam, f_mist, f_mend, f_charm, f_bats, f_splash, f_veil, f_dread, f_nova, f_jaws,
        f_batburst, f_siphon, f_blade, f_infuse, f_shackle, f_proj, f_aura, f_slash]

def additive(bg, fx):
    b = np.asarray(bg, np.float32); f = np.asarray(fx, np.float32)
    out = b[..., :3] + f[..., :3] * (f[..., 3:4] / 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')

def floor(w, h):
    bg = Image.new('RGBA', (w, h), (44, 40, 50, 255)); d = ImageDraw.Draw(bg)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if (x // 16 + y // 16) % 2: d.rectangle([x, y, x + 15, y + 15], fill=(52, 48, 58, 255))
    return bg

if __name__ == '__main__':
    sheet = Image.new('RGBA', (S * N, S * len(ROWS)), (0, 0, 0, 0))
    for r, f in enumerate(ROWS):
        for i in range(N): sheet.alpha_composite(f(i), (i * S, r * S))
    sheet.save('vampire_fx.png')
    pv = additive(floor(*sheet.size), sheet)
    pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save('pv_all.png')
    h = 10
    pv.crop((0, 0, S * N, S * h)).resize((S * N * 3, S * h * 3), Image.NEAREST).save('pv1.png')
    pv.crop((0, S * h, S * N, S * len(ROWS))).resize((S * N * 3, S * (len(ROWS) - h) * 3), Image.NEAREST).save('pv2.png')
