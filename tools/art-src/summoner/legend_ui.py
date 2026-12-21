# 5성 전설 전용 창 그림 (interfaces/legend_ui.png 256x48)
#  y=0: 전설마다 창 테두리 나인패치 32x32 (여백 9) — 바깥 짙은 선·세 칸 띠(빛 왼쪽 위)·안쪽 장식 선·모서리 장식·짙은 바탕
#  y=32: 전설마다 문장 16x16 (talent_icons.py와 같은 씌울 그림식)
#  차례: 아스트레아·루나리스·엘리시아·가론·실피나·바르칸·카엘·프레야 (WndLegend.ORDER와 맞출 것)
import os, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces', 'legend_ui.png')
import talent_icons as ti

# (띠 바탕, 안쪽 장식 선, 바탕, 모서리 장식 모양, 모서리 빛깔)
THEMES = [
 ((96, 120, 200), (236, 196, 90), (18, 22, 40), 'diamond', (236, 196, 90)),     # 아스트레아: 은청·금
 ((110, 70, 180), (246, 220, 120), (22, 14, 38), 'star', (255, 232, 140)),       # 루나리스: 보라·별빛
 ((226, 214, 176), (240, 196, 80), (34, 28, 20), 'cross', (250, 220, 120)),      # 엘리시아: 흰 금
 ((110, 110, 126), (196, 50, 48), (24, 18, 18), 'fang', (240, 232, 210)),        # 가론: 강철·붉은 선·용뼈
 ((70, 140, 80), (210, 170, 90), (16, 28, 20), 'leaf', (150, 214, 110)),         # 실피나: 숲빛·가죽
 ((70, 100, 180), (240, 198, 90), (14, 20, 40), 'rivet', (220, 228, 246)),       # 바르칸: 푸른 강철·금·은 못
 ((70, 56, 100), (176, 110, 230), (12, 10, 20), 'moon', (210, 150, 255)),        # 카엘: 짙은 보라
 ((130, 190, 240), (230, 248, 255), (14, 26, 48), 'flake', (230, 250, 255)),     # 프레야: 얼음
]

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

CORNER = {
 'diamond': ['...x...', '..xXx..', '.xXXXx.', 'xXXoXXx', '.xXXXx.', '..xXx..', '...x...'],
 'star':    ['...x...', '...X...', '..xXx..', 'xXXoXXx', '..xXx..', '.X...X.', '.......'],
 'cross':   ['..xXx..', '..XoX..', 'xXXoXXx', 'XooooOX', 'xXXoXXx', '..XoX..', '..xXx..'],
 'fang':    ['xXXXXx.', '.XooX..', '.XoX...', '..XX...', '..X....', '.......', '.......'],
 'leaf':    ['....xX.', '..xXoX.', '.xXoX..', '.XoXx..', 'XoX....', 'Xx.....', '.......'],
 'rivet':   ['.xXXx..', 'xXooXx.', 'XooOoX.', 'XoOOoX.', 'xXooXx.', '.xXXx..', '.......'],
 'moon':    ['..xXX..', '.XoX...', 'XoX....', 'XoX....', '.XoX...', '..xXX..', '.......'],
 'flake':   ['x..X..x', '.x.X.x.', '..XoX..', 'XXoOoXX', '..XoX..', '.x.X.x.', 'x..X..x'],
}

def frame(theme):
    band, accent, bg, corner, cc = theme
    o = np.zeros((32, 32, 4), np.uint8)
    dark = shade(band, 0.35); lit = shade(band, 1.35); mid = band; low = shade(band, 0.7)
    for y in range(32):
        for x in range(32):
            d = min(x, y, 31 - x, 31 - y)
            if d == 0: c = shade(band, 0.22)
            elif d <= 3:
                tl = (x <= 3 and x <= 31 - y) or (y <= 3 and y <= 31 - x)
                c = lit if (d == 1 and tl) else mid if tl else low
                if d == 3: c = shade(c, 0.85)
            elif d == 4: c = accent
            elif d == 5: c = shade(bg, 1.6)
            else: c = bg
            o[y, x, :3] = c; o[y, x, 3] = 255 if d <= 5 else 236
    g = CORNER[corner]
    for (cx, cy, fx, fy) in ((0, 0, 1, 1), (25, 0, -1, 1), (0, 25, 1, -1), (25, 25, -1, -1)):
        for j, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == '.': continue
                xx = cx + (i if fx > 0 else 6 - i); yy = cy + (j if fy > 0 else 6 - j)
                col = {'x': shade(cc, 0.45), 'X': cc, 'o': shade(cc, 1.25), 'O': (255, 255, 255)}[ch]
                o[yy, xx, :3] = col; o[yy, xx, 3] = 255
    return o

S = ti.star
EMBLEMS = [
 [('white', 'poly', [(7, 1), (9, 1), (9, 11), (7, 11)]), ('gold', 'rect', [(3.5, 10.5), (12.5, 12.4)]), ('gold', 'rect', [(6.8, 12), (9.2, 15)])],
 [('violet', 'ell', [(1, 2), (12, 13)]), (None, 'ell', [(4.5, 0), (15.5, 10.5)]), ('star', 'poly', S(11.6, 10.8, 3.6, 1.5))],
 [('gold', 'ell', [(2, 0.5), (14, 4)]), (None, 'ell', [(4.6, 1.4), (11.4, 3.2)]), ('white', 'rect', [(6.8, 4.5), (9.2, 15)]), ('white', 'rect', [(3, 7.5), (13, 9.8)])],
 [('white', 'poly', [(3, 1), (12, 2.4), (9, 9), (6.6, 15), (5.6, 8)]), ('red', 'ell', [(6, 4), (9, 7)])],
 [('leaf', 'poly', [(2, 14), (3, 6), (9, 1.5), (14, 1), (13, 7), (8, 12)]), ('bread', 'line', [(2.5, 13.6), (13, 2.2)], 0.9)],
 [('navy', 'poly', [(2, 1.5), (14, 1.5), (14, 8), (8, 15), (2, 8)]), ('gold', 'rect', [(7, 3), (9, 12)]), ('gold', 'rect', [(4, 5.6), (12, 7.6)])],
 [('violet', 'ell', [(1, 1), (11, 13)]), (None, 'ell', [(4, 0), (13, 11)]), ('white', 'poly', [(9, 5), (15, 14), (13.4, 15), (8, 7)])],
 [('cyan', 'line', [(8, 1), (8, 15)], 1.4), ('cyan', 'line', [(1.5, 4.5), (14.5, 11.5)], 1.4), ('cyan', 'line', [(1.5, 11.5), (14.5, 4.5)], 1.4),
  ('white', 'ell', [(6.4, 6.4), (9.6, 9.6)])],
]

def main(preview=None):
    sheet = Image.new('RGBA', (256, 48), (0, 0, 0, 0))
    for i, t in enumerate(THEMES):
        sheet.alpha_composite(Image.fromarray(frame(t)), (i * 32, 0))
        sheet.alpha_composite(Image.fromarray(ti.paint(EMBLEMS[i])), (i * 32 + 8, 32))
    sheet.save(OUT)
    if preview:
        sheet.resize((256 * 4, 48 * 4), Image.NEAREST).save(preview)

if __name__ == '__main__':
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
