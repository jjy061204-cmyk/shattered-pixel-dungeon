# 포커 카드(5티어 투척 무기) 아이템 그림
from PIL import Image
import sys
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
PAL = {'K': (44, 30, 40), 'W': (250, 248, 242), 's': (206, 200, 196), 'R': (222, 40, 56), 'r': (168, 24, 40), 'h': (255, 140, 150)}
CARD = [
    ".KKKKKKKK.",
    "KWWWWWWWWK",
    "KrWWWWWWsK",
    "KrWWWWWWsK",
    "KWWRWRWWsK",
    "KWRhRRRWsK",
    "KWRRRRRWsK",
    "KWWRRRWWsK",
    "KWWWRWWWsK",
    "KWWWWWWrsK",
    "KWWWWWWrsK",
    "KssssssssK",
    ".KKKKKKKK.",
]
img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
px = img.load()
for y, r in enumerate(CARD):
    for x, ch in enumerate(r):
        if ch != '.': px[x, y] = PAL[ch] + (255,)
big = img.resize((160, 160), Image.NEAREST)
pv = Image.new('RGBA', (170, 170), (40, 40, 48, 255)); pv.paste(big, (5, 5), big); pv.save('pv.png')
if len(sys.argv) > 1 and sys.argv[1] == 'write':
    it = Image.open(A + 'sprites/items.png').convert('RGBA')
    if it.size[1] < 44 * 16:
        n = Image.new('RGBA', (it.size[0], 44 * 16), (0, 0, 0, 0)); n.paste(it, (0, 0)); it = n
    it.paste(img, (0, 43 * 16))   # xy(1,44)
    it.save(A + 'sprites/items.png')
    print('written', it.size)
