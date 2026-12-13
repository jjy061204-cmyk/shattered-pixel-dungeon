# 정령사 v13: 1판(elem11 첫 판)의 자리·비율을 바탕으로 뱀파이어 꼬마 규격에 맞춰 부위마다 모양을 잡고 손으로 명암을 넣어 다시 찍음.
# 자동 축소의 얼룩(흰·초록 점 섞임)을 없애려고 재질마다 정해 둔 명암 사다리로만 칠함.
#  결과: base.npy(64x64 RGBA, 바깥 두 겹 테두리 없음 — 동작에서 붙임) + parts.npz(동작용 부위)
import os, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
F = 64

# ── 재질별 명암 사다리 (0 = 가장 밝음) ──
RAMP = {
    'hair': [(255, 244, 212), (253, 222, 168), (246, 192, 134), (230, 150, 100), (192, 104, 74), (134, 60, 54), (84, 36, 40)],
    'skin': [(255, 238, 222), (255, 224, 202), (246, 196, 174), (222, 156, 140), (170, 104, 100)],
    'green': [(132, 168, 104), (88, 128, 78), (56, 92, 58), (36, 66, 46), (22, 44, 34), (12, 26, 22)],
    'cream': [(255, 253, 246), (244, 234, 214), (224, 206, 180), (190, 166, 140), (142, 116, 104), (96, 72, 72)],
    'gold': [(255, 232, 150), (240, 196, 100), (200, 146, 62), (146, 96, 44), (92, 58, 34)],
    'gem': [(214, 255, 230), (110, 232, 168), (40, 168, 116), (22, 104, 78)],
    'eye': [(236, 250, 214), (168, 198, 82), (104, 146, 52), (58, 94, 40), (34, 56, 30)],
    'line': [(40, 26, 30)],
    'mouth': [(214, 112, 106)],
    'blush': [(250, 178, 166)],
}
LINE = RAMP['line'][0]

class Canvas:
    def __init__(s):
        s.mat = np.full((F, F), '', object)     # 재질 이름
        s.lv = np.zeros((F, F), int)             # 명암 단
        s.part = np.full((F, F), '', object)     # 동작용 부위 이름
        s.z = np.zeros((F, F), int); s.zc = 0     # 그린 차례 (앞에 있는 것일수록 큼)
    def layer(s): s.zc += 1
    def put(s, x, y, mat, lv, part=None):
        x, y = int(x), int(y)
        if 0 <= x < F and 0 <= y < F:
            lv = max(0, min(len(RAMP[mat]) - 1, int(lv)))
            s.mat[y, x] = mat; s.lv[y, x] = lv; s.z[y, x] = s.zc
            if part is not None: s.part[y, x] = part
    def stamp(s, rows, key, x0, y0, part):
        """글자 그림 찍기: key = {글자: (재질, 단)}, '.'은 건너뜀"""
        s.layer()
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in key: s.put(x0 + dx, y0 + dy, *key[ch], part)
    def occlude(s, groups, amt=2):
        """뒤에 있는 부위가 앞 부위와 맞닿는 칸을 짙게 (그림자 겸 경계선) — groups: 부위 → 묶음 이름"""
        lv = s.lv.copy()
        for y in range(F):
            for x in range(F):
                m = s.mat[y, x]
                if not m or m == 'line': continue
                g = groups.get(s.part[y, x], s.part[y, x])
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < F and 0 <= Y < F and s.mat[Y, X] and s.z[Y, X] > s.z[y, x] and groups.get(s.part[Y, X], s.part[Y, X]) != g:
                        lv[y, x] = min(len(RAMP[m]) - 1, max(s.lv[y, x] + amt, len(RAMP[m]) - 2)); break
        s.lv = lv
    def get(s, x, y):
        if 0 <= x < F and 0 <= y < F: return s.mat[y, x]
        return ''
    def img(s):
        o = np.zeros((F, F, 4), np.uint8)
        for y in range(F):
            for x in range(F):
                m = s.mat[y, x]
                if m: o[y, x] = RAMP[m][s.lv[y, x]] + (255,)
        return o

# ── 모양 ──
def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(int(cy - ry - 1), int(cy + ry + 2)) for x in range(int(cx - rx - 1), int(cx + rx + 2))
            if ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2 <= 1.0}
def poly(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; out = set()
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            px, py = x + .5, y + .5; ins = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi: ins = not ins
                j = i
            if ins: out.add((x, y))
    return out
def rect(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
def line(x0, y0, x1, y1):
    pts = []; dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
    return pts

def shade(cv, cells, mat, base, part, light=(-0.6, -0.8), grad=1.6, rim=1, hi=1, outline=True, lvmax=None):
    """덩어리 하나를 칠함: 빛은 왼쪽 위에서. 덩어리 안 위치에 따라 base±grad, 오른쪽·아래 가장자리는 rim만큼 어둡게,
    왼쪽 위 가장자리는 hi만큼 밝게, 바깥 가장자리 중 오른쪽·아래는 선(line)."""
    cells = set(cells); cv.layer()
    if not cells: return
    xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    w, h = max(1, max(xs) - min(xs)), max(1, max(ys) - min(ys))
    n = len(RAMP[mat]) - 1 if lvmax is None else lvmax
    for (x, y) in cells:
        t = ((x - cx) / w * light[0] + (y - cy) / h * light[1]) * -2   # -1(밝은 쪽) … 1(어두운 쪽)
        v = base + t * grad
        dr = ((x + 1, y) not in cells) or ((x, y + 1) not in cells)
        ul = ((x - 1, y) not in cells) or ((x, y - 1) not in cells)
        if dr: v += rim
        elif ul: v -= hi
        cv.put(x, y, mat, min(n, round(v)), part)
    if outline:
        for (x, y) in cells:
            if ((x, y + 1) not in cells and (x + 1, y) not in cells):
                cv.put(x, y, mat, n, part)

def fill(cv, cells, mat, lv, part=None):
    cv.layer()
    for (x, y) in cells: cv.put(x, y, mat, lv, part)
def edge_line(cv, cells, mat='line', lv=0, part=None, sides='all'):
    """덩어리 바깥으로 한 칸 선을 두름"""
    cells = set(cells); ring = set()
    for (x, y) in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in cells: continue
            if sides == 'down' and dy != 1: continue
            ring.add(q)
    for (x, y) in ring: cv.put(x, y, mat, lv, part)
def inner_edge(cells):
    cells = set(cells)
    return {(x, y) for (x, y) in cells if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

def gridview(img, path, Z=12, bg=(61, 59, 72)):
    from PIL import ImageDraw
    im = Image.fromarray(img).resize((F * Z, F * Z), Image.NEAREST)
    o = Image.new('RGBA', im.size, bg + (255,)); o.alpha_composite(im); d = ImageDraw.Draw(o)
    for i in range(0, 65, 4):
        c = (255, 255, 0, 80) if i % 8 == 0 else (255, 255, 255, 30)
        d.line([(i * Z, 0), (i * Z, F * Z)], fill=c); d.line([(0, i * Z), (F * Z, i * Z)], fill=c)
        if i % 8 == 0 and i < 64: d.text((i * Z + 2, 2), str(i), fill=(255, 255, 0)); d.text((2, i * Z + 2), str(i), fill=(255, 255, 0))
    o.save(path)
