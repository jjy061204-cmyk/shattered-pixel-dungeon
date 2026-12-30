# 동양풍 무기·합성 장비의 타격 이펙트 (12-25) → effects/arms_fx.png 48칸 7장 x 29줄, 원작 도트와 같은 굵기 1배 (코드 effects/ArmsFX.java)
#  평타마다 뜨지 않고 그 무기의 효과가 터졌을 때만 뜸(사용자 취향: 화려하고 난잡하지 않게). 그림을 돌리지 않고 0·45·90도를 따로 찍어 뒤집어 씀
#  0~2 강철 참격(환도 발도·풍화륜·언월도 옆 베기) 3~5 호박빛 큰 참격(참마도) 6~8 귀신 참격(장도) 9~11 용의 참격(용살검·고룡대도) 12~14 부채 바람(철선)
#  15 바람 고리(철선 능력) 16 회전 베기(언월도 능력) 17 룬 파동(룬 대검) 18 타격 별(죽도) 19 어둠의 뿌리(침식) 20 지진(지핵의 마법 막대) 21 빛·어둠 폭발(빛과 어둠의 마법 막대) 22 나락의 폭발(나락의 마법 막대, 3x3칸을 채움) 23~25 범의 발톱(사인검) 26~28 명멸(명멸검)      python3 fx.py [확인그림.png]
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'thrower'))
import arcane_fx as F
A = F.A; hx = F.hx; N = 48; CNT = 7; ease, put, shard = F.ease, F.put, F.shard
LAD = dict(steel=['6c7484', '8c96a6', 'aeb8c4', 'ccd4dc', 'e6ecf0', 'ffffff'], amber=['8a3c10', 'b85c18', 'dc8424', 'f0ac3c', 'fcd478', 'fff4d0'],
           ghost=['3a1c70', '5a30a4', '7c4ad0', '9c6cec', 'c4a0ff', 'f0e4ff'], dragon=['701414', 'a01c18', 'd0341c', 'f06424', 'fcac40', 'fff0b8'],
           wind=['4c8078', '68a094', '88bcac', 'a8d4c4', 'c8ecdc', 'f0fff8'], rune=['125c5c', '1a8482', '26aeac', '40e0d4', '90f4ea', 'e4fffa'],
           root=['3a2450', '5c3a7a', '8a5ca8', 'b02860', 'f03c68', 'ffc0c8'], dawn=['b87820', 'e0a030', 'f8c848', 'ffe27a', 'fff2b4', 'ffffff'], earth=['4c3416', '7a5426', 'a87838', 'e07820', 'ffb040', 'fff0b0'],
           light=['8e8e8e', 'a8a8a8', 'c2c2c2', 'dadada', 'eeeeee', 'ffffff'], tiger=['7a4a10', 'a87018', 'd89c28', 'f4c848', 'ffe894', 'fffbe0'], dark=['20103c', '3c1c70', '5c30a4', '8850dc', 'b888ff', 'ecdcff'])
ALP = (.42, .52, .62, .72, .8, .88)
def paint(v, lad, k=1.):
    o = F.paint(np.clip(v, 0, 1), N, 1.); a = np.zeros_like(o); lv = np.zeros(o.shape[:2], int)
    for i, c in enumerate(F.BLUE): lv[(o[..., :3] == c).all(-1) & (o[..., 3] > 0)] = i + 1
    for i in range(1, 7): a[lv == i] = hx(LAD[lad][i - 1]) + (int(255 * min(1, ALP[i - 1] * k)),)
    return a
def arc(v, u, w, cu, R, wd, a0, a1, b, tail=1.):
    """(cu, 0)을 가운데로 한 반지름 R의 초승달: a0(꼬리) → a1(머리), 머리 쪽이 밝고 두꺼움"""
    r = np.hypot(u - cu, w); a = np.degrees(np.arctan2(w, u - cu)); s = np.clip((a - a0) / max(1e-3, a1 - a0), 0, 1); th = wd * np.sin(np.pi * s ** .8) ** .75 + .25; q = (r - R + th * .5) / th      # 바깥 날은 또렷하고 안쪽은 옅은 초승달
    return put(v, (s > 0) & (s < 1) & (np.abs(q) < 1), b * (.5 + .5 * s ** tail) * (.98 - .5 * np.clip(-q, 0, 1)))
def slash(t, deg, lad, R, wd, sweep, bits=4):
    u, w = F.field(N, deg); v = np.zeros_like(u); h = .35 + .65 * ease(t / .3, 1.6); f = 1 - max(0, t - .35) / .65; a1 = -sweep + 2 * sweep * h; a0 = -sweep + 1.7 * sweep * (max(0, t - .4) / .6) ** 1.3
    v = arc(v, u, w, -R + 4, R, wd * f ** .7, a0, a1, .55 + .45 * f)
    for i in range(bits):
        if t < .2: break
        a = np.radians(-sweep * .5 + sweep * 1.3 * i / max(1, bits - 1)); d = R + 1 + (3 + 5 * F.RA[i]) * ease(t); v = shard(v, u, w, -R + 4 + np.cos(a) * d, np.sin(a) * d, a + .9, 2.6 * f + .2, .9 * f + .2, .8 * f)
    return u, w, v, f
def steel(t, d): u, w, v, f = slash(t, d, 'steel', 16, 2.6, 68, 3); return paint(v, 'steel', .5 + .5 * f)
def amber(t, d): u, w, v, f = slash(t, d, 'amber', 18, 4.2, 66, 4); return paint(v, 'amber', .5 + .5 * f)
def dragon(t, d):
    u, w, v, f = slash(t, d, 'dragon', 17, 3.8, 72, 5); v = arc(v, u, w, -18, 16, 1.5 * f + .1, -58 + 60 * t, -40 + 100 * ease(t / .4), .62 * f)
    return paint(v, 'dragon', .5 + .5 * f)
def ghost(t, d):
    # 한 박자 늦게 따라오는 두 줄기 참격과 피어오르는 귀화
    u, w, v, f = slash(t, d, 'ghost', 16, 2.6, 70, 0); g = max(0, t - .18) / .82
    if g > 0: v = arc(v, u, w, -6, 15, 2.1 * (1 - g) ** .6 + .1, -62 + 80 * g ** 1.5, -30 + 92 * ease(g / .4), .7 * (1 - g) ** .5)
    for i in range(4):
        x = (i - 1.5) * 6 + 2 * np.sin(t * 5 + i); y = 6 - 13 * ease(t, 1.4) - 3 * F.RA[i]; X, Y = F.field(N, 0); z = max(0, 1 - t) ** .7
        if t > .1: v = shard(v, -Y, X, -y, x, 0, 3.4 * z + .2, 1.3 * z + .2, .62 * z + .2)
    return paint(v, 'ghost', .45 + .55 * f)
def wind(t, d):
    u, w = F.field(N, d); v = np.zeros_like(u); f = 1 - t
    for i, (dl, R) in enumerate(((0, 13), (.14, 14), (.28, 15))):
        g = min(1, max(0, t - dl) / (1 - dl))
        if t >= dl: v = arc(v, u, w, -R + 1 + 11 * ease(g), R, 1.5 * (1 - g) ** .6 + .2, -46 + 6 * i, 46 - 6 * i, .85 * (1 - g) ** .5, .3)
    return paint(v, 'wind', .5 + .5 * f)
def ring(t, lad, r0, r1, wd, turn, blades):
    """몸 둘레를 도는 초승달 날들이 밖으로 번짐"""
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - max(0, t - .35) / .65; R = r0 + (r1 - r0) * ease(t); r = np.hypot(u, w); a = np.degrees(np.arctan2(w, u))
    for i in range(blades):
        s = ((turn * ease(t, 1.7) + 360 / blades * i - a) % 360) / (300 / blades); th = wd * f ** .6 * np.clip(1 - s, 0, 1) ** .7
        v = put(v, (s < 1) & (np.abs(r - R + th * .3) < th), (1.02 - .6 * s) * (.5 + .5 * f))
    return paint(v, lad, .5 + .5 * f)
def rune(t):
    # 룬 파동: 퍼지는 고리 둘과 그 사이의 룬 눈금
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - t; r = np.hypot(u, w); R = 5 + 17 * ease(t, 2.)
    v = put(v, np.abs(r - R) < 1.7 * f + .35, .95 * f ** .5 + .05); v = put(v, np.abs(r - R * .66) < .9 * f + .25, .6 * f ** .5)
    for i in range(8):
        a = i / 8 * 2 * np.pi + .2; d = R * .83; x, y = u - np.cos(a) * d, w - np.sin(a) * d; p, q = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); z = f ** .4
        v = put(v, (np.abs(q) < .75) & (np.abs(p) < 1.9 * z) | (i % 2 == 0) & (np.abs(p) < .75) & (np.abs(q) < 1.8 * z), .85 * z)
    if t < .3: v = put(v, r < 5 * (1 - t / .3), 1.)
    return paint(v, 'rune', .45 + .55 * f)
def star(t):
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - t; L = 5 + 6 * ease(t / .4)
    v = put(v, (np.abs(u) / (1.9 * f + .1) + np.abs(w) / (L * f + .1) < 1) | (np.abs(w) / (1.9 * f + .1) + np.abs(u) / (L * f + .1) < 1), 1.)
    for i in range(4): a = np.pi / 4 + i * np.pi / 2; d = 4 + 8 * ease(t); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2.8 * f + .2, .9 * f + .2, .85)
    return paint(v, 'steel', .5 + .5 * f)
def roots(t):
    # 침식이 터짐: 바닥에서 솟은 뿌리 여섯 가닥이 휘며 벌어지고, 가운데의 붉은 눈빛이 꺼짐
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - max(0, t - .45) / .55; g = ease(t / .4, 1.8)
    for i in range(7):
        a0 = -np.pi / 2 + (i - 3) * .62; L = (12 + 5 * F.RA[i]) * g; bend = (.5 + .5 * F.RB[i]) * (1 if i % 2 else -1)
        for s in np.linspace(0, 1, 26):
            a = a0 + bend * s * s; x, y = np.cos(a) * L * s, np.sin(a) * L * s * .9 + 5 - 3 * s; wd = (2.1 * (1 - s) ** .8 + .35) * f ** .6
            v = np.maximum(v, np.where(np.hypot(u - x, w - y) < wd, (.26 + .24 * (1 - s)) * (.75 + .25 * f), 0))
        for s in (.45, .75):
            a = a0 + bend * s * s; v = shard(v, u, w, np.cos(a) * L * s, np.sin(a) * L * s * .9 + 5 - 3 * s, a + (1.2 if i % 2 else -1.2), 2.4 * f + .1, .8 * f + .1, .42)
    c = max(0, 1 - t / .7); r = np.hypot(u / 1.5, w - 3); v = put(v, r < 4.2 * c ** .6, 1. - r * .09)
    for i in range(6): a = i * 1.05 + .4; d = 6 + 13 * ease(t); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2.2 * f * (1 - t) + .1, .9 * (1 - t) + .1, .78)
    return paint(v, 'root', .9 + .6 * f)
def quake(t):
    # 땅이 갈라짐: 납작한 고리와 솟구치는 돌조각, 틈의 불빛
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - t; R = 5 + 16 * ease(t, 2.); r = np.hypot(u, (w - 3) * 1.5); v = put(v, np.abs(r - R) < 2. * f + .3, .5 * f ** .5 + .05)
    for i in range(7):
        a = i / 7 * 2 * np.pi + .35; L = 18 * ease(t / .35); x, y = u, (w - 3) * 1.4; p = x * np.cos(a) + y * np.sin(a); q = -x * np.sin(a) + y * np.cos(a) + 1.3 * np.sin(p * .8 + i)
        v = put(v, (p > 1) & (p < L) & (np.abs(q) < 1.5 * f ** .7 * (1 - p / 22)), np.clip(.98 - p * .022, 0, 1) * f ** .35)
    for i in range(9): a = i / 9 * 2 * np.pi; d = 5 + 13 * ease(t) * (.7 + .5 * F.RA[i]); h = (12 + 6 * F.RB[i]) * np.sin(np.pi * min(1, t * 1.05)); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d * .6 + 3 - h, a + t * 4, 2.6 * f ** .4, 1.9 * f ** .4, .42)
    return paint(v, 'earth', .7 + .5 * f)
def polar(t):
    # 빛과 어둠이 맞부딪힘: 왼쪽 위는 금빛, 오른쪽 아래는 보랏빛 반고리와 별
    u, w = F.field(N, 0); v = np.zeros_like(u); f = 1 - t; r = np.hypot(u, w); R = 4 + 16 * ease(t, 2.2); v = put(v, np.abs(r - R) < 2.2 * f + .3, .9 * f ** .5 + .05); v = put(v, np.abs(r - R * .62) < 1. * f + .2, .6 * f ** .5)
    p, q = (u + w) / 2 ** .5, (u - w) / 2 ** .5; L = 6 + 14 * ease(t / .4); v = put(v, np.abs(q) / (L * f ** .5 + .1) + np.abs(p) / (2.4 * f + .1) < 1, 1.)
    for i in range(10): a = i / 10 * 2 * np.pi + .3; d = 6 + 15 * ease(t); v = shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 3. * f + .1, 1.1 * f + .1, .85 * f ** .3)
    A1, B1 = paint(v, 'light', .55 + .5 * f), paint(v, 'dark', .7 + .4 * f); y, x = np.mgrid[0:N, 0:N]; m = (x + y) < N - 1; return np.where(m[..., None], A1, B1).astype(np.uint8)
def abyss(t):
    # 나락의 폭발: 맞은 칸에서 어둠이 뾰족하게 터져 3x3칸을 덮고, 안쪽부터 뜯겨 나가며 사그라짐. 붉은 심지와 튀는 조각
    u, w = F.field(N, 0); v = np.zeros_like(u); r = np.hypot(u, w); a = (np.arctan2(w, u) / (2 * np.pi)) % 1; f = 1 - max(0, t - .25) / .75; G = ease(t / .45, 2.4); n = 13; k = (a * n + .3).astype(int) % n; q = np.abs((a * n + .3) % 1 - .5) * 2
    R = G * (13.5 + 9.5 * F.RA[k] ** .7 * (1 - q) ** 1.2 + 2.5 * (1 - q)); hole = 19 * max(0, t - .3) / .7 * (1 + .25 * np.sin(a * 2 * np.pi * 7 + 2)) if t > .3 else 0 * r
    v = put(v, (r < R) & (r > hole), np.clip(.2 + .34 * r / np.maximum(R, 1), 0, .6) * (.55 + .45 * f)); v = put(v, (r < R) & (r > R - 1.6 * f - .3) & (r > hole), .56 * (.5 + .5 * f))
    for i in range(9):
        z = i / 9 * 2 * np.pi + .35; L = R.max() * (.62 + .3 * F.RB[i]); p, h = u * np.cos(z) + w * np.sin(z), -u * np.sin(z) + w * np.cos(z); v = put(v, (p > 2 + hole.max() * .5) & (p < L) & (np.abs(h) < 1.5 * (1 - p / (L + 1)) * f ** .5 + .15), .7 * f ** .6)
    c = max(0, 1 - t / .5); v = put(v, r < 8.5 * c ** .6, 1.04 - r * .055)
    for i in range(12): z = i / 12 * 2 * np.pi + .1; d = 5 + (15 + 5 * F.RB[i]) * ease(t, 2.); v = shard(v, u, w, np.cos(z) * d, np.sin(z) * d, z, 3. * (1 - t) ** .6 + .1, 1.2 * (1 - t) ** .6 + .1, .8) if t > .1 else v
    return paint(v, 'root', .85 + .55 * f)
def tiger(t, d):
    # 범의 발톱: 나란한 세 줄 할퀸 자국이 차례로 그어지고, 끝마다 별 하나가 반짝 (사인검)
    u, w = F.field(N, d); v = np.zeros_like(u); f = 1 - max(0, t - .45) / .55
    for i in range(3):
        g = min(1, max(0, t - .07 * i) / (1 - .07 * i)); L = -17 + 34 * ease(g / .42, 1.8); T = -17 + 34 * (max(0, g - .45) / .55) ** 1.4; c = (i - 1) * 7.5; bend = (w / 17) ** 2 * 3.2
        s = np.clip((w - T) / max(.1, L - T), 0, 1); th = (2.5 if i == 1 else 2.) * f ** .5 * np.sin(np.pi * np.clip(s, .02, .98) ** .7) ** .7 + .15; q = (u - c + bend) / th
        v = put(v, (w > T) & (w < L) & (np.abs(q) < 1), (.55 + .45 * s) * (1 - .35 * np.abs(q)))
        if .3 < t: z = np.sin(np.pi * min(1, (t - .3) / .7)); x, y = u - c + 3.2, w - 15 + 3 * abs(i - 1); v = put(v, np.abs(x) / (4.2 * z + .1) + np.abs(y) / (1.2 * z + .1) < 1, 1.); v = put(v, np.abs(y) / (4.2 * z + .1) + np.abs(x) / (1.2 * z + .1) < 1, 1.)
    return paint(v, 'tiger', .55 + .5 * f)
def flicker(t, d):
    # 명멸: 빛의 참격이 번쩍 지나가고, 같은 자리를 어둠의 참격이 거꾸로 따라가며 꺼뜨림 (명멸검)
    u, w = F.field(N, d); f = 1 - max(0, t - .25) / .45; f = max(0, f); v = np.zeros_like(u)
    if f > 0: v = arc(v, u, w, -12, 16, 2.6 * f ** .7 + .1, -68 + 60 * max(0, t - .2), -68 + 136 * ease(t / .3, 1.6), .6 + .4 * f)
    A1 = paint(v, 'dawn', .6 + .5 * f); g = max(0, t - .3) / .7; k = np.zeros_like(u)
    if g > 0: k = arc(k, u, -w, -12, 16, 2.4 * (1 - g) ** .6 + .1, -68 + 90 * g ** 1.6, -68 + 136 * ease(g / .4, 1.6), .75 * (1 - g) ** .5)
    B1 = paint(k, 'dark', .75 + .4 * (1 - g)); return np.where(A1[..., 3:] >= B1[..., 3:], A1, B1).astype(np.uint8)
ROWS = [(fn, d) for fn in (steel, amber, ghost, dragon, wind) for d in (0, 45, 90)] + [(lambda t: ring(t, 'wind', 9, 21, 2.2, 200, 4), None), (lambda t: ring(t, 'steel', 13, 18, 4.2, 330, 2), None), (rune, None), (star, None), (roots, None), (quake, None), (polar, None), (abyss, None)] + [(fn, d) for fn in (tiger, flicker) for d in (0, 45, 90)]
def main(pv=None):
    o = np.zeros((len(ROWS) * N, CNT * N, 4), np.uint8)
    for r, (fn, d) in enumerate(ROWS):
        for k in range(CNT): t = (k + .2) / CNT; o[r * N:r * N + N, k * N:k * N + N] = fn(t) if d is None else fn(t, d)
    im = Image.fromarray(o); im.save(A + 'effects/arms_fx.png'); print(im.size)
    if pv:
        rows = [1, 4, 7, 10, 16, 17, 21, 26, 27, 28]; W = Image.new('RGBA', (2 * CNT * N + 8, 5 * N), (70, 62, 56, 255))
        for j, r in enumerate(rows): W.alpha_composite(im.crop((0, r * N, CNT * N, r * N + N)), (j % 2 * (CNT * N + 8), j // 2 * N))
        W.resize((W.width * 2, W.height * 2), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
