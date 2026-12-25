# 마도사 마법 이펙트 effects/mage_fx.png 480x224 (12-25). 보관해 둔 영혼의 마법궁 옛 이펙트(saved_fx/arcane_big_ring 2판)를 흰빛으로 바꿔 게임에서 학파 빛깔로 물들임
#  0줄 마법진 48x48 8장 · 48줄 명중 10장 · 96줄 큰 명중 10장 · 144줄 빛줄기 64x16 6장 · 160줄 투사체 16x16(얼음 창·바람 칼날·강철 칼날·바위·떨어지는 칼·조준 표시) · 176줄 매직 슬래시 48x48 6장
import os, sys, math
import numpy as np
from PIL import Image
from icons8 import *
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'saved_fx', 'arcane_big_ring', 'v2_clear_blue.png')
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'effects', 'mage_fx.png')

def whiten(im):
    a = np.asarray(im.convert('RGBA')).astype(float)
    lum = a[..., :3] @ np.array([.3, .4, .3]); al = a[..., 3]
    on = al > 0
    lo, hi = np.percentile(lum[on], 3), np.percentile(lum[on], 97)
    v = np.clip((lum - lo) / (hi - lo), 0, 1)
    v = 0.58 + 0.42 * v
    o = np.zeros_like(a); o[..., :3] = (v * 255)[..., None]; o[..., 3] = np.clip(al * 1.55, 0, 255)
    o[~on] = 0
    return Image.fromarray(o.astype(np.uint8))

def slash(f):
    """오른쪽을 보고 벤 참격: 위에서 아래로 긋는 초승달. 가운데 세 칸을 덮음"""
    head = [0.42, 0.86, 1.02, 1.02, 1.02, 1.02][f]; tail = [0.0, 0.0, 0.06, 0.30, 0.56, 0.80][f]
    cx, cy, R = 24 - 24.0, 24.0, 31.0
    o = np.zeros((48, 48, 4), np.uint8)
    for y in range(48):
        for x in range(48):
            dx, dy = x + .5 - cx, y + .5 - cy
            r = math.hypot(dx, dy); th = math.degrees(math.atan2(dy, dx))
            t = (th + 48) / 96
            if t < tail or t > head: continue
            w = 8.5 * math.sin(math.pi * min(1, max(0, t))) ** .8 * (1 if f < 3 else 1 - 0.22 * (f - 2))
            k = (R - r) / max(.01, w)              # 0 날 끝 .. 1 안쪽
            if k < 0 or k > 1: continue
            fresh = 1 - (head - t) * 0.5
            v = (1 - k) * fresh
            if k < 0.16 * (1.6 if f < 3 else 1): c, al = 255, 245
            elif k < 0.42: c, al = 226, 215
            elif k < 0.72: c, al = 188, 160
            else: c, al = 150, 95
            al *= [1, 1, 1, .85, .62, .4][f]
            o[y, x] = (c, c, c, int(al))
    return Image.fromarray(o)

SHOT = [
 paint([('ice', 'poly', [(15.6, 8), (10.6, 10.6), (1, 9.4), (0.4, 8), (1, 6.6), (10.6, 5.4)]), ('white', 'line', [(13, 7.8), (4, 7.8)], 1.0)]),
 paint([('wind', 'poly', arc(3.5, 8, 10.4, -58, 58, 3.4)), ('white', 'poly', arc(3.5, 8, 10, -34, 34, 1.2))]),
 paint([('steel', 'poly', [(15.6, 8), (12.8, 9.6), (4.6, 9.6), (4.6, 6.4), (12.8, 6.4)]), ('gold', 'line', [(4.4, 5), (4.4, 11)], 1.2), ('wood', 'line', [(4, 8), (0.8, 8)], 1.4)]),
 paint([('earth', 'ell', [(2, 2.4), (14, 14)]), ('mud', 'poly', [(5, 9.4), (8, 9), (9, 12), (6.4, 12.8)]), ('mud', 'poly', [(9, 4.6), (11.8, 6), (10.4, 8)])]),
 paint([('steel', 'poly', [(8, 15.6), (6.4, 12.8), (6.4, 4.6), (9.6, 4.6), (9.6, 12.8)]), ('gold', 'line', [(5, 4.4), (11, 4.4)], 1.2), ('wood', 'line', [(8, 4), (8, 0.8)], 1.4)]),
]
def mark():
    o = Image.new('RGBA', (16, 16)); c = (150, 214, 255, 255); d = (20, 50, 100, 200)
    for sx in (0, 1):
        for sy in (0, 1):
            fx = lambda v: 15 - v if sx else v
            fy = lambda v: 15 - v if sy else v
            for a, b in ((1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (1, 3), (1, 4)):
                o.putpixel((fx(a), fy(b)), c)
            for a, b in ((2, 2), (3, 2), (4, 2), (2, 3), (2, 4)): o.putpixel((fx(a), fy(b)), d)
    return o

def main():
    s = Image.new('RGBA', (480, 224)); s.paste(whiten(Image.open(SRC)), (0, 0))
    for i, t in enumerate(SHOT + [mark()]): s.paste(t, (i * 16, 160))
    for f in range(6): s.paste(slash(f), (f * 48, 176))
    if 'write' in sys.argv: s.save(OUT)
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            bg = Image.new('RGBA', s.size, (52, 50, 58, 255)); bg.alpha_composite(s); bg.resize((1440, 672), 0).save(a)
if __name__ == '__main__': main()
