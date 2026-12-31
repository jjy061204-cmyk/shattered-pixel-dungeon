# 방패의 서약의 방어막 버프 아이콘 (12-31): large_buffs·buffs 134번 — WardFX와 같은 푸른 바탕의 금테 방패
#  python3 oath_icon.py [확인.png] [write]
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces')
G = ['.YYYYYYYYYYYYo.', '.YbbbbbwwbbbBo.', '.YbbbbbwwbbbBo.', '.YbbwwwwwwwwBo.', '.YbbwwwwwwwwBo.', '.YbbbbbwwbbbBo.', '.YbbbbbwwbbbBo.', '.YbbbbbwwbbBBo.', '.yYbbbbwwbbBoo.', '..yYbbbwwbBoo..', '...yYbbwwBoo...', '....yYbbBoo....', '.....yyooo.....', '......yo.......']
C = {'Y': (255, 236, 150), 'y': (246, 190, 60), 'o': (188, 116, 24), 'W': (255, 255, 255), 'w': (240, 244, 255), 'b': (74, 110, 200), 'B': (46, 70, 142)}
big = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y, r in enumerate(G):
    for x, ch in enumerate(r):
        if ch in C: big.putpixel((x, y + 1), C[ch] + (255,))
small = Image.new('RGBA', (7, 7), (0, 0, 0, 0))
for y, r in enumerate(['YYYYYyo', 'YbbWbBo', 'YbWWWBo', 'ybbWbBo', '.ybWBo.', '..yBo..', '...o...']):
    for x, ch in enumerate(r):
        if ch in C: small.putpixel((x, y), C[ch] + (255,))
for a in sys.argv[1:]:
    if a.endswith('.png'):
        o = Image.new('RGBA', (300, 140), (58, 58, 70, 255)); o.alpha_composite(big.resize((128, 128), 0), (6, 6)); o.alpha_composite(small.resize((112, 112), 0), (150, 14)); o.save(a)
if 'write' in sys.argv:
    for f, t, c, w, h in (('large_buffs', big, 16, 16, 16), ('buffs', small, 18, 7, 7)):
        p = os.path.join(A, f + '.png'); im = Image.open(p).convert('RGBA'); x, y = 134 % c * w, 134 // c * h; im.paste((0, 0, 0, 0), (x, y, x + w, y + h)); im.alpha_composite(t, (x, y)); im.save(p)
