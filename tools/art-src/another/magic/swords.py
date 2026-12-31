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
    # ── 무심의 일격: 붓 한 획으로 그은 원(일원상) → 한 줄에 둘로 어긋남 (12-29, 사용자 요청: 특색 있게)
    INK, WASH = (16, 9, 32), (104, 78, 172)
    ink = lambda m, col, al: np.where(m[..., None], np.array(col + (int(255 * al),), np.uint8), np.zeros(4, np.uint8)).astype(np.uint8)
    def rim(m): p = np.pad(m, 1); return (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m
    def enso(w, h, p):
        """p(0~1)까지 그은 원. 먹이 듬뿍 묻어 시작해 끝에서 갈필로 갈라짐 → 도트 하나 = 칸 하나인 (먹, 옅은 먹) 판"""
        Y, X = np.mgrid[0:h // 2, 0:w // 2]; u, v = X + .5 - w / 4, Y + .5 - h / 4; r = np.hypot(u, v) + 1e-3; q = ((np.arctan2(v, u) - D(118)) / TAU) % 1 / .955
        R = 18.2 + 1.9 * q + .7 * np.sin(q * 9); wd = 2.1 + 1.5 * np.sin(np.pi * np.minimum(1, q * 1.5 + .12)) - 1.5 * q ** 3; d = np.abs(r - R); on = (q < p) & (q < 1)
        wd = np.where(q < .05, wd * np.sqrt(np.clip(q / .05, .12, 1)), wd); s_ = (r - R) / np.maximum(wd, .6); hair = .5 + .5 * np.sin(s_ * 5.2 + 1.4 * np.sin(q * 11)); dry = (hair < np.clip((q - .42) * 1.5, 0, .7)) & (np.sin(q * 46 + s_ * 3) > -.35 - q * .5); m = on & (d < wd); return m & ~dry, m & dry
    def brush(m, w, g=1., hi=1.):
        """먹에 달빛 테두리: 왼쪽 위는 밝게, 아래는 옅게"""
        o = over(ink(w & ~m, WASH, .5 * g), ink(m, INK, .93 * g)); e = rim(m | w); Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]]; up = (X - m.shape[1] / 2) + (Y - m.shape[0] / 2) * 1.4 < 0
        return over(over(o, ink(e & ~up, hx(LAD['moon'][1]), .22 * g * hi)), ink(e & up, hx(LAD['moon'][3]), .6 * g * hi))
    @fx('e_enso', 104, 104, 11, .03, 'moon', 0.)
    def _(c, t, i):
        p = 1.02 * ease((i + 1) / 10, 1.5); a = brush(*enso(c.w, c.h, p)); (i < 9) and c.spark(*pol(38 + 3.6 * p, D(118) + TAU * .955 * min(1, p)), 6, .95, t * 3); return over(a, c.out('moon'))
    CUT_A = D(-34)
    @fx('e_mushin', 200, 152, 22, .036, 'moon', .35)
    def _(c, t, i):
        H, W = c.h // 2, c.w // 2; m, w = enso(c.w, c.h, 1.02); Y, X = np.mgrid[0:H, 0:W]; u, v = X + .5 - W / 2, Y + .5 - H / 2; k, z = math.cos(CUT_A), math.sin(CUT_A); up = -u * z + v * k < 0
        g = ease((t - .39) / .5, 2.8); mm, ww = np.zeros_like(m), np.zeros_like(w); fall = clamp((t - .62) / .36); die = NZ[(Y * 9) % 256, (X * 9) % 256] < fall * 1.05                      # 한 줄이 먼저 지나가고, 칼을 다 꽂은 순간(t=.39)에야 두 쪽이 줄을 따라 미끄러짐
        for half, sg in ((up, 1), (~up, -1)):
            dx, dy = int(round(sg * (9. * g * k + 1.8 * g * z))), int(round(sg * (9. * g * z - 1.8 * g * k)))
            for src, dst in ((m & half, mm), (w & half, ww)): ys, xs = np.nonzero(src); ys, xs = ys + dy, xs + dx; o = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W); dst[ys[o], xs[o]] = True
        a = brush(mm, ww, 1. - .3 * fall, 1 - .7 * fall); a[die] = 0; T = lambda s_, n_: (s_ * k - n_ * z, s_ * z + n_ * k)
        e = like(c); L = 88 * ease((i + 1) / 2.4); b = 88 * clamp((t - .30) / .32) ** 1.3; f = 1 - clamp((t - .12) / .42); e.poly([T(-L + 2 * b, 0), T(b, 2.9 * f), T(L, 0), T(b, -2.9 * f)], .7 * f ** .4); (b < 80) and e.line([T(-L + 2 * b, 0), T(L, 0)], 1.1, f ** .25); (t < .24) and e.spark(*T(L * .5, 0), 15 * (1 - t / .24), 1, CUT_A)
        dr = np.zeros_like(m)                                                                              # 줄을 따라 튀는 먹 방울
        for j in range(12):
            sg = 1 if j % 2 else -1; q = clamp((t - .38 - .008 * j) / .5)
            if 0 < q < 1: x, y = T(sg * (16 + (46 + 30 * RA(j, 61)) * ease(q, 2.2)), (RA(j, 62) - .5) * 26 * (.4 + q)); y += 20 * q * q; r_ = (2.1 if j % 3 == 0 else 1.2) * (1 - q) ** .5; dr |= (u - x / 2) ** 2 + (v - y / 2) ** 2 < r_ * r_
        lo = np.roll(dr, 1, 0) & dr; return over(over(over(a, ink(dr, WASH, .9)), ink(lo, INK, .95)), e.out('moon'))
    # 발밑의 잔잔한 파문
    @fx('e_ripple', 116, 52, 15, .04, 'moon', .3)
    def _(c, t, i): c.at(0, 0, 0, 1, .42); [c.ring(6 + 48 * ease(clamp(t * 1.25 - .22 * j), 1.6), 1., .62 * (1 - clamp(t * 1.25 - .22 * j)) ** .8) for j in (0, 1) if t * 1.25 > .22 * j]
    # ── 무월참: 이지러져 사라지는 달
    @fx('u_moon', 76, 76, 15, .028, 'luna', 0.)
    def _(c, t, i):
        Y, X = np.mgrid[0:c.h // 2, 0:c.w // 2]; u, v = X + .5 - c.w / 4, Y + .5 - c.h / 4; r = np.hypot(u, v); R = 13.4; g = clamp(t / .16); f = 1 - clamp((t - .84) / .16); o = np.zeros((c.h // 2, c.w // 2, 4), np.uint8); disc = r < R
        ph = 1 - 2 * clamp((t - .14) / .62) ** 1.15; edge = ph * np.sqrt(np.maximum(0, R * R - v * v)); lit = disc & (u < edge)                                                             # 오른쪽부터 어두워짐
        sea = ((u + 4) ** 2 + (v + 3) ** 2 < 13) | ((u - 3) ** 2 + (v - 4) ** 2 < 9) | ((u + 5) ** 2 + (v - 5) ** 2 < 4) | ((u - 5) ** 2 + (v + 5) ** 2 < 5); L = LAD['luna']; o = over(o, ink(disc, INK, .86 * g * f)); o = over(o, ink(lit, (222, 220, 236), .95 * g * f)); o = over(o, ink(lit & sea, (186, 184, 214), .95 * g * f)); o = over(o, ink(lit & (r > R - 1.3) & (u + v < 0), hx(L[5]), .95 * g * f)); o = over(o, ink(lit & (u > edge - 1.6) & (ph < .96), (142, 130, 190), .95 * g * f))
        o = over(o, ink(rim(disc), hx(LAD['moon'][2 if t < .76 else 4]), (.45 if t < .76 else .85) * g * f)); (t < .7) and c.glow(0, 0, 37, .8 * g * (1 - t / .7), .9); return over(c.out('luna'), o)
    # 앞의 네 칸을 가르는 검은 그믐달 (120도, 영웅이 (ox, oy))
    @fx('u_night', 288, 288, 13, .036, 'moon', .3, ox=134, oy=134, ss=2, dirs=9)
    def _(c, t, i):
        u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u); h = ease((i + 1) / 3.2, 1.5); q = clamp((t - .30) / .70); A = D(62); s = -A + 2 * A * h; b = -A + 2 * A * .9 * q ** 1.7; k = np.clip((a - b) / max(.05, s - b), 0, 1); on = (a > b) & (a < s)
        R1 = 142.; th = 74 * np.sin(np.pi * np.clip(k ** .8 * .97 + .015, 0, 1)) ** 1.15 * (1 - q) ** .85; n = nz(a * .9 + .1, r / 120 - t * .35); body = on & (r < R1) & (r > R1 - th * (.86 + .26 * n)); c.field(body * .9); m = c.level() > .5
        e = like(c); O = lambda d_, a0, a1, w_, b_: e.ring(R1 - d_, w_, b_, a0, a1); (s - b > .06) and (O(0, b, s, 3.6 * (1 - q) + .5, (1 - q) ** .35), O(-7, b + .12, s - .1, .8, .55 * (1 - q)))
        [e.ring(rr, .9, .62 * (1 - q) ** .7, -A * .86 + 2 * A * .86 * clamp(q * 1.5), -A * .86 + 2 * A * .86 * ease((i + 1 - j) / 3.4, 1.5)) for j, rr in ((0, 92), (1, 58), (2, 30)) if i + 1 > j]          # 안쪽까지 갈랐다는 가는 줄 셋
        for j in range(11):                                                                                 # 검은 달 속의 별
            aa = -A * .86 + 2 * A * .86 * (j + .5 * RA(j, 71)) / 11; kk = (aa - b) / max(.05, s - b)
            if .08 < kk < .92 and (s - b) > .1: e.spark(*pol(R1 - 10 - 40 * RA(j, 72) * math.sin(math.pi * kk) * (1 - q), aa), 4.4 if (i + j) % 4 else 6.4, .95 * (1 - q) ** .4)
        (i < 3) and e.spark(R1 * math.cos(s), R1 * math.sin(s), 18, 1, s); return over(over(ink(m, INK, .88 * (1 - .45 * q)), ink(rim(m), hx(LAD['moon'][0]), .4 * (1 - q))), e.out('moon'))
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
    # 방패의 서약: 몸 둘레를 도는 작은 방패 (12-31) — 장마다 옆을 보는 좁은 방패에서 앞을 보는 방패로, 넘기는 것은 WardFX. 깨질 때는 r_chip
    WARD = ('Yy|Yb|Yb|Yb|Yb|yb|.o', 'Yyo|Ybo|Ywo|Ybo|Ybo|yBo|.o.', 'YYYyo|YbwBo|Ywwwo|YbwBo|yBwBo|.yBo.|..o..', 'YYYYyo|YbbwBo|Ybwwwo|YbbwBo|ybbwBo|.ybBo.|..oo..', 'YYYYYyo|YbbwbBo|YbwwwBo|YbbwbBo|ybbwbBo|.ybwBo.|..yBo..|...o...')
    WC = dict(Y=(255, 232, 140), y=(244, 190, 70), o=(176, 108, 30), b=(70, 104, 190), B=(46, 70, 142), w=(236, 240, 252))
    @fx('r_ward', 32, 32, 5, .1, 'gold', 0.)
    def _(c, t, i):                                                                          # 손도트: 푸른 바탕에 흰 십자, 금 테두리 (1배)
        o = np.zeros((16, 16, 4), np.uint8); L = WARD[i].split('|'); x0, y0 = 8 - (len(L[0]) + 1) // 2, 8 - (len(L) + 1) // 2
        for y, r in enumerate(L):
            for x, ch in enumerate(r):
                if ch in WC: o[y0 + y, x0 + x] = WC[ch] + (235,)
        return o
    @fx('r_chip', 48, 48, 7, .034, 'gold')
    def _(c, t, i): f = 1 - t; burst(c, t, 6, 3, 17, 4.5, 2., .95, 61); (t < .3) and c.spark(0, 0, 11 * (1 - t / .3), 1)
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

