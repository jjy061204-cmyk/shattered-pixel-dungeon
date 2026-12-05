#!/usr/bin/env python3
# Small pixel-art toolkit: shaded primitives -> ramp-quantised colours -> selective outline
import math
import numpy as np

LIGHT = np.array([-0.55, -0.65, 0.52]); LIGHT = LIGHT / np.linalg.norm(LIGHT)

def hexc(h):
    h = h.lstrip('#'); return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))

class Mat:
    def __init__(self, ramp, alpha=1.0, outline=None, edge=True):
        self.ramp = [hexc(c) if isinstance(c, str) else c for c in ramp]
        self.alpha = alpha
        o = outline if outline is not None else tuple(int(v*0.45) for v in self.ramp[0])
        self.outline = hexc(o) if isinstance(o, str) else o
        self.edge = edge

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.mat = np.full((h, w), -1, int)       # material index
        self.shade = np.zeros((h, w))             # 0..1
        self.fixed = np.full((h, w, 4), -1, int)  # explicit colours (override)
        self.mats = []
        self.edge = np.zeros((h, w), bool)        # inner edge (darkest tone)
        Y, X = np.mgrid[0:h, 0:w]
        self.X = X + 0.5; self.Y = Y + 0.5

    def m(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)

    def _put(self, mask, mat, shade, edge=True):
        i = self.m(mat)
        if edge and mat.edge:
            prev = self.mat
            e = np.zeros_like(mask)
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                nm = np.roll(np.roll(mask, dy, 0), dx, 1)
                npv = np.roll(np.roll(prev, dy, 0), dx, 1)
                # pixel of this shape whose neighbour (outside the shape) belongs to another material
                e |= mask & ~nm & (npv >= 0) & (npv != i)
            self.edge[mask] = False
            self.edge[e] = True
        else:
            self.edge[mask] = False
        self.mat[mask] = i
        self.shade[mask] = np.clip(shade[mask] if np.ndim(shade) else shade, 0, 1)
        self.fixed[mask] = -1

    # ---- primitives ----
    def ellipse(self, cx, cy, rx, ry, mat, edge=True, flat=0.0, ang=0.0):
        X, Y = self.X - cx, self.Y - cy
        if ang:
            a = math.radians(ang); X, Y = X*math.cos(a)+Y*math.sin(a), -X*math.sin(a)+Y*math.cos(a)
        nx, ny = X/rx, Y/ry
        d = nx*nx + ny*ny
        mask = d <= 1.0
        nz = np.sqrt(np.clip(1-d, 0, 1))
        sh = np.clip(nx*LIGHT[0] + ny*LIGHT[1] + nz*LIGHT[2], 0, 1)
        sh = sh*(1-flat) + 0.6*flat
        self._put(mask, mat, 0.15 + 0.85*sh, edge)
        return mask

    def capsule(self, x0, y0, x1, y1, r0, r1, mat, edge=True):
        dx, dy = x1-x0, y1-y0; L2 = dx*dx+dy*dy or 1e-6
        t = np.clip(((self.X-x0)*dx + (self.Y-y0)*dy)/L2, 0, 1)
        px, py = x0 + t*dx, y0 + t*dy
        r = r0 + (r1-r0)*t
        ox, oy = self.X - px, self.Y - py
        d = np.hypot(ox, oy)
        mask = d <= r
        rr = np.maximum(r, 1e-3)
        nx, ny = ox/rr, oy/rr
        nz = np.sqrt(np.clip(1 - nx*nx - ny*ny, 0, 1))
        sh = np.clip(nx*LIGHT[0] + ny*LIGHT[1] + nz*LIGHT[2], 0, 1)
        self._put(mask, mat, 0.15 + 0.85*sh, edge)
        return mask

    def stroke(self, pts, widths, mat, edge=True):
        """poly-line with varying radius (list of (x,y), list of radii)"""
        for i in range(len(pts)-1):
            self.capsule(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], widths[i], widths[i+1], mat, edge)

    def poly(self, pts, mat, shade=None, edge=True):
        from matplotlib.path import Path
        p = Path(pts)
        inside = p.contains_points(np.stack([self.X.ravel(), self.Y.ravel()], 1)).reshape(self.h, self.w)
        if shade is None:
            # gentle top-left gradient
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            u = (self.X - min(xs))/max(1, max(xs)-min(xs)); v = (self.Y - min(ys))/max(1, max(ys)-min(ys))
            shade = 0.85 - 0.35*u - 0.35*v + 0.25
        self._put(inside, mat, shade if np.ndim(shade) else np.full((self.h, self.w), shade), edge)
        return inside

    def px(self, x, y, col, a=255):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            c = hexc(col) if isinstance(col, str) else col
            self.fixed[y, x] = (c[0], c[1], c[2], a)
            if self.mat[y, x] < 0: self.mat[y, x] = -2   # marks "occupied by fixed pixel"

    def pxs(self, pts, col, a=255):
        for (x, y) in pts: self.px(x, y, col, a)

    def grid(self, rows, pal, ox, oy):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal: self.px(ox+i, oy+j, pal[ch])

    def erase(self, mask):
        self.mat[mask] = -1; self.fixed[mask] = -1; self.edge[mask] = False

    # ---- render ----
    def render(self, outline=True):
        out = np.zeros((self.h, self.w, 4), np.uint8)
        for i, mat in enumerate(self.mats):
            sel = self.mat == i
            n = len(mat.ramp)
            idx = np.clip((self.shade*n).astype(int), 0, n-1)
            for k in range(n):
                s = sel & (idx == k)
                out[s, :3] = mat.ramp[k]
            out[sel, 3] = int(mat.alpha*255)
            # inner edges -> darkest tone
            e = sel & self.edge
            out[e, :3] = mat.ramp[0]
        f = self.fixed[..., 0] >= 0
        out[f] = self.fixed[f].astype(np.uint8)
        if outline:
            filled = out[..., 3] > 0
            o = np.zeros_like(filled)
            o[1:, :] |= filled[:-1, :]; o[:-1, :] |= filled[1:, :]
            o[:, 1:] |= filled[:, :-1]; o[:, :-1] |= filled[:, 1:]
            o &= ~filled
            # outline colour: from the neighbouring material
            ys, xs = np.where(o)
            for y, x in zip(ys, xs):
                col = None
                for dx, dy in ((0,1),(0,-1),(1,0),(-1,0)):
                    yy, xx = y+dy, x+dx
                    if 0 <= yy < self.h and 0 <= xx < self.w and out[yy, xx, 3] > 0:
                        mi = self.mat[yy, xx]
                        if mi >= 0: col = self.mats[mi].outline; a = max(150, int(self.mats[mi].alpha*255)); break
                        else: col = tuple(int(v*0.4) for v in out[yy, xx, :3]); a = 255
                if col is not None:
                    out[y, x, :3] = col; out[y, x, 3] = a
        return out

def flame(cv, x, y, h, w, t, seed, mats, lean=0.0):
    """procedural flame tongue at base (x,y), height h, width w. mats = (outer, mid, core)"""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28)
    hh = h*(0.75 + 0.25*math.sin(t*2*math.pi + ph))
    sway = math.sin(t*2*math.pi*1.0 + ph)*w*0.35 + lean
    pts_l, pts_r = [], []
    N = 8
    for k in range(N+1):
        f = k/N
        cy = y - hh*f
        cx = x + sway*f*f
        ww = w*(1-f)**0.8*(0.9 + 0.2*math.sin(f*7 + t*12 + ph))
        pts_l.append((cx-ww, cy)); pts_r.append((cx+ww, cy))
    poly = pts_l + pts_r[::-1]
    outer, mid, core = mats
    cv.poly(poly, outer, shade=0.7, edge=False)
    # inner tongue
    pl, pr = [], []
    for k in range(N+1):
        f = k/N
        cy = y - hh*0.75*f
        cx = x + sway*0.8*f*f
        ww = w*0.6*(1-f)**0.8
        pl.append((cx-ww, cy)); pr.append((cx+ww, cy))
    cv.poly(pl+pr[::-1], mid, shade=0.7, edge=False)
    pl, pr = [], []
    for k in range(N+1):
        f = k/N
        cy = y - hh*0.45*f
        cx = x + sway*0.6*f*f
        ww = w*0.32*(1-f)
        pl.append((cx-ww, cy)); pr.append((cx+ww, cy))
    cv.poly(pl+pr[::-1], core, shade=0.7, edge=False)

def melt(img, p, cx, ground=46, spread=0.3):
    """inverse-mapped squash toward the ground (no gaps)"""
    S = img.shape[0]
    out = np.zeros_like(img)
    sy = max(0.08, 1 - 0.92*p*p)
    sx = 1 + spread*p
    for y in range(S):
        ys = ground - (ground - y)/sy
        if ys < 0 or ys >= S: continue
        for x in range(img.shape[1]):
            xs = cx + (x - cx)/sx
            if 0 <= xs < img.shape[1]:
                out[y, x] = img[int(ys), int(xs)]
    return out

def over(base, top):
    """alpha-composite top (uint8 RGBA) over base, returns new array"""
    b = base.astype(float)/255; t = top.astype(float)/255
    a = t[..., 3:4] + b[..., 3:4]*(1 - t[..., 3:4])
    rgb = np.where(a > 0, (t[..., :3]*t[..., 3:4] + b[..., :3]*b[..., 3:4]*(1 - t[..., 3:4]))/np.maximum(a, 1e-6), 0)
    return (np.concatenate([rgb, a], -1)*255 + 0.5).astype(np.uint8)
