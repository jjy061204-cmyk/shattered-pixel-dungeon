# 사냥꾼의 원래 영혼의 활과 변형 활 셋의 소소한 화살 이펙트 (12-25, 사용자 요청) — 원작 영혼 화살 도트(items.png 2줄 9칸, 11x11)의 모양·반투명 외곽선 그대로 빛깔과 한두 칸 장식만
#  items.png 53줄 3칸 저격의 활 화살(잿빛 강철) · 5칸 생명의 활 화살(풀빛 대·잎 촉·분홍 꽃잎 깃) · 16칸 표적의 활 화살(붉고 흰 띠)
#  effects/bow_hits.png 32칸 7장 x 36줄 : 0~16줄 저격의 활 명중(가는 은빛 창, 0~90도 5.625도씩 — arcane_fx.py와 같은 규칙) · 17줄 그 치명타 별빛 · 18줄 표적의 활 명중(조여드는 과녁) · 19~35줄 원래 영혼의 활 명중(옅은 영혼 빛 조각, 0~90도 — 마법궁보다 훨씬 작고 수수하게, 사용자 요청)
#  생명의 활 명중과 셋의 꼬리는 알갱이(ArcaneBowFX.Mote)로만.   python3 bow_arrows.py [확인그림.png]
import os, sys
import numpy as np
from PIL import Image
import arcane_fx as F
A = F.A; hx = F.hx; OUT = (0, 0, 0, 102)
def base():
    im = Image.open(A + 'sprites/items.png').convert('RGBA').crop((128, 16, 139, 27)); g = {}
    for y in range(11):
        for x in range(11):
            p = im.getpixel((x, y))
            if p[3]: g[(x, y)] = 's' if p[2] == 255 else 'o'
    return g
def arrow(col, extra=()):
    g = base(); im = Image.new('RGBA', (11, 11)); ex = {q: c for q, c in extra}
    for q, k in g.items(): im.putpixel(q, OUT if k == 'o' else hx(col[q]) + (225,))
    for q, c in ex.items(): im.putpixel(q, hx(c) + (225,))
    for (x, y) in ex:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < 11 and 0 <= q[1] < 11 and im.getpixel(q)[3] == 0: im.putpixel(q, OUT)
    return im
HEAD, SHAFT, TAIL = [(9, 1), (8, 1), (9, 2), (8, 2), (7, 3)], [(6, 4), (5, 5), (4, 6), (3, 7)], [(2, 8), (1, 8), (2, 9)]
def col(h, s, t): return dict(zip(HEAD + SHAFT + TAIL, h + s + t))
ARROWS = [
 (3, arrow(col(['ffffff', 'dfe9f4', 'b4c2d2', 'dfe9f4', 'b4c2d2'], ['98a4b2', '98a4b2', '7e8996', '7e8996'], ['c4ccd6', 'eef4fa', 'a4aeba']))),
 (5, arrow(col(['f0ffc0', 'a8ec68', '64c04c', 'a8ec68', '64c04c'], ['b48a54', 'b48a54', '94703e', '94703e'], ['e878ac', 'ffb0d4', 'ffb0d4']), [((5, 4), '7cd860'), ((5, 6), '4cac44')])),
 (16, arrow(col(['ffffff', 'ff6a5c', 'c8322c', 'ff6a5c', 'e84a40'], ['fff4ec', 'e84a40', 'fff4ec', 'e84a40'], ['fff4ec', 'ff6a5c', 'c8322c']))),
]

def paint(v, lad, al, size=32):
    o = F.paint(v, size, 1.); a = np.zeros_like(o); lv = np.zeros(o.shape[:2], int)
    for i, c in enumerate(F.BLUE): lv[(o[..., :3] == c).all(-1) & (o[..., 3] > 0)] = i + 1
    for i in range(1, 7): a[lv == i] = lad[i - 1] + (int(255 * al[i - 1]),)
    return a
STEEL = [hx(c) for c in ('5c7490', '7890ac', '98b0c8', 'b8cce0', 'dce8f4', 'ffffff')]
def glint(t, deg):
    # 가늘고 곧은 은빛 창 하나와 나간 쪽의 작은 불똥 셋
    u, w = F.field(32, deg); v = np.zeros_like(u); f = 1 - t; tail, head = -7 + 14 * F.ease(t, 1.6), 6 + 8 * F.ease(t / .5); s = (u - tail) / (head - tail); q = np.abs(w) / (1.5 * f ** .6 * np.clip(np.minimum(s / .5, (1 - s) / .5), 0, 1) + .25)
    v = F.put(v, (s > 0) & (s < 1) & (q < 1), (1.04 - q * .4) * f ** .5)
    for i, a in enumerate((-.6, .15, .75)): d = 5 + (6 + 3 * F.RB[i]) * F.ease(t); v = F.shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 2. * f + .2, .8 * f + .2, .85 - t * .3) if t > .12 else v
    return paint(np.clip(v, 0, 1), STEEL, (.26, .32, .38, .46, .54, .64))
SOUL = [hx(c) for c in ('3c8c98', '58b4bc', '78d8dc', '99ffff', 'c4ffff', 'f0ffff')]
def wisp(t, deg):
    # 원래 활: 맞은 자리를 꿰뚫고 스치는 빛 한 줄, 한 번 번지는 잔물결, 나간 쪽으로 튀는 작은 조각 셋
    u, w = F.field(32, deg); v = np.zeros_like(u); f = 1 - t; tail, head = -5 + 12 * F.ease(t, 1.6), 5 + 6 * F.ease(t / .5); s = (u - tail) / (head - tail); q = np.abs(w) / (1.5 * f ** .6 * np.clip(np.minimum(s / .5, (1 - s) / .5), 0, 1) + .25)
    v = F.put(v, np.abs(np.hypot(u * 1.6, w) - (2.5 + 6 * F.ease(t))) < .55 * f + .15, .42 * f + .1)
    v = F.put(v, (s > 0) & (s < 1) & (q < 1), (1. - q * .4) * f ** .5)
    for i, a in enumerate((-.8, .1, .65)): d = 5 + (4 + 3 * F.RB[i]) * F.ease(t); v = F.shard(v, u, w, np.cos(a) * d, np.sin(a) * d, a, 1.8 * f + .2, .8 * f + .2, .82 - t * .3) if t > .12 else v
    return paint(np.clip(v, 0, 1), SOUL, (.26, .34, .42, .5, .58, .66))
def star(t):
    u, w = F.field(32, 0); f = 1 - t; v = np.zeros_like(u); L = 6 + 9 * F.ease(t / .4); v = F.put(v, (np.abs(u) / (1.7 * f + .1) + np.abs(w) / (L * f + .1) < 1) | (np.abs(w) / (1.7 * f + .1) + np.abs(u) / (L * f + .1) < 1), 1.)
    v = F.put(v, np.abs(np.hypot(u, w) - (4 + 9 * F.ease(t))) < .7 * f + .25, .62 * f); return paint(np.clip(v, 0, 1), STEEL, (.26, .32, .38, .46, .54, .64))
def target(t):
    # 붉은 고리와 흰 고리가 조여들어 과녁으로 딱 맞물리고 사라짐
    n = 32; c = np.arange(n) + .5 - n / 2; x, y = np.meshgrid(c, c); r = np.hypot(x, y); o = np.zeros((n, n, 4), np.uint8); g = F.ease(t / .55, 2.); k = 1 - max(0, t - .55) / .45
    R = 12.5 - 5.5 * g
    for a, b, cl, al in ((R - 1.5, R, 'f04c40', .8), (R - 3.2, R - 1.7, 'fff4ec', .62), (0, 1.9 * g, 'f04c40', .85)): o[(r >= a) & (r < b)] = hx(cl) + (int(255 * al * (.45 + .55 * g) * k),)
    if t < .55: 
        m = (np.minimum(np.abs(x), np.abs(y)) < .9) & (r > R) & (r < R + 2.6); o[m] = hx('ff8a78') + (int(255 * .6),)      # 겨눔 눈금
    return o

def main(pv=None):
    p = A + 'sprites/items.png'; it = Image.open(p).convert('RGBA')
    for c, im in ARROWS: it.paste(Image.new('RGBA', (16, 16)), ((c - 1) * 16, 52 * 16)); it.paste(im, ((c - 1) * 16, 52 * 16))
    it.save(p); o = np.zeros((36 * 32, 7 * 32, 4), np.uint8)
    for r in range(17):
        for f in range(6): o[r * 32:r * 32 + 32, f * 32:f * 32 + 32] = glint((f + .1) / 6, r * 5.625)
    for f in range(6): o[17 * 32:18 * 32, f * 32:f * 32 + 32] = star((f + .1) / 6)
    for f in range(7): o[18 * 32:19 * 32, f * 32:f * 32 + 32] = target((f + .1) / 7)
    for r in range(17):
        for f in range(5): o[(19 + r) * 32:(20 + r) * 32, f * 32:f * 32 + 32] = wisp((f + .1) / 5, r * 5.625)
    im = Image.fromarray(o); im.save(A + 'effects/bow_hits.png')
    if pv:
        W = Image.new('RGBA', (300, 6 * 34), (70, 62, 56, 255)); org = it.crop((128, 16, 139, 27))
        for i, a in enumerate([org] + [a for _, a in ARROWS]): W.alpha_composite(a, (4 + i * 15, 6))
        for j, r in enumerate((0, 8, 17, 18, 19, 27)): W.alpha_composite(im.crop((0, r * 32, 224, r * 32 + 32)), (72, j * 34))
        W.resize((W.width * 5, W.height * 5), 0).save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
