# 영혼의 마법궁 이펙트 3판 (12-25, 사용자 요청 '화살과 안 맞는 데를 방향별로 맞추고, 더 잘 보이는 피격 이펙트를 중심으로')
#  쏘는 방향마다 따로 찍음: 0~90도를 5.625도씩 17줄, 나머지 방향은 게임에서 좌우·위아래로 뒤집음 (그림을 돌리지 않으므로 도트가 안 깨지고 화살이 나는 줄과 2.8도 안쪽으로 맞음)
#   effects/arcane_hit.png  64칸 10장 x 17줄 : 명중 — 몸을 꿰뚫은 빛의 창, 꿰인 자리에서 벌어지는 마법진, 나간 쪽으로 튀는 수정 조각
#   effects/arcane_crit.png 72칸 10장 x 17줄 : 치명타 — 창이 길고 마법진이 둘, 조각이 많고 심지에 별빛
#   effects/arcane_shot.png 32칸 5장 x 17줄  : 쏘는 순간 활 앞의 작은 섬광 (빈 곳에 떨어졌을 때도)
#  빛깔은 맑고 비치는 푸른빛 한 갈래. 단마다 불투명도가 다르고(가장자리 옅게, 심지 또렷하게) 게임에서 보통 겹치기 + 빛 섞기로 두 번 그림(ArcaneBowFX.draw) — 그래서 tone.py(짙게)는 거치지 않음
#  코드 effects/ArcaneBowFX.java.   python3 arcane_fx.py [확인그림.png],  실제 화면 위 확인은 mock_arcane.py
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
BLUE = [hx(c) for c in ('1a78ff', '1f94ff', '30b0ff', '4cccff', '88e8ff', 'e4fbff')]
ALPHA = (.16, .20, .25, .31, .39, .50)
ANG = 17; SS = 3
ease = lambda t, p=2.4: 1 - (1 - min(1, max(0, t))) ** p
rng = np.random.RandomState(11); RA, RB, RC = rng.rand(32), rng.rand(32), rng.rand(32)

def field(size, deg):
    """칸 하나를 3x3으로 나눈 점들의 (u, w): u = 나는 쪽, w = 그 옆"""
    n = size * SS; c = (np.arange(n) + .5) / SS - size / 2; x, y = np.meshgrid(c, c); a = np.radians(deg)
    return x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a)
def paint(v, size, k):
    v = v.reshape(size, SS, size, SS); m = v.mean((1, 3)) * .55 + v.max((1, 3)) * .45                    # 가는 모양도 끊기지 않게
    m = np.where((v > .08).mean((1, 3)) < .3, 0, m); o = np.zeros((size, size, 4), np.uint8); lv = np.clip((m * 6.6).astype(int), 0, 6)
    for i in range(1, 7): o[lv == i] = BLUE[i - 1] + (int(255 * min(1, ALPHA[i - 1] * k)),)
    return o
def put(v, m, val): return np.maximum(v, np.where(m, val, 0))
def shard(v, u, w, pu, pw, a, ln, wd, b):
    x, y = (u - pu) * np.cos(a) + (w - pw) * np.sin(a), -(u - pu) * np.sin(a) + (w - pw) * np.cos(a); m = np.abs(np.where(x > 0, x / ln, x / (ln * 1.7))) + np.abs(y) / wd
    return put(v, m < 1, b * (1 - m * .45))

def hit(t, deg, size, big):
    u, w = field(size, deg); v = np.zeros_like(u); K = 1.16 if big else 1.
    # 1) 몸을 꿰뚫은 빛의 창: 들어온 쪽은 짧고 나간 쪽으로 길게, 앞으로 쏠리며 가늘어짐
    f = max(0, 1 - t / .62); go = ease(t / .3)
    if f > 0:
        tail, head = (-17 + 21 * ease(t / .6, 1.6)) * K, (13 + 15 * go) * K; s = (u - tail) / (head - tail); W = (3. if big else 2.3) * f ** .75
        prof = np.clip(np.minimum(s / .55, (1 - s) / .45), 0, 1) ** .8; q = np.abs(w) / (W * prof + 1e-3); v = put(v, (s > 0) & (s < 1) & (q < 1), (1.06 - q * .5) * (.55 + .45 * f))
    # 2) 심지의 섬광
    c = max(0, 1 - t / .26)
    if c > 0:
        r = np.hypot(u, w); v = put(v, r < 4.4 * K * c ** .6, 1.05 - r * .11)
        if big: v = put(v, (np.abs(u) / 2.2 + np.abs(w) / 19 < c), .92); v = put(v, (np.abs(u - w) / 2.6 + np.abs(u + w) / 15 < c) | (np.abs(u + w) / 2.6 + np.abs(u - w) / 15 < c), .6)
    # 3) 꿰인 자리에서 벌어지는 마법진 (나는 쪽에 수직으로 선 납작한 고리와 룬 눈금)
    for j in range(2 if big else 1):
        tt = t - .05 - j * .12
        if tt < 0: continue
        R = (8 + (9.5 - 4 * j) * ease(tt / .6)) * K; cu = 1 + 3 * ease(tt) + 11.5 * j; sq = .33; b = (1 - tt) ** .62; e = np.hypot((u - cu) / sq, w); th = np.arctan2(w, (u - cu) / sq)
        gap = np.sin(th * 5 + 1.2 + tt * 2) > -1.25 + max(0, tt - .3) * 2.7; tk = (.72 + .5 * (1 - tt) ** 2) * (1 + .9 * np.abs(u - cu) / (R * sq + .1))
        v = put(v, (np.abs(e - R) < tk) & gap, (.86 - .2 * j) * b)
        if not j:
            for i in range(8):
                a = i / 8 * 2 * np.pi + .3 + tt * 1.6; Q = R * .66; v = put(v, (np.abs(u - cu - np.cos(a) * Q * sq) < .75) & (np.abs(w - np.sin(a) * Q) < .95), .8 * b)
    # 4) 나간 쪽으로 부채꼴로 튀는 수정 조각, 5) 들어온 쪽으로 짧게 튀는 조각
    n = 12 if big else 8
    for i in range(n):
        a = ((i + .5) / n - .5) * 1.5 + (RA[i] - .5) * .16; d = (7 + (14 + 8 * RB[i] - 5 * abs(a)) * ease(t, 2.1)) * K; z = max(0, 1 - t) ** .65 * (.72 + .5 * RC[i]); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 3.9 * z + .3, 1.4 * z + .3, .98 - t * .3) if t > .1 else v
    for i in range(6 if big else 4):
        s = -1 if i % 2 else 1; a = s * (2.15 + .55 * RB[i + 16]); d = (3 + (6 + 5 * RA[i + 16]) * ease(t, 2.6)) * K; z = max(0, 1 - t * 1.25) ** .7 * .72; v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2.9 * z + .2, 1.25 * z + .2, .86 - t * .3) if .1 < t < .8 else v
    return paint(np.clip(v, 0, 1), size, (1.1 if big else 1.) * (1 - .72 * max(0, t - .45) / .55))

def shot(t, deg):
    # 활 앞의 작은 섬광: 앞으로 뾰족한 빛과 뒤로 휜 초승달
    u, w = field(32, deg); v = np.zeros_like(u); f = 1 - t; s = (u + 6) / (10 + 8 * ease(t)); q = np.abs(w) / (2.6 * f * np.clip(1 - s, 0, 1) + 1e-3); v = put(v, (s > 0) & (s < 1) & (q < 1), (1.02 - q * .5) * f ** .5)
    R = 5 + 7 * ease(t); r = np.hypot((u + R * .55) / .8, w); v = put(v, (np.abs(r - R) < 1.15 * f + .4) & (u > -R * .1) & (np.abs(w) < R * .92), .78 * f ** .8)
    for i in range(4):
        a = (-1 if i % 2 else 1) * (.55 + .4 * RA[i + 24]); d = 5 + 8 * ease(t); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2.2 * f + .2, .9 * f + .2, .8)
    return paint(np.clip(v, 0, 1), 32, 1 - .5 * t)

def sheet(name, size, n, fn):
    o = np.zeros((ANG * size, n * size, 4), np.uint8)
    for r in range(ANG):
        for f in range(n): o[r * size:(r + 1) * size, f * size:(f + 1) * size] = fn((f + .15) / n, r * 90 / (ANG - 1))
    Image.fromarray(o).save(A + 'effects/' + name + '.png'); e = np.concatenate([o[::size, :, 3].ravel(), o[size - 1::size, :, 3].ravel(), o[:, ::size, 3].ravel(), o[:, size - 1::size, 3].ravel()]); print(name, o.shape, '칸 끝에 닿은 점', int((e > 0).sum())); return o

def main(pv=None):
    h = sheet('arcane_hit', 64, 10, lambda t, d: hit(t, d, 64, False)); c = sheet('arcane_crit', 72, 10, lambda t, d: hit(t, d, 72, True)); s = sheet('arcane_shot', 32, 5, shot)
    if pv:
        W = Image.new('RGBA', (720, 64 * 4 + 72 * 2 + 32), (84, 80, 72, 255)); y = 0
        for r in (0, 4, 8, 16): W.alpha_composite(Image.fromarray(h[r * 64:r * 64 + 64]), (0, y)); y += 64
        for r in (0, 8): W.alpha_composite(Image.fromarray(c[r * 72:r * 72 + 72]), (0, y)); y += 72
        for i, r in enumerate((0, 8, 16)): W.alpha_composite(Image.fromarray(s[r * 32:r * 32 + 32]), (i * 170, y))
        W.resize((W.width * 2, W.height * 2), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
