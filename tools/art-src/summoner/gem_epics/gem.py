# 4성 제미나이판 (12-23): 사용자가 준 그림(gem_epics/*_src.png, 64x64칸)의 칸을 그대로 도트로 쓰고 겹으로 나눠 움직임 36장
#  0-5 대기 · 6-13 걷기 · 14-19 공격 · 20-25 쓰러짐 · 26-35 특별 대기 (SummonSprite.Epic, 0.45~0.5배)
#  python3 gem.py [write] [이름…]   (확인 그림은 /home/claude/work/gem/)
import os, sys, math, re
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'gpt_legends'))
import native as N, tidy, cells
N.W, N.H = 168, 112; N.FOOT = N.H - 5
W, H, FOOT = N.W, N.H, N.FOOT
from native import E, over, shift, extend, sway_rows, sway_cols, raster, rim, swoosh, star, dissolve, sn, cs
SCALE = dict(harpy=.45, siren=.45, mermaid=.45, fairy_queen=.45)      # 게임 안 배율 (나머지는 0.5)
lum = tidy.lum

_up = {}
def _scale2x(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge').astype(np.uint8); key = p.astype(np.uint32); key = (key[..., 0] << 24) | (key[..., 1] << 16) | (key[..., 2] << 8) | key[..., 3]
    c = key[1:-1, 1:-1]; u = key[:-2, 1:-1]; d = key[2:, 1:-1]; l = key[1:-1, :-2]; r = key[1:-1, 2:]; ok = (u != d) & (l != r)
    A, U, D, L, R = a, p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; h, w = c.shape; o = np.zeros((h * 2, w * 2, 4), np.uint8)
    pick = lambda m, s: np.where((m & ok)[..., None], s, A)
    o[::2, ::2] = pick(l == u, L); o[::2, 1::2] = pick(u == r, R); o[1::2, ::2] = pick(l == d, L); o[1::2, 1::2] = pick(d == r, R)
    return o
def rot(l, piv, ang, grow=1):
    """RotSprite식: 세 번 두 배로 매끈하게 키운 뒤(scale2x) 돌려서 칸 가운데를 집음"""
    if abs(ang) < .5: return l
    k = l.tobytes()
    if k not in _up:
        if len(_up) > 60: _up.clear()
        _up[k] = _scale2x(_scale2x(_scale2x(l)))
    b = _up[k]; a = math.radians(-ang); ca, sa = math.cos(a), math.sin(a); yy, xx = np.mgrid[0:H, 0:W].astype(float); dx, dy = xx - piv[0], yy - piv[1]
    sx = np.floor((piv[0] + (dx * ca - dy * sa) + .5) * 8).astype(int); sy = np.floor((piv[1] + (dx * sa + dy * ca) + .5) * 8).astype(int)
    ok = (sx >= 0) & (sx < W * 8) & (sy >= 0) & (sy < H * 8); out = E(); out[ok] = b[sy[ok], sx[ok]]
    return out
N.rot = rot

def recolor(l, test, ramp):
    """test에 맞는 칸을 밝기 차례 그대로 새 빛깔 사다리로"""
    ys, xs = np.where(l[..., 3] > 0); pts = [(y, x) for y, x in zip(ys, xs) if test(*(int(v) for v in l[y, x, :3]), x, y)]
    if not pts: return
    v = np.array([lum(l[p][:3].astype(float)) for p in pts]); lo, hi = np.percentile(v, 2), np.percentile(v, 98); R = np.array(ramp, float)
    for p, q in zip(pts, v): l[p][:3] = R[int(np.clip(round((q - lo) / (hi - lo + 1e-6) * (len(R) - 1)), 0, len(R) - 1))]

class Rig(N.Rig):
    name = ''; cx = 31; fixes = {}; hover = 0
    def __init__(s):
        o = cells.read(s.name); s.prep(o)
        bad = (o[..., 3] > 0) & (o[..., 0].astype(int) > 120) & (o[..., 2].astype(int) > 120) & (o[..., 1] < 60)
        if s.name not in ('siren', 'mermaid'): o[bad] = 0        # 바탕이 번진 칸
        for (x, y), c in s.fixes.items(): o[y, x] = (0, 0, 0, 0) if c is None else tuple(c) + (255,)
        o = tidy.quant(o, 12); last = np.where(o[..., 3].any(1))[0].max(); o = o[:last + 1]
        s.h, s.w = o.shape[:2]; s.ox, s.oy = W // 2 - s.cx, FOOT - s.h + 1 - s.hover
        c = E(); c[s.oy:s.oy + s.h, s.ox:s.ox + s.w] = o; s.body = c; s.full = c.copy(); s.setup(); s.sweep()
    def prep(s, o): pass
    def sweep(s, n=6):
        """겹을 떼고 몸에 홀로 남은 부스러기 칸 지우기 (원래부터 떨어져 있던 칸은 둠)"""
        al = s.body[..., 3] > 0; fu = s.full[..., 3] > 0; seen = np.zeros_like(al)
        for y, x in zip(*np.where(al)):
            if seen[y, x]: continue
            st, comp, touch = [(y, x)], [], False; seen[y, x] = True
            while st:
                b, a = st.pop(); comp.append((b, a))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        q = (b + dy, a + dx)
                        if al[q] and not seen[q]: seen[q] = True; st.append(q)
                        elif fu[q] and not al[q]: touch = True
            if len(comp) < n and touch:
                for q in comp: s.body[q] = 0
    def take(s, test, y0, keep=3):
        """다리: y0 아래는 떼고, 위 몇 줄은 겹쳐서 함께 (몸이 들썩여도 틈이 없게)"""
        a = s.cut(lambda x, y, c: y0 - keep <= y < y0 and test(x, y), True); return over(a, s.cut(lambda x, y, c: y >= y0 and test(x, y)))
    def step(s, l, y0, y1, dx, dy):
        out = E(); a, b = y0 + s.oy, y1 + s.oy
        for y in range(H): out[y] = np.roll(l[y], int(round(dx * max(0, min(1, (y - a) / max(1, (b - a) * .8))))), axis=0)
        return shift(out, 0, dy)
    def outline(s, l, col, th=70):
        """떼어 낸 자리의 밝은 가장자리에 외곽선"""
        al = l[..., 3] > 0; L = l[..., 0] * .3 + l[..., 1] * .59 + l[..., 2] * .11; br = al & (L > th); g = np.zeros_like(al)
        g[1:] |= br[:-1]; g[:-1] |= br[1:]; g[:, 1:] |= br[:, :-1]; g[:, :-1] |= br[:, 1:]; out = l.copy(); m = g & ~al & (s.full[..., 3] > 0); out[m] = tuple(col) + (255,); return out
    def glow(s, l, test, g):
        if not g: return l
        out = l.copy(); c = l[..., :3].astype(int); m = (l[..., 3] > 0) & test(c[..., 0], c[..., 1], c[..., 2]); out[m, :3] = np.clip(c[m] + np.array(g), 0, 255).astype(np.uint8); return out
    def tint(s, l, k):
        out = l.copy(); out[..., :3] = (l[..., :3] * k).astype(np.uint8); return out
    def fx_draw(s, out, fx, front=True):
        for f in fx:
            if f[0] == 'sw': out = over(out, swoosh(*f[1:], s.fx))
            elif f[0] == 'st': star(out, *f[1:])
            elif f[0] == 'ring':                                       # 노랫소리 물결 (오른쪽으로 퍼지는 활 모양)
                x, y, r = f[1:]; out = over(out, swoosh(x, y, r - 2.6, r, -52, 0, s.fx, .5), swoosh(x, y, r - 2.6, r, 0, 52, s.fx[::-1], 1))
            elif f[0] == 'px':
                for (x, y, c) in f[1]:
                    x, y = int(x), int(y)
                    if 1 <= x < W - 1 and 1 <= y < H - 1: out[y, x] = tuple(c) + (255,)
            elif f[0] == 'art': s.art(out, *f[1:])
        return out
    def art(s, out, x, y, rows, pal):
        x, y = int(round(x)), int(round(y))
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.' and 0 <= x + i < W and 0 <= y + j < H: out[y + j, x + i] = tuple(pal[ch]) + (255,)
NOTE = (['..oo..', '..oWo.', '..oIoo', '..oIo.', 'oooIo.', 'oWIIo.', 'oIIio.', '.ooo..'], ['..ooooo.', '..oWWIo.', '..oIooIo', '..oIooIo', 'oooIooIo', 'oWIoWIIo', 'oIiooIio', '.oo..oo.'])
FEATHER = ['...oo', '..oWo', '.oWIo', 'oWIo.', 'oIo..', 'oo...']
ROCK = (['.ooo.', 'oWIIo', 'oIIio', '.oio.', '..o..'], ['.oo.', 'oWIo', 'oIio', '.oo.'], ['oo.', 'oIo', '.oo'])

def seq(r):
    fr = [r.pose(p) for p in r.idle() + r.run() + r.attack()]; base = r.pose(dict(t=0)); piv = (W // 2, FOOT)
    for i in range(6): fr.append(dissolve(shift(rot(base, piv, -(1, 4, 7, 9, 11, 12)[i]), 0, (0, 1, 1, 2, 2, 3)[i]), (0, .12, .32, .55, .78, 1)[i], r.die, 11 + i))
    return fr + [r.pose(p) for p in r.special()]

# ═════════ 하피
class Harpy(Rig):
    name = 'harpy'; cx = 33; hover = 3; die = ((255, 150, 96), (255, 232, 180), (176, 40, 44)); fx = ((150, 30, 40), (236, 112, 70), (255, 240, 206))
    fixes = {(30, 60): (30, 26, 56)}
    def setup(s):
        s.footL = s.take(lambda x, y: 25 <= x <= 37 and not (x == 25 and y < 53), 51, 0); s.footR = s.take(lambda x, y: x >= 38 and not (y == 50 and x <= 38) and (y > 49 or x >= 46), 49, 0)
        s.wl = s.cut(lambda x, y, c: (x <= 25 and y <= 36 and not (x == 25 and y in (20, 21))) or (25 <= y <= 36 and x <= 28 and c[0] > c[2] + 4 and not (x == 28 and y > 28)) or (y in (35, 36) and x <= 27))
        s.wr = s.cut(lambda x, y, c: y <= 27 and (x >= 50 or (x >= 48 and c[2] > c[0] + 4)))
        s.tail = s.cut(lambda x, y, c: y >= 44 and x <= 24 and not (y == 44 and x >= 22) and not (y == 45 and x >= 23))
        s.hair = s.cut(lambda x, y, c: x <= 33 and y <= 21 and c[0] > c[2] and not (x >= 32 and y >= 19))
        s.wlF = extend(s.wl, s.full, ((1, 0), (0, 1)), 4); s.wrF = extend(s.wr, s.full, ((-1, 0), (0, 1)), 4); s.tailF = extend(s.tail, s.full, ((1, 0),), 4); s.hairF = extend(s.hair, s.full, ((1, 0),), 4)
        s.fLF = extend(s.footL, s.full, ((0, -1),), 4); s.fRF = extend(s.footR, s.full, ((0, -1),), 4)
    def pose(s, p):
        g = p.get; body = s.body.copy(); t = g('t', 0)
        if g('blink'): s.put(body, {(39, 24): (224, 158, 116), (40, 24): (224, 158, 116), (39, 25): (96, 24, 30), (40, 25): (96, 24, 30), (41, 25): (96, 24, 30), (45, 25): (96, 24, 30), (46, 25): (96, 24, 30)})
        wa = g('wa', 0); bk = lambda l, x, y, a: rot(l, s.P(x, y), a)
        ls = [bk(s.wrF, 48, 28, -wa * .8), bk(s.tailF, 24, 46, g('ta', 0)), sway_cols(s.hairF, s.ox + 34, 8, 1.6, t, .06, g('hl', 0)),
              bk(s.fRF, 41, 49, g('fr', 0)), bk(s.fLF, 29, 50, g('fl', 0)), body, bk(s.wl, 27, 30, wa)]
        out = E()
        for l in ls: out = over(out, l)
        out = rot(out, s.P(33, 38), g('lean', 0)); out = shift(out, g('dx', 0), g('dy', 0)); return s.fx_draw(out, g('fx', ()))
    def idle(s): return [dict(t=i / 6, dy=round(1.6 * sn(i / 6 + .25)), wa=9 * sn(i / 6), ta=3 * sn(i / 6 - .1), fl=3 * sn(i / 6 - .2), fr=-3 * sn(i / 6 - .15), blink=i == 4) for i in range(6)]
    def run(s): return [dict(t=i / 8, dy=round(2.4 * sn(i / 8 + .25)), wa=18 * sn(i / 8), ta=-6 + 4 * sn(i / 8 - .1), fl=16 + 3 * sn(i / 8), fr=14 - 3 * sn(i / 8), lean=7, hl=2) for i in range(8)]
    def attack(s):
        cx, cy = s.P(38, 42)                                  # 날아올랐다가 발톱으로 내리꽂음
        return [dict(t=.1, dx=-2, dy=-2, wa=10, lean=-6), dict(t=.2, dx=-5, dy=-7, wa=22, lean=-13, fl=-8, fr=-6), dict(t=.35, dx=5, dy=-3, wa=6, lean=-10, fl=-26, fr=-20, hl=3, fx=[('sw', cx, cy, 22, 28, -36, 34)]),
                dict(t=.5, dx=10, dy=1, wa=-14, lean=-12, fl=-34, fr=-26, hl=3, fx=[('sw', cx + 5, cy - 3, 20, 26, -26, 44), ('sw', cx + 7, cy, 26, 31, -24, 38), ('st', cx + 34, cy + 18, 4)]),
                dict(t=.6, dx=9, dy=1, wa=-16, lean=-8, fl=-26, fr=-20, hl=2), dict(t=.8, dx=3, dy=-1, wa=2, lean=-2, fl=-6, fr=-4)]
    def special(s):
        S = []; P = dict(o=(74, 18, 34), W=(240, 128, 84), I=(196, 62, 50))          # 날개를 높이 펼쳐 털자 깃이 흩날림
        for i in range(10):
            a = (0, -8, -16, -10, 12, 24, 14, 24, 10, 0)[i]; fx = []
            if i >= 4:
                for (x, y, v, w) in ((8, 14, 3.4, 2), (20, 6, 2.6, -2), (57, 10, 3.0, 2)): fx.append(('art', s.ox + x + w * sn(i / 4), s.oy + y + v * (i - 3), FEATHER, P))
            S.append(dict(t=i / 5, wa=a, dy=round(-a * .12), ta=a * .2, fl=a * .15, fr=-a * .1, blink=i in (1, 2), fx=fx if i < 9 else []))
        return S

# ═════════ 네 발 짐승 공용
class Quad(Rig):
    LEG = ()                     # (칸 고르기, 자르는 줄, 발 줄, 박자, 앞뒤 순서)
    def legs4(s): s.lg = [(s.legup(s.take(t, y0)), y0, y1, ph, near) for t, y0, y1, ph, near in s.LEG]
    def legup(s, l): return extend(l, s.body, ((0, -1),), 5)      # 몸에 가려진 위쪽으로 이어 둠
    def draw_legs(s, p, near):
        g = p.get; t = g('t', 0); out = E()
        for i, (l, y0, y1, ph, nr) in enumerate(s.lg):
            if nr != near: continue
            dx, dy = g('l%d' % i, (0, 0))
            if g('run'): dx, dy = 4 * sn(t + ph), -3.2 * max(0, cs(t + ph)) + (3 if s.RAISED == i else 0)
            out = over(out, s.step(l, y0, y1, dx, dy))
        return out
    def gait(s, **k): return [dict(t=i / 8, run=1, by=(0, -1, -1, 0, 0, -1, -1, 0)[i], **{a: (f(i / 8) if callable(f) else f) for a, f in k.items()}) for i in range(8)]

# ═════════ 그리핀
class Griffin(Quad):
    name = 'griffin'; cx = 30; RAISED = 3; die = ((255, 210, 110), (255, 250, 226), (168, 96, 40)); fx = ((150, 84, 30), (244, 184, 76), (255, 248, 214))
    fixes = {(55, 56): (38, 28, 26), (50, 53): (40, 24, 20), (53, 56): (38, 28, 26)}
    LEG = ((lambda x, y: x <= 22, 50, 59, 0, 1), (lambda x, y: 24 <= x <= 33, 49, 58, .5, 0), (lambda x, y: 34 <= x <= 46, 51, 60, .5, 1), (lambda x, y: x >= 47, 50, 57, 0, 0))
    def setup(s):
        s.tail = s.cut(lambda x, y, c: x <= 15 and 30 <= y <= 48 and not (x == 15 and y >= 47))
        s.wl = s.cut(lambda x, y, c: (x <= 30 and y <= 36) or (y <= 30 and x <= 33 and y >= x - 4) or (y == 37 and 25 <= x <= 27) or (31 <= x <= 32 and 30 <= y <= 36 and lum(c) < 62))
        s.wr = s.cut(lambda x, y, c: x >= 39 and y <= 19 and lum(c) < 105 and not (y >= 16 and x <= 45) and not (y == 19 and x < 51))
        fill = {}                                             # 날개에 가려졌던 등
        for x in range(18, 36):
            top = 36 if x < 26 else 35 if x < 29 else 34 if x < 31 else 32 if x < 33 else 31
            for y in range(top, 39):
                X, Y = s.P(x, y)
                if not s.body[Y, X, 3] and s.full[Y, X, 3]: fill[(x, y)] = (92, 40, 26) if y == top else (170, 96, 34) if y > top + 1 else (132, 70, 30)
        s.put(s.body, fill); s.body = s.outline(s.body, (74, 32, 30), 150)
        s.legs4(); s.head = s.cut(lambda x, y, c: x >= 34 and y <= 31); s.headF = extend(s.head, s.full, ((0, 1),), 4)
        s.wlF = extend(s.wl, s.full, ((1, 1), (0, 1)), 4); s.wrF = extend(s.wr, s.full, ((0, 1), (-1, 1)), 4); s.tailF = extend(s.tail, s.full, ((1, 0),), 3)
    def pose(s, p):
        g = p.get; by = g('by', 0); wa = g('wa', 0); hx, hy, hr = g('hx', 0), g('hy', 0), g('hr', 0); head = s.headF.copy()
        if g('blink'): s.put(head, {(45, 22): (206, 190, 168), (45, 23): (74, 40, 30), (46, 23): (74, 40, 30), (46, 22): (206, 190, 168)})
        if g('beak'): s.put(head, {(x, 27): (120, 30, 34) for x in range(46, 52)}); s.put(head, {(x, 28): (196, 122, 34) for x in range(46, 51)}); s.put(head, {(x, 29): (106, 54, 24) for x in range(46, 51)})
        H1 = lambda l: shift(rot(l, s.P(42, 33), hr), hx, hy)
        front = [H1(rot(s.wrF, s.P(47, 19), -wa * .7)), rot(s.tailF, s.P(16, 43), g('ta', 0))]
        out = E()
        for l in front: out = over(out, shift(l, 0, by))
        out = over(out, s.draw_legs(p, 0), shift(H1(head), 0, by), shift(s.body, 0, by), s.draw_legs(p, 1))
        up = over(shift(s.body, 0, by)); m = up[..., 3] > 0; cutline = s.P(0, 50)[1] + by; m[cutline:] = False; out[m] = up[m]
        out = over(out, shift(rot(s.wl, s.P(31, 32), wa), 0, by)); lean = g('lean', 0)
        if lean: out = rot(out, s.P(18, 58), lean)
        return s.fx_draw(shift(out, g('dx', 0), g('dy', 0)), g('fx', ()))
    def idle(s): return [dict(t=i / 6, by=(0, 0, 1, 1, 1, 0)[i], hy=(0, 0, 0, 0, 1, 1)[i], wa=5 * sn(i / 6), ta=5 * sn(i / 6 + .1), blink=i == 4) for i in range(6)]
    def run(s): return s.gait(wa=lambda t: 6 + 11 * sn(t), ta=lambda t: -6 + 6 * sn(t), hy=lambda t: round(sn(t * 2) * .8), hx=1)
    def attack(s):
        cx, cy = s.P(44, 34)                                  # 앞발을 들고 일어섰다가 발톱으로 내리긋음
        return [dict(t=.1, dx=-1, lean=-5, wa=8, l3=(1, -2)), dict(t=.2, dx=-2, lean=-14, wa=20, l3=(3, -5), l2=(4, -3), beak=1, ta=8), dict(t=.35, dx=3, lean=-9, wa=12, l3=(6, -4), l2=(4, -2), beak=1, fx=[('sw', cx, cy, 24, 31, -58, 24)]),
                dict(t=.5, dx=7, lean=2, wa=-10, l3=(5, 2), hy=2, hx=2, beak=1, fx=[('sw', cx + 5, cy, 22, 28, -36, 50), ('sw', cx + 7, cy + 2, 29, 34, -34, 44), ('st', cx + 38, cy + 16, 4)]), dict(t=.6, dx=6, lean=2, wa=-8, l3=(4, 2), hy=2, hx=1), dict(t=.8, dx=2, wa=2, l3=(1, 0))]
    def special(s):
        S = []
        for i in range(10):                                   # 날개를 활짝 펴고 고개를 들어 울음
            u = (0, .35, .75, 1, 1, 1, .9, .6, .25, 0)[i]; fx = [('ring', *s.P(54, 14), 8 + 5 * (i - 3))] if 3 <= i <= 6 else []
            S.append(dict(t=i / 5, wa=22 * u + (3 * sn(i / 2) if 2 < i < 7 else 0), hr=-15 * u, hy=-1 * u, beak=2 < i < 7, ta=8 * u, l3=(2 * u, -2 * u), blink=i in (0, 9), fx=fx))
        return S

# ═════════ 유니콘
class Unicorn(Quad):
    name = 'unicorn'; cx = 30; RAISED = 3; die = ((196, 160, 240), (255, 255, 255), (112, 206, 220)); fx = ((126, 90, 190), (150, 226, 236), (255, 255, 255))
    fixes = {(58, 9): (112, 98, 184), (6, 51): (78, 58, 140), (47, 41): (78, 62, 120)}
    LEG = ((lambda x, y: x <= 22, 46, 59, 0, 1), (lambda x, y: 24 <= x <= 32, 46, 58, .5, 0), (lambda x, y: 36 <= x <= 44, 46, 60, .5, 1), (lambda x, y: x >= 45, 44, 55, 0, 0))
    def setup(s):
        s.tail = s.cut(lambda x, y, c: (x <= 15 and 26 <= y <= 51) or (x <= 19 and 26 <= y <= 30) or (15 <= x <= 18 and 30 < y <= 32)); s.legs4()
        MN = lambda c: c[0] > c[1] + 8 or c[1] > c[0] + 40 or lum(c) < 78
        s.mane = s.cut(lambda x, y, c: (x <= 33 and y <= 28 and not (y >= 28 and x <= 30) and not (x >= 31 and y >= 24)) )
        s.head = s.cut(lambda x, y, c: y <= 29 and x >= 34 and not (y >= 27 and c[0] > c[2] + 60) and not (x <= 34 and y >= 24)); s.headF = extend(s.head, s.full, ((0, 1),), 5)
        s.maneF = extend(s.mane, s.full, ((1, 0),), 4); s.tailF = extend(s.tail, s.full, ((1, 0),), 4); s.tailF[s.oy + 34:] = s.tail[s.oy + 34:]
    def pose(s, p):
        g = p.get; t = g('t', 0); by = g('by', 0); hr = g('hr', 0); hy = g('hy', 0); head = s.headF.copy(); run = g('run', 0)
        if g('blink'): s.put(head, {(46, 19): (222, 232, 240), (47, 19): (222, 232, 240), (48, 19): (222, 232, 240), (47, 20): (52, 44, 110), (48, 20): (52, 44, 110), (46, 20): (52, 44, 110)})
        horn = lambda R, G, B: (R > 170) & (G > 170)
        if g('horn'):
            h = head.copy(); X, Y = s.P(50, 15); m = np.zeros((H, W), bool); m[:Y, X:] = True; q = h[..., :3].astype(int); k = m & (h[..., 3] > 0); h[k, :3] = np.minimum(255, q[k] + g('horn')).astype(np.uint8); head = h
        mane = sway_cols(s.maneF, s.ox + 35, 13, 1.7 + run, t, .045, g('ml', 0) + run * 1.5); tail = sway_rows(s.tailF, s.oy + 28, 16, 2.0 + run, t, .06)
        if g('ta'): tail = rot(tail, s.P(19, 30), g('ta'))
        piv = s.P(41, 34); HD = lambda l: shift(rot(l, piv, hr), g('hx', 0), hy)
        b = shift(s.body, 0, by); out = over(shift(tail, 0, by), s.draw_legs(p, 0), shift(HD(over(mane, head)), 0, by), b, s.draw_legs(p, 1))
        m = b[..., 3] > 0; m[s.P(0, 45)[1] + by:] = False; out[m] = b[m]
        out = over(out, shift(HD(mane), 0, by)) if not hr else out; lean = g('lean', 0)
        if lean: out = rot(out, s.P(18, 59), lean)
        return s.fx_draw(shift(out, g('dx', 0), g('dy', 0)), g('fx', ()))
    def idle(s): return [dict(t=i / 6, by=(0, 0, 1, 1, 1, 0)[i], hy=(0, 0, 0, 0, 1, 1)[i], blink=i == 4) for i in range(6)]
    def run(s): return s.gait(hr=lambda t: 3 + 3 * sn(t * 2), ta=10)
    def attack(s):
        x, y = s.P(62, 30)                                    # 앞발을 들었다가 뿔로 들이받음
        return [dict(t=.1, dx=-1, lean=-5, hr=-5, l3=(0, -2)), dict(t=.2, dx=-3, lean=-14, hr=-6, l3=(3, -4), l2=(4, -4), horn=40, ml=1), dict(t=.35, dx=4, lean=-3, hr=22, l3=(4, 0), horn=70, ml=3, fx=[('st', x + 4, y - 4, 3)]),
                dict(t=.5, dx=9, lean=1, hr=36, hx=1, l3=(5, 2), l0=(-2, 0), horn=90, ml=4, ta=8, fx=[('st', x + 12, y + 9, 6), ('px', [(x + 18, y + 2, s.fx[1]), (x + 19, y + 15, s.fx[1]), (x + 6, y + 18, s.fx[0]), (x + 21, y + 8, s.fx[2])])]),
                dict(t=.6, dx=8, lean=1, hr=32, l3=(4, 2), horn=40, ml=3, ta=6, fx=[('st', x + 12, y + 7, 3)]), dict(t=.8, dx=2, hr=10, ml=1)]
    def special(s):
        S = []
        for i in range(10):                                   # 고개를 들고 뿔 끝에 별빛을 모음
            u = (0, .3, .7, 1, 1, 1, 1, .7, .3, 0)[i]; hx, hy = s.P(60, 5); hy -= 3 * u; hx -= 5 * u; fx = []
            if 2 <= i <= 7:
                q = i - 2; fx = [('st', hx, hy, (2, 3, 5, 4, 5, 3)[q])]
                for k in range(5): a = 2 * math.pi * (k / 5 + i * .09); rr = (13, 11, 9, 11, 13, 15)[q]; fx.append(('px', [(hx + rr * math.cos(a), hy + 4 + rr * math.sin(a) * .7, s.fx[1 + k % 2])]))
            S.append(dict(t=i / 5, hr=-9 * u, horn=int(80 * u), blink=2 <= i <= 6, l3=(u, -2 * u), ta=5 * u, fx=fx))
        return S

# ═════════ 듀라한
class Dullahan(Rig):
    name = 'dullahan'; cx = 29; die = ((70, 244, 214), (226, 255, 246), (10, 140, 132)); fx = ((8, 130, 124), (40, 226, 200), (232, 255, 248))
    def setup(s):
        fl = lambda c: c[1] > 100 and c[2] > 95 and c[0] < 90
        s.flame = s.cut(lambda x, y, c: y <= 23 and fl(c)); AR = {31: 38, 32: 38, 33: 38, 34: 38, 35: 38, 36: 38, 37: 37, 38: 37, 39: 38, 40: 40, 41: 41, 42: 41, 43: 43}
        s.arm = s.cut(lambda x, y, c: y >= 31 and x >= AR.get(y, 42) and y <= 55 and not (y >= 49 and x < 50)); s.cape = s.cut(lambda x, y, c: x <= 17 and y >= 27 and c[0] > c[2] + 6 and c[0] > c[1] + 14)
        s.loin = s.cut(lambda x, y, c: 23 <= x <= 33 and y >= 42 and c[0] > c[2] + 6 and c[0] > c[1] + 14)
        s.L = s.take(lambda x, y: x <= 23, 49); s.R = s.take(lambda x, y: x >= 32, 49)
        neck = {(x, y): (20, 24, 34) if y > 21 else (14, 70, 74) for y in range(20, 24) for x in range(28, 36)}; s.put(s.body, {k: v for k, v in neck.items() if not s.body[s.P(*k)[::-1]][3]})
        hole = {}                                             # 팔을 들면 드러나는 옆구리
        for y in range(31, 44):
            for x in range(36, 41):
                X, Y = s.P(x, y)
                if not s.body[Y, X, 3] and s.full[Y, X, 3] and x <= 39 - (y - 31) // 6: hole[(x, y)] = (26, 26, 38) if x >= 38 - (y - 31) // 6 else (48, 50, 68)
        s.put(s.body, hole); s.capeF = extend(s.cape, s.full, ((1, 0),), 5); s.loinF = extend(s.loin, s.full, ((0, -1), (1, 0), (-1, 0)), 3); s.flF = extend(s.flame, s.full, ((0, 1),), 3)
    def fire(s, t, up):
        out = E(); rng = np.random.RandomState(3); base = s.P(0, 21)[1]
        for y in range(H):                                    # 위로 갈수록 크게 일렁임
            d = max(0, base - y) / 14.
            out[y] = np.roll(s.flF[y], int(round((1.5 + up) * min(1.4, d) * sn(t * 1 + d * .55))), axis=0)
        if up:
            q = E()
            for y in range(H):                                # 불길이 솟음
                d = base - y; src = base - int(round(d / (1 + .28 * up))) if d > 0 else y; q[y] = out[src]
            out = q
        X, Y = s.P(31, 8)
        for k in range(4):
            f = (t + k * .27) % 1; x = X - 4 - 9 * f + 3 * sn(f + k * .3); y = Y + 6 - 15 * f - 3 * up
            if f < .85: out[int(y), int(x)] = out[int(y), int(x) + 1] = tuple(s.fx[1 if f < .45 else 0]) + (255,)
        return out
    def pose(s, p):
        g = p.get; t = g('t', 0); by = g('by', 0); run = g('run', 0); gl = g('gl', 0); T = lambda R, G, B: (G > 170) & (B > 150) & (R < 90)
        cape = sway_rows(s.capeF, s.oy + 30, 16, 1.7 + run * 1.3, t, .09); loin = sway_rows(s.loinF, s.oy + 42, 10, 1.1 + run * .6, t + .2, .08); body = s.body
        if g('eye'): body = s.glow(s.body, T, (0, g('eye'), g('eye')) if g('eye') < 0 else (g('eye'), g('eye'), g('eye')))
        arm = rot(s.glow(s.arm, T, (gl, gl, gl)), s.P(39, 32), g('ra', 0)); out = E(); U = lambda l: shift(l, 0, by)
        out = over(U(s.fire(t, g('up', 0))), U(cape), U(loin), s.step(s.R, 49, 59, g('rd', 0), g('ry', 0)), s.step(s.L, 49, 60, g('ld', 0), g('ly', 0)))
        out = over(out, s.fx_draw(E(), g('fxb', ())), U(body), U(arm)) if not g('armback') else over(out, U(arm), U(body))
        fl = U(s.fire(t, g('up', 0))); m = (fl[..., 3] > 0) & (np.arange(H)[:, None] <= s.P(0, 22)[1] + by); out[m] = fl[m]
        lean = g('lean', 0)
        if lean: out = rot(out, (W // 2, FOOT), lean)
        return s.fx_draw(shift(out, g('dx', 0), 0), g('fx', ()))
    def idle(s): return [dict(t=i / 6, by=(0, 0, 1, 1, 1, 0)[i], ra=(0, 0, 1.5, 2, 1.5, 0)[i], gl=(0, 10, 24, 34, 20, 6)[i], eye=(0, 0, 10, 20, 10, 0)[i]) for i in range(6)]
    def run(s): return [dict(t=i / 8, run=1, by=(0, -1, -1, 0, 0, -1, -1, 0)[i], ld=4 * sn(i / 8), ly=-3 * max(0, cs(i / 8)), rd=-4 * sn(i / 8), ry=-3 * max(0, -cs(i / 8)), ra=4 * sn(i / 8) - 4, lean=2) for i in range(8)]
    def attack(s):
        cx, cy = s.P(40, 32)                                  # 룬 대검을 치켜들었다가 크게 내려벰
        return [dict(t=.1, ra=-45, dx=-1, gl=20), dict(t=.25, ra=-118, dx=-3, lean=-4, up=.5, gl=60, eye=30), dict(t=.4, ra=-62, dx=2, lean=2, up=1, gl=70, eye=30, rd=3, fxb=[('sw', cx, cy, 26, 36, -100, -22)]),
                dict(t=.55, ra=0, dx=6, lean=4, up=.8, gl=60, rd=4, fxb=[('sw', cx, cy, 25, 37, -58, 40)], fx=[('st', cx + 32, cy + 25, 5)]), dict(t=.7, ra=4, dx=6, lean=4, up=.3, gl=30, rd=4, fx=[('st', cx + 32, cy + 26, 3)]), dict(t=.85, ra=-6, dx=2)]
    def special(s):
        S = []
        for i in range(10):                                   # 목의 불길이 치솟고 칼의 룬과 투구의 눈이 타오름
            u = (0, .3, .7, 1, 1, 1, .9, .6, .3, 0)[i]; fx = []
            if 3 <= i <= 6: x, y = [(50, 46), (53, 49), (56, 51), (60, 54)][i - 3]; fx = [('st', *s.P(x, y), (3, 3, 4, 5)[i - 3])]
            S.append(dict(t=i * .19, up=1.1 * u, gl=int(90 * u), eye=int(60 * u), ra=-5 * u, by=1 if 2 < i < 7 else 0, fx=fx))
        return S

# ═════════ 모놀리스 골렘
class Golem(Rig):
    name = 'monolith_golem'; cx = 30; die = ((80, 230, 255), (230, 255, 255), (120, 130, 140)); fx = ((90, 98, 108), (60, 200, 250), (232, 255, 255))
    def setup(s):
        s.arm = s.cut(lambda x, y, c: (y >= 34 and x <= 22 and not (y <= 34 and x >= 21)) or (29 <= y <= 33 and x <= 11) or (y >= 48 and x <= 28) or (41 <= y <= 47 and x <= 23))
        s.R = s.take(lambda x, y: x >= 37 and not (y < 46 and x < 39), 47); s.moss = s.cut(lambda x, y, c: x >= 49 and y >= 25)
        leg = E(); src = s.full; X0, Y0 = s.P(37, 47); n = 60 - 47 + 1; blk = src[Y0:Y0 + 13, X0:X0 + 13].copy(); x1, y1 = s.P(21, 48); leg[y1:y1 + 13, x1:x1 + 13] = blk; s.L = s.tint(leg, .86)
        up = {}                                               # 팔뚝을 들면 드러나는 허벅지와 옆구리
        for y in range(41, 49):
            for x in range(21, 30):
                X, Y = s.P(x, y)
                if not s.body[Y, X, 3] and s.full[Y, X, 3]: up[(x, y)] = (40, 44, 54) if x <= 22 else (84, 92, 102)
        s.put(s.body, up); s.armF = extend(s.arm, s.full, ((0, -1),), 3); s.mossF = extend(s.moss, s.full, ((0, -1),), 2)
    def rock(s, x, y, k): return ('art', x, y, ROCK[k], dict(o=(38, 42, 52), W=(190, 198, 206), I=(124, 134, 144), i=(82, 92, 104)))
    def pose(s, p):
        g = p.get; t = g('t', 0); by = g('by', 0); G = lambda R, GG, B: (B > 150) & (R < 110) & (B > R + 90); gl = g('gl', 0); body = s.body.copy()
        if g('blink'): s.put(body, {(x, 20): (70, 78, 90) for x in (41, 42, 46)})
        body = s.glow(body, G, (gl, gl, gl // 2)); arm = s.glow(s.arm, G, (gl, gl, gl // 2)); ax, ay = g('ax', 0), g('ay', 0); arm = shift(rot(arm, s.P(17, 33), g('ra', 0)), ax, ay)
        U = lambda l: shift(l, 0, by); moss = sway_rows(s.mossF, s.oy + 25, 6, 1, t, .05)
        out = over(s.step(s.L, 48, 60, g('ld', 0), g('ly', 0)), s.step(s.R, 47, 59, g('rd', 0), g('ry', 0)), U(moss), U(body), U(arm)); lean = g('lean', 0)
        if lean: out = rot(out, s.P(34, 60), lean)
        return s.fx_draw(shift(out, g('dx', 0), 0), g('fx', ()))
    def idle(s): return [dict(t=i / 6, by=(0, 0, 1, 1, 1, 0)[i], ay=(0, 0, -1, -1, -1, 0)[i], gl=(0, 14, 34, 48, 30, 10)[i], blink=i == 5) for i in range(6)]
    def run(s): return [dict(t=i / 8, by=(0, -1, -2, -1, 0, -1, -2, -1)[i], rd=4 * sn(i / 8), ry=-3.4 * max(0, cs(i / 8)), ld=-4 * sn(i / 8), ly=-3.4 * max(0, -cs(i / 8)), ra=-9 * sn(i / 8) - 6, ay=-1, lean=1.5 * sn(i / 8), gl=16,
                             fx=[s.rock(s.ox + (46 if i == 2 else 18), s.oy + 55, 2)] if i in (2, 6) else []) for i in range(8)]
    def attack(s):
        x, y = s.P(62, 56)                                    # 바위 주먹을 크게 휘둘러 앞을 내려찍음
        return [dict(t=.1, ra=14, lean=-2, gl=20, ay=-1), dict(t=.2, ra=34, lean=-6, ay=-4, gl=50, by=-1), dict(t=.35, ra=-92, ax=11, ay=-3, lean=4, gl=60, rd=2, fx=[('sw', *s.P(30, 32), 30, 38, -78, -16)]),
                dict(t=.5, ra=-62, ax=15, ay=2, lean=8, gl=80, rd=4, fx=[('sw', *s.P(33, 32), 32, 41, -62, 24), ('st', x + 5, y - 2, 5), s.rock(x - 6, y - 14, 0), s.rock(x + 14, y - 9, 1), s.rock(x + 5, y - 20, 2)]),
                dict(t=.6, ra=-60, ax=15, ay=3, lean=8, gl=40, rd=4, fx=[s.rock(x - 10, y - 8, 1), s.rock(x + 18, y - 3, 2), s.rock(x + 9, y - 13, 1)]), dict(t=.8, ra=-22, ax=4, lean=2, rd=1)]
    def special(s):
        S = []
        for i in range(10):                                   # 가슴의 핵이 달아오르며 부서진 돌이 떠오름
            u = (0, .3, .7, 1, 1, 1, 1, .6, .3, 0)[i]; fx = []
            if 1 <= i <= 8:
                for k, (x, y, r) in enumerate(((2, 58, 0), (32, 60, 1), (56, 58, 0), (51, 60, 2))): fx.append(s.rock(s.ox + x + sn(i / 5 + k * .3), s.oy + y - (4 + k) * (i if i < 7 else 13 - i) * .9 + 2, r))
            if i in (3, 5): fx.append(('st', *s.P(40, 31), 6 if i == 3 else 4))
            S.append(dict(t=i / 5, gl=int(110 * u), by=-1 if u > .6 else 0, ay=-1 if u > .6 else 0, ra=-4 * u, fx=fx))
        return S

# ═════════ 인어 (머리는 게임 설명 '물빛 머리칼의 인어'대로 물빛으로 — 받은 그림의 붉은 머리·보라 조개·초록 꼬리는 유명 캐릭터의 빛깔 조합과 겹침)
class Mermaid(Rig):
    name = 'mermaid'; cx = 31; hover = 1; die = ((130, 226, 250), (255, 255, 255), (36, 166, 144)); fx = ((26, 110, 180), (96, 208, 244), (240, 255, 255))
    def prep(s, o):
        tiara = {(x, y) for y in range(4, 13) for x in range(27, 43)}
        def hair(r, g, b, x, y):
            if r < g + 40 or r < b + 30: return False
            if (x, y) in tiara and (b > 78 and r > 150): return False
            if y >= 34 and not (x in (28, 29) and y <= 36): return False
            if r > 190 and g > 125 and 30 <= x <= 40 and (y >= 15 or (y == 14 and x >= 36)): return False                   # 살
            if 30 <= x <= 39 and 14 <= y <= 32 and not (x <= 31 and y >= 20) and not (y <= 16): return False
            if 23 <= x <= 28 and y >= 31: return False                                # 왼팔
            if x >= 38 and y >= 32: return False
            if g > 140 and b < 110: return False                                      # 금장식
            if x == 31 and y == 27: return False
            return x <= 45
        recolor(o, lambda r, g, b, x, y: hair(r, g, b, x, y), [(26, 48, 108), (38, 80, 150), (56, 118, 188), (88, 160, 216), (128, 198, 236), (174, 226, 246), (222, 246, 255)])
        recolor(o, lambda r, g, b, x, y: g < 47 and r > 84 and r > g + 58 and b < 70 and x <= 45 and y <= 37 and not ((x, y) in tiara and r > 150), [(26, 48, 108), (34, 70, 138), (48, 100, 172), (64, 126, 192)])
        o[27, 31, :3] = (128, 198, 236)
    def setup(s):
        s.fin = s.cut(lambda x, y, c: x <= 20 and y >= 40 and not (x >= 17 and y >= 52 and c[1] > c[2]) and c[2] > c[0] + 40)
        TR = lambda x, y, c: (x >= 47 and y <= 34) or (x >= 45 and 32 <= y <= 34) or (41 <= x <= 44 and y >= 38 and not (x == 41 and y <= 42 and c[2] > c[0])) or (x in (47, 46) and y == 35 and lum(c) < 80)
        s.tri = s.cut(lambda x, y, c: TR(x, y, c) and not (x == 43 and y >= 44 and c[2] > c[0]) and not (y >= 40 and c[2] > c[0] + 20)); s.finR = s.cut(lambda x, y, c: x >= 40 and y >= 40 and c[2] > c[0] + 40)
        s.hand = s.cut(lambda x, y, c: x >= 43 and 34 <= y <= 39); s.hair = s.cut(lambda x, y, c: x <= 22 and 17 <= y <= 34 and not (y >= 32 and c[2] > c[0])); s.sideF = s.cut(lambda x, y, c: 22 <= x <= 28 and 41 <= y <= 46 and c[2] > c[0] + 60)
        s.finF = extend(s.fin, s.full, ((1, 0), (1, 1)), 3); s.hairF = extend(s.hair, s.full, ((1, 0),), 4); s.sdF = extend(s.sideF, s.full, ((1, 0),), 2); s.finRF = extend(s.finR, s.full, ((-1, 0),), 2)
        sh = {}                                               # 삼지창 자루: 손에 가려진 몇 칸을 이어 둠
        for x, y in ((46, 35), (45, 36), (45, 37), (44, 38)): sh[(x, y)] = (196, 124, 28)
        s.put(s.tri, {k: v for k, v in sh.items()})
    def pose(s, p):
        g = p.get; t = g('t', 0); body = s.body.copy(); run = g('run', 0)
        if g('blink'): s.put(body, {(x, 19): (252, 212, 180) for x in (32, 33, 34, 38, 39)}); s.put(body, {(x, 20): (92, 44, 40) for x in (32, 33, 34, 38, 39)})
        fin = rot(s.finF, s.P(19, 54), g('ta', 0)); hair = sway_cols(s.hairF, s.ox + 24, 10, 1.7 + run, t, .05, g('hl', 0) + run); tr = g('tr', 0); hx, hy = g('hx', 0), g('hy', 0)
        tri = shift(rot(s.tri, s.P(45, 37), tr), hx, hy); hand = shift(s.hand, hx, hy); arm = E()
        if hx > 1:                                            # 내민 팔
            for x in range(40, 43 + int(hx)):
                for k, c in enumerate(((140, 50, 48), (252, 210, 180), (240, 170, 136), (140, 50, 48))): X, Y = s.P(x, 34 + k + int(round(hy * (x - 40) / 8))); arm[Y, X] = c + (255,)
        out = over(hair, fin, rot(s.sdF, s.P(28, 42), 5 * sn(t)), rot(s.finRF, s.P(40, 42), -5 * sn(t)), body, arm, tri, hand); lean = g('lean', 0)
        if lean: out = rot(out, s.P(33, 46), lean)
        return s.fx_draw(shift(out, g('dx', 0), g('dy', 0)), g('fx', ()))
    def bub(s, i, n=3): return ('px', [q for k in range(n) for q in s.ring(s.ox + (12, 55, 46)[k] + 2 * sn(i / 5 + k * .3), s.oy + (36, 52, 60)[k] - ((i * 3 + k * 7) % 24))])
    def ring(s, x, y): x, y = int(x), int(y); return [(x + 1, y, s.fx[1]), (x + 2, y, s.fx[1]), (x, y + 1, s.fx[1]), (x + 3, y + 1, s.fx[0]), (x, y + 2, s.fx[1]), (x + 3, y + 2, s.fx[0]), (x + 1, y + 3, s.fx[0]), (x + 2, y + 3, s.fx[0]), (x + 1, y + 1, s.fx[2])]
    def idle(s): return [dict(t=i / 6, dy=(0, 0, -1, -1, -1, 0)[i], ta=8 * sn(i / 6), tr=1.5 * sn(i / 6), blink=i == 4) for i in range(6)]
    def run(s): return [dict(t=i / 8, run=1, dy=round(1.6 * sn(i / 8)), ta=16 * sn(i / 8), lean=6 + 2 * sn(i / 8), tr=8, hl=1) for i in range(8)]
    def attack(s):
        x, y = s.P(80, 40)                                    # 삼지창을 겨눠 물살과 함께 찌름
        return [dict(t=.1, tr=24, hx=-1, dx=-1, ta=-8), dict(t=.2, tr=58, hx=-2, hy=-2, dx=-3, lean=-4, ta=-16), dict(t=.35, tr=66, hx=4, hy=-2, dx=3, lean=3, ta=12, hl=2, fx=[('px', s.ring(x - 6, y - 12) + s.ring(x - 14, y + 4))]),
                dict(t=.5, tr=66, hx=6, hy=-2, dx=7, lean=4, ta=20, hl=3, fx=[('ring', x - 14, y - 3, 18), ('st', x + 6, y - 2, 5), ('px', s.ring(x - 2, y - 16) + s.ring(x + 1, y + 10))]), dict(t=.6, tr=62, hx=5, hy=-1, dx=6, lean=3, ta=12, hl=2, fx=[('ring', x - 14, y - 3, 23), ('px', s.ring(x + 2, y - 18))]), dict(t=.8, tr=26, hx=1, dx=2, ta=2)]
    def special(s): return [dict(t=i / 5, dy=round(-1.5 + 1.5 * cs(i / 10)), ta=16 * sn(i / 5), tr=-6 * abs(sn(i / 20)), blink=i in (3, 4, 5), hl=.8 * sn(i / 10), fx=[s.bub(i)] + ([('st', *s.P(53, 14), 4 if i in (5, 7) else 3)] if 5 <= i <= 7 else [])) if 0 < i < 9 else dict(t=i / 5) for i in range(10)]

# ═════════ 세이렌
class Siren(Rig):
    name = 'siren'; cx = 31; die = ((150, 224, 250), (232, 222, 255), (70, 206, 184)); fx = ((70, 50, 170), (150, 122, 238), (206, 250, 255))
    def setup(s):
        s.lock = s.cut(lambda x, y, c: y >= 45 and x <= 21 and (c[1] > c[0] + 40 and c[1] >= c[2] - 14) and not (y <= 46 and x >= 20)); s.hem = s.cut(lambda x, y, c: y >= 52)
        s.lockF = extend(s.lock, s.full, ((0, -1), (1, 0)), 3); s.hemF = extend(s.hem, s.full, ((0, -1),), 2)
        s.NP = [dict(o=(36, 26, 96), W=(236, 250, 255), I=(150, 214, 250), i=(108, 128, 224)), dict(o=(66, 30, 104), W=(255, 236, 255), I=(216, 160, 246), i=(150, 96, 214))]
    def pose(s, p):
        g = p.get; t = g('t', 0); body = s.body.copy(); by = g('by', 0); st = g('str')
        if g('blink'):
            for x in (27, 28, 29, 33, 34, 35):
                for y in (21, 22): s.put(body, {(x, y): (224, 220, 244)})
                s.put(body, {(x, 23): (48, 28, 96)})
        if g('sing'): s.put(body, {(30, 25): (96, 34, 88), (31, 25): (96, 34, 88), (32, 25): (96, 34, 88), (30, 26): (206, 90, 130), (31, 26): (206, 90, 130), (32, 26): (206, 90, 130)})
        if st is not None:                                    # 하프 줄이 차례로 떨림
            col = (39, 41, 44, 46)[st % 4]
            for y in range(31, 44):
                X, Y = s.P(col, y)
                if body[Y, X, 3] and body[Y, X, :3].min() > 200: body[Y, X, :3] = (140, 226, 255) if y % 3 else (190, 160, 255)
        lock = sway_rows(s.lockF, s.oy + 44, 10, 1.6 + g('w', 0), t, .08); hem = sway_rows(s.hemF, s.oy + 51, 8, 1.2 + g('w', 0), t + .3, .1)
        if g('br'):
            a, b = N.split(body, s.P(0, 42)[1]); body = over(b, shift(a, 0, 1)); 
        out = over(shift(lock, 0, by), shift(hem, 0, by), shift(body, 0, by)); lean = g('lean', 0)
        if lean: out = rot(out, (W // 2, FOOT), lean)
        return s.fx_draw(shift(out, g('dx', 0), 0), g('fx', ()))
    def note(s, x, y, k): return ('art', *s.P(x, y), NOTE[k % 2], s.NP[(k // 2 + k) % 2])
    def idle(s): return [dict(t=i / 6, br=(0, 0, 1, 1, 1, 0)[i], str=i, blink=i == 4) for i in range(6)]
    def run(s): return [dict(t=i / 8, by=(0, -1, -1, 0, 0, -1, -1, 0)[i], lean=3 + sn(i / 8), w=.5) for i in range(8)]
    def attack(s):
        x, y = s.P(48, 34)                                    # 하프를 뜯으며 노래의 물결을 쏘아 보냄
        return [dict(t=.1, lean=-2, str=0, blink=1), dict(t=.2, lean=-4, str=1, sing=1, w=1, fx=[s.note(50, 14, 0)]), dict(t=.35, lean=2, str=2, sing=1, w=1.5, fx=[('ring', x, y, 13), s.note(54, 10, 0)]),
                dict(t=.5, lean=4, dx=1, str=3, sing=1, w=2, fx=[('ring', x, y, 13), ('ring', x, y, 21), s.note(59, 8, 0), s.note(56, 46, 1)]), dict(t=.6, lean=3, dx=1, str=0, sing=1, w=1.5, fx=[('ring', x, y, 21), ('ring', x, y, 29), s.note(63, 49, 1)]), dict(t=.8, lean=1, str=1, fx=[('ring', x, y, 34)])]
    def special(s):
        S = []
        for i in range(10):                                   # 눈을 감고 한 곡조 — 음표가 둘레를 떠다님
            fx = [s.note(50 + 4 * sn(i / 6), 26 - i * 2.6, 0), s.note(4 + 3 * sn(i / 6 + .4), 34 - i * 2.4, 1)] + ([s.note(40 + 3 * sn(i / 5), 8 - (i - 5) * 2, 3)] if i >= 5 else []) if 1 <= i <= 8 else []
            S.append(dict(t=i / 5, str=i, blink=1 <= i <= 8, sing=i in (2, 3, 4, 6, 7), lean=2.4 * sn(i / 10), w=.6, fx=fx))
        return S

# ═════════ 요정 여왕 (12-24, 나노바나나 그림 — gemini_guide/요정여왕_나노바나나_프롬프트.md)
NAVY = (30, 38, 100)
def flap(l, piv, ang, k):
    """나비 날개: 뿌리를 축으로 접었다(k<1) 폈다 하며 살짝 돌림. 접혀도 짙은 테두리가 끊기지 않게 다시 두름"""
    if k > .985 and abs(ang) < .5: return l
    b = _scale2x(_scale2x(_scale2x(l))); a = math.radians(-ang); ca, sa = math.cos(a), math.sin(a); yy, xx = np.mgrid[0:H, 0:W].astype(float); dx, dy = xx - piv[0], yy - piv[1]
    ux, uy = (dx * ca - dy * sa) / k, dx * sa + dy * ca; sx = np.floor((piv[0] + ux + .5) * 8).astype(int); sy = np.floor((piv[1] + uy + .5) * 8).astype(int)
    ok = (sx >= 0) & (sx < W * 8) & (sy >= 0) & (sy < H * 8); out = E(); out[ok] = b[sy[ok], sx[ok]]
    al = np.pad(out[..., 3] > 0, 1); edge = (out[..., 3] > 0) & ~(al[:-2, 1:-1] & al[2:, 1:-1] & al[1:-1, :-2] & al[1:-1, 2:]); edge[:, int(piv[0]) - 3:] = False
    out[edge, :3] = NAVY; return out
PETAL = (['.oo.', 'oWIo', 'oIio', '.oo.'], ['oo.', 'oWo', '.oo'], ['.oo', 'oIo', 'oo.'])
class FairyQueen(Rig):
    name = 'fairy_queen'; cx = 33; hover = 3; die = ((255, 176, 138), (255, 250, 226), (116, 194, 100)); fx = ((60, 145, 82), (184, 229, 140), (255, 250, 226))
    fixes = {(27, 41): (112, 42, 62), (29, 40): (112, 42, 62), (28, 40): (112, 42, 62), (30, 39): (112, 42, 62)}
    STAFF = lambda s, x, y, c: (x >= 49 and y <= 36) or (x >= 45 and 40 <= y <= 49 and c[0] > c[1] + 20 and not (x >= 49 and y <= 41) and not (x == 45 and y in (43, 44))) or (42 <= x <= 44 and y >= 55)
    def setup(s):
        blue = lambda c: c[2] > c[0] + 20 or min(c) > 200
        s.wr = s.cut(lambda x, y, c: y <= 20 and blue(c) and ((x >= 23 and y <= 18) or (x == 22 and 13 <= y <= 16) or (x >= 24 and y >= 19)) and x <= 29)
        s.wu = s.cut(lambda x, y, c: x <= 25 and y <= 29 and blue(c) and not (y >= 27 and x >= 20)); s.wl = s.cut(lambda x, y, c: x <= 23 and 30 <= y <= 48 and blue(c) and not (y >= 45 and x >= 12))
        s.staff = s.cut(lambda x, y, c: s.STAFF(x, y, c)); s.arm = s.cut(lambda x, y, c: x >= 43 and 35 <= y <= 41 and not (x <= 44 and y >= 40)); s.legs2 = s.cut(lambda x, y, c: y >= 54 and c[0] > c[1] + 22 and x <= 36)
        s.hair = s.cut(lambda x, y, c: c[0] > c[2] + 20 and ((x <= 24 and 26 <= y <= 39) or (25 <= x <= {29: 29, 30: 29, 31: 29, 32: 29, 33: 28, 34: 27, 35: 27, 36: 26, 37: 25}.get(y, 24) and 29 <= y <= 38)) and not (y >= 39 and x >= 22))
        s.hem = s.cut(lambda x, y, c: y >= 45 and x <= 47)
        rod = {}                                              # 손과 치마에 가려진 지팡이 자루
        for y in range(36, 56):
            if y <= 49 and y >= 42: continue
            x = int(round(50.6 - (y - 34) * .345))
            for k, c in ((-1, (124, 72, 26)), (0, (204, 140, 40)), (1, (124, 72, 26))): rod[(x + k, y)] = c
        s.put(s.staff, {k: v for k, v in rod.items() if not s.staff[s.P(*k)[::-1]][3]})
        s.wrF = extend(s.wr, s.full, ((0, 1), (1, 1)), 5); s.wuF = extend(s.wu, s.full, ((1, 0), (0, 1)), 5); s.wlF = extend(s.wl, s.full, ((1, 0), (1, -1)), 5)
        s.hairF = extend(s.hair, s.full, ((1, 0),), 4); s.hemF = extend(s.hem, s.full, ((0, -1),), 2); s.armF = extend(s.arm, s.full, ((-1, 0),), 2); s.legF = extend(s.legs2, s.full, ((0, -1),), 4)
    def pose(s, p):
        g = p.get; t = g('t', 0); body = s.body.copy(); run = g('run', 0); k = g('k', 1); wa = g('wa', 0)
        if g('blink'):
            for x in (35, 36, 37, 42, 43): s.put(body, {(x, 23): (240, 180, 140), (x, 24): (252, 212, 172), (x, 25): (112, 42, 62)})
        wr = flap(s.wrF, s.P(27, 21), wa * .6, .5 + .5 * k); wu = flap(s.wuF, s.P(26, 25), wa, k); wl = flap(s.wlF, s.P(24, 33), -wa * .5 + g('wd', 0), .4 + .6 * k)
        hair = sway_cols(s.hairF, s.ox + 28, 10, 1.3 + run * .6, t, .05, g('hl', 0)); hem = sway_rows(s.hemF, s.oy + 45, 8, 1.1 + run * .5, t + .2, .08); legs = sway_rows(s.legF, s.oy + 53, 7, .8, t + .1, .02)
        ra, hx, hy = g('ra', 0), g('hx', 0), g('hy', 0); piv = s.P(43, 37); A = lambda l: shift(rot(l, piv, ra), hx, hy); staff = s.staff
        if g('gl'): staff = s.glow(staff, lambda R, G, B: (R > 200), (g('gl') // 3, g('gl'), g('gl') // 2))
        staff = shift(rot(rot(staff, s.P(49, 38), g('sa', 0)), piv, ra), hx, hy); out = over(wr, wu, wl, hair, legs, staff, hem, body, A(s.armF))
        lean = g('lean', 0)
        if lean: out = rot(out, s.P(35, 40), lean)
        return s.fx_draw(shift(out, g('dx', 0), g('dy', 0)), g('fx', ()))
    PP = (dict(o=(150, 56, 52), W=(255, 214, 180), I=(244, 128, 96), i=(214, 92, 74)), dict(o=(40, 104, 66), W=(240, 252, 214), I=(168, 222, 124), i=(108, 184, 94)))
    def pet(s, x, y, k): return ('art', s.ox + x, s.oy + y, PETAL[k % 3], s.PP[k % 2])
    def idle(s): return [dict(t=i / 6, dy=(0, -1, -1, -1, 0, 0)[i], k=(1, .9, .72, .62, .78, .93)[i], wa=(0, 2, 4, 5, 3, 1)[i], blink=i == 5) for i in range(6)]
    def run(s): return [dict(t=i / 8, run=1, dy=round(1.8 * sn(i / 8)), k=(1, .82, .56, .8)[i % 4], wa=(-4, 2, 8, 3)[i % 4], lean=7, hl=1.5, ra=-3) for i in range(8)]
    def attack(s):
        x, y = s.P(55, 19)                                    # 지팡이를 뒤로 젖혔다가 앞으로 내밀며 꽃별이 터짐
        return [dict(t=.1, sa=-2, ra=-4, hy=-1, k=.85, wa=3), dict(t=.2, sa=-4, ra=-7, hx=1, hy=-4, dx=-2, dy=-1, lean=-4, k=.6, wa=9, gl=30, fx=[('st', x, y - 9, 2)]), dict(t=.35, sa=18, ra=4, dx=2, lean=3, k=.95, wa=-3, hl=1, gl=60, fx=[('st', x + 12, y + 5, 4)]),
                dict(t=.5, sa=34, ra=10, hx=2, dx=4, lean=4, k=1, wa=-8, hl=2, gl=90, fx=[('st', x + 23, y + 13, 7), s.pet(80, 22, 0), s.pet(84, 38, 1), s.pet(72, 44, 2)]),
                dict(t=.6, sa=32, ra=9, hx=2, dx=4, lean=3, k=.95, wa=-6, hl=2, gl=50, fx=[('st', x + 23, y + 13, 4), s.pet(86, 17, 0), s.pet(91, 40, 1), s.pet(76, 50, 2)]), dict(t=.8, sa=12, ra=3, dx=1, k=.85, wa=1)]
    def special(s):
        S = []
        for i in range(10):                                   # 눈을 감고 지팡이를 들어 올리면 꽃잎이 둘레를 돌며 피어남
            u = (0, .3, .7, 1, 1, 1, 1, .7, .3, 0)[i]; fx = []; back = []
            if 1 <= i <= 8:
                for q in range(6):
                    a = 2 * math.pi * (q / 6 + i * .085); r = 20 + 11 * u
                    fx.append(s.pet(33 + r * math.cos(a), 31 + r * .62 * math.sin(a) - 3 * u, q))
            if 3 <= i <= 7: fx.append(('st', *s.P(55 - 2 * u, 19 - 4 * u), (3, 5, 6, 5, 3)[i - 3]))
            S.append(dict(t=i / 5, dy=round(-3 * u), k=(1, .9, .75, .95, 1, .8, 1, .85, .9, 1)[i], wa=-5 * u, hy=-3 * u, ra=-6 * u, sa=-4 * u, blink=2 <= i <= 7, gl=int(80 * u), fx=fx))
        return S

ALL = dict(fairy_queen=FairyQueen, harpy=Harpy, griffin=Griffin, unicorn=Unicorn, dullahan=Dullahan, monolith_golem=Golem, mermaid=Mermaid, siren=Siren)
def build(name):
    r = ALL[name](); fr = seq(r); st = np.stack(fr); al = st[..., 3] > 0; xs = np.where(al.any((0, 1)))[0]; ys = np.where(al.any((0, 2)))[0]
    half = min(W // 2, max(W // 2 - xs.min(), xs.max() + 1 - W // 2) + 1); top = max(0, ys.min() - 1); bot = H; st = st[:, top:bot, W // 2 - half:W // 2 + half]
    b = fr[0][..., 3] > 0; bx = np.where(b.any(0))[0]; by = np.where(b.any(1))[0]
    return st, (half * 2, bot - top, int(bx.max() - bx.min() + 1), int(H - by.min()))

def one(n):
    st, d = build(n); np.save('/home/claude/work/gem/%s.npy' % n, st); return n, d
if __name__ == '__main__':
    from multiprocessing import Pool
    a = sys.argv[1:]; names = [x for x in a if x in ALL] or list(ALL); J = os.path.join(HERE, '../../../../core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')
    with Pool(2) as P: R = P.map(one, names, 1)
    for n, (w, h, bw, bh) in R:
        st = np.load('/home/claude/work/gem/%s.npy' % n); im = N.sheet(st); print(n, im.size, (w, h, bw, bh))
        if 'write' in a:
            im.save(os.path.join(N.OUT, n + '.png')); t = open(J).read()
            t2, k = re.subn(r'(super\( "sprites/summons/%s\.png", )[^)]*\)' % n, r'\g<1>%d, %d, %d, %d, %sf )' % (w, h, bw, bh, SCALE.get(n, .5)), t); assert k == 1; open(J, 'w').write(t2)
        pv = Image.new('RGBA', im.size, (62, 58, 72, 255)); pv.alpha_composite(im); pv.convert('RGB').save('/home/claude/work/gem/s_%s.png' % n)
