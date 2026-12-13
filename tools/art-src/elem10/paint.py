# 작은 도트 그리기 도구: 64칸 캔버스에 모양(마스크)을 베벨 음영으로 칠하고, 부위마다 자기 사다리의 어두운 색으로
# 테두리를 두르고(아래·오른쪽은 가장 어둡게, 위·왼쪽은 한 단 밝게), 손으로 쓴 글자 그림(스탬프)을 찍음
import numpy as np, cv2

F = 64
YY, XX = np.mgrid[0:F, 0:F]

def _run(mask, dx, dy, cap=3):
    d = np.full((F, F), cap + 1)
    for k in range(cap, 0, -1):
        sh = np.zeros((F, F), bool)
        y0, y1 = max(0, -dy * k), min(F, F - dy * k); x0, x1 = max(0, -dx * k), min(F, F - dx * k)
        sh[y0:y1, x0:x1] = mask[y0 + dy * k:y1 + dy * k, x0 + dx * k:x1 + dx * k]
        d[~sh] = k
    return d

class Canvas:
    def __init__(self):
        self.rgb = np.zeros((F, F, 3), np.uint8); self.a = np.zeros((F, F), bool)
        self.tag = np.zeros((F, F), '<U8')          # 칸마다 부위 이름 (동작용 부위 나누기)

    def img(self):
        o = np.zeros((F, F, 4), np.uint8); o[..., :3] = self.rgb; o[..., 3] = self.a * 255; return o

    def put(self, x, y, c, tag=None):
        if 0 <= x < F and 0 <= y < F:
            self.rgb[y, x] = c; self.a[y, x] = True
            if tag: self.tag[y, x] = tag

    def paint(self, mask, ramp, tag, base=0.55, grad=0.3, bevel=1.0, outline=True, light=None, top=None, bot=None):
        mask = mask.copy()
        if not mask.any(): return mask
        ys = YY[mask]; t0 = ys.min() if top is None else top; t1 = ys.max() if bot is None else bot
        du, dd, dl, dr = _run(mask, 0, -1), _run(mask, 0, 1), _run(mask, -1, 0), _run(mask, 1, 0)
        v = np.full((F, F), base, float) + grad * (0.5 - (YY - t0) / max(1, t1 - t0))
        v += bevel * (np.where(du == 1, 0.2, 0) + np.where(du == 2, 0.07, 0) + np.where(dl == 1, 0.07, 0)
                      - np.where(dd == 1, 0.22, 0) - np.where(dd == 2, 0.08, 0) - np.where(dr == 1, 0.1, 0))
        if light is not None: v = v + light
        n = len(ramp)
        idx = np.clip(np.rint(v * (n - 1)), 0, n - 1).astype(int)
        if outline:
            ed = mask & ((dd == 1) | (dr == 1)); el = mask & ((du == 1) | (dl == 1)) & ~ed
            idx[ed] = 0; idx[el] = np.minimum(idx[el], 1)
        R = np.array(ramp, np.uint8)
        self.rgb[mask] = R[idx[mask]]; self.a |= mask; self.tag[mask] = tag
        return mask

    def stamp(self, x0, y0, rows, pal, tag=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal: self.put(x0 + i, y0 + j, pal[ch], tag)

    def ring(self, col):
        r = cv2.dilate(self.a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~self.a
        self.rgb[r] = col; self.a |= r

def ell(cx, cy, rx, ry):
    return ((XX + 0.5 - cx) / rx) ** 2 + ((YY + 0.5 - cy) / ry) ** 2 <= 1.0

def poly(pts):
    m = np.zeros((F * 4, F * 4), np.uint8)
    cv2.fillPoly(m, [np.array([(x * 4, y * 4) for x, y in pts], np.int32)], 1)
    return cv2.resize(m.astype(np.float32), (F, F), interpolation=cv2.INTER_AREA) >= 0.5

def rect(x0, y0, x1, y1):
    return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)

def seams(cv, order, k=0.42, skip=()):
    """부위 경계선: 서로 다른 부위가 맞닿은 곳에서 뒤쪽 부위 칸을 어둡게 (뱀파이어처럼 부위마다 또렷한 안쪽 선)"""
    pr = {t: i for i, t in enumerate(order)}
    P = np.vectorize(lambda t: pr.get(t, -1))(cv.tag)
    dark = np.zeros((F, F), bool)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(P, -dy, 0), -dx, 1)
        na = np.roll(np.roll(cv.a, -dy, 0), -dx, 1)
        dark |= cv.a & na & (P >= 0) & (nb > P)
    for t in skip: dark &= cv.tag != t
    cv.rgb[dark] = (cv.rgb[dark].astype(float) * k).astype(np.uint8)
    return dark

def line_pts(x0, y0, x1, y1):
    pts = []; dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
    return pts
