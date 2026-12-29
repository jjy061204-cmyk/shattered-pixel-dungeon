# 태양학파 (12-29, 사용자 요청) → effects/magic/o_*.png. 곧게 뻗는 햇살 쐐기와 둥근 해. 빛깔은 주황 테 → 금빛 → 흰빛 (화염의 붉은 불길, 뇌전의 레몬빛 번개와 다르게)
#  o_sun0~2는 머리 위에 떠 있는 작은 태양(크기 셋), o_ray는 토막을 이어 한 줄기로
from eng import *
HOT = ['f0a020', 'ffc040', 'ffdc6c', 'fff0a8', 'fffbe0', 'ffffff']
DARK = ['1c0a08', '30120a', '4c1e0e', '6c3010', '94480e', 'c06a10']
def rays(c, n, r0, r1, w, b, a0=0., short=.66, x=0, y=0):
    """둘레로 뻗는 햇살: 길고 짧은 것이 번갈아"""
    for j in range(n):
        a = a0 + j * TAU / n; L = r1 if j % 2 == 0 else r0 + (r1 - r0) * short
        (L > r0 + 1) and c.poly([(x + r0 * math.cos(a - w), y + r0 * math.sin(a - w)), (x + L * math.cos(a), y + L * math.sin(a)), (x + r0 * math.cos(a + w), y + r0 * math.sin(a + w))], b)
def disc(c, x, y, r, b=1., seed=0., t=0.):
    """들끓는 해의 겉면"""
    u, w = c.grid(); u, w = u - x, w - y; d = np.hypot(u, w); n = nz(u / (r * 3.4) + seed + .08 * math.sin(t * TAU), w / (r * 3.4) + .4 + .08 * math.cos(t * TAU)); c.field(np.where(d < r, (.62 + .5 * (n - .4) + .22 * (1 - d / r)) * b, 0)); c.field(np.where((d < r) & (d > r - 1.6), .74 * b, 0))
def install(fx, blast):
    # ── 햇살: 이어 놓으면 곧은 빛줄기
    @fx('o_ray', 40, 44, 9, .032, 'sol', .7, dirs=17, k=1.2)
    def _(c, t, i):
        g = ease(t / .15); f = 1 - clamp((t - .3) / .7); u, w = c.grid(); W = 8.5 * g * (.2 + .8 * f); m = np.abs(w) / np.maximum(W, .2); c.field(np.where(np.abs(u) < 12.5, np.clip(1 - m, 0, 1) ** .8 * (.9 + .25 * nz(u / 48 - i * .2, w / 30)), 0) * f ** .4)
        e = like(c); e.line([(-13, 0), (13, 0)], 2.6 * f * g, f ** .3); (i % 3 == 1) and e.spark(-6 + 5 * i % 12, 7 * (1 if i % 2 else -1), 3 * f, 1); return over(c.out('sol', 1.2), e.out(HOT, 1.4))
    @fx('o_hit', 100, 100, 11, .034, 'sol', .7, k=1.2)
    def _(c, t, i):
        f = 1 - t; g = ease(t / .4); c.glow(0, 0, 38, .5 * f, 1.); rays(c, 12, 6 + 18 * ease(t), 16 + 32 * g, .13 * f ** .5 + .02, .82 * f ** .4, .2 + t * .3)
        return two(c, 'sol', 1.2, lambda e: (e.disc(0, 0, 13 * f ** 1.2, 1), burst(e, t, 8, 8, 42, 4, .9, 1, 4, kind='spark')), HOT, 1.35)
    # ── 섬광: 온몸에서 햇살이 터짐 (5x5)
    @fx('o_flare', 200, 200, 15, .036, 'sol', .55, ss=2, k=1.15)
    def _(c, t, i):
        f = 1 - clamp((t - .3) / .7); g = ease(t / .4, 2.2); u, w = c.grid(); r = np.hypot(u, w); c.field(np.clip(1 - r / (12 + 62 * g), 0, 1) ** .9 * .8 * f ** 1.3); rays(c, 16, 14 + 34 * ease(t), 34 + 58 * g, .10 * f ** .5 + .015, .74 * f ** .5, .1 + t * .35, .7)
        return two(c, 'sol', 1.15, lambda e: (rays(e, 8, 6 + 34 * ease(t), 30 + 52 * g, .055 * f ** .5 + .01, .9 * f ** .5, .1 + t * .35, .9), e.disc(0, 0, 19 * f * (1 - .5 * t), 1.), burst(e, t, 14, 24, 92, 5, 1., f ** .3, 21, kind='spark')), HOT, 1.35)
    # ── 태양의 품: 떠 있던 해가 몸으로 스며들며 빛이 안쪽으로 모임
    @fx('o_embrace', 100, 120, 20, .038, 'sol', .55, oy=72, k=1.15)
    def _(c, t, i):
        c.at(0, 12); g = ease(t / .5); f = 1 - clamp((t - .6) / .4); y = -50 + 48 * clamp(t / .4) ** 1.6
        if t < .42: disc(c, 0, y, 11, 1., .2, t); rays(c, 8, 13, 21, .16, .8, t * 3, .6, 0, y)
        q = clamp((t - .36) / .64); (q > 0) and (c.glow(0, 0, 44, .6 * (1 - q), 1.), c.at(0, 12, 0, .78, 1.12), c.ring(16 + 22 * ease(q), 5 * (1 - q) + .5, .7 * (1 - q) ** .6), c.at(0, 12))
        def d(e):
            e.at(0, 12)
            for j in range(12): a = j * TAU / 12 + .3; z = clamp(t * 2.1 - .5 * RA(j, 2)); L = 33 * (1 - z); (0 < z < 1) and e.trail([((L + 12 * u * (1 - z)) * math.cos(a), (L + 12 * u * (1 - z)) * math.sin(a) * 1.15) for u in np.linspace(0, 1, 5)], 1.8, .4, 1., .2)
            (q > 0) and motes(e, q, 12, 24, 40, (1 - q) ** .4, 6)
        return two(c, 'sol', 1.2, d, HOT, 1.35)
    # ── 태양 폭발: 해가 부풀었다 갈래진 빛불꽃으로 터짐 (5x5)
    @fx('o_burst', 212, 212, 18, .036, 'sol', .45, ss=2, k=1.2)
    def _(c, t, i):
        if t < .24:
            k = t / .24; disc(c, 0, 0, 14 + 30 * ease(k), 1., .3, t * 3); rays(c, 12, 16 + 30 * ease(k), 26 + 44 * ease(k), .14, .78, t * 2); return two(c, 'sol', 1.5, lambda e: e.disc(-3, -3, 7 + 16 * k, .9), HOT, 1.2)
        q = (t - .24) / .76; f = 1 - q; blast(c, .06 + .94 * q, 84, 7, 11); rays(c, 12, 60 + 24 * ease(q), 78 + 26 * ease(q), .06 * f + .01, .7 * f ** .6, .48 + q * .3)
        return two(c, 'sol', 1.25, lambda e: (e.disc(0, 0, 34 * f ** 2.4, 1.), burst(e, q, 16, 30, 100, 6, 1.2, 1, 8, kind='spark')), HOT, 1.35)
    # ── 흑점 (머리 위에 이어짐)과 터짐
    @fx('o_spot', 40, 40, 8, .08, 'sol', .3, k=1.6)
    def _(c, t, i):
        rays(c, 12, 8.6, 14 + 1.4 * math.sin(t * TAU), .17, .74, t * TAU / 6, .6 + .1 * math.sin(t * TAU + 1)); c.ring(8.6, 2., .95); e = like(c); e.disc(0, 0, 7.4, .3); e.disc(-1.6, -1.8, 3., .5); return over(c.out('sol', 1.6), e.out(DARK, 1.6, True))
    @fx('o_pop', 208, 208, 16, .035, 'sol', .4, ss=2, k=1.2)
    def _(c, t, i):
        f = 1 - t; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; R = 14 + 74 * ease(t, 2.2); n = nz(a * 5 + .4, r / 110 - t); c.field(np.clip(1 - np.abs(r - R) / (26 * f + 2), 0, 1) * sm(.18, .62, n) * f ** .4); rays(c, 14, R * .96, R + 20 * f + 4, .07, .7 * f ** .5, t * .5)
        e = like(c); e.field(np.where(r < R * .86 * (.8 + .3 * n), (.18 + .4 * sm(.5, .8, n)) * (1 if t < .62 else 0), 0) * f ** .3); g_ = like(c); burst(g_, t, 14, 16, 98, 5, 1., 1, 17, kind='spark'); (t < .25) and g_.disc(0, 0, 30 * (1 - t / .3), 1)
        return over(over(e.out(DARK, 1.2 * f ** .4), c.out('sol', 1.3)), g_.out(HOT, 1.35))
    # ── 홍염: 여덟 갈래로 네 타일까지 뻗는 빛불길 (9x9)
    @fx('o_prom', 304, 304, 15, .036, 'sol', .45, ss=2, k=1.2)
    def _(c, t, i):
        g = ease(t / .42, 1.9); f = 1 - clamp((t - .42) / .58); u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u); k = np.round(a / (TAU / 8)); da = a - k * TAU / 8; al, si = r * np.cos(da), r * np.sin(da); L = 140 * g; L0 = 120 * clamp((t - .34) / .66) ** 1.5
        n = nz(al / 120 - t * 1.6 + k * .37, si / 40 + k * .21); si = si + 7 * (nz(al / 90 - t * 1.1 + k * .13, si * 0 + .3) - .5) * np.clip(al / 50, 0, 1); W = (4 + 11 * np.clip(al / 140, 0, 1) ** .6 * np.clip((L - al) / 46, 0, 1) ** .7) * (.35 + .65 * f); m = np.abs(si) / np.maximum(W, .1)
        c.field(np.where((al < L) & (al > L0) & (m < 1), np.clip(1 - m, 0, 1) ** .6 * (.45 + .75 * n), 0) * f ** .35); c.field(np.clip(1 - r / (34 * f + 1), 0, 1) ** .7 * f)
        return two(c, 'sol', 1.3, lambda e: ([e.trail([((L - 5 - 40 * v) * math.cos(j * TAU / 8), (L - 5 - 40 * v) * math.sin(j * TAU / 8)) for v in np.linspace(0, 1, 6)], 3. * f, .4, f ** .3, .2) for j in range(8)], burst(e, t, 16, 30, 146, 6, 1.2, f ** .3, 31, kind='spark')), HOT, 1.35)
    # ── 머리 위의 작은 태양 (이어짐, 크기 셋)
    for s in range(3):
        @fx('o_sun%d' % s, 60, 60, 10, .08, 'sol', .45, k=1.5)
        def _(c, t, i, s=s):
            r = (6., 8., 10.5)[s]; c.glow(0, 0, r * 2.7, .5, 1.); rays(c, 8 + 2 * s, r + 2.4, r * 1.95 + 1.2 * math.sin(t * TAU), .17, .72, t * TAU / (8 + 2 * s) * 2, .5); disc(c, 0, 0, r, 1.05, .1 * s, t); return two(c, 'sol', 1.5, lambda e: e.disc(-r * .28, -r * .30, r * .42, .8), HOT, 1.2)
    # ── 작은 태양이 태우는 자리
    @fx('o_scorch', 52, 60, 9, .04, 'sol', .6, oy=40, k=1.2)
    def _(c, t, i): f = 1 - t; c.at(0, 8); [c.trail([(x + 2 * math.sin(u * 5 + j + t * 6), 4 - (10 + 20 * ease(t)) * u - 12 * t) for u in np.linspace(0, 1, 7)], 4.4 * f, .3, .8 * f ** .4, .2) for j, x in enumerate((-11, 0, 11))]; c.spark(0, -6, 13 * f, f ** .3, .4)
    # ── 두 번째 태양: 바닥에 깔리는 햇무리(이어짐)와 떠 있는 해
    @fx('o_ground', 196, 196, 16, .07, 'sol', .25, ss=2, k=1.05)
    def _(c, t, i):
        u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; n = nz(a * 4 + t, r / 128 + .3); c.field(np.where(r < 84, (.20 + .30 * (1 - r / 84) + .26 * sm(.45, .75, n)) * sm(0, 12, 84 - r), 0)); rays(c, 16, 34, 80, .07, .40, t * TAU / 8, .72); c.ring(82, 1., .7)
        for j in range(8): b = j * TAU / 8 + t * TAU / 8; c.poly([(76 * math.cos(b - .05), 76 * math.sin(b - .05)), (90 * math.cos(b), 90 * math.sin(b)), (76 * math.cos(b + .05), 76 * math.sin(b + .05))], .8)
    @fx('o_big', 108, 108, 10, .08, 'sol', .45, k=1.5)
    def _(c, t, i): c.glow(0, 0, 50, .5, 1.); rays(c, 14, 28, 45 + 2 * math.sin(t * TAU), .10, .72, t * TAU / 7, .55); disc(c, 0, 0, 25, 1.05, .4, t); return two(c, 'sol', 1.5, lambda e: e.disc(-7, -8, 9, .8), HOT, 1.2)
