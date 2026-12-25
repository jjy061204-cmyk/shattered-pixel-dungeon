# 폭풍학파 (12-26 2판, 사용자 요청: 지금 것은 느낌이 없음): 가는 선 대신 구름결로 휘몰아치는 덩어리 바람 — 흙먼지·돌조각이 함께 날리고, 태풍은 솟아오르는 회오리 기둥
from eng import *
def chip(e, x, y, r, a, b=1.): e.poly([(x + r * q * math.cos(a + p), y + r * q * math.sin(a + p)) for p, q in ((0, 1.2), (1.3, .7), (2.7, 1.), (4.2, .75))], b)
def install(fx):
    def crescent(c, R, th, cx, i, b=1., A=1.12, seed=0.):
        """뒤가 찢겨 흩날리는 초승달: 바깥 날은 또렷하고 안쪽은 바람결로 풀림"""
        u, w = c.grid(); r = np.hypot(u - cx, w); a = np.arctan2(w, u - cx); n = nz(a * .9 + seed + i * .31, r / 90 + i * .17); T = th * (.45 + 1.25 * n) * np.cos(np.clip(a / A, -1, 1) * math.pi / 2) ** .55; d = R - r
        c.field(np.where((d > -1.) & (np.abs(a) < A), np.clip(1 - d / np.maximum(T, .5), 0, 1) ** .75, 0) * b)
    @fx('w_bolt', 104, 104, 6, .035, 'wind', .45, dirs=17, k=1.35)
    def _(c, t, i):
        u, w = c.grid(); n1, n2 = nz(w / 62 + .3, u / 190 + i / 6 + .1), nz(w / 26 + .1, u / 150 + i / 3 + .5); d = -20 + np.sqrt(np.maximum(42 ** 2 - w ** 2, 0)) - u; L = 62 * (.35 + .8 * n1) * np.clip(1 - (w / 41) ** 2, 0, 1) ** .35    # 뒤로 찢겨 나가는 결
        c.field(np.where((np.abs(w) < 41) & (d > 0), sm(.38, .70, n1 * .4 + n2 * .6) * np.clip(1.02 - d / np.maximum(L, 1), 0, 1) * .92, 0)); crescent(c, 42, 11, -20, i, 1.08); crescent(c, 34, 5, -25, i + 3, .6, .95, .4)
        def bits(e): [chip(e, -10 - 30 * ((RA(j, 5) + i / 6) % 1), (RA(j, 6) - .5) * 56 + 4 * math.sin(i + j), 1.9 + .8 * RA(j, 7), i * 1.1 + j, .4 + .4 * RA(j, 8)) for j in range(5)]
        return two(c, 'wind', 1.35, bits, 'dust')
    @fx('w_hit', 96, 96, 12, .034, 'wind', .5, k=1.4)
    def _(c, t, i):
        f = 1 - t; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; n = nz(a * 2 + r / 70 - t * 1.4, r / 60 - t * .8); R = 8 + 28 * ease(t); c.field(np.clip(1 - np.abs(r - R) / (15 * f + 1), 0, 1) * sm(.40, .74, n) * f ** .8 * .95)
        for j, (o, R_c) in enumerate(((-.5, 58), (2.3, 50))):               # 엇갈려 베고 지나간 두 줄 (살짝 휨)
            q = clamp(t * 1.6 - j * .16)
            if 0 < q < 1: h = .78 * ease(q / .35); c.at(0, 0, o); c.moon(R_c, 8.5 * (1 - q) ** .7, -.78 + .5 * q, -.78 + 2 * h, 1.05 * (1 - q) ** .35, cx=-R_c + 4, tail=.45, skew=.55); c.at()
        def bits(e): [chip(e, *pol(8 + 36 * ease(t) * (.6 + .5 * RA(j, 2)), j * TAU / 9 + RA(j, 1)), (2.6 - 1. * RA(j, 3)) * f ** .4, t * 9 + j, .85) for j in range(9)]
        return two(c, 'wind', 1.4, bits, 'dust')
    def gust(c, t, i, z):
        c.at(0, 0, 0, z); u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u); L = 118 * ease(t / .55, 1.5); tail = 122 * clamp((t - .34) / .66) ** 1.25                           # 밀려 나가는 바람 벽과 뒤따르는 찢긴 결
        n1, n2, n3 = nz(a * .8 + .15, r / 170 - t * 1.1), nz(a * 2.6 + .4, r / 260 - t * 2.0), nz(a * 5.5, r / 300 - t * 2.6 + .3); A = .80 * (.78 + .36 * n1); side = sm(0, .26, 1 - np.abs(a) / A); rim = L * (.82 + .24 * n1)
        body = side * sm(0, 10, rim - r) * sm(0, 40, r - tail * (.7 + .5 * n2)) * (r > 5); streak = sm(.40, .74, n2 * .55 + n3 * .45); crest = np.exp(-((rim - r - 4) / (5 + 7 * n2)) ** 2) * side * (r > 8)
        k = (1 - .55 * t); c.field(np.clip(body * (.12 + .88 * streak) * k, 0, 1)); (t < .85) and c.field(np.clip(crest * (.55 + .7 * n3) * (1 - t / .85) ** .4, 0, 1))
        def bits(e):
            e.at(0, 0, 0, z)
            for j in range(20): q = clamp(t * 1.25 - .22 * RA(j, 1)); b = (RA(j, 2) - .5) * 1.4; d = 8 + 104 * ease(q, 1.4) * (.6 + .42 * RA(j, 3)); x, y = pol(d, b); (0 < q < 1) and chip(e, x, y - 10 * math.sin(math.pi * q) * RA(j, 4), (2.9 - 1.4 * RA(j, 5)) / z ** .4, q * 14 + j, (.55 + .4 * RA(j, 6)) * (1 - q) ** .2)
        return two(c, 'wind', 1.45, bits, 'dust')
    fx('w_gust', 220, 220, 15, .036, 'wind', .45, ox=82, oy=82, ss=2, dirs=17)(lambda c, t, i: gust(c, t, i, 1.))
    fx('w_gusts', 144, 144, 15, .036, 'wind', .45, ox=54, oy=54, ss=2, dirs=17)(lambda c, t, i: gust(c, t, i, .6))
    def funnel(c, t, H, rad, ax, top, f, spin=1., k=1., thin=0.):
        """옆에서 본 회오리: 높이 h(0~1)마다 반지름 rad(h)와 흔들림 ax(h). 결이 옆으로 빠르게 돌고, 속은 비치고 가장자리가 짙음"""
        u, w = c.grid(); h0 = -w / H; h = np.clip(h0, 0, 1.2); R = rad(h); s_ = (u - ax(h)) / R; ins = np.abs(s_) < 1; th = np.arcsin(np.clip(s_, -1, 1)) / TAU
        n1, n2 = nz(th * 1. + h * .5 - t * 2.6 * spin, h * 2.2 - t * .5), nz(th * 1.4 + h * .9 - t * 4.2 * spin + .4, h * 6.5 - t * .8); tone = n1 * .45 + n2 * .55; edge = nz(h * 4 - t * 2.5, h * 0 + .3) * .34
        body = np.where(ins, .15 - thin + .62 * sm(.40, .76, tone) + .24 * np.abs(s_) ** 5, 0) * sm(0, .30, 1 - np.abs(s_) + .14 - edge * (.4 + h)); cut = sm(0, .16, top - h) * (h0 > -.015) * sm(0, .28, 1.02 - h + .1 * n1)
        c.field(np.clip(body * cut * sm(0, .3, tone + .34 - 1.25 * (1 - f)) * k, 0, 1))
    def band(c, y, H, rad, ax, b, w=2.):                                   # 앞쪽을 가로지르는 바람 띠
        P = [(float(ax(y) + rad(y) * math.cos(q)), float(-H * y + (2 + rad(y) * .17) * math.sin(q))) for q in np.arange(.1, 3.05, .14)]
        for n, (p, q) in enumerate(zip(P, P[1:])): z = math.sin(math.pi * (n + .5) / len(P)); c.line([p, q], w * z + .3, b * z ** .6)
    @fx('w_walk', 96, 112, 20, .036, 'wind', .45, oy=82, k=1.35)
    def _(c, t, i):                                                       # 발밑에서 터져 나가는 먼지 고리, 몸을 감고 오르는 엷은 회오리와 깃털
        f = 1 - clamp((t - .6) / .4); u, w = c.grid(); w2 = (w - 24) / .42; r = np.hypot(u, w2); a = np.arctan2(w2, u) / TAU; n = nz(a * 3 - t * .8, r / 70 - t); R = 14 + 32 * ease(t / .7); c.field(np.clip(1 - np.abs(r - R) / (13 * (1 - t) + 1), 0, 1) * sm(.36, .74, n) * (1 - t) ** .6 * .95)
        rad, ax = (lambda h: 15 + 12 * h ** .8), (lambda h: 4 * np.sin(h * 5 - t * 9) * h); c.at(0, 26); funnel(c, t, 74, rad, ax, 1.1 * ease(t / .4), f, 1., .95, .1)
        for j in range(3): y = (j / 3 + t * 1.1) % 1; (y < ease(t / .4)) and band(c, y, 74, rad, ax, .95 * f * (1 - y) ** .3, 1.9)
        c.at(0, 8); motes(c, t, 8, 26, 44, .95 * f, 31)
    @fx('w_typhoon', 248, 248, 26, .04, 'wind', .35, ss=2, k=1.2)
    def _(c, t, i):                                                       # 바닥을 훑으며 빨려드는 소용돌이 (회오리 기둥 w_tornado의 밑그림)
        f = 1 - clamp((t - .7) / .3); g = ease(t / .25); u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u) / TAU; s_ = a + .62 * np.log(r / 14) + t * 2.6; R = 116 * g
        n1, n2 = nz(s_ * 2, r / 240 + .1), nz(s_ * 5 + .3, r / 200 + .5); body = sm(.36, .72, n1 * .62 + n2 * .38); env = sm(0, 34, R - r) * sm(4, 18, r); c.field(np.clip(body * env * (.50 + .42 * (1 - r / 120)) * f, 0, 1))
        def bits(e):
            for j in range(26): q = (t * 1.5 + RA(j, 3)) % 1; d = 112 * g * (1 - q) ** .8 + 8; b = RA(j, 4) * TAU - 5.2 * q - t * 7; chip(e, *pol(d, b), (3. - 1.3 * RA(j, 5)) * f ** .4, t * 20 + j, (.45 + .45 * RA(j, 6)) * f ** .3)
        return two(c, 'wind', 1.2, bits, 'dust')
    H = 172
    @fx('w_tornado', 184, 212, 26, .04, 'wind', .4, oy=190, ss=2, k=1.5)
    def _(c, t, i):                                                       # 솟아오르는 회오리: 높이마다 굵기와 흔들림이 다르고, 결이 빠르게 돎
        g = ease(t / .26, 1.7); f = 1 - clamp((t - .72) / .28); c.at(0, 84); top = g * 1.04; u, w = c.grid()
        ax = lambda h: 12 * np.sin(h * 4.4 - t * 11) * h ** .8 + 5 * np.sin(h * 9 + t * 7) * h; rad = lambda h: (8 + 13 * h + 48 * h ** 2.1) * (.55 + .45 * g); funnel(c, t, H, rad, ax, top, f)
        for j in range(5): y = (j / 5 + t * .55) % 1; (y < top) and band(c, y, H, rad, ax, .95 * f, 2.2)
        w2 = w / .4; r = np.hypot(u, w2); a = np.arctan2(w2, u) / TAU; n = nz(a * 3 + t * 3 + r / 120, r / 60 - t); c.field(np.clip(1 - np.abs(r - 26 * g) / 22, 0, 1) * sm(.36, .74, n) * f * .8)                      # 밑동의 흙먼지
        def bits(e, front):
            e.at(0, 84)
            for j in range(18):
                y = (RA(j, 1) + t * .6) % 1; b = RA(j, 2) * TAU + t * (15 - 6 * y); (y < top and (math.sin(b) > 0) == front) and chip(e, 12 * math.sin(y * 4.4 - t * 11) * y + (15 + 14 * y + 54 * y ** 2) * math.cos(b), -H * y + (4 + 10 * y) * math.sin(b), 3.2 - 1.5 * RA(j, 3), t * 22 + j, (.5 + .45 * RA(j, 4)) * f ** .3)
        b = like(c); bits(b, False); q = like(c); bits(q, True); return over(over(b.out('dust', .8, True), c.out('wind', 1.5)), q.out('dust', 1, True))
