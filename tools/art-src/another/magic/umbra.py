# 월식 결사 (12-26, 모래시계 결사를 바꿈 — 암흑): 검은 그림자 덩이에 보랏빛 테두리. 그림자 손 · 생명 흡수 · 공포의 속삭임 · 월식
from eng import *
def smoke(c, R, t, b, seed=0., n=2, sy=1., lo=.38, hi=.72, y=0.):
    """일렁이는 그림자 연기"""
    u, w = c.grid(); w = (w - y) / sy; r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; q = nz(a * n + seed + t * .35, r / 80 - t * .9 + seed) * .6 + nz(a * n * 2 + seed * 2 - t * .3, r / 40 - t * 1.4) * .4; c.field(np.clip(1.15 - r / np.maximum(R, .1), 0, 1) ** .6 * sm(lo, hi, q) * b)
def moon(c, x, y, r, k, b):
    """k: 0 보름 ~ 1 그믐 — 이지러진 만큼 왼쪽부터 비움"""
    P = [(x + r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(-math.pi / 2, math.pi / 2, 13)]; Q = [(x + r * (2 * k - 1) * math.cos(v), y + r * math.sin(v)) for v in np.linspace(math.pi / 2, -math.pi / 2, 13)]; c.poly(P + Q, b)
def install(fx):
    def shade(c, k1, draw, k2=1., light=None): return two(c, 'eclipse', k1, draw, 'void', k2)
    @fx('d_hand', 88, 116, 22, .038, 'eclipse', .55, oy=90)
    def _(c, t, i):                                                       # 발밑 그림자에서 솟은 손이 움켜쥠
        g = ease(t / .24, 2.2); f = 1 - clamp((t - .7) / .3); grip = ease(clamp((t - .26) / .16), 2.); c.at(0, 32); smoke(c, 40 * g, t, .8 * f, .1, 2, .42); c.at(0, 32, 0, 1, .42); c.ring(33 * g, 1.2, .8 * f, -t * 4, -t * 4 + 5.2); c.at()
        up = 1 - (1 - g) * 1.; Y = 62 * (1 - up) + 26 * (1 - f ** .6); tw = .05 * math.sin(t * 30) * grip * f                  # 팔이 솟고, 벌린 손이 주먹을 쥠
        T = lambda x, y: (x * math.cos(tw) - y * math.sin(tw), y * math.cos(tw) + x * math.sin(tw) + Y)
        FING = ((-12.5, -12, -.42, 27), (-4.6, -15, -.12, 33), (4.2, -15, .14, 31), (12, -12, .42, 25))
        def finger(j):
            """마디 셋: 벌렸을 땐 곧고, 쥐면 안으로 접힘"""
            x, y, an, L = FING[j]; an *= 1 - .8 * grip; o = [(x, y)]
            for n, k in enumerate((.42, .34, .24)): bend = grip * (.0, 2.2, 2.9)[n]; l = L * k * (1 - .25 * grip * (n > 0)); X, Z = o[-1]; o.append((X + l * math.sin(an) * (1 if n == 0 else 1 - .6 * grip), Z - l * math.cos(an) * math.cos(bend)))
            return o
        thumb = lambda: [(-13, 4), (-23 + 9 * grip, -4 + 2 * grip), (-29 + 24 * grip, -14 + 10 * grip)]
        cut_ = lambda P: [T(*p) for p in P]
        def limb(e, P, W, v): Q = cut_(P); [e.poly([(p[0] - w0, p[1]), (p[0] + w0, p[1]), (q[0] + w1, q[1]), (q[0] - w1, q[1])], v) if abs(q[1] - p[1]) > abs(q[0] - p[0]) * .6 else e.line([p, q], w0 + w1, v) for (p, q), w0, w1 in zip(zip(Q, Q[1:]), W, W[1:])]; [e.disc(p[0], p[1], w * .95, v) for p, w in zip(Q[1:-1], W[1:-1])]
        ARM = [(-9, 34), (-7, 20), (-8, 10), (-15, 2), (-16, -10), (-8, -17), (8, -17), (15.5, -11), (14, 3), (8, 11), (7, 20), (9, 34)]
        def below(e): xx, yy = e.grid(); e.v[yy > 34 + 4 * np.sqrt(np.clip(1 - (xx / 24) ** 2, 0, 1))] = 0                                         # 땅 밑은 안 보임
        def hand(e):
            e.at(0, 32, 0, 1, .4); e.disc(0, 0, 28 * g * f ** .4, .24); e.at()
            if g > .1 and f > .03: h = like(e); h.poly(cut_(ARM), .30); [limb(h, finger(j), (4.7, 4.3, 3.6, .5), .34) for j in range(4)]; limb(h, thumb(), (5., 4.4, 1.4), .42); (grip > .5) and [h.disc(*T(x, -13), 4.4, .5) for x in (-11, -3.6, 3.8, 11)]; below(h); np.maximum(e.v, h.v, out=e.v)
        o = shade(c, 1.15, hand); r = like(c)
        if g > .1 and f > .03:
            rim = lambda P, W: r.line([(p[0] - w, p[1]) for p, w in zip(cut_(P), W)], 1., .95 * f ** .5); r.line(cut_(ARM[:6]), 1., .95 * f ** .5); r.line(cut_(ARM[7:]), .8, .5 * f ** .5); [rim(finger(j), (4.7, 4.3, 3.6, .5)) for j in range(4)]; rim(thumb(), (5., 4.4, 1.4)); r.spark(*T(0, -3), 7 * (1 - .6 * grip), .95 * f, 0, .3); below(r)
        (.28 < t < .55) and (r.at(0, -8), burst(r, (t - .28) / .27, 9, 16, 40, 5, 1.1, 1, 3)); r.at(0, 24); motes(r, t, 8, 28, 46, .9 * f, 7); return over(o, r.out('eclipse'))
    @fx('d_hit', 88, 88, 13, .036, 'eclipse', .6)
    def _(c, t, i):
        f = 1 - t; smoke(c, 40 * ease(t + .2), t, .95 * f ** .5, .3, 3); c.ring(9 + 28 * ease(t), 1.4 * f + .3, .85 * f ** .6); burst(c, t, 9, 8, 40, 6, 1.5, 1, 4)
        def core(e): e.at(); smoke(e, 24 * ease(t + .3) * f ** .4, t + .3, .5 * f ** .3, .6, 3, lo=.4, hi=.6)
        return shade(c, 1.1, core, .9)
    @fx('d_soul', 56, 56, 6, .05, 'eclipse', .8, dirs=17)
    def _(c, t, i):                                                       # 빨려 오는 생기: 붉은 보랏빛 넋 한 줄기
        for j in range(3): c.trail([(13 - 36 * v, (j - 1) * 3 * (1 - v) + 4. * v * math.sin(v * 6 - i * 1.05 + j * 1.6)) for v in np.linspace(0, 1, 14)], 4.4 if j == 1 else 2., .4, .8, .12)
        c.glow(12, 0, 14, .5, 1.); c.disc(13, 0, 5., .75); c.disc(14, -.5, 2.8, 1.1)
    @fx('d_siphon', 48, 48, 12, .04, 'eclipse', .7)
    def _(c, t, i):                                                       # 흡수의 끈 한 토막: 꼬인 그림자가 굽이쳐 흐름
        z = math.sin(math.pi * clamp(t * 1.1 + .06)) ** .7; smoke(c, 16 * z, t, .9 * z, .2, 2); c.disc(0, 0, 4.6 * z, .62 * z); c.disc(0, 0, 2.4 * z, .95 * z); [c.disc(*pol(5 + 7 * t, j * 2.4 + i), 1.3 * z, .9 * z) for j in range(2)]
    @fx('d_absorb', 96, 104, 18, .036, 'eclipse', .7)
    def _(c, t, i):                                                       # 생기가 몸으로 스밈
        f = 1 - clamp((t - .6) / .4)
        for j in range(7): a = j * TAU / 7; q = clamp(t * 1.5 - .07 * j); c.trail([pol(46 * (1 - q) * (1 + .5 * v) + 4, a + q * 3.4 - v * .9) for v in np.linspace(0, 1, 9)], 3., .4, .95 * math.sin(math.pi * clamp(q * .96 + .04)) ** .5, .1)
        c.at(0, 0, 0, 1, 1.22); c.ring(30 * (1 - .25 * t), 1.2, .8 * f * ease(t / .3)); c.at(); c.glow(0, 0, 34, .45 * f * ease(t / .4), 1.); motes(c, 1 - t, 9, 30, 30, .95 * f, 17)
    @fx('d_wail', 248, 248, 20, .042, 'eclipse', .5, ss=2)
    def _(c, t, i):                                                       # 바닥을 훑고 나가는 그림자 물결
        f = 1 - t; u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u) / TAU; L = 118 * ease(t / .75, 1.6); n1, n2 = nz(a * 4 + .2, r / 150 - t * .6), .5 * nz(a * 9 + .5, r / 240 - t * 1.3) + .5 * nz(a * 23 + .1, r / 130 - t * 1.6); rim = L * (.84 + .28 * n1)
        c.field(np.where(r < rim, sm(0, .5, 1 - (rim - r) / (58 * f ** .4 + 6)) * sm(.34, .7, n2), 0) * f ** .5 * 1.05); c.field(np.exp(-((r - rim) / 3.4) ** 2) * (.5 + .6 * n2) * f ** .6 * (r > 8)); [c.ring(rim_, .8, .4 * f ** .7) for rim_ in (L * .62, L * .36)]
        def dark(e): e.field(np.where(r < rim, sm(0, .6, 1 - (rim - r) / (74 * f ** .4 + 6)) * sm(.26, .52, n2) * .5, 0) * f ** .3)
        e = like(c); dark(e); return over(e.out('void', .55, True), c.out('eclipse', 1.15))
    @fx('d_dread', 56, 60, 20, .045, 'eclipse', .75, oy=46)
    def _(c, t, i):                                                       # 겁에 질린 적의 머리 위에 뜨는 두 눈
        g = ease(t / .22); f = 1 - clamp((t - .68) / .32); y = -7 * t; op = clamp(t / .16) * (1 - .92 * clamp(1 - abs(t - .5) * 16)); c.at(0, y); smoke(c, 25 * g, t, .72 * f, .4, 2, .8)
        def body(e): e.at(0, y); smoke(e, 21 * g, t + .2, .42 * f ** .4, .4, 2, .8, .22, .46)
        o = shade(c, 1., body, .85); r = like(c); r.at(0, y)
        for sx in (-1, 1): r.poly([(sx * 3, 2), (sx * 14, -5 * op), (sx * 12.5, 2.6 * op), (sx * 6, 5 * op)], .95 * f ** .4); r.disc(sx * 8.4, .2, 1.8 * op, 1.1 * f ** .4)
        return over(o, r.out('eclipse'))
    @fx('d_eclipse', 248, 248, 30, .042, 'eclipse', .55, ss=2)
    def _(c, t, i):                                                       # 달이 해를 삼키고, 둘레의 빛이 어둠으로 터져 나감
        s_ = ease(clamp(t / .36), 1.7); q = clamp((t - .40) / .60); f = 1 - clamp((t - .72) / .28); u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u) / TAU; R0 = 30.
        n1, n2 = nz(a * 3 + .2 + t * .2, r / 130 - t * .7), .5 * nz(a * 8 + .6, r / 260 - t * 1.5) + .5 * nz(a * 21 + .1, r / 150 - t * 1.8)
        if t < .42: c.disc(0, 0, R0 * ease(t / .1), .62); c.disc(0, 0, (R0 - 4) * ease(t / .1), .86); c.glow(0, 0, 64, .6 * ease(t / .15), 1.)     # 이지러지는 달
        cor = (.45 + .55 * s_) * (1 if t > .3 else 0) * f; c.field(np.where(r > R0 - 2, np.clip(1 - (r - R0) / (14 + 44 * sm(.42, .8, n2) * (.6 + .7 * min(1, q * 3))), 0, 1) ** 1.2 * (.6 + .5 * n1), 0) * cor); (t > .3) and c.ring(R0 + 1, 2., 1.05 * f)
        if q > 0:
            L = 116 * ease(q / .55, 2.); rim = L * (.82 + .3 * n1); c.field(np.where((r < rim) & (r > R0), sm(0, .5, 1 - (rim - r) / 52) * sm(.36, .72, n2), 0) * (1 - q) ** .6); c.field(np.exp(-((r - rim) / 3.6) ** 2) * (.5 + .6 * n2) * (1 - q) ** .7 * (r > R0)); [glyph(c, j * 3 + 1, *pol(max(R0 + 8, L * .82), j * TAU / 14 - t), 3.6, j * TAU / 14 - t + 1.57, .8 * (1 - q) ** .8, 1.) for j in range(14)]
        def dark(e):
            x = -70 * (1 - s_); (t < .40) and e.poly([(x + (R0 + .5) * math.cos(v), (R0 + .5) * math.sin(v)) for v in np.linspace(0, TAU, 40)], .2); (t >= .40) and e.disc(0, 0, R0 * (1 + .04 * math.sin(t * 40)) * f ** .5, .22)
            if t < .40: xx, yy = e.grid(); e.v[(np.hypot(xx, yy) > R0 + 1)] = 0                                                                  # 달 위를 지나는 부분만 보임
            if q > 0: L = 116 * ease(q / .55, 2.); e.field(np.where(r < L * (.8 + .3 * n1), .16 + .2 * sm(.3, .6, n2), 0) * f)
        e = like(c); dark(e); base = c.out('eclipse', 1.1)
        if t < .40: return over(base, e.out('void', 1., True))
        d = like(c); L = 116 * ease(q / .55, 2.); d.field(np.where(r < L * (.8 + .3 * n1), .16 + .22 * sm(.3, .6, n2), 0) * f ** .5); m = like(c); m.disc(0, 0, R0 * f ** .5, .22); return over(over(d.out('void', .62, True), base), m.out('void', 1., True))
