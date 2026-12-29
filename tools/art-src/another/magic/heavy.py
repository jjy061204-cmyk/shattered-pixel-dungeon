# 변경 중검술과 오러 블레이드·오의 (12-29, 사용자 요청) → effects/sword/h_*·u_*·r_judge
#  h_ 변경 중검술: 두껍고 느린 획과 튀는 돌가루 (쇳빛 흙빛). u_ 오러: 희게 찍고 게임에서 검술 빛깔로 물들임(SheetFX.hardlight). r_judge: 왕실의 오의, 하늘에서 내리꽂히는 금빛 검
from eng import *
import eng
eng.LAD['clod'] = ['54382a', '7e5840', 'ac8058', 'd2a87a', 'ecd2a8', 'fff6e2']
eng.LAD['aura'] = ['848484', 'a2a2a2', 'c0c0c0', 'dadada', 'efefef', 'ffffff']
TAU = 2 * math.pi; D = math.radians
def like(c): e = C(c.w, c.h, c.ss); e.deg, e.mir, e.z, e.o = c.deg, c.mir, c.z, c.o; return e
def chunk(e, x, y, r, a, b, seed):
    """모난 돌조각"""
    e.poly([(x + r * (.72 + .4 * RA(j, seed)) * math.cos(a + j * TAU / 5), y + r * (.72 + .4 * RA(j, seed)) * math.sin(a + j * TAU / 5)) for j in range(5)], b); e.poly([(x + r * .6 * math.cos(a + j * TAU / 5 + 3.6) - r * .1, y + r * .5 * math.sin(a + j * TAU / 5 + 3.6) - r * .2) for j in range(3)], min(1., b * 1.5))
def hop(e, t, n, R, up, r, seed, a0=0., a1=TAU, sq=.5, y0=0., b=.62):
    """튀어 올랐다 떨어지는 돌조각들"""
    for j in range(n):
        a = a0 + (a1 - a0) * (j + .7 * RA(j, seed)) / n; k = .5 + .5 * RA(j, seed + 1); q = clamp(t * 1.15 - .12 * RA(j, seed + 2)); d = R * k * ease(q, 1.6); h = up * k * 4 * q * (1 - q)
        (0 < q < 1) and chunk(e, d * math.cos(a), y0 + d * math.sin(a) * sq - h, r * (1 - .5 * RA(j, seed + 4)) * (1 - q) ** .3, a + 5 * q, b * (1 - q) ** .2, seed + j)
def install(fx, sword, hilt):
    # ── 변경 중검: 폭이 넓은 획이 천천히 밀고 나가고, 끝에서 흙과 쇳가루가 튐
    def h_arc(c, t, i, z=1.):
        c.at(0, 0, 0, z); h = ease(t / .42, 1.3); q = clamp((t - .36) / .64); a0, a1 = D(-124), D(48); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * .7 * q ** 1.3
        c.moon(52, 30 * (1 - q) ** .5 + .4, e, s, 1 - .4 * q, tail=.28); c.moon(59, 4.2 * (1 - q), e + .2, s - .1, .9 * (1 - q) ** .5); c.moon(24, 4 * (1 - q), e + .35, s - .2, .55 * (1 - q) ** .5)
        (t < .5) and c.spark(54 * math.cos(s), 54 * math.sin(s), 10, 1, s); b = like(c); b.at(0, 0, 0, z)
        for j in range(9): u = (j + RA(j, 3)) / 9; p = clamp(t * 1.5 - u * .42); a = a0 + (a1 - a0) * u; r = 52 + 22 * ease(p) * (.5 + RA(j, 4)); (0 < p < 1) and chunk(b, r * math.cos(a), r * math.sin(a) + 12 * p * p, (3.6 - 1.4 * RA(j, 5)) * (1 - p) ** .4, a + 4 * p, .7 * (1 - p) ** .3, j)
        return over(c.out('clod', 1.15), b.out('rock', 1., True))
    fx('h_arc', 160, 160, 12, .034, 'clod', dirs=9, mirror=True, k=1.15)(h_arc); fx('h_arcb', 208, 208, 12, .034, 'clod', dirs=9, mirror=True, ss=2, k=1.15)(lambda c, t, i: h_arc(c, t, i, 1.3))
    @fx('h_cut', 104, 104, 11, .034, 'clod', dirs=17, k=1.15)
    def _(c, t, i):
        f = 1 - clamp((t - .3) / .7); L = 44 * ease(t / .2); w = 9.5 * f; J = [(L * u, sg * w * (1 - abs(u)) ** .7 * (.62 + .6 * RA(int(u * 9) + 9, 5 + sg))) for sg in (1, -1) for u in np.linspace(-sg, sg, 11)]
        c.poly(J, .5); c.poly([(-L, 0), (0, w * .52), (L, 0), (0, -w * .52)], .95); [c.line([(x * L, 0), ((x + .1) * L, sg * 20 * ease(t / .4))], 1.6 * f, .75 * f) for x, sg in ((-.45, 1), (-.1, -1), (.35, 1))]
        b = like(c); hop(b, t, 8, 38, 9, 3.8, 11, sq=1.); return over(c.out('clod', 1.15), b.out('rock', 1., True))
    # 갈라지는 땅 한 토막 (칸마다 이어 놓음, +x가 나아가는 쪽)
    @fx('h_rift', 68, 68, 13, .036, 'clod', .4, dirs=17, k=1.2)
    def _(c, t, i):
        f = 1 - clamp((t - .55) / .45); g = ease(t / .22); P = bolt((-19, 0), (-19 + 38 * g, 0), 12, .26, 3)
        c.line(P, 8 * f * g, .45); c.line(P, 4.6 * f * g, .78 * f ** .4); d = like(c); d.line(P, 2.6 * f * g, .3 * f + .1); b = like(c); hop(b, t, 7, 22, 26, 5, 21, sq=.6, b=.66)
        return over(over(c.out('clod', 1.2), d.out('void', 1.3, True)), b.out('rock', 1., True))
    @fx('h_slam', 208, 208, 16, .036, 'clod', .45, k=1.2, ss=2)
    def _(c, t, i):
        f = 1 - t; c.at(0, 12, 0, 1, .62); (t < .22) and c.disc(0, 0, 34 * (1 - t / .3), .95); [c.ring(12 + (78 - 18 * j) * ease(t, 2.4), (7 - 2 * j) * f + .4, (.95 - .3 * j) * f ** .5) for j in (0, 1)]
        g = ease(t / .3); w = 1 - clamp((t - .6) / .4)
        for j in range(11): a = j * TAU / 11 + .25 * RA(j, 6); l = (30 + 34 * RA(j, 7)) * g; c.poly([pol(9, a - .22), pol(9 + l, a), pol(9, a + .22)], .62 * w); c.line([pol(9, a), pol(9 + l * .8, a)], 1.4 * w, .95 * w ** .4)
        b = like(c); hop(b, t, 18, 88, 48, 8, 41, sq=.6, y0=10); return over(c.out('clod', 1.2), b.out('rock', 1., True))
    # 자세가 무너짐: 방패꼴 테가 금 가며 떨어져 나감
    @fx('h_break', 76, 76, 13, .036, 'clod', k=1.2)
    def _(c, t, i):
        f = 1 - clamp((t - .45) / .55); z = 1.35 - .35 * ease(t / .2); r = 17 * z; S = [(-r, -r * .9), (0, -r * 1.1), (r, -r * .9), (r * .9, r * .2), (0, r * 1.25), (-r * .9, r * .2)]; o = 13 * ease(clamp((t - .22) / .78))
        for k in range(6): p, q = S[k], S[(k + 1) % 6]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); a = math.atan2(m[1], m[0]); d = (o * math.cos(a), o * math.sin(a) + o * .5); c.line([(p[0] + d[0], p[1] + d[1]), (q[0] + d[0], q[1] + d[1])], 2.4 * f + .4, f ** .4); c.poly([(d[0], d[1]), (p[0] * .86 + d[0], p[1] * .86 + d[1]), (q[0] * .86 + d[0], q[1] * .86 + d[1])], .3 * f)
        (t < .4) and c.line(bolt((-3, -r), (4, r * 1.1), 8, .3, 3), 2., 1); (t > .2) and burst(c, (t - .2) / .8, 8, 6, 32, 4, 1.4, .95, 17)
    # ── 오러: 검을 따라 타오르는 넓은 빛 (흰빛으로 찍어 게임에서 물들임)
    @fx('u_arc', 176, 176, 11, .032, 'aura', .9, dirs=9, mirror=True, ss=3)
    def _(c, t, i):
        h = ease(t / .36, 1.7); q = clamp((t - .3) / .7); a0, a1 = D(-118), D(50); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * .72 * q ** 1.4; u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u); k = np.clip((a - e) / max(.05, s - e), 0, 1); on = (a > e) & (a < s)
        n = nz(a * 1.1 - t * .5, r / 74 - t * 1.1); R1 = 62 + 15 * k * (1 - q) * n; R0 = 60 - 24 * np.sin(np.pi * np.minimum(1, k ** 1.5 * .97)) * (1 - q) ** .6; c.field(np.where(on & (r < R1) & (r > R0), (.24 + .7 * np.clip((r - R0) / (R1 - R0 + 1), 0, 1) ** 1.2) * (.3 + .7 * k) * (.62 + .5 * n), 0) * (1 - .5 * q)); c.moon(62, 4.4 * (1 - q), e + .15, s, (1 - q) ** .4); (t < .45) and c.spark(63 * math.cos(s), 63 * math.sin(s), 13, 1, s)
    @fx('u_cut', 116, 116, 10, .032, 'aura', .9, dirs=17)
    def _(c, t, i): f = 1 - clamp((t - .25) / .75); L = 52 * ease(t / .2); w = 8 * f; c.poly([(-L, 0), (0, w), (L, 0), (0, -w)], .4); c.poly([(-L, 0), (0, w * .55), (L, 0), (0, -w * .55)], .75); c.line([(-L * .9, 0), (L * .9, 0)], 1.6 * f + .3, f ** .3); motes(c, t, 9, 26, 26, .9 * f, 51, 1.2); (t < .4) and c.spark(0, 0, 22 * (1 - t / .4), 1, D(45))
    # 둘레로 퍼지는 충격파 (3x3)
    @fx('u_shock', 108, 92, 12, .034, 'aura', .8)
    def _(c, t, i):
        c.at(0, 0, 0, 1, .66); f = 1 - t; c.ring(8 + 40 * ease(t, 2.2), 6 * f + .4, .95 * f ** .4); c.ring(4 + 30 * ease(t, 2.2), 2.4 * f + .3, .55 * f ** .6); [c.poly([pol(6 + 18 * ease(t), a - .16), pol(18 + 30 * ease(t), a), pol(6 + 18 * ease(t), a + .16)], .8 * f ** .5) for a in [j * TAU / 9 + .2 for j in range(9)]]
    # 날아가는 검기 (+x로)
    @fx('u_wave', 92, 92, 6, .04, 'aura', .9, dirs=17)
    def _(c, t, i): c.at(-16, 0); c.moon(38, 12, D(-72), D(4), 1, tail=.2); c.at(-16, 0, 0, 1, -1); c.moon(38, 12, D(-72), D(4), 1, tail=.2); c.at(-16, 0); c.ring(38, 1.6, 1, D(-60), D(60)); [c.trail([(24 - 7 * abs(y) / 11 - 34 * v * (.7 + .3 * RA(i, j)), y * (1 - .1 * v)) for v in np.linspace(0, 1, 7)], 2., .4, .5, .08) for j, y in enumerate((-22, -11, 0, 11, 22))]
    # 몸을 타고 오르는 오러 (되풀이)
    @fx('u_flare', 56, 68, 12, .06, 'aura', .8, oy=46)
    def _(c, t, i):
        c.at(0, 12)
        for j in range(6): p = (t + j / 6) % 1; x = (j * 2.4 % 5 - 2) * 7.5; b = math.sin(math.pi * p); c.trail([(x * (1 - .25 * p) + 2.6 * math.sin(v * 3 + p * 6 + j), 14 - 44 * p - 15 * v) for v in np.linspace(0, 1, 7)], 2.6 * b, .4, .62 * b, .1)
        motes(c, t, 5, 18, 36, .9, 61, 1.)
    # ── 왕실의 오의: 하늘에서 내리꽂히는 금빛 검
    @fx('r_judge', 120, 260, 18, .036, 'gold', .7, oy=214, ss=3)
    def _(c, t, i):
        g = clamp(t / .24); f = 1 - clamp((t - .72) / .28); y = -190 * (1 - g) ** 1.6; c.at(0, 84); (t < .5) and c.poly([(-15 * (1 - t), -210), (15 * (1 - t), -210), (7, 8), (-7, 8)], .26 * (1 - t / .5)); e = like(c); L = 96; e.at(0, 84)
        e.poly([(0, 4 + y), (-9, -10 + y), (-9, -L + y), (9, -L + y), (9, -10 + y)], .55 * f); e.poly([(0, 2 + y), (-3.4, -12 + y), (-3.4, -L + y), (3.4, -L + y), (3.4, -12 + y)], 1. * f); e.poly([(-25, -L - 5 + y), (25, -L - 5 + y), (22, -L + 3 + y), (-22, -L + 3 + y)], .86 * f); e.poly([(-3.4, -L - 5 + y), (3.4, -L - 5 + y), (3, -L - 27 + y), (-3, -L - 27 + y)], .5 * f); e.disc(0, -L - 31 + y, 5.4, .9 * f)
        if t > .2:
            u = (t - .2) / .8; c.at(0, 90, 0, 1, .42); [c.ring(8 + (46 - 12 * j) * ease(u, 2.4), 3.4 * (1 - u) + .3, (1 - .35 * j) * (1 - u) ** .6) for j in (0, 1)]; c.at(0, 90); [c.line([pol(10 + 18 * ease(u), D(a)), pol(14 + 40 * ease(u), D(a))], 2. * (1 - u), .9 * (1 - u)) for a in (-160, -135, -110, -70, -45, -20)]; motes(c, u, 12, 34, 46, .95 * (1 - u), 71, 1.3)
        return over(c.out('gold'), e.out('gold', 1.7))
