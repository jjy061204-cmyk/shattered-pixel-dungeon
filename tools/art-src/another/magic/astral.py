# 성좌의 탑 (12-26 2판, 사용자 요청: 마법 구조를 새로): 바닥에 띄운 별들을 이어 별자리를 그리는 학파. 밤하늘의 짙은 푸른빛에 금빛 별
from eng import *
def gem(c, x, y, R, b, rot=0.):
    """금빛 별 하나: 네 갈래 긴 빛과 짧은 빛"""
    c.spark(x, y, R, b, rot, .17); c.spark(x, y, R * .52, b * .9, rot + math.pi / 4, .3); c.disc(x, y, R * .2, 1.05 * b)
def haze(c, R, t, b, seed=.0, n=2):
    """별 둘레의 성운"""
    u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; q = nz(a * n + seed + t * .4, r / 70 - t * .5 + seed); c.field(np.clip(1 - r / R, 0, 1) ** .7 * sm(.34, .74, q) * b)
def install(fx):
    @fx('c_star', 48, 120, 5, .045, 'star', .8, oy=98)
    def _(c, t, i):                                                       # 떨어지는 별똥별: 푸른 꼬리, 금빛 머리
        c.at(0, 38); u, w = c.grid(); h = np.clip(-w / 92, 0, 1); n = nz(u / 34 + .3, w / 150 + i / 5); W = 9 * (1 - h) ** .8 + .5; c.field(np.where((w < 2) & (np.abs(u) < W), (.28 + .55 * sm(.35, .7, n)) * (1 - h) ** .6 * np.clip(1 - (np.abs(u) / W) ** 2, 0, 1) ** .5, 0)); c.trail([(1.2 * math.sin(v * 9 + i), -88 * v) for v in np.linspace(0, 1, 12)], 2.6, .4, 1, .3)
        c.glow(0, 0, 17, .55, 1.); gem(c, 0, 0, 14, 1, i * .4); [c.spark(8 * math.sin(i * 2.3 + j * 2.5), -18 - 17 * j, 3.2, .95) for j in range(4)]
    @fx('c_hit', 104, 104, 15, .036, 'star', .85)
    def _(c, t, i):                                                       # 별이 땅에 박히며 번지는 별빛 고리와 별가루
        f = 1 - t; haze(c, 44 * ease(t + .15), t, .72 * f ** .8, .2); c.glow(0, 0, 36, .4 * f, 1.); c.ring(10 + 32 * ease(t), 1.6 * f + .3, .85 * f ** .6); c.ring(5 + 22 * ease(t), .7, .55 * f)
        for j in range(8): a = j * TAU / 8 + .2; L = (40 if j % 2 == 0 else 26) * ease(t / .45); c.trail([pol(L * v + 14 * max(0, t - .4), a) for v in np.linspace(1, .25, 7)], .5, 2.2 * f, .35 * f, .85 * f ** .6)
        gem(c, 0, 0, 27 * f ** .55, 1, .0); burst(c, t, 11, 9, 46, 4.6, 1, 1, 14, kind='spark')
    @fx('c_sky', 52, 48, 12, .09, 'star', .75, oy=26)
    def _(c, t, i):                                                       # 바닥에 떠 있는 별: 반짝이며 살짝 오르내림
        y = -5 + 1.6 * math.sin(t * TAU); k = .5 + .5 * math.cos(t * TAU * 2); c.at(0, 8, 0, 1, .42); c.ring(15, 1., .50 + .12 * k); c.at(); c.glow(0, 7, 15, .5, 1., .45)
        c.at(0, y); c.glow(0, 0, 13, .42, 1.); gem(c, 0, 0, 10.5 + 3. * k, 1.); c.at(); [(lambda q: c.spark(12 * math.cos(j * 2.4 + 1), 4 - 18 * q, 2.6 * math.sin(math.pi * q), .85))((t + j / 3) % 1) for j in range(3)]
    @fx('c_beam', 56, 56, 13, .038, 'star', .7, dirs=17)
    def _(c, t, i):                                                       # 별과 별을 잇는 빛줄기 한 토막 (여덟 도트마다 하나씩 이어 붙임)
        g = ease(t / .22); f = 1 - clamp((t - .45) / .55); u, w = c.grid(); n = nz(u / 64 + .2 + t * .8, w / 26 + t * .4); W = (2.4 + 5 * math.sin(math.pi * clamp(t * 1.3)) ** .8) * g; c.field(np.where(np.abs(u) < 11, np.clip(1 - np.abs(w) / max(W, .5), 0, 1) ** .8 * (.42 + .5 * n) * f ** .6, 0)); c.line([(-10, 0), (10, 0)], 1.9 * f ** .6 + .2, 1.05 * f ** .4 * g)
        for j in range(3): q = clamp(t * 1.4 - .12 * j); (0 < q < 1) and c.spark((RA(j, 21) - .5) * 20, (RA(j, 22) - .5) * 8 * (1 + 2.6 * q), 4.2 * math.sin(math.pi * q) ** .7, 1)
    @fx('c_glint', 32, 32, 14, .045, 'star', .9)
    def _(c, t, i): z = math.sin(math.pi * clamp(t * 1.08)) ** .8; c.glow(0, 0, 13 * z, .5 * z, 1.); gem(c, 0, 0, 9.5 * z, z, 0); c.spark(-9, 6, 4 * math.sin(math.pi * clamp(t * 1.5 - .4)), .9); c.spark(8, -8, 3.6 * math.sin(math.pi * clamp(t * 1.5 - .1)), .9)      # 별자리 안쪽에 돋는 잔별
    @fx('c_shot', 56, 56, 5, .045, 'star', .85, dirs=17)
    def _(c, t, i): [c.trail([(12 - 34 * v, (j - 1) * 2.8 * (1 - v) + 2 * math.sin(v * 7 + i * 1.3 + j)) for v in np.linspace(0, 1, 10)], 3. if j == 1 else 1.6, .4, .85, .12) for j in range(3)]; c.glow(12, 0, 14, .5, 1.); gem(c, 12, 0, 9.5, 1, i * .5)
    @fx('c_veil', 104, 112, 22, .036, 'star', .8)
    def _(c, t, i):                                                       # 거두어들인 별이 몸을 돌다 얇은 별빛 막이 됨
        g = ease(t / .4); f = 1 - clamp((t - .74) / .26); u, w = c.grid(); r = np.hypot(u / 34, w / 43); a = np.arctan2(w, u) / TAU; q = nz(a * 3 + .1 + t * .5, r * .9 - t * .6); w_ = np.clip(1 - np.abs((w + 46) / 92 - (t - .28) * 2.) * 4, 0, 1)
        c.field(np.where(r < 1, (.10 + .55 * r ** 5) * sm(.25, .7, q) * 1.1 + .4 * w_ * r ** 1.5, 0) * f * g); c.at(0, 0, 0, 1, 1.26); c.ring(34, .9, .52 * f * g, -1.57, -1.57 + TAU * g); c.at()
        for j in range(5):
            b = j * TAU / 5 + t * 6.5; R = 34 + 16 * (1 - g); x, y = R * math.cos(b), 12 * math.sin(b) + 4; c.trail([((R * math.cos(b - v * .8)), 12 * math.sin(b - v * .8) + 4) for v in np.linspace(0, 1, 8)], 1.8, .3, .7 * f, .1); gem(c, x, y, (8 if math.sin(b) > 0 else 5.5) * f ** .5, f ** .3)
        motes(c, t, 7, 30, 26, .9 * f, 24)
    @fx('c_nova', 144, 144, 21, .038, 'star', .5, ss=3)
    def _(c, t, i):                                                       # 별 하나의 마지막 빛: 오므라들었다가 터짐
        if t < .24:
            q = t / .24; c.glow(0, 0, 40, .7 * q, 1.); [c.trail([pol(58 * (1 - q * .92) * (1 + .5 * v), j * TAU / 9 + q * 2.4 - v * .5) for v in np.linspace(0, 1, 7)], 2.2, .3, .9 * q + .1, .1) for j in range(9)]; gem(c, 0, 0, 10 + 16 * q, 1, q * 2); return
        q = (t - .24) / .76; f = 1 - q; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; R = 20 + 46 * ease(q / .5); n1, n2 = nz(a * 3 + .3, r / 120 - q * .7), nz(a * 6 + .6, r / 60 - q * 1.1)
        rim = R * (.80 + .34 * n1); d = np.clip(1 - r / rim, 0, 1); c.field(np.clip((.16 + 1.05 * d ** .75 * (1 - .45 * q) + .30 * (n2 - .5)) * sm(0, .12, d) * sm(0, .28, d * .55 + n2 * .7 + .25 - 1.35 * clamp((q - .12) / .8)), 0, 1.02)); c.ring(66 * ease(q, 2.4), 2. * f + .3, .9 * f ** .7); c.ring(48 * ease(q, 2.4), .8, .5 * f)
        for j in range(4): a_ = j * TAU / 4; L = 70 * ease(q / .3) * (1 - .3 * q); c.poly([pol(L, a_), pol(5. * f ** 1.3, a_ + 1.57), pol(5. * f ** 1.3, a_ - 1.57)], f ** .5)
        gem(c, 0, 0, 34 * f ** .7, 1. * f ** .2, 0); burst(c, q, 16, 16, 70, 5.4, 1.2, 1, 33, kind='spark')
