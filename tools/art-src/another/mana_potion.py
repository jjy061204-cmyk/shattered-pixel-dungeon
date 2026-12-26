"""마나 물약 (items.png 23줄 13칸) — 원작 물약의 유리·마개 색 그대로, 모양만 둥근 병 + 금 목테 + 별빛.
쓰는 법: python3 mana_potion.py [확인.png] [write]"""
import sys, os
from PIL import Image
SHEET = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/items.png')
ROWS = ["...1213...",
        "..LWWWLM..",
        "...D13D...",
        "...yYYz...",
        "..LbbbcM..",
        ".LWbbabcD.",
        "LWbbbabccD",
        "LbbaaSaacM",
        "MbbbbabcdL",
        "MbbbbaccdL",
        ".MbbbccdL.",
        "..MDDDML.."]
C = {'1': 0xa67336, '2': 0xc89146, '3': 0x815828, 'W': 0xffffff, 'L': 0xcccccc, 'M': 0x999999, 'D': 0x808080,
     'y': 0xffe58a, 'Y': 0xe0ac38, 'z': 0xa8741c, 'a': 0x9ce4ff, 'b': 0x3fa4f5, 'c': 0x2371d8, 'd': 0x184fa8, 'S': 0xffffff}
im = Image.new('RGBA', (16, 16)); px = im.load()
for y, r in enumerate(ROWS):
    for x, c in enumerate(r):
        if c != '.': v = C[c]; px[x + 1, y + 1] = (v >> 16, v >> 8 & 255, v & 255, 255)
s = im.copy().load()
for y in range(16):
    for x in range(16):
        if not s[x, y][3] and any(0 <= x + a < 16 and 0 <= y + b < 16 and s[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = (0, 0, 0, 102)
for a in sys.argv[1:]:
    sh = Image.open(SHEET).convert('RGBA')
    if a == 'write':
        sh.paste(im, (12 * 16, 22 * 16)); sh.save(SHEET)
    else:
        o = Image.new('RGBA', (17 * 5, 17), (84, 84, 82, 255))
        for i, (x, y) in enumerate(((4, 22), (5, 22), (None, 0), (4, 25), (1, 25))): o.alpha_composite(im if x is None else sh.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16)), (17 * i, 0))
        o.resize((o.width * 12, o.height * 12), 0).save(a)
