# 대마법사 이펙트 (12-29, 사용자 요청: 조건이 빡세니 녹픽던스러우면서도 화려하게) → effects/magic/g_*.png. 코드 effects/GrandFX.java
#  여러 학파의 빛깔이 한 그림에 들어가므로, 빛깔마다 따로 그려 겹친 그림(ndarray)을 돌려줌. ELEM 차례 = School 차례(배틀메이지 앞까지)
from eng import *
from circles import ngon, drawn, phase
ELEM = ('fire', 'ice', 'storm', 'earth', 'steel', 'wind', 'star', 'eclipse', 'water', 'luna', 'sol')
SPIN = (0, 8, 3, 9, 1, 10, 5, 2, 7, 4, 6)                               # 둥글게 놓을 때 비슷한 빛깔이 이웃하지 않게
def install(fx):
    D = math.radians
    def lay(c, *parts):
        """parts: (빛깔, 그리는 함수[, 짙기])를 차례로 겹침"""
        o = np.zeros((c.h // 2, c.w // 2, 4), np.uint8)
        for p in parts: e = like(c); p[1](e); o = over(o, e.out(p[0], p[2] if len(p) > 2 else 1.))
        return o
    # 원소 구슬: 줄마다 학파 하나 (게임에서는 turn(9 * 번호)로 고름)
    @fx('g_orb', 32, 32, 6, .08, 'grand', .75, k=1.4, dirs=11)
    def _(c, t, i):
        k = int(round(math.degrees(c.deg) / 9)); c.deg = 0; p = math.sin(TAU * t); c.glow(0, 0, 15, .75 + .2 * p, 1.1); c.disc(0, 0, 6.2, .5); c.disc(-.7, -.7, 4.4, .72); c.disc(-1.6, -1.8, 2., 1.); a = TAU * t; c.disc(*pol(8.6, a), 1.1, .9); c.disc(*pol(8.6, a + math.pi), .9, .7); return c.out(ELEM[k], 1.5)
    # 시전할 때 몸을 휘감아 오르는 여러 빛깔의 빛
    @fx('g_flare', 80, 104, 14, .034, 'grand', .3)
    def _(c, t, i):
        def helix(j): return lambda e: [e.disc(17 * math.cos(q * 6 + j * TAU / 5) * (1 - .35 * q), 34 - 74 * q, 1.5 * (1 - u) * f + .3, (.86 - .7 * u) * f) for u in np.linspace(0, .7, 9) for q in [ease(t * 1.15, 1.5) - u * .42] if 0 < q < 1]
        f = 1 - clamp((t - .6) / .4); return lay(c, *[(ELEM[(j * 3 + 1) % 11], helix(j), 1.5) for j in range(5)], ('grand', lambda e: (e.at(0, 36, 0, 1, .4), e.ring(8 + 24 * ease(t), 1.4 * f + .2, .8 * f), e.ring(4 + 15 * ease(t), .8, .55 * f), e.at())))
    # 구슬이 다 모임: 무지갯빛 고리가 퍼짐
    @fx('g_ready', 128, 128, 14, .036, 'grand', ss=3)
    def _(c, t, i):
        f = 1 - t; R = 12 + 44 * ease(t)
        def seg(j): return lambda e: (e.ring(R, 3.2 * f + .4, .95 * f ** .5, j * TAU / 11 + t, (j + 1.06) * TAU / 11 + t), e.spark(*pol(R + 7, (j + .5) * TAU / 11 + t), 5.5 * f, f ** .4))
        return lay(c, *[(ELEM[k], seg(j)) for j, k in enumerate(SPIN)], ('grand', lambda e: (e.spark(0, 0, 34 * math.sin(math.pi * clamp(t * 1.4)) + .1, 1., t * .6, .1), e.ring(R * .62, 1., .7 * f))))
    # 만상 붕괴의 마법진(일곱 칸): 열한 학파의 빛이 테두리에 하나씩 켜지고, 별이 두 겹으로 엇갈려 돎
    @fx('g_circle', 240, 240, 17, .05, 'grand', .75, ss=2, k=.95)
    def _(c, t, i):
        g = ease(t / .42, 1.5); f = 1 - clamp((t - .8) / .2); w = t * .8
        def base(e):
            e.glow(0, 0, 100, .3 * g * f, .6); e.ring(112, 1.6, .92 * f, w, w + TAU * g); e.ring(107, .6, .5 * f, -w, -w + TAU * g); e.ring(84, 1.1, .75 * f, -w, -w + TAU * g); e.ring(40 * g, 1., .7 * f, w, w + TAU); [glyph(e, j * 5 + 1, *pol(95.5, w * 1.2 + (j + .5) * TAU / 22), 3.2, w * 1.2 + (j + .5) * TAU / 22 + math.pi / 2, .8 * f, .8) for j in range(22) if j % 2 and j / 22 < g]
            x = e.T; e.at(0, 0, w); drawn(e, ngon(11, 84, step=4), .7, .5 * f, g); e.at(0, 0, -w * 1.6); drawn(e, ngon(5, 62, step=2), 1., .8 * f, g); e.ring(62, .6, .45 * f * g); e.at(); e.star(0, 0, 25 * g, .5 * f, -w * 2, 8, .55); e.spark(0, 0, 17 * g, f, w)
        def lamp(j): return lambda e: (e.disc(*pol(95.5, w * 1.2 + j * TAU / 11), 5.6 * clamp(g * 11 - j), .7 * f), e.disc(*pol(95.5, w * 1.2 + j * TAU / 11), 2.8 * clamp(g * 11 - j), f), e.line([pol(88, w * 1.2 + j * TAU / 11), pol(88 - 46 * clamp(g * 11 - j), w * 1.2 + j * TAU / 11)], 1., .55 * f))
        return lay(c, ('grand', base), *[(ELEM[k], lamp(j), 1.25) for j, k in enumerate(SPIN)])
    # 모여드는 빛: 여러 빛깔이 소용돌이치며 한 점으로
    @fx('g_core', 176, 176, 14, .036, 'grand', ss=2)
    def _(c, t, i):
        g = ease(t, 1.6)
        def arm(j): return lambda e: e.trail([pol((78 * (1 - g) + 6) * (1 + .5 * u) * min(1, .4 + t * 2), j * TAU / 11 + 5.2 * g - 1.15 * u) for u in np.linspace(0, 1, 9)], 3. * (.5 + .5 * t), .4, .95, .15)
        return lay(c, *[(ELEM[k], arm(j)) for j, k in enumerate(SPIN)], ('grand', lambda e: (e.glow(0, 0, 60, t, 1.2), e.disc(0, 0, 3 + 13 * g ** 2, .72), e.disc(0, 0, 1.5 + 8.5 * g ** 2, 1.), e.ring(24 + 26 * (1 - g), 1., .7 * t), e.spark(0, 0, 14 + 30 * g ** 3, .95 * g, t * 2, .1)), 1.3))
    # 터짐(일곱 칸): 흰 섬광 → 열한 빛깔의 꽃잎이 밀려 나가며 고리로 흩어짐
    @fx('g_collapse', 256, 256, 16, .042, 'grand', ss=2)
    def _(c, t, i):
        g = ease(t / .7, 2.4); f = 1 - clamp((t - .25) / .75); R = 116 * g; r = 116 * ease(clamp((t - .16) / .84), 1.7)
        def petal(j):                                                      # 학파마다 굵기와 길이가 다른 빛살 셋 (빈틈이 있어야 터지는 느낌이 남)
            def d(e):
                for m, (o, ln, wd) in enumerate(((0, 1., 1.), (.19, .80, .62), (-.2, .68, .5))):
                    a = (j + .5) * TAU / 11 + o + .22 * (RA(j, 5 + m) - .5) + .12 * g; ln *= .84 + .22 * RA(j, 9 + m); q1 = R * ln; q0 = min(q1, r * ln * 1.02); L = q1 - q0
                    if L < 1.5: e.spark(*pol(q1, a), 6 * f * wd + .5, .9 * f ** .3, a, .2); continue
                    p, q = math.cos(a), math.sin(a); T = lambda u, v: (u * p - v * q, u * q + v * p)
                    for k, b in ((1., .42), (.62, .66), (.3, .95)): w = 12.5 * wd * k * f ** .5 * min(1, L / 30); e.poly([T(q0 + L * .5 * (1 - k), 0), T(q0 + L * .66, w), T(q1 + 3 * k, 0), T(q0 + L * .66, -w)], b * f ** .35)
                e.spark(*pol(R * 1.02, (j + .5) * TAU / 11), 8 * f, f ** .3, 0, .15); [e.disc(*pol(R * (.45 + .5 * RA(j, 20 + m)) + 10, (j + RA(j, 30 + m)) * TAU / 11), 1.5 * f + .4, .9 * f ** .4) for m in range(3)]
            return d
        z = 1 - clamp(t / .42)
        return lay(c, *[(ELEM[k], petal(j), 1.15) for j, k in enumerate(SPIN)], ('grand', lambda e: (e.disc(0, 0, 62 * ease(t / .16) * z ** .6, .86 * min(1, z * 1.6)), e.disc(0, 0, 44 * ease(t / .16) * z ** .6, 1. * min(1, z * 1.8)), e.spark(0, 0, 118 * ease(t / .2) * z, 1., .2, .08), e.spark(0, 0, 74 * ease(t / .2) * z, 1., .98, .1), e.ring(R * .98, 1.6 * f + .3, .9 * f ** .5), e.ring(R * .55, 1., .5 * f), motes(e, t, 26, 100, 26, .9 * clamp(t * 3 - .6) * f ** .4, 7, 1.1))))
    # 원소 마법이 맞은 자리에 덧붙는 작은 고리 (흰 그림, 게임에서 학파 빛깔로 물듦)
    @fx('g_hit', 72, 72, 9, .032, 'aura', .9)
    def _(c, t, i): f = 1 - t; c.ring(8 + 22 * ease(t), 1.6 * f + .3, .9 * f ** .5); [c.spark(*pol(10 + 24 * ease(t), j * TAU / 6 + .4 + t), 6 * f, f ** .3, 0, .18) for j in range(6)]
