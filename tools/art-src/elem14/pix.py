# 정령사 v14 손도트 엔진: 칸마다 (재질, 명암 단, 부위)를 겹(layer) 차례대로 얹음.
#  재질 사다리는 뱀파이어처럼 그늘 쪽으로 갈수록 붉고 짙게 기울어짐. 0 = 가장 밝음.
import numpy as np
F = 64
RAMP = {
    'hair': [(255, 248, 226), (254, 233, 190), (248, 212, 156), (240, 190, 128), (226, 164, 106), (204, 134, 88), (172, 102, 74),
             (134, 70, 60), (94, 44, 48)],
    'skin': [(255, 243, 232), (255, 229, 214), (250, 210, 192), (236, 184, 168), (208, 150, 140), (160, 104, 104)],
    'green': [(158, 188, 116), (116, 152, 90), (84, 122, 72), (62, 96, 60), (46, 74, 52), (33, 56, 44), (23, 40, 36), (15, 26, 27)],
    'cream': [(255, 254, 248), (250, 243, 228), (238, 225, 204), (220, 202, 180), (194, 172, 154), (158, 134, 124), (116, 92, 94)],
    'gold': [(255, 240, 170), (244, 206, 110), (214, 160, 72), (166, 114, 52), (112, 74, 42)],
    'gem': [(220, 255, 236), (120, 236, 176), (44, 176, 124), (22, 104, 82)],
    'eye': [(255, 255, 250), (176, 214, 98), (118, 168, 62), (70, 118, 48), (38, 70, 38)],
    'line': [(40, 26, 30), (64, 34, 38)],
    'mouth': [(214, 110, 108), (176, 80, 84)],
    'blush': [(252, 182, 170)],
    'wood': [(226, 172, 104), (190, 128, 66), (140, 88, 48), (96, 58, 32)],
}

class Canvas:
    def __init__(s):
        s.mat = np.full((F, F), '', object); s.lv = np.zeros((F, F), int)
        s.part = np.full((F, F), '', object); s.z = np.zeros((F, F), int); s.zc = 0
    def layer(s): s.zc += 1; return s
    def put(s, x, y, mat, lv, part=None):
        x, y = int(x), int(y)
        if 0 <= x < F and 0 <= y < F:
            s.mat[y, x] = mat; s.lv[y, x] = max(0, min(len(RAMP[mat]) - 1, int(round(lv)))); s.z[y, x] = s.zc
            if part is not None: s.part[y, x] = part
    def stamp(s, rows, key, x0, y0, part=None):
        s.layer()
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in key: s.put(x0 + dx, y0 + dy, *key[ch], part)
    def darken(s, x, y, n=1):
        if 0 <= x < F and 0 <= y < F and s.mat[y, x]:
            s.lv[y, x] = min(len(RAMP[s.mat[y, x]]) - 1, s.lv[y, x] + n)
    def img(s):
        o = np.zeros((F, F, 4), np.uint8)
        for y in range(F):
            for x in range(F):
                m = s.mat[y, x]
                if m: o[y, x, :3] = RAMP[m][s.lv[y, x]]; o[y, x, 3] = 255
        return o

def poly(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; out = set()
    for y in range(int(np.floor(min(ys))), int(np.ceil(max(ys))) + 1):
        for x in range(int(np.floor(min(xs))), int(np.ceil(max(xs))) + 1):
            px, py = x + .5, y + .5; ins = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi: ins = not ins
                j = i
            if ins: out.add((x, y))
    return out
def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(int(cy - ry - 2), int(cy + ry + 3)) for x in range(int(cx - rx - 2), int(cx + rx + 3))
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1.0}
def rows(spec):
    """{y: (x0, x1)} → 칸 모음"""
    return {(x, y) for y, (a, b) in spec.items() for x in range(a, b + 1)}
def bez(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        q = (int(np.floor(x)), int(np.floor(y)))
        if not pts or pts[-1] != q: pts.append(q)
    return pts
def edge(cells):
    cells = set(cells)
    return {(x, y) for (x, y) in cells if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

def gridview(img, path, Z=10, bg=(61, 59, 72), crop=None):
    from PIL import Image, ImageDraw
    im = Image.fromarray(img)
    if crop: im = im.crop(crop)
    w, h = im.size
    im = im.resize((w * Z, h * Z), Image.NEAREST)
    o = Image.new('RGBA', im.size, bg + (255,)); o.alpha_composite(im); d = ImageDraw.Draw(o)
    ox, oy = (crop[0], crop[1]) if crop else (0, 0)
    for i in range(0, 65):
        X = (i - ox) * Z; Y = (i - oy) * Z
        if i % 4: continue
        c = (255, 255, 0, 70) if i % 8 == 0 else (255, 255, 255, 25)
        d.line([(X, 0), (X, h * Z)], fill=c); d.line([(0, Y), (w * Z, Y)], fill=c)
        if i % 8 == 0: d.text((X + 2, 2), str(i), fill=(255, 255, 0)); d.text((2, Y + 2), str(i), fill=(255, 255, 0))
    o.save(path)
