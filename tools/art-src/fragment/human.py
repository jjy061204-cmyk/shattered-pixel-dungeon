# 요그제바 분체 1페이즈 '투구를 쓴 사람' (12-28, 사용자 요청: 기존 영웅 외형에 보스 색으로 찍은 투구 인간 + 몸 크기에 맞는 반투명한 보스 날개)
#   원작 sprites/warrior.png 판금 갑옷 줄(12x15)의 몸·팔·다리·동작은 그대로 두고 1배 굵기로: 빛깔을 분체의 연보라 장갑으로, 머리는 투구(뿔 셋·하늘빛 눈틈·이마의 주황 보석),
#   가슴에 요그제바의 눈, 손에 에너지 검, 등 뒤에 수정 날개(반투명, 한쪽 네 장)
#   python3 human.py [확인.png] [write]  → sprites/yog_human.png (44x32 칸, 12칸씩, 차례는 YogFragmentSprite의 H_*)
import math, os, random, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
sys.path.insert(0, os.path.join(HERE, '..', 'another')); import knight_px as K
CW, CH, OX, OY, COLS = 44, 32, 16, 14, 12
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
ARM = [hx(c) for c in ('1c1232', '3c2a5e', '66589a', '9894c4', 'ccc8e8', 'f0ecff')]; VIO = [hx(c) for c in ('5a2a9a', '8a4dff', 'c08cff')]; GAU = [hx(c) for c in ('241640', '3c2a5e', '5a4a86')]
HC = dict(L=hx('ccc8e8'), W=hx('f0ecff'), S=hx('a49fd0'), s=hx('6c62a0'), K=hx('1c1232'), k=hx('2e1f4c'), C=hx('6ad4f0'), c=hx('d8f6ff'), h=hx('7838d4'), H=hx('d8b8ff'), o=hx('ffa030'), e=hx('ffe0a0'))
A = ['.h..h...h...', '.hH.Hh.hH...', '..hHWLLhL...', '..SLWLLoLL..', '..SLLLKKKKk.', '..sSLKCCCcK.', '...sSLKKKk..', '....sSSSs...']
B = [r[::-1] for r in A]
FRONT = ['..h..h..h...', '..hH.HhHh...', '...hWLLLh...', '..SLWooLLS..', '..SKKKKKKS..', '..sCcCCcCs..', '...KKLLKK...', '....sSSs....']
HEAD = {'A': A, 'B': A, 'C': FRONT, 'D': FRONT}
SRC = Image.open(os.path.join(D, 'warrior.png')).convert('RGBA')

def lum(c): return (c[0] * .3 + c[1] * .59 + c[2] * .11) / 255
def body(f):
    """원작 전사 판금 줄의 한 장 → {칸: 빛깔} (머리 뺌), 머리 놓을 자리"""
    pose, dx, dy = K.POSE.get(f, ('A', 0, 0)); fr = SRC.crop((f * 12, 75, f * 12 + 12, 90)); g = {}
    for y in range(15):
        for x in range(12):
            c = fr.getpixel((x, y))
            if c[3]: g[x, y] = c[:3]
    for y, row in enumerate(K.OLD[pose]):
        for x, ch in enumerate(row):
            if ch != '.' and g.get((x + dx, y + dy)) == K.HC[ch]: del g[x + dx, y + dy]
    o = {}
    for p, c in g.items():
        R, G, Bl = c; v = lum(c)
        if c in K.SKIN: o[p] = GAU[min(2, int(v * 3.2))]
        elif Bl > G + 24 and R > G + 8: o[p] = VIO[min(2, int(v * 3.4))]
        else: o[p] = ARM[max(0, min(5, int((v - .1) / .78 * 6)))]
    return o, pose, dx, dy

class Cell:
    def __init__(s): s.a = np.zeros((CH, CW, 4))
    def dot(s, x, y, c, al=255, under=False):
        x, y = int(math.floor(x)), int(math.floor(y))
        if not (0 <= x < CW and 0 <= y < CH): return
        d = s.a[y, x]; da, sa = d[3] / 255, al / 255
        if under: sa, da, c, base = da, sa * (1 - da), tuple(d[:3]), c; oa = sa + da
        else: base = tuple(d[:3]); da = da * (1 - sa); oa = sa + da
        if oa > 0: s.a[y, x, :3] = [(c[i] * sa + base[i] * da) / oa for i in range(3)]; s.a[y, x, 3] = oa * 255
    def im(s): return Image.fromarray(np.clip(np.round(s.a), 0, 255).astype(np.uint8))

FEATH = ((66, 9.5), (40, 12), (14, 11), (-14, 8))
def wings(c, bx, by, spread=1., lift=0., fold=0., al=1., tail=0):
    """등 뒤 수정 날개: 한쪽 네 장, 도트마다 덮인 넓이로 찍음. fold 뒤로 접힘(돌진), spread 펼침"""
    S = 4; n = np.zeros((CH, CW, 3)); ys, xs = np.mgrid[0:CH * S, 0:CW * S]; X = (xs + .5) / S; Y = (ys + .5) / S
    for side in (-1, 1):
        rx, ry = bx + side * 1.6, by
        for i, (ang, L) in enumerate(FEATH):
            a = math.radians(90 + (ang - 90) * (.55 + .45 * spread) + lift * (1 + i * .3) - 8 * tail * i)
            dx, dy = math.cos(a) * side, -math.sin(a)
            if fold: dx = dx * (1 - fold) - fold * (1.0 if side < 0 else .92); dy = dy * (1 - fold) + fold * (-.42 + i * .28); m = math.hypot(dx, dy); dx, dy = dx / m, dy / m
            u = (X - rx) * dx + (Y - ry) * dy; w = np.abs(-(X - rx) * dy + (Y - ry) * dx); t = u / (L * (.75 + .25 * spread)); wid = 1.75 * np.clip(np.sin(np.clip(t, 0, 1) ** .8 * math.pi), 0, 1) ** .7
            ins = (t > 0) & (t < 1) & (w < wid); axis = ins & (w < .5); tip = ins & (t > .78)
            for k, m in enumerate((ins, axis, tip)): n[..., k] = np.maximum(n[..., k], m.reshape(CH, S, CW, S).mean((1, 3)))
    for y in range(CH):
        for x in range(CW):
            if n[y, x, 0] < .38: continue
            if n[y, x, 2] > .4: col, a = (240, 220, 255), 190
            elif n[y, x, 1] > .3: col, a = (206, 160, 255), 176
            else: col, a = (142, 80, 236), 122
            c.dot(x, y, col, a * al, under=True)
def sword(c, x0, y0, ang, L, al=1.):
    a = math.radians(ang); dx, dy = math.cos(a), -math.sin(a); done = set()
    for i in range(int(L * 2) + 1):
        x, y = int(math.floor(x0 + dx * i / 2)), int(math.floor(y0 + dy * i / 2))
        if (x, y) in done: continue
        done.add((x, y))
        for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + nx, y + ny) not in done and i > 1: c.dot(x + nx, y + ny, (150, 86, 240), 74 * al)
    for k, (x, y) in enumerate(sorted(done, key=lambda p: (p[0] - x0) ** 2 + (p[1] - y0) ** 2)): c.dot(x, y, (120, 70, 190) if k == 0 else (214, 160, 255) if k > len(done) - 3 else (252, 248, 255), 255 * al)
def arc(c, cx, cy, r0, r1, a0, a1, al=1.):
    for y in range(CH):
        for x in range(CW):
            X, Y = x + .5 - cx, y + .5 - cy; r = math.hypot(X, Y); a = math.degrees(math.atan2(-Y, X))
            if not a0 <= a <= a1: continue
            t = (a - a0) / (a1 - a0); w = (r1 - r0) * math.sin(math.pi * min(1, .12 + t * .9)) ** .8; q = (r1 - r) / max(.1, w)
            if 0 <= q <= 1: c.dot(x, y, (255, 252, 255) if q < .3 else (214, 160, 255) if q < .62 else (138, 77, 255), (235, 190, 120)[0 if q < .3 else 1 if q < .62 else 2] * al)
def glow(c, x, y, r):
    for j in range(-3, 4):
        for i in range(-3, 4):
            d = math.hypot(i, j)
            if d <= r: c.dot(x + i, y + j, (255, 250, 255) if d < r * .45 else (206, 140, 255) if d < r * .8 else (138, 77, 255), 255 if d < r * .45 else 200 if d < r * .8 else 110)
def shadow(c, w=5, al=70):
    for x in range(-w, w + 1): c.dot(OX + 6 + x, CH - 1, (20, 14, 30), al); 
    for x in range(-w + 1, w): c.dot(OX + 6 + x, CH - 2, (20, 14, 30), al, under=True)
HAND = {0: (9.5, 10.5), 1: (9.5, 10.5), 13: (3, 9), 14: (4, 5), 15: (11, 9.5), 16: (9.5, 10), 18: (11, 9.5), 3: (9.5, 10), 2: (9.5, 10), 17: (9, 10), 19: (9.5, 10.5)}
def frame(f=0, dx=0, dy=0, wing=None, sw=None, pre=None, post=None, head=(0, 0), cracks=0, sh=5, seed=0, tint=None):
    c = Cell(); o, pose, px, py = body(f); X, Y = OX + dx, OY + dy
    for (x, y), col in o.items(): c.dot(X + x, Y + y, col)
    for y, row in enumerate(HEAD[pose]):
        for x, ch in enumerate(row):
            if ch != '.': c.dot(X + x + px + head[0], Y + y + py + head[1], HC[ch])
    ex, ey = X + 6 + px, Y + 9 + py; c.dot(ex, ey, (255, 150, 50)); c.dot(ex + 1, ey, (255, 224, 150)); c.dot(ex, ey + 1, (200, 70, 30)); c.dot(ex + 1, ey + 1, (232, 92, 32))
    rnd = random.Random(seed)
    for _ in range(cracks):
        pts = [p for p in o if c.a[int(Y + p[1]), int(X + p[0]), 3] > 0]; p = rnd.choice(pts)
        for _ in range(3): c.dot(X + p[0], Y + p[1], (214, 140, 255) if rnd.random() < .6 else (255, 240, 255)); p = (p[0] + rnd.choice((-1, 0, 1)), p[1] + rnd.choice((0, 1)))
    if tint is not None:
        m = c.a[..., 3] > 0; c.a[m, :3] = c.a[m, :3] * (1 - tint[1]) + np.array(tint[0]) * tint[1]
    if sw: hx_, hy = HAND.get(f, (9.5, 10.5)); sword(c, X + (sw[2] if len(sw) > 2 else hx_), Y + (sw[3] if len(sw) > 3 else hy), sw[0], sw[1])
    if post: post(c, X, Y)
    if wing is not None:                                             # 날개와 섞이지 않게 몸 둘레에만 옅은 그늘
        m = c.a[..., 3] > 200
        for y in range(1, CH - 1):
            for x in range(1, CW - 1):
                if not m[y, x] and (m[y - 1, x] or m[y + 1, x] or m[y, x - 1] or m[y, x + 1]): c.dot(x, y, (34, 20, 62), 165, under=True)
    if wing is not None: wings(c, X + 5.5 + px, Y + 9 + py, **wing)
    if pre: pre(c, X, Y)
    if sh: shadow(c, sh)
    return c
def dissolve(c, t, seed=5, up=0.):
    """몸이 허공 조각으로: t=0 온전 → 1 없음"""
    r = np.random.RandomState(seed); n = r.rand(CH // 2 + 1, CW // 2 + 1).repeat(2, 0).repeat(2, 1)[:CH, :CW]; o = Cell()
    for y in range(CH):
        for x in range(CW):
            if c.a[y, x, 3] <= 0: continue
            if n[y, x] > t: k = max(0, 1 - (n[y, x] - t) * 4) if t > 0 else 0; col = c.a[y, x, :3] * (1 - k) + np.array((190, 120, 255)) * k; o.dot(x, y, tuple(col), c.a[y, x, 3])
            elif n[y, x] > t - .22: o.dot(x + (x - OX - 6) * (t - n[y, x]) * 1.6, y - (t - n[y, x]) * 14 * up, (168, 104, 255), 190)
    return o
def rays(c, xs, al):
    for x, y1 in xs:
        for y in range(0, y1): c.dot(x, y, (246, 226, 255) if (y * 7 + x) % 5 else (106, 212, 240), al, under=True)
def ring(c, cx, cy, r, al, hand=0.):
    for k in range(int(r * 7)):
        a = k / (r * 7) * 2 * math.pi; c.dot(cx + math.cos(a) * r, cy + math.sin(a) * r * .9, (214, 160, 255) if k % 7 else (255, 250, 255), al, under=True)
    for L, a in ((r * .75, hand), (r * .5, hand * .4 + 2)):
        for i in range(int(L)): c.dot(cx + math.cos(a) * i, cy + math.sin(a) * i, (240, 220, 255), al, under=True)

def frames():
    F = []; W = lambda i, **k: dict(dict(spread=1 + .12 * math.sin(i / 8 * 2 * math.pi), lift=9 * math.sin(i / 8 * 2 * math.pi)), **k)
    bob = (0, 0, -1, -1, -2, -1, -1, 0)
    for i in range(8): F.append(frame(1 if i == 5 else 0, 0, bob[i], W(i), (-52, 8)))                                                    # 0-7 대기
    F += [frame(3, -1, 1, dict(spread=.3, lift=-14), (-30, 7)), frame(3, -2, 1, dict(spread=.1, lift=-20), (-20, 7), cracks=1)]           # 8-9 웅크림
    def wind(c, X, Y):
        for y, a, b in ((4, -13, -4), (8, -15, -3), (11, -11, -2)):
            for x in range(a, b): c.dot(X + x, Y + y, (180, 130, 255), 70 + (x - a) * 9, under=True)
    F += [frame(18, 1, -1, dict(fold=.85), (-6, 10), pre=wind), frame(18, 1, -1, dict(fold=.8, lift=4), (-9, 10), pre=wind)]                # 10-11 나아감
    F += [frame(4, 0, 0, dict(spread=1.3, lift=16), (-40, 8)), frame(1, 0, 0, dict(spread=1.1, lift=6), (-52, 8))]                         # 12-13 멈춤
    F += [frame(13, -1, 0, dict(spread=.7, lift=-6), (150, 9)), frame(14, -1, -1, dict(spread=1.2, lift=12), (118, 10)),
          frame(15, 2, 0, dict(spread=1.4, lift=18), (-24, 9), post=lambda c, X, Y: arc(c, X + 5, Y + 7, 8.5, 15.5, -52, 96)),
          frame(15, 2, 0, dict(spread=1.3, lift=12), (-48, 9), post=lambda c, X, Y: arc(c, X + 5, Y + 7, 11, 15.5, -64, 58, .62)),
          frame(1, 1, 0, dict(spread=1.1, lift=5), (-56, 8))]                                                                              # 14-18 베기
    def armup(k, g):
        def d(c, X, Y):
            for i in range(k): c.dot(X + 9 + i, Y + 9, ARM[4] if i < k - 1 else ARM[5]); c.dot(X + 9 + i, Y + 10, ARM[2])
            if g: glow(c, X + 9 + k + 1, Y + 9, g)
        return d
    F += [frame(16, 0, -1, dict(spread=1, lift=4), (-52, 5)), frame(16, 0, -1, dict(spread=1.1, lift=8), None, post=armup(2, 0)), frame(16, 0, -1, dict(spread=1.2, lift=11), None, post=armup(3, .9))]   # 19-21 겨눔
    F += [frame(16, 0, -1, dict(spread=1.25, lift=12), None, post=armup(3, r)) for r in (1.5, 2.1)]                                          # 22-23 겨눈 채
    def shot(r):
        def d(c, X, Y):
            armup(3, r)(c, X, Y)
            for a in range(0, 360, 45): [c.dot(X + 13 + math.cos(math.radians(a)) * q, Y + 9 + math.sin(math.radians(a)) * q, (246, 226, 255), 170) for q in (r + 1, r + 2)]
        return d
    F += [frame(16, -1, -1, dict(spread=1.5, lift=20), None, post=shot(2.6)), frame(16, -2, -1, dict(spread=1.4, lift=16), None, post=armup(3, 1.4)), frame(16, -1, -1, dict(spread=1.2, lift=8), None, post=armup(2, 0)), frame(1, 0, 0, dict(spread=1, lift=2), (-52, 5))]   # 24-27 쏨
    for i in range(6): F.append(frame(14, 1, -1 - (i > 0), dict(spread=1.35, lift=14 + 4 * (i % 2)), (90, 9), pre=(lambda i: lambda c, X, Y: ring(c, X + 5, Y + 5, 9 + min(i, 3), 90 + 24 * min(i, 4), i * .9))(i)))     # 28-33 시간의 원
    J = ((-1, 0), (1, 0), (-1, -1), (1, 0), (0, -1), (-1, 0))
    for i in range(6):
        st = lambda c, X, Y, i=i: rays(c, ((X + 5, max(0, Y)), (X + 1, Y + 9), (X + 10, Y + 9), (X + 3, Y + 12), (X + 8, Y + 12)), 90 + 20 * i)
        F.append(frame((13, 15, 3, 14, 19, 17)[i], J[i][0], J[i][1] - i // 2, dict(spread=.5 + .5 * (i % 2), lift=-12 + 22 * (i % 2)), (-60, 6) if i < 3 else None, pre=st, head=J[(i + 2) % 6], cracks=2 + i * 2, seed=i, tint=((190, 120, 255), .05 * i)))      # 34-39 몸부림(줄에 매달림)
    for i in range(2):
        st = lambda c, X, Y, i=i: rays(c, ((X + 5, max(0, Y)), (X + 1, Y + 9), (X + 10, Y + 9), (X + 3, Y + 12), (X + 8, Y + 12)), 190)
        F.append(frame(17, 0, -3 - i, dict(spread=1.4, lift=18 + 6 * i), None, pre=st, cracks=14 + 5 * i, seed=20 + i, tint=((206, 150, 255), .34 + .1 * i), sh=4))                       # 40-41 떠오른 채
    F += [frame(19, -1, 0, dict(spread=.8, lift=-4), (-64, 7), head=(-1, 0), tint=((240, 220, 255), .22)), frame(1, -1, 0, dict(spread=1, lift=0), (-56, 8))]   # 42-43 움찔
    full = frame(0, 0, 0, dict(spread=1, lift=0), (-52, 8), sh=0)
    F += [dissolve(full, t, up=1.) for t in (.96, .8, .62, .42, .2, .06)]                                                                    # 44-49 나타남
    F += [frame(3, 0, 1, dict(spread=.3, lift=-14), (70, 8)), frame(18, 0, -5, dict(spread=1.5, lift=20), (96, 10, 6, 5), sh=4), frame(18, 0, -6, dict(spread=1.4, lift=26), (100, 10, 6, 5), sh=3)]   # 50-52 솟구침
    F += [frame(4, 1, 1, dict(spread=1.6, lift=34), (-84, 7, 9, 7), post=lambda c, X, Y: [c.dot(X + 9 + s * k, Y + 14 - (k % 2), (214, 160, 255), 230 - k * 14) for s in (-1, 1) for k in range(1, 13)]),
          frame(4, 1, 1, dict(spread=1.3, lift=18), (-84, 7, 9, 7), post=lambda c, X, Y: [c.dot(X + 9 + s * k, Y + 14, (138, 77, 255), 150) for s in (-1, 1) for k in range(6, 15)]), frame(1, 0, 0, dict(spread=1, lift=4), (-56, 8))]      # 53-55 내리꽂음
    return F
if __name__ == '__main__':
    F = frames(); R = (len(F) + COLS - 1) // COLS; im = Image.new('RGBA', (COLS * CW, R * CH))
    for i, c in enumerate(F): im.paste(c.im(), (i % COLS * CW, i // COLS * CH))
    print(len(F), im.size)
    if 'write' in sys.argv: im.save(os.path.join(D, 'yog_human.png'))
    for a in sys.argv[1:]:
        if a.endswith('.png'): z = 4; b = Image.new('RGBA', im.size, (84, 80, 72, 255)); b.alpha_composite(im); b.resize((im.width * z, im.height * z), 0).convert('RGB').save(a)
