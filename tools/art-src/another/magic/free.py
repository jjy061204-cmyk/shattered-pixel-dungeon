# 새 무색 마법 여섯의 이펙트 (12-29 밤, 사용자 요청) → effects/magic/a_*.png. 코드 magic/MageFree.java. 빛깔은 무색 마법의 푸른빛(arcane)
from eng import *
def install(fx):
    D = math.radians
    # 마력 파동: 몸에서 퍼지는 두 겹의 충격 고리와 밀려나는 바람 줄
    @fx('a_pulse', 132, 132, 12, .03, 'arcane')
    def _(c, t, i):
        f = 1 - t; g = ease(t, 2.4); c.glow(0, 0, 44 * g + 8, .8 * f, 1.1); c.ring(10 + 48 * g, 4.6 * f + .4, .95 * f ** .5); (t > .12) and c.ring(4 + 40 * ease((t - .12) / .88, 2.2), 2. * f + .3, .7 * f ** .6)
        for j in range(12): a = j * TAU / 12 + .13; r = 14 + 42 * g; c.line([pol(r, a), pol(r + 11 * f, a)], 1.6 * f + .2, .9 * f ** .5)
        c.spark(0, 0, 24 * max(0, 1 - t / .4), 1.); burst(c, t, 10, 20, 62, 4, 1., .9, 5, kind='spark')
    # 마법의 손: 언제나 곧게 선 푸른 손 (돌리면 손가락이 뭉개짐). 아래로 흐르는 꼬리
    @fx('a_hand', 56, 72, 4, .07, 'arcane', .45, k=1.6, oy=32)
    def _(c, t, i):
        c.at(0, -4); c.glow(0, 0, 25, .6, 1.2); [c.trail([(x + 2.6 * math.sin(u * 6 + i * 1.6 + x), 6 + 28 * u) for u in np.linspace(0, 1, 9)], 3.6, .5, .6, .08) for x in (-4, 1, 6)]
        G = ['....6.6...', '..6.6.6...', '..6.6.6.6.', '..6.6.6.6.', '..6.6.6.6.', '5.6666666.', '56.666665.', '.56666655.', '..5666555.', '...55554..', '...44444..', '....333...'] if i % 2 == 0 else ['..........', '....6.6...', '..6.6.6.6.', '..6.6.6.6.', '..6666666.', '..6666666.', '56.666665.', '.56666655.', '..5666555.', '...55554..', '...44444..', '....333...']
        for r, row in enumerate(G): [c.poly([(-10 + 2 * k, -14 + 2 * r), (-8 + 2 * k, -14 + 2 * r), (-8 + 2 * k, -12 + 2 * r), (-10 + 2 * k, -12 + 2 * r)], {'3': .46, '4': .62, '5': .8, '6': 1.}[ch]) for k, ch in enumerate(row) if ch != '.']
    # 마력 감지: 눈이 뜨이고, 고리가 층 끝까지 번져 나감
    @fx('a_sense', 192, 192, 18, .036, 'arcane', ss=2)
    def _(c, t, i):
        f = 1 - t; [((q := clamp(t * 1.5 - .22 * j)) > 0 and q < 1) and c.ring(8 + 84 * ease(q, 1.6), 1.7 * (1 - q) + .4, .85 * (1 - q) ** .6) for j in range(3)]; z = math.sin(math.pi * clamp(t * 1.25)) ** .5 if t < .8 else 0
        if z > .05: V = np.linspace(-1, 1, 15); c.at(0, -40); c.poly([(17 * v, -8.5 * z * (1 - v * v)) for v in V] + [(17 * v, 8.5 * z * (1 - v * v)) for v in V[::-1]], .5); c.line([(17 * v, -8.5 * z * (1 - v * v)) for v in V], 1.2, .95); c.line([(17 * v, 8.5 * z * (1 - v * v)) for v in V], 1.2, .95); c.disc(0, 0, 5.4 * min(1, z), .8); c.disc(0, 0, 2.6 * min(1, z), 1.05); c.at()
        [c.spark(*pol(84 * ease(clamp(t * 1.5), 1.6), j * TAU / 8), 5 * f, .9 * f ** .5) for j in range(8)]
    # 마력 광선: 왼쪽 끝이 손. 게임에서 길이에 맞춰 늘이고 돌림
    @fx('a_ray', 256, 56, 10, .032, 'arcane', ox=4, ss=3)
    def _(c, t, i):
        c.at(4 - 128, 0); g = ease(t / .16); f = 1 - clamp((t - .35) / .65); L = 246; w = (17 * f ** .7 + .4) * g * (1 + .12 * (-1) ** i)
        for k, b in ((1., .34), (.68, .58), (.4, .82), (.18, 1.)): c.poly([(0, -w * k * .5), (12, -w * k), (L - 10, -w * k * .92), (L, 0), (L - 10, w * k * .92), (12, w * k), (0, w * k * .5)], b * f ** .3)
        for sg in (1, -1): c.line([(6 + x, sg * (w + 2.4) * math.sin(x * .075 + i * 1.3)) for x in range(0, 236, 6)], 1.1, .8 * f ** .5)
        [c.spark(20 + 218 * ((j / 6 + t * .8) % 1), (-1) ** j * 5 * f, 7 * f, 1.) for j in range(6)]; c.disc(2, 0, 9 * f * g, .95)
    # 무영창: 세 겹의 룬 띠가 몸을 감고 조여듦 → 남은 횟수만큼 도는 룬
    @fx('a_quick', 88, 100, 14, .034, 'arcane')
    def _(c, t, i):
        f = 1 - clamp((t - .6) / .4)
        for j in range(3):
            g = clamp(t * 1.7 - .25 * j); R = 34 - 15 * ease(g); c.at(0, 20 - 20 * j, 0, 1, .36); g and (c.ring(R, 1.1, .85 * f * g, t * 6 * (-1) ** j, t * 6 * (-1) ** j + 5.4), c.ring(R - 5, .6, .5 * f * g)); [glyph(c, k + j, *pol(R - 2.4, k * TAU / 7 + t * 5 * (-1) ** j), 2.8, 0, .9 * f * g, .8) for k in range(7)]
        c.at(); (t > .55) and c.spark(0, 0, 34 * math.sin(math.pi * (t - .55) / .45), 1., 0, .1)
    @fx('a_rune', 28, 28, 6, .09, 'arcane', .6, k=1.5)
    def _(c, t, i): p = .5 + .5 * math.sin(TAU * t); c.glow(0, 0, 13, .7, 1.1); c.poly([(0, -9), (6.4, 0), (0, 9), (-6.4, 0)], .42 + .1 * p); c.line([(0, -9), (6.4, 0), (0, 9), (-6.4, 0)], 1., .82, True); glyph(c, 4, 0, 0, 3.6, 0, 1.05, .8)
    # 주문 방벽: 육각 판이 몸을 감싸며 맞물림
    @fx('a_ward', 100, 108, 15, .034, 'arcane')
    def _(c, t, i):
        g = ease(t / .4, 1.6); f = 1 - clamp((t - .55) / .45); HX = [(0, 0)] + [pol(20.6, D(30 + 60 * j)) for j in range(6)] + [pol(35.7, D(60 * j)) for j in range(6)]
        for n, (x, y) in enumerate(HX):
            on = clamp(g * 1.6 - n * .05); d = 1 + .5 * (1 - on)
            if on <= 0 or math.hypot(x / 40, y / 46) > 1: continue
            P = [(x * d + 11.2 * on * math.sin(k * TAU / 6), y * d + 11.2 * on * math.cos(k * TAU / 6)) for k in range(6)]; w = clamp(1 - abs((y - x * .5 + 50) / 100 - (t - .35) * 1.9) * 4); c.poly(P, (.17 + .5 * w) * on * f); c.line(P, .8, (.62 + .38 * w) * on * f, True)
        burst(c, clamp((t - .5) / .5), 12, 34, 50, 4, .9, .9 if t > .5 else 0, 8, kind='spark')
