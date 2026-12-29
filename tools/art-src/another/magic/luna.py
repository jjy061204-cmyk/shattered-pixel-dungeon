# 월광학파 (12-29, 사용자 요청) → effects/magic/m_*.png. 은빛 초승달의 또렷한 날과 달가루. 빛깔은 짙은 남청 → 은빛 → 크림빛 (월식 결사의 보라, 성좌의 탑의 남빛과 다르게)
#  +x가 나아가는 쪽. m_ph0~3은 위상이 넘어갈 때 머리 위에 잠깐 뜨는 달 (0 초승 · 1 상현 · 2 보름 · 3 그믐)
from eng import *
from circles import phase
CRE = ['8c94b4', 'b4bcd4', 'd4dae8', 'ece8dc', 'fbf4dc', 'ffffff']
def cres(c, R, th, a, half, b, cx=0, cy=0):
    """양 끝이 똑같이 뾰족한 초승달: 가운데가 a쪽을 봄"""
    n = 22
    for f, q in ((1., .44), (.70, .66), (.40, .86), (.18, 1.)):
        o = [(cx + R * math.cos(a + half * v), cy + R * math.sin(a + half * v)) for v in np.linspace(-1, 1, n)]; i_ = [(cx + (R - th * f * math.cos(v * math.pi / 2) ** .8) * math.cos(a + half * v), cy + (R - th * f * math.cos(v * math.pi / 2) ** .8) * math.sin(a + half * v)) for v in np.linspace(1, -1, n)]; c.poly(o + i_, b * q)
def dust(c, t, n, R, up, b, seed=0, sq=1.):
    """천천히 내리거나 떠오르는 달가루 (작은 점과 네 갈래 빛)"""
    for i in range(n):
        q = (t + RA(i, seed)) % 1; a = RA(i, seed + 1) * TAU; r = R * math.sqrt(RA(i, seed + 2)); z = math.sin(math.pi * q); x, y = r * math.cos(a) + 2.4 * math.sin(q * 5 + i), r * math.sin(a) * sq - up * (q - .5); c.spark(x, y, 3.4 * z, b * z) if i % 3 == 0 else c.disc(x, y, .5 + .6 * z, b * z * .9)
def orb(c, x, y, r, b=1., seed=0):
    """둥근 달: 왼쪽 위가 밝고 움푹한 자국 몇"""
    u, w = c.grid(); u, w = u - x, w - y; d = np.hypot(u, w); n = nz(u / (r * 5) + .2 + seed, w / (r * 5) + .6); s_ = .74 - .24 * (u + w) / (r * 1.5) * .7 + .30 * (n - .5); pits = 0
    for p, q, k in ((-.30, -.18, .26), (.34, .10, .20), (-.02, .46, .17), (.22, -.48, .13), (-.52, .34, .11)): pits = np.maximum(pits, np.clip(1 - np.hypot(u - p * r, w - q * r) / (k * r), 0, 1))
    c.field(np.where(d < r, np.clip(s_ - .34 * sm(0, .5, pits), .16, 1.) * b, 0)); c.field(np.where((d < r) & (d > r - 1.8) & (u + w < 0), .96 * b, 0))
def install(fx):
    # ── 초승달 칼날 (이어짐): 앞을 보는 초승달과 뒤에 끌리는 두 가닥
    @fx('m_blade', 84, 84, 4, .05, 'luna', .5, dirs=17, k=1.35)
    def _(c, t, i):
        c.glow(8, 0, 22, .3, 1.2); cres(c, 25, 15, 0, 1.36, 1., -4); s = math.sin(t * TAU)
        for sg in (1, -1): c.trail([(-1 - 27 * u, sg * (23 - 5 * u + 1.4 * math.sin(u * 5 - t * TAU))) for u in np.linspace(0, 1, 8)], 1.8, .3, .8, .15); c.trail([(4 - 24 * u, sg * (9 + s - 3 * u)) for u in np.linspace(0, 1, 6)], 1.1, .3, .5, .1)
        return two(c, 'luna', 1.35, lambda e: (cres(e, 25, 3.4, 0, 1.2, 1., -4), (i % 2) and e.spark(18, -8 + 5 * i, 4.6, 1)), CRE, 1.5)
    # ── 베인 자리
    @fx('m_hit', 80, 80, 10, .034, 'luna', .55, k=1.25)
    def _(c, t, i):
        f = 1 - t; g = ease(t / .35)
        for a, b in ((-.75, 1.), (2.39, .8)): cres(c, 25, 9 * f ** .7, a - .9 + 1.1 * g, 1.15 * g + .05, b * f ** .4)
        c.ring(8 + 22 * ease(t), 1. * f + .3, .4 * f); burst(c, t, 9, 6, 35, 4, .9, 1, 6, kind='spark'); (t < .5) and c.spark(0, 0, 15 * (1 - t / .5), 1, .4)
    # ── 달무리: 겹친 두 테가 번지고 초승달들이 바깥으로 돌아 나감 (5x5 · 상현달이면 7x7)
    def halo(c, t, R):
        f = 1 - clamp((t - .35) / .65); g = ease(t / .62, 2.2); u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; r0 = R * (.18 + .82 * g); n = nz(a * 4 + .3, r / 150 - t * .6)
        c.field(np.clip(1 - np.abs(r - r0) / (R * .13 * f + 2), 0, 1) * (.10 + .46 * sm(.35, .75, n)) * f ** .5); c.field(np.where(r < r0, .19 * f * sm(.35, .75, nz(a * 6 + t, r / 90)), 0)); k = 6 if R < 90 else 9
        for j in range(k): b = j * TAU / k + t * 1.9; pass
        return two(c, 'luna', 1.3, lambda e: ([cres(e, R * .20, R * .125 * f ** .5 + .4, j * TAU / k + t * 1.9, 1.3, f ** .35, r0 * .84 * math.cos(j * TAU / k + t * 1.9), r0 * .84 * math.sin(j * TAU / k + t * 1.9)) for j in range(k)], [e.ring(r0, .9, .75 * f ** .6, j * TAU / k + t * 1.9 + .30, j * TAU / k + t * 1.9 + TAU / k - .30) for j in range(k)], dust(e, t, int(R / 5), r0, 10, f ** .4, 3)), CRE, 1.3)
    fx('m_halo', 188, 188, 15, .036, 'luna', .4, ss=2)(lambda c, t, i: halo(c, t, 80)); fx('m_halob', 252, 252, 16, .038, 'luna', .4, ss=2)(lambda c, t, i: halo(c, t, 112))
    # ── 달의 자장가: 머리 위에 기운 초승달, 달가루가 내려앉음
    @fx('m_sleep', 84, 116, 20, .05, 'luna', .5, oy=84, k=1.25)
    def _(c, t, i):
        g = ease(t / .25); f = 1 - clamp((t - .7) / .3); y = -30 - 4 * math.sin(t * math.pi); c.at(0, 26); c.glow(0, y, 20, .4 * f * g, 1.1); cres(c, 13, 9.5, 2.5, 1.42, g * f ** .5, 0, y)
        def d(e):
            e.at(0, 26); q = clamp(t * 1.3)
            for j in range(16): z = clamp(t * 1.7 - .55 * RA(j, 4)); x = 30 * (RA(j, 5) - .5) + 3 * math.sin(z * 6 + j); (0 < z < 1) and (e.spark(x, y + 10 + 44 * z, 3.4 * math.sin(math.pi * z), 1) if j % 3 == 0 else e.disc(x, y + 10 + 44 * z, 1.1 * math.sin(math.pi * z), .9))
        c.at(0, 32, 0, 1, .4); c.ring(18 * ease(t / .6), 1., .7 * f); return two(c, 'luna', 1.25, d, CRE, 1.3)
    # ── 달의 낙하: 떨어지는 보름달(이어짐)과 부딪힌 자리
    @fx('m_moon', 100, 120, 4, .06, 'luna', .3, oy=78, k=1.7)
    def _(c, t, i):
        c.at(0, 18)
        for j in range(5): x = (j - 2) * 14; c.trail([(x * (1 - .25 * u) + 2 * math.sin(u * 5 + j - t * TAU), -8 - (64 - 7 * abs(j - 2)) * u) for u in np.linspace(0, 1, 9)], 9 - 2 * abs(j - 2), .8, .5, .1)
        e = like(c); e.at(0, 18); e.at(); orb(e, 0, 18, 34, 1.); return over(c.out('luna', 1.3), e.out(['56648e', '7c8cb4', 'a4b2d2', 'cbd4e6', 'ece8dc', 'fffbee'], 1.7))
    @fx('m_crash', 220, 220, 17, .038, 'luna', .4, ss=2, k=1.25)
    def _(c, t, i):
        f = 1 - t; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; R = 26 + 74 * ease(t, 2.4); n = nz(a * 5 + .1, r / 140 - t * .9); c.field(np.clip(1 - np.abs(r - R) / (24 * f + 2), 0, 1) * sm(.25, .68, n) * f ** .5); (t < .35) and c.field(np.clip(1 - r / (62 * (1 - t / .5)), 0, 1) ** .5)
        def d(e):
            for j in range(13): b = (j + .6 * RA(j, 2)) * TAU / 13; q = ease(t, 1.7); L = 20 + 82 * q * (.55 + .45 * RA(j, 3)); z = (8.6 - 4.4 * RA(j, 4)) * f ** .6; e.poly([(L * math.cos(b) + z * math.cos(k + j + t * 4), L * math.sin(b) - 26 * q * (1 - q) + z * math.sin(k + j + t * 4)) for k in (0, 1.4, 2.6, 4.2)], .9 * f ** .3)
            e.ring(R + 3, 1.1 * f + .3, .6 * f ** .6); dust(e, t, 16, 90, 18, f ** .5, 9)
        return two(c, 'luna', 1.25, d, CRE, 1.35)
    # ── 은빛 거울 (도는 조각, 이어짐)과 깨짐
    @fx('m_mirror', 32, 44, 6, .09, 'luna', .3, k=1.6)
    def _(c, t, i):
        P = lambda k: [(9.5 * k * math.cos(v), 14.5 * k * math.sin(v)) for v in np.linspace(0, TAU, 18)[:-1]]; c.poly(P(1.), .34); c.poly(P(.80), .56); e = like(c); e.line(P(1.), 1.3, .85, True); y = -16 + 32 * t; e.line([(-7, y + 6), (7, y - 6)], 2., .95) if abs(y) < 11 else None; e.line([(-3.4, -6), (-5, 1)], 1.2, .8); return over(c.out('luna', 1.6), e.out(CRE, 1.6))
    @fx('m_shatter', 92, 92, 12, .034, 'luna', .5, k=1.3)
    def _(c, t, i):
        f = 1 - t; c.ring(9 + 26 * ease(t), 1.4 * f + .3, .8 * f ** .6); c.glow(0, 0, 26, .5 * f)
        def d(e):
            for j in range(12): a = (j + .7 * RA(j, 1)) * TAU / 12; L = 5 + 36 * ease(t, 1.7) * (.5 + .5 * RA(j, 2)); s = (7 - 3.4 * RA(j, 3)) * f ** .5; v = t * 5 * (1 if j % 2 else -1) + j; e.poly([(L * math.cos(a) + s * math.cos(v + k), L * math.sin(a) + 9 * t * t + s * .8 * math.sin(v + k)) for k in (0, 2.3, 3.9)], (.95 if j % 3 else .7) * f ** .3)
            (t < .4) and e.spark(0, 0, 19 * (1 - t / .4), 1)
        return two(c, 'luna', 1.3, d, CRE, 1.5)
    # ── 만월: 등 뒤로 보름달이 떠오름
    @fx('m_full', 116, 132, 22, .042, 'luna', .35, oy=82, k=1.2)
    def _(c, t, i):
        g = ease(t / .5, 1.8); f = 1 - clamp((t - .68) / .32); y = 16 + 34 - 44 * g; c.glow(0, y, 50, .5 * g * f, 1.); orb(c, 0, y, 30, .80 * f ** .7 * clamp(g * 2)); c.ring(36 + 4 * (1 - f), 1., .8 * g * f, cy=y); c.ring(42 + 6 * (1 - f), .6, .45 * g * f, cy=y); e = like(c); e.at(0, 10); dust(e, t, 14, 42, 34, f, 5); return over(c.out('luna', 1.35), e.out(CRE, 1.3))
    # ── 쌍월: 두 초승달이 양쪽에서 맞물려 돎 (3x3 · 상현달이면 5x5)
    def twin(c, t):
        h = ease(t / .5, 1.7); f = 1 - clamp((t - .46) / .54); s = 13 * (1 - h)
        for k in (0, 1):
            a = k * math.pi - 1.5 + 2.9 * h; cres(c, 44, 21 * f ** .6 + .5, a, 1.28 * (.4 + .6 * h), f ** .4, s * math.cos(a), s * math.sin(a)); cres(c, 52, 3.4 * f, a - .42, 1. * h + .1, .6 * f ** .5, s * math.cos(a), s * math.sin(a))
        def d(e):
            for k in (0, 1): a = k * math.pi - 1.5 + 2.9 * h; cres(e, 44, 3.6 * f + .3, a + .08, 1.12 * (.4 + .6 * h), f ** .3, s * math.cos(a), s * math.sin(a))
            (t > .36) and (e.spark(0, 0, 27 * (1 - (t - .36) / .64) ** 1.4, 1, .5), burst(e, clamp((t - .36) / .64), 10, 8, 50, 4, .9, 1, 14, kind='spark'))
        return two(c, 'luna', 1.3, d, CRE, 1.4)
    fx('m_twin', 132, 132, 15, .034, 'luna', .45, ss=3)(lambda c, t, i: twin(c, t)); fx('m_twinb', 204, 204, 15, .036, 'luna', .45, ss=2, z=1.55)(lambda c, t, i: twin(c, t))
    # ── 달빛 한 줄기: 위에서 비스듬함 없이 내려와 바닥에 둥글게 고임
    @fx('m_ray', 72, 200, 15, .038, 'luna', .5, oy=172, k=1.15)
    def _(c, t, i):
        c.at(0, 72); g = ease(t / .22); f = 1 - clamp((t - .4) / .6); u, w = c.grid(); W = (13 - 5 * (1 - f)) * (.75 + .25 * np.clip(-w / 160, 0, 1)); fall = np.clip((w + 175) / 175, 0, 1); ok = (w < 4) & (w > -172) & (w < -172 + 180 * g); m = np.abs(u) / np.maximum(W, .1)
        c.field(np.where(ok, np.clip(1 - m, 0, 1) ** .7 * (.30 + .48 * fall) * (.72 + .5 * nz(u / 40 + .2, w / 200 + t)), 0) * f ** .6); c.at(0, 74, 0, 1, .42); c.ring(8 + 21 * ease(t), 1.6 * f + .3, .9 * f ** .6); c.disc(0, 0, 18 * g * f, .5)
        e = like(c); e.at(0, 72)
        for j in range(12): q = (t * 1.1 + RA(j, 6)) % 1; e.spark(20 * (RA(j, 7) - .5), -118 * q, 3. * math.sin(math.pi * q), f) if j % 3 == 0 else e.disc(22 * (RA(j, 7) - .5), -118 * q, 1. * math.sin(math.pi * q), f)
        return over(c.out('luna', 1.25), e.out(CRE, 1.3))
    # ── 월광곡: 머리 위에 떠 있는 달 (이어짐)
    @fx('m_orb', 52, 52, 10, .09, 'luna', .3, k=1.5)
    def _(c, t, i): y = 1.6 * math.sin(t * TAU); c.glow(0, y, 25, .5, 1.); orb(c, 0, y, 14, 1.); c.ring(19 + math.sin(t * TAU), .7, .6, t * TAU / 3, t * TAU / 3 + 5.4, cy=y); return c.out(['56648e', '7c8cb4', 'a4b2d2', 'cbd4e6', 'ece8dc', 'fffbee'], 1.6)
    # ── 위상이 넘어감: 머리 위에 잠깐
    for p in range(4):
        @fx('m_ph%d' % p, 40, 52, 16, .055, 'luna', .2, oy=36, k=1.7)
        def _(c, t, i, p=p):
            g = ease(t / .25); f = 1 - clamp((t - .72) / .28); y = 8 - 6 * g; r = 9.5; c.disc(0, y, r, .20 * f * g); c.ring(r, .8, .42 * f * g, cy=y); k = f ** .5 * clamp(g * 1.6)
            if p == 0: cres(c, r, 6., 0, 1.5, k, 0, y)
            elif p == 1: phase(c, 0, y, r, .5, .84 * k)
            elif p == 2: orb(c, 0, y, r, k)
            else: cres(c, r, 4.4, math.pi, 1.5, .8 * k, 0, y)
            (.2 < t < .6) and c.spark(-5 if p == 3 else 5, y - 6, 5 * math.sin((t - .2) / .4 * math.pi), 1); return c.out(['56648e', '7c8cb4', 'a4b2d2', 'cbd4e6', 'ece8dc', 'fffbee'], 1.7)
