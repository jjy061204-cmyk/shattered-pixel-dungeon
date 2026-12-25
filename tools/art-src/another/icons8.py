# 16x16 아이콘 공용 엔진 (12-25): 8배로 모양을 그린 뒤 칸마다 가장 많이 덮인 재질로 줄이고, 재질마다 네 단(외곽선·그늘·바탕·빛) 베벨 + 바깥 외곽선
#  (summoner/talent_icons.py의 방식을 떼어 낸 것) — 도움 함수: flame·bolt·star·arc·sword·flake·shield
import math
import numpy as np
from PIL import Image, ImageDraw
from collections import Counter
F, S = 16, 8

PAL = {
 'arc':   ((10, 24, 66), (48, 112, 204), (104, 186, 252), (222, 244, 255)),
 'arc2':  ((8, 16, 46), (28, 60, 130), (44, 92, 178), (92, 150, 226)),
 'fire':  ((70, 14, 10), (196, 54, 24), (246, 128, 36), (255, 190, 70)),
 'hot':   ((90, 40, 8), (250, 190, 60), (255, 230, 120), (255, 255, 220)),
 'ice':   ((14, 48, 88), (84, 162, 222), (156, 216, 248), (240, 254, 255)),
 'storm': ((66, 42, 6), (214, 150, 28), (255, 212, 64), (255, 252, 196)),
 'volt':  ((26, 20, 70), (96, 90, 210), (150, 150, 250), (226, 226, 255)),
 'earth': ((38, 24, 12), (124, 84, 46), (172, 128, 76), (222, 190, 134)),
 'mud':   ((26, 16, 8), (78, 52, 30), (106, 74, 44), (140, 102, 62)),
 'steel': ((26, 30, 42), (108, 120, 142), (166, 178, 198), (240, 246, 255)),
 'iron':  ((16, 18, 26), (58, 66, 84), (86, 96, 118), (130, 142, 166)),
 'wind':  ((10, 52, 46), (66, 164, 134), (130, 218, 182), (228, 255, 242)),
 'gold':  ((60, 34, 8), (178, 120, 40), (232, 180, 70), (255, 236, 150)),
 'red':   ((56, 8, 12), (164, 34, 40), (214, 60, 56), (255, 140, 120)),
 'teal':  ((8, 44, 44), (30, 110, 104), (52, 150, 138), (120, 206, 190)),
 'paper': ((60, 46, 30), (200, 180, 140), (236, 222, 186), (255, 250, 230)),
 'bread': ((60, 30, 10), (170, 100, 40), (214, 150, 74), (246, 208, 140)),
 'meat':  ((60, 18, 14), (156, 66, 44), (200, 100, 66), (240, 160, 116)),
 'white': ((60, 70, 100), (180, 190, 220), (226, 232, 248), (255, 255, 255)),
 'rose':  ((72, 20, 44), (190, 86, 116), (236, 146, 164), (255, 220, 214)),
 'violet':((24, 10, 50), (92, 60, 170), (140, 106, 222), (204, 178, 255)),
 'dark':  ((8, 8, 14), (24, 26, 38), (38, 42, 58), (62, 68, 90)),
 'wood':  ((34, 18, 8), (96, 58, 28), (134, 86, 46), (178, 126, 76)),
}

def star(cx, cy, r1, r2, n=5, rot=-90):
    p = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + i * 180 / n)
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p

def flame(cx, by, w, h, lean=0.0):
    """불꽃 하나 (밑이 둥글고 끝이 뾰족)"""
    p = []
    for i in range(25):
        t = i / 24 * 2 * math.pi
        x = math.sin(t); y = -math.cos(t)          # y -1 위
        k = (1 - y) / 2                             # 0 위 .. 1? (아래 0)
        up = (1 + (-y)) / 2
        ww = w / 2 * (0.25 + 0.75 * math.sin(math.pi * min(1, (1 - up) * 1.15 + 0.02)) ** 0.8) if up < 0.98 else 0.05
        p.append((cx + x * ww + lean * up * up, by - h * up))
    return p

def arc(cx, cy, r, a0, a1, thick, sharp=True, n=18):
    """초승달 호"""
    out, inn = [], []
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t)
        k = math.sin(math.pi * t) ** 0.6 if sharp else 1
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        rr = r - thick * k
        inn.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return out + inn[::-1]

def bolt(x0, y0, x1, y1, w=1.6, j=1.6):
    """꺾인 번개 (선 넷)"""
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    P = [(x0, y0), (x0 + dx * .42 + nx * j, y0 + dy * .42 + ny * j), (x0 + dx * .52 - nx * j, y0 + dy * .52 - ny * j), (x1, y1)]
    return P

def sword(tip, hilt, mat='steel', grip='gold', w=1.9, gw=4.6, hl=2.6):
    """칼: 날 → 코등이 → 자루"""
    tx, ty = tip; hx, hy = hilt
    dx, dy = tx - hx, ty - hy; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    neck = (tx - ux * w * 1.1, ty - uy * w * 1.1)
    blade = [(hx + nx * w / 2, hy + ny * w / 2), (neck[0] + nx * w / 2, neck[1] + ny * w / 2), tip,
             (neck[0] - nx * w / 2, neck[1] - ny * w / 2), (hx - nx * w / 2, hy - ny * w / 2)]
    return [(mat, 'poly', blade),
            ('wood', 'line', [(hx, hy), (hx - ux * hl, hy - uy * hl)], 1.3),
            (grip, 'line', [(hx + nx * gw / 2, hy + ny * gw / 2), (hx - nx * gw / 2, hy - ny * gw / 2)], 1.3)]

def flake(cx, cy, r, mat, w=1.0):
    o = []
    for k in range(3):
        a = math.radians(90 + 60 * k)
        o.append((mat, 'line', [(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], w))
    return o

def shield(cx, cy, w, h):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h * .08), (cx + w * .3, cy + h * .33), (cx, cy + h / 2), (cx - w * .3, cy + h * .33), (cx - w / 2, cy + h * .08)]

def cells(shapes, cut=0.62):
    names = []
    lab = Image.new('L', (F * S, F * S), 0); d = ImageDraw.Draw(lab)
    for sh in shapes:
        mat, kind, pts = sh[:3]; w = sh[3] if len(sh) > 3 else 1
        if mat is None: k = 0
        else:
            if mat not in names: names.append(mat)
            k = names.index(mat) + 1
        P = [(x * S, y * S) for x, y in pts]
        if kind == 'poly': d.polygon(P, fill=k)
        elif kind == 'ell': d.ellipse([P[0], P[1]], fill=k)
        elif kind == 'rect': d.rectangle([P[0], P[1]], fill=k)
        elif kind == 'line': d.line(P, fill=k, width=max(1, int(round(w * S))), joint='curve')
    a = np.asarray(lab); g = np.zeros((F, F), int)
    for y in range(F):
        for x in range(F):
            c = Counter(a[y * S:(y + 1) * S, x * S:(x + 1) * S].reshape(-1).tolist()).most_common()
            top, n = c[0]
            if top == 0 and len(c) > 1 and n < S * S * cut: top = c[1][0]
            g[y, x] = top
    return g, names

def paint(shapes, outline=True, cut=0.62):
    g, names = cells(shapes, cut)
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
    if outline:
        for y in range(F):
            for x in range(F):
                if o[y, x, 3]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < F and 0 <= yy < F and g[yy, xx]:
                        out[y, x, :3] = PAL[names[g[yy, xx] - 1]][0]; out[y, x, 3] = 255; break
    return Image.fromarray(out)

def framed(shapes, bg, cut=0.62):
    """원작 전직 아이콘처럼 바탕을 깐 것: bg = 바탕색 (둘째 단은 아래쪽 줄)"""
    im = Image.new('RGBA', (F, F), bg + (255,))
    im.alpha_composite(paint(shapes, True, cut))
    return im

def sheet(tiles, cols=14, k=6, bg=(58, 58, 70, 255)):
    r = -(-len(tiles) // cols)
    pv = Image.new('RGBA', (cols * (16 * k + 6), r * (16 * k + 6)), bg)
    for i, t in enumerate(tiles):
        pv.alpha_composite(t.resize((16 * k, 16 * k), Image.NEAREST), (3 + i % cols * (16 * k + 6), 3 + i // cols * (16 * k + 6)))
    return pv
