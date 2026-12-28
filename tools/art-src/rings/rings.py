# 새 반지 둘(12-29): 보석 반지 그림 둘(items.png 15줄 13·14칸)과 작은 아이콘 둘(item_icons.png 2줄 13·14칸)
# 원작 반지 도트에서 보석 세 칸의 빛깔만 바꿈. python3 rings.py
import os
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/')
im = Image.open(A + 'items.png').convert('RGBA')
base = im.crop((16 * 3, 14 * 16, 16 * 4, 15 * 16))   # 에메랄드 반지
for col, mid, dark in ((12, (0x3D, 0xD6, 0xC4), (0x1C, 0x8C, 0x8A)),    # 터키석
                       (13, (0xFF, 0x8A, 0x5C), (0xC2, 0x46, 0x2E))):  # 태양석
    r = base.copy(); p = r.load()
    for y in range(16):
        for x in range(16):
            if p[x, y] == (0, 0x99, 0x33, 255): p[x, y] = mid + (255,)
            elif p[x, y] == (0, 0x66, 0x33, 255): p[x, y] = dark + (255,)
    im.paste(r, (16 * col, 14 * 16))
im.save(A + 'items.png')
ic = Image.open(A + 'item_icons.png').convert('RGBA')
AMBUSH = ['.....Ww', '....Www', '...Www.', 'G.Www..', '.Gww...', '.GG....', 'b..G...']
COMMAND = ['p.....', 'pRRRr.', 'pRRRRr', 'pRRRr.', 'p.....', 'p.....', 'p.....']
PAL = {'W': (0xF2, 0xF2, 0xF2, 255), 'w': (0x9A, 0xA0, 0xAA, 255), 'G': (0xD9, 0x3A, 0x3A, 255), 'b': (0x7A, 0x1E, 0x1E, 255),
       'p': (0xC8, 0x9A, 0x4A, 255), 'R': (0x2F, 0xC8, 0xB4, 255), 'r': (0x1B, 0x8C, 0x86, 255)}
for col, g in ((12, AMBUSH), (13, COMMAND)):
    for y in range(8):
        for x in range(8):
            ch = g[y][x] if y < len(g) and x < len(g[y]) else '.'
            ic.putpixel((8 * col + x, 0 * 8 + y), PAL.get(ch, (0, 0, 0, 0)))
ic.save(A + 'item_icons.png')
