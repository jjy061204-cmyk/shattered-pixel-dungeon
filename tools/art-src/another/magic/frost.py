# 서리 파동 (12-26 2판, 사용자 요청: 이펙트 변경): 큰 눈꽃 도형 대신, 바닥을 타고 번지는 서리와 안쪽부터 차례로 솟는 얼음 가시
from eng import *
def ferns(R=84, n=17):
    """발밑에서 제멋대로 뻗어 나가며 갈라지는 서리 줄기: (점, 점, 그어지는 거리, 굵기)"""
    r = np.random.RandomState(12); o = []
    def go(x, y, a, d, L, w, k):
        while L > 0:
            s_ = 5.5; a += (r.rand() - .5) * .42; X, Y = x + s_ * math.cos(a), y + s_ * math.sin(a); o.append(((x, y), (X, Y), d, w)); x, y = X, Y; d += s_; L -= s_; w *= .965
            if k and r.rand() < .62: sg = 1 if r.rand() < .5 else -1; go(x, y, a + sg * (.75 + .35 * r.rand()), d, L * (.28 + .3 * r.rand()), w * .7, k - 1)
    for j in range(n): a = (j + .55 * r.rand()) * TAU / n; go(*pol(7, a), a, 7, R * (.78 + .2 * r.rand()) - 7, 1.5, 2)
    return o
def install(fx):
    F = ferns()
    @fx('i_nova', 184, 184, 22, .04, 'ice', .55, ss=2, k=1.25)
    def _(c, t, i):
        L = 90 * ease(t / .42, 1.5); f = 1 - clamp((t - .6) / .4); u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU
        edge = L * (.86 + .2 * nz(a * 6 + .2, r * 0 + .4)); tex = nz(u / 74 + .3, w / 74 + .1); fine = nz(u / 26 + .6, w / 26 + .7)                      # 서리가 낀 바닥
        ice = sm(0, 7, edge - r) * sm(0, 14, 88 - r) * (.10 + .34 * sm(.42, .78, tex * .6 + fine * .4)); c.field(ice * f * sm(.0, .22, fine * .8 + .25 - 1.1 * (1 - f)))
        if t < .5: c.field(np.exp(-((r - edge) / 3.6) ** 2) * (.72 + .4 * fine) * (1 - clamp((t - .3) / .2)) * (r > 6))       # 밀려 나가는 서리 앞선
        for p, q, d, z in F:
            if d < L * 1.02: new = clamp(1 - (L - d) / 26); c.line([p, q], .8 * z + .5 * new, (.62 + .38 * new) * f ** .7)
        burst(c, clamp((t - .05) / .7), 20, 16, 92, 3.2, 1., .95, 41, kind='spark')
    # 한 타일에 솟는 얼음 가시 한 무더기 (그림 셋을 섞고 좌우로 뒤집어 씀)
    SET = (((0, 34, 6.2, .10), (-9, 22, 4.6, -.38), (10, 24, 4.8, .42), (-15, 11, 3.2, -.75), (16, 12, 3.2, .8)), ((-5, 30, 5.6, -.16), (7, 25, 5.2, .26), (-14, 16, 3.8, -.6), (15, 14, 3.6, .72), (1, 14, 4, .02)), ((4, 37, 6.4, .2), (-7, 27, 5.2, -.2), (-14, 13, 3.4, -.66), (13, 17, 4.2, .56)))
    for n_, S in zip('abc', SET):
        def spike(c, t, i, S=S):
            g = ease(t / .2, 2.6) * (1 + .14 * math.sin(clamp((t - .12) / .2) * math.pi)); f = 1 - clamp((t - .66) / .2)
            def body(e):
                e.at(0, 0)
                for j, (x, h, w, a) in enumerate(sorted(S, key=lambda q: abs(q[0]) < 8)): z = ease(clamp(t * 1.25 - .05 * j) / .2, 2.6) * (1.06 if t < .3 else 1); (f > 0) and (crystal(e, x * .8, 1, -math.pi / 2 + a, h * z, w * (1 if f > .6 else .6), .96 * (1 if f > .3 else .7)))
            c.at(0, 2, 0, 1, .42); c.glow(0, 0, 22, .55 * f * g, 1.); c.ring(15 + 8 * ease(t / .3), 1., .8 * (1 - clamp(t / .3))); c.at(0, 0)
            if t < .34: burst(c, t / .34, 6, 5, 24, 3.4, 1.2, 1, 5)
            if t > .62: c.at(0, -13); burst(c, (t - .62) / .38, 11, 4, 25, 4.2, 1.5, 1, 9); motes(c, (t - .62) / .38, 5, 15, 12, .9 * (1 - (t - .62) / .38), 2)
            return two(c, 'ice', 1., body, 'frost')
        fx('i_spike_' + n_, 56, 64, 17, .042, 'ice', .12, oy=48)(spike)
