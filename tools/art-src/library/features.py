# 거대한 도서관의 풀·석상·화로·융단(12-29): 원작 드워프 도시 줄의 모양 그대로 빛깔만 바꿔 빈 줄에 넣음
#  terrain_features.png 14줄(높은 풀 둘·헤친 풀 둘·풀 둘·바리케이드·연금솥·석상·화로 둘·잉크 얼룩 둘), raised_terrain.png 6줄, custom_tiles/carpet_library.png
# python3 features.py write [확인.png] (몇 번을 돌려도 같은 결과)
import os, sys, colorsys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import grad, lum, STONE, OAK, RUG, PAPER, INK, BRASS, A
CRUMPLED = [(60, 48, 42), (108, 92, 74), (152, 134, 108), (196, 180, 150)]
def recolor(im, pick):
    out = im.copy(); p = out.load()
    for y in range(out.size[1]):
        for x in range(out.size[0]):
            r, g, b, a = p[x, y]
            if a: p[x, y] = tuple(pick(x, y, (r, g, b))) + (a,)
    return out
def paper(x, y, c):
    h, s, v = colorsys.rgb_to_hsv(*[i / 255. for i in c]); L = lum(c)
    if .15 < h < .45 and s > .25: return grad(PAPER, .05 + L * 1.25)       # 줄기 = 양피지
    if L > .55: return grad(PAPER, .7 + L * .3)                            # 꽃 = 흰 종이
    return grad(PAPER, L * .9)
def crumpled(x, y, c): return grad(CRUMPLED, lum(c) * 1.15)
def rug(x, y, c):
    h, s, v = colorsys.rgb_to_hsv(*[i / 255. for i in c]); L = lum(c)
    if .05 < h < .16 and s > .5 and L > .2: return grad(BRASS, L * 1.5)      # 금실 = 황동
    if (h < .05 or h > .93) and s > .55: return grad(RUG, .16 + L * 2.2)     # 붉은 천 = 청록
    return grad(STONE, L * .98)
f = Image.open(A + 'terrain_features.png').convert('RGBA'); cell = lambda c, r: (16 * c, 16 * r, 16 * c + 16, 16 * r + 16)
for c in range(11):
    how = paper if c in (0, 1, 4, 5) else crumpled if c in (2, 3) else (lambda x, y, q: grad(OAK, lum(q) * 1.9)) if c == 6 else (lambda x, y, q: q) if c == 7 else (lambda x, y, q: grad(STONE, lum(q) * .98))
    f.paste(recolor(f.crop(cell(c, 11)), how), cell(c, 14))
for c in range(2): f.paste(recolor(f.crop(cell(c, 13)), lambda x, y, q: grad(INK, .1 + lum(q) * 2.2)), cell(11 + c, 14))
r = Image.open(A + 'raised_terrain.png').convert('RGBA')
for c in range(4): r.paste(recolor(r.crop(cell(c, 3)), crumpled if c % 2 else paper), cell(c, 6))
k = recolor(Image.open(A + 'custom_tiles/carpet.png').convert('RGBA'), rug)
if 'write' in sys.argv:
    f.save(A + 'terrain_features.png'); r.save(A + 'raised_terrain.png'); k.save(A + 'custom_tiles/carpet_library.png')
for a in sys.argv[1:]:
    if a.endswith('.png'):
        o = Image.new('RGBA', (256, 16 * 5), (78, 58, 52, 255)); o.alpha_composite(f.crop((0, 224, 256, 240)), (0, 0)); o.alpha_composite(r.crop((0, 96, 64, 112)), (0, 16)); o.alpha_composite(k.crop((0, 48, 256, 64)), (0, 32)); o.alpha_composite(k.crop((0, 80, 256, 96)), (0, 48)); o.resize((1280, 400), 0).save(a)
