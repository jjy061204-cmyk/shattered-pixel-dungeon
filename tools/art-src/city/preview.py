import json, sys
sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
d = json.load(open('city.json')); W, H = d['W'], d['H']; TER = d['ter']
T = Image.open('/home/claude/work/tiles/tiles_modern.png').convert('RGBA')
def tile(c, r): return T.crop(((c-1)*16, (r-1)*16, c*16, r*16))
P = Image.open(A + 'environment/custom_tiles/modern_props.png').convert('RGBA')
FL = Image.open(A + 'environment/custom_tiles/modern_floors.png').convert('RGBA')
CL = Image.open(A + 'sprites/clerks.png').convert('RGBA')
def prop(i): return P.crop(((i % 16)*16, (i // 16)*16, (i % 16)*16+16, (i // 16)*16+16))
img = Image.new('RGBA', (W*16, H*16), (0, 0, 0, 255))
img.alpha_composite(Image.open('ground_full.png'))
def at(x, y): return TER[y][x] if 0 <= y < H and 0 <= x < W else '#'
over = []
for y in range(H):
    for x in range(W):
        ch = at(x, y); X, Y = x*16, y*16
        if ch in '#s':
            below = at(x, y+1)
            if below not in '#s+':
                v = 0
                if at(x+1, y) not in '#s': v |= 1
                if at(x-1, y) not in '#s': v |= 2
                t = tile(1+v, 6 if x % 2 else 7)
                over.append((X, Y-16, tile(1, 13)))
            else:
                t = Image.new('RGBA', (16, 16), (24, 24, 30, 255))
            img.paste(t, (X, Y))
        elif ch == '+':
            img.paste(tile(1, 8), (X, Y))
# 가게 안 (자바 배치를 흉내)
import re
src = open('/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/ModernLevel.java', encoding='utf-8').read()
lblock = src[src.index('private static final String[][] SHOP_LAYOUTS'):src.index('//집기 그림 번호')]
layouts = [re.findall(r'"([^"]*)"', blk) for blk in re.findall(r'\{ //[^\n]*\n(.*?)\},', lblock, re.S)]
POS = [(1, 1), (12, 1), (23, 1), (34, 1), (45, 1), (1, 18), (45, 18)]; TYPES = [0, 1, 6, 2, 3, 4, 5]
PROP = dict(zip('CREFNUMKWHYTIPZSAOQGJXBDhd', range(26)))
clerks = []
for s, ((lx, ty), lay) in enumerate(zip(POS, layouts)):
    o = TYPES[s]
    for yy in range(len(lay)):
        for xx in range(10):
            v = 1 if (xx*7 + yy*13) % 5 == 0 else 0
            if o == 4: v = 1 if yy == 5 else 0
            if o in (0, 2): v = 0
            img.paste(FL.crop(((o*2+v)*16, 0, (o*2+v)*16+16, 16)), ((lx+xx)*16, (ty+yy)*16))
    my = ty + len(lay) - 1 if ty < H // 2 else ty
    img.paste(FL.crop((o*16, 16, o*16+16, 32)), ((lx+4)*16, my*16))
    sy = ty + len(lay) if ty < H // 2 else ty - 1
    img.paste(P.crop((o*16, 32, o*16+16, 48)), ((lx+3)*16, sy*16))
    for yy, row in enumerate(lay):
        for xx, c in enumerate(row):
            if c in PROP: img.alpha_composite(prop(PROP[c]), ((lx+xx)*16, (ty+yy)*16))
            if c == '@': clerks.append(((lx+xx)*16+1, (ty+yy)*16+1, o))
img.alpha_composite(Image.open('base_full.png'))
for X, Y, t in over: img.alpha_composite(t, (X, Y))
for X, Y, r in clerks: img.alpha_composite(CL.crop((14, r*14, 28, r*14+14)), (X, Y))
VR = {'TTEOKBOKKI': 7, 'FISHBREAD': 8, 'SKEWER': 9, 'POTATO': 10}
for (x, y, k) in d['vendors']: img.alpha_composite(CL.crop((14, VR[k]*14, 28, VR[k]*14+14)), (x*16+1, y*16+1))
img.alpha_composite(Image.open('top_full.png'))
img.save('city_preview.png')
img.crop((0, 25*16, W*16, H*16)).resize((W*32, (H-25)*32), Image.NEAREST).save('city_bottom2x.png')
img.crop((0, 0, W*16, 26*16)).resize((W*32, 26*32), Image.NEAREST).save('city_top2x.png')
print(img.size)
