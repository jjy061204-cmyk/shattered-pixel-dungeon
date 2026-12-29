# 배틀메이지 (12-29, 사용자 요청) → effects/magic/b_*.png. 주먹과 칼끝에서 터지는 장밋빛 마력: 짧고 굵은 충격과 참격. +x가 때리는 쪽
from eng import *
WHT = ['f05c8c', 'ff88ac', 'ffb4cc', 'ffd8e4', 'fff0f4', 'ffffff']
def shock(c, x, R, w, half, b):
    """앞으로 밀려 나가는 충격의 활 (끝으로 갈수록 가늚)"""
    n = 20
    for f, q in ((1., .5), (.55, .8), (.25, 1.)):
        o = [(x + R * math.cos(half * v), R * math.sin(half * v)) for v in np.linspace(-1, 1, n)]; i_ = [(x + (R - w * f * math.cos(v * math.pi / 2) ** .7) * math.cos(half * v), (R - w * f * math.cos(v * math.pi / 2) ** .7) * math.sin(half * v)) for v in np.linspace(1, -1, n)]; c.poly(o + i_, b * q)
def install(fx):
    # ── 마력 강타: 맞은 자리에서 앞으로 겹쳐 밀려 나가는 충격 (가운데 = 맞은 적)
    @fx('b_strike', 128, 128, 12, .032, 'battle', .55, dirs=17, k=1.25)
    def _(c, t, i):
        f = 1 - t; c.glow(0, 0, 38, .5 * f, 1.)
        for j in range(3): q = clamp(t * 1.5 - .16 * j); (0 < q < 1) and shock(c, -30, 20 + 58 * ease(q) - 9 * j, 11 * (1 - q) ** .7 + .5, .92 - .12 * j, (1 - q) ** .4 * (1 - .18 * j))
        def d(e):
            for j in range(5): a = (j - 2) * .36 + .06 * (RA(j, 3) - .5); L1 = 14 + 42 * ease(t / .5) * (.75 + .25 * RA(j, 5)); L0 = 4 + 40 * ease(t, 1.5); (L1 > L0 + 3) and e.shard(L0 * math.cos(a), L0 * math.sin(a), a, L1 - L0, 2.8 * f ** .6, f ** .4, .1)
            (t < .45) and e.spark(-4, 0, 26 * (1 - t / .45), 1, .3, .2)
        return two(c, 'battle', 1.25, d, WHT, 1.35)
    # ── 돌진한 길 (토막을 이어 한 줄기로)
    @fx('b_trail', 40, 44, 10, .032, 'battle', .5, dirs=17, k=1.2)
    def _(c, t, i):
        f = 1 - t; g = ease(t / .15); u, w = c.grid(); W = 11 * g * (.25 + .75 * f); m = np.abs(w) / np.maximum(W, .2); n = nz(u / 96 + .3, w / 26 + .1); c.field(np.where((np.abs(u) < 12.5) & (m < 1), sm(.30, .66, n) * np.clip(1 - m, 0, 1) ** .5 * .95, 0) * f ** .4)
        e = like(c); [e.line([(-12.5, y * (1 - .3 * t)), (12.5, y * (1 - .3 * t))], 1.1 * f + .2, .9 * f ** .5) for y in (-7, 1, 8)]; return over(c.out('battle', 1.2), e.out(WHT, 1.1))
    # ── 베기 (가운데 = 맞은 적)
    @fx('b_cut', 120, 120, 11, .032, 'battle', .55, dirs=17, k=1.25)
    def _(c, t, i):
        h = ease(t / .4, 1.8); q = clamp((t - .36) / .64); f = 1 - q; R = 50; a0, a1 = -.98 + 1.5 * q ** 1.4, -.98 + 1.96 * h; c.moon(R, 17 * f ** .6, a0, a1, 1., cx=-R + 10); c.moon(R + 7, 4 * f, a0 - .08, a1 - .18, .7 * f ** .5, cx=-R + 10)
        return two(c, 'battle', 1.25, lambda e: (e.moon(R, 3.4 * f + .2, a0 + .1, a1, 1. * f ** .3, cx=-R + 10), (t < .45) and e.spark(-R + 10 + R * math.cos(a1), R * math.sin(a1), 11, 1), burst(e, clamp(t * 1.2 - .2), 8, 6, 44, 4, .9, .9 if t > .2 else 0, 9, kind='spark')), WHT, 1.35)
    # ── 전투 몰입: 바깥에서 오므라든 고리 셋이 몸에 스며들고, 한 번 번쩍임 (머리 위로 뻗는 꼬리는 토끼 귀처럼 보여서 뺌)
    @fx('b_trance', 92, 112, 18, .036, 'battle', .5, oy=74, k=1.2)
    def _(c, t, i):
        g = clamp((t - .46) / .54); e = like(c)
        for j in range(3):
            q = clamp((t - .09 * j) / .5); z = math.sin(math.pi * q) ** .6; R = 40 - 28 * ease(q, 1.5); y = 34 - 19 * j
            for d in (c, e): d.at(0, y, 0, 1, .38)
            c.ring(R, 3.4 * z + .2, .8 * z); e.ring(R, 1. * z, .85 * z, .5, math.pi - .5)
        for d in (c, e): d.at(0, 12)
        if t > .4: c.glow(0, 0, 30, .75 * (1 - g) ** 1.2, 1.); burst(e, g, 12, 14, 40, 5, 1., 1, 7, kind='spark')
        return over(c.out('battle', 1.25), e.out(WHT, 1.3))
    # ── 몸을 도는 기운 (이어짐): 전투 몰입 중
    @fx('b_aura', 64, 80, 10, .07, 'battle', .4, k=1.1)
    def _(c, t, i):
        for j in range(7): q = (t + RA(j, 2)) % 1; x = 25 * math.cos(j * TAU / 7 + .4); z = math.sin(math.pi * q); c.trail([(x + 1.6 * math.sin(u * 4 + q * 6 + j), 34 - 54 * q - 15 * u * z) for u in np.linspace(0, 1, 6)][::-1], .5, 2.2 * z, .9 * z, .4 * z)
    # ── 대회전 (5x5): 몸을 한 바퀴 도는 겹참격
    @fx('b_whirl', 196, 196, 14, .034, 'battle', .5, ss=2, k=1.25)
    def _(c, t, i):
        f = 1 - clamp((t - .4) / .6); h = ease(t / .7, 1.6); a1 = -1.2 + 2.1 * TAU * h
        for R, w, k, L in ((80, 22, 1., 4.4), (58, 13, .78, 3.6), (90, 5, .6, 3.4)): L = L * min(1, t * 4) * (.35 + .65 * f); c.moon(R, w * f ** .6 + .4, a1 - L, a1, k * f ** .4)
        return two(c, 'battle', 1.25, lambda e: (e.moon(80, 4.4 * f + .3, a1 - 2.6 * (.3 + .7 * f), a1, f ** .3), e.spark(80 * math.cos(a1), 80 * math.sin(a1), 12 * f, f ** .3, t * 6), burst(e, t, 14, 40, 94, 5, 1., f ** .3, 13, kind='spark')), WHT, 1.35)
    # ── 승천격: 아래에서 위로 솟구치는 초승달
    @fx('b_rise', 88, 144, 13, .034, 'battle', .55, oy=108, k=1.25)
    def _(c, t, i):
        c.at(0, 36); g = ease(t / .45, 1.8); f = 1 - clamp((t - .4) / .6); y = 4 - 78 * g
        for k, (W, b) in enumerate(((1., .42), (.68, .66), (.36, .95))): c.poly([(-17 * W * f, 8 - 30 * t), (0, 12 - 30 * t), (17 * W * f, 8 - 30 * t), (12 * W * f, y * .55), (0, y - 12), (-12 * W * f, y * .55)], b * f ** .4)
        c.at(0, 44, 0, 1, .38); c.ring(8 + 26 * ease(t), 2.4 * (1 - t) + .3, .9 * f)
        def d(e):
            e.at(0, 36); [e.line([(x, 6 - 40 * ease(t, 1.5) * k), (x, y * k)], 1.4 * f + .2, f ** .4) for x, k in ((-24, .62), (-14, .86), (13, .8), (25, .55)) if y * k < 4 - 40 * ease(t, 1.5) * k]; (t < .6) and e.spark(0, y - 8, 15 * (1 - t / .6) ** .6, 1)
        return two(c, 'battle', 1.25, d, WHT, 1.3)
    # ── 마력 갑주: 몸을 도는 마름모 판 (이어짐), 맞으면 튀는 빛
    @fx('b_plate', 32, 44, 6, .09, 'battle', .3, k=1.6)
    def _(c, t, i):
        P = [(0, -16), (9, -6), (7, 9), (0, 16), (-7, 9), (-9, -6)]; c.poly(P, .40); c.poly([(x * .62, y * .62) for x, y in P], .60); e = like(c); e.line(P, 1.1, .75, True); y = -18 + 36 * t; (abs(y) < 11) and e.line([(-6, y + 4), (6, y - 4)], 1.8, .95); return over(c.out('battle', 1.6), e.out(WHT, 1.5))
    @fx('b_guard', 84, 96, 9, .036, 'battle', .5, k=1.25)
    def _(c, t, i):
        f = 1 - t; k = 1 + .22 * ease(t); P = [(0, -40), (24, -18), (19, 22), (0, 42), (-19, 22), (-24, -18)]; c.poly([(x * k, y * k) for x, y in P], .22 * f); c.line([(x * k, y * k) for x, y in P], 2.2 * f + .4, .9 * f ** .5, True); c.line([(x * k * .72, y * k * .72) for x, y in P], .8, .6 * f, True); burst(c, t, 8, 18, 42, 4, .9, 1, 5, kind='spark')
    # ── 유성 강하 (5x5): 내리꽂힌 자리에서 갈라지는 빛금과 겹친 충격
    @fx('b_slam', 208, 208, 16, .035, 'battle', .45, ss=2, k=1.25)
    def _(c, t, i):
        f = 1 - t; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; n = nz(a * 5 + .7, r / 130 - t); R = 18 + 72 * ease(t, 2.3); c.field(np.clip(1 - np.abs(r - R) / (22 * f + 2), 0, 1) * sm(.22, .66, n) * f ** .4); (t < .3) and c.field(np.clip(1 - r / (48 * (1 - t / .4)), 0, 1) ** .6)
        def d(e):
            for j in range(9): b = j * TAU / 9 + .3 * RA(j, 3); L = (54 + 34 * RA(j, 4)) * ease(t / .3); e.line(bolt((10 * math.cos(b), 10 * math.sin(b)), (L * math.cos(b), L * math.sin(b)), j + 3, .13, 3), 3. * f ** .7 + .2, f ** .4)
            (t < .35) and e.spark(0, 0, 44 * (1 - t / .35), 1, .78, .14); burst(e, t, 12, 20, 96, 5, 1.1, 1, 25, kind='spark')
        return two(c, 'battle', 1.25, d, WHT, 1.35)
    # ── 난무의 한 대: 짧은 찌르기 자국 (셋)
    for s in range(3):
        @fx('b_jab%d' % s, 72, 72, 7, .03, 'battle', .55, k=1.25)
        def _(c, t, i, s=s):
            f = 1 - t; a = (-.55, .35, 1.25)[s]; L = 32 * ease(t / .3); p, q = math.cos(a), math.sin(a)
            for W, b in ((5., .55), (2.2, 1.)): c.poly([(p * L, q * L), (-q * W * f, p * W * f), (-p * L * .8, -q * L * .8), (q * W * f, -p * W * f)], b)
            c.ring(6 + 17 * ease(t), 1.4 * f + .3, .7 * f); c.spark(0, 0, 13 * f, 1, a)
    # ── 실린 마력이 터짐 / 몸을 도는 마력 알갱이 (이어짐)
    @fx('b_burst', 80, 80, 10, .034, 'battle', .6, k=1.25)
    def _(c, t, i):
        f = 1 - t; c.glow(0, 0, 32, .6 * f, 1.); c.ring(7 + 24 * ease(t), 3.2 * f + .3, .9 * f ** .5); c.star(0, 0, 25 * f ** .7, .8 * f ** .3, t * .8, 6, .36)
        return two(c, 'battle', 1.25, lambda e: (e.disc(0, 0, 8 * f, 1), burst(e, t, 9, 8, 36, 4, .9, 1, 4, kind='spark')), WHT, 1.35)
    @fx('b_mote', 28, 28, 6, .07, 'battle', .6, k=1.5)
    def _(c, t, i): z = .75 + .25 * math.sin(t * TAU); c.glow(0, 0, 12, .6, 1.); c.disc(0, 0, 4.4 * z, .7); c.spark(0, 0, 9.6 * z, .9, t * TAU / 4); c.disc(0, 0, 2.2, 1.)
