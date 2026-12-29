# 마도사 마법 이펙트 전부와 기사단장 검격(swords.py) (12-26, 사용자 요청: 더 섬세하고 마법 느낌이 나게). 마법마다 그림 하나 → effects/magic/<이름>.png + FxSheet.java
#  python3 spells.py [write] [table] [확인폴더] [이름…]   (table: FxSheet.java 표만 다시)
import os, sys
from eng import *; from circles import *; import look
FX = {}
def fx(name, w, h, n, dur, lad, light=1., ox=None, oy=None, ss=4, k=1., dirs=1, mirror=False, z=1.):
    """light: 빛 섞기로 한 번 더 그리는 세기(0이면 안 함). ox, oy: 붙잡는 점(기본은 가운데). dirs: 0~90도를 몇 줄로 나눠 찍을지(1이면 방향 없음). mirror: 휘두르는 쪽이 있어 뒤집은 줄도 따로 찍음. z: 그림 전체를 줄이거나 키움(선 굵기는 그대로)"""
    def deco(f): FX[name] = dict(f=f, w=w, h=h, n=n, dur=dur, lad=lad, light=light, ox=w / 2 if ox is None else ox, oy=h / 2 if oy is None else oy, ss=ss, k=k, dirs=dirs, mirror=mirror, z=z); return f
    return deco
def frames(name, row=0):
    d = FX[name]; o = []; m = row >= d['dirs']; deg = (row % d['dirs']) * 90. / max(1, d['dirs'] - 1) if d['dirs'] > 1 else 0
    for i in range(d['n']):
        c = C(d['w'], d['h'], d['ss']); c.z = d['z']; c.rot(deg, m, *((d['ox'], d['oy']) if d['dirs'] > 1 else (None, None))); r = d['f'](c, (i + .5) / d['n'], i); a = r if isinstance(r, np.ndarray) else c.out(d['lad'], d['k']); o.append(a)
    return o
S9 = ('arcane', 'fire', 'ice', 'storm', 'earth', 'steel', 'wind', 'star', 'eclipse', 'water', 'luna', 'sol', 'battle', 'grand')
for s_ in S9:
    fx('circle_' + s_, 104, 104, 18, .034, s_, k=.85, light=.8)(lambda c, t, i, s=s_: circle(c, s, 46, t))
    def hand(c, t, i, s=s_): c.at(0, 0, 0, .36, 1.); standing(c, s, 26, t); c.at(); burst(c, clamp(t * 1.2 - .2), 6, 5, 27, 5, 1.2, .9 if t > .2 else 0, 5)
    fx('hand_' + s_, 72, 72, 11, .032, s_, dirs=17)(hand)
for s_ in ('fire', 'ice', 'steel'):                                    # 5x5칸을 덮는 큰 마법진
    fx('circlel_' + s_, 176, 176, 20, .036, s_, .8, ss=2, k=.85)(lambda c, t, i, s=s_: circle(c, s, 80, t))
@fx('a_mark', 40, 40, 12, .07, 'arcane')
def _(c, t, i):                                                       # 자동 조준 표시: 네 귀퉁이 꺾쇠와 천천히 도는 가는 고리
    z = 13.5 + 1.2 * math.sin(t * TAU)
    for sx in (1, -1):
        for sy in (1, -1): c.line([(sx * z, sy * (z - 6)), (sx * z, sy * z), (sx * (z - 6), sy * z)], 1.5, .95)
    c.ring(9.5, .7, .6, t * TAU / 4, t * TAU / 4 + 1.1); c.ring(9.5, .7, .6, t * TAU / 4 + math.pi, t * TAU / 4 + math.pi + 1.1)
def bolt_(c, t, i, L=20, core=5.5, wob=1.6):                         # 머리가 오른쪽을 보는 빛 덩이와 두 가닥으로 꼬인 꼬리
    c.glow(L * .55, 0, core * 2.4, .5, 1.3); c.poly([(L * .55 + core * 1.3, 0), (L * .55, core * .8), (-L * .7, 0), (L * .55, -core * .8)], .5); c.poly([(L * .55 + core, 0), (L * .55, core * .5), (-L * .1, 0), (L * .55, -core * .5)], .8); c.disc(L * .55, 0, core * .42, 1)
    for sg in (1, -1): P = [(L * .5 - u * L * 1.5, sg * wob * (.6 + u * 1.6) * math.sin(u * 7 - i * 1.05)) for u in np.linspace(0, 1, 16)]; c.trail(P, 1.3, .4, .95, .25)
# ── 무색
@fx('a_bolt', 60, 60, 6, .04, 'arcane', dirs=17)
def _(c, t, i): bolt_(c, t, i); [c.spark(-18 + 9 * j, 7 * math.sin(i * 2.1 + j * 2.4), 2.2, .8) for j in range(4) if (i + j) % 2]
@fx('a_hit', 80, 80, 11, .034, 'arcane')
def _(c, t, i):
    f = 1 - t; c.glow(0, 0, 30 * ease(t + .2), .5 * f, 1.1)
    for j in range(8): a = j * TAU / 8 + .2; L = (30 if j % 2 == 0 else 19) * ease(t / .5); c.trail([pol(L * u + 22 * max(0, t - .35), a) for u in np.linspace(1, 0, 8)], .5, 2.4 * f, .5 * f, 1. * f ** .5)
    c.ring(8 + 22 * ease(t), 1.3 * f + .4, .85 * f ** .6, t, t + TAU * .62); c.ring(5 + 17 * ease(t), .8, .6 * f, -t * 2, -t * 2 + TAU * .8); c.spark(0, 0, 17 * f ** .6, 1, .78 * t); burst(c, t, 9, 6, 34, 4, .9, 1, 2, kind='spark')
@fx('a_slash', 144, 144, 11, .032, 'arcane', dirs=17)
def _(c, t, i):
    R = 64; h = ease(t / .42, 1.8); q = clamp((t - .38) / .62); a0, a1 = -.84 + 1.5 * q ** 1.3, -.84 + 1.68 * h; f = 1 - q
    c.moon(R, 15 * f ** .5, a0, a1, 1., cx=-R + 6); c.moon(R + 7, 4 * f, a0 - .1 + .1 * q, a1 - .16, .72 * f ** .5, cx=-R + 6); c.moon(R - 15, 3.2 * f, a0 + .08, a1 - .1, .62 * f ** .5, cx=-R + 6)
    if t < .5: x, y = -R + 6 + R * math.cos(a1), R * math.sin(a1); c.spark(x, y, 11, 1, t * 3)
    for j in range(9): a = -.75 + 1.5 * j / 8; z = clamp((t - .2 - j * .03) * 1.6); r = R + 2 + 16 * ease(z); (z > 0) and c.spark(-R + 6 + r * math.cos(a), r * math.sin(a), 4 * (1 - z) ** .6, (1 - z) ** .4)
@fx('a_armor', 88, 96, 16, .036, 'arcane')
def _(c, t, i):
    f = 1 - clamp((t - .7) / .3); g = ease(t / .45); n = 0                              # 육각 판이 하나씩 맞물려 몸을 감쌈
    for yy in range(-2, 3):
        for xx in range(-2, 3):
            x, y = xx * 17.4 + (8.7 if yy % 2 else 0), yy * 15.1; d = math.hypot(x / 27, y / 35)
            if d > 1.02: continue
            n += 1; on = clamp((g * 1.5 - RA(n, 3) * .6 - .2) * 3); k = 1 + .8 * (1 - on); w = clamp(1 - abs((y + 44) / 88 - (t - .3) * 1.9) * 5); (on > .05) and (c.poly(ngon_(x * k, y * k, 8.4), .34 * w * on * f), c.line(ngon_(x * k, y * k, 8.4), .5, (.34 + .22 * d + .34 * w) * on * f, True))
    c.at(0, 0, 0, 1, 1.27); c.ring(32, 1., .8 * f * g, -1.6, -1.6 + TAU * g); c.at(); motes(c, t, 9, 30, 26, .95 * f, 4)
def ngon_(x, y, r, n=6): return [(x + r * math.sin(j * TAU / n), y + r * math.cos(j * TAU / n)) for j in range(n)]
@fx('a_blink', 80, 112, 12, .03, 'arcane', oy=80)
def _(c, t, i):
    c.at(0, 24); f = 1 - t; w = 13 * f ** 1.4 + .6                                      # 좁아지며 솟는 빛기둥과 발밑 고리
    c.poly([(-w * 1.6, 6), (w * 1.6, 6), (w * .8, -74), (-w * .8, -74)], .2 * f ** .4); c.poly([(-w, 4), (w, 4), (w * .4, -76), (-w * .4, -76)], .42 * f ** .4); c.line([(0, 4), (0, -78 * ease(t / .3))], 2.2 * f + .4, f ** .3)
    for j in range(3): y = 6 - 24 * j - 22 * t; c.at(0, 24 + y, 0, 1, .36); c.ring(17 - 3 * j + 14 * ease(t), 1.2, (.85 - .15 * j) * f ** .6, t * 4 + j, t * 4 + j + TAU * .72)
    c.at(0, 24); motes(c, t * .8, 12, 17, 62, f ** .3, 8)
@fx('a_wake', 112, 112, 13, .034, 'arcane', .8)
def _(c, t, i):                                                       # 블링크로 떠난 자리에서 터지는 마력의 물결 (3x3)
    f = 1 - t; u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; n = nz(a * 5 + .2, r / 90 - t * .8); R = 10 + 42 * ease(t); c.field(np.clip(1 - np.abs(r - R) / (15 * f + 1.5), 0, 1) * sm(.28, .66, n) * f ** .6); c.ring(R + 2, 1.4 * f + .3, .85 * f ** .6); c.glow(0, 0, 34, .4 * f, 1.)
    c.spark(0, 0, 22 * f ** .8, f ** .3, .78 * t); burst(c, t, 12, 10, 54, 5, 1.2, 1, 19)
# ── 화염
@fx('f_bolt', 68, 68, 6, .04, 'fire', dirs=17)
def _(c, t, i):
    c.glow(14, 0, 16, .42, 1.2)
    for j in range(5): a = .32 * math.sin(i * 1.05 + j * 1.9); y = (j - 2) * 2.4; c.trail([(16 - 40 * u * (1 - .12 * abs(j - 2)), y * (1 - u * .7) + 3.4 * math.sin(u * 5 - i * 1.05 + j) * u + a) for u in np.linspace(0, 1, 12)], 5.2 - abs(j - 2), .5, .72, .2)
    c.disc(15, 0, 7.2, .52); c.disc(15.5, 0, 5.4, .74); c.disc(16.5, -.6, 3.2, 1); [c.disc(-8 - 7 * j, 6 * math.sin(i * 1.7 + j * 2.6), .9, .8) for j in range(3)]
def blast(c, t, R, seed, licks=9):
    """구름결로 일렁이는 폭발: 안에서 밝게 터져 갈래지며 번지고, 속부터 뜯겨 사그라짐"""
    u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; g = .30 + .70 * ease(t / .5, 2.4); s_ = seed * .137
    n1, n2 = nz(a * 3 + s_, r / R * .55 - t * .75 + s_), nz(a * 5 + s_ * 2, r / R * 1.1 - t * 1.2); rim = R * g * (.70 + .34 * n1 + .16 * np.maximum(0, np.sin(a * TAU * licks + 5 * n1 + seed)) ** 2 * ease(t * 2))
    d = 1 - r / np.maximum(rim, 1); body = sm(-.02, .34, d) * (.50 + .62 * n2 + .34 * np.clip(d, 0, 1)); hole = sm(.0, .34, (n2 * .75 + r / R * .62) - 1.28 * clamp((t - .2) / .8) ** .8 + .12)
    c.field(np.clip(body * hole, 0, 1) * (.98 - .56 * t ** 1.1)); c.glow(0, 0, R * 1.1 * g, .6 * (1 - t) ** 1.6, 1.); c.ring(R * 1.02 * ease(t, 2.6), 1. * (1 - t) + .5, .72 * (1 - t) ** .7)
@fx('f_burst', 128, 128, 14, .035, 'fire', .8, ss=2)
def _(c, t, i): blast(c, t, 52, 11); burst(c, t, 18, 14, 61, 3.4, 1.1, 1, 6, kind='spark'); motes(c, t, 12, 40, 26, .95 * (1 - t) ** .3, 9, 1.1)
def breath(c, t, i, z):
    c.at(0, 0, 0, z); u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u); L = 142 * ease(t / .55, 1.6); tail = 150 * clamp((t - .42) / .58) ** 1.4                             # 입가에서 부채꼴로 밀려 나가는 불길
    n1, n2 = nz(a * .9 + .2, r / 150 - t * 1.5), nz(a * 2.2, r / 80 - t * 2.4 + .3); A = .56 * (.72 + .5 * n1); side = sm(0, .42, 1 - np.abs(a) / A); front = sm(0, .22, (L * (.78 + .34 * n1) - r) / 142); back = sm(0, .3, (r - tail * (.7 + .6 * n2)) / 100 + (.3 if t < .42 else 0))
    c.field(np.clip(side * front * back * (.42 + .78 * n2 + .22 * (1 - r / 150)), 0, 1) * (1.05 - .4 * t) * (r > 3)); c.glow(6, 0, 18, .9 * (1 - t), 1.2)
    for j in range(20): q = (t * 1.3 + RA(j, 3)) % 1; b = (RA(j, 1) - .5) * 1.05; x, y = pol(12 + 134 * q, b); (q < t * 2) and (c.spark(x, y - 7 * q, 3.2 * (1 - q) + .8, (1 - t) ** .3) if j % 3 == 0 else c.disc(x, y - 7 * q, 1.2, .95 * (1 - t) ** .3))
fx('f_breath', 232, 232, 14, .034, 'fire', .8, ox=80, oy=80, ss=2, dirs=17)(lambda c, t, i: breath(c, t, i, 1.))
fx('f_breaths', 144, 144, 14, .034, 'fire', .8, ox=52, oy=52, ss=2, dirs=17)(lambda c, t, i: breath(c, t, i, .58))      # 가까이 막혔을 때
@fx('f_wall', 36, 76, 16, .05, 'fire', oy=60)
def _(c, t, i):
    c.at(0, 22); g = ease(t / .3); f = 1 - clamp((t - .72) / .28); c.at(0, 26, 0, 1, .38); c.ring(15 * g, 1.1, .85 * f, t * 3, t * 3 + TAU * .85); c.at(0, 26)
    for j in range(4): flame(c, (j - 1.5) * 7.2, 2, (44 + 12 * math.sin(i * 1.4 + j * 2.1)) * g * f ** .6 * (1 if 0 < j < 3 else .72), 6.4, 4 * math.sin(i * .9 + j * 1.7), .95 * f ** .3)
    motes(c, t * 2 % 1, 6, 13, 52, .9 * f, 12, 1.)
@fx('f_meteor', 88, 88, 4, .045, 'fire', .5)
def _(c, t, i):
    c.at(18, 18)                                                                         # 왼쪽 위에서 오른쪽 아래로
    for j in range(9): o = (j - 4) * 2.8; c.trail([(-u * 64 * (1 - .09 * abs(j - 4)) + o + 3 * math.sin(u * 6 + i * 1.6 + j), -u * 64 * (1 - .09 * abs(j - 4)) - o + 3 * math.cos(u * 5 + i * 1.6 + j)) for u in np.linspace(0, 1, 14)], 5.2 - .7 * abs(j - 4), .4, .82, .12)
    c.glow(0, 0, 26, .8, 1.1); c.disc(0, 0, 13, .62); c.disc(2, 2, 12, .9)
    def rock(e): e.at(19, 19); stone(e, 0, 0, 10.2, i * .5, 1., 9, 5)
    def crack(e): e.at(19, 19); e.line([(-6, -4), (0, 1), (-2, 8)], 1.1, .8); e.line([(0, 1), (7, -2)], 1., .8); [e.disc(-12 - 13 * j, -14 - 12 * j + 6 * math.sin(i + j), 1.3, .95) for j in range(3)]
    e = like(c); crack(e); return over(two(c, 'fire', 1., rock, 'rock'), e.out('fire'))
@fx('f_meteor_hit', 232, 232, 18, .036, 'fire', .8, ss=2)
def _(c, t, i):
    f = 1 - t; blast(c, t, 92, 23, 13); c.ring(62 + 48 * ease(t), 1., .6 * f); burst(c, t, 26, 22, 108, 6, 1.7, 1, 31); [glyph(c, j * 3, *pol(54 + 40 * ease(t), j * TAU / 12 + t * .8), 4.2, j * TAU / 12 + t * .8 + 1.57, .95 * f ** .6, 1.1) for j in range(12)]; motes(c, t, 20, 74, 46, .95 * f ** .3, 5, 1.4)
# ── 빙결
@fx('i_bolt', 64, 64, 4, .05, 'ice', dirs=17)
def _(c, t, i):
    c.glow(6, 0, 15, .34, 1.1); c.poly([(28, 0), (12, 4.6), (-12, 3), (-17, 0), (-12, -3), (12, -4.6)], .56); c.poly([(28, 0), (12, -4.6), (-12, -3), (-17, 0)], .8); c.line([(26, 0), (-14, 0)], .8, 1); c.poly([(5, 4), (-3, 9.5), (-3, 3)], .68); c.poly([(5, -4), (-3, -9.5), (-3, -3)], .9)
    for j in range(5): x = -16 - 4 * j - i; c.spark(x, 4.5 * math.sin(j * 2.2 + i * 1.5), 2.6 - .3 * j, .9 - .1 * j)
@fx('i_hit', 80, 80, 12, .036, 'ice')
def _(c, t, i):
    f = 1 - clamp((t - .35) / .65); g = ease(t / .25)
    for j in range(7): a = j * TAU / 7 + .3; crystal(c, *pol(3 + 15 * max(0, t - .3), a), a, (23 if j % 2 else 16) * g * f ** .3, 4.2 * f ** .4, f ** .5)
    c.ring(12 + 22 * ease(t), .9, .7 * (1 - t)); burst(c, t, 11, 9, 36, 3, 1.1, 1, 14, kind='spark'); (t < .3) and c.spark(0, 0, 18 * (1 - t / .3), 1)
@fx('i_freeze', 80, 104, 18, .04, 'ice', oy=66)
def _(c, t, i):
    c.at(0, 14); g = ease(t / .3, 1.6); f = 1 - clamp((t - .74) / .26); m = 8 * clamp((t - .74) / .26)                       # 발밑에서 자란 결정이 적을 가둠
    for x, h, w, a in ((-17, 40, 6, -.24), (17, 38, 6, .24), (-10, 56, 7.5, -.1), (11, 53, 7.5, .11), (0, 64, 9, 0), (-24, 20, 4.5, -.5), (24, 19, 4.5, .5)): crystal(c, x * (1 + m * .06), 12, -math.pi / 2 + a, h * g, w * (1 - .3 * (1 - f)), .92 * f ** .5)
    y = 10 - 70 * clamp((t - .34) * 2.6); (.34 < t < .75) and c.line([(-17, y + 7), (17, y - 7)], 2.6, .95)
    c.at(0, 26, 0, 1, .36); c.ring(29 * g, 1.1, .8 * f); c.at(0, 14); (t > .7) and burst(c, (t - .7) / .3, 14, 10, 40, 5, 1.7, 1, 17); motes(c, t, 7, 24, 34, .9 * f, 3)
@fx('i_storm', 184, 184, 18, .045, 'ice', ss=3)
def _(c, t, i):
    b = math.sin(math.pi * clamp(t * .92 + .08)) ** .6                                    # 휘도는 눈보라 결
    for j in range(9): a0 = j * TAU / 9 + t * 4.2; r = 28 + 56 * RA(j, 2); c.trail([pol(r + 5 * u * math.sin(j), a0 - u * 1.25) for u in np.linspace(0, 1, 16)], 2., .4, .74 * b, .1)
    for j in range(26): a = RA(j, 4) * TAU + t * (5 - 2 * RA(j, 6)); r = 14 + 74 * RA(j, 5); x, y = pol(r, a); (c.spark(x, y, 4.4, .95 * b, a) if j % 3 == 0 else c.disc(x, y, 1.3, .85 * b))
    c.ring(86, .8, .4 * b, t, t + TAU * .9)
# ── 뇌전
@fx('s_hit', 88, 88, 9, .036, 'storm')
def _(c, t, i):
    f = 1 - t; c.glow(0, 0, 30 * f + 6, .5 * f, 1.)
    for j in range(6): a = j * TAU / 6 + RA(j, i) * .9; zap(c, pol(3 + 14 * t, a), pol(20 + 20 * ease(t) * (.6 + .5 * RA(j, i + 9)), a + .3 * (RA(j, i + 3) - .5)), i * 13 + j, 1.3 * f + .3, f ** .4, .24, 1)
    (t < .5) and c.spark(0, 0, 21 * (1 - t * 2) + 3, 1, RA(i) * 1.5); c.ring(8 + 25 * ease(t), .9, .7 * f); burst(c, t, 8, 10, 39, 3, .9, 1, 5)
@fx('s_strike', 96, 260, 11, .034, 'storm', oy=230, ss=3)
def _(c, t, i):
    c.at(0, 100); f = 1 - clamp((t - .3) / .7)                                            # 하늘에서 내리꽂힌 벼락과 바닥에 번지는 방전
    if t < .82: x = 14 * (RA(i, 5) - .5); zap(c, (x, -226), (0, 0), 70 + i // 2, 1.15 * f + .35, f ** .35, .11, 3)
    if i in (0, 1, 3): zap(c, (-x, -226), (0, 0), 170 + i, .5, .6, .15, 1)
    c.at(0, 100, 0, 1, .42); c.ring(9 + 31 * ease(t), 1.7 * f + .4, .9 * f ** .5); c.ring(6 + 21 * ease(t), .8, .6 * f); c.glow(0, 0, 40, .5 * f, 1.)
    for j in range(7): a = j * TAU / 7 + RA(j, i); c.line(bolt(pol(5, a), pol(18 + 22 * ease(t), a + .3), i * 7 + j, .3, 3), 1., .9 * f ** .5)
    c.at(0, 100); burst(c, t, 11, 6, 40, 4, 1.1, 1, 9); (t < .4) and c.disc(0, 0, 9 * (1 - t * 2.5), 1)
@fx('s_veil', 88, 96, 16, .04, 'storm')
def _(c, t, i):
    g = ease(t / .4); f = 1 - clamp((t - .65) / .35); c.at(0, 0, 0, 1, 1.24); c.glow(0, 0, 33 * g, .24 * f, .5); c.ring(31 * g, .9, .72 * f); c.ring(31 * g * abs(math.cos(t * 5)), .6, .4 * f)
    for j in range(5): a = j * TAU / 5 + t * 4; P = []; [P.append(pol(31 * g + 4 * (RA(u, i * 5 + j) - .5), a + u * .11)) for u in range(10)]; c.line(P, 2.2, .45 * f); c.line(P, .9, f ** .4)
    c.at(); zap(c, pol(28 * g, RA(i, 1) * TAU), pol(36 * g, RA(i, 1) * TAU + 1.2), i, 1., .95 * f, .3, 0); motes(c, t, 6, 30, 20, .9 * f, 22)
@fx('s_aura', 64, 72, 8, .09, 'storm')
def _(c, t, i):
    for j in range(2): a = RA(i, 40 + j) * TAU; P = [(21 * math.cos(a + u * .16) + 3 * (RA(u, i + j * 9) - .5), 27 * math.sin(a + u * .16) + 3 * (RA(u, i + 5 + j * 9) - .5)) for u in range(7)]; (j == 0 or i % 3 == 0) and (c.line(P, 1.7, .36), c.line(P, .7, .9))
@fx('s_orb', 88, 88, 10, .055, 'storm', .85)
def _(c, t, i):                                                       # 전격 구체: 이글거리는 핵과 둘레를 훑는 번개 줄기
    u, w = c.grid(); r = np.hypot(u, w); a = np.arctan2(w, u) / TAU; k = math.cos(t * TAU); n = nz(a * 3 + t, r / 50 - t) * .5 + nz(a * 5 - t, r / 34 + .3) * .5; c.glow(0, 0, 40, .5, 1.1); c.field(np.where(r < 19, .18 + .62 * sm(.34, .72, n) + .34 * (r / 19) ** 6, 0)); c.disc(0, 0, 8.4 + .8 * k, .9); c.disc(0, 0, 5.6, 1.1)
    for j in range(4):                                                # 구체 겉을 타고 도는 줄기
        b = RA(j, i) * TAU; P = [(lambda R, v: pol(R, v))(19.5 + 2.6 * (RA(q, i * 7 + j) - .5), b + q * .22) for q in range(7)]; c.line(P, 1.8, .5); c.line(P, .8, 1)
    for j in range(3): b = RA(j, i + 30) * TAU; P = bolt(pol(17, b), pol(32 + 9 * RA(j, i + 40), b + (RA(j, i + 50) - .5)), i * 11 + j, .24, 3); c.line(P, 1.5, .5); c.line(P, .5, 1.1)
# ── 대지
@fx('e_bolt', 60, 60, 8, .045, 'earth', .4, k=1.7, dirs=17)
def _(c, t, i):
    for j in range(4): c.trail([(4 - 26 * u, (j - 1.5) * 5 + 2.5 * math.sin(u * 5 + i + j)) for u in np.linspace(0, 1, 8)], 2.2, .4, .5, .12)
    a = t * TAU
    def st(e): e.at(6, 0); stone(e, 0, 0, 12.5, a, 1., 9, 4); [e.disc(-18 - 4 * j, 7 * math.sin(i + j * 2), 1.7, .5) for j in range(3)]
    o = two(c, 'earth', .8, st, 'rock'); r = like(c); r.at(6, 0); glyph(r, 0, 0, 0, 4.4, a, 1., 1.3); return over(o, r.out('amber'))
@fx('e_hit', 96, 88, 12, .038, 'earth', .4, k=1.7)
def _(c, t, i):
    f = 1 - t; c.at(0, 8, 0, 1, .55); c.ring(10 + 32 * ease(t), 2.2 * f + .4, .75 * f ** .6); c.ring(6 + 22 * ease(t), .9, .55 * f); c.glow(0, 0, 38, .4 * f, 1.)
    for j in range(7): a = j * TAU / 7 + .3; c.line(bolt(pol(4, a), pol(15 + 20 * ease(t / .4), a), j, .22, 3), 1.2, .95 * f ** .5)
    def st(e):
        for j in range(9): a = j * TAU / 9 + RA(j); d = 8 + 34 * ease(t) * (.6 + .5 * RA(j, 1)); h = 30 * math.sin(math.pi * min(1, t * 1.1)) * (.5 + .6 * RA(j, 2)); stone(e, d * math.cos(a), 8 + d * math.sin(a) * .5 - h, (5.4 - 2.6 * RA(j, 3)) * f ** .3, t * 7 + j, 1. * f ** .15, 6, j)
    return two(c, 'earth', 1., st, 'rock')
@fx('e_grasp', 72, 88, 18, .042, 'earth', .15, k=2., oy=62)
def _(c, t, i):
    g = ease(t / .28, 2.4); f = 1 - clamp((t - .76) / .24); c.at(0, 24, 0, 1, .42); c.glow(0, 0, 32, .4 * f, .9); c.ring(27 * g, 1.3, .85 * f); c.ring(21 * g, .7, .5 * f, -t * 3, -t * 3 + 5); [glyph(c, j, *pol(24 * g, j * TAU / 8 + t), 2.2, j * TAU / 8 + t + 1.57, .8 * f, .7) for j in range(8)]
    def st(e):                                                                            # 발밑에서 솟아 안으로 굽는 돌 손가락 다섯
        e.at(0, 24)
        for j, (x, h) in enumerate(((-24, 32), (-13, 42), (24, 32), (13, 42), (0, 27))):
            H = h * g * f ** .7; s_ = -1 if x < 0 else 1; P = [(x + s_ * (3 * math.sin(u * 2.2) - 12 * u * u * (1 if x else 0)), 3 + (4 if x == 0 else 0) - H * u) for u in (0, .34, .66, 1)]
            for (p, q), w, w2 in zip(zip(P, P[1:]), (5.4, 4.6, 3.6), (4.6, 3.6, 1.)): (H > 3) and (e.poly([(p[0] - w, p[1]), (p[0], p[1] + 1), (q[0], q[1]), (q[0] - w2, q[1])], .62), e.poly([(p[0], p[1] + 1), (p[0] + w, p[1]), (q[0] + w2, q[1]), (q[0], q[1])], .30), e.line([(q[0] - w2, q[1]), (q[0] + w2, q[1])], .7, .12))
    o = two(c, 'earth', 1., st, 'rock'); d = like(c); d.at(0, 24); burst(d, t, 9, 14, 34, 3, 1.4, .8, 3); return over(o, d.out('earth'))
@fx('e_armor', 96, 104, 16, .042, 'earth', .4, k=1.7)
def _(c, t, i):
    g = ease(t / .55, 1.6); f = 1 - clamp((t - .78) / .22); w = clamp(1 - abs(t - .6) * 6); c.at(0, 0, 0, 1, 1.25); c.glow(0, 0, 34, (.2 + .5 * w) * f, .8); c.ring(31, 1. + w, (.4 + .6 * w) * f * g); c.at(0, 38, 0, 1, .4); c.ring(34 * g, 1.1, .8 * f, t * 3, t * 3 + 5.4)
    def st(e):
        for j in range(12): a = j * TAU / 12 + (1 - g) * 3.4; r = 1 + .55 * (1 - g); stone(e, 27 * r * math.cos(a), 34 * r * math.sin(a), (6.4 if j % 2 else 5) * clamp(t * 6) * f ** .4, a, f ** .2, 7, j)
    o = two(c, 'earth', 1., st, 'rock')
    if w > 0: r = like(c); [glyph(r, j, 27 * math.cos(j * TAU / 12), 34 * math.sin(j * TAU / 12), 2.4, 0, w, .9) for j in range(1, 12, 2)]; o = over(o, r.out('amber'))
    return o
@fx('e_quake', 296, 296, 14, .042, 'earth', .4, k=1.7, ss=2)
def _(c, t, i):
    f = 1 - clamp((t - .35) / .65); g = ease(t / .45, 1.7); R = 142                          # 발밑에서 뻗는 금과 그 틈의 불빛, 솟는 돌
    c.ring(R * ease(t, 2.), 2.4 * (1 - t) + .6, .8 * (1 - t) ** .6); c.ring(R * .8 * ease(t, 2.), 1., .5 * (1 - t))
    for j in range(11):
        a = j * TAU / 11 + .25 * RA(j); P = bolt(pol(8, a), pol(R * (.72 + .26 * RA(j, 1)), a + .3 * (RA(j, 2) - .5)), 50 + j, .13, 5); n = max(2, int(len(P) * g)); c.trail(P[:n], 5.4 * f ** .6 + .4, .7, .5 * f ** .5, .4 * f ** .5); c.trail(P[:n], 1.9 * f ** .6 + .3, .5, f ** .4, .7 * f ** .5)
        q = P[len(P) // 2]; (n > len(P) // 2) and c.line(bolt(q, (q[0] + 30 * math.cos(a + (.9 if j % 2 else -.9)), q[1] + 30 * math.sin(a + (.9 if j % 2 else -.9))), j, .2, 3)[:max(2, int(9 * clamp(g * 2 - 1)))], 1.3, .8 * f ** .5)
    def st(e):
        for j in range(24): a = j * 2.4; d = 24 + 108 * RA(j, 7); q = clamp((t - d / R * .3) / .6); h = 30 * math.sin(math.pi * q) * (.5 + .6 * RA(j, 8)); (0 < q < 1) and stone(e, d * math.cos(a), d * math.sin(a) - h, (7.5 - 3.5 * RA(j, 9)) * (1 - q) ** .25, q * 6 + j, (1 - q) ** .1, 6, j)
    return two(c, 'amber', 1., st, 'rock')
# ── 강철
def sword(e, L, w, b=1., x=0, y=0, a=0.):
    """칼끝이 +x를 보는 검: 두 면으로 나뉜 날·금빛 가드"""
    p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); e.poly([T(L, 0), T(L * .82, w), T(0, w), T(0, 0)], .5 * b); e.poly([T(L, 0), T(L * .82, -w), T(0, -w), T(0, 0)], .84 * b); e.line([T(1, 0), T(L * .9, 0)], .6, b)
def hilt(e, w, b=1., x=0, y=0, a=0.): p, q = math.cos(a), math.sin(a); T = lambda u, v: (x + u * p - v * q, y + u * q + v * p); e.line([T(0, -w * 2.2), T(0, w * 2.2)], 1.8, .72 * b); e.line([T(-1, 0), T(-w * 2.6, 0)], 1.5, .4 * b); e.disc(*T(-w * 2.9, 0), 1.3, .85 * b)
@fx('t_bolt', 72, 72, 4, .045, 'steel', .55, k=1.5, dirs=17)
def _(c, t, i):
    for j in range(3): c.trail([(-6 - 26 * u, (j - 1) * 3.4) for u in np.linspace(0, 1, 6)], 1.8 if j == 1 else 1., .3, .7 if j == 1 else .45, .1)
    c.glow(8, 0, 14, .26, 1.); sword(c, 30, 3.2, 1., 2, 0); (i % 2) and c.spark(26, -1, 5, 1); return two(c, 'iron', 1., lambda e: hilt(e, 3, 1, 1, 0), 'hilt')
@fx('t_hit', 72, 72, 9, .034, 'steel')
def _(c, t, i):
    f = 1 - t; g = ease(t / .3)
    for a, b in ((-.7, 1.), (.75, .8)): L = 31 * g; p, q = pol(L, a), pol(-L * .8, a); n = (-math.sin(a) * 2.6 * f, math.cos(a) * 2.6 * f); c.poly([p, (n[0], n[1]), q, (-n[0], -n[1])], .6 * b); c.poly([p, (n[0] * .4, n[1] * .4), q, (-n[0] * .4, -n[1] * .4)], b)
    c.spark(0, 0, 13 * f, 1); burst(c, t, 9, 7, 33, 5, .8, 1, 12)
@fx('t_skin', 80, 96, 16, .038, 'steel', .55, k=1.5)
def _(c, t, i):
    g = ease(t / .4); f = 1 - clamp((t - .74) / .26)                                        # 비늘판이 아래에서 위로 덮이고 빛 한 줄이 훑음
    for yy in range(5):
        for xx in range(-1, 3):
            x, y = xx * 16 + (0 if yy % 2 else -8), 32 - yy * 16; on = clamp(g * 7 - yy)
            if on <= 0 or math.hypot(x / 27, y / 42) > 1.04: continue
            z = 1 + .6 * (1 - on); w = clamp(1 - abs((x - y + 60) / 120 - (t - .42) * 2.6) * 5); P = [(x - 7.4 * z, y - 7 * z), (x + 7.4 * z, y - 7 * z), (x + 7.4 * z, y + 3 * z), (x, y + 9 * z), (x - 7.4 * z, y + 3 * z)]; c.poly(P, (.14 + .4 * w) * on * f); c.line(P, .5, (.44 + .4 * w) * on * f, True)
    c.at(0, 40, 0, 1, .4); c.ring(30 * g, 1., .8 * f, -t * 3, -t * 3 + 5.2); c.at(); burst(c, clamp(t * 1.4 - .4), 8, 24, 42, 3, .9, .9 if t > .3 else 0, 8, kind='spark')
@fx('t_orbit', 48, 48, 4, .06, 'steel', .55, k=1.5, dirs=17)
def _(c, t, i): c.trail([(-2 - 18 * u, 2.5 * u * u) for u in np.linspace(0, 1, 6)], 2., .3, .6, .1); sword(c, 21, 2.8, 1., -2, 0); (i == 1) and c.spark(14, -1, 4.5, 1); return two(c, 'iron', 1., lambda e: hilt(e, 2.4, 1, -3, 0), 'hilt')
@fx('t_ringcut', 112, 88, 9, .034, 'steel')
def _(c, t, i):
    c.at(0, 0, 0, 1, .72); f = 1 - t; [c.moon(46, 9 * f ** .6, j * TAU / 3 + t * 4.5, j * TAU / 3 + t * 4.5 + 1.75 * ease(t / .3), .95 * f ** .4) for j in range(3)]
@fx('t_fall', 32, 96, 3, .05, 'steel', .55, k=1.5, oy=90)
def _(c, t, i): c.at(0, 0); c.trail([(0, 8 - 50 * u) for u in np.linspace(0, 1, 8)], 5, .6, .4, .1); sword(c, 38, 3.8, 1., 0, 4, math.pi / 2); (i == 1) and c.spark(-1, 26, 5, 1); return two(c, 'iron', 1., lambda e: hilt(e, 3.4, 1, 0, 3, math.pi / 2), 'hilt')
@fx('t_land', 56, 40, 9, .036, 'steel', oy=26)
def _(c, t, i): f = 1 - t; c.at(0, 6, 0, 1, .4); c.ring(6 + 19 * ease(t), 1.2 * f + .3, .85 * f ** .6); c.at(0, 6); burst(c, t, 8, 3, 25, 4, .8, 1, i // 9 + 3); (t < .35) and c.spark(0, 0, 13 * (1 - t / .35), 1)
import frost, gale, astral, umbra, high, water; [m.install(fx) for m in (frost, gale, astral, umbra)]; high.install(fx, blast, sword, hilt); water.install(fx)
import luna, sol, battle, grand, free; luna.install(fx); sol.install(fx, blast); battle.install(fx); grand.install(fx); free.install(fx)
import swords, heavy, dragons, saint, siege; SW0 = len(FX); swords.install(fx); heavy.install(fx, sword, hilt); siege.install(fx); dragons.install(fx); saint.install(fx); SWORD = set(list(FX)[SW0:])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4, 'core', 'src', 'main')
def main():
    from PIL import Image
    a = sys.argv[1:]; wr = 'write' in a; tb = 'table' in a; a = [x for x in a if x not in ('write', 'table')]; prev = a.pop(0) if a and a[0].startswith('/') else None; names = [n for n in FX if (not a and not tb) or any(n.startswith(x) for x in a)]; its = []; E_ = os.path.join(OUT, 'assets', 'effects'); [os.makedirs(os.path.join(E_, k), exist_ok=True) for k in ('magic', 'sword')]
    for n in names:
        q = FX[n]; W, H = q['w'] // 2, q['h'] // 2; rows = q['dirs'] * (2 if q['mirror'] else 1); cols = columns(q)
        if wr:
            S = np.zeros((-(-q['n'] * rows // cols) * H, cols * W, 4), np.uint8)
            for r in range(rows):
                for i, f in enumerate(frames(n, r)): z = r * q['n'] + i; S[z // cols * H:z // cols * H + H, z % cols * W:z % cols * W + W] = f
            Image.fromarray(S).save(os.path.join(E_, 'sword' if n in SWORD else 'magic', n + '.png')); max(S.shape) > 2048 and print('큼', n, S.shape)
        if prev: its.append((n, frames(n, q['dirs'] // 3 if '-turn' in sys.argv else 0), q['light']))
    if prev:
        os.makedirs(prev, exist_ok=True); [os.remove(os.path.join(prev, f)) for f in os.listdir(prev)]
        for k in range(0, len(its), 7): look.sheet(its[k:k + 7], os.path.join(prev, 'p%02d.png' % (k // 7)), 4, 1900)
        print([[x[0] for x in its[k:k + 7]] for k in range(0, len(its), 7)])
    if tb or (wr and not a):                                                 # table: 그림은 그대로 두고 표만
        L = ['\t%s( "%s", %d, %d, %d, %d, %sf, %sf, %sf, %sf, %d, %s )' % (n.upper(), ('sword/' if n in SWORD else 'magic/') + n, q['w'] // 2, q['h'] // 2, q['n'], columns(q), q['dur'], q['light'], q['ox'] / 2, q['oy'] / 2, q['dirs'], str(q['mirror']).lower()) for n, q in FX.items()]; p = os.path.join(OUT, 'java', 'com', 'shatteredpixel', 'shatteredpixeldungeon', 'effects', 'FxSheet.java')
        open(p, 'w', encoding='utf-8').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FxSheet.txt'), encoding='utf-8').read().replace('@LIST@', ',\n'.join(L)))
def columns(q):
    """한 줄에 몇 장: 방향마다 한 줄(가로로 여러 벌 놓아 2048을 넘지 않게)"""
    W, H = q['w'] // 2, q['h'] // 2; rows = q['dirs'] * (2 if q['mirror'] else 1)
    if rows == 1: return min(q['n'], 2048 // W)
    k = 1
    while -(-rows // k) * H > 2048: k += 1
    return q['n'] * k
if __name__ == '__main__': main()
