# 검성의 무극검 이펙트 (12-29, 사용자 요청: 조건이 빡세니 녹픽던스러우면서도 화려하게) → effects/sword/x_*.png. 코드 effects/SaintFX.java
#  빛깔 'saint': 새파란 하늘 → 옅은 금빛 → 흰빛. +x가 적 쪽. 좌표 두 단위 = 게임 도트 하나
from eng import *
LAD['saint'] = ['2c62c8', '4c8cec', '7cbcff', 'b4e0ff', 'fff0b8', 'ffffff']
def install(fx):
    D = math.radians
    def blade(c, L, w, b, x=0, y=0, a=0.):
        """빛의 검: 끝이 +x. 가운데 능선이 가장 밝고 아래쪽 날은 한 단 어두움"""
        p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); c.poly([T(L, 0), T(L - w * 1.5, w), T(-L * .42, w * .82), T(-L * .42, -w * .82), T(L - w * 1.5, -w)], .52 * b); c.poly([T(L, 0), T(L - w * 1.5, -w), T(-L * .42, -w * .82), T(-L * .42, 0)], .76 * b); c.line([T(L * .94, 0), T(-L * .4, 0)], .7, b)
    def grip(e, L, w, b, x=0, y=0, a=0.):
        p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); e.line([T(-L * .44, -w * 2.1), T(-L * .44, w * 2.1)], 1.7, .86 * b); e.line([T(-L * .46, 0), T(-L * .78, 0)], 1.5, .6 * b); e.disc(*T(-L * .84, 0), 1.5, .95 * b)
    # 떠 있는 검 · 날아가는 검(꼬리) · 등 뒤의 작은 검
    @fx('x_sword', 64, 64, 6, .09, 'saint', .55, k=1.35, dirs=17)
    def _(c, t, i): c.glow(2, 0, 22, .5, 1.3); blade(c, 23, 3.4, 1.); q = (i + .5) / 6; c.spark(-6 + 30 * q, 0, 5. * math.sin(math.pi * q), 1.); return two(c, 'saint', 1.35, lambda e: grip(e, 23, 3.4, 1.), 'hilt')
    @fx('x_dart', 88, 88, 3, .035, 'saint', .8, k=1.25, dirs=17)
    def _(c, t, i): c.trail([(16 - 56 * u, (1.2 if i % 2 else -1.2) * math.sin(u * 7)) for u in np.linspace(0, 1, 10)], 5.4, .4, .62, .1); [c.line([(6 - 9 * j - 3 * i, s * (5.4 + j)), (-12 - 9 * j - 3 * i, s * (5.4 + j))], .7, .5 - .12 * j) for s in (1, -1) for j in (0, 1)]; blade(c, 25, 3.6, 1., 10); c.spark(33, 0, 6 if i == 1 else 3.6, 1.); return two(c, 'saint', 1.25, lambda e: grip(e, 25, 3.6, 1., 10), 'hilt')
    @fx('x_mini', 40, 40, 6, .12, 'saint', .4, k=1.3, dirs=17)
    def _(c, t, i): blade(c, 14, 2.5, .92); q = (i + .5) / 6; c.spark(-4 + 18 * q, 0, 3.4 * math.sin(math.pi * q), 1.); return two(c, 'saint', 1.3, lambda e: grip(e, 14, 2.2, .95), 'hilt')
    # 평타: 두 겹의 초승달, 푸른 칼바람 뒤로 금빛 실선이 따라붙음
    def arc(c, t, i, z=1.):
        c.at(0, 0, 0, z); h = ease(t / .34, 1.6); q = clamp((t - .28) / .72); a0, a1 = D(-120), D(58); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * .82 * q ** 1.4
        c.moon(48, 15 * (1 - q) ** .6 + .3, e, s, 1 - .3 * q, tail=.2); c.moon(56, 2.6 * (1 - q) + .2, e + .12, s - .12, .8 * (1 - q) ** .5); c.moon(35, 2.2 * (1 - q) + .2, e + .2, s - .3, .55 * (1 - q) ** .5); (t < .45) and c.spark(*pol(48, s), 12 * (1 - t), 1., s)
        for j in range(7): a = a0 + (a1 - a0) * (.16 + .13 * j); u = clamp(t * 1.5 - .32 - .05 * j); (0 < u < 1) and c.spark(*pol(52 + 12 * u, a), 4.2 * (1 - u) ** .6, .95 * (1 - u) ** .4, a, .2)
    fx('x_arc', 132, 132, 9, .03, 'saint', dirs=9, mirror=True)(lambda c, t, i: arc(c, t, i)); fx('x_arcb', 176, 176, 10, .03, 'saint', dirs=9, mirror=True, ss=3)(lambda c, t, i: arc(c, t, i, 1.36))
    @fx('x_cut', 116, 116, 11, .03, 'saint', dirs=17)
    def _(c, t, i):
        f = 1 - clamp((t - .28) / .72); L = 54 * ease(t / .2); b = 46 * clamp((t - .4) / .6); c.poly([(-L + 2 * b, 0), (b, 4.6 * f), (L, 0), (b, -4.6 * f)], .60); c.line([(-L + 2 * b, 0), (L, 0)], 1.2, f ** .3); l = 24 * ease((t - .1) / .2) if t > .1 else 0; l and c.poly([(0, -l), (1.9 * f, 0), (0, l), (-1.9 * f, 0)], .85 * f ** .5)
        (.05 < t < .6) and c.spark(0, 0, 20 * (1 - (t - .05) / .55), 1., .4); burst(c, t, 8, 6, 36, 5, 1., .95, 21, kind='spark')
    # 심검·꽂히는 검의 명중: 고리와 네 갈래 별빛
    @fx('x_hit', 104, 104, 11, .032, 'saint')
    def _(c, t, i): f = 1 - t; c.glow(0, 0, 40, .9 * f, 1.2); c.spark(0, 0, 40 * ease(t / .25) * f ** .7, 1., 0, .11); c.spark(0, 0, 22 * f, .9, math.pi / 4, .14); c.ring(8 + 30 * ease(t), 2.2 * f + .3, .85 * f ** .6); (t > .15) and c.ring(4 + 22 * ease((t - .15) / .85), 1.1, .6 * f); burst(c, t, 10, 9, 46, 6, 1.3, 1., 31)
    @fx('x_land', 72, 52, 10, .034, 'saint', oy=34)
    def _(c, t, i): f = 1 - t; c.at(0, 8, 0, 1, .42); c.ring(6 + 25 * ease(t), 1.5 * f + .3, .9 * f ** .6); c.ring(3 + 15 * ease(t), .8, .6 * f); c.at(0, 6); burst(c, t, 9, 3, 30, 5, 1., 1., 13); (t < .4) and c.spark(0, 0, 18 * (1 - t / .4), 1.)
    # 튕겨 냄: 적 쪽에 뜨는 빛의 벽과 불티
    @fx('x_guard', 104, 104, 9, .03, 'saint', dirs=17)
    def _(c, t, i): f = 1 - t; [c.ring((21 + 13 * ease(t)) * (1 + .26 * j), (3.4 - 1.1 * j) * f + .3, (1. - .3 * j) * f ** .5, D(-64 + 12 * j), D(64 - 12 * j)) for j in (0, 1, 2)]; (t < .5) and c.spark(24, 0, 24 * (1 - t / .5), 1., 0, .12); [c.shard(*pol(24 + 24 * ease(t), D(a)), D(a), 7 * f, 1.3 * f, f ** .4) for a in (-70, -46, -24, 0, 24, 46, 70)]
    # 검막: 몸 둘레를 도는 세 갈래 칼바람이 고리로 닫힘
    @fx('x_ring', 136, 136, 14, .032, 'saint', ss=3)
    def _(c, t, i):
        c.at(0, 0, 0, 1, .86); f = 1 - clamp((t - .45) / .55); g = ease(t / .45, 1.6); [c.moon(54, 11 * f ** .7 + .2, j * TAU / 3 - 1.2 + t * 3.4, j * TAU / 3 - 1.2 + t * 3.4 + 2.05 * g, .96 * f ** .4) for j in range(3)]; c.ring(60, .9, .7 * f * g); c.ring(43, .7, .5 * f * g)
        for j in range(12): a = j * TAU / 12 - t * 1.2; (j / 12 < g) and c.line([pol(56, a), pol(62 + 3 * (j % 3 == 0), a)], 1., .9 * f)
        burst(c, clamp((t - .35) / .65), 14, 48, 66, 4., .9, .9 if t > .35 else 0, 17, kind='spark')
    # 파공참: 날아가는 거대한 검기 (적 쪽으로 볼록한 초승달)
    @fx('x_wave', 124, 124, 4, .04, 'saint', .9, k=1.12, dirs=17, ss=3)
    def _(c, t, i):
        for k, b in ((1., .40), (.72, .62), (.44, .84), (.2, 1.)):
            V = np.linspace(-1.12, 1.12, 21); O = [(-22 + 42 * math.cos(v), 41 * math.sin(v)) for v in V]; w = 21 * k; c.poly(O + [(-22 + (42 - w * math.cos(v / 1.12 * math.pi / 2) ** .8) * math.cos(v), 41 * math.sin(v)) for v in V[::-1]], b)
        [c.line([(-8 - 6 * abs(y) / 20 - 5 * ((i + j) % 3), y), (-34 - 8 * ((i * 2 + j) % 3), y * .93)], .9, .62 - .1 * (j % 2)) for j, y in enumerate((-30, -19, -8, 3, 14, 26))]; c.line([(-22 + 47 * math.cos(v), 45 * math.sin(v)) for v in np.linspace(-.8, .8, 12)], .7, .7 if i % 2 else .5); c.spark(20, 0, 9 if i % 2 else 6, 1.)
    #바닥에 남는 갈라진 빛줄기 한 토막 (칸마다 이어 붙임)
    @fx('x_rift', 60, 40, 16, .045, 'saint', .8, dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .35) / .65); g = ease(t / .12); P = [(-25, 0), (-15, 2.4), (-6, -2.2), (4, 1.8), (14, -1.9), (25, 0)]; P = [(x, y * 1.) for x, y in P]; c.line(P, 5.5 * f * g, .34 * f); c.line(P, 2.6 * f * g, .7 * f ** .5); c.line(P, 1.1, f ** .3 * g); [c.line([P[k], (P[k][0] + 6 * s * g, P[k][1] + s * 8 * g)], .8, .8 * f) for k, s in ((1, 1), (2, -1), (3, 1), (4, -1))]; motes(c, t, 5, 20, 12, .8 * f, 4, .8)
    # 일검개천: 솟구치는 빛기둥 (발치가 기준)
    @fx('x_pillar', 60, 176, 15, .034, 'saint', .9, oy=164, ss=3)
    def _(c, t, i):
        c.at(0, 76); g = ease(t / .16, 1.4); f = 1 - clamp((t - .3) / .7); H = 150 * g; w = (13 * f ** .8 + .6) * (1 + .3 * math.sin(math.pi * clamp(t / .3)))
        for k, b in ((1., .34), (.62, .6), (.34, .84), (.15, 1.)): W = w * k; c.poly([(-W, 0), (-W * .8, -H * .7), (0, -H - 6), (W * .8, -H * .7), (W, 0)], b * f ** .35)
        c.at(0, 76, 0, 1, .4); c.ring(10 + 16 * ease(t), 1.8 * f + .3, .9 * f ** .5); c.at(0, 76); [c.shard((-1) ** j * (6 + 15 * RA(j, 3)) * ease(t), -8 - 100 * RA(j, 5) * ease(t) - 8 * j * t, -math.pi / 2, 7 * f, 1.4 * f, .95 * f ** .4) for j in range(9)]
    @fx('x_great', 268, 52, 6, .05, 'saint', .8, k=1.1, ox=16, ss=3)
    def _(c, t, i):
        L = 240; c.at(16 - 134, 0)
        for k, b in ((1., .36), (.7, .58), (.4, .82), (.16, 1.)): w = 14 * k; c.poly([(8, -w * .7), (30, -w), (L - 44, -w), (L, 0), (L - 44, w), (30, w), (8, w * .7)], b)
        q = (i + .5) / 6; [c.spark(24 + (L - 50) * ((q + j / 4) % 1), (-1) ** j * 5, 7. * math.sin(math.pi * ((q + j / 4) % 1)), 1.) for j in range(4)]; c.line([(14, -19), (14, 19)], 3.6, .92); c.line([(-12, 0), (12, 0)], 3., .8); [c.line([(40 + 46 * j + 7 * (i % 3), s * 18), (66 + 46 * j + 7 * (i % 3), s * 17)], .8, .6) for j in range(4) for s in (1, -1)]
    # 만검귀종: 발밑에 그어지는 검의 원 — 두 고리와 바깥을 향한 검 열둘
    @fx('x_circle', 176, 176, 24, .036, 'saint', .8, k=.95, ss=2)
    def _(c, t, i):
        g = ease(t / .3, 1.6); f = 1 - clamp((t - .7) / .3); w = t * .9; c.ring(80, 1.3, .9 * f, w, w + TAU * g); c.ring(74, .6, .5 * f, -w, -w + TAU * g); c.ring(44, 1.1, .75 * f, -w, -w + TAU * g); c.ring(26 * g, .8, .6 * f)
        for j in range(12):
            if j / 12 > g: continue
            a = j * TAU / 12 + w * .5; L = 27 if j % 3 == 0 else 19; T = lambda u, v: (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)); r0 = 48; c.poly([T(r0 + L, 0), T(r0 + L - 6, 2.4), T(r0 + 4, 2.), T(r0 + 4, -2.), T(r0 + L - 6, -2.4)], .84 * f); c.line([T(r0 + 4, -4.6), T(r0 + 4, 4.6)], 1.1, .95 * f); c.line([T(r0, 0), T(r0 + 4, 0)], 1., .8 * f)
        c.star(0, 0, 24 * g, .55 * f, w * 2, 6, .5); c.spark(0, 0, 13 * g, .95 * f, w); (t > .6) and burst(c, (t - .6) / .4, 16, 66, 86, 3., .8, .9, 9, kind='spark')
