"""수수께끼의 무언가(뒤집힌 던전 20층 상점 주인): 원작 혼돈 정령 도트의 빛깔만 검은 연기로 바꿈
python3 tools/art-src/tools/something.py  →  sprites/something.png (12x14 14장)"""
from PIL import Image
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/')
src = Image.open(S + 'elemental.png').convert('RGBA')
# 원작 밝기 → 새 빛깔 (몸은 검정, 가장자리는 옅은 연기, 눈·입만 창백하게)
MAP = { 182: (74, 68, 90), 227: (38, 34, 48), 208: (54, 49, 67), 230: (60, 55, 74), 254: (18, 16, 24), 255: (10, 9, 14), 81: (214, 208, 236), 0: (30, 27, 38) }
out = Image.new('RGBA', (256, 16), (0, 0, 0, 0))
for f in range(14):
    i = 56 + f
    x, y = i % 42 * 12, i // 42 * 14
    c = src.crop((x, y, x + 12, y + 14))
    px = c.load()
    for a in range(12):
        for b in range(14):
            r, g, bl, al = px[a, b]
            if al: px[a, b] = MAP[r] + (min(255, int(al * 1.25)),)
    out.paste(c, (f * 12, 0))
out.save(S + 'something.png')
