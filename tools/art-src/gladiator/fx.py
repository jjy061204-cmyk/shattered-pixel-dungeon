# 검투사 연계 기술의 이펙트 (12-28, 사용자 요청 '너무 화려하거나 이질적이지 않게') : effects/gladiator/*.png
#  원작의 흰 베인 자국·먼지와 같은 결로, 작고 짧게. 원작 도트 굵기 1배, 방향이 있는 것은 0~90도 17줄 (thrower/arcane_fx.py와 같은 규칙)
#   clobber 40칸 7장 : 밀쳐 내는 짧은 충격과 앞으로 밀리는 먼지        guard 32칸 6장 : 쳐내는 순간의 짧은 호와 불똥
#   riposte 48칸 7장 : 되받아 찌르는 가는 줄                          fury 40칸 5장 x (17줄 x 둘) : 엇갈려 긋는 짧은 획
#   slam 48칸 8장 : 내려찍은 자리에 납작하게 번지는 먼지 (방향 없음)    crush 64칸 9장 : 바닥에 갈라지는 금과 튀는 돌조각 (방향 없음)
#  코드 effects/GladiatorFX.java.   python3 fx.py [확인그림.png]
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'thrower'))
import arcane_fx as F, bow_fx as B
A = F.A + 'effects/gladiator/'; os.makedirs(A, exist_ok=True)
field, put, ease, lay, axes, ANG, RA, RB, RC, hx = F.field, F.put, F.ease, B.lay, B.axes, F.ANG, F.RA, F.RB, F.RC, F.hx
WHITE, WA = B.STEEL, (.3, .42, .56, .7, .86, .96)
DUST = [hx(c) for c in ('5c5046', '786a5c', '948474', 'b0a08c', 'ccbea8', 'e8dcc8')]; DA = (.42, .54, .64, .72, .8, .86)
CRACK = [hx(c) for c in ('140e0a', '1c1410', '281c16', '3a2a20', '54402e', '7c6044')]; CA = (.8, .76, .7, .6, .5, .5)

def puff(o, x, y, t, dots, size, k=1.):
    """먼지 덩이: 커지다 옅어지는 작은 둥근 점들"""
    v = np.zeros_like(x)
    for px, py, r in dots: v = np.maximum(v, np.clip(1.15 - np.hypot(x - px, y - py) / max(r, .3), 0, 1) * .8)
    return lay(o, v, DUST, DA, size, k * (1 - t) ** .8)
def clobber(t, deg):
    size = 40; u, w = field(size, deg); f = 1 - t; o = None
    o = puff(o, u, w, t, [(4 + (6 + 3 * RA[i]) * ease(t), (i - 2) * (2.6 + 1.6 * ease(t)), (2.6 + RB[i]) * (.6 + .5 * t)) for i in range(5)], size)
    v = np.zeros_like(u); R = 5 + 7 * ease(t); r = np.hypot((u + 3) / .72, w); v = put(v, (np.abs(r - R) < 1.2 * f + .3) & (u > -1) & (np.abs(w) < R * .8), .9 * f ** .6)
    if t < .45: c = 1 - t / .45; v = put(v, np.abs(u) / (7 * c + .1) + np.abs(w) / (2.6 * c + .1) < 1, 1.); v = put(v, np.abs(w) / (7 * c + .1) + np.abs(u) / (2.6 * c + .1) < 1, 1.)
    return lay(o, v, WHITE, WA, size)
def guard(t, deg):
    u, w = field(32, deg); f = 1 - t; v = np.zeros_like(u); r = np.hypot(u + 5, w); sp = 5.5 + 4 * ease(t); v = put(v, (np.abs(r - 9.5) < 1.1 * f + .3) & (np.abs(w) < sp) & (u > 0), .92 * f ** .5)
    for i in range(6): a = (i / 5 - .5) * 2.4; d = 3 + (5 + 4 * RA[i]) * ease(t, 2.4); v = put(v, np.hypot(u - 4 - np.cos(a) * d, w - np.sin(a) * d) < .95 * f + .15, .95)
    if t < .4: c = 1 - t / .4; v = put(v, (np.abs(u - 5) / (5 * c + .1) + np.abs(w) / (1.6 * c + .1) < 1) | (np.abs(w) / (6 * c + .1) + np.abs(u - 5) / (1.6 * c + .1) < 1), 1.)
    return lay(None, v, WHITE, WA, 32)
def riposte(t, deg):
    u, w = field(48, deg); g = max(0, 1 - t / .75); v = np.zeros_like(u)
    if g > 0: v = B.line(v, u, w, 1.5 * g ** .7 + .2, -18 + 26 * ease(t / .75, 1.5), 12 + 8 * ease(t / .3), .75 + .25 * g)
    for i in range(4): a = ((i + .5) / 4 - .5) * 1.1; d = 7 + (9 + 4 * RB[i]) * ease(t, 1.9); v = put(v, np.hypot(u - np.cos(a) * d, w - np.sin(a) * d) < .95 * (1 - t) + .1, .9) if t > .12 else v
    return lay(None, v, WHITE, WA, 48, 1 - .4 * t)
def fury(t, deg, flip):
    """짧은 획: 왼손 위에서 오른손 아래로, 다음은 반대로"""
    u, w = field(40, deg); s = -1 if flip else 1; a = s * 1.02; p, q = u * np.cos(a) + w * np.sin(a), -u * np.sin(a) + w * np.cos(a); q = q - .022 * p * p + 1.6; L = 13.; h = -L + 2 * L * ease(t / .42, 1.6); e = -L + 2 * L * ease(max(0, t - .3) / .7, 1.5)
    m = (p > e) & (p < h); z = np.clip(np.minimum((p - e) / 7, (h - p) / 2.2), 0, 1); v = put(np.zeros_like(u), m & (np.abs(q) < 1.7 * z * (1 - .4 * t) + .12), 1.02 - np.abs(q) * .24 - .2 * t); return lay(None, v, WHITE, WA, 40)
def slam(t):
    size = 48; x, y = axes(size, 0); f = 1 - t; Y = y - 6; o = None
    o = puff(o, x, Y, t, [(np.cos(a) * (6 + 12 * ease(t)), np.sin(a) * (2.4 + 4.4 * ease(t)) - 3 * t * RB[i], (2.4 + 1.4 * RA[i]) * (.7 + .5 * t)) for i, a in enumerate(np.linspace(0, 2 * np.pi, 11)[:-1])], size)
    v = np.zeros_like(x); R = 6 + 13 * ease(t); e = np.hypot(x, Y / .38); v = put(v, np.abs(e - R) < (1.1 * f + .3) * (1 + 1.4 * np.minimum(1, np.abs(Y) / (R * .38 + .1))), .8 * f ** .7)
    if t < .5:        # 내리긋는 굵은 획
        c = 1 - t / .5; h = 6 * ease(t / .2); top = -17 + 22 * ease(t / .5, 1.4); v = put(v, (y > top) & (y < h) & (np.abs(x - .08 * (y - 6)) < 1.9 * c * np.clip((y - top) / 9, 0, 1) + .15), 1.)
    return lay(o, v, WHITE, WA, size)
rr = np.random.RandomState(5); CR = [[(0., 0.)] for _ in range(6)]
for i in range(6):
    a = i / 6 * 2 * np.pi + .35 + rr.uniform(-.2, .2)
    for _ in range(5): a2 = a + rr.uniform(-.55, .55); px, py = CR[i][-1]; CR[i].append((px + np.cos(a2) * 4.6, py + np.sin(a2) * 3.))
def crush(t):
    size = 64; x, y = axes(size, 0); f = 1 - t; Y = y - 5; o = None; g = 5 * ease(t / .3); d = np.full(x.shape, 99.)
    for p in CR:
        for k in range(5):
            s1 = min(1., g - k)
            if s1 <= 0: break
            (x0, y0), (x1, y1) = p[k], p[k + 1]; dx, dy = (x1 - x0) * s1, (y1 - y0) * s1; L = dx * dx + dy * dy + 1e-9; s = np.clip(((x - x0) * dx + (Y - y0) * dy) / L, 0, 1); d = np.minimum(d, np.hypot(x - x0 - s * dx, Y - y0 - s * dy) / (1.25 - .17 * k))
    al = 1 - ease(max(0, t - .5) / .5, 1.4); o = lay(o, put(np.zeros_like(x), d < 1, .25 + .5 * d), CRACK, CA, size, al)
    o = puff(o, x, Y, t, [(np.cos(a) * (8 + 13 * ease(t)), np.sin(a) * (4 + 6 * ease(t)) - 4 * t * RC[i], (2.2 + 1.3 * RA[i]) * (.7 + .5 * t)) for i, a in enumerate(np.linspace(0, 2 * np.pi, 10)[:-1] + .2)], size, .8)
    v = np.zeros_like(x)
    for i in range(9): a = i / 9 * 2 * np.pi + .1; q = 5 + (12 + 6 * RB[i]) * ease(t, 1.6); h = (9 + 6 * RA[i]) * 4 * t * (1 - t); s = 1.5 * f ** .5 + .2; v = put(v, (np.abs(x - np.cos(a) * q) < s) & (np.abs(Y - np.sin(a) * q * .5 + h) < s * .9), .45 + .4 * RC[i])
    o = lay(o, v, DUST, (.9,) * 6, size, min(1, f * 2)); v = np.zeros_like(x)
    if t < .4: c = 1 - t / .4; v = put(v, (np.abs(x) / (13 * c + .1) + np.abs(Y) / (2.2 * c + .1) < 1) | (np.abs(Y) / (9 * c + .1) + np.abs(x) / (2.2 * c + .1) < 1), 1.)
    return lay(o, v, WHITE, WA, size)

def sheet(name, size, n, fn, rows=ANG):
    o = np.zeros((rows * size, n * size, 4), np.uint8)
    for r in range(rows):
        for f in range(n): o[r * size:(r + 1) * size, f * size:(f + 1) * size] = np.clip(np.round(fn((f + .15) / n, r)), 0, 255).astype(np.uint8)
    o[o[..., 3] == 0] = 0; Image.fromarray(o).save(A + name + '.png'); e = sum(int((o[k::size, :, 3] > 0).sum() + (o[:, k::size, 3] > 0).sum()) for k in (0, size - 1)); print(name, o.shape, '칸 끝에 닿은 점', e); return o
def main(pv=None):
    D = 90 / (ANG - 1); out = [(40, sheet('clobber', 40, 7, lambda t, r: clobber(t, r * D))), (32, sheet('guard', 32, 6, lambda t, r: guard(t, r * D))), (48, sheet('riposte', 48, 7, lambda t, r: riposte(t, r * D))), (40, sheet('fury', 40, 5, lambda t, r: fury(t, r % ANG * D, r >= ANG), ANG * 2)), (48, sheet('slam', 48, 8, lambda t, r: slam(t), 1)), (64, sheet('crush', 64, 9, lambda t, r: crush(t), 1))]
    if pv:
        W = Image.new('RGBA', (600, 340), (84, 80, 72, 255)); y = 0
        for z, o in out:
            for k, r in enumerate((0, 6) if o.shape[0] > z else (0,)): W.alpha_composite(Image.fromarray(o[r * z:r * z + z]), (k * 300, y))
            y += z
        o = out[3][1]; W.alpha_composite(Image.fromarray(o[17 * 40:18 * 40]), (300, 120 + 48)); W.resize((1200, 680), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
