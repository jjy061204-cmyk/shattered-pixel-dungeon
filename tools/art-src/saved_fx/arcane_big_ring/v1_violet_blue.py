# [보관본] 게임 파일은 건드리지 않고 이 폴더의 out_v1_violet_blue.png로 씀. 쓰임은 README.md
# 영혼의 마법궁 이펙트 (12-25) → effects/arcane_bow.png 480x160, 원작 도트와 같은 굵기(1배)
#  0줄 쏘는 순간의 마법진 48x48 8장(오른쪽을 봄, 게임에서 쏘는 쪽으로 돌림) · 1줄 명중 48x48 10장 · 2줄 치명타 명중(금빛) 48x48 10장 · 3줄 꿰뚫는 빛줄기 64x16 6장
#  코드 effects/ArcaneBowFX.java.   python3 arcane_fx.py [확인그림.png]
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
sys.path.insert(0, os.path.join(HERE, '..', '..', 'summoner')); import tone
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
BLUE = [hx(c) for c in ('4038b4', '5a5ae4', '5a96fa', '52dcff', 'c8f8ff', 'ffffff')]
GOLD = [hx(c) for c in ('a84c18', 'd87820', 'f6a830', 'ffd45a', 'fff0b4', 'ffffff')]
rng = np.random.RandomState(7)
ease = lambda t: 1 - (1 - t) ** 2.4

def paint(v, lad, al=1.):
    h, w = v.shape; o = np.zeros((h, w, 4), np.uint8); lv = np.clip((v * 6).astype(int), 0, 6)
    for k in range(1, 7): o[lv == k] = lad[k - 1] + (int(255 * al * (.62 + .07 * k) if al < 1 else 255),)
    return o

def grid(w, h): y, x = np.mgrid[0:h, 0:w]; return x - (w - 1) / 2, y - (h - 1) / 2

def hit(t, lad, big):
    x, y = grid(48, 48); r = np.hypot(x, y); th = np.arctan2(y, x); v = np.zeros((48, 48)); g = ease(t)
    L, W = (23 if big else 18) * min(1, .45 + t * 2.2), (2.6 if big else 2.) * (1 - t) ** .8 + .25
    for ax, ay, k in ((x, y, 1.), (y, x, 1.), ((x + y) * .7071, (x - y) * .7071, .56), ((x - y) * .7071, (x + y) * .7071, .56)):      # 네 갈래 큰 빛과 비스듬한 작은 빛
        d = np.abs(ax) / (L * k); s = np.abs(ay) / (W * k + .25); v = np.maximum(v, np.where((d < 1) & (s < 1 - d * .85), 1.05 - d * .5 - s * .35 - t * .75, 0))
    v = np.maximum(v, np.where(r < 6.5 * (1 - t * 1.5), 1.1 - r * .05, 0))                                                          # 한가운데 섬광
    R = 6 + (15 if big else 11) * g; gap = np.sin(th * 5 + 1.1 + t * 1.5) > -1.2 + t * 2                                             # 퍼지며 끊어지는 가는 고리
    v = np.maximum(v, np.where((np.abs(r - R) < .62 + .7 * (1 - t) ** 2) & gap & (t > .05), .74 - t * .4, 0))
    n = 11 if big else 8
    for i in range(n):                                                                                                             # 튀는 수정 조각: 바깥으로 갈수록 작아지는 마름모
        a = i / n * 2 * np.pi + .22 + rr[i]; q = 6 + (12 + rs[i] * 6) * g * (1.12 if big else 1); px, py = np.cos(a) * q, np.sin(a) * q; z = (1 - t) ** .7 * (.75 + .5 * rs[i])
        u, w_ = (x - px) * np.cos(a) + (y - py) * np.sin(a), -(x - px) * np.sin(a) + (y - py) * np.cos(a); m = np.abs(u) / (4.2 * z + .2) + np.abs(w_) / (1.9 * z + .2)
        v = np.maximum(v, np.where((m < 1) & (t > .04), 1. - m * .45 - t * .35, 0))
    return paint(np.clip(v, 0, .999), lad)

def ring(t):
    # 쏘는 쪽에 수직으로 선 마법진: 납작한 타원 둘과 그 사이의 룬 눈금, 가운데를 뚫고 나가는 빛
    x, y = grid(48, 48); v = np.zeros((48, 48)); g = ease(min(1, t * 1.6)); f = max(0, 1 - max(0, t - .35) / .65); sq = .34
    for R, tk, b in ((17 * g + 2, 1.25, .8), (11.5 * g + 1.5, .95, .66)):
        e = np.hypot(x / sq, y); v = np.maximum(v, np.where(np.abs(e - R) < tk * (1 + .9 * np.abs(x) / (R * sq + .1)), b * (.35 + .65 * f), 0))
    for i in range(10):
        a = i / 10 * 2 * np.pi + t * 1.4; R = 14.3 * g + 1.8; px, py = np.cos(a) * R * sq, np.sin(a) * R
        v = np.maximum(v, np.where((np.abs(x - px) < .9) & (np.abs(y - py) < 1.1), .95 * (.3 + .7 * f), 0))
    s = np.abs(y) / (2.6 * f + .2); d = (x + 4) / 24; v = np.maximum(v, np.where((d > 0) & (d < 1) & (s < 1 - d), (1.02 - d * .5 - s * .3) * f, 0))
    return paint(np.clip(v, 0, .999), BLUE)

def streak(t):
    x, y = np.mgrid[0:16, 0:64][::-1]; y = y - 7.5; u = x / 63; W = (3.4 * (1 - t) ** 1.2 + .4) * (.35 + .65 * u); s = np.abs(y) / W; keep = u > t * .75 - .1
    v = np.where((s < 1) & keep, (.95 - s * .5) * (.45 + .55 * u) * (1 - t * .55), 0)
    n = (np.sin(x * .7 + t * 9) + np.sin(x * .31 - t * 5)) * .5; v = np.maximum(v, np.where((np.abs(y - n * (2 + 3.4 * t)) < .6) & keep, .55 * (1 - t * .6), 0))         # 둘레를 감는 실빛
    return paint(np.clip(v, 0, .999), BLUE)

rr = rng.rand(16) * .5; rs = rng.rand(16)
def main(pv=None):
    out = np.zeros((160, 480, 4), np.uint8)
    for f in range(8): out[0:48, f * 48:f * 48 + 48] = tone.soft(ring(f / 7.6), BLUE[3], 1 - max(0, f - 3) * .14)
    for f in range(10):
        out[48:96, f * 48:f * 48 + 48] = tone.soft(hit(f / 10, BLUE, False), BLUE[3], 1 - f * .055); out[96:144, f * 48:f * 48 + 48] = tone.soft(hit(f / 10, GOLD, True), GOLD[2], 1 - f * .055)
    for f in range(6): out[144:160, f * 64:f * 64 + 64] = tone.soft(streak(f / 6), BLUE[3], 1 - f * .09)
    im = Image.fromarray(out); im.save(os.path.join(HERE, 'out_v1_violet_blue.png'))
    if pv: b = Image.new('RGBA', im.size, (84, 80, 72, 255)); b.alpha_composite(im); b.resize((im.width * 3, im.height * 3), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
