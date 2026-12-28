# 악마 계약서(12-29, 뒤집힌 던전 전용 유물): items.png 64줄 1칸(빈 서명란)·2칸(서명한 모습 — 악마가 나와 있을 때)
# python3 contract.py [확인.png]
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/items.png')
# p 양피지 빛·P 바탕·q 그늘·k 그을린 가장자리·t 글줄·R 밀랍 빛·r 밀랍·d 밀랍 그늘·h 뿔
BODY = [
 '.k.ppPPPPk....',
 '.kpPPPPPPPk...',
 '..pPttttPPq...',
 '..PPPPPPPPq...',
 '..PttttttPq...',
 '..PPPPPPPPq...',
 '..PtttttPPq...',
 '..PPPPPPPPq...',
 '..PttttPPqq...',
 '..PPPPhPPhq...',
 '..kPPqhRRhq...',
 '..kqPqRRrrd...',
 '...kqqRrrrd...',
 '....k.drrd....',
]
SIGN = {(3, 9): 'r', (4, 9): 'R', (3, 10): 'r', (4, 10): 'd', (5, 10): 'r'}
PAL = {'p': (0xF2, 0xDC, 0xB0), 'P': (0xDD, 0xBE, 0x8A), 'q': (0xA9, 0x82, 0x55), 'k': (0x4A, 0x30, 0x26), 't': (0x7C, 0x4A, 0x3A),
       'R': (0xFF, 0x6A, 0x4A), 'r': (0xC8, 0x24, 0x24), 'd': (0x7A, 0x12, 0x1C), 'h': (0x3A, 0x1A, 0x22)}
LIT = dict(PAL, t=(0xE0, 0x3A, 0x1E), R=(0xFF, 0xC0, 0x5A), r=(0xFF, 0x6A, 0x2A))
def cell(pal, sign):
    im = Image.new('RGBA', (16, 16)); p = im.load(); on = set()
    for y, row in enumerate(BODY):
        for x, ch in enumerate(row):
            if sign and (x, y) in SIGN: ch = SIGN[(x, y)]
            if ch != '.': p[x + 1, y + 1] = pal[ch] + (255,); on.add((x + 1, y + 1))
    for x, y in list(on):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in on and 0 <= q[0] < 16 and 0 <= q[1] < 16: p[q] = (0, 0, 0, 102)
    return im
sheet = Image.open(A).convert('RGBA')
for i, im in enumerate((cell(PAL, False), cell(LIT, True))): sheet.paste(im, (16 * i, 16 * 63))
sheet.save(A)
if len(sys.argv) > 1:
    v = Image.new('RGBA', (34 * 10, 160), (100, 104, 96, 255))
    for i, im in enumerate((cell(PAL, False), cell(LIT, True))):
        b = im.resize((160, 160), 0); v.paste(b, (i * 170, 0), b)
    v.save(sys.argv[1])
