"""인도자의 랜턴 (items.png 56줄 15칸 꺼짐·16칸 켜짐) — 원작 유물식: 반투명 검은 외곽선, 재질마다 서너 색.
쓰는 법: python3 lantern.py [확인.png] [write]"""
import sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, '../../../core/src/main/assets/sprites/items.png')
FRAME = ["....HGG....",
         "...H...g...",
         "...G...g...",
         "....HGd....",
         "...HGGgd...",
         "..HGGGggd..",
         ".HGGGGgggd.",
         "..G#####g..",
         "..G#####g..",
         "..G#####g..",
         "..G#####g..",
         "..G#####g..",
         ".HGGGGgggd.",
         "..GGggdd..."]
OFF = ["abbbc", "bbbcc", "bbccc", "bcecc", "cckcc"]
ON = ["lLLLl", "LLyLL", "LywyL", "LywyL", "lyoyl"]
COL = {'H': (255, 217, 102, 255), 'G': (204, 145, 0, 255), 'g': (150, 104, 8, 255), 'd': (99, 66, 12, 255),
       'a': (218, 218, 218, 209), 'b': (178, 178, 178, 200), 'c': (138, 138, 138, 200), 'k': (60, 48, 36, 255), 'e': (255, 85, 0, 255),
       'l': (255, 200, 82, 220), 'L': (255, 229, 102, 220), 'y': (255, 244, 190, 255), 'w': (255, 255, 255, 255), 'o': (255, 157, 51, 255)}
def draw(glass):
    im = Image.new('RGBA', (16, 16)); px = im.load(); n = 0
    for y, row in enumerate(FRAME):
        for x, c in enumerate(row):
            if c == '#': c = glass[y - 7][x - 3]
            if c != '.': px[x + 1, y + 1] = COL[c]
    src = im.copy().load()
    for y in range(16):
        for x in range(16):
            if src[x, y][3]: continue
            if any(0 <= x + a < 16 and 0 <= y + b < 16 and src[x + a, y + b][3] for a in (-1, 0, 1) for b in (-1, 0, 1)): px[x, y] = (0, 0, 0, 102)
    return im
off, on = draw(OFF), draw(ON)
for a in sys.argv[1:]:
    if a == 'write':
        s = Image.open(SHEET).convert('RGBA')
        s.paste(off, (14 * 16, 55 * 16)); s.paste(on, (15 * 16, 55 * 16)); s.save(SHEET)
    else:
        o = Image.new('RGBA', (34, 17), (84, 84, 82, 255)); o.alpha_composite(off, (0, 0)); o.alpha_composite(on, (17, 0))
        o.resize((34 * 14, 17 * 14), 0).save(a)
