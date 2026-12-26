# 수류학파 (12-26 낮, 사용자 요청) → effects/magic/q_*.png. 물은 가는 선이 아니라 구름결(nz)로 찍은 물결 덩어리 + 흰 물거품 + 튀는 물방울
#  +x가 나아가는 쪽. q_stream은 토막을 이어 한 줄기로, q_head·q_body는 effects/MageFX.Serpent가 이어 붙여 물의 용으로
from eng import *
FOAM = ['58c4dc', '7cd6e6', 'a4e6f0', 'c8f2f6', 'e8fcfc', 'ffffff']
def polar(c): u, w = c.grid(); return u, w, np.hypot(u, w) + 1e-3, np.arctan2(w, u) / TAU
def drop(e, x, y, r, vx, vy, b=1.):
    """나는 쪽 뒤로 길어지는 물방울"""
    a = math.atan2(vy, vx); L = r * (1.2 + .16 * math.hypot(vx, vy)); e.disc(x, y, r, b); e.shard(x, y, a + math.pi, L, r * .8, b * .8, .2)
def crown(e, t, n, R, up, r, b=1., seed=0, a0=0., a1=TAU, sq=.5):
    """왕관처럼 솟아 튀었다 떨어지는 물방울"""
    for j in range(n):
        a = a0 + (a1 - a0) * (j + .6 * RA(j, seed)) / n; k = .55 + .45 * RA(j, seed + 1); q = clamp(t * 1.12 - .1 * RA(j, seed + 2)); d = R * k * ease(q, 1.5); H = up * k * (.7 + .5 * RA(j, seed + 3)); x, y = d * math.cos(a), d * math.sin(a) * sq - H * 4 * q * (1 - q)
        (0 < q < 1) and drop(e, x, y, r * (1 - .45 * RA(j, seed + 4)) * (1 - q) ** .35, 6 * math.cos(a), -H / R * 9 * (1 - 2 * q), b * (1 - q) ** .25)
def ripple(c, t, R, b=1., n=2, sq=1.):
    x, y, r, sx, sy = c.T; c.T = (x, y, r, sx, sy * sq)
    for j in range(n): q = clamp(t * 1.25 - .22 * j); (0 < q < 1) and c.ring(R * ease(q, 1.7), 1.7 * (1 - q) + .5, b * (1 - q) ** .6)
    c.T = (x, y, r, sx, sy)
def install(fx):
    # ── 물줄기: 이어 놓으면 굵게 뿜는 한 줄기 (12칸 단위로 이어짐)
    @fx('q_stream', 44, 44, 9, .03, 'water', .5, dirs=17, k=1.25)
    def _(c, t, i):
        g = ease(t / .18); f = 1 - clamp((t - .55) / .45); u, w = c.grid(); W = (5.6 + 1.3 * np.sin(u * TAU / 24 - i * 1.9)) * g * (.25 + .75 * f); m = np.abs(w) / np.maximum(W, .2); st = nz(u / 48 - i * .29, w / 22 + .3)
        c.field(np.where((m < 1) & (np.abs(u) < 13), (.34 + .56 * sm(.34, .70, st)) * (1 - .35 * m), 0) * f ** .3); e = like(c); e.field(np.where((m > .72) & (m < 1.12) & (np.abs(u) < 13), sm(.40, .62, nz(u / 24 - i * .37, w * 0 + np.sign(w) * .23 + .5)), 0) * f ** .4); e.field(np.where((np.abs(w + 1.2 * np.sin(u * TAU / 24 - i * 1.9)) < 1.1) & (np.abs(u) < 13), .8, 0) * f)
        for j in range(3): q = (t * 1.3 + RA(j, 3)) % 1; e.disc(-10 + 20 * RA(j, 1), (8 + 9 * q) * (1 if j % 2 else -1), 1.2 * (1 - q), f)
        return over(c.out('water', 1.25), e.out(FOAM, 1.2))
    # ── 물이 부딪혀 터짐
    @fx('q_hit', 104, 104, 13, .034, 'water', .45, oy=60, k=1.25)
    def _(c, t, i):
        c.at(0, 8); f = 1 - t; u, w, r, a = polar(c); R = 6 + 25 * ease(t); n = nz(a * 3 + .1, r / 60 - t * 1.2); c.field(np.clip(1 - np.abs(r - R * (.75 + .5 * n)) / (13 * f + 1), 0, 1) * sm(.30, .66, n) * f ** .5 * .9); (t < .3) and c.field(np.clip(1 - r / (17 * (1 - t / .4)), 0, 1) ** .6 * .95); ripple(c, t, 40, .8 * f, 2, .5)
        return two(c, 'water', 1.25, lambda e: (e.at(0, 8), crown(e, t, 16, 42, 25, 2.5, 1., 3)), FOAM, 1.35)
    # ── 파도: 앞이 말려드는 물마루 (3타일 너비, 5타일 너비)
    def surf(c, i, n, H, D_, seed):
        """H 반 너비, D_ 뒤로 늘어지는 길이. 물마루의 앞은 흰 거품, 뒤로는 물결이 풀림"""
        u, w = c.grid(); v = np.abs(w) / H; ph = i / n; n1, n2 = nz(w / 90 + seed, u / 150 + ph), nz(w / 34 + .3, u / 80 + ph * 2 + .4); front = D_ * .36 - 20 * v ** 2.2 + 7 * (n1 - .5); d = front - u; L = D_ * (.55 + .7 * n1) * np.clip(1 - v ** 3, 0, 1) ** .5; q = np.clip(d / np.maximum(L, 1), 0, 9); ok = (d > 0) & (q < 1) & (v < 1)
        c.field(np.where(ok, (.88 - .62 * q ** .7) * (.55 + .75 * sm(.30, .72, n2)), 0)); c.field(np.where(ok, np.exp(-((d - D_ * .24 - 6 * n1) / 2.4) ** 2) * .9 * (1 - v ** 4) * sm(.3, .55, n2), 0))                # 말려드는 물마루의 등줄기
        e = like(c); T_ = (3. + 8.5 * n2) * (1 - v ** 2.4); lace = nz(w / 19 + ph, u / 19 + ph * 2) * .6 + nz(w / 9 + ph * 2, u / 9 + ph) * .4; e.field(np.where((v < 1) & (d > -1.6) & (d < 1.6), .95 * (1 - v ** 5), 0)); e.field(np.where((v < 1) & (d > 0) & (d < T_), sm(.44, .62, lace) * .95, 0)); e.field(np.where(ok & (q > .3), sm(.70, .80, nz(w / 30 + .6, u / 44 + ph * 2)) * .62 * (1 - q), 0))
        for j in range(int(H / 5)): k = (ph + RA(j, 7)) % 1; y = (RA(j, 8) - .5) * 1.84 * H; x = D_ * .36 - 20 * (abs(y) / H) ** 2.2 + 2 + 15 * k; drop(e, x, y - 7 * math.sin(math.pi * k), (2.3 - RA(j, 9)) * (1 - k) ** .4, 4, 3 * (k - .5), 1.)
        return over(c.out('water', 1.35), e.out(FOAM, 1.4))
    fx('q_wave', 124, 124, 6, .045, 'water', .35, dirs=17, ss=3)(lambda c, t, i: surf(c, i, 6, 46, 52, .12))
    fx('q_tidal', 208, 208, 6, .05, 'water', .35, dirs=17, ss=2)(lambda c, t, i: surf(c, i, 6, 80, 92, .55))
    # ── 정화의 물결: 발밑에서 솟아 몸을 감고 흘러내리는 맑은 물
    @fx("q_cleanse", 112, 128, 20, .036, "water", .5, oy=80, k=1.2)
    def _(c, t, i):
        c.at(0, 16); f = 1 - clamp((t - .62) / .38); g = ease(t / .42, 1.5); u, w = c.grid(); w2 = (w - 22) / .42; r = np.hypot(u, w2); a = np.arctan2(w2, u) / TAU; n = nz(a * 3 + t, r / 60 - t * 1.2); R = 10 + 34 * ease(t / .8); c.field(np.clip(1 - np.abs(r - R) / 13, 0, 1) * sm(.30, .7, n) * (1 - t) ** .5); e = like(c); e.at(0, 16)
        for s0 in (0., math.pi):                                              # 두 가닥이 꼬여 오르는 물띠
            P = [(23 * math.cos(s0 + 6.2 * v + t * 5) * (1 - .25 * v), 22 - 84 * v * g + 7 * math.sin(s0 + 6.2 * v + t * 5)) for v in np.linspace(0, 1, 30)]
            for j, (p, q) in enumerate(zip(P, P[1:])): z = math.sin(math.pi * (j + 1) / 31) ** .6; back = math.sin(s0 + 6.2 * j / 29 + t * 5) < 0; c.line([p, q], 7.5 * z * f ** .5, (.34 if back else .72) * f); (not back) and e.line([(p[0], p[1] - 2.6 * z), (q[0], q[1] - 2.6 * z)], 1.3 * z, .95 * f)
        for j in range(12): k = (t * 1.1 + RA(j, 2)) % 1; b = RA(j, 3) * TAU; drop(e, (12 + 24 * RA(j, 4)) * math.cos(b), 18 - 78 * k + 6 * math.sin(b), 2.1 * math.sin(math.pi * k), 0, -3, f)
        return over(c.out('water', 1.25), e.out(FOAM, 1.3))
    # ── 물방울 감옥 (이어짐)과 터짐
    @fx('q_bubble', 72, 76, 10, .08, 'water', .35, k=1.1)
    def _(c, t, i):
        p = t * TAU; rx, ry = 27 + 1.3 * math.sin(p), 29 - 1.3 * math.sin(p); u, w = c.grid(); d = np.hypot(u / rx, w / ry); n = nz(u / 70 + .1 * math.cos(p), w / 70 + .1 * math.sin(p) + .3); c.field(np.where(d < 1, .15 + .20 * d ** 3 + .16 * sm(.5, .8, n), 0)); c.field(np.where((d > .90) & (d < 1.02), .62, 0)); e = like(c)
        E_ = lambda a0, a1, k: [(rx * k * math.cos(a), ry * k * math.sin(a)) for a in np.linspace(a0, a1, 14)]; e.line(E_(-2.7, -1.75, .80), 3., 1.); e.line(E_(-1.55, -1.35, .80), 2.4, .9); e.line(E_(.35, 1.2, .84), 1.5, .7); [e.ring(1.6 + RA(j, 2), .7, .8, cx=(RA(j, 1) - .5) * 30, cy=20 - 40 * ((t + RA(j, 3)) % 1)) for j in range(4)]
        return over(c.out('water', 1.1), e.out(FOAM, 1.35))
    @fx('q_pop', 120, 120, 12, .032, 'water', .45, k=1.3)
    def _(c, t, i):
        f = 1 - t; u, w, r, a = polar(c); R = 27 + 24 * ease(t, 1.8); n = nz(a * 5 + .2, r / 90 + t * .5); c.field(np.where(np.abs(r - R) < 1 + 8 * f, sm(.30 + .4 * t, .60 + .3 * t, n), 0) * f ** .4)
        def bits(e):
            for j in range(18): b = (j + .5 * RA(j, 1)) * TAU / 18; q = ease(t, 1.6); d = 26 + 32 * q * (.5 + .6 * RA(j, 2)); drop(e, d * math.cos(b), d * math.sin(b) + 13 * t * t, (3. - 1.5 * RA(j, 3)) * f ** .5, 7 * math.cos(b), 7 * math.sin(b), f ** .25)
            (t < .3) and e.spark(0, 0, 26 * (1 - t / .3), 1)
        return two(c, 'water', 1.3, bits, FOAM, 1.35)
    # ── 소용돌이 (바닥에 이어짐, 5x5)
    @fx('q_pool', 184, 184, 18, .06, 'water', .15, ss=2)
    def _(c, t, i):
        u, w, r, a = polar(c); arm = 3; s_ = a * arm + 1.5 * np.log(r / 9) + t * 1.0; n1, n2 = nz(s_ * .5 + .5 * t, r / 256 + .2), nz(s_, r / 120 + .4); sp = .5 + .5 * np.cos((s_ + .35 * (n1 - .5)) * TAU); ed = 82 + 8 * nz(a * 4 + .2, r * 0 + .7); body = sm(0, 13, ed - r); c.field(np.clip(body * (.30 + .46 * sp * sm(.25, .7, n2 * .5 + .4) - .40 * np.exp(-(r / 17) ** 2)), 0, .86))
        e = like(c); e.field(np.where(r < ed - 2, sm(.86, .97, sp) * sm(.32, .56, nz(s_ * 2 + .3, r / 40 + t)) * sm(8, 24, r) * .95, 0)); e.field(np.exp(-((r - ed + 3) / 2.6) ** 2) * sm(.50, .66, nz(a * 9 + t, r / 22)) * .8); k = like(c); k.field(np.exp(-(r / 12) ** 2) * .9); return over(over(c.out('water', 1.7), k.out(['04283c', '05304a', '063a58', '074466', '084e74', '095882'], 1.3)), e.out(FOAM, 1.2))
    # ── 물의 용: 위에서 본 머리와 몸 마디 (마디는 셋째로 갈수록 가늚)
    @fx('q_head', 76, 76, 4, .07, 'water', .3, dirs=17, k=1.5)
    def _(c, t, i):
        s = math.sin(t * TAU)
        for sg in (1, -1):
            c.poly([(-4, sg * 7), (-13, sg * (17 + s)), (-27, sg * (21 + 2 * s)), (-16, sg * 11), (-12, sg * 5)], .56); c.trail([(-6 - 24 * v, sg * (4 + 7 * v + 2.4 * math.sin(v * 5 + t * TAU))) for v in np.linspace(0, 1, 8)], 6, .8, .66, .3)      # 갈기 지느러미
        c.poly([(27, 0), (24, 5.6), (15, 7.2), (8, 11.5), (-3, 11.8), (-13, 7.6), (-13, -7.6), (-3, -11.8), (8, -11.5), (15, -7.2), (24, -5.6)], .60); c.poly([(25, 0), (15, -4), (4, -6.5), (-10, -3), (-10, 3), (4, 6.5), (15, 4)], .70); c.poly([(25, 0), (14, -1.8), (-8, -1.6), (-12, 0), (-8, 1.6), (14, 1.8)], .92); e = like(c)
        for sg in (1, -1):
            e.trail([(1 - 25 * v, sg * (7 + 10 * v ** .7)) for v in np.linspace(0, 1, 8)], 3.4, 1., 1., .8); e.trail([(22 + 1.5 * v - 26 * v * v, sg * (5 + 17 * v ** .8 + 2 * math.sin(v * 5 - t * TAU))) for v in np.linspace(0, 1, 9)], 1.7, .8, 1., .6); e.disc(21.5, sg * 3, 1.2, .85)    # 뿔·수염·콧구멍
        d = like(c); [d.poly([(12, sg * 5.4), (6, sg * 8.6), (5, sg * 5.6)], .95) for sg in (1, -1)]; return over(over(c.out('water', 1.7), e.out(FOAM, 1.5)), d.out(['04283c'] * 5 + ['042030'], 2.4, True))
    def seg(c, t, i, R):
        s = math.sin(t * TAU)
        for sg in (1, -1): c.poly([(3, sg * R * .8), (-R * .9, sg * (R * 1.55 + s)), (-R * 1.7, sg * (R * 1.5 + s)), (-5, sg * R * .55)], .48)
        c.disc(0, 0, R, .52); c.disc(1, 0, R * .62, .68); e = like(c); e.poly([(R * .8, 0), (-R * .3, 2.1), (-R * 1.2, 0), (-R * .3, -2.1)], .95); e.disc(-R * .3 + 2 * s, R * .7, .9, .8); return over(c.out('water', 1.55), e.out(FOAM, 1.2))
    for nm, R in (('q_body', 9.4), ('q_bodym', 7.2), ('q_bodys', 4.8)): fx(nm, 48, 48, 4, .07, 'water', .25, dirs=17)(lambda c, t, i, R=R: seg(c, t, i, R))
