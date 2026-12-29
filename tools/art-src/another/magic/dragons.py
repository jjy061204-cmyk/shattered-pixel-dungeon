# 서부 쌍검술의 오의 '쌍룡 회천' (12-29, 사용자 요청: 다시 만들기) → effects/sword/wj_*(청룡)·wg_*(황룡)·w_fang(무는 순간). 코드는 effects/TwinDragons
#  위에서 본 용. +x가 나아가는 쪽. 머리·몸 마디·발·꼬리를 따로 찍어 게임에서 길을 따라 이어 붙임 (0~90도 17줄, 나머지는 뒤집음)
#  빛이 아니라 '몸'이라서 비치지 않게, 재질마다 두세 단의 평평한 빛깔 + 검정 40% 외곽선 한 겹 (원작 도트 방식)
from eng import *
PAL = dict(j=dict(dk='0f5866', md='1c8f98', lt='46c8be', hi='b8f8e6', mane='e8fffb', mane2='8fdce0', horn='f4ecd0', horn2='c4b48c', eye='ffd84a'),
           g=dict(dk='94500c', md='d08a18', lt='f4c03a', hi='fff0a8', mane='e4502c', mane2='a42c1c', horn='fff6e0', horn2='d8b888', eye='36e0d0'))
def paint(c, parts, line=.4):
    """parts: (빛깔, 그리는 함수)를 차례로 칠하고, 둘레에 반투명한 검은 선 한 겹"""
    o = np.zeros((c.h // 2, c.w // 2, 4), np.uint8); al = np.zeros(o.shape[:2], bool)
    for col, f in parts: e = like(c); f(e); m = e.level() > .47; o[m] = hx(col) + (255,); al |= m
    p = np.pad(al, 1); n = np.zeros_like(al)
    for dx in (0, 1, 2):
        for dy in (0, 1, 2): n |= p[dy:dy + al.shape[0], dx:dx + al.shape[1]]
    o[n & ~al] = (0, 0, 0, int(255 * line)); return o
def install(fx):
    both = (1, -1)
    def head(c, t, P):
        s = math.sin(t * TAU)
        def mane(e, k=1.): [e.poly([(-2, sg * (3 + 4 * j)), (-22 * k - 3 * (2 - j) - 2 * s * sg, sg * (4 + 8.5 * j + s)), (-6, sg * (8 + 4 * j))], 1) for sg in both for j in range(3)]; e.poly([(0, 5), (-30 * k, 2 * s), (0, -5)], 1)
        def skull(e): e.poly([(29, 2.6), (25, 6), (17, 6.4), (11, 10.5), (2, 11.5), (-7, 8), (-7, -8), (2, -11.5), (11, -10.5), (17, -6.4), (25, -6), (29, -2.6)], 1)
        def side(e): [e.poly([(25, sg * 6), (17, sg * 6.4), (11, sg * 10.5), (2, sg * 11.5), (-7, sg * 8), (-6, sg * 5), (3, sg * 7.5), (12, sg * 6.5), (20, sg * 3.4)], 1) for sg in both]
        def ridge(e): e.poly([(24, 0), (14, 2.6), (2, 3.4), (-7, 0), (2, -3.4), (14, -2.6)], 1)
        def horn(e): [(e.trail([(-1 - 27 * v, sg * (6 + 9 * v ** .8)) for v in np.linspace(0, 1, 9)], 2.6, 1.2, 1, 1), e.line([(-13, sg * 11), (-20, sg * 18)], 1.5, 1)) for sg in both]
        def beard(e): [e.trail([(25 + 3 * v - 34 * v * v, sg * (5 + 19 * v ** .75 + 2.4 * math.sin(v * 5 - t * TAU))) for v in np.linspace(0, 1, 12)], 1.1, .8, 1, 1) for sg in both]
        return paint(c, [(P['mane2'], lambda e: mane(e)), (P['mane'], lambda e: mane(e, .72)), (P['hi'], beard), (P['md'], skull), (P['dk'], side), (P['lt'], ridge), (P['horn2'], lambda e: (e.at(0, 0), horn(e))), (P['horn'], lambda e: [e.trail([(-2 - 20 * v, sg * (6 + 7 * v ** .8)) for v in np.linspace(0, 1, 7)], 1.2, .8, 1, 1) for sg in both]),
                         ('181018', lambda e: [e.disc(10, sg * 6.6, 3., 1) for sg in both]), (P['eye'], lambda e: [e.disc(11, sg * 6.4, 1.7, 1) for sg in both]), (P['hi'], lambda e: [e.disc(25, sg * 2.8, 1.2, 1) for sg in both])])
    def seg(c, P, R, claw=False):
        """마디 하나: 앞뒤로 이어지는 토막이라 외곽선은 옆구리에만. 등에는 갈기 가시, 뒤쪽 끝에 비늘 금"""
        def legs(e): [(e.line([(2, sg * R * .7), (-3, sg * (R + 6)), (5, sg * (R + 10))], 3., 1)) for sg in both]
        def toes(e): [e.line([(5, sg * (R + 10)), (5 + 7 * math.cos(a), sg * (R + 10 + 7 * math.sin(a)))], 1., 1) for sg in both for a in (-.5, .25, 1.)]
        L = 8.; tube = lambda k: (lambda e: e.poly([(L, R * k), (-L, R * k), (-L, -R * k), (L, -R * k)], 1))
        o = paint(c, [(P['dk'], tube(1.)), (P['md'], tube(.74)), (P['lt'], tube(.34)), (P['dk'], lambda e: [e.line([(-1, sg * R * .30), (-5, sg * R * .95)], 1., 1) for sg in both] if R > 5 else None), (P['mane'], lambda e: e.poly([(3, 0), (-5, R * .36), (-3, 0), (-5, -R * .36)], 1) if R > 5 else None)])
        u, w = c.grid(); q = c.ss * 2; w = w.reshape(c.h // 2, q, c.w // 2, q).mean((1, 3)); o[(np.abs(w) < R - .4) & (o[..., 3] < 200)] = 0
        return over(paint(c, [(P['dk'], legs), (P['horn'], toes)]), o) if claw else o
    def tail(c, t, P):
        s = 2.4 * math.sin(t * TAU); w = lambda e, k: [e.poly([(8, sg * 2), (-10 * k, sg * 9 * k + s), (-24 * k, sg * 5 * k + s), (-8 * k, sg * 2)], 1) for sg in both] + [e.poly([(8, 2.4), (-30 * k, 1.4 * s), (8, -2.4)], 1)]
        return paint(c, [(P['mane2'], lambda e: w(e, 1.)), (P['mane'], lambda e: w(e, .66)), (P['md'], lambda e: e.disc(7, 0, 3.4, 1))])
    for q, P in PAL.items():
        fx('w%s_head' % q, 96, 96, 4, .08, 'sea', 0., dirs=17)(lambda c, t, i, P=P: head(c, i / 4, P))
        for nm, R, cl in (('body', 8.4, 0), ('claw', 8.4, 1), ('mid', 6.6, 0), ('thin', 4.6, 0)): fx('w%s_%s' % (q, nm), 64, 64, 1, 1., 'sea', 0., dirs=17)(lambda c, t, i, P=P, R=R, cl=cl: seg(c, P, R, cl))
        fx('w%s_tail' % q, 72, 72, 4, .08, 'sea', 0., dirs=17)(lambda c, t, i, P=P: tail(c, i / 4, P))
    # 위아래에서 맞물리는 네 송곳니: 위는 청룡, 아래는 황룡
    @fx('w_fang', 92, 92, 12, .03, 'sea', .35)
    def _(c, t, i):
        g = ease(t / .30, 2.2); f = 1 - clamp((t - .42) / .58); y = 26 * (1 - g); o = None
        for sg, lad in ((-1, 'sea'), (1, 'gold')):
            e = like(c)
            for x in (-1, 1):
                X = (13 if sg < 0 else 7.5) * x; B, T_ = [], []                                             # 바깥으로 휜 송곳니
                for k in range(9): u = k / 8; w_ = 4.6 * (1 - u) ** .7 * f ** .4 + .3; cx = X + x * 7 * math.sin(math.pi * (1 - u) * .62) - x * 2.5 * u; cy = sg * (y + 25 * (1 - u) - 5); B.append((cx - w_, cy)); T_.append((cx + w_, cy))
                e.poly(B + T_[::-1], .62); e.poly([((p[0] * .72 + r[0] * .28), p[1]) for p, r in zip(B, T_)] + [((p[0] * .28 + r[0] * .72), p[1]) for p, r in zip(B, T_)][::-1], 1.)
            a = e.out(lad, 1.7); a[..., 3] = (a[..., 3] * f ** .7).astype(np.uint8); o = a if o is None else over(o, a)
        if t > .24: q = (t - .24) / .76; c.poly([(-42 * ease(q, 3), 0), (0, 4.2 * (1 - q)), (42 * ease(q, 3), 0), (0, -4.2 * (1 - q))], (1 - q) ** .4); burst(c, q, 10, 8, 42, 5, 1.5, .95, 33)
        return over(o, c.out('sea', 1.4))
