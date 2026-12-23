# 1~3성 소환수 52종의 고유 대기 동작 (12-24): 이미 있는 그림(서 있는 첫 장)의 칸만 옮겨 만듦 — 몸을 새로 그리지 않음
#  시트 = 원래 장(13장, 슬라임은 8장) + 평소 대기 6장 + 고유 대기 10장. 칸은 좌우 3칸·위 5칸 넓어짐(뛰거나 물건을 던질 자리, SummonSprite.PAD_X·PAD_T)
#  python3 idle.py [확인.gif] [--nowrite]   make.py·slimes.py·slimes2.py가 시트를 새로 쓴 뒤에는 이것을 다시 돌릴 것 (make.py는 저절로 부름)
#  좌표는 넓히기 전 칸(그림 왼쪽 위 = 0,0). 이름마다 함수 하나: f(k, 's' 평소 / 'g' 고유, 장 번호) → 그림
import os, re, sys, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
OUT = os.path.join(ROOT, 'core/src/main/assets/sprites/summons'); JAVA = os.path.join(ROOT, 'core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')
PX, PT = 3, 5; NI, NG = 6, 10
sn = lambda t: math.sin(2 * math.pi * t); cs = lambda t: math.cos(2 * math.pi * t)
C = lambda s, a=255: (int(s[:2], 16), int(s[2:4], 16), int(s[4:], 16), a)
W, Y, O, R_, G_, B_, P_, K, S = (C(c) for c in ('ffffff', 'ffe066', 'ff8a2c', 'e8404c', '8ee04c', '6cc4ff', 'b878f0', '1c1620', 'a89880'))

class Kit:
    def __init__(s, name, w, h):
        a = np.asarray(Image.open(os.path.join(OUT, name + '.png')).convert('RGBA')).copy(); s.w, s.h, s.name = w, h, name
        s.slime = name.startswith('slime'); n = 8 if s.slime else 13; s.F = []
        for i in range(n):
            if a.shape[0] == h: f = np.zeros((h + PT, w + 2 * PX, 4), np.uint8); f[PT:, PX:PX + w] = a[:, i * w:(i + 1) * w]
            else: q = w + 2 * PX; f = a[:, i * q:(i + 1) * q].copy()
            s.F.append(f)
        s.H, s.Wd = h + PT, w + 2 * PX; s.bl = (s.F[0] != s.F[1]).any(2)
    def a(s, blink=False, f=0):
        o = s.F[f].copy()
        if blink: o[s.bl] = s.F[1][s.bl]
        return o
    def E(s): return np.zeros((s.H, s.Wd, 4), np.uint8)
    # ── 옮기기
    def sh(s, a, dx, dy):
        o = s.E(); H, D = s.H, s.Wd; dx, dy = int(dx), int(dy)
        o[max(0, dy):min(H, H + dy), max(0, dx):min(D, D + dx)] = a[max(0, -dy):min(H, H - dy), max(0, -dx):min(D, D - dx)]; return o
    def pr(s, a, y, d, x0=-PX, x1=99):
        """y줄 위쪽을 d칸 내려 누름 (d < 0이면 늘려 올림 — y줄을 이어 칠함)"""
        o = a.copy(); y += PT; x0 += PX; x1 = min(s.Wd, x1 + PX + 1)
        for r in range(0, y + 1):
            q = r - d; o[r, x0:x1] = a[min(q, y), x0:x1] if q >= 0 else 0
        return o
    def box(s, r): x0, y0, x1, y1 = r; return max(0, x0 + PX), max(0, y0 + PT), min(s.Wd, x1 + PX + 1), min(s.H, y1 + PT + 1)
    def cut(s, a, r, test=None, heal=True):
        x0, y0, x1, y1 = s.box(r); l = s.E(); m = np.zeros((s.H, s.Wd), bool); m[y0:y1, x0:x1] = a[y0:y1, x0:x1, 3] > 0
        if test:
            for y, x in zip(*np.where(m)): m[y, x] = bool(test(*(int(v) for v in a[y, x, :3])))
        l[m] = a[m]; o = a.copy(); o[m] = 0
        if heal:
            for y, x in zip(*np.where(m)):
                nb = [a[y + dy, x + dx] for dx, dy in ((-1, 0), (1, 0), (0, 1), (0, -1)) if 0 <= y + dy < s.H and 0 <= x + dx < s.Wd and not m[y + dy, x + dx] and a[y + dy, x + dx, 3]]
                if len(nb) >= 2: o[y, x] = min(nb, key=lambda c: int(c[0]) + int(c[1]) + int(c[2]))
        return o, l
    def ov(s, a, b): o = a.copy(); m = b[..., 3] > 0; o[m] = b[m]; return o
    def mv(s, a, r, dx, dy, test=None, under=False, heal=True):
        if not dx and not dy: return a
        b, l = s.cut(a, r, test, heal); l = s.sh(l, dx, dy); return s.ov(l, b) if under else s.ov(b, l)
    def wag(s, a, r, amp, root, axis='V'):
        """축에서 멀수록 크게 — V: 세로로 오르내림(root L·R 쪽에 붙음), H: 옆으로 흔들림(root T·B)"""
        x0, y0, x1, y1 = s.box(r); reg = a[y0:y1, x0:x1].copy(); o = a.copy(); o[y0:y1, x0:x1] = 0; n = (x1 - x0) if axis == 'V' else (y1 - y0)
        for i in range(n):
            d = (n - i) / n if root in 'RB' else (i + 1) / n; v = int(round(amp * d))
            for j in range(reg.shape[0] if axis == 'V' else reg.shape[1]):
                c = reg[j, i] if axis == 'V' else reg[i, j]; yy, xx = (y0 + j + v, x0 + i) if axis == 'V' else (y0 + i, x0 + j + v)
                if c[3] and 0 <= yy < s.H and 0 <= xx < s.Wd: o[yy, xx] = c
        return o
    def sq(s, a, r, f, root):
        """날갯짓: 뿌리(L·R·T·B) 쪽으로 f배로 접음"""
        if f >= .99: return a
        x0, y0, x1, y1 = s.box(r); reg = a[y0:y1, x0:x1].copy(); o = a.copy(); o[y0:y1, x0:x1] = 0; ax = 1 if root in 'LR' else 0; n = reg.shape[ax]; m = max(1, int(round(n * f)))
        for i in range(m):
            q = min(n - 1, int((i + .5) / m * n)); t = i + (n - m if root in 'RB' else 0)
            if ax: o[y0:y1, x0 + t] = reg[:, q]
            else: o[y0 + t, x0:x1] = reg[q]
        return o
    def turn(s, a, f, cx=None):
        """제자리 돌기: 가로로 f배 (음수면 뒤집힘)"""
        cx = (s.w / 2 if cx is None else cx) + PX; o = s.E()
        for x in range(s.Wd):
            q = int(math.floor(cx + (x + .5 - cx) / f)) if abs(f) > .05 else -1
            if 0 <= q < s.Wd: o[:, x] = a[:, q]
        return o
    # ── 덧그림
    def px(s, a, x, y, c):
        x, y = int(round(x)) + PX, int(round(y)) + PT
        if 0 <= x < s.Wd and 0 <= y < s.H:
            if c[3] == 255 or not a[y, x, 3]: a[y, x] = c
            else: k = c[3] / 255; a[y, x, :3] = (a[y, x, :3] * (1 - k) + np.array(c[:3]) * k).astype(np.uint8)
        return a
    def pts(s, a, cells, c):
        for x, y in cells: s.px(a, x, y, c)
        return a
    def star(s, a, x, y, r, c=W, d=None):
        d = d or c[:3] + (150,); s.px(a, x, y, c)
        for i in range(1, r + 1):
            for p, q in ((i, 0), (-i, 0), (0, i), (0, -i)): s.px(a, x + p, y + q, d)
        return a
    def art(s, a, x, y, g, pal):
        for j, r in enumerate(g):
            for i, ch in enumerate(r):
                if ch != '.': s.px(a, x + i, y + j, pal[ch])
        return a
    def lit(s, a, amt, r=None, test=None):
        o = a.copy(); x0, y0, x1, y1 = s.box(r or (-PX, -PT, 99, 99))
        for y in range(y0, y1):
            for x in range(x0, x1):
                c = a[y, x]
                if c[3] and (test is None or test(*(int(v) for v in c[:3]))): o[y, x, :3] = np.clip(c[:3].astype(int) + amt, 0, 255)
        return o
    def gleam(s, a, k, r=None, amt=70, wd=1):
        """비스듬한 빛 한 줄이 훑고 지나감 (x+y = k)"""
        o = a.copy(); x0, y0, x1, y1 = s.box(r or (-PX, -PT, 99, 99))
        for y in range(y0, y1):
            for x in range(x0, x1):
                c = a[y, x]
                if c[3] and abs((x - PX) + (y - PT) - k) <= wd and int(c[:3].max()) > 70: o[y, x, :3] = np.clip(c[:3].astype(int) + amt, 0, 255)
        return o
    def dust(s, a, cx, i, n=3, c=S):
        """발치 먼지: i = 0,1,2 로 퍼짐"""
        if 0 <= i < 3:
            for q in (-1, 1):
                s.px(a, cx + q * (n + i * 1.5), s.h - 2 - (i > 0), c[:3] + (230 - i * 60,))
                if i < 2: s.px(a, cx + q * (n + 1 + i * 2), s.h - 2, c[:3] + (170 - i * 50,))
        return a
    def fade(s, a, al): o = a.copy(); o[..., 3] = (o[..., 3] * al).astype(np.uint8); return o
    # ── 자주 쓰는 평소 대기
    def rest(s, i, y, blink=4): return s.br(s.a(i == blink), i, y)
    def br(s, a, i, y): return s.pr(a, y, 1) if i in (2, 3, 4) else a
    def flo(s, a, i): return s.sh(a, 0, (0, -1, -1, -1, 0, 0)[i])

warm = lambda r, g, b: r > 190 and r > b + 60
def orbit(k, a, cx, cy, rx, ry, n, ph, c, front=None, tail=0):
    """둘레를 도는 점들 — front True/False면 앞·뒤 반만"""
    for j in range(n):
        for q in range(tail, -1, -1):
            t = ph + j / n - q * .05
            if front is None or (sn(t) >= 0) == front: k.px(a, cx + rx * cs(t), cy + ry * sn(t), c[:3] + (255 if q == 0 else 120,))
    return a
A = {}
def T(f): A[f.__name__] = f; return f

# ═════ 슬라임 (원래 8장을 이어 쓰고 덧그림만)
WOB = (0, 0, 1, 1, 1, 0)
@T
def slime(k, m, i):                       # 신나게 통통 뛰기
    if m == 's': return k.a(f=WOB[i])
    f, y = ((5, 0), (3, 0), (4, -2), (4, -4), (3, -4), (3, -1), (6, 0), (5, 0), (1, 0), (0, 0))[i]; a = k.sh(k.a(f=f), 0, y)
    if i in (6, 7): k.pts(a, ((0 - (i - 6), 9 - (i - 6) * 2), (13 + (i - 6), 9 - (i - 6) * 2)), G_)
    return a
@T
def slime_blue(k, m, i):                  # 물방울을 퐁 튕겨 올렸다 되받음
    a = k.a(f=(1, 1, 0, 0, 0, 1)[i] if m == 's' else (5, 4, 1, 0, 0, 0, 0, 5, 1, 0)[i])
    if m == 's': return a
    y = {1: -1, 2: -2, 3: -4, 4: -4, 5: -2, 6: 2}.get(i)
    if y is not None: k.pts(a, ((6, y), (7, y), (6, y + 1), (7, y + 1)), C('4aa8ff')); k.px(a, 6, y, C('d8f0ff'))
    if i in (7, 8): k.pts(a, ((3 - i + 7, 3), (10 + i - 7, 3), (6, 3 - (i - 7))), C('a8dcff'))
    return a
@T
def slime_red(k, m, i):                   # 속에서 불방울이 끓어올라 터짐
    a = k.a(f=WOB[i] if m == 's' else (0, 1, 1, 0, 5, 0, 1, 1, 5, 0)[i]); E1 = C('ffb040')
    if m == 's': return k.px(a, 9, (3, 1, -1, -3, 99, 99)[i], E1)
    for t0, x in ((0, 4), (3, 9)):
        q = i - t0
        if 0 <= q < 3: k.pts(a, ((x, 9 - q * 2), (x + 1, 9 - q * 2)), C('ffd070'))
        if q == 3: k.pts(a, ((x, 3), (x + 1, 3), (x, 2), (x + 1, 2)), E1)
        if q in (4, 5): k.pts(a, ((x - q + 3, 2 - q + 4), (x + q - 2, 2 - q + 4), (x, -q + 4)), C('ff6a2c'))
    return a
@T
def slime_black(k, m, i):                 # 촛불처럼 길게 늘어나 흔들거림
    if m == 's':
        a = k.a(f=WOB[i]); return k.px(a, 1 + i % 2, 5 - i, C('5a4488', 200)) if i < 5 else a
    f = (5, 1, 3, 4, 4, 4, 4, 3, 5, 0)[i]; s = (0, 0, 1, 2, -1, -2, 1, 0, 0, 0)[i]; a = k.a(f=f); return k.wag(a, (-3, -5, 16, 11), s, 'B', 'H') if s else a
@T
def slime_heap(k, m, i):                  # 위에 얹힌 꼬마가 폴짝
    if m == 's':
        a = k.a(f=(0, 0, 1, 1, 1, 0)[i]); return k.mv(a, (5, 6, 14, 10), (0, 1, 0, 0, -1, 0)[i], 0, heal=False) if i in (1, 4) else a
    y = (1, -2, -5, -7, -8, -7, -4, 0, 1, 0)[i]; a, l = k.cut(k.a(), (6, 7, 13, 10), heal=False)
    if i in (1, 7, 8): a = k.pr(a, 15, 1)
    if i in (7, 8): y += 1
    a = k.ov(a, k.sh(l, 0, y)); return k.pts(a, ((5 - i + 7, 9), (14 + i - 7, 9)), G_) if i in (7, 8) else a
@T
def slime_helm(k, m, i):                  # 투구가 흘러내려 고쳐 씀, 날이 번쩍
    if m == 's': return k.a(f=WOB[i])
    a = k.a(); hd = (6, 9, 17, 19); d = ((1, 0), (1, 1), (2, 1), (2, 1), (1, -1), (0, -2), (0, -1), (0, 0), (0, 0), (0, 0))[i]
    a = k.mv(a, hd, *d) if any(d) else a
    if i == 5: k.star(a, 14, 10, 2)
    return k.gleam(a, 20 + (i - 6) * 5, (6, 9, 17, 16)) if i >= 6 else a
@T
def slime_frost(k, m, i):                 # 고드름이 자라며 서리가 날림
    a = k.a(f=WOB[i] if m == 's' else 0)
    if m == 's': return k.star(a, *((6, 7), (10, 5), (14, 8))[i // 2], 1, W, C('a8dcff', 160)) if i % 2 == 0 else a
    g = (0, 1, 2, 3, 3, 3, 2, 1, 0, 0)[i]; a = k.pr(a, 9, -g) if g else a
    for j, (x, y) in enumerate(((2, 4), (17, 3), (5, 1), (13, 0), (0, 8), (19, 9))):
        if 3 <= i <= 8 and (i + j) % 3 != 0: k.px(a, x + (i - 3) % 2, y + (i - 3), C('e4f6ff' if j % 2 else '9cd4ff'))
    return a
@T
def slime_crystal(k, m, i):               # 빛이 수정 셋을 차례로 훑음
    a = k.a(f=WOB[i] if m == 's' else 0)
    if m == 's': return k.star(a, *((4, 11), (11, 8), (17, 10))[i // 2], 1) if i % 2 else a
    a = k.gleam(a, 14 + i * 2, (0, 0, 23, 16), 80, 1)
    return k.star(a, *{2: (4, 11), 4: (11, 8), 5: (11, 8), 8: (17, 10)}[i], 3 if i == 5 else 2, W, C('a8dcff', 190)) if i in (2, 4, 5, 8) else a
@T
def slime_flame(k, m, i):                 # 머리의 불이 확 치솟음
    if m == 's':
        a = k.a(f=(0, 1, 2, 1, 2, 0)[i]); return k.px(a, 7 + i, 5 - i, C('ffb040', 230))
    g = (0, 1, 3, 5, 6, 6, 4, 2, 1, 0)[i]; a = k.a(f=(5, 0, 1, 2, 1, 2, 1, 0, 0, 0)[i])
    if g: a = k.pr(a, 8, -g); a = k.wag(a, (5, -5, 14, 8), (1, -1)[i % 2], 'B', 'H')
    for j, x in enumerate((4, 8, 12, 15)):
        if 3 <= i <= 8: k.px(a, x + (i + j) % 2, 6 - (i * 2 + j * 3) % 10, C('ff8a2c' if j % 2 else 'ffd060', 235))
    return a
@T
def slime_lava(k, m, i):                  # 굳은 껍질 틈이 달아오르다 용암이 튐
    hot = lambda r, g, b: r > 200 and g > 90
    a = k.a(f=(0, 0, 1, 1, 1, 0)[i] if m == 's' else (0, 0, 0, 1, 1, 5, 0, 0, 0, 0)[i])
    if m == 's': return k.lit(a, (0, 20, 40, 50, 30, 10)[i], test=hot)
    a = k.lit(a, (20, 45, 70, 90, 100, 60, 40, 20, 10, 0)[i], test=hot)
    if 4 <= i <= 8:
        q = i - 4
        for v, u in ((-3, 7), (3, 8), (-1.4, 10), (1.6, 9)): k.pts(a, ((11 + v * q, 9 - u * q * .55 + q * q * 1.35),), O if q % 2 else Y)
    return a
@T
def slime_shadow(k, m, i):                # 그림자로 녹아 눈만 남았다 솟아오름
    if m == 's': return k.a(f=WOB[i])
    a = k.a(f=(5, 6, 7, 7, 7, 7, 6, 3, 1, 0)[i])
    if 2 <= i <= 5:
        o = (0, -2, 2, 0)[i - 2]; k.pts(a, ((7 + o, 16), (12 + o, 16)), C('ff5c94')); k.pts(a, ((6 + o, 16), (13 + o, 16)), C('a82858'))
    for j in range(3):
        if 1 <= i <= 6: k.px(a, 3 + j * 6 + (i + j) % 2, 13 - (i * 2 + j * 3) % 9, C('5c468c', 200))
    return a
@T
def slime_void(k, m, i):                  # 큰 눈이 두리번, 촉수가 너울거림
    a = k.a(); s = sn(i / (6 if m == 's' else 5)); a = k.wag(a, (2, 6, 8, 13), s * 1.4, 'B', 'H'); a = k.wag(a, (18, 6, 23, 13), -s * 1.4, 'B', 'H')
    if m == 's':
        return k.px(a, 4 + (i % 3) * 8, 7 - i % 2, P_)
    p = ((0, 0), (-1, 0), (-2, 0), (-2, 0), (0, -1), (2, 0), (2, 0), (1, 0), None, (0, 0))[i]
    if p is None: k.pts(a, [(x, y) for x in range(10, 17) for y in (16, 18)], C('0a0616')); return k.pts(a, [(x, 17) for x in range(10, 17)], C('b060ff'))
    k.px(a, 13, 17, C('f4e4ff')); return k.px(a, 13 + p[0], 17 + p[1], C('200838'))

# ═════ 1성
def blade(k, a, x, y, q, L=C('d8e0f0'), D=C('8890a8'), H=C('7a4a28')):
    v = ((0, -1), (1, 0), (0, 1), (-1, 0))[q % 4]
    for j, c in ((2, L), (1, L), (0, D), (-1, H)): k.px(a, x + v[0] * j, y + v[1] * j, c)
    return a
@T
def goblin(k, m, i):                      # 단검을 빙글 던졌다 받음
    if m == 's':
        a = k.a(i == 4); a = k.wag(a, (1, 6, 3, 9), -1, 'R') if i in (1, 2) else a; return k.br(a, i, 13)
    a = k.a(i == 9); a, l = k.cut(a, (11, 10, 12, 14), heal=False)
    if i in (0, 9): return k.ov(a, l)
    if i in (1, 8): a = k.pr(a, 13, 1)
    return blade(k, a, 13, (0, 8, 4, 1, -1, -1, 1, 4, 9)[i], i)
@T
def earth_wisp(k, m, i):                  # 돌조각이 몸 둘레를 빠르게 돎
    a = k.a(m == 's' and i == 4); a, l = k.cut(a, (2, 6, 4, 8), heal=False); a, r = k.cut(a, (15, 10, 17, 12), heal=False)
    if m == 's': y = (0, -1, -1, -1, 0, 0)[i]; a = k.sh(a, 0, y); return k.ov(k.ov(a, k.sh(l, 0, -y)), k.sh(r, 0, -y))
    a = k.lit(a, (0, 25, 50, 60, 60, 60, 50, 35, 15, 0)[i], (6, 7, 13, 12), warm); st = l[6 + PT:9 + PT, 2 + PX:5 + PX]
    for fr in (0, 1):
        q = k.E()
        for j in range(3):
            t = i / 10 * 1.0 + j / 3 + .45; x, y = int(round(8.5 + 9.5 * cs(t))), int(round(8 + 3.5 * sn(t)))
            if (sn(t) >= 0) != bool(fr): continue
            for yy in range(3):
                for xx in range(3):
                    if st[yy, xx, 3]: k.px(q, x + xx - 1, y + yy - 1, tuple(int(v) for v in st[yy, xx]))
        a = k.ov(a, q) if fr else k.ov(q, a)
    return a
FLAP = (1, .7, .4, .7, 1, .85)
@T
def fairy(k, m, i):                       # 반짝이를 뿌리며 한 바퀴 돎
    a = k.a(m == 's' and i == 4); a, _ = k.cut(a, (6, 14, 6, 14), heal=False); a, _ = k.cut(a, (12, 15, 12, 15), heal=False)
    a = k.sq(a, (3, 2, 7, 9), FLAP[i % 6], 'R')
    if m == 's':
        a = k.flo(a, i); return k.pts(a, ((6, 13 + i % 3), (12, 14 + (i + 1) % 3)), W)
    f = (1, .7, .25, -.6, -1, -1, -.6, -.2, .6, 1)[i]; a = k.sh(k.turn(a, f, 9.5), 0, (0, -1, -2, -2, -2, -2, -2, -1, -1, 0)[i])
    for j, c in enumerate((W, Y, C('ffb0e0'), B_)): k.px(a, 9.5 + 8 * cs(i / 9 + j / 4), 14 - i * .9 - j + 1, c)
    return a
@T
def mud_golem(k, m, i):                   # 두 주먹으로 가슴을 번갈아 침
    M = C('8a5c34')
    if m == 's': a = k.rest(i, 11); return k.px(a, 3, 10 + i, M) if i > 0 else a
    a = k.a(); hit = i in (2, 4, 6, 8)
    if i in (1, 2, 5, 6): a = k.mv(a, (1, 6, 4, 10), 3 if hit else -1, 0 if hit else -1)
    if i in (3, 4, 7, 8): a = k.mv(a, (13, 6, 16, 10), -3 if hit else 1, 0 if hit else -1)
    if hit: a = k.sh(a, 1 if i in (2, 6) else -1, 0); k.pts(a, ((6, 4 - i % 3), (12, 5 - i % 2), (9, 12)), M)
    return a
@T
def horn_rabbit(k, m, i):                 # 귀를 쫑긋하고 깡충
    if m == 's': a = k.a(i == 4); a = k.wag(a, (5, 1, 9, 5), (0, -1, 0, 1, 0, 0)[i], 'B', 'H') if i in (1, 3) else a; return k.br(a, i, 12)
    a = k.a(); y = (0, 0, -3, -5, -5, -3, 0, 0, 0, 0)[i]
    if i in (0, 1, 6): a = k.pr(a, 12, 2 if i else 1)
    if 2 <= i <= 4: a = k.wag(a, (5, 1, 9, 5), -1, 'B', 'H')
    if i in (7, 8): a = k.wag(a, (1, 8, 4, 12), (1, -1)[i - 7], 'R')
    return k.dust(k.sh(a, 0, y), 9, i - 6)
@T
def mushling(k, m, i):                    # 갓을 눌렀다 포자를 퐁
    cap = (2, 0, 15, 7)
    if m == 's': return k.pr(k.a(i == 4), 8, 1) if i in (2, 3) else k.a(i == 4)
    a = k.a(1 <= i <= 3); d = (1, 2, 2, -1, -2, -1, 0, 0, 0, 0)[i]; a = k.pr(a, 8, d) if d else a
    if i >= 3:
        q = i - 3
        for j, (x, y, v) in enumerate(((4, 3, -.7), (7, 0, -.3), (10, 1, .2), (13, 3, .7), (8, -1, 0), (2, 5, -.9), (15, 5, .9))):
            if q < 6: k.px(a, x + v * q, y - q * .8 + (j % 2), C('fff0b0' if j % 2 else 'ffd878', 255 - q * 30))
    return a
@T
def firefly(k, m, i):                     # 빛 꼬리를 끌며 8자로 맴돎
    a = k.a(m == 's' and i == 4); a = k.sq(a, (5, 4, 11, 6), (1, .4)[i % 2], 'B'); tail = (1, 9, 6, 13)
    if m == 's':
        a = k.lit(a, (-40, -15, 20, 45, 20, -15)[i], tail); a = k.flo(a, i); return k.pts(a, ((1, 10), (2, 14), (0, 12)), C('ffe878', 130)) if i == 3 else a
    pos = lambda q: (3 * sn(q / 10), -1.6 + 2.6 * sn(q / 5) * .9); x, y = pos(i); a = k.sh(k.lit(a, 45, tail), round(x), round(y)); o = k.E()
    for j in range(1, 5):
        u, v = pos(i - j); k.px(o, 3 + u - j * .9, 12 + v, C('ffe878', 210 - j * 40))
    return k.ov(o, a) if 0 < i < 9 else k.a()

# ═════ 2성
@T
def stone_golem(k, m, i):                 # 작은 새가 날아와 어깨에 앉았다 감
    core = lambda r, g, b: b > 200 and b > r + 60
    if m == 's': return k.lit(k.rest(i, 11), (-30, -10, 20, 45, 20, -10)[i], test=core)
    a = k.a(i == 5); fly = i in (0, 1, 8, 9); bp = {'b': C('4c9cf0'), 'd': C('2458a8'), 'y': Y, 'k': K}
    x, y = ((19, -4), (17, 0), (14, 2), (14, 2), (14, 1), (14, 2), (14, 2), (14, 1), (12, -2), (9, -5))[i]
    return k.art(a, x, y, (['.d..', 'dbky', '.bb.'] if i % 2 else ['....', 'dbky', 'dbb.']) if fly else (['..bk', 'dbby', '.b..'] if i not in (3, 6) else ['....', '.bbk', 'dbby']), bp)
@T
def kobold(k, m, i):                      # 창을 번쩍번쩍 들어 올리며 기합
    if m == 's': a = k.a(i == 4); a = k.mv(a, (4, 2, 5, 3), 0, 1) if i == 1 else a; return k.br(a, i, 12)
    d = (1, -2, -4, -4, 0, 1, -3, -5, -2, 0)[i]; a = k.mv(k.a(), (11, 0, 13, 14), 0, d)
    if i in (0, 5): a = k.pr(a, 13, 1)
    return k.star(a, 11, -2 if i == 7 else 0, 1) if i in (3, 7) else a
@T
def goblin_shaman(k, m, i):               # 지팡이를 들자 푸른 넋불 둘이 돎
    fl = ((13, 1), (12, 1), (13, 0))[i % 3]
    if m == 's': a = k.px(k.a(i == 4), *fl, C('d8ff90')); return k.br(a, i, 13)
    u = (0, 1, 2, 2, 2, 2, 2, 1, 0, 0)[i]; a = k.mv(k.a(), (12, 1, 15, 12), 0, -u); k.px(a, fl[0], fl[1] - u, C('d8ff90'))
    if 1 <= i <= 8: q = orbit(k, k.E(), 8, 9, 9.5, 4, 2, i / 8, C('a8ff70'), False, 3); a = orbit(k, k.ov(q, a), 8, 9, 9.5, 4, 2, i / 8, C('c8ff90'), True, 3)
    return a
@T
def gray_wolf(k, m, i):                   # 코를 땅에 대고 킁킁
    if m == 's': a = k.wag(k.a(i == 4), (1, 5, 3, 10), (0, -1, 0, 1, 0, 0)[i], 'R'); return a
    d = (0, 1, 2, 3, 3, 3, 3, 2, 1, 0)[i]; a = k.a(); a = k.mv(a, (10, 2, 17, 10), 0, d) if d else a
    if i in (4, 6): k.pts(a, ((18, 13), (19, 12)), C('e8e8f0', 190))
    return k.wag(a, (1, 5, 3, 10), (-1, 1)[i % 2], 'R') if i in (4, 5, 6, 7) else a
@T
def spike_turtle(k, m, i):                # 껍데기 속으로 쏙, 빼꼼
    if m == 's': return k.mv(k.a(i == 4), (13, 7, 16, 12), 0, (0, 0, 1, 1, 0, 0)[i])
    a = k.a(i == 7); d = (1, 3, 5, 5, 5, 5, 2, 2, 1, 0)[i]; dn = (0, 1, 2, 2, 2, 2, 1, 1, 0, 0)[i]
    a, hd = k.cut(a, (13, 7, 16, 12), heal=False); b, sh = k.cut(a, (0, 0, 13, 10), heal=False); hd = k.sh(hd, -d, 0)
    if d >= 5: hd = k.E()
    o = k.ov(k.ov(b if dn < 2 else k.E(), hd), k.sh(sh, 0, dn + (1 if dn == 2 else 0)))
    if i == 4: o = k.sh(o, 1, 0)
    return k.dust(o, 7, i - 2, 6)
@T
def sapling(k, m, i):                     # 잎사귀에 꽃 세 송이가 피었다 짐
    a = k.a(m == 's' and i == 4)
    if m == 's': return k.wag(a, (2, 0, 15, 7), sn(i / 6) * 1.2, 'B', 'H')
    PK, PD = C('ff9cc8'), C('e85c98')
    for j, (x, y) in enumerate(((5, 4), (9, 2), (12, 5))):
        q = i - j
        if q == 1: k.px(a, x, y, PD)
        elif 2 <= q <= 6: k.pts(a, ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)), PK); k.px(a, x, y, Y)
        elif q >= 7: k.px(a, x + (q % 2), y + (q - 6) * 3, PK)
    return a
@T
def frog_knight(k, m, i):                 # 날파리를 혀로 낚아챔
    if m == 's': return k.rest(i, 7)
    a = k.a(i in (8,)); T1 = C('f07898'); fl = {0: (18, 1), 1: (16, 3), 2: (18, 4), 3: (17, 5)}
    if i in fl: k.px(a, *fl[i], K); k.px(a, fl[i][0] + (1 if i % 2 else -1), fl[i][1] - 1, C('d8e8f0', 200))
    n = {3: 2, 4: 5, 5: 3}.get(i, 0)
    for q in range(n): k.px(a, 14 + q, 6, T1)
    if i in (4, 5): k.px(a, 14 + n, 6, K)
    return k.pr(a, 7, 1) if i in (6, 7) else a
@T
def cockatrice(k, m, i):                  # 부리로 땅을 콕콕 쪼기
    if m == 's': return k.wag(k.a(i == 4), (1, 7, 7, 12), (0, -1, -1, 0, 1, 0)[i], 'R')
    d = (1, 3, 5, 3, 5, 2, 0, 0, 0, 0)[i]; a = k.a(i == 8); a = k.pr(a, 9, d, 10) if d else a
    if i in (2, 4): k.pts(a, ((18, 14), (19, 13 if i == 2 else 15)), C('d8c090'))
    return k.wag(a, (1, 7, 7, 12), (-2, 0)[i % 2], 'R') if i in (6, 7, 8) else a

# ═════ 3성
@T
def lizardman(k, m, i):                   # 갈라진 혀를 날름, 검이 번쩍
    a = k.wag(k.a(m == 's' and i == 4), (1, 11, 6, 16), sn(i / (6 if m == 's' else 5)) * 1.6, 'R')
    if m == 's': return k.br(a, i, 11)
    n = (0, 1, 3, 1, 3, 0, 0, 0, 0, 0)[i]; T1 = C('e83c5c')
    for q in range(n): k.px(a, 18 + q, 7, T1)
    if n == 3: k.px(a, 20, 6, T1); k.px(a, 20, 8, T1); k.px(a, 20, 7, (0, 0, 0, 0))
    if i >= 5: a = k.gleam(a, 23 + (i - 5) * 2, (15, 7, 17, 13), 90, 1)
    return k.star(a, 16, 8, 2) if i == 6 else a
@T
def rock_golem(k, m, i):                  # 몸을 부르르 떨어 돌 부스러기를 털어 냄
    cr = lambda r, g, b: b > r + 40 and b > 150
    if m == 's': return k.lit(k.rest(i, 12), (0, 20, 50, 60, 30, 0)[i], test=cr)
    a = k.a(); s = (0, 1, -1, 1, -1, 1, -1, 0, 0, 0)[i]; a = k.sh(k.lit(a, 40 if s else 0, test=cr), s, 0)
    for j, x in enumerate((0, 4, 14, 18)):
        q = i - 1 - j % 2
        if 0 <= q < 6: k.px(a, x + (-1 if j < 2 else 1) * q * .4, 4 + q * 2.2, C('9c6c58' if j % 2 else 'c09478'))
    return k.dust(a, 9, i - 6, 7)
@T
def magitech(k, m, i):                    # 외눈이 좌우로 훑으며 빛줄기를 쏨
    a, _ = k.cut(k.a(m == 's' and i == 4), (6, 13, 12, 16), heal=False); q = i % 3; L1, L2 = C('d8f8ff'), C('5cc0ff')
    k.pts(a, ((8, 13), (9, 13)), L2); k.pts(a, ((8, 14), (9, 14)), L1); k.pts(a, ((7, 14), (10, 14)) if q != 1 else (), L2); k.pts(a, ((8, 15), (9, 15)) if q else ((8, 15),), L2); k.px(a, 8 + q % 2, 16, C('5cc0ff', 150))
    if m == 's': return k.flo(a, i)
    e = (0, -1, -1, 0, 1, 2, 2, 1, 0, 0)[i]; k.px(a, 8, 7, C('14283c')); k.px(a, 8 + e, 7, C('a8f8ff'))
    if 4 <= i <= 7:
        t = (3, 6, 9, 12)[i - 4]
        for q in range(1, 9): k.px(a, 9 + e + q, 7 + (t - 7) * q / 8, C('6ce8ff', 170 if q % 2 else 110))
    return k.pts(a, ((6 - i % 2, 0 - (i - 7)), (11 + i % 2, 0 - (i - 7))), C('e8ecf4', 190)) if i >= 7 else a
@T
def elf_archer(k, m, i):                  # 화살을 꺼내 시위에 메겨 겨눠 봄
    if m == 's': a = k.a(i == 4); a = k.wag(a, (2, 4, 4, 7), -1, 'R') if i == 1 else a; return k.br(a, i, 12)
    a = k.a(i == 9); d = (None, 3, 2, 0, -2, -3, -3, -1, 2, None)[i]
    if d is None: return a
    y = 9
    for x in range(8 + d, 17 + d): k.px(a, x, y, C('d8b070'))
    k.pts(a, ((17 + d, y), (18 + d, y)), W); k.pts(a, ((8 + d, y - 1), (8 + d, y + 1)), C('8ee04c'))
    return k.star(a, 18 + d, y, 1) if i == 6 else a
@T
def orc_warrior(k, m, i):                 # 도끼를 치켜들고 포효
    if m == 's': a = k.rest(i, 13); return k.pts(a, ((12, 7), (13, 6)), C('e8ecf0', 170)) if i == 5 else a
    u = (-1, 2, 5, 6, 6, 6, 6, 4, 1, 0)[i]; a = k.mv(k.a(), (12, 8, 15, 14), 0, -u)
    if 3 <= i <= 6:
        a = k.sh(a, (1, 0)[i % 2], 0); q = (i - 3) % 2
        k.pts(a, ((12 + q, 6), (13 + q, 4 - q), (13 + q, 7 + q)), Y)
    return a
@T
def centaur(k, m, i):                     # 앞발로 땅을 긁음
    a = k.wag(k.a(m == 's' and i == 4), (1, 9, 5, 13), sn(i / (6 if m == 's' else 4)) * 1.5, 'R')
    if m == 's': return a
    d = ((0, 0), (1, -2), (2, -2), (1, 0), (-1, 0), (1, -2), (2, -2), (1, 0), (-1, 0), (0, 0))[i]; a = k.mv(a, (12, 14, 14, 17), *d)
    if i in (4, 8): k.pts(a, ((9, 15), (8, 14), (7, 16)), S)
    return k.pts(a, ((8, 13), (6, 15)), S[:3] + (150,)) if i in (5, 9) else a
@T
def salamander(k, m, i):                  # 작은 불씨를 후 내뿜음
    a = k.a(m == 's' and i == 4); a = k.wag(a, (3, 2, 8, 7), (0, 1, 0, -1, 0, 1)[i % 6], 'B', 'H'); k.px(a, 5 + i % 2, (2, 1, 0)[i % 3], C('ff9a30', 230))
    if m == 's': return k.br(a, i, 10)
    if i in (1, 2): a = k.pr(a, 9, 1)
    if 3 <= i <= 6:
        q = i - 3; k.pts(a, ((20, 9), (21, 9)) if q < 3 else (), Y); k.pts(a, ((21 + q * .5, 8), (22, 9 - q * .5), (22, 10)), O)
    return k.pts(a, ((21, 7 - (i - 6)), (22, 5 - (i - 6))), C('8c8088', 190)) if i >= 6 else a
@T
def dark_elf(k, m, i):                    # 그림자에 스며들어 사라졌다 나타남
    if m == 's': a = k.a(i == 4); a = k.wag(a, (2, 3, 4, 8), -1, 'R') if i in (1, 2) else a; return k.br(a, i, 11)
    al = (1, .75, .45, .2, 0, 0, .2, .5, .8, 1)[i]; a = k.fade(k.a(), al)
    if 2 <= i <= 7: k.px(a, 9, 6, C('ff4c68'))
    for j in range(6):
        if 1 <= i <= 7: k.px(a, 4 + j * 2 + (i + j) % 2, 15 - (i * 2 + j * 5) % 13, C('4c3a78' if j % 2 else '2c2048', 210))
    return k.gleam(a, 21 + i - 7, (12, 8, 15, 12), 90) if i >= 8 else a

# ═════ 진화 2·3성
@T
def goblin_warlock(k, m, i):              # 넋불 셋이 해골 투구 위를 돎
    a = k.a(m == 's' and i == 4); k.px(a, 16, (1, 0, 1)[i % 3], C('b8ffa0')); k.px(a, 15 + (i % 2) * 2, 2, C('58d858'))
    if m == 's': return k.br(a, i, 14)
    if 1 <= i <= 8:
        r = 9 if 2 <= i <= 7 else 5; q = orbit(k, k.E(), 9, 2, r, 3, 3, i / 8, C('50e070'), False, 2); a = orbit(k, k.ov(q, a), 9, 2, r, 3, 3, i / 8, C('b8ffa0'), True, 2)
        a = k.lit(a, 60 if i in (4, 5) else 25, (5, 5, 12, 7), lambda r, g, b: r < 90)
    return a
@T
def rock_spirit(k, m, i):                 # 두 주먹으로 땅을 쿵, 돌이 튀어 오름
    L, R, p, q = (1, 8, 5, 13), (16, 8, 20, 13), (3, 14, 5, 16), (14, 14, 16, 16); a = k.a(m == 's' and i == 4)
    if m == 's': y = (0, -1, -1, -1, 0, 0)[i]; a = k.mv(a, p, 0, -y, heal=False); a = k.mv(a, q, 0, -y, heal=False); a = k.mv(a, L, 0, -y); return k.mv(k.sh(a, 0, y), (15, 7, 21, 13), 0, 0)
    u = (-1, -3, -4, 3, 3, 2, 1, 0, 0, 0)[i]; a = k.mv(k.mv(a, L, 0, u), R, 0, u); j = (0, 0, 0, -2, -5, -6, -5, -3, 0, 0)[i]
    a = k.mv(k.mv(a, p, 0, j, heal=False), q, 0, j, heal=False); return k.dust(k.sh(a, 0, 1) if i == 3 else a, 10, i - 3, 8)
@T
def earth_spirit(k, m, i):                # 돌을 띄워 머리 위에 고리로 세움
    a = k.lit(k.a(m == 's' and i == 4), (0, 20, 45, 60, 40, 15)[i] if m == 's' else (10, 40, 60, 80, 80, 80, 60, 40, 20, 0)[i], (8, 8, 12, 12), warm)
    if m == 's': return k.flo(a, i)
    P = ((5, 14, 7, 17), (14, 14, 16, 17)); gl = []
    for r in P: a, l = k.cut(a, r, heal=False); x0, y0, _, _ = k.box(r); gl.append(l[y0:y0 + 3, x0:x0 + 3])
    t = (0, .35, .75, 1, 1, 1, 1, .6, .2, 0)[i]
    for j, g in enumerate(gl):
        ph = j / 2 + (i - 3) / 8 * (t == 1); tx, ty = 9.5 + 8 * cs(ph + .5), -1.5 + 2 * sn(ph + .5); x, y = (5, 14)[j], 14; x = x + (tx - x) * t; y = y + (ty - y) * t
        for yy in range(3):
            for xx in range(3):
                if g[yy, xx, 3]: k.px(a, x + xx, y + yy, tuple(int(v) for v in g[yy, xx]))
    return k.dust(a, 10, i - 8, 5)
@T
def flower_fairy(k, m, i):                # 발치에 꽃밭이 피고 꽃잎이 날아오름
    a = k.sq(k.a(m == 's' and i == 4), (3, 3, 7, 11), FLAP[i % 6], 'R'); PK = C('ff8cc0')
    if m == 's': a = k.flo(a, i); return k.px(a, 3 + i, 12 + i // 2, PK)
    a = k.sh(a, 0, (0, -1, -2, -2, -2, -2, -2, -1, -1, 0)[i])
    for j, x in enumerate((2, 7, 12, 17)):
        q = i - j // 2
        if 2 <= q <= 7: k.px(a, x, 16, C('4ca83c')); c = (PK, C('ffd0e8'), Y, PK)[j]; k.px(a, x, 15, c); k.pts(a, ((x - 1, 15), (x + 1, 15), (x, 14)) if q >= 3 else (), c); k.px(a, x, 15, Y if j != 2 else W)
        if 4 <= i <= 8: k.px(a, x + sn(i / 5 + j / 4) * 1.5, 13 - (i - 4) * 3 + j % 2, C('ffb8dc'))
    return a
@T
def fairy_princess(k, m, i):              # 별 지팡이로 별빛 호를 그림
    a = k.sq(k.a(m == 's' and i == 4), (3, 2, 8, 12), FLAP[i % 6], 'R')
    if m == 's': a = k.star(a, 19, 8, 1 + i % 2, C('fffbc0'), C('ffe066', 150)); return k.flo(a, i)
    u = (0, 2, 5, 7, 7, 5, 3, 1, 0, 0)[i]; a = k.mv(a, (16, 7, 20, 11), (0, 0, -1, -2, -2, 0, 0, 0, 0, 0)[i], -u)
    for j in range(min(7, i)):
        t = .05 - j * .07; q = i - j
        if q < 7: k.star(a, 11 + 12 * cs(t), 7 + 11 * sn(t), 1 if q < 3 else 0, C('fff4a0' if j % 2 else 'ffc0f0', 255 - q * 25), C('ffe066', 90))
    return a
@T
def thunder_rabbit(k, m, i):              # 털에 정전기가 파지직
    a = k.a(m == 's' and i == 4); tl = (1, 8, 4, 13); a = k.lit(a, (0, 40)[i % 2], tl)
    if m == 's': a = k.wag(a, (6, 0, 10, 5), -1, 'B', 'H') if i == 2 else a; return k.pts(a, ((0, 8), (1, 7)), Y) if i in (1, 4) else a
    on = 2 <= i <= 7; a = k.sh(k.lit(a, 45 if on and i % 2 else 0), (1 if i % 2 else 0) if on else 0, 0)
    if i in (0, 1): a = k.pr(a, 12, 1)
    if on:
        for j in range(3):
            x, y = ((-1, 3), (6, -3), (18, 9), (15, -2), (0, 12), (20, 4))[(i + j * 2) % 6]; k.pts(a, ((x, y), (x + 1, y + 1), (x, y + 2), (x + 1, y + 3)), Y); k.px(a, x + 1, y + 1, W)
    return a
@T
def war_rabbit(k, m, i):                  # 쌍단검으로 허공에 잽, 잽
    a = k.a(m == 's' and i == 4); L, R = (1, 14, 4, 18), (15, 13, 18, 17)
    if m == 's': a = k.wag(a, (4, 0, 7, 5), -1, 'B', 'H') if i == 1 else a; return k.br(a, i, 14)
    j = i % 5; a = k.sh(a, 0, (0, 0, -1, 0, 0)[j]); s = i < 5; r = R if s else L
    a = k.mv(a, (r[0], r[1] - 1, r[2], r[3]), (-1, 2, 3, 1, 0)[j] if s else (1, 3, 4, 2, 0)[j], (0, -2, -3, -1, 0)[j])
    return k.pts(a, ((19, 11), (20, 10), (21, 9)) if s else ((9, 11), (10, 10), (11, 9)), C('f0f4ff', 210)) if j == 2 else a
@T
def mush_brawler(k, m, i):                # 권투 자세로 원, 투
    L, R = (1, 9, 5, 13), (15, 9, 18, 13); a = k.a(m == 's' and i == 4)
    if m == 's': a = k.mv(a, L, 0, -(i % 3 == 1)); return k.mv(a, R, 0, -(i % 3 == 2))
    d = (0, 3, 1, 0, 0, 0, 0, 3, 1, 0)[i]; e = (0, 0, -1, -3, -1, 0, 0, 0, 0, 0)[i]; a = k.mv(a, R, d, -1 if d == 3 else 0); a = k.mv(a, L, e, -1 if e == -3 else 0)
    if d == 3: k.pts(a, ((22, 8), (22, 13)), Y)
    if e == -3: k.pts(a, ((-3, 8), (-3, 13)), Y)
    return k.pr(a, 13, 1) if i in (0, 5, 6) else a
@T
def mush_knight(k, m, i):                 # 창을 땅에 쿵 짚고 방패를 세움
    a = k.a(m == 's' and i == 4); sp, sd = (16, 1, 19, 17), (1, 9, 6, 16)
    if m == 's': return k.br(a, i, 15)
    u = (0, -3, -5, 0, 0, 0, 0, 0, 0, 0)[i]; v = (0, 0, 0, 0, -2, -3, -3, -3, -1, 0)[i]; a = k.mv(k.mv(a, sp, 0, u), sd, 1 if v <= -2 else 0, v)
    if i >= 3: k.dust(a, 17, i - 3, 1)
    if 5 <= i <= 7: a = k.gleam(a, 10 + (i - 5) * 4, (1, 5, 8, 14), 80)
    return k.star(a, 5, 9, 2) if i == 6 else a
@T
def lantern_fly(k, m, i):                 # 등불이 꺼졌다 환하게 다시 켜짐
    ln = (1, 8, 6, 15); a = k.sq(k.a(m == 's' and i == 4), (5, 2, 13, 4), (1, .4)[i % 2], 'B')
    if m == 's': return k.flo(k.lit(k.wag(a, ln, sn(i / 6) * 1.3, 'T', 'H'), (0, 15, 30, 15, 0, -15)[i], ln, warm), i)
    a = k.lit(a, (-30, -80, -140, -160, -160, -60, 90, 70, 40, 10)[i], ln, lambda r, g, b: r > 100)
    if i in (3, 4): k.px(a, 4, 7 - (i - 3) * 2, C('8c8088', 200))
    if i in (6, 7, 8):
        r = 4 + i - 6; k.pts(a, [(4 + round(r * cs(t / 8)), 11 + round(r * sn(t / 8))) for t in range(8)], C('ffe066', 230 - (i - 6) * 60))
    return a
@T
def star_fly(k, m, i):                    # 꼬리별에서 별이 나와 별자리를 이룸
    st = (3, 8, 9, 16); a = k.a(m == 's' and i == 4); a, _ = k.cut(a, (2, 15, 2, 15), heal=False); a, _ = k.cut(a, (12, 14, 12, 14), heal=False); a = k.sq(a, (5, 2, 12, 5), (1, .5)[i % 2], 'B'); a = k.lit(a, (0, 15, 35, 45, 25, 10)[i % 6], st, warm)
    if m == 's': a = k.flo(a, i); return k.pts(a, ((1, 13 + i % 4), (12, 13 + (i + 2) % 4)), C('fffbd0'))
    V = ((1, 2), (6, -3), (12, -2), (18, -4), (22, 2)); t = min(1, i / 3)
    if 3 <= i <= 7:
        for (x0, y0), (x1, y1) in list(zip(V, V[1:]))[:i - 2]:
            for q in range(1, 6): k.px(a, x0 + (x1 - x0) * q / 6, y0 + (y1 - y0) * q / 6, C('a8c8ff', 130)) if not a[min(k.H - 1, int(round(y0 + (y1 - y0) * q / 6)) + PT), min(k.Wd - 1, int(round(x0 + (x1 - x0) * q / 6)) + PX), 3] else None
    for j, (x, y) in enumerate(V):
        if 0 < i < 9: k.star(a, 6 + (x - 6) * t, 12 + (y - 12) * t, 1 if t == 1 and (i + j) % 3 == 0 else 0, C('fff8b0'), C('ffe066', 140))
    return a
@T
def kobold_captain(k, m, i):              # 도끼 자루로 땅을 두 번 쿵쿵
    a = k.wag(k.a(m == 's' and i == 4), (1, 11, 5, 18), sn(i / (6 if m == 's' else 5)) * 1.5, 'T', 'H')
    if m == 's': return k.br(a, i, 14)
    a = k.mv(a, (15, 1, 19, 17), 0, (-2, -4, 0, 0, -3, -5, 0, 0, 0, 0)[i])
    if i in (2, 6): a = k.pr(a, 15, 1, -3, 14)
    k.dust(a, 17, i - 2 if i < 5 else i - 6, 1); return k.gleam(a, 17 + (i - 7) * 3, (14, 1, 19, 5), 80) if i >= 7 else a
@T
def silver_wolf(k, m, i):                 # 고개를 젖혀 길게 울부짖음
    a = k.wag(k.a(m == 's' and i == 4), (2, 4, 6, 9), (0, -1, 0, 1, 0, 0)[i % 6], 'R')
    if m == 's': return k.gleam(a, 10 + i * 3, (7, 6, 16, 11), 35)
    u = (1, 0, -2, -4, -4, -4, -4, -3, -1, 0)[i]; a = k.wag(a, (14, 0, 23, 9), u, 'L') if u < 0 else k.pr(a, 9, 1, 14)
    if 3 <= i <= 7:
        for j in range(2):
            r = 2 + ((i - 3) * 1.5 + j * 3) % 6
            for q in (-.17, -.11, -.05): k.px(a, 21 + r * cs(q) * .7, 1 + r * sn(q), C('d8ecff', 220 - int(r) * 22))
    return a
@T
def iron_turtle(k, m, i):                 # 쇠껍데기를 자랑하듯 번쩍, 발을 쿵
    a = k.mv(k.a(m == 's' and i == 4), (18, 5, 21, 12), 0, (0, 0, 1, 1, 0, 0)[i % 6] if m == 's' else 0)
    if m == 's': return a
    if i in (0, 1): a = k.mv(a, (12, 11, 18, 15), 0, -1 - i)
    a = k.gleam(a, 6 + (i - 2) * 3, (1, 0, 17, 9), 85) if 2 <= i <= 8 else a; k.dust(a, 15, i - 2, 2)
    return k.star(a, *((7, 1), (11, 1), (15, 1))[(i - 4) // 2], 2) if i in (4, 6, 8) else a
@T
def treant(k, m, i):                      # 꾸벅 졸며 나뭇잎을 떨굼
    a = k.a(m == 's' and i == 4 or m == 'g' and 1 <= i <= 7); L = (C('8ccc4c'), C('5cae40'), C('c8dc5c'))
    if m == 's': a = k.wag(a, (2, 0, 21, 8), sn(i / 6) * 1.2, 'B', 'H'); return k.px(a, 3 - i % 2, 9 + i * 2, L[0])
    d = (0, 1, 1, 2, 2, 2, 3, 3, -1, 0)[i]; a = k.pr(a, 14, d) if d else a
    for j in range(7):
        q = i - j % 4
        if q >= 0: k.px(a, 1 + j * 3.4 + (q % 2), 6 + q * 2.4 + j % 3, L[j % 3])
    return k.art(a, 20, 2 - i, ['wwww', '..w.', '.w..', 'wwww'], {'w': C('e8f0ff', 220)}) if 3 <= i <= 6 else a
@T
def frog_commander(k, m, i):              # 칼을 높이 들어 진격 신호
    a = k.wag(k.a(m == 's' and i == 4), (1, 9, 4, 17), sn(i / (6 if m == 's' else 5)) * 1.4, 'T', 'H')
    if m == 's': a = k.wag(a, (5, 1, 8, 5), (0, 1, 0, 0, -1, 0)[i], 'R'); return k.br(a, i, 14)
    u = (-1, 3, 7, 9, 9, 9, 8, 4, 1, 0)[i]; a = k.mv(a, (16, 7, 19, 13), 0, -u)
    if 3 <= i <= 5: k.star(a, 18, -2, i - 2, W, C('ffe88c', 190))
    return a
@T
def venom_cockatrice(k, m, i):            # 꽁지깃을 부채처럼 펼치고 독을 뚝뚝
    tl = (1, 7, 9, 16); V = C('9cf03c'); a = k.a(m == 's' and i == 4)
    if m == 's': a = k.wag(a, tl, (0, -1, -1, 0, 1, 0)[i], 'R'); return k.px(a, 18, 9 + i * 2, V) if i > 1 else a
    u = (0, -2, -4, -5, -5, -5, -4, -2, -1, 0)[i]; a = k.wag(a, tl, u, 'R'); a = k.gleam(a, 6 + (i - 3) * 3, (0, 0, 9, 14), 70) if 3 <= i <= 5 else a
    for j in range(3):
        y = 8 + (i - j * 3) * 3
        if 8 < y < 20: k.px(a, 19 - j % 2, y, V)
    return k.pts(a, ((17, 19), (18, 19), (19, 19), (20, 19)), C('9cf03c', 170)) if i >= 6 else a

def table():
    t = open(JAVA).read()
    return [(f, int(w or 14), int(h or 12)) for f, w, h in re.findall(r'extends (?:SummonSprite|ClassicSlime) \{ public \w+\(\)\{ super\( "sprites/summons/(\w+)\.png"(?:, 0x\w+)?(?:, (\d+), (\d+))? \)', t)]
def build(name, w, h):
    k = Kit(name, w, h); f = A[name]; return k, k.F + [f(k, 's', i) for i in range(NI)] + [f(k, 'g', i) for i in range(NG)]
def main(preview=None, write=True, only=None):
    ims = []
    for name, w, h in table():
        if only and name not in only: continue
        k, F = build(name, w, h); s = Image.fromarray(np.concatenate(F, 1)); n0 = len(k.F); ims.append((name, k, F[n0:]))
        if write: s.save(os.path.join(OUT, name + '.png'))
    miss = [n for n, _, _ in table() if n not in A]; assert not miss, miss
    if preview: show(preview, ims)
    print(len(ims), 'idle'); return ims
def show(path, ims, Z=4, cols=9):
    from PIL import ImageDraw
    cw, ch = 32 * Z, 32 * Z; rows = -(-len(ims) // cols); fr = []
    seq = [(i, 160) for i in range(6)] * 2 + [(6 + i, 125) for i in range(10)]
    for q, d in seq:
        im = Image.new('RGB', (cols * cw, rows * ch), (70, 66, 80)); dr = ImageDraw.Draw(im)
        for j, (n, k, F) in enumerate(ims):
            s = Image.fromarray(F[q]); s = s.resize((s.width * Z, s.height * Z), 0); im.paste(s, ((j % cols) * cw + (cw - s.width) // 2, (j // cols + 1) * ch - s.height - 4), s); dr.text(((j % cols) * cw + 3, (j // cols) * ch + 1), n, fill=(220, 216, 200))
        fr.append(im)
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=[d for _, d in seq], loop=0)
if __name__ == '__main__':
    a = sys.argv[1:]; main(next((x for x in a if x.endswith('.gif')), None), '--nowrite' not in a, [x for x in a if x in A] or None)
