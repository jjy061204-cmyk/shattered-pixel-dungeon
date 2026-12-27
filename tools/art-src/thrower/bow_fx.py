# 사냥꾼의 전직 활 셋의 이펙트 2판 (12-28, 사용자 요청 '더 디테일하게, 각 활에 특화된 궤적과 피격으로')
#  저격의 활 = 한 줄 탄도와 꿰뚫는 은빛 창 · 생명의 활 = 감겨 자란 덩굴과 상처에서 피는 꽃 · 표적의 활 = 조여들어 맞물리는 과녁과 꽂혀 떠는 화살
#  arcane_fx.py와 같은 규칙: 원작 도트 굵기 1배, 0~90도를 5.625도씩 17줄(나머지 방향은 게임에서 뒤집음)
#   effects/bow/sniper_hit.png 56칸 9장 · sniper_crit.png 72칸 10장 · warden_hit.png 56칸 13장 · thrower_hit.png 56칸 11장 (모두 17줄), thrower_aim.png 56칸 7장 (날아가는 동안 조여드는 과녁)
#   effects/bow/sniper_ring.png 24칸 5장 x 17줄 : 탄도를 따라 벌어지는 공기의 고리
#   effects/bow/shot.png 32칸 5장 x 51줄 : 쏘는 순간 (저격·생명·표적 17줄씩)
#   effects/bow/bits.png 8칸 : 덩굴에 돋는 잎(0줄, 네 방향 x 세 장)과 꽃(1~3줄 분홍·흰·보라, 봉오리·핌·시듦)
#  궤적(탄도·덩굴·점선)은 코드 effects/BowTrailFX.java가 그림.   python3 bow_fx.py [확인그림.png]
import os, sys
import numpy as np
from PIL import Image
import arcane_fx as F
A = F.A + 'effects/bow/'; hx = F.hx; ease = F.ease; field = F.field; put = F.put; shard = F.shard; ANG = F.ANG; RA, RB, RC = F.RA, F.RB, F.RC
os.makedirs(A, exist_ok=True)
STEEL = [hx(c) for c in ('86a8cc', '9cbcdc', 'b6d2ea', 'd0e4f6', 'eaf5ff', 'ffffff')]; STEEL_A = (.26, .36, .48, .62, .78, .95)
GOLD = [hx(c) for c in ('a86a1c', 'd8942c', 'f4bc48', 'ffd970', 'fff0b0', 'ffffff')]; GOLD_A = (.36, .46, .58, .7, .82, .94)
VINE = [hx(c) for c in ('1c4c2c', '2a6a34', '3c8c3c', '5cb04c', '88d460', 'c0f088')]; LEAF = [hx(c) for c in ('246030', '348040', '4ca448', '70c858', '9ce470', 'd4f8a4')]; SOLID = (.8, .86, .9, .92, .94, .96)
PINK = [hx(c) for c in ('a83868', 'cc5488', 'e878a8', 'f8a0c4', 'ffc8de', 'fff0f6')]; YOLK = [hx(c) for c in ('b87c1c', 'd89c28', 'f0bc3c', 'ffd85c', 'ffec94', 'fffbd8')]
RED = [hx(c) for c in ('7c1c1c', 'a82828', 'd03c34', 'ec5444', 'ff8468', 'ffd0bc')]; CREAM = [hx(c) for c in ('b09c8c', 'd0bcac', 'e8d8c8', 'f8ecdc', 'fff8ec', 'ffffff')]

def lay(o, v, lad, al, size, k=1.):
    """밝기 v를 여섯 단 빛깔로 찍어 o 위에 얹음"""
    v = np.clip(v, 0, 1); p = F.paint(v, size, 1.); a = np.zeros((size, size, 4)); lv = np.zeros((size, size), int)
    for i, c in enumerate(F.BLUE): lv[(p[..., :3] == c).all(-1) & (p[..., 3] > 0)] = i + 1
    for i in range(1, 7): a[lv == i] = lad[i - 1] + (255 * al[i - 1] * k,)
    if o is None: o = np.zeros((size, size, 4))
    sa = a[..., 3:] / 255; da = o[..., 3:] / 255; oa = sa + da * (1 - sa); rgb = np.where(oa > 0, (a[..., :3] * sa + o[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6), 0)
    return np.concatenate([rgb, oa * 255], -1)
def line(v, u, w, W, a, b, val):
    s = (u - a) / (b - a); q = np.abs(w) / (W * np.clip(np.minimum(s / .5, (1 - s) / .5), 0, 1) ** .8 + .2); return put(v, (s > 0) & (s < 1) & (q < 1), (1.06 - q * .45) * val)
def axes(size, deg):
    n = size * F.SS; c = (np.arange(n) + .5) / F.SS - size / 2; return np.meshgrid(c, c)      # 화면 가로·세로

# ───────────── 저격의 활
def sniper(t, deg, size, crit):
    u, w = field(size, deg); x, y = axes(size, deg); K = 1.2 if crit else 1.; o = None; f = 1 - t; v = np.zeros_like(u)
    # 1) 몸을 꿰뚫은 가늘고 긴 창: 꼬리가 앞으로 쏠려 가며 가늘어지고, 끝은 나간 쪽으로 빠져나감
    g = max(0, 1 - t / .62)
    if g > 0: v = line(v, u, w, (1.9 if crit else 1.35) * g ** .6 + .25, (-23 + 40 * ease(t / .62, 1.4)) * K, (17 + 8 * ease(t / .25)) * K, .7 + .3 * g)
    # 2) 뚫고 나간 자리에서 앞으로 밀려 나가는 납작한 고리 (한 칸 굵기)
    for j in range(2 if crit else 1):
        tt = t - .1 - j * .16
        if tt > 0:
            R = (3 + 7.5 * ease(tt / .7) - 2 * j) * K; cu = (7 + 5 * ease(tt) + 5 * j) * K; e = np.hypot((u - cu) / .3, w); v = put(v, (np.abs(e - R) < (.95 * (1 - tt) + .35) * (1 + 1.5 * np.minimum(1, np.abs(u - cu) / (R * .3 + .1)))), (.8 - .15 * j) * (1 - tt) ** .7)
    # 3) 나간 쪽 좁은 부채꼴로 곧게 튀는 가는 쇳빛 줄기, 끝마다 점 하나
    n = 7 if crit else 5
    for i in range(n):
        a = ((i + .5) / n - .5) * .95 + (RA[i] - .5) * .08; q = ease((t - .1) / .8, 1.7); d = (9 + (14 + 5 * RB[i] - 8 * abs(a)) * q) * K; z = f ** .8
        if t > .1: X, Y = (u - np.cos(a) * d) * np.cos(a) + (w - np.sin(a) * d) * np.sin(a), -(u - np.cos(a) * d) * np.sin(a) + (w - np.sin(a) * d) * np.cos(a); v = put(v, (X > -6.5 * z * (.7 + .5 * RC[i])) & (X < .8) & (np.abs(Y) < .5), .62 + .36 * np.clip(1 + X / 5, 0, 1))
    # 4) 들어온 쪽에서 되튀는 짧은 불똥 넷
    for i in range(4):
        a = (-1 if i % 2 else 1) * (2.2 + .5 * RB[i + 12]); d = (3 + (6 + 4 * RA[i + 12]) * ease(t, 2.4)) * K; z = max(0, 1 - t * 1.6); v = put(v, np.hypot(u - np.cos(a) * d, w - np.sin(a) * d) < .9 * z + .2, .9) if .1 < t < .6 else v
    o = lay(o, v, STEEL, STEEL_A, size, 1 - .45 * max(0, t - .5) / .5)
    # 5) 맞는 순간 급소로 조여드는 조준 눈금 넷 (화면에 곧게). 치명타는 금빛이고 별빛이 터짐
    m = np.zeros_like(u); D = (12.5 - 6.5 * ease(t / .28)) * K; b = max(0, 1 - max(0, t - .34) / .3)
    if b > 0:
        for h, s in ((x, y), (y, x)): m = put(m, (np.abs(s) < .62) & (np.abs(h) > D) & (np.abs(h) < D + 4.2), .95)
        o = lay(o, m, GOLD if crit else STEEL, GOLD_A if crit else STEEL_A, size, b)
    if crit:
        m = np.zeros_like(u); c = max(0, 1 - t / .55); L = 20 * ease(t / .16) * c ** .5 + .1
        if c > 0:
            for h, s in ((x, y), (y, x)): m = put(m, np.abs(h) / L + np.abs(s) / (2.4 * c + .2) < 1, 1.05 - np.abs(h) / (L * 1.7))
            for h, s in ((x + y, x - y), (x - y, x + y)): m = put(m, np.abs(h) / (L * .75) + np.abs(s) / (2.4 * c + .2) < 1, .72)
            m = put(m, np.hypot(x, y) < 3.2 * c, 1.)
        for i in range(8):
            a = i / 8 * 2 * np.pi + .39; d = 7 + 16 * ease(t, 2.2) * (.75 + .4 * RB[i]); z = f ** .8; m = put(m, np.abs(x - np.cos(a) * d) + np.abs(y - np.sin(a) * d) < 1.5 * z + .2, .9 - .3 * t) if t > .1 else m
        o = lay(o, m, GOLD, GOLD_A, size, 1 - .5 * max(0, t - .6) / .4)
    return o
def ring(t, deg):
    u, w = field(24, deg); f = 1 - t; R = 3.4 + 5.1 * ease(t); e = np.hypot(u / .32, w); v = np.zeros_like(u); v = put(v, np.abs(e - R) < (.55 * f + .4) * (1 + 1.2 * np.minimum(1, np.abs(u) / (R * .32 + .1))), .75 * f + .15); return lay(None, v, STEEL, STEEL_A, 24, .7 * f + .2)

# ───────────── 생명의 활
def curve(p, u, w, a, b, wd):
    """점들을 잇는 줄기까지의 거리와, 줄기의 왼쪽(빛)·오른쪽(그늘)"""
    d = np.full(u.shape, 99.); sd = np.zeros(u.shape)
    for i in range(a, b):
        (x0, y0), (x1, y1) = p[i], p[i + 1]; dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy + 1e-9; s = np.clip(((u - x0) * dx + (w - y0) * dy) / L, 0, 1); q = np.hypot(u - x0 - s * dx, w - y0 - s * dy); m = q < d; d = np.where(m, q, d); sd = np.where(m, (u - x0) * dy - (w - y0) * dx, sd)
    return d, sd
def tendril(sign):
    s = np.linspace(0, 1, 34); th = np.pi + sign * (s * 5.2 - .12); r = 4.6 * (1 - s) ** 1.5 + 9.2 - 1.8 * s; return np.stack([np.cos(th) * r, np.sin(th) * r * .94], 1)
VINES = [tendril(1), tendril(-1)]
def warden(t, deg):
    size = 56; u, w = field(size, deg); x, y = axes(size, deg); o = None; g = ease(t / .36, 1.7); wi = ease((t - .62) / .38, 1.3)
    # 1) 상처에서 번지는 옅은 잎빛 고리
    if t < .4: v = put(np.zeros_like(u), np.abs(np.hypot(u, w) - (4 + 11 * ease(t / .4))) < 1.1 * (1 - t / .4) + .3, .75 * (1 - t / .4)); o = lay(o, v, LEAF, (.3, .4, .5, .6, .7, .8), size)
    # 2) 들어온 쪽에서 감겨 들어 몸을 두르는 덩굴 둘, 마디마다 잎
    for k, p in enumerate(VINES):
        a, b = int(33 * wi), max(1, int(33 * g)); v = np.zeros_like(u)
        if b > a:
            d, sd = curve(p, u, w, a, b, 1); W = 1.15 if k == 0 else .95; v = put(v, d < W, np.where(sd * (1 if k else -1) > 0, .84, .5) - .12 * k); o = lay(o, v, VINE, SOLID, size, 1 - .35 * wi)
        lf = np.zeros_like(u)
        for j, q in enumerate((6, 12, 18, 24, 30)):
            if q + k * 2 > 32 or b <= q + k * 2 or a > q + k * 2 + 3: continue
            i = q + k * 2; dx, dy = p[i + 1] - p[i - 1]; an = np.arctan2(dy, dx) + (1.05 if (j + k) % 2 else -1.05); z = .86 * min(1, (b - i) / 5) * (1 - wi * .6); cx, cy = p[i] + np.array([np.cos(an), np.sin(an)]) * 3. * z
            X, Y = (u - cx) * np.cos(an) + (w - cy) * np.sin(an), -(u - cx) * np.sin(an) + (w - cy) * np.cos(an); m = np.abs(X) / (3.3 * z + .1) + (np.abs(Y) / (1.9 * z + .1)) ** 1.5 < 1; lf = put(lf, m, np.where(Y < 0, .95, .62)); lf = np.where(m & (np.abs(Y) < .34) & (X < 1.6 * z), .42, lf)
        o = lay(o, lf, LEAF, SOLID, size, 1 - .35 * wi)
    # 3) 가운데에서 피어나 잠깐 머물다 지는 꽃 (다섯 잎, 노란 꽃술)
    op = ease((t - .2) / .28, 2.); sh = ease((t - .66) / .34, 1.6)
    if op > 0:
        for i in range(5):
            a = -np.pi / 2 + i * 2 * np.pi / 5; rr = (1 + 3.3 * op) + 8 * sh * (.8 + .4 * RA[i]); cx, cy = np.cos(a + .35 * sh) * rr, np.sin(a + .35 * sh) * rr; z = (.35 + .65 * op) * (1 - .55 * sh); X, Y = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), -(x - cx) * np.sin(a) + (y - cy) * np.cos(a); q = np.hypot(X / (3.2 * z), Y / (2.6 * z)); v = put(np.zeros_like(u), q < 1, np.where(q > .8, .34, .62 + .3 * X / (3.2 * z)) + (.12 if i in (0, 4, 1) else 0)); o = lay(o, v, PINK, SOLID, size, 1 - .8 * sh ** 2)
        if sh < .75: r = np.hypot(x, y); v = put(np.zeros_like(u), r < 1.7 * op * (1 - .4 * sh) + .2, .9 - r * .2); o = lay(o, v, YOLK, SOLID, size, 1 - sh)
    # 4) 꽃이 벌어질 때 흩어지는 꽃가루
    if .3 < t < .86:
        tt = (t - .3) / .56; v = np.zeros_like(u)
        for i in range(7): a = i / 7 * 2 * np.pi + .5; d = 7 + (8 + 4 * RB[i]) * ease(tt, 1.7); v = put(v, np.hypot(x - np.cos(a) * d, y - np.sin(a) * d) < .85 * (1 - tt) + .25, .9 - .3 * tt)
        o = lay(o, v, YOLK, SOLID, size, 1 - tt * .8)
    return o

# ───────────── 표적의 활
def aim(t):
    """화살이 나는 동안 과녁이 조여듦: 붉은 고리·흰 고리와 바깥 눈금 넷 (t=1에 화살이 닿음)"""
    size = 56; x, y = axes(size, 0); r = np.hypot(x, y); g = ease(t, 1.5); R = 20 - 11.2 * g; al = .4 + .45 * g; o = lay(None, put(np.zeros_like(x), np.abs(r - R) < 1., .6), RED, SOLID, size, al); o = lay(o, put(np.zeros_like(x), np.abs(r - R + 3.2 - .7 * g) < .75, .7), CREAM, SOLID, size, al * .8); v = np.zeros_like(x)
    for h, s in ((x, y), (y, x)): v = put(v, (np.abs(s) < .8) & (np.abs(h) > R + 1.4) & (np.abs(h) < R + 5.4 - 2 * g), .74)
    return lay(o, v, RED, SOLID, size, al)
def thrower(t, deg):
    size = 56; u, w = field(size, deg); x, y = axes(size, deg); r = np.hypot(x, y); o = None
    br = ease((t - .56) / .44, 1.5); R = 8.8 + 2.2 * np.exp(-t * 9) * np.cos(t * 26); fade = 1 - br ** 1.2         # 1) 딱 맞물려 출렁이는 과녁 → 2) 네 조각으로 갈라져 흩어짐
    qx, qy = np.sign(x) * 5 * br, np.sign(y) * 5 * br; X, Y = x - qx, y - qy; r2 = np.hypot(X, Y); ok = (np.sign(X) == np.sign(x)) & (np.sign(Y) == np.sign(y)) if br > 0 else np.ones_like(x, bool); lit = .1 * np.clip(-(X + Y) / 9, -1, 1)
    for a, b, L, val in ((.7, 1., RED, .58), (.38, .7, CREAM, .66), (0, .38, RED, .64)): v = put(np.zeros_like(u), ok & (r2 >= R * a) & (r2 < R * b), val + lit); o = lay(o, v, L, SOLID, size, .8 * fade)
    v = put(np.zeros_like(u), ok & (np.abs(r2 - R) < .55), .2); o = lay(o, v, RED, SOLID, size, .9 * fade)
    if t < .4:        # 꽂히는 순간 번지는 고리 하나
        k = t / .4; v = put(np.zeros_like(u), np.abs(r - (R + 1.5 + 9 * ease(k))) < .9 * (1 - k) + .3, .9 - .4 * k); o = lay(o, v, CREAM, SOLID, size, .75 * (1 - k) + .1)
    # 3) 과녁 한가운데 꽂혀 떠는 화살: 어두운 테 → 흰 대와 붉은 띠 → 갈라진 붉은 깃
    vib = 2.6 * np.exp(-t * 4.5) * np.sin(t * 30); s = -u / 18.; W = w - vib * np.clip(s, 0, 1) ** 1.4; fl = (s > .72) & (s < 1.02) & (np.abs(W) < .9 + 8 * (s - .72)) & (np.abs(W) > (s - .9) * 11)
    sh = (s > -.04) & (s < .98) & (np.abs(W) < 1.); v = put(np.zeros_like(u), (s > -.08) & (s < 1.04) & (np.abs(W) < 1.9) | (s > .68) & (s < 1.06) & (np.abs(W) < 1.8 + 8 * (s - .72)) & (np.abs(W) > (s - .86) * 11 - 1), .06); o = lay(o, v, [hx('3a1414')] * 6, (.8,) * 6, size, fade)
    o = lay(o, put(np.zeros_like(u), sh, np.where(W < 0, .95, .6)), CREAM, (1,) * 6, size, fade); o = lay(o, put(np.zeros_like(u), sh & (s > .2) & (s < .36) | fl, np.where(W < 0, .74, .5)), RED, (1,) * 6, size, fade); v = np.zeros_like(u)
    for i in range(6): a = (i / 5 - .5) * 2.2 + np.pi * (i % 2); d = 9 + (6 + 5 * RB[i + 6]) * ease(t, 2.2); z = max(0, 1 - t * 1.6); v = put(v, np.hypot(u - np.cos(a) * d, w - np.sin(a) * d) < 1. * z + .2, .85) if z > 0 else v
    return lay(o, v, CREAM, SOLID, size, .9)

# ───────────── 쏘는 순간
def shot(kind, t, deg):
    u, w = field(32, deg); v = np.zeros_like(u); f = 1 - t
    if kind == 0:     # 앞으로 뾰족한 섬광과 양옆으로 새는 바람 둘
        v = line(v, u, w, 1.9 * f + .2, -6, 6 + 9 * ease(t), f ** .5)
        for s in (-1, 1): v = shard(v, u, w, -2 + 1.5 * t, s * (2.5 + 7 * ease(t)), s * 1.95, 3.6 * f + .1, .9 * f + .2, .82)
        return lay(None, v, STEEL, STEEL_A, 32)
    if kind == 1:     # 활 앞에서 벌어지는 잎 셋
        for i, a in enumerate((-.75, 0, .75)): d = 2 + 8 * ease(t); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2.9 * f ** .6 + .1, 1.7 * f ** .6 + .1, .95 - .12 * abs(i - 1))
        return lay(None, v, LEAF, SOLID, 32, 1 - .4 * t)
    R = 2.5 + 3 * ease(t); v = put(v, (np.abs(np.hypot((u - 2) / .4, w) - R) < .8 * f + .4), .7); v = put(v, (np.abs(np.abs(w) + (u - 5 - 7 * ease(t)) * .9) < 1.1 * f + .25) & (np.abs(w) < 4.2), .92 * f + .1); return lay(None, v, RED, SOLID, 32, 1 - .6 * t)

# ───────────── 덩굴에 돋는 잎과 꽃 (손도트 5x5~7x7)
BITS = {'leaf': [['.....', '.g...', 'd....'], ['..gh.', '.ggh.', 'dgg..', 'd....'], ['...hh', '.gghl', '.gggh', 'dggg.', 'd....']],
        'bud': ['.a.', 'aba', '.g.'], 'open': ['.aa.aa.', 'abbabba', 'abbybba', '.ayyya.', 'abbybba', 'abaaaba', '.a...a.'], 'half': ['.a.a.', 'abyba', '.yyy.', 'abyba', '.a.a.'], 'old': ['.....', 'a.y.a', '.yyy.', '..y..', 'a...a']}
PAL = [dict(a='e06c9c', b='ffb4d0', y='ffd85c', g='4ca448'), dict(a='c8d4dc', b='ffffff', y='ffd85c', g='4ca448'), dict(a='9468c8', b='c8a4f0', y='ffe48c', g='4ca448')]
def stamp(o, rows, pal, cx, cy, fx=False, fy=False):
    h, wd = len(rows), max(map(len, rows))
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in pal: o[cy + (h - 1 - j if fy else j), cx + (wd - 1 - i if fx else i)] = hx(pal[c]) + (242,)
def bits():
    o = np.zeros((32, 96, 4), np.uint8); L = dict(d='2a6a34', g='4ca448', h='88d460', l='c8f49c')
    for k in range(4):                      # 잎: 오른쪽 위·왼쪽 위·오른쪽 아래·왼쪽 아래
        for f in range(3): r = BITS['leaf'][f]; stamp(o, r, L, (k * 3 + f) * 8 + (3 if not k & 1 else 5 - max(map(len, r))), 5 - len(r) if not k & 2 else 3, bool(k & 1), bool(k & 2))
    for c in range(3):
        for f, n in enumerate(('bud', 'half', 'open', 'old')): r = BITS[n]; stamp(o, r, PAL[c], f * 8 + (8 - len(r[0])) // 2, (c + 1) * 8 + (8 - len(r)) // 2)
    Image.fromarray(o).save(A + 'bits.png'); return o

def sheet(name, size, n, fn, rows=ANG):
    o = np.zeros((rows * size, n * size, 4), np.uint8)
    for r in range(rows):
        for f in range(n): o[r * size:(r + 1) * size, f * size:(f + 1) * size] = np.clip(np.round(fn((f + .15) / n, r)), 0, 255).astype(np.uint8)
    o[o[..., 3] == 0] = 0; Image.fromarray(o).save(A + name + '.png'); e = np.concatenate([o[::size, :, 3].ravel(), o[size - 1::size, :, 3].ravel(), o[:, ::size, 3].ravel(), o[:, size - 1::size, 3].ravel()]); print(name, o.shape, '칸 끝에 닿은 점', int((e > 0).sum())); return o
def main(pv=None):
    D = 90 / (ANG - 1); S = [('sniper_hit', 56, 9, lambda t, r: sniper(t, r * D, 56, False)), ('sniper_crit', 72, 10, lambda t, r: sniper(t, r * D, 72, True)), ('warden_hit', 56, 13, lambda t, r: warden(t, r * D)), ('thrower_hit', 56, 11, lambda t, r: thrower(t, r * D))]
    out = [(n, z, k, sheet(n, z, k, f)) for n, z, k, f in S]; rg = sheet('sniper_ring', 24, 5, lambda t, r: ring(t, r * D)); sh = sheet('shot', 32, 5, lambda t, r: shot(r // ANG, t, r % ANG * D), ANG * 3); b = bits(); am = sheet('thrower_aim', 56, 7, lambda t, r: aim(t), 1)
    if pv:
        W = Image.new('RGBA', (740, 72 + 56 * 6 + 32 + 40 + 34), (84, 80, 72, 255)); y = 0
        for n, z, k, o in out:
            for r in (0, 6) if n != 'sniper_crit' else (3,): W.alpha_composite(Image.fromarray(o[r * z:r * z + z]), (0, y)); y += z
        for i in range(3): W.alpha_composite(Image.fromarray(sh[(i * 17 + 4) * 32:(i * 17 + 5) * 32]), (i * 165, y))
        W.alpha_composite(Image.fromarray(am), (0, y + 34)); W.alpha_composite(Image.fromarray(rg[0:24]), (500, y)); W.alpha_composite(Image.fromarray(b), (630, y)); W.resize((W.width * 2, W.height * 2), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
