"""유물수집가의 풍요의 뿔 '만찬' — 원작 음식 도트(items.png)를 그대로 모아 나무 상 위에 차림 (1배, 24x16 3장: 가득 · 절반 · 부스러기)
python3 feast.py [확인.png]  →  sprites/feast.png"""
from PIL import Image
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '../../../core/src/main/assets/sprites/')
IT = Image.open(A + 'items.png').convert('RGBA')
def item(col, row):                      # xy(col, row) 는 1부터
    c = IT.crop(((col - 1) * 16, (row - 1) * 16, col * 16, row * 16))
    return c.crop(c.getbbox())
STEAK, PASTY, PIE, BERRY, RATION = item(2, 28), item(7, 28), item(8, 28), item(11, 28), item(6, 28)
W = {'o': (38, 22, 12), 'd': (92, 58, 32), 'm': (128, 84, 48), 'l': (164, 114, 68)}
def table(im):
    """낮은 나무 상: 윗면 두 줄 + 앞면 + 다리"""
    p = im.load()
    for x in range(1, 23):
        p[x, 11] = W['l'] + (255,); p[x, 12] = W['m'] + (255,); p[x, 13] = W['d'] + (255,)
    for x in (0, 23):
        for y in (11, 12, 13): p[x, y] = W['o'] + (255,)
    for x in range(1, 23): p[x, 14] = W['o'] + (255,)
    for x in (7, 16): p[x, 12] = W['d'] + (255,)
    for x in (2, 3, 20, 21): p[x, 14] = W['d'] + (255,); p[x, 15] = W['o'] + (255,)
def put(im, it, x, base): im.alpha_composite(it, (x, base - it.height))
out = Image.new('RGBA', (72, 16))
f0 = Image.new('RGBA', (24, 16)); table(f0); put(f0, PASTY, 0, 12); put(f0, STEAK, 24 - STEAK.width, 12); put(f0, BERRY, 8, 13)
f1 = Image.new('RGBA', (24, 16)); table(f1); put(f1, STEAK, 24 - STEAK.width, 12); put(f1, BERRY, 3, 13)
f2 = Image.new('RGBA', (24, 16)); table(f2)
p = f2.load()
for x, y, c in ((5, 10, (226, 190, 130)), (6, 10, (190, 140, 84)), (9, 10, (236, 230, 210)), (10, 10, (236, 230, 210)), (11, 9, (236, 230, 210)), (12, 10, (200, 190, 170)), (15, 10, (190, 140, 84))): p[x, y] = c + (255,)
for i, f in enumerate((f0, f1, f2)): out.paste(f, (i * 24, 0))
out.save(A + 'feast.png')
if len(sys.argv) > 1:
    bg = Image.new('RGBA', (172, 32), (70, 66, 62, 255)); bg.alpha_composite(out, (0, 8))
    for i, it in enumerate((STEAK, PASTY, PIE, BERRY, RATION)): bg.alpha_composite(it, (76 + i * 18, 8))
    bg.resize((172 * 6, 32 * 6), 0).save(sys.argv[1])
