# 소환사 전용 UI 그림 (interfaces/summon_ui.png 64x32) — 테이머(주황 가죽)와 겹치지 않게 남빛·은·별
#  (0,0)  16x16 소환수 표시줄 한 줄 나인패치 (여백 4) — SummonPane
#  (16,0) 32x32 소환사 창 테두리 나인패치 (여백 9) — WndPartner·WndTeach·시공의 결정 창 (소환사일 때)
#  (48,0) 8x8  '배울 기술 있음' 배지 (책장 + 빛)
#  (56,0) 8x8  소환서 머리 아이콘 (표시줄 첫 줄)
#  (48,8) 5x5  별 (표시줄 별 수)
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces', 'summon_ui.png')
sys.path.insert(0, HERE)
import legend_ui as lu

BAND = (74, 70, 150)        # 남빛 띠
ACC = (176, 196, 246)       # 은청 선
BG = (16, 14, 34)
STAR = (236, 226, 160)

def row_patch():
    o = np.zeros((16, 16, 4), np.uint8)
    for y in range(16):
        for x in range(16):
            d = min(x, y, 15 - x, 15 - y)
            if d == 0: c = lu.shade(BAND, 0.25)
            elif d == 1: c = lu.shade(BAND, 1.3) if (x == 1 or y == 1) and x < 15 - 1 and y < 15 - 1 else BAND
            elif d == 2: c = lu.shade(BAND, 0.55)
            else: c = BG
            o[y, x, :3] = c; o[y, x, 3] = 255 if d <= 2 else 214
    # 모서리 은 못
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)):
        o[y, x, :3] = ACC
    return o

def window_patch():
    o = lu.frame((BAND, ACC, BG, 'star', STAR))
    return o

BADGE = [
    '.xXXXx..',
    'xXoOoXx.',
    'XoxOxoX.',
    'XOOOOOX.',
    'XoxOxoX.',
    'xXoOoXx.',
    '.xXXXx..',
    '........',
]
BOOK = [
    'xXXXXXx.',
    'XoooOoXx',
    'XoaaOaXx',
    'XoooOoXx',
    'XoaaOaXx',
    'XoooOoXx',
    'xXXXXXxx',
    '.xxxxxx.',
]
STAR5 = [
    '..X..',
    '.XOX.',
    'XOOOX',
    '.XOX.',
    'X...X',
]

def put(o, ox, oy, grid, pal):
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch == '.': continue
            o[oy + j, ox + i, :3] = pal[ch]; o[oy + j, ox + i, 3] = 255

def main(preview=None):
    o = np.zeros((32, 64, 4), np.uint8)
    o[0:16, 0:16] = row_patch()
    o[0:32, 16:48] = window_patch()
    put(o, 48, 0, BADGE, {'X': (90, 200, 120), 'x': (30, 80, 50), 'o': (40, 120, 70), 'O': (240, 255, 220)})
    put(o, 56, 0, BOOK, {'X': (96, 80, 190), 'x': (40, 30, 90), 'o': (220, 214, 250), 'O': (150, 140, 220), 'a': (120, 110, 190)})
    put(o, 48, 8, STAR5, {'X': (170, 140, 60), 'O': STAR})
    Image.fromarray(o).save(OUT)
    if preview:
        Image.fromarray(o).resize((64 * 6, 32 * 6), Image.NEAREST).save(preview)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
