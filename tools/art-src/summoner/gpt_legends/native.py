# 5성 GPT판 2차 (12-23): 가론·실피나·바르칸 — GPT 그림의 칸을 하나도 줄이지 않고 그대로 도트로 쓰고(grid.py) 겹으로 나눠 움직임 36장
#  칸 차례는 4성 정밀판과 같음(SummonSprite.Epic): 0-5 대기 · 6-13 걷기 · 14-19 공격 · 20-25 쓰러짐 · 26-35 특별 대기, 12칸 x 3줄, 게임에서 0.4배
#  python3 native.py [write] [이름…]   (write 없으면 확인용만: /home/claude/work/leg/)
import os, sys, math, colorsys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grid, tidy
sys.path.insert(0, os.path.join(HERE, '..', 'epic'))
OUT = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
W, H = 128, 84; FOOT = H - 5          # 넉넉한 도화지 (끝에 몸 가운데를 기준으로 잘라 냄), FOOT = 발바닥 줄
sn = lambda t: math.sin(2 * math.pi * t)
cs = lambda t: math.cos(2 * math.pi * t)

# ── 바탕 다듬기
def clean(o, fixes):
    h, w = o.shape[:2]; al = np.pad(o[..., 3] > 0, 1)
    for y in range(h):
        for x in range(w):
            if not o[y, x, 3]: continue
            edge = not (al[y, x + 1] and al[y + 2, x + 1] and al[y + 1, x] and al[y + 1, x + 2])
            r, g, b = (int(v) for v in o[y, x, :3]); m = min(r, b) - g
            if edge and m > 6 and tidy.lum((r, g, b)) < 48:       # 외곽선에 번진 마젠타 빼기
                o[y, x, :3] = (r - m * .55, g + m * .1, b - m * .55)
    for (x, y), c in fixes.items(): o[y, x] = tuple(c) + (255,)
    return tidy.quant(o, 14)

def place(o, cx):
    c = np.zeros((H, W, 4), np.uint8); h, w = o.shape[:2]
    c[FOOT - h + 1:FOOT + 1, W // 2 - cx:W // 2 - cx + w] = o
    return c

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import tone
def over(a, *ls):
    out = a.copy()
    for b in ls:
        m = b[..., 3] > 0
        if (b[..., 3][m] < 255).any(): out = tone.over(out, b); continue      # 비치는 잔상은 섞음
        out[m] = b[m]
    return out
E = lambda: np.zeros((H, W, 4), np.uint8)
def shift(a, dx, dy):
    dx, dy = int(round(dx)), int(round(dy)); out = E()
    out[max(0, dy):min(H, H + dy), max(0, dx):min(W, W + dx)] = a[max(0, -dy):min(H, H - dy), max(0, -dx):min(W, W - dx)]
    return out
def rot(l, piv, ang):
    if abs(ang) < .5: return l
    a = math.radians(-ang); ca, sa = math.cos(a), math.sin(a); out = E()
    yy, xx = np.mgrid[0:H, 0:W].astype(float); dx, dy = xx - piv[0], yy - piv[1]
    sx = np.rint(piv[0] + dx * ca - dy * sa).astype(int); sy = np.rint(piv[1] + dx * sa + dy * ca).astype(int)
    ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H); out[ok] = l[sy[ok], sx[ok]]
    return out
def extend(l, body, dirs, n):
    """겹이 흔들릴 때 틈이 보이지 않게, 몸에 가려진 쪽으로 n칸 이어 칠함"""
    out = l.copy()
    for _ in range(n):
        s = out.copy()
        for dx, dy in dirs:
            q = shift(s, dx, dy); m = (out[..., 3] == 0) & (q[..., 3] > 0) & (body[..., 3] > 0); out[m] = q[m]
    return out
def sway_rows(l, top, n, amp, t, k=.10):
    """천 자락: 아래로 갈수록 크게 옆으로"""
    out = E()
    for y in range(H):
        d = max(0, y - top) / n
        if d <= 0: out[y] = l[y]; continue
        out[y] = np.roll(l[y], int(round(amp * min(1, d) * sn(t - k * (y - top) / 2.))), axis=0)
    return out
def sway_cols(l, root, n, amp, t, k=.05, lift=0):
    """머리띠·깃털·두건 끝: 뿌리(root 칸)에서 왼쪽으로 멀수록 크게 위아래로"""
    out = E()
    for x in range(W):
        d = max(0, root - x) / n
        out[:, x] = l[:, x] if d <= 0 else np.roll(l[:, x], int(round(min(1.2, d) * (amp * sn(t - k * (root - x)) - lift))), axis=0)
    return out

def raster(fn, box=None):
    """칸마다 6x6 점을 찍어 가장 많은 색 하나로 (번짐 없는 도트). fn(x, y) → 색 번호 배열(0 = 빈칸), 색표"""
    S = 6; yy, xx = np.mgrid[0:H * S, 0:W * S]; ids, pal = fn((xx + .5) / S - .5, (yy + .5) / S - .5)
    b = ids.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S); out = E()
    n = max(pal) + 1; cnt = np.stack([(b == i).sum(2) for i in range(n)], 2)
    solid = cnt[..., 1:].sum(2) >= S * S * .45; pick = cnt[..., 1:].argmax(2) + 1
    for i, c in pal.items(): out[solid & (pick == i)] = tuple(c) + (255,)
    return out
def rim(l, col):
    """겹 둘레에 외곽선 한 칸"""
    al = l[..., 3] > 0; g = np.zeros_like(al)
    g[1:] |= al[:-1]; g[:-1] |= al[1:]; g[:, 1:] |= al[:, :-1]; g[:, :-1] |= al[:, 1:]
    out = l.copy(); out[g & ~al] = tuple(col) + (255,); return out

# ── 이펙트 (4성 정밀판과 같은 딱딱한 세 겹)
def swoosh(cx, cy, r0, r1, a0, a1, cols, tip=.2):
    def fn(x, y):
        r = np.hypot(x - cx, y - cy); a = (np.degrees(np.arctan2(y - cy, x - cx)) - a0) % 360; t = a / ((a1 - a0) % 360 or 360)
        on = t <= 1; w = (tip + (1 - tip) * t) * (r1 - r0); ids = np.zeros(x.shape, int)
        for i, (f, c) in enumerate(((1, 0), (.62, .28), (.28, .58))): ids[on & (t >= c) & (r <= r1) & (r >= r1 - w * f)] = i + 1
        return ids, {i + 1: c for i, c in enumerate(cols)}
    return tone.soft(raster(fn), cols[0])      # 반투명하고 짙게
def glow1(l, y, x, c, a=.75):
    """반짝임 한 칸: 비치고 짙게"""
    c = np.array(c)*.86; B = l[y, x, 3]/255.; O = a+B*(1-a); l[y, x, :3] = np.round((c*a+l[y, x, :3]*B*(1-a))/O); l[y, x, 3] = round(O*255)
def star(l, x, y, r, c0=(255, 255, 255), c1=(255, 232, 150)):
    x, y = int(x), int(y)
    for d in range(-r, r + 1):
        for (xx, yy) in ((x + d, y), (x, y + d)):
            if 0 <= xx < W and 0 <= yy < H: glow1(l, yy, xx, c0 if abs(d) <= r // 2 else c1)
    if r > 2:
        for dx in (-1, 1):
            for dy in (-1, 1): glow1(l, y + dy, x + dx, c1)
    return l
def dissolve(a, k, cols, seed):
    rng = np.random.RandomState(seed); noise = rng.rand(H, W); ys = np.linspace(1, 0, H)[:, None]
    v = noise * .65 + (1 - ys) * .35; on = a[..., 3] > 0; out = a.copy()
    out[on & (v >= k * 1.05) & (v < k * 1.05 + .10), :3] = cols[0]; gone = on & (v < k * 1.05); out[gone] = 0
    for y, x in zip(*np.where(gone)):
        if rng.rand() < .10 * (1.2 - k):
            yy, xx = y - int(rng.rand() * k * 18) - 1, x + int((rng.rand() - .5) * 6)
            if 0 <= yy < H and 0 <= xx < W and not out[yy, xx, 3]: out[yy, xx] = tuple(cols[int(rng.rand() * 3)]) + (255,)
    return out

class Rig:
    """원본 칸 좌표(그림 왼쪽 위 = 0,0)로 겹을 나누고, 도화지 좌표로 옮겨 둠"""
    def __init__(s, name, cx, fixes):
        o = clean(grid.native(os.path.join(HERE, name + '_src.png'))[0], fixes)
        s.h, s.w = o.shape[:2]; s.ox, s.oy = W // 2 - cx, FOOT - s.h + 1
        s.body = place(o, cx); s.full = s.body.copy()
    def P(s, x, y): return x + s.ox, y + s.oy
    def cut(s, test, keep=False):
        l = E()
        for y in range(s.h):
            for x in range(s.w):
                X, Y = s.P(x, y); c = s.body[Y, X]
                if c[3] and test(x, y, tuple(int(v) for v in c[:3])):
                    l[Y, X] = c
                    if not keep: s.body[Y, X] = 0
        return l
    def put(s, l, cells):
        for (x, y), c in cells.items():
            X, Y = s.P(x, y); l[Y, X] = tuple(c) + (255,) if c is not None else (0, 0, 0, 0)
        return l
    def legs(s, cut, lx, rx):
        """두 다리를 떼어 둠 (위로 세 줄 겹쳐 떼서 몸이 들썩여도 틈이 없게)"""
        s.cutrow = cut + s.oy
        a = s.cut(lambda x, y, c: cut - 3 <= y < cut and lx[0] <= x <= lx[1], True); a = over(a, s.cut(lambda x, y, c: y >= cut and lx[0] <= x <= lx[1]))
        b = s.cut(lambda x, y, c: cut - 3 <= y < cut and rx[0] <= x <= rx[1], True); b = over(b, s.cut(lambda x, y, c: y >= cut and rx[0] <= x <= rx[1]))
        s.L, s.R = a, b
    def leg(s, l, dx, dy):
        out = E(); n = FOOT - s.cutrow
        for y in range(s.cutrow - 3, H): out[y] = np.roll(l[y], int(round(dx * max(0, min(1, (y - s.cutrow + 1) / max(1, n - 1))))), axis=0)
        return shift(out, 0, dy)

def split(l, y):                      # 숨쉬기: 허리 위만 내려앉음
    a = l.copy(); a[y:] = 0; b = l.copy(); b[:y] = 0; return a, b

def seq(rig, pose):
    """공통 자세표 → 36장"""
    I = [dict(t=i / 6, br=(0, 0, 1, 1, 1, 0)[i], blink=i == 4, flakes=i / 6) for i in range(6)]
    R = []
    for i in range(8):
        t = i / 8; s = sn(t)
        R.append(dict(t=t, run=1, bob=-round(abs(s) * 1.4) + 1 if abs(s) < .3 else -1, ld=2.6 * s, rd=-2.6 * s, ly=-max(0, cs(t)) * 2.4, ry=-max(0, -cs(t)) * 2.4, lean=1))
    fr = [pose(p) for p in I + R + rig.attack()]
    base = pose(dict(t=0)); piv = (W // 2, FOOT)
    for i in range(6):
        k = (0, .12, .32, .55, .78, 1)[i]
        fr.append(dissolve(shift(rot(base, piv, -(2, 5, 9, 12, 14, 15)[i]), 0, (0, 1, 1, 2, 2, 3)[i]), k, rig.die, 7 + i))
    fr += [pose(p) for p in rig.special()]
    return fr

# ═════════ 가론
DK = (48, 8, 16)
def sword(hx, hy, ang, ln=27, half=3.1):
    """대검 한 자루 — GPT 그림의 칼과 같은 빛깔(흰 날·남빛 피홈·잿빛 날)과 금 가드. (hx,hy) = 쥔 손, ang = 칼끝 방향(도, 0 = 오른쪽, 위가 음수)"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pal = {1: (252, 252, 252), 2: (182, 182, 198), 3: (68, 64, 98), 4: (112, 108, 140), 5: (252, 212, 116), 6: (206, 140, 48), 7: (70, 36, 34), 8: (112, 62, 56)}
    up = 1 if ca >= 0 else -1
    def fn(x, y):
        dx, dy = x - hx, y - hy; u = dx * ca + dy * sa; v = (-dx * sa + dy * ca) * up; ids = np.zeros(x.shape, int)
        w = np.where(u > 5 + ln - 6, half * np.clip((5 + ln - u) / 6, 0, 1), half); b = (u > 5) & (u < 5 + ln) & (np.abs(v) <= w)
        ids[b] = 2; ids[b & (v < -w + 1.5)] = 1; ids[b & (np.abs(v - .2) < .95) & (u < 5 + ln - 6)] = 3; ids[b & (v > .75) & (v < 1.7) & (u < 5 + ln * .55)] = 4
        g = (np.abs(u) < 2.6) & (np.abs(v) < 1.1); ids[(u > -5) & (u <= 3.4) & (np.abs(v) < 1.05)] = 7; ids[(u > -5) & (u <= 3.4) & (v < -.1) & (v > -1.05)] = 8
        q = (u > 3.2) & (u < 5.2) & (np.abs(v) < 5.1); ids[q] = 5; ids[q & (v > .6)] = 6
        p = np.hypot(u + 6, v) < 1.55; ids[p] = 5; ids[p & (v > .3)] = 6
        return ids, pal
    return rim(raster(fn), DK)

class Garon(Rig):
    die = ((255, 150, 90), (255, 236, 200), (208, 52, 44)); fx = ((206, 52, 44), (255, 178, 96), (255, 250, 226))
    def __init__(s):
        pale = (244, 222, 170)
        super().__init__('garon', 26, {(27, 29): pale, (28, 29): (56, 28, 24), (28, 30): (206, 176, 128), (29, 30): (178, 146, 104), (27, 30): (206, 176, 128)})
        # 칼: 어깨 뒤 칼날·앞쪽 칼날·가드·자루
        lim = {0: 9, 1: 14, 2: 14, 3: 14, 4: 13, 5: 12, 6: 10, 7: 11, 8: 10}
        s.tip = s.cut(lambda x, y, c: y in lim and x <= lim[y])
        s.near = s.cut(lambda x, y, c: 32 <= x <= 35 and 12 <= y <= 18)
        s.hilt = s.cut(lambda x, y, c: (34 <= x <= 39 and 11 <= y <= 21 and not (x >= 39 and y >= 15) and not (x >= 38 and y >= 19) and not (x >= 36 and y >= 20) and not (y >= 21 and x >= 35)) or (x >= 42 and y >= 17))
        s.arm = s.cut(lambda x, y, c: x >= 34 and 15 <= y <= 26)
        s.ribbon = s.cut(lambda x, y, c: x <= 13 and 9 <= y <= 20 and not (x >= 12 and y in (9, 10, 11, 12)) and not (y == 20 and x > 9))
        s.cape = s.cut(lambda x, y, c: 25 <= y and ((x <= 12 and y <= 33) or (x <= 14 and y > 33)) and not (x >= 12 and y in (25,)))
        s.cape2 = s.cut(lambda x, y, c: x >= 32 and 26 <= y <= 36 and (c[0] > 2 * c[1] + 14 or x >= 34) and not (x < 33 and y >= 30))
        s.legs(36, (15, 21), (27, 34))
        s.capeF = extend(s.cape, s.full, ((1, 0),), 4); s.capeF[s.oy + 38:] = s.cape[s.oy + 38:]; s.cape2F = extend(s.cape2, s.full, ((-1, 0),), 3); s.ribF = extend(s.ribbon, s.full, ((1, 0),), 4)
        s.sh = s.P(34, 22); s.grip = s.P(41, 17)
    def pose(s, p):
        t = p.get('t', 0); bob = p.get('bob', 0); br = p.get('br', 0); run = p.get('run', 0); ln = p.get('lean', 0)
        cap = sway_rows(s.capeF, s.oy + 27, 12, 1.6 + run * 1.2, t, .10); cap2 = sway_rows(s.cape2F, s.oy + 27, 10, 1.1, t + .15, .10)
        rib = sway_cols(s.ribF, s.ox + 13, 11, 1.7 + run * .6, t, .05, run * 1.5 + p.get('rl', 0))
        body = s.body.copy()
        if p.get('blink'):
            for x in (22, 23, 24, 29): s.put(body, {(x, 15): (252, 210, 172), (x, 16): (92, 44, 30)})
        arm, w1, w2 = s.arm, s.tip, over(s.near, s.hilt)
        if 'arm' in p:                                    # 칼을 어깨에서 들어 팔과 함께 돌림
            a = p['arm']; arm = rot(s.arm, s.sh, a); r = math.radians(a); gx, gy = s.grip[0] - s.sh[0], s.grip[1] - s.sh[1]
            hx, hy = s.sh[0] + gx * math.cos(r) - gy * math.sin(r), s.sh[1] + gx * math.sin(r) + gy * math.cos(r)
            w1, w2 = E(), sword(hx, hy, p['sw'], p.get('ln', 27))
            if p.get('behind'): w1, w2 = w2, E()
        sw = E()
        for f in p.get('fx', ()):
            if f[0] == 'sw': sw = over(sw, swoosh(*f[1:], s.fx))
        up = [w1, cap, cap2, rib, body, over(sw, w2), arm]
        out = E()
        for i, l in enumerate(up):
            if br and i not in (1, 2):                    # 숨쉬기: 허리 위가 한 칸 내려앉음
                if i == 4: a, b = split(l, s.oy + 30); l = over(b, shift(a, 0, 1))
                else: l = shift(l, 0, 1)
            if i == 4: out = over(out, shift(s.leg(s.R, p.get('rd', 0), p.get('ry', 0)), 0, 0), s.leg(s.L, p.get('ld', 0), p.get('ly', 0)))
            out = over(out, shift(l, ln, bob))
        for f in p.get('fx', ()):
            if f[0] == 'st': star(out, *f[1:])
        return out
    def attack(s):
        cx, cy = s.P(33, 22)
        return [dict(t=.1, lean=-1, bob=-1, rl=1), dict(t=.2, lean=-2, arm=-62, sw=-118, behind=1, rl=2), dict(t=.35, lean=1, arm=-30, sw=-48, fx=[('sw', cx, cy, 30, 40, -118, -42)], rl=3),
                dict(t=.5, lean=3, rd=2, arm=22, sw=26, fx=[('sw', cx, cy, 31, 42, -70, 20), ('st', cx + 41, cy + 21, 4)], rl=3), dict(t=.6, lean=3, rd=2, arm=24, sw=30, rl=2), dict(t=.8, lean=1, arm=-20, sw=-60)]
    def special(s):
        S = []                                            # 칼을 어깨에서 내려 하늘로 치켜들고, 날이 번쩍인 뒤 다시 멤
        tab = ((None, 0), (-20, -128), (-34, -100), (-40, -82), (-40, -80), (-40, -80), (-40, -82), (-34, -100), (-20, -128), (None, 0))
        for i, (a, w) in enumerate(tab):
            p = dict(t=i / 5, br=1 if i in (4, 5) else 0, blink=i in (1, 8))
            if a is not None: p.update(arm=a, sw=w, ln=25, behind=w < -110)
            if i in (4, 5):
                r = math.radians(a); gx, gy = 7, -5; hx, hy = s.sh[0] + gx * math.cos(r) - gy * math.sin(r), s.sh[1] + gx * math.sin(r) + gy * math.cos(r)
                k = 27 if i == 4 else 17; q = math.radians(w); p['fx'] = [('st', hx + k * math.cos(q), hy + 1 + k * math.sin(q), 4 if i == 4 else 3)]
            S.append(p)
        return S

# ═════════ 실피나
BOWP = {1: (206, 130, 56), 2: (160, 92, 42), 3: (104, 58, 30), 4: (252, 216, 92), 5: (218, 152, 40)}
def bow(gx, gy, pull=0, arrow=False, R=13.5, tilt=0):
    """세워 든 장궁: (gx,gy) = 쥔 손. pull = 시위를 당긴 칸 수"""
    tw = math.radians(tilt); ct, st = math.cos(tw), math.sin(tw); bend = 5 + pull * .28; HL = R - pull * .22
    X = lambda v: -bend * (v / HL) ** 2 * (1 + .0 * v) + 1.4 * np.maximum(0, np.abs(v) - HL + 2.5)
    def fn(x, y):
        dx, dy = x - gx, y - gy; u = dx * ct + dy * st; v = -dx * st + dy * ct; ids = np.zeros(x.shape, int)
        d = u - X(v); on = (np.abs(v) <= HL) & (np.abs(d) < np.where(np.abs(v) < 4, 1.25, 1.15)); ids[on] = 2; ids[on & (d > .15)] = 1; ids[on & (d < -.6)] = 3
        g = on & (((np.abs(v) > 3) & (np.abs(v) < 4.6)) | (np.abs(v) > HL - 1.8)); ids[g] = 4; ids[g & (d < -.2)] = 5
        return ids, BOWP
    l = rim(raster(fn), (46, 20, 18)); s = E()
    tips = [(gx + X(v) * ct - v * st, gy + X(v) * st + v * ct) for v in (-HL + .6, HL - .6)]
    nock = (gx + (X(HL - .6) - pull) * ct, gy + (X(HL - .6) - pull) * st)
    for (ax, ay) in tips:
        n = int(max(abs(ax - nock[0]), abs(ay - nock[1]))) + 1
        for i in range(n + 1):
            s[int(round(ay + (nock[1] - ay) * i / n)), int(round(ax + (nock[0] - ax) * i / n))] = (240, 238, 228, 255)
    out = l
    if arrow:
        y = int(round(gy)) - 1; x0, x1 = int(round(nock[0])), int(round(gx)) + 7; ar = E()
        ar[y, x0:x1] = (222, 176, 104, 255); ar[y + 1, x0 + 3:x1 - 1] = (98, 58, 34, 255)
        for i in range(4): ar[y - 1, x0 + i] = (238, 244, 226, 255); ar[y + 1, x0 + i] = (150, 200, 120, 255)
        for i, c in enumerate(((132, 148, 170), (210, 222, 236), (255, 255, 255))): ar[y, x1 + i] = c + (255,)
        ar[y - 1, x1] = ar[y + 1, x1] = (190, 204, 224, 255)
        out = over(out, ar)
    return out, nock, s

class Silphina(Rig):
    die = ((150, 240, 200), (240, 255, 236), (96, 184, 92)); fx = ((58, 160, 120), (150, 236, 190), (250, 255, 244))
    def __init__(s):
        br = (60, 30, 22)
        super().__init__('silphina', 22, {(8, 19): br, (30, 19): (22, 34, 44), (31, 19): (20, 24, 36), (8, 18): br})
        st = {(38, 14), (37, 15), (36, 16), (36, 17), (35, 18), (34, 19), (35, 19), (34, 20), (33, 21), (32, 22), (33, 22), (32, 23), (31, 24), (31, 25), (30, 26), (29, 27)}
        s.hand = s.cut(lambda x, y, c: 33 <= x <= 36 and 25 <= y <= 27)
        s.bow = s.cut(lambda x, y, c: (x >= 33 and y <= 36) or (x, y) in st or (x >= 30 and 32 <= y <= 36 and not (x == 30)))
        for (x, y) in ((31, 24), (31, 25), (30, 26), (29, 27)): s.put(s.body, {(x, y): (46, 62, 48)})   # 시위가 지나던 소매
        s.fore = s.cut(lambda x, y, c: 30 <= x <= 32 and 23 <= y <= 28)
        s.tipc = s.cut(lambda x, y, c: x <= 8 and 4 <= y <= 11 and not (x == 8 and y == 4))
        s.cape = s.cut(lambda x, y, c: x <= 12 and y >= 26 and not (x >= 10 and y == 26) and not (x == 12 and y >= 37))
        s.legs(35, (12, 19), (25, 32))
        s.capeF = extend(s.cape, s.full, ((1, 0),), 4); s.tipF = extend(s.tipc, s.full, ((1, 0),), 4)
        # 시위를 당길 때: 늘어뜨린 손을 떼어 냄
        s.body2 = s.body.copy(); hd = {(x, y) for y in range(26, 31) for x in range(14, 19)}
        for (x, y) in hd:
            X, Y = s.P(x, y); c = s.body[Y, X]
            if int(c[0]) > 200 and c[1] > 120: s.put(s.body2, {(x, y): (32, 58, 42) if x < 16 else (74, 42, 30)})
        s.g0 = s.P(36, 26)
    def drawarm(s, nx, ny):
        """뒤쪽 팔: 어깨에서 시위를 쥔 손까지"""
        ax, ay = s.P(17, 23); pal = {1: (122, 76, 50), 2: (84, 50, 36), 3: (252, 214, 180), 4: (240, 160, 124)}
        def fn(x, y):
            L = math.hypot(nx - ax, ny - ay); ux, uy = (nx - ax) / L, (ny - ay) / L
            u = (x - ax) * ux + (y - ay) * uy; v = -(x - ax) * uy + (y - ay) * ux; ids = np.zeros(x.shape, int)
            on = (u > -1) & (u < L - 1.5) & (np.abs(v) < 1.7); ids[on] = 1; ids[on & (v > .5)] = 2
            h = np.hypot(x - nx, y - ny) < 1.9; ids[h] = 3; ids[h & (y - ny > .7)] = 4
            return ids, pal
        return rim(raster(fn), (40, 20, 18))
    def pose(s, p):
        t = p.get('t', 0); bob = p.get('bob', 0); br = p.get('br', 0); run = p.get('run', 0); ln = p.get('lean', 0)
        cap = sway_rows(s.capeF, s.oy + 26, 11, 1.5 + run * 1.2, t, .10); tip = sway_cols(s.tipF, s.ox + 9, 9, 1.4 + run * .6, t, .06, run * 1.2)
        body = (s.body2 if 'draw' in p else s.body).copy()
        if p.get('blink'):
            for x in (21, 22, 23, 28): s.put(body, {(x, 13): (252, 210, 176), (x, 14): (24, 60, 56)})
        by = p.get('hy', 0); ls = [cap, tip, body]
        if 'draw' in p:
            gx, gy = s.g0[0] + 1, s.g0[1] - 5 + by; b, nock, string = bow(gx, gy, p['draw'], p.get('arrow', False)); ls[2] = body; ls[1] = over(tip, string)
            fore = shift(s.fore, 0, -4 + by); arm = E(); hnd = shift(s.hand, 1, -5 + by)
            ls += [fore, b, hnd]
            if p.get('hold', True): ls.append(s.drawarm(nock[0], nock[1]))
            else: ls.append(s.drawarm(*s.P(17, 19)))
        else: ls += [shift(s.fore, 0, by), shift(s.bow, 0, by), shift(s.hand, 0, by)]
        out = E()
        for i, l in enumerate(ls):
            if br and i:
                if i == 2: a, b = split(l, s.oy + 29); l = over(b, shift(a, 0, 1))
                else: l = shift(l, 0, 1)
            if i == 2: out = over(out, s.leg(s.R, p.get('rd', 0), p.get('ry', 0)), s.leg(s.L, p.get('ld', 0), p.get('ly', 0)))
            out = over(out, shift(l, ln, bob))
        for f in p.get('fx', ()):
            if f[0] == 'wind':                            # 화살이 지나간 바람 줄기
                x0, y, n = f[1:]
                for k, (dy, a, b) in enumerate(((0, 0, n), (-2, 4, n - 6), (2, 3, n - 8))):
                    for x in range(x0 + a, x0 + b): out[y + dy, x] = tuple(s.fx[2 if k == 0 and x > x0 + n // 2 else 1 if k == 0 else 0]) + (255,)
            else: star(out, *f[1:])
        return out
    def attack(s):
        x, y = s.g0[0] + 1, s.g0[1] - 6
        return [dict(t=.1, draw=2, arrow=True), dict(t=.2, draw=7, arrow=True, lean=-1), dict(t=.3, draw=10, arrow=True, lean=-1), dict(t=.5, draw=0, hold=False, lean=1, fx=[('wind', x + 4, y, 24), ('st', x + 28, y, 4, (255, 255, 255), (150, 236, 190))]),
                dict(t=.6, draw=0, hold=False, fx=[('wind', x + 14, y, 16)]), dict(t=.8, hy=-2)]
    def special(s):
        S = []; tab = (None, 1, 4, 7, 8, 8, 7, 4, 1, None)     # 시위를 당겨 겨눠 보고 천천히 풂
        for i, d in enumerate(tab):
            p = dict(t=i / 5, br=1 if i in (4, 5) else 0, blink=i in (0, 9))
            if d is not None: p.update(draw=d, arrow=True)
            if i in (4, 5): p['fx'] = [('st', s.g0[0] + 11, s.g0[1] - 5, 3 if i == 4 else 2, (255, 255, 255), (150, 236, 190))]
            S.append(p)
        return S

# ═════════ 바르칸
class Barkan(Rig):
    die = ((150, 200, 255), (240, 248, 255), (84, 112, 214)); fx = ((74, 104, 206), (150, 206, 255), (255, 255, 255))
    def __init__(s):
        super().__init__('barkan', 18, {(26, 17): (150, 84, 40), (26, 19): (120, 66, 36)})
        A = {20: (25, 29), 21: (25, 32), 22: (20, 33), 34: (20, 32), 35: (20, 32), 36: (20, 32), 37: (20, 31), 38: (22, 31), 39: (23, 30), 40: (24, 29), 41: (25, 28), 42: (26, 27)}
        def sh(x, y, c):
            if 23 <= y <= 33: return 19 <= x <= 33 if y < 30 else 20 <= x <= 33
            return y in A and A[y][0] <= x <= A[y][1]
        s.shield = s.cut(sh)
        # 방패에 가려졌던 몸·팔·다리 (방패를 내밀 때 드러나는 몇 칸)
        dk, b0, b1, b2 = (26, 18, 40), (38, 46, 110), (58, 78, 170), (92, 122, 214); sv = (158, 152, 190); cells = {}
        for y in range(22, 42):
            for x in range(19, 29):
                X, Y = s.P(x, y)
                if s.body[Y, X, 3] or not s.shield[Y, X, 3]: continue
                if 24 <= y <= 29: c = b1 if x < 22 else dk if x == 22 else None                          # 옆구리
                elif 30 <= y <= 33: c = (150, 84, 36) if y in (31, 32) and x < 22 else dk if x <= 22 else None
                elif 34 <= y <= 37: c = (b1 if y < 36 else b0) if x < 24 else dk if x == 24 else None
                elif y >= 38: c = (52, 46, 92) if 21 <= x <= 25 and y >= 40 else b0 if x < 25 else dk if x <= 26 else None
                else: c = dk if x < 22 else None
                if c: cells[(x, y)] = c
        s.put(s.body, cells)
        s.armc = {}                                                                                      # 방패를 쥔 팔 (몸과 방패 사이)
        for x in range(18, 30):
            for y, c in ((25, dk), (26, b2), (27, b1), (28, b1), (29, b0), (30, dk)): s.armc[(x, y)] = c if x % 5 else (sv if c in (b2, b1) else dk)
        s.plume = s.cut(lambda x, y, c: x <= 19 and y <= 19 and c[0] > c[2] * 1.5 + 4 and c[0] > c[1] * 1.8 + 10 and not (x >= 8 and y >= 13) and not (x in (16, 17) and y == 5))
        s.cape = s.cut(lambda x, y, c: (x <= 7 and y >= 34) or (x <= 5 and y >= 32))
        s.fist = s.cut(lambda x, y, c: 5 <= x <= 12 and 30 <= y <= 34 and not (x == 12 and y >= 33))
        s.legs(38, (8, 15), (18, 27))
        s.plF = extend(s.plume, s.full, ((1, 0), (0, 1)), 3); s.capeF = extend(s.cape, s.full, ((1, 0),), 4)
        s.fistU = s.body.copy(); s.body = over(s.body)
        for y in range(29, 35):
            for x in range(6, 12): s.put(s.body, {(x, y): dk})
    def pose(s, p):
        t = p.get('t', 0); bob = p.get('bob', 0); br = p.get('br', 0); run = p.get('run', 0); ln = p.get('lean', 0); sx, sy = p.get('sx', 0), p.get('sy', 0)
        cap = sway_rows(s.capeF, s.oy + 33, 8, 1.4 + run, t, .10); pl = sway_cols(s.plF, s.ox + 14, 13, 1.6 + run * .7, t, .045, run * 1.4 + p.get('pl', 0))
        body = s.body.copy()
        if p.get('blink'):
            for x in (16, 17, 22, 23): s.put(body, {(x, 18): (30, 26, 44), (x, 19): (64, 120, 190)})
        if p.get('eye'):
            for x in (16, 17, 22, 23): s.put(body, {(x, 18): (220, 250, 255), (x, 19): (255, 255, 255)})
        shl = s.shield
        if p.get('glow'):                                 # 방패의 금 십자가 빛남
            shl = shl.copy(); g = p['glow']; c = shl[..., :3].astype(int); m = (shl[..., 3] > 0) & (c[..., 0] > c[..., 2] + 50) & (c[..., 0] > 140)
            shl[m, :3] = np.minimum(255, c[m] + np.array([g, g, int(g * 1.2)])).astype(np.uint8)
        arm = s.put(E(), {k: v for k, v in s.armc.items() if k[0] <= 20 + sx}) if sx > 2 else E()
        ls = [cap, pl, body, shift(s.fist, p.get('fx1', 0), p.get('fy1', 0)), arm, shift(shl, sx, sy)]
        out = E()
        for i, l in enumerate(ls):
            if br and i:
                if i == 2: a, b = split(l, s.oy + 34); l = over(b, shift(a, 0, 1))
                else: l = shift(l, 0, 1)
            if i == 2: out = over(out, s.leg(s.R, p.get('rd', 0), p.get('ry', 0)), s.leg(s.L, p.get('ld', 0), p.get('ly', 0)))
            out = over(out, shift(l, ln, bob))
        for f in p.get('fx', ()):
            if f[0] == 'sw': out = over(out, swoosh(*f[1:], s.fx))
            else: star(out, *f[1:])
        return out
    def attack(s):
        cx, cy = s.P(20, 30)                              # 방패를 당겼다가 온몸으로 밀쳐 냄
        return [dict(t=.1, lean=-1, sx=-1, fx1=-1), dict(t=.2, lean=-3, sx=-2, sy=1, fx1=-1, pl=-1, br=1), dict(t=.35, lean=2, sx=4, sy=-1, rd=2, pl=2, glow=40, fx=[('sw', cx, cy, 22, 27, -44, 34)]),
                dict(t=.5, lean=4, sx=7, sy=-1, rd=3, pl=3, glow=70, fx=[('sw', cx + 6, cy, 23, 30, -52, 38), ('st', cx + 40, cy, 5, (255, 255, 255), (150, 206, 255))]),
                dict(t=.6, lean=4, sx=6, sy=-1, rd=3, pl=2, glow=30, fx=[('st', cx + 40, cy, 3, (255, 255, 255), (150, 206, 255))]), dict(t=.8, lean=1, sx=2, rd=1)]
    def special(s):
        S = []                                            # 방패를 들어 올려 십자와 눈을 빛냄
        for i in range(10):
            u = (0, .4, .8, 1, 1, 1, 1, .6, .3, 0)[i]; p = dict(t=i / 5, sy=-4 * u, sx=1 * u, glow=int(80 * u), eye=3 <= i <= 6, br=0, blink=i in (0, 9), fy1=-1 if u > .5 else 0)
            if 3 <= i <= 6: q = s.P(28, 24 + 0); p['fx'] = [('st', *((q[0] + 9, q[1] - 6), (q[0] - 7, q[1] + 1), (q[0] + 7, q[1] + 10), (q[0], q[1] + 2))[i - 3], (3, 2, 2, 4)[i - 3], (255, 255, 255), (255, 226, 130))]
            S.append(p)
        return S

# ═════════ 카엘 (12-24)
def dagger(hx, hy, ang, ln=11, half=1.9):
    """단검 한 자루 — GPT 그림의 날 빛깔(흰 날·푸른 잿빛·남빛 외곽선). (hx,hy) = 쥔 손, ang = 칼끝 방향"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); up = 1 if ca >= 0 else -1
    pal = {1: (250, 250, 254), 2: (196, 208, 230), 3: (150, 168, 212), 4: (70, 42, 52)}
    def fn(x, y):
        dx, dy = x - hx, y - hy; u = dx * ca + dy * sa; v = (-dx * sa + dy * ca) * up; ids = np.zeros(x.shape, int)
        w = half * np.clip((ln + 2 - u) / 5, 0, 1); b = (u > 1.5) & (u < ln + 2) & (np.abs(v) <= w)
        ids[b] = 2; ids[b & (v < -.2)] = 1; ids[b & (v > .7)] = 3; ids[(u > -2.4) & (u <= 1.5) & (np.abs(v) < .9)] = 4
        return ids, pal
    return rim(raster(fn), (28, 16, 62))
def hand(l, x, y, c=((254, 196, 148), (240, 160, 124), (60, 30, 44))):
    x, y = int(round(x)), int(round(y))
    for dy, r in enumerate((' kk ', 'kabk', 'kabk', ' kk ')):
        for dx, ch in enumerate(r):
            if ch != ' ': l[y - 1 + dy, x - 1 + dx] = c['abk'.index(ch)] + (255,)
    return l

class Kael(Rig):
    die = ((168, 96, 240), (232, 200, 255), (72, 36, 128)); fx = ((104, 44, 176), (190, 110, 246), (250, 236, 255))
    def __init__(s):
        vi = (132, 20, 220); super().__init__('kael', 26, {(27, 16): vi, (28, 16): vi, (33, 16): vi})
        s.blB = s.cut(lambda x, y, c: x <= 13 and 33 <= y <= 40 and not (x == 13 and y == 33))
        s.blF = s.cut(lambda x, y, c: x >= 39 and 25 <= y <= 31)
        s.scU = s.cut(lambda x, y, c: (x <= 14 and 11 <= y <= 15) or (x <= 15 and 15 <= y <= 17) or (x <= 4 and 18 <= y <= 20))
        s.scL = s.cut(lambda x, y, c: (x <= 15 and 18 <= y <= 22) or (x <= 12 and 23 <= y <= 24) or (x <= 9 and 25 <= y <= 31))
        s.legs(38, (14, 24), (27, 39))
        s.scUF = extend(s.scU, s.full, ((1, 0),), 4); s.scLF = extend(s.scL, s.full, ((1, 0),), 4)
        s.armF = s.cut(lambda x, y, c: x >= 33 and 26 <= y <= 32, True); s.armB = s.cut(lambda x, y, c: 11 <= x <= 17 and 27 <= y <= 36 and not (x >= 17 and y >= 34), True)
        s.gF, s.gB = s.P(37.5, 30.5), s.P(14.5, 33)
        s.noF = s.body.copy(); s.noB = None
        for y in range(26, 33):                            # 앞팔을 내밀 때 빈 소매 자리
            for x in range(36, 40):
                X, Y = s.P(x, y); s.noF[Y, X] = 0
    def pose(s, p):
        t = p.get('t', 0); bob = p.get('bob', 0); br = p.get('br', 0); run = p.get('run', 0); ln = p.get('lean', 0); cr = p.get('cr', 0)
        up = sway_cols(s.scUF, s.ox + 14, 13, 2.3 + run * .6, t, .055, run * 1.5 + p.get('sl', 0)); lo = sway_cols(s.scLF, s.ox + 14, 13, 2.6 + run * .6, t + .3, .055, run * 2 + p.get('sl', 0))
        fx_, fy_ = p.get('F', (0, 0)); bx, by = p.get('B', (0, 0)); body = (s.noF if (fx_, fy_) != (0, 0) else s.body).copy()
        if p.get('blink'):
            for x in (25, 26, 27, 28, 32, 33): s.put(body, {(x, 16): (70, 34, 70), (x, 17): (254, 200, 160)})
        if p.get('eye'):                                   # 눈빛이 번뜩임
            for x in (27, 28, 33): s.put(body, {(x, 16): (226, 130, 255)})
            for x in (26, 27, 32): s.put(body, {(x, 17): (255, 220, 255)})
        g1 = E()
        aF = shift(s.armF, fx_, fy_); aB = shift(s.armB, bx, by); wF = shift(s.blF, fx_, fy_); wB = shift(s.blB, bx, by)
        if 'wF' in p: wF = dagger(s.gF[0] + fx_ + 1, s.gF[1] + fy_, p['wF']) if p['wF'] is not None else E()
        if 'wB' in p: wB = dagger(s.gB[0] + bx, s.gB[1] + by, p['wB'])
        ls = [up, lo, body, over(wB, aB) if 'wB' in p or (bx, by) != (0, 0) else wB, over(wF, aF) if 'wF' in p or (fx_, fy_) != (0, 0) else wF]
        out = E(); fade = p.get('fade')
        for i, l in enumerate(ls):
            if br and i >= 0:
                if i == 2: a, b = split(l, s.oy + 33); l = over(b, shift(a, 0, br))
                else: l = shift(l, 0, br)
            if i == 2: out = over(out, s.leg(s.R, p.get('rd', 0), p.get('ry', 0)), s.leg(s.L, p.get('ld', 0), p.get('ly', 0)))
            out = over(out, shift(l, ln, bob))
        if fade is not None:                               # 그림자로 흩어짐 (아래부터 성긴 칸으로)
            rng = np.random.RandomState(5); m = rng.rand(H, W) < fade; m[s.oy + 13:s.oy + 18, s.ox + 25:s.ox + 34] = False
            keep = out[..., 3] > 0; out[m & keep] = 0; d = (~m) & keep & (fade > .3); d[s.oy + 13:s.oy + 18, s.ox + 25:s.ox + 34] = False
            out[d, :3] = (out[d, :3] * (1 - fade * .6) + np.array((44, 20, 84)) * fade * .6).astype(np.uint8)
            for y, x in zip(*np.where(m & keep)):
                if rng.rand() < .10 and y > 14: glow1(out, y - int(rng.rand() * 9) - 2, x - int(rng.rand() * 5), (120, 60, 190), .7)
        for f in p.get('fx', ()):
            if f[0] == 'sw': out = over(out, swoosh(*f[1:], s.fx))
            elif f[0] == 'toss': q = math.radians(f[3]); out = over(out, dagger(f[1] - 5.5 * math.cos(q), f[2] - 5.5 * math.sin(q), f[3]))   # 날 가운데를 축으로 돎
            else: star(out, *f[1:])
        return out
    def attack(s):
        cx, cy = s.P(26, 27); V = ((255, 255, 255), (206, 140, 255))      # 몸을 낮췄다 파고들며 앞날로 긋고, 뒷날로 엇갈려 긋기
        return [dict(t=.1, br=2, lean=-2, F=(-2, 1), wF=-48, sl=1), dict(t=.2, br=3, lean=-3, F=(-3, 1), wF=-68, B=(-1, -1), wB=170, sl=2),
                dict(t=.35, lean=4, F=(3, -1), wF=10, rd=3, sl=4, fx=[('sw', cx + 4, cy, 21, 27, -84, 34)]),
                dict(t=.5, lean=6, F=(1, 2), wF=48, B=(8, -4), wB=14, rd=4, ld=-1, sl=4, fx=[('sw', cx + 6, cy, 20, 26, -40, 66), ('st', cx + 32, cy + 3, 4) + V]),
                dict(t=.6, lean=5, F=(0, 1), wF=30, B=(5, -3), wB=-10, rd=3, sl=3, fx=[('st', cx + 32, cy + 3, 2) + V]), dict(t=.8, lean=1, br=1, sl=1)]
    def special(s):
        S = []; gx, gy = s.gF[0] + 1, s.gF[1]                             # 앞 단검을 빙그르 던졌다 거꾸로 받고, 눈빛이 번뜩임
        for i in range(10):
            p = dict(t=i / 5, br=1 if i in (0, 6) else 0)
            if i in (1, 2, 3, 4, 5):
                h = (0, 9, 20, 25, 21, 10)[i]; p.update(F=(0, -1 if i in (1, 5) else 0) if i in (1, 5) else (0, 0), wF=None, fx=[('toss', gx + 6, gy - h, (-30, -150, 90, -30, -150)[i - 1] % 360)])
            if i in (6, 7): p.update(F=(-1, -1), wF=104)
            if i == 8: p.update(F=(0, -1), wF=38)
            if i in (7, 8): p['eye'] = 1
            if i == 7: p.setdefault('fx', []).append(('st', *s.P(29, 15), 3, (255, 255, 255), (206, 140, 255)))
            S.append(p)
        return S

# ═════════ 프레야 (12-24)
class Freya(Rig):
    die = ((150, 220, 255), (240, 252, 255), (84, 130, 226)); fx = ((70, 128, 224), (140, 214, 255), (246, 253, 255))
    def __init__(s):
        super().__init__('freya', 21, {(10, 35): (36, 40, 140), (10, 8): (24, 18, 96)})
        s.staff = s.cut(lambda x, y, c: (x >= 32 and 10 <= y <= 22) or (x >= 34 and 23 <= y <= 24) or (x >= 35 and 25 <= y <= 32) or (x >= 36 and y == 33))
        s.low = s.cut(lambda x, y, c: (x >= 33 and 38 <= y <= 46) or (x >= 34 and y == 47))
        s.hand = s.cut(lambda x, y, c: x >= 33 and 33 <= y <= 38)
        s.slv = s.cut(lambda x, y, c: 29 <= x <= 33 and 33 <= y <= 39, True)
        cp = {39: 9, 40: 11, 41: 11, 42: 11, 43: 11, 44: 11, 45: 11, 46: 10, 47: 8, 48: 7, 49: 6, 50: 6}
        s.cape = s.cut(lambda x, y, c: y in cp and x <= cp[y] and not (y == 39 and x <= 5))
        s.brL = s.cut(lambda x, y, c: (x <= 12 and 27 <= y <= 34) or (x <= 9 and 35 <= y <= 39))
        s.brR = s.cut(lambda x, y, c: x >= 29 and 26 <= y <= 32)
        s.capeF = extend(s.cape, s.full, ((1, 0), (0, -1)), 4); s.brLF = extend(s.brL, s.full, ((1, 0),), 3)
        for y in range(27, 35):                            # 땋은 머리가 흔들릴 때 드러나는 자리: 망토 안쪽
            for x in range(10, 13): s.put(s.body, {(x, y): (28, 22, 104)})
        s.tip = s.P(39, 18)
    def pose(s, p):
        t = p.get('t', 0); bob = p.get('bob', 0); br = p.get('br', 0); run = p.get('run', 0); ln = p.get('lean', 0); sx, sy = p.get('sx', 0), p.get('sy', 0)
        cap = sway_cols(s.capeF, s.ox + 11, 11, 1.5 + run, t, .06, run * 1.2 + p.get('cl', 0)); bl = sway_rows(s.brLF, s.oy + 27, 12, 1.2 + run * .5, t + .1, .06); brr = sway_rows(s.brR, s.oy + 26, 8, .9, t + .2, .06)
        body = s.body.copy()
        dress = body.copy(); dress[:s.oy + 42] = 0; body[s.oy + 42:] = 0; dress = sway_rows(dress, s.oy + 43, 11, .75 + run * 1.0, t, .10)          # 치맛단 물결
        if p.get('blink'):
            sk = (253, 220, 212); dk = (52, 34, 104)
            s.put(body, {(x, y): sk for x in (19, 20, 21, 22, 27, 28) for y in (20, 21)}); s.put(body, {(x, 22): dk for x in (19, 20, 21, 22, 27, 28)}); s.put(body, {(19, 20): (200, 190, 230), (19, 21): (190, 150, 200)})
        st, lw = s.staff, s.low
        if p.get('glow'):
            g = p['glow']; st = st.copy(); c = st[..., :3].astype(int); m = (st[..., 3] > 0) & (c.sum(2) > 330); st[m, :3] = np.minimum(255, c[m] + np.array((g, g, g))).astype(np.uint8)
        arm = over(shift(s.slv, sx - 1 if sx > 1 else sx, sy * .5), shift(s.hand, sx, sy)); wand = over(shift(over(st, lw), sx, sy))
        ls = [cap, bl, body, brr, wand, arm]; out = E()
        for i, l in enumerate(ls):
            if br and i:
                l = shift(l, 0, 1)
                if i == 2: l[s.oy + 42:] = 0
            if i == 2: out = over(out, shift(dress, round(ln * .5), 0 if bob >= 0 else bob))
            out = over(out, shift(l, ln, bob))
        fl = p.get('flakes')
        if fl is not None:                                 # 지팡이에서 흩날리는 눈송이
            for j, (x, y, v) in enumerate(((36, 22, .3), (43, 23, -.2), (40, 24, .5), (33, 25, -.4))):
                q = (fl + j * .25) % 1; X, Y = int(s.ox + x + 3 * sn(q + v)), int(s.oy + y + q * 22)
                if 0 <= X < W and Y < FOOT and not out[Y, X, 3]:
                    glow1(out, Y, X, (236, 250, 255), .9 - q * .4)
                    if j % 2 == 0:
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            if X + dx < W and not out[Y + dy, X + dx, 3]: glow1(out, Y + dy, X + dx, (150, 214, 255), .5)
        C0, C1 = (255, 255, 255), (150, 222, 255)
        for f in p.get('fx', ()):
            if f[0] == 'ring':                             # 얼음 결정 고리
                _, cx, cy, r, ph, n = f
                for j in range(n):
                    a = ph + j / n; x, y = cx + r * cs(a), cy + r * .42 * sn(a)
                    if sn(a) < 0 and out[int(y), int(x), 3]: continue
                    star(out, x, y, 2 if j % 2 == 0 else 1, C0, C1)
            elif f[0] == 'spike':                          # 발치에 솟는 얼음 결정
                _, x, h = f
                for q in range(int(h)):
                    w = max(0, int((h - q) * .3))
                    for d in range(-w - 1, w + 2):
                        Y, X = FOOT - q, int(x + d)
                        if 0 <= X < W: out[Y, X] = ((24, 40, 128) if abs(d) == w + 1 else (244, 252, 255) if d < 0 or w == 0 else (120, 200, 255)) + (255,)
                Y = FOOT - int(h); out[Y, int(x)] = (24, 40, 128, 255)
            elif f[0] == 'breath':                         # 지팡이 끝에서 앞으로 뻗는 찬 숨결
                _, x, y, n = f; rng = np.random.RandomState(3)
                for q in range(n):
                    for _ in range(2):
                        X, Y = int(x + q), int(y + (rng.rand() - .5) * (2 + q * .5))
                        if 0 <= X < W and 0 <= Y < H: glow1(out, Y, X, (236, 250, 255) if rng.rand() < .4 else (130, 204, 255), .85 - q / n * .4)
            else: star(out, *f[1:4], C0, C1)
        return out
    def attack(s):
        x, y = s.tip                                       # 지팡이를 치켜들어 냉기를 모았다 앞으로 내밂
        return [dict(t=.1, sy=-3, sx=-1, glow=30, fx=[('st', x - 1, y - 3, 3)]), dict(t=.2, sy=-6, sx=-2, lean=-1, glow=80, cl=1, fx=[('st', x - 3, y - 6, 6)]),
                dict(t=.35, sy=-1, sx=3, lean=2, glow=60, cl=2, fx=[('breath', x + 10, y - 1, 7), ('st', x + 7, y - 1, 4)]), dict(t=.5, sy=0, sx=4, lean=2, glow=40, cl=2, fx=[('breath', x + 11, y, 12), ('st', x + 6, y, 2)]),
                dict(t=.6, sy=0, sx=3, lean=1, glow=20, cl=1, fx=[('breath', x + 17, y, 7)]), dict(t=.8, sx=1)]
    def special(s):
        S = []; x, y = s.tip; cx, cy = W // 2 + 1, FOOT - 14        # 지팡이를 들자 얼음 결정이 둘레를 돌고 발치에 얼음꽃이 솟았다 짐
        for i in range(10):
            u = (.2, .6, 1, 1, 1, 1, 1, .7, .3, 0)[i]; p = dict(t=i / 5, sy=round(-5 * u), glow=int(80 * u), blink=i in (3, 4), br=0); f = []
            if 1 <= i <= 8: f.append(('ring', cx, cy, 26 if i not in (1, 8) else 20, i / 9, 6))
            hs = (0, 0, 3, 7, 10, 10, 9, 6, 3, 0)[i]
            if hs: f += [('spike', W // 2 - 25, hs * .8), ('spike', W // 2 + 21, hs), ('spike', W // 2 + 26, hs * .6)]
            if i in (4, 5): f.append(('st', x, y - 5, 5 if i == 4 else 3))
            p['fx'] = f; S.append(p)
        return S

ALL = dict(garon=Garon, silphina=Silphina, barkan=Barkan, kael=Kael, freya=Freya)
def build(name):
    r = ALL[name](); fr = seq(r, r.pose); st = np.stack(fr); al = st[..., 3] > 0
    xs = np.where(al.any((0, 1)))[0]; ys = np.where(al.any((0, 2)))[0]
    half = max(W // 2 - xs.min(), xs.max() + 1 - W // 2) + 1; top = max(0, ys.min() - 1)
    st = st[:, top:, W // 2 - half:W // 2 + half]
    b = fr[0][..., 3] > 0; bx = np.where(b.any(0))[0]; by = np.where(b.any(1))[0]
    return st, (half * 2, H - top, int(bx.max() - bx.min() + 1), int(FOOT - by.min() + 5))

def sheet(st):
    n, h, w = st.shape[:3]; im = Image.new('RGBA', (w * 12, h * 3))
    for i in range(n): im.paste(Image.fromarray(st[i]), ((i % 12) * w, (i // 12) * h))
    return im

if __name__ == '__main__':
    import re
    a = sys.argv[1:]; write = 'write' in a; names = [x for x in a if x in ALL] or list(ALL)
    for n in names:
        st, (w, h, bw, bh) = build(n); im = sheet(st); print(n, im.size, 'super( "sprites/summons/legend_%s.png", %d, %d, %d, %d, 0.4f )' % (n, w, h, bw, bh))
        if write:
            im.save(os.path.join(OUT, 'legend_%s.png' % n))
            J = os.path.join(HERE, '..', '..', '..', '..', 'core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java'); t = open(J).read()
            t2 = re.sub(r'(class %s extends )\w+( \{ public %s\(\)\{ super\( "sprites/summons/legend_%s.png", )[^)]*\)' % (n.capitalize(), n.capitalize(), n), r'\g<1>Epic\g<2>%d, %d, %d, %d, 0.4f )' % (w, h, bw, bh), t)
            open(J, 'w').write(t2)
        k = 3; pv = Image.new('RGBA', (w * 12, h * 3), (62, 58, 72, 255)); pv.alpha_composite(im); pv = pv.resize((pv.width * 2, pv.height * 2), 0); pv.save('/home/claude/work/leg/s_%s.png' % n)
