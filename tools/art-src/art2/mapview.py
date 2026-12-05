# 새 현대 세계 지도 미리보기 (게임 화면과 대략 비슷하게)
import re
from PIL import Image
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/ModernLevel.java'
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
src = open(SRC, encoding='utf-8').read()
mblock = src[src.index('private static final String[] MAP = {'):src.index('};', src.index('private static final String[] MAP = {'))]
MAP = [s.replace('\\"', '"') for s in re.findall(r'"((?:[^"\\]|\\.)*)"', mblock)]
lblock = src[src.index('private static final String[][] SHOP_LAYOUTS'):src.index('//집기 그림 번호')]
layouts = []
for blk in re.findall(r'\{ //[^\n]*\n(.*?)\},', lblock, re.S):
    layouts.append(re.findall(r'"([^"]*)"', blk))
POS = [(1, 1), (12, 1), (23, 1), (34, 1), (45, 1), (1, 18), (45, 18)]
TYPES = [0, 1, 6, 2, 3, 4, 5]
PROP = dict(zip('CREFNUMKWHYTIPZSAOQGJXBDhd', range(26)))
T = Image.open('/home/claude/work/tiles/tiles_modern.png').convert('RGBA')
P = Image.open(A + 'environment/custom_tiles/modern_props.png').convert('RGBA')
R = Image.open(A + 'environment/custom_tiles/modern_road.png').convert('RGBA')
CL = Image.open(A + 'sprites/clerks.png').convert('RGBA')
STREETC = {c: 96 + i for i, c in enumerate('hmopkcPrg')}
STREETC.update({'n': 105, 'N': 106, 'C': 107, 'D': 108, 'S': 109, 'W': 110, 'u': 111, 'Z': 112, 'x': 113, 'M': 114})
def tile(c, r): return T.crop(((c-1)*16, (r-1)*16, c*16, r*16))
def prop(i): return P.crop(((i % 16)*16, (i // 16)*16, (i % 16)*16+16, (i // 16)*16+16))
W, H = len(MAP[0]), len(MAP)
img = Image.new('RGBA', (W*16, H*16 + 16), (0, 0, 0, 255))
def at(x, y): return MAP[y][x] if 0 <= y < H and 0 <= x < W else '#'
over = []
for y in range(H):
    for x in range(W):
        ch = at(x, y); X, Y = x*16, y*16 + 16
        if ch == ',': t = tile(1 if (x*7+y*3) % 2 else 7, 1)
        elif ch in '_@': t = tile(2 if (x+y) % 2 else 8, 1)
        elif ch == '.': t = tile(5 if (x+y) % 2 else 11, 1)
        elif ch == '"': t = tile(3, 1)
        elif ch == '~': t = Image.new('RGBA', (16, 16), (80, 150, 220, 255))
        elif ch in STREETC: t = prop(STREETC[ch])
        elif ch == 't': t = prop(26)
        elif ch == 'B': t = prop(27)
        elif ch == 'F':
            fx = x - min(i for i, c in enumerate(MAP[y]) if c == 'F'); fy = y - min(j for j in range(H) if 'F' in MAP[j])
            t = prop(48 + fx + fy * 16)
        elif ch == '+': t = tile(1, 8)
        elif ch in 'LVTb':
            idx = 'LVTb'.index(ch); t = tile(1+idx, 9); over.append((X, Y-16, tile(1+idx, 16)))
        elif ch in '#s':
            below = at(x, y+1)
            if below not in '#s+':
                v = 0
                if at(x+1, y) not in '#s': v |= 1
                if at(x-1, y) not in '#s': v |= 2
                t = tile(1+v, 6 if x % 2 else 7)
                over.append((X, Y-16, tile(1, 13)))
            else:
                t = Image.new('RGBA', (16, 16), (24, 24, 30, 255))
        else: t = Image.new('RGBA', (16, 16), (255, 0, 255, 255))
        img.paste(t, (X, Y), t)
img.paste(R.crop((0, 0, (W-2)*16, 64)), (16, 11*16 + 16), R.crop((0, 0, (W-2)*16, 64)))
if H > 30: img.paste(R.crop((0, 64, (W-2)*16, 96)), (16, 28*16 + 16), R.crop((0, 64, (W-2)*16, 96)))
clerks = []
for s, ((lx, ty), lay) in enumerate(zip(POS, layouts)):
    sy = ty + len(lay) if ty < H // 2 else ty - 1
    sg = P.crop((TYPES[s]*16, 32, TYPES[s]*16+16, 48)); img.paste(sg, ((lx+3)*16, sy*16+16), sg)
    for yy, row in enumerate(lay):
        for xx, c in enumerate(row):
            X, Y = (lx+xx)*16, (ty+yy)*16 + 16
            if c in PROP: pi = prop(PROP[c]); img.paste(pi, (X, Y), pi)
            if c == '@': clerks.append((X+1, Y+1, TYPES[s]))
for X, Y, t in over: img.paste(t, (X, Y), t)
for X, Y, r in clerks:
    c = CL.crop((14, r*14, 28, r*14+14)); img.paste(c, (X, Y), c)
img.save('/home/claude/work/art2/map_full.png')
img.resize((img.width*2, img.height*2), Image.NEAREST).save('/home/claude/work/art2/map_full2x.png')
print(img.size, len(layouts))
