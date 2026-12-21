# 소환사 특성 아이콘 11개 (talent_icons 403~413, 16x16) — 씌울 그림식: 8배로 모양을 그린 뒤 칸마다 가장 많이 덮인 재질로 줄이고
#  재질마다 네 단(외곽선·그늘·바탕·빛) 베벨 명암 + 바깥 외곽선. 소환사 빛깔(남빛·보라·금·별빛)
import os, math
import numpy as np
from PIL import Image, ImageDraw
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces', 'talent_icons.png')
F, S = 16, 8

PAL = {
 'gold':  ((60, 34, 8), (178, 120, 40), (232, 180, 70), (255, 236, 150)),
 'star':  ((70, 60, 20), (220, 196, 90), (255, 236, 140), (255, 255, 230)),
 'navy':  ((10, 12, 40), (36, 46, 120), (60, 80, 180), (120, 150, 236)),
 'violet':((24, 10, 50), (88, 50, 170), (130, 90, 220), (196, 160, 255)),
 'ink':   ((8, 8, 20), (26, 26, 60), (44, 44, 96), (90, 96, 170)),
 'paper': ((60, 46, 30), (200, 180, 140), (236, 222, 186), (255, 250, 230)),
 'bread': ((60, 30, 10), (170, 100, 40), (214, 150, 74), (246, 208, 140)),
 'leaf':  ((14, 40, 18), (50, 130, 60), (90, 180, 90), (170, 230, 150)),
 'red':   ((60, 10, 20), (170, 40, 60), (220, 70, 90), (255, 150, 160)),
 'cyan':  ((10, 40, 70), (50, 140, 210), (110, 200, 250), (210, 250, 255)),
 'white': ((60, 70, 100), (180, 190, 220), (226, 232, 248), (255, 255, 255)),
}

def star(cx, cy, r1, r2, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def paint(shapes):
    names = []
    lab = Image.new('L', (F * S, F * S), 0); d = ImageDraw.Draw(lab)
    for mat, kind, pts, *w in shapes:
        if mat is None: k = 0
        else:
            if mat not in names: names.append(mat)
            k = names.index(mat) + 1
        P = [(x * S, y * S) for x, y in pts]
        if kind == 'poly': d.polygon(P, fill=k)
        elif kind == 'ell': d.ellipse([P[0], P[1]], fill=k)
        elif kind == 'rect': d.rectangle([P[0], P[1]], fill=k)
        elif kind == 'line': d.line(P, fill=k, width=max(1, int(round((w[0] if w else 1) * S))))
    a = np.asarray(lab); g = np.zeros((F, F), int)
    for y in range(F):
        for x in range(F):
            c = Counter(a[y * S:(y + 1) * S, x * S:(x + 1) * S].reshape(-1).tolist()).most_common()
            top, n = c[0]
            if top == 0 and len(c) > 1 and n < S * S * 0.62: top = c[1][0]
            g[y, x] = top
    o = np.zeros((F, F, 4), np.uint8)
    for y in range(F):
        for x in range(F):
            k = g[y, x]
            if not k: continue
            m = PAL[names[k - 1]]
            same = lambda xx, yy: 0 <= xx < F and 0 <= yy < F and g[yy, xx] == k
            lit = not same(x - 1, y) or not same(x, y - 1)
            dark = not same(x + 1, y) or not same(x, y + 1)
            c = m[3] if lit and not dark else m[1] if dark and not lit else m[2]
            o[y, x, :3] = c; o[y, x, 3] = 255
    out = o.copy()
    for y in range(F):
        for x in range(F):
            if o[y, x, 3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < F and 0 <= yy < F and g[yy, xx]:
                    out[y, x, :3] = PAL[names[g[yy, xx] - 1]][0]; out[y, x, 3] = 255; break
    return out

ICONS = {
 403: [('bread', 'ell', [(2, 5), (12.5, 14)]), ('paper', 'ell', [(4, 7), (10.5, 12)]), ('star', 'poly', star(12, 4, 3.4, 1.4))],
 404: [('ink', 'poly', [(3, 7), (10, 7), (11, 14.5), (2, 14.5)]), ('ink', 'rect', [(4.5, 5), (8.5, 7.2)]), ('violet', 'rect', [(3.2, 10), (9.8, 13)]),
       ('paper', 'poly', [(8, 6), (14.5, 0.8), (15.2, 2.2), (9.2, 7.4)]), ('gold', 'line', [(8.2, 7.2), (6.8, 9.6)], 0.9)],
 405: [('violet', 'line', [(4, 11), (12, 4.5)], 1.2), ('star', 'poly', star(4, 11, 3.6, 1.5)), ('star', 'poly', star(12, 4.5, 3.6, 1.5)),
       ('cyan', 'ell', [(7, 7), (9.4, 9.4)])],
 406: [('navy', 'poly', [(2, 2.5), (14, 2.5), (14, 8), (8, 15), (2, 8)]), ('gold', 'poly', star(8, 7.6, 4.2, 1.8, 6, -90)), ('cyan', 'ell', [(6.8, 6.4), (9.2, 8.8)])],
 407: [('leaf', 'line', [(8, 15), (8, 7)], 1.3), ('leaf', 'ell', [(2.4, 6.4), (8, 10.4)]), ('leaf', 'ell', [(8, 4.8), (13.6, 9)]),
       ('star', 'poly', star(8, 3.4, 3, 1.2))],
 408: [('navy', 'rect', [(2, 4), (13.5, 14)]), ('paper', 'rect', [(3.4, 5.2), (12.2, 12.6)]), ('navy', 'line', [(7.8, 5), (7.8, 13)], 0.8),
       ('gold', 'poly', [(10, 1), (13.8, 5), (11.6, 5), (11.6, 8.4), (8.4, 8.4), (8.4, 5), (6.2, 5)])],
 409: [('red', 'poly', [(8, 14.6), (2, 8), (2, 4.6), (4.6, 2.4), (8, 4.8), (11.4, 2.4), (14, 4.6), (14, 8)]), ('cyan', 'ell', [(4.4, 4.4), (7, 7)]),
       ('violet', 'line', [(1, 12), (3.4, 10)], 0.8), ('violet', 'line', [(15, 12), (12.6, 10)], 0.8)],
 410: [('gold', 'ell', [(1.5, 2.5), (12.5, 13.5)]), (None, 'ell', [(5, 0.5), (15.5, 11)]), ('star', 'poly', star(12.4, 12.4, 2.6, 1.1)), ('star', 'poly', star(11.6, 4.2, 1.9, 0.8))],
 411: [('violet', 'line', [(3, 12), (8, 8), (13, 4)], 0.7), ('star', 'poly', star(3, 12, 3, 1.3)), ('star', 'poly', star(8, 8, 3.2, 1.3)), ('star', 'poly', star(13, 4, 3, 1.3))],
 412: [('violet', 'ell', [(1, 4), (15, 12)]), ('white', 'ell', [(4, 5.4), (12, 10.6)]), ('navy', 'ell', [(6, 5.6), (10, 10.4)]), ('cyan', 'ell', [(7.2, 6.8), (8.8, 8.4)]),
       ('gold', 'line', [(8, 0.6), (8, 2.6)], 0.9), ('gold', 'line', [(2.4, 1.8), (3.8, 3.4)], 0.9), ('gold', 'line', [(13.6, 1.8), (12.2, 3.4)], 0.9)],
 413: [('cyan', 'poly', [(5, 1.5), (8.4, 6), (7.4, 14.5), (2.6, 14.5), (1.6, 6)]), ('violet', 'poly', [(11.4, 4.5), (14.6, 8.4), (13.8, 14.5), (9.4, 14.5), (8.6, 8.4)]),
       ('white', 'line', [(4.4, 4), (3.6, 11)], 0.7)],
}

def main(preview=None):
    sheet = Image.open(SHEET).convert('RGBA')
    tiles = []
    for idx, sh in ICONS.items():
        ic = Image.fromarray(paint(sh))
        x, y = (idx % 32) * 16, (idx // 32) * 16
        sheet.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); sheet.alpha_composite(ic, (x, y))
        tiles.append(ic)
    sheet.save(SHEET)
    if preview:
        k = 8; pv = Image.new('RGBA', (len(tiles) * (16 * k + 6), 16 * k + 6), (50, 48, 60, 255))
        for i, t in enumerate(tiles): pv.alpha_composite(t.resize((16 * k, 16 * k), Image.NEAREST), (3 + i * (16 * k + 6), 3))
        pv.save(preview)

if __name__ == '__main__':
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
