# 보스를 처치하면 열리는 3·4티어 마법의 이펙트 (12-26, 학파마다 넷). 방식은 spells.py와 같음 — 결은 nz로, 덩어리는 solid로
from eng import *
from gale import funnel, band, chip
from umbra import smoke, moon as phase_moon
from astral import gem, haze
from frost import ferns
from circles import ngon, drawn
def polar(c): u, w = c.grid(); return u, w, np.hypot(u, w) + 1e-3, np.arctan2(w, u) / TAU
def install(fx, blast, sword, hilt):
    # ── 화염: 발화 · 불꽃 망토 · 작열 지대 · 불사조
    @fx('f_core', 144, 144, 19, .036, 'fire', .7, ss=3)
    def _(c, t, i):                                                       # 불길이 한 점으로 빨려들었다가 터짐
        if t < .26:
            q = t / .26; [c.trail([pol(62 * (1 - q * .86) * (1 + .4 * v), j * TAU / 11 + q * 2.6 - v * .7) for v in np.linspace(0, 1, 8)], 3.4, .4, .5 + .5 * q, .1) for j in range(11)]; c.ring(58 * (1 - q * .8), 1.2, .8); [glyph(c, j * 3, *pol(48 * (1 - q * .7), j * TAU / 8 - q), 3.2, j * TAU / 8 + 1.57 - q, .8, 1.) for j in range(8)]; c.glow(0, 0, 34, .8 * q, 1.); c.disc(0, 0, 4 + 9 * q, 1); return
        q = (t - .26) / .74; f = 1 - q; blast(c, q, 60, 37, 7); [c.poly([pol(68 * ease(q / .35) * (1 if j % 2 == 0 else .72), j * TAU / 8 + .2), pol(6 * f, j * TAU / 8 + 1.7), pol(6 * f, j * TAU / 8 - 1.3)], .95 * f ** .6) for j in range(8)]; burst(c, q, 20, 14, 70, 4, 1.3, 1, 26, kind='spark'); motes(c, q, 12, 40, 30, .95 * f ** .3, 9, 1.2)
    @fx('f_cloak', 80, 96, 10, .07, 'fire', .55, oy=64, k=.95, z=.86)
    def _(c, t, i):                                                       # 몸 둘레를 감싸고 타오르는 불길 (이어짐)
        c.at(0, 34); c.glow(0, 0, 30, .5, 1., .5); P = [(-24, 0, 34, 6.4), (24, 0, 34, 6.4), (-17, 5, 26, 6), (17, 5, 26, 6), (-6, 8, 18, 5.4), (7, 8, 18, 5.4), (-27, -9, 22, 4.6), (27, -9, 22, 4.6)]
        for j, (x, y, h, w) in enumerate(P): flame(c, x, y, h * (1 + .24 * math.sin(t * TAU * (1 + j % 2) + j * 2.1)), w, 4.4 * math.sin(t * TAU + j * 1.7) - x * .12, .92)
        for j in range(5): q = (t + RA(j, 3)) % 1; c.spark((RA(j, 4) - .5) * 60, 4 - 66 * q, 3.4 * math.sin(math.pi * q), .95)
    @fx('f_inferno', 296, 296, 22, .042, 'fire', .55, ss=2)
    def _(c, t, i):                                                       # 발밑에서 밀려 나가는 불의 파도
        u, w, r, a = polar(c); L = 146 * ease(t / .62, 1.5); f = 1 - clamp((t - .5) / .5); n1, n2, n3 = nz(a * 5 + .2, r / 150 - t * 1.1), nz(a * 11 + .5, r / 120 - t * 2.), nz(u / 70 + .3, w / 70 - t * .8); rim = L * (.80 + .30 * n1)
        wave = sm(0, .42, 1 - (rim - r) / (46 + 26 * n1)) * (r < rim) * (.42 + .85 * n2); c.field(np.clip(wave, 0, 1) * (1 - .45 * t) * f ** .4); c.field(np.where(r < rim - 20, sm(.52, .80, n3 * .6 + n2 * .4) * .8, 0) * f); c.field(np.exp(-((r - rim) / 3.4) ** 2) * (.6 + .6 * n2) * f ** .6 * (r > 8))
        burst(c, t, 26, 20, 146, 5, 1.6, f ** .3, 31); motes(c, t, 26, 120, 46, .95 * f ** .4, 5, 1.4)
    @fx('f_phoenix', 144, 144, 8, .05, 'fire', .6, dirs=17, ss=3)
    def _(c, t, i):                                                       # 날개를 치며 나는 불새 (머리가 오른쪽)
        sp = .74 + .30 * math.sin(t * TAU); fold = 10 * math.cos(t * TAU); c.glow(0, 0, 48, .42, 1.1)
        for v_, W, b in ((1., 4.6, .45), (.62, 2.6, .78)):                    # 깃: 날개뼈에서 뒤로 흘러내림
            for sg in (1, -1):
                for j in range(11): q = (j + .5) / 11; bx, by = 14 - 20 * q * q - fold * .3 * q, sg * (6 + 54 * q * sp); L = (30 + 20 * math.sin(math.pi * q ** .8)) * v_; c.trail([(bx - L * s, by - sg * (6 + 10 * (1 - sp)) * s * s + 2.4 * math.sin(s * 5 + i * .8 + j)) for s in np.linspace(0, 1, 7)], W * (1 - .35 * q), .4, b, b * .22)
        for sg in (1, -1): c.trail([(16 - 20 * q * q - fold * .3 * q, sg * (4 + 56 * q * sp)) for q in np.linspace(0, 1, 9)], 5.4, 1.4, 1, .85)
        for j in range(5):                                                   # 꼬리: 갈라져 흩날리는 불길 다섯 가닥
            k = j - 2; L = 58 - 8 * abs(k); c.trail([(-10 - L * s, k * (3 + 9 * s) + (2 + 5 * s) * math.sin(s * 5 - t * TAU + j * 1.1)) for s in np.linspace(0, 1, 13)], 5.4 - .9 * abs(k), .5, .98 - .12 * abs(k), .22)
        c.poly([(40, 0), (30, 5.6), (14, 8), (-8, 6.6), (-16, 0), (-8, -6.6), (14, -8), (30, -5.6)], .82); c.poly([(34, 0), (24, 3.6), (4, 4.4), (-8, 0), (4, -4.4), (24, -3.6)], 1.02); c.poly([(52, 0), (39, 3.), (39, -3.)], .7); [c.trail([(30 - 9 * s, sg * (5 + 7 * s)) for s in (0, .5, 1)], 2., .4, .95, .5) for sg in (1, -1)]
    # ── 빙결: 고드름 · 서리 갑옷 · 빙하 · 절대 영도
    @fx('i_fall', 48, 136, 3, .05, 'ice', .2, oy=126)
    def _(c, t, i):
        c.at(0, 58); [c.trail([((j - 1) * 5 + 1.2 * math.sin(v * 6 + i + j), -46 - 74 * v) for v in np.linspace(0, 1, 7)], 3.2, .4, .6, .1) for j in range(3)]
        def body(e): e.at(0, 58); crystal(e, 0, -56, math.pi / 2, 56, 9, .98); crystal(e, -7, -56, math.pi / 2 + .05, 32, 5.6, .86); crystal(e, 7.5, -56, math.pi / 2 - .05, 26, 5.4, .8)
        return two(c, 'ice', 1.2, body, 'frost')
    @fx('i_guard', 80, 88, 18, .04, 'ice', .35, z=.70)
    def _(c, t, i):                                                       # 발밑에서 얼어 올라 몸을 감싸는 각진 얼음 갑옷
        g = ease(t / .4, 1.5); f = 1 - clamp((t - .62) / .38); c.at(0, 42, 0, 1, .4); c.ring(38 * g, 1.3, .85 * f); [crystal(c, *pol(30, j * TAU / 7 + .3), -1.57 + .5 * math.cos(j * TAU / 7 + .3), 15 * clamp(t * 6 - j * .2) * f ** .4, 4.4, .95 * f ** .3) for j in range(7)]; c.at()
        V = [(0, -48), (17, -38), (28, -20), (29, 8), (21, 32), (0, 43), (-21, 32), (-29, 8), (-28, -20), (-17, -38)]; I = [(0, -34), (13, -21), (15, 6), (0, 26), (-15, 6), (-13, -21)]; lvl = 48 - 100 * g; u, w = c.grid(); e = like(c)
        for j, (k, b) in enumerate((((0, 1), .55), ((1, 2), .46), ((2, 3), .30), ((3, 4), .20), ((4, 5), .26), ((5, 6), .36), ((6, 7), .44), ((7, 8), .62), ((8, 9), .78), ((9, 0), .70))): a, z = V[k[0]], V[k[1]]; n = lambda p: min(I, key=lambda q: math.hypot(q[0] - p[0] * .5, q[1] - p[1] * .6)); e.poly([a, z, n(z), n(a)], b * .62 * f)
        for p in V: q = min(I, key=lambda q: math.hypot(q[0] - p[0] * .5, q[1] - p[1] * .6)); e.line([p, q], .6, .62 * f)
        e.line(V + V[:1], 1.3, .98 * f ** .6, False); e.line(I + I[:1], .7, .66 * f); e.v = np.where(w > lvl, e.v, 0) if hasattr(e, 'v') else e.v
        k = (t - .4) / .22; e.field(np.where((np.abs(u * .5 + w - (52 - 110 * k)) < 5) & (np.hypot(u / 29, (w + 2) / 45) < 1), .95, 0) * (0 < k < 1)); return over(c.out('ice', 1.2), e.out('ice', 1.1))
    @fx('i_orb', 36, 36, 6, .08, 'ice', .3)
    def _(c, t, i): return two(c, 'ice', 1., lambda e: (e.poly([(0, -13), (6, -1), (0, 12), (-6, -1)], .50), e.poly([(0, -13), (0, 12), (-6, -1)], .82), e.line([(0, -13), (-6, -1), (0, 12)], .6, 1.02), (i in (2, 3)) and e.spark(-2, -4, 6 if i == 2 else 3, 1.05)), 'frost')
    @fx('i_tusk', 88, 120, 20, .042, 'ice', .12, oy=100)
    def _(c, t, i):                                                       # 빙하: 크게 솟는 얼음 봉우리
        f = 1 - clamp((t - .7) / .16); c.at(0, 42, 0, 1, .42); c.ring(26 + 14 * ease(t / .3), 1.6, .85 * (1 - clamp(t / .35))); c.glow(0, 0, 36, .5 * f, 1.); c.at(0, 40)
        if t < .36: burst(c, t / .36, 9, 8, 42, 5, 1.7, 1, 5)
        if t > .66: c.at(0, 14); burst(c, (t - .66) / .34, 18, 6, 44, 6.4, 2.4, 1, 9); motes(c, (t - .66) / .34, 8, 26, 18, .9, 2)
        def body(e):
            e.at(0, 40)
            for j, (x, h, w, a) in enumerate(((-13, 50, 8.4, -.24), (14, 46, 8.4, .26), (-24, 27, 6, -.55), (25, 24, 6, .6), (0, 74, 11.5, .03), (-7, 34, 6.4, -.1), (9, 30, 6.4, .14))): z = ease(clamp(t * 1.2 - .035 * j) / .2, 2.6); (f > 0) and crystal(e, x, 2, -math.pi / 2 + a, h * z, w * (1 if f > .5 else .6), .96 * (1 if f > .4 else .7))
        return two(c, 'ice', 1., body, 'frost')
    BF = ferns(142, 23)
    @fx('i_zero', 296, 296, 24, .042, 'ice', .22, ss=2)
    def _(c, t, i):                                                       # 빛이 모였다가 모든 것이 얼어붙음
        u, w, r, a = polar(c)
        if t < .22:
            q = t / .22; [c.trail([pol(140 * (1 - q * .9) * (1 + .22 * v), j * TAU / 20 + .5 * v) for v in np.linspace(0, 1, 6)], 2.4, .4, .3 + .7 * q, .05) for j in range(20)]; c.ring(140 * (1 - q * .88), 1.2, .7 * q + .2); c.glow(0, 0, 50, .8 * q, 1.); c.spark(0, 0, 10 + 24 * q, 1); return
        q = (t - .22) / .78; f = 1 - clamp((q - .55) / .45); L = 146 * ease(q / .24, 2.4); tex = nz(u / 80 + .2, w / 80 + .5) * .55 + nz(u / 28 + .4, w / 28 + .1) * .45; c.field(np.where(r < L, .12 + .42 * sm(.40, .74, tex), 0) * f * sm(0, 20, 146 - r)); (q < .3) and c.field(np.clip(1 - np.abs(r - L) / 9, 0, 1) * (1 - q / .3) ** .5)
        [c.line([p, z], .7 * k + .4, .72 * f ** .7) for p, z, d, k in BF if d < L]
        for j in range(16): b = j * TAU / 16 + .1; R = L * (.74 + .24 * RA(j, 3)); crystal(c, *pol(R * .62, b), b, R * .36 * f ** .4, 5.2, .95 * f ** .4)
        c.spark(0, 0, 60 * (1 - q) ** 1.4, 1, 0, .1); burst(c, q, 30, 24, 146, 5, 1.5, f ** .3, 41, kind='spark')
    # ── 뇌전: 벼락 표식 · 과전류 · 뇌창 · 뇌운
    @fx('s_brand', 64, 48, 10, .07, 'storm', .8)
    def _(c, t, i):                                                       # 머리 위에 떠 있는 번개 문양
        k = .85 + .15 * math.sin(t * TAU * 2); c.at(0, 0, 0, 1, .46); c.ring(25, 1.3, .9 * k, t * TAU / 5, t * TAU / 5 + TAU); c.ring(17, .9, .6); [c.line([pol(18, t * TAU / 6 + j * TAU / 6), pol(24, t * TAU / 6 + j * TAU / 6)], 1.2, .85) for j in range(6)]; c.at(0, -2); c.poly([(3, -11), (-6, 1), (0, 1), (-3, 11), (7, -2), (1, -2)], 1 if i % 4 else .75); (i % 3 == 0) and c.line(bolt((-4 + RA(i) * 8, 6), (-8 + RA(i, 2) * 16, 22), i, .3, 3), .9, .9)
    @fx('s_surge', 80, 104, 18, .038, 'storm', .85, oy=61, z=.72)
    def _(c, t, i):                                                       # 발밑에서 몸을 타고 오르는 전류
        g = ease(t / .3); f = 1 - clamp((t - .66) / .34); c.at(0, 32, 0, 1, .4); c.ring(38 * g, 1.6, .9 * f); c.ring(26 * g, .9, .6 * f, t * 5, t * 5 + 5); [c.line([pol(27 * g, j * TAU / 9 + t * 2), pol(37 * g, j * TAU / 9 + t * 2)], 1.2, .8 * f) for j in range(9)]; c.at()
        for j in range(5): b = j * TAU / 5 + (i // 2) * 1.3; x = 28 * math.cos(b); zap(c, (x, 30 + 8 * math.sin(b)), (x * .55 + 8 * (RA(j, i) - .5), 30 - 92 * g * (.6 + .4 * RA(j, i // 2 + 3))), i * 7 + j, 1.1 * f + .2, .95 * f ** .5, .16, 1)
        motes(c, t, 12, 34, 80, f ** .5, 22, 1.1); (t < .3) and c.glow(0, 0, 44, .6 * (1 - t / .3), 1.)
    @fx('s_spear', 144, 144, 5, .04, 'storm', .85, dirs=17, ss=3)
    def _(c, t, i):                                                       # 번개를 벼려 만든 창
        c.glow(20, 0, 40, .5, 1.1); c.poly([(66, 0), (44, 6.6), (30, 3.4), (30, -3.4), (44, -6.6)], .72); c.poly([(64, 0), (44, 3.4), (34, 0), (44, -3.4)], 1.05); [c.poly([(36, sg * 4), (24, sg * 12), (26, sg * 3)], .9) for sg in (1, -1)]; c.line([(34, 0), (-52, 0)], 3.2, .55); c.line([(40, 0), (-46, 0)], 1.3, 1.05)
        for j in range(3): P = [(34 - 92 * v, (5.5 - 1.5 * abs(j - 1)) * math.sin(v * 13 + j * 2.1 - i * 1.26) + 3 * (RA(int(v * 20), i * 5 + j) - .5)) for v in np.linspace(0, 1, 15)]; c.line(P, 1.5, .42); c.line(P, .6, .95)
        for j in range(3): x = 20 - 30 * j; c.line(bolt((x, 0), (x - 12, (18 + 8 * RA(j, i)) * (1 if (j + i) % 2 else -1)), i * 9 + j, .26, 3), .9, .85)
    @fx('s_cloud', 200, 128, 14, .08, 'storm', .8, ss=3)
    def _(c, t, i):                                                       # 자리 위에 낮게 깔린 먹구름, 속에서 번쩍임
        BL = [(-62, 8, 24), (-38, -6, 30), (-8, -14, 34), (26, -8, 32), (56, 4, 26), (-20, 12, 30), (18, 14, 30), (44, 14, 22), (-52, 16, 20)]
        def cloud(e):
            u, w = e.grid(); v = np.zeros_like(u)
            for j, (x, y, r) in enumerate(BL): x += 3 * math.sin(t * TAU + j * 1.9); d = np.hypot((u - x) / 1.15, (w - y) / .82) / r; n = nz(u / 90 + .1 * j + t, w / 60 + .3); v = np.maximum(v, np.where(d < .86 + .24 * n, .34 + .36 * np.clip(-(w - y) / r, -1, 1) - .10 * np.clip((u - x) / r, -1, 1) + .26 * (n - .5), 0))
            e.field(np.clip(v, 0, .86))
        fl = (i in (2, 3, 8)); b = like(c); cloud(b); o = b.out('cloud', .74, True); x0 = (-30, 24, 0)[(i // 3) % 3]
        if fl: c.glow(x0, 0, 46, .9, 1.); zap(c, (x0 - 18, -6), (x0 + 22, 10), i, 1., 1, .24, 2)
        [c.trail([(x + 2, 26 + 14 * ((t * 2 + RA(j, 3)) % 1) - 7 * v) for v in (0, .5, 1)], 1., .3, .5, .1) for j, x in enumerate((-46, -22, 6, 30, 52))]; return over(o, c.out('storm'))
    # ── 대지: 돌가시 · 모래 늪 · 산사태
    def horn(e, x, y, a, L, w, b):
        """한쪽만 빛을 받는 거친 돌뿔"""
        p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); (L > 2) and (e.poly([T(L, 0), T(L * .55, w * .62), T(0, w), T(0, 0)], .30 * b), e.poly([T(L, 0), T(L * .5, -w * .7), T(0, -w), T(0, 0)], .74 * b), e.line([T(L * .5, -w * .7), T(L * .42, w * .1), T(L * .3, w * .5)], .5, .16 * b), e.line([T(0, -w), T(L * .5, -w * .7), T(L, 0)], .5, .96 * b))
    for n_, S in zip('ab', (((0, 36, 8, .08), (-10, 23, 6, -.36), (11, 21, 6, .42), (-3, 15, 5, -.12)), ((-5, 31, 7, -.18), (8, 27, 7, .22), (-15, 13, 4.6, -.6), (3, 14, 5, .06)))):
        def spike(c, t, i, S=S):
            f = 1 - clamp((t - .68) / .2); c.at(0, 2, 0, 1, .42); c.ring(14 + 14 * ease(t / .35), 1.6, .8 * (1 - clamp(t / .4))); c.glow(0, 0, 24, .5 * f, 1.)
            def body(e):
                e.at(0, 2); [horn(e, x * .85, 1, -math.pi / 2 + a, h * 1.08 * ease(clamp(t * 1.3 - .05 * j) / .18, 2.8) * (1 if f > .5 else f * 2), w, 1) for j, (x, h, w, a) in enumerate(S)]
                q = t / .5 if t < .5 else (t - .62) / .38 if t > .62 else 0
                if q > 0: [stone(e, *(lambda z, b: (b * 24 * z, -(20 if t < .5 else 4) * math.sin(math.pi * min(1, z * 1.05)) - 4))(clamp(q), (RA(j, 5 + (t > .6)) - .5) * 2), 3.2 * (1 - .4 * q), q * 6 + j, .95, 5, j) for j in range(6)]
            return two(c, 'earth', 1.2, body, 'rock')
        fx('e_spike_' + n_, 64, 72, 18, .042, 'earth', .15, oy=54)(spike)
    @fx('e_sand', 184, 184, 20, .08, 'sand', 0., ss=2)
    def _(c, t, i):                                                       # 천천히 휘돌며 가라앉는 모래 (이어짐)
        u, w, r, a = polar(c); s_ = a - .22 * np.log(r / 12); n1, n2 = nz(s_ * 3 + t, r / 256 + .2), nz(s_ * 7 + t * 2 + .4, r / 190 + .5); ed = 82 + 9 * nz(a * 4 + .3, r * 0 + .6); body = sm(0, 16, ed - r); g_ = nz(u / 11, w / 11); v = body * (.22 + .46 * sm(.3, .75, n1 * .6 + n2 * .4) + .16 * (g_ - .5) - .30 * np.exp(-(r / 17) ** 2)); e = like(c); e.field(np.clip(v, 0, .84)); o = e.out('sand', .80, True)
        d = like(c); d.field(np.where(r < ed, np.exp(-(r / 13) ** 2) * .3, 0)); return over(o, d.out('rock', .7, True))
    @fx('e_slide', 240, 240, 13, .055, 'earth', .2, ox=78, oy=78, ss=2, dirs=17)
    def _(c, t, i):                                                       # 부채꼴로 굴러 내리는 바위와 흙먼지
        u, w, r, a_ = polar(c); a = a_ * TAU; L = 158 * ease(t / .7, 1.35); tail = 150 * clamp((t - .4) / .6) ** 1.3; n1, n2 = nz(a * .7 + .2, r / 120 - t * .9), nz(a * 2 + .5, r / 60 - t * 1.6); rim = L * (.80 + .28 * n1); v = sm(0, .3, 1 - np.abs(a) / (.62 * (.8 + .4 * n1))) * sm(0, 14, rim - r) * sm(0, 40, r - tail * .9) * (r > 6) * (.16 + .74 * sm(.32, .72, n2)); d = like(c); d.field(np.clip(v, 0, .8) * (1 - .3 * t)); o = d.out('dust', .74, True)
        e = like(c)
        for j in range(17): b = (RA(j, 2) - .5) * 1.06; q = clamp(t * 1.24 - .34 * RA(j, 1)); R = 10 + 142 * ease(q, 1.25) * (.66 + .36 * RA(j, 3)); x, y = pol(R, b); (0 < q < 1) and stone(e, x, y - 13 * abs(math.sin(q * 9 + j)) * (1 - q), (10.5 - 5.5 * RA(j, 4)) * (1 - q) ** .12, q * 13 + j, (1 - q) ** .08, 8, j)
        return over(o, e.out('rock', 1, True))
    # ── 강철: 쇠사슬 · 칼날 부채 · 거검 · 검의 폭풍
    @fx('t_chain', 36, 36, 11, .045, 'steel', .3, dirs=17)
    def _(c, t, i):                                                       # 사슬 두 고리 (여섯 도트마다 이어 붙임)
        f = 1 - clamp((t - .66) / .34); sh = 1.6 * math.sin(t * 22) * (1 - t)
        def link(e): e.line([(-7.5, -3.4 + sh), (-1.5, -3.4 + sh), (.6, 0 + sh), (-1.5, 3.4 + sh), (-7.5, 3.4 + sh), (-9.4, 0 + sh)], 1.1, .8 * f, True); e.line([(-1, sh), (7.5, sh)], 2., .56 * f); e.line([(-1, sh - .8), (7.5, sh - .8)], .6, .98 * f)
        (t < .4) and c.spark(0, 0, 9 * (1 - t / .4), .95); return two(c, 'steel', 1.2, link, 'iron')
    def greatblade(e, y, b=1.):                                           # 끝이 아래(0,y)인 큰 검
        L, W = 138, 13.; e.poly([(0, y), (W, y - 24), (W, y - L), (0, y - L)], .34 * b); e.poly([(0, y), (-W, y - 24), (-W, y - L), (0, y - L)], .72 * b); e.line([(0, y - 6), (0, y - L)], 1.4, .16 * b); e.line([(-W, y - 24), (-W, y - L)], .8, .98 * b); [glyph(e, k * 3 + 1, 0, y - 44 - 19 * k, 4.4, 0, .97 * b, 1.) for k in range(5)]
    @fx('t_great', 104, 240, 4, .045, 'steel', .35, k=1.4, oy=230, ss=3)
    def _(c, t, i):
        c.at(0, 110); [c.trail([(x, -150 - 60 * v) for v in (0, .5, 1)], 3.4, .5, .55, .1) for x in (-14, -5, 5, 14)]; c.glow(0, -60, 60, .35, 1.)
        a = like(c); a.at(0, 110); greatblade(a, 0); h = like(c); h.at(0, 110); h.poly([(-25, -138), (25, -138), (21, -146), (-21, -146)], .74); h.poly([(-25, -138), (-31, -130), (-21, -141)], .9); h.poly([(25, -138), (31, -130), (21, -141)], .5); h.line([(0, -146), (0, -172)], 4.4, .42); h.disc(0, -176, 5.4, .84); h.disc(0, -142, 3.6, 1.); return over(over(c.out('steel', 1.4), a.out('iron', 1, True)), h.out('hilt', 1, True))
    @fx('t_crater', 152, 136, 18, .038, 'steel', .6, k=1.3, ss=3)
    def _(c, t, i):                                                       # 거검이 박힌 자리의 충격
        f = 1 - t; c.at(0, 0, 0, 1, .74); c.ring(14 + 58 * ease(t, 2.4), 3. * f + .4, .95 * f ** .6); c.ring(8 + 42 * ease(t, 2.4), 1.2, .6 * f); u, w, r, a = polar(c); n = nz(a * 5 + .1, r / 70 - t * .9); c.field(np.clip(1 - np.abs(r - (16 + 50 * ease(t))) / (20 * f + 1), 0, 1) * sm(.34, .72, n) * f ** .8 * .85); g = ease(t / .25)
        for j in range(9): b = j * TAU / 9 + .3 * RA(j); P = bolt(pol(6, b), pol(64 * (.7 + .3 * RA(j, 1)), b), j + 20, .16, 4); n_ = max(2, int(len(P) * g)); c.trail(P[:n_], 3.8 * f ** .5, .6, .95 * f ** .5, .6 * f ** .5)
        c.at(0, 0); (t < .3) and c.spark(0, 0, 60 * (1 - t / .3) + 6, 1, 0, .12)
        def bits(e): [stone(e, *(lambda d, b: (d * math.cos(b), d * math.sin(b) * .7 - 34 * math.sin(math.pi * min(1, t * 1.15)) * (.5 + .6 * RA(j, 2))))(12 + 54 * ease(t) * (.6 + .45 * RA(j, 1)), j * TAU / 12 + RA(j)), (5.4 - 2.4 * RA(j, 3)) * f ** .2, t * 8 + j, f ** .1, 6, j) for j in range(12)]
        return two(c, 'steel', 1.3, bits, 'rock')
    @fx('t_storm', 200, 160, 12, .034, 'steel', .5, k=1.25, ss=3)
    def _(c, t, i):                                                       # 둘레 두 타일을 휩쓰는 칼바람 고리
        f = 1 - t; c.at(0, 0, 0, 1, .74)
        for R, wd, n, b in ((88, 13, 4, 1.), (60, 8, 3, .72), (74, 3, 5, .6)): [c.moon(R, wd * f ** .6, j * TAU / n + t * 5.2, j * TAU / n + t * 5.2 + 1.35 * ease(t / .3), b * f ** .45) for j in range(n)]
        for j in range(12): b = j * TAU / 12 + t * 6; c.spark(*pol(84 + 8 * RA(j, 2), b), 6 * f, .95 * f ** .4, b)
    # ── 폭풍: 상승 기류 · 바람 장막 · 천 갈래 칼바람 · 폭풍의 눈
    @fx('w_lift', 88, 168, 22, .04, 'wind', .4, oy=146, ss=3, k=1.4)
    def _(c, t, i):                                                       # 발밑에서 솟구쳐 적을 띄우는 기둥
        g = ease(t / .22, 1.7); f = 1 - clamp((t - .66) / .34); c.at(0, 62); ax = lambda h: 5 * np.sin(h * 5 - t * 11) * h; rad = lambda h: (17 + 6 * h + 9 * h ** 2) * (.6 + .4 * g); funnel(c, t, 128, rad, ax, 1.06 * g, f, 1.2)
        for j in range(4): y = (j / 4 + t * 1.6) % 1; (y < g) and band(c, y, 128, rad, ax, .95 * f * (1 - y) ** .3, 2.1)
        u, w = c.grid(); w2 = w / .4; r = np.hypot(u, w2); a = np.arctan2(w2, u) / TAU; c.field(np.clip(1 - np.abs(r - (18 + 26 * ease(t / .5))) / (15 * (1 - t) + 1), 0, 1) * sm(.34, .7, nz(a * 3 - t, r / 60 - t)) * (1 - t) ** .5)
        def bits(e): e.at(0, 62); [(lambda y, b: chip(e, 22 * math.cos(b), -128 * y + 6 * math.sin(b), 2.8 - 1.2 * RA(j, 3), t * 20 + j, .85 * f ** .3))((RA(j, 1) + t * 1.4) % 1, RA(j, 2) * TAU + t * 13) for j in range(12)]
        return two(c, 'wind', 1.4, bits, 'dust')
    @fx('w_ward', 72, 84, 12, .06, 'wind', .35, oy=43, k=1.05, z=.70)
    def _(c, t, i):                                                       # 몸을 감도는 엷은 바람 막 (이어짐)
        c.at(0, 22); u, w = c.grid(); H = 70; h = np.clip(-w / H, 0, 1); R = 13 + 17 * np.sin(h * math.pi) ** .7; s_ = u / R; ins = (np.abs(s_) < 1) & (-w / H > -.02) & (-w / H < 1.02); th = np.arcsin(np.clip(s_, -1, 1)) / TAU; n = nz(th + h * .5 - t, h * 2.4) * .5 + nz(th * 2 + h - t * 2 + .3, h * 5) * .5; c.field(np.where(ins, (.66 * sm(.50, .80, n) + .16 * np.abs(s_) ** 6) * sm(0, .22, 1 - np.abs(2 * h - 1)) , 0))
        for j in range(2): y = (j / 2 + t) % 1; band(c, y, H, lambda v: 13 + 17 * np.sin(v * math.pi) ** .7, lambda v: 0. * v, .8 * math.sin(math.pi * y), 1.6)
    @fx('w_cut', 144, 144, 10, .03, 'wind', .55, dirs=17, ss=3, k=1.3)
    def _(c, t, i):                                                       # 곧게 가르고 지나가는 칼바람 한 줄
        x1 = -62 + 128 * ease(t / .45, 1.5); x0 = -62 + 120 * clamp((t - .3) / .7) ** 1.2; f = 1 - clamp((t - .4) / .6); u, w = c.grid(); q = np.clip((u - x0) / max(1, x1 - x0), 0, 1); W = 9 * np.sin(math.pi * np.clip(q, 0, 1) ** 1.6) * f ** .7 + .01; n = nz(u / 120 - t * 1.4, w / 22 + .3); ins = (u > x0) & (u < x1); c.field(np.where(ins, np.clip(1 - np.abs(w) / W, 0, 1) ** .7 * (.5 + .6 * n), 0)); c.field(np.where(ins & (np.abs(w) < W * 2.6), sm(.55, .8, n) * .5 * f, 0)); c.trail([(x1 - (x1 - x0) * v, 0) for v in (0, .5, 1)], 2.4 * f + .3, .4, 1.05 * f ** .4, .3); (t < .5) and c.spark(x1, 0, 9, 1)
    @fx('w_eye', 296, 296, 22, .042, 'wind', .3, ss=2, k=1.25)
    def _(c, t, i):                                                       # 고요한 눈 둘레에서 밖으로 밀어내는 폭풍 벽
        f = 1 - clamp((t - .55) / .45); u, w, r, a = polar(c); s_ = a - .42 * np.log(r / 20) + t * 1.8; R = 40 + 104 * ease(t / .75, 1.4); n1, n2 = nz(s_ * 3, r / 220 - t * .5), nz(s_ * 7 + .3, r / 180 - t * .9); b = np.clip(1 - np.abs(r - R) / (46 * (1 - .45 * t)), 0, 1) ** .6 * sm(.36, .74, n1 * .55 + n2 * .45); c.field(np.clip(b * (.95 - .3 * t) * f, 0, 1)); c.field(np.exp(-((r - R * (.96 + .16 * n1)) / 4) ** 2) * (.4 + .7 * n2) * f)
        def bits(e): [chip(e, *pol((34 + 110 * ease(clamp(t * 1.2 - .2 * RA(j, 1)), 1.4)) * (.8 + .3 * RA(j, 2)), RA(j, 3) * TAU - t * 5), (3.2 - 1.4 * RA(j, 4)) * f ** .3, t * 20 + j, .8 * f ** .3) for j in range(26)]
        return two(c, 'wind', 1.25, bits, 'dust')
    # ── 성좌: 성운 · 오각성 · 별의 무덤
    @fx('c_nebula', 184, 184, 20, .09, 'star', .5, ss=2)
    def _(c, t, i):                                                       # 별이 태어나는 안개 (이어짐)
        u, w, r, a = polar(c); m = abs(2 * t - 1); n = (nz(u / 150 + .2 + .06 * math.sin(t * TAU), w / 150 + .06 * math.cos(t * TAU)) * .5 + nz(u / 66 + .1 * math.cos(t * TAU), w / 66 + .5 + .1 * math.sin(t * TAU)) * .5); c.field(np.clip(sm(0, .5, 1 - r / 88) * sm(.36, .78, n) * .66, 0, .68)); [c.trail([pol(20 + 50 * v, j * TAU / 3 + v * 2.2 + t * TAU / 3) for v in np.linspace(0, 1, 14)], 3., .6, .5, .15) for j in range(3)]
        for j in range(15): q = (t + RA(j, 1)) % 1; x, y = pol(78 * math.sqrt(RA(j, 2)), RA(j, 3) * TAU); gem(c, x, y, (4 + 6 * RA(j, 4)) * math.sin(math.pi * q) ** .8, math.sin(math.pi * q) ** .5)
    @fx('c_penta', 208, 208, 26, .038, 'star', .75, ss=2)
    def _(c, t, i):                                                       # 별 다섯을 한꺼번에 잇는 큰 별 문양
        g = ease(t / .4, 1.5); f = 1 - clamp((t - .66) / .34); V = ngon(5, 80); drawn(c, ngon(5, 80, step=2), 1.7, .95 * f, g); drawn(c, V, .9, .55 * f, clamp(g * 1.3 - .3)); c.ring(90, 1.3, .85 * f, -1.57, -1.57 + TAU * g); c.ring(97, .6, .5 * f, -1.57 - TAU * g, -1.57); c.ring(31, .8, .5 * f * g); c.glow(0, 0, 80, .25 * f * g, .6)
        for j, (x, y) in enumerate(V): k = clamp(t * 5 - j * .5); gem(c, x, y, 15 * k * f ** .4, f ** .3 * (k > 0)); [glyph(c, j * 3 + q, *pol(90 - 7, -1.57 + (j + (q + 1) / 4) * TAU / 5), 3., (j + (q + 1) / 4) * TAU / 5, .75 * f * (g > (j + 1) / 5), .9) for q in range(3)]
        motes(c, t, 18, 84, 30, .95 * f, 24)
    @fx('c_hole', 296, 296, 32, .042, 'star', .6, ss=2)
    def _(c, t, i):                                                       # 별들이 무너져 내린 검은 구멍: 빛이 휘감겨 빨려들고, 끝에 터져 나감
        u, w, r, a = polar(c); g = ease(t / .22); q = clamp((t - .70) / .30); R0 = 25 * g * (1 - q) ** .5 + .01; s_ = a + .55 * np.log(r / 14) + t * 3.2; n1, n2 = nz(s_ * 2, r / 220 + t * 1.2), nz(s_ * 5 + .4, r / 160 + t * 1.8); out_ = 138 * g * (1 - .30 * t) * (1 - q)
        if q < 1: c.field(np.clip(np.where(r > R0, sm(0, .55, 1 - r / max(out_, 1)) * sm(.34, .74, n1 * .55 + n2 * .45) * (.5 + .7 * np.clip(1 - (r - R0) / 60, 0, 1)), 0), 0, 1) * (1 - q) ** .5); c.ring(R0 + 2, 2.4, 1.05 * (1 - q)); c.ring(R0 + 7, .9, .7 * (1 - q)); [gem(c, *pol(118 * (1 - v) + R0, j * 2.1 - v * 5.5), 7 * (1 - v) + 2, .95) for j in range(9) for v in [(t * 1.7 + RA(j, 5)) % 1] if t < .72]
        if q > 0: f = 1 - q; c.ring(30 + 112 * ease(q, 2.2), 2.6 * f + .3, .95 * f ** .7); c.ring(20 + 80 * ease(q, 2.2), 1., .6 * f); gem(c, 0, 0, 64 * f ** .7, f ** .3); burst(c, q, 22, 20, 142, 7, 1.4, 1, 33, kind='spark')
        d = like(c); (q < 1) and d.disc(0, 0, R0, .20); return over(c.out('star', 1.1), d.out('void', 1, True))
    # ── 월식: 그림자 은신 · 영혼 수확 · 긴 밤
    @fx('d_veil', 72, 88, 20, .042, 'eclipse', .4, oy=48, z=.64)
    def _(c, t, i):                                                       # 그림자가 발밑에서 올라와 몸을 삼킴
        g = ease(t / .34); f = 1 - clamp((t - .5) / .5); u, w = c.grid(); h = np.clip((40 - w) / 92, 0, 1); n = nz(u / 60 + .2, w / 60 + t * 1.6) * .6 + nz(u / 26 + .5, w / 26 + t * 2.4) * .4; sh = np.clip(1.15 - np.hypot(u / 36, (w + 4) / 50), 0, 1) ** .5 * (h < g * 1.15); c.field(sh * sm(.50, .78, n) * f ** .6); c.at(0, 38, 0, 1, .4); c.ring(36 * g, 1.4, .85 * f, -t * 5, -t * 5 + 5.4); c.at(); motes(c, t, 10, 34, 64, .95 * f, 7)
        def body(e): e.field(sh * (.18 + .22 * sm(.3, .6, n)) * sm(0, .3, n + .35 - 1.2 * (1 - f)))
        e = like(c); body(e); return over(e.out('void', .9, True), c.out('eclipse', 1.1))
    @fx('d_reap', 184, 184, 14, .034, 'eclipse', .5, dirs=17, ss=2)
    def _(c, t, i):                                                       # 큰 낫이 앞을 휩쓺: 검은 날과 보랏빛 가장자리
        h = ease(t / .42, 1.8); q = clamp((t - .36) / .64); f = 1 - q; a0, a1 = -1.05 + 1.5 * q ** 1.4, -1.05 + 2.1 * h; R = 76
        c.moon(R + 5, 7 * f ** .6, a0 - .05, a1, 1.02 * f ** .3); c.moon(R - 25, 4 * f, a0 + .1, a1 - .1, .7 * f ** .5); u, w, r, a = polar(c); ang = a * TAU; n = nz(ang * .8 + .2, r / 60 - t); c.field(np.where((ang > a0) & (ang < a1) & (r < R) & (r > 26), sm(.46, .76, n) * .7 * f ** .8, 0)); (t < .5) and c.spark(*pol(R, a1), 13, 1, t * 3)
        def blade(e): e.moon(R + 1, 25 * f ** .5, a0, a1 + .02, .42 * f ** .15, tail=.7)
        return over(c.out('eclipse', .9), over(like_out(like(c), blade), rim_(c, R, a0, a1, f)))
    @fx('d_night', 88, 88, 24, .044, 'eclipse', .6, oy=70)
    def _(c, t, i):                                                       # 머리 위에 걸린 이지러진 달에서 어둠이 흘러내림
        g = ease(t / .25); f = 1 - clamp((t - .7) / .3); y = -12 - 3 * t; smoke(c, 34 * g, t, .75 * f, .3, 2, .8, y=y)
        def body(e):
            e.at(); smoke(e, 27 * g, t + .2, .40 * f ** .4, .5, 2, .8, .24, .48, y=y)
            for j in range(5): x = (j - 2) * 7.4; L = 30 * clamp(t * 2.2 - .25 - .1 * RA(j, 2)) * (.6 + .5 * RA(j, 1)); (L > 1) and e.poly([(x - 2.2, y + 9), (x + 2.2, y + 9), (x + .5, y + 9 + L), (x - .5, y + 9 + L)], .34 * f ** .3)
        o = two(c, 'eclipse', 1., body, 'void', .9); m = like(c); k = .30 + .5 * clamp(t * 1.3); m.at(0, y, -.5); phase_moon(m, 0, 0, 13 * g, k, .92 * f ** .4); m.ring(14.5 * g, .8, .6 * f); return over(o, m.out('eclipse'))
def like_out(e, draw): draw(e); return e.out('void', 1, True)
def rim_(c, R, a0, a1, f): e = like(c); e.moon(R + 3, 3. * f ** .5, a0, a1, 1.05 * f ** .3, tail=.8); return e.out('eclipse', 1.2)
