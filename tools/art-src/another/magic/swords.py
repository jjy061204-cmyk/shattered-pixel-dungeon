# 기사단장의 검술 다섯이 저마다 다르게 휘두르는 검격 (12-26, 사용자 요청) → effects/sword/<이름>.png. 실제 무기 그림은 코드(effects/SwordStyleFX)가 돌리고, 여기는 칼바람과 베인 자국만
#  +x가 적 쪽, 휘두르기(arc)는 영웅 몸이 가운데 · 자국(cut)은 적이 가운데. 북부 강철빛 · 남부 호박빛 · 동방 달빛 · 왕실 금빛 · 서부 바닷빛
from eng import *
def like(c): e = C(c.w, c.h, c.ss); e.deg, e.mir, e.z, e.o = c.deg, c.mir, c.z, c.o; return e
def install(fx):
    TAU = 2 * math.pi; D = math.radians
    def sweep(c, t, a0, a1, R, wd, h0=.42, tail=.75):
        """a0→a1로 휘두른 칼바람: 머리가 먼저 가고 꼬리가 따라가며 가늘어짐"""
        h = ease(t / h0, 1.7); q = clamp((t - .3) / .7); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * tail * q ** 1.4; c.moon(R, wd * (1 - q) ** .55 + .3, e, s, 1 - .35 * q); return h, q, s
    # ── 북부 제식: 또렷한 한 획과 나란한 가는 줄, 각 잡힌 자국
    def n_arc(c, t, i, z=1.):
        c.at(0, 0, 0, z); h, q, s = sweep(c, t, D(-112), D(38), 45, 13); c.moon(50, 2.6 * (1 - q), D(-104) + .5 * q, s - .14, .7 * (1 - q) ** .5); c.moon(29, 2.2 * (1 - q), D(-100) + .6 * q, s - .2, .5 * (1 - q) ** .5); (t < .5) and c.spark(45 * math.cos(s), 45 * math.sin(s), 9, 1, s)
    fx('n_arc', 124, 124, 9, .03, 'blade', dirs=9, mirror=True)(n_arc); fx('n_arcb', 156, 156, 9, .03, 'blade', dirs=9, mirror=True)(lambda c, t, i: n_arc(c, t, i, 1.3))
    @fx('n_thrust', 116, 116, 9, .03, 'blade', ox=22, oy=22, dirs=9)
    def _(c, t, i):
        c.at(36, 0); f = 1 - clamp((t - .3) / .7); L = 84 * ease(t / .3); b = 60 * clamp((t - .35) / .65); c.poly([(-36 + L, 0), (-36 + L * .7, 4.6 * f), (-36 + b, .4), (-36 + b, -.4), (-36 + L * .7, -4.6 * f)], .62); c.line([(-36 + b, 0), (-38 + L, 0)], 1.6 * f + .3, f ** .3)
        [c.line([(-30 + b + 6 * j, sg * (7 + 2 * j)), (-34 + L * .72, sg * (5 + j))], .8, .62 * f) for sg in (1, -1) for j in (0, 1)]; (.1 < t) and [c.ring(4 + 12 * ease(t) + 4 * j, .9, (.8 - .3 * j) * f, D(-62), D(62), -44 + L) for j in (0, 1)]
    @fx('n_cut', 92, 92, 9, .032, 'blade', dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .25) / .75); L = 42 * ease(t / .25); w = 4.6 * f; c.poly([(-L, 0), (0, w), (L, 0), (0, -w)], .6); c.poly([(-L, 0), (0, w * .42), (L, 0), (0, -w * .42)], 1); burst(c, t, 6, 4, 26, 6, .9, .95, 3)
    @fx('n_bash', 92, 92, 11, .032, 'blade', dirs=9)
    def _(c, t, i): f = 1 - t; [c.ring((9 + 26 * ease(t)) * (1 - .24 * j), 2.4 * f + .4, (.95 - .3 * j) * f ** .5, D(-75), D(75), -8) for j in (0, 1, 2)]; [c.line([pol(12 + 20 * ease(t), D(a)), pol(20 + 22 * ease(t), D(a))], 1.4, .9 * f) for a in (-48, -24, 0, 24, 48)]; c.spark(0, 0, 15 * f, 1); burst(c, t, 8, 8, 36, 4, 1.2, .9, 4)
    # ── 남부 쾌검: 실처럼 가는 줄이 겹겹이, 불티
    @fx('s_arc', 128, 128, 8, .024, 'amber', dirs=9, mirror=True)
    def _(c, t, i):
        for j, (R, wd, b) in enumerate(((46, 5., 1.), (41, 2.6, .78), (51, 1.8, .66), (34, 1.6, .5))): h = ease((t - j * .05) / .4, 1.6); q = clamp((t - .28 - .04 * j) / .7); c.moon(R, wd * (1 - q) ** .6 + .2, D(-70) + D(110) * q, D(-70) + D(134) * h, b * (1 - .5 * q), tail=.2)
        burst(c, t, 7, 30, 58, 4, .7, .95, 5, .6)
    @fx('s_cut', 104, 104, 8, .026, 'amber', dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .2) / .8); L = 49 * ease(t / .22); b = 40 * clamp((t - .4) / .6); c.poly([(-L + b, 0), (0, 2.5 * f), (L, 0), (0, -2.5 * f)], .66); c.line([(-L * .94 + b, 0), (L * .94, 0)], .9, f ** .3); [c.disc(-34 + 17 * j + 9 * t, (6 + 5 * t) * (1 if j % 2 else -1) * RA(j, 4) * 1.5, 1.1 * f + .2, .95 * f) for j in range(5)]
    @fx('s_thrust', 132, 132, 8, .028, 'amber', ox=22, oy=22, dirs=9)
    def _(c, t, i):
        c.at(44, 0); f = 1 - clamp((t - .3) / .7); L = 100 * ease(t / .28); b = 80 * clamp((t - .35) / .65)
        for j in range(3): y = (j - 1) * 8.5; l = L * (1 - .2 * abs(j - 1)); c.trail([(-44 + l - (l - b) * u, y * (.3 + .7 * u)) for u in np.linspace(0, 1, 8)], 2.2 if j == 1 else .8, .3, f ** .4 * (1 if j == 1 else .66), .1)
        c.spark(-44 + L, 0, 10 * f, 1)
    # ── 동방 발도: 면도날처럼 얇고 긴 초승달, 늦게 벌어지는 한 줄
    def e_arc(c, t, i, z=1.):
        c.at(0, 0, 0, z); h = ease(t / .2, 1.4); q = clamp((t - .3) / .7); a0, a1 = D(-128), D(72); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * .8 * q ** 1.6
        c.moon(66, 7.5 * (1 - q) ** .7 + .4, e, s, 1 - .3 * q, tail=.15); c.moon(66, 21 * (1 - q) ** .8, e + .1, s - .1, .34 * (1 - q), tail=.2); c.moon(72, 1.4, e + .25, s - .25, .6 * (1 - q)); c.moon(58, 1.2, e + .3, s - .35, .45 * (1 - q))
        for j in range(9): a = a0 + (a1 - a0) * (.12 + .1 * j); z = clamp(t * 1.5 - .3 - .04 * j); x, y = pol(66 + 5 * math.sin(j * 2) + 12 * z, a); (0 < z < 1) and c.shard(x, y + 8 * z, a + 2 * z + j, 4.4 * (1 - z) ** .4, 1.7 * (1 - z) ** .4, .92 * (1 - z) ** .3)          # 흩날리는 꽃잎
    fx('e_arc', 136, 136, 12, .028, 'moon', dirs=9, mirror=True)(lambda c, t, i: e_arc(c, t, i, .76)); fx('e_arcb', 224, 224, 12, .028, 'moon', dirs=9, mirror=True, ss=2)(lambda c, t, i: e_arc(c, t, i, 1.32))
    def e_line(c, t, i, z=1.):
        c.at(0, 0, 0, z, 1. if z == 1 else .85)
        L = 80 * ease(t / .1); o = 5.6 * math.sin(math.pi * clamp((t - .24) / .76)) ** .7 if t > .24 else 0; f = 1 - clamp((t - .5) / .5)                       # 먼저 실선 하나, 한 박자 뒤 벌어짐
        if o: c.poly([(-L, 0), (0, o), (L, 0), (0, -o)], .34 * f + .1); [c.line([(-L, 0), (-L * .4, sg * o * .72), (L * .4, sg * o * .72), (L, 0)], .8, .92 * f) for sg in (1, -1)]
        c.line([(-L, 0), (L, 0)], 1.5 * f + .2, f ** .4); (.2 < t) and burst(c, (t - .2) / .8, 9, 5, 21, 4, 1.4, .95, 15); (.18 < t < .5) and c.spark(L * .5, 0, 11 * (1 - (t - .18) / .32), 1)
    fx('e_line', 168, 168, 14, .03, 'moon', dirs=17)(e_line); fx('e_lines', 104, 104, 14, .03, 'moon', dirs=17)(lambda c, t, i: e_line(c, t, i, .58))
    @fx('e_draw', 40, 40, 7, .03, 'moon')
    def _(c, t, i): z = math.sin(math.pi * t); c.spark(0, 0, 17 * z, 1, .3 + t, .11); c.ring(4 + 9 * t, .7, .7 * (1 - t)); c.glow(0, 0, 14, .6 * z)
    @fx('e_void', 216, 216, 16, .034, 'moon', .5, k=1.5, ss=2, dirs=17)
    def _(c, t, i):
        L = 102 * ease(t / .14); o = 13 * math.sin(math.pi * clamp((t - .2) / .8)) ** .55 if t > .2 else .8; f = 1 - clamp((t - .62) / .38)                         # 허공이 갈라져 어둠이 벌어짐
        N = 22; X = np.linspace(-1, 1, N); J = lambda k, sg: sg * o * (1 - X[k] ** 2) ** .8 * (.72 + .5 * RA(k, 3 + sg)); up = [(X[k] * L, J(k, -1)) for k in range(N)]; dn = [(X[k] * L, J(k, 1)) for k in range(N)]
        c.line(up, 3.4 * f + .3, .42 * f); c.line(dn, 3.4 * f + .3, .42 * f); c.line(up, 1.2, f ** .4); c.line(dn, 1.2, f ** .4); burst(c, clamp(t * 1.2 - .2), 14, 8, 44, 6, 1.6, .95 if t > .17 else 0, 21); [c.line([(x, -o), (x + 4, -o - 13 * RA(j, 1))], .8, .7 * f) for j, x in enumerate((-60, -28, 14, 50))]
        if o < 2: return None
        a = c.out('moon'); e = like(c); e.poly(up + dn[::-1], 1.); m = e.level() > .5; d = np.zeros_like(a); d[m] = (14, 6, 30, int(235 * f)); st = like(c); [st.spark(X[k] * L * .9, o * .5 * (RA(k, 9) - .5), 3, .95 * f) for k in range(2, N - 2, 3)]; return over(over(d, a), st.out('moon'))
    # ── 왕실 근위: 무거운 금빛 큰 획, 문장이 박힘
    def r_arc(c, t, i, z=1.):
        c.at(0, 0, 0, z); h, q, s = sweep(c, t, D(-118), D(46), 52, 21, .34, .8); c.moon(58, 3.6 * (1 - q), D(-112) + .5 * q, s - .1, .85 * (1 - q) ** .5); c.moon(33, 3.4 * (1 - q), D(-104) + .6 * q, s - .16, .6 * (1 - q) ** .5); (t < .45) and c.spark(53 * math.cos(s), 53 * math.sin(s), 12, 1, s)
        [c.disc(*pol(60 + 7 * RA(j) * t * 2, D(-100) + D(140) * j / 9), 1.3 * (1 - q), .95 * (1 - q)) for j in range(9) if D(-100) + D(140) * j / 9 < s]
    fx('r_arc', 148, 148, 11, .032, 'gold', dirs=9, mirror=True)(r_arc); fx('r_arcb', 188, 188, 11, .032, 'gold', dirs=9, mirror=True, ss=2)(lambda c, t, i: r_arc(c, t, i, 1.28))
    def crest(c, r, b, g=1.):
        """방패 문장: 테두리 둘과 십자 검"""
        P = [(-r, -r * .92), (0, -r * 1.12), (r, -r * .92), (r * .94, r * .1), (r * .55, r * .82), (0, r * 1.24), (-r * .55, r * .82), (-r * .94, r * .1)]; c.poly(P, .2 * b); c.line(P, 1.5, b, True); c.line([(x * .8, y * .8) for x, y in P], .7, .6 * b, True)
        c.poly([(0, r * .86 * g), (-1.9, -r * .3), (0, -r * .74 * g), (1.9, -r * .3)], b); (r > 16) and c.line([(-r * .42 * g, -r * .22), (r * .42 * g, -r * .22)], 1.6, b); c.disc(0, -r * .22, 1.9, b)
    @fx('r_hit', 104, 104, 13, .034, 'gold')
    def _(c, t, i): f = 1 - clamp((t - .4) / .6); z = 1.5 - .5 * ease(t / .22); c.at(0, 0, 0, z); crest(c, 19, f ** .5); c.at(); c.glow(0, 0, 40, .5 * f); [c.line([pol(27 + 6 * t, a), pol(27 + 20 * ease(t), a)], 1.2, .8 * (1 - t)) for a in [D(22.5 + 45 * j) for j in range(8)]]; c.ring(25 + 22 * ease(t), 1.6 * (1 - t) + .3, .8 * (1 - t)); (t < .3) and c.spark(0, 0, 30 * (1 - t / .3), 1, math.pi / 4)
    @fx('r_cut', 92, 92, 9, .032, 'gold', dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .25) / .75); L = 42 * ease(t / .25); w = 7.5 * f; c.poly([(-L, 0), (0, w), (L, 0), (0, -w)], .56); c.poly([(-L, 0), (0, w * .5), (L, 0), (0, -w * .5)], .86); c.line([(-L * .8, 0), (L * .8, 0)], 1.2, f ** .3); burst(c, t, 8, 5, 26, 5, 1.3, .95, 7)
    @fx('r_oath', 104, 112, 18, .038, 'gold')
    def _(c, t, i): f = 1 - clamp((t - .7) / .3); g = ease(t / .35); w = clamp(1 - abs(t - .5) * 7); c.at(0, -2, 0, 1.6 - .6 * g); crest(c, 32, (.7 + .3 * w) * g * f, g); c.at(0, 42, 0, 1, .38); c.ring(38 * g, 1.2, .85 * f, t * 2, t * 2 + 5.6); c.at(); c.glow(0, 0, 44, .4 * f * g); motes(c, t, 10, 36, 30, .95 * f, 41)
    @fx('r_wall', 136, 136, 20, .038, 'gold')
    def _(c, t, i):
        f = 1 - clamp((t - .7) / .3); g = ease(t / .4)                                       # 둘레에 늘어서는 방패 여덟
        for j in range(8): on = clamp(g * 10 - j * 1.1); a = -math.pi / 2 + j * TAU / 8; x, y = pol(50 + 16 * (1 - on), a); c.at(x, y, 0, .42 + .2 * (1 - on)); (on > .05) and crest(c, 27, on * f * (.8 + .2 * math.sin(t * 14 - j)))
        c.at(); c.ring(50 * g, .8, .6 * f); c.ring(64 * ease(t), 1.4 * (1 - t), .7 * (1 - t)); c.glow(0, 0, 60, .3 * f * g)
    # ── 서부 쌍검: 짧고 두툼한 물결 같은 획, 날 끝에서 튀는 물방울 (12-26)
    def drops(c, t, n, R, a0, a1, seed):
        for j in range(n): u = (j + RA(j, seed)) / n; z = clamp(t * 1.7 - u * .5); a = a0 + (a1 - a0) * u; r = R + 15 * ease(z) * (.5 + RA(j, seed + 1)); (0 < z < 1) and c.disc(r * math.cos(a), r * math.sin(a) + 9 * z * z, (1.7 - .8 * RA(j, seed + 2)) * (1 - z) ** .5 + .3, .95 * (1 - z) ** .4)
    @fx('t_arc', 124, 124, 9, .028, 'sea', dirs=9, mirror=True)
    def _(c, t, i):
        h, q, s = sweep(c, t, D(-108), D(44), 44, 14, .36, .82); c.moon(52, 2.4 * (1 - q), D(-92) + .7 * q, s - .22, .8 * (1 - q) ** .5); c.moon(35, 4.6 * (1 - q), D(-88) + .8 * q, s - .3, .5 * (1 - q) ** .5, tail=.1); (t < .45) and c.spark(45 * math.cos(s), 45 * math.sin(s), 9, 1, s); drops(c, t, 7, 46, D(-90), D(36), 3)
    @fx('t_cut', 92, 92, 9, .03, 'sea', dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .25) / .75); L = 42 * ease(t / .25); w = 5.4 * f; P = [(L * u, 3.2 * math.sin(math.pi * u) * f - w * (1 - abs(u)) ** .8) for u in np.linspace(-1, 1, 15)]; Q = [(L * u, 3.2 * math.sin(math.pi * u) * f + w * (1 - abs(u)) ** .8) for u in np.linspace(-1, 1, 15)]; c.poly(P + Q[::-1], .56); c.line([(L * .92 * u, 3.2 * math.sin(math.pi * u * .92) * f) for u in np.linspace(-1, 1, 15)], 1.6 * f + .3, f ** .3); burst(c, t, 6, 5, 25, 4, 1.2, .95, 23, kind='disc')
    @fx('t_cross', 116, 116, 12, .03, 'sea', dirs=17)
    def _(c, t, i):
        f = 1 - clamp((t - .34) / .66); o = 1 + .22 * ease(t)
        for sg in (1, -1): c.at(0, 0, sg * D(47)); L = 50 * ease((t - (.0 if sg > 0 else .05)) / .2); w = 6.4 * f; c.poly([(-L, 0), (0, w), (L, 0), (0, -w)], .5); c.poly([(-L, 0), (0, w * .45), (L, 0), (0, -w * .45)], .94); c.line([(-L * .8, sg * 6.5 * o), (L * .7, sg * 6.5 * o)], .8, .55 * f)
        c.at(); (t < .55) and c.spark(0, 0, 24 * (1 - t / .55), 1, D(45)); c.ring(8 + 24 * ease(t), 1.3 * (1 - t) + .3, .7 * (1 - t) ** .7, D(-60), D(60)); c.ring(8 + 24 * ease(t), 1.3 * (1 - t) + .3, .7 * (1 - t) ** .7, D(120), D(240)); burst(c, t, 11, 7, 44, 5, 1.5, .95, 31, kind='disc')
    @fx('t_spin', 148, 148, 13, .032, 'sea', ss=3)
    def _(c, t, i):
        h = ease(t / .7, 1.4); q = clamp((t - .42) / .58)                                # 두 갈래 칼바람이 마주 보고 한 바퀴
        for k in (0, 1): a0 = D(-90) + k * math.pi; s = a0 + D(400) * h; e = max(a0, s - D(165) * (1 - q * .85)); c.moon(56, 15 * (1 - q) ** .6 + .3, e, s, 1 - .35 * q); c.moon(64, 2.6 * (1 - q), e + .3, s - .2, .75 * (1 - q) ** .5); c.moon(39, 3.4 * (1 - q), e + .4, s - .3, .5 * (1 - q) ** .5); (t < .7) and c.spark(56 * math.cos(s), 56 * math.sin(s), 9, 1, s); drops(c, clamp(t * 1.1), 6, 58, a0, a0 + math.pi, 41 + k)
    @fx('t_wheel', 44, 44, 6, .028, 'sea')
    def _(c, t, i): f = 1 - t; [c.moon(17, 5.5 * f + .3, D(a) + t * 2, D(a + 130) + t * 2, .62 * f ** .6) for a in (0, 180)]

