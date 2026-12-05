import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ELEM = {
    'fire':  dict(core=(255, 250, 220), hi=(255, 190, 70), mid=(240, 90, 30), glow=(255, 120, 40)),
    'water': dict(core=(240, 255, 255), hi=(130, 230, 255), mid=(40, 140, 230), glow=(80, 190, 255)),
    'wind':  dict(core=(245, 255, 245), hi=(170, 255, 200), mid=(50, 190, 120), glow=(110, 240, 170)),
    'earth': dict(core=(255, 248, 210), hi=(255, 205, 90), mid=(190, 120, 40), glow=(240, 170, 60)),
}

def find_hood(im, top=0.08, bot=0.32, half=0.16):
    a = im[..., 3] > 0
    ys, xs = np.where(a); y0, y1 = ys.min(), ys.max(); x0, x1 = xs.min(), xs.max()
    H, W = y1 - y0, x1 - x0
    cxm = np.median(xs[ys < y0 + H*0.35])
    lum = im[..., :3].astype(float).mean(2)
    lum[~a] = 255
    sm = ndimage.gaussian_filter(lum, H*0.025)
    ya, yb = int(y0 + H*top), int(y0 + H*bot)
    xa, xb = int(cxm - W*half), int(cxm + W*half)
    sub = sm[ya:yb, xa:xb]
    j, i = np.unravel_index(sub.argmin(), sub.shape)
    return xa + i, ya + j, H

def paint(im, element, kind='orb', cx=None, cy=None, r=None, void=1.0):
    im = im.copy()
    if cx is None:
        cx, cy, H = find_hood(im)
        r = r or H*0.055
    E = ELEM[element]
    H_, W_ = im.shape[:2]
    Y, X = np.mgrid[0:H_, 0:W_].astype(float)
    a = im[..., 3] > 0
    # dark void of the hood (only over the figure)
    d = np.hypot((X - cx)/(r*1.55), (Y - cy)/(r*1.75))
    v = np.clip(1.25 - d, 0, 1)*void
    rgb = im[..., :3].astype(float)
    voidc = np.array([10, 8, 16], float)
    rgb = rgb*(1 - v[..., None]) + voidc*v[..., None]
    rgb[~a] = im[~a, :3]
    out = np.dstack([rgb, im[..., 3]]).astype(np.uint8)
    over = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    dr = ImageDraw.Draw(over)
    if kind == 'orb':
        # halo, body, highlight
        for k, (rr, col, al) in enumerate([(1.45, E['glow'], 90), (1.0, E['mid'], 255), (0.72, E['hi'], 255), (0.38, E['core'], 255)]):
            R = r*rr
            dr.ellipse([cx - R, cy - R, cx + R, cy + R], fill=col + (al,))
        dr.ellipse([cx - r*0.62, cy - r*0.62, cx - r*0.18, cy - r*0.18], fill=(255, 255, 255, 255))
    elif kind == 'rune':
        # angular rune glyph
        L = r*1.15; t = max(2, int(r*0.42))
        if element == 'wind':
            segs = [((0, 1), (0, -1)), ((0, -0.2), (-0.7, -0.9)), ((0, -0.2), (0.7, -0.9)), ((-0.5, 0.45), (0.5, 0.45))]
        else:  # earth
            segs = [((0, -1), (0.75, 0)), ((0.75, 0), (0, 1)), ((0, 1), (-0.75, 0)), ((-0.75, 0), (0, -1)), ((0, -1), (0, 1))]
        for col, w in [(E['glow'] + (120,), t*2.2), (E['mid'] + (255,), t*1.5), (E['hi'] + (255,), t)]:
            for (p, q) in segs:
                dr.line([cx + p[0]*L, cy + p[1]*L, cx + q[0]*L, cy + q[1]*L], fill=col, width=int(w))
        dr.ellipse([cx - t*0.6, cy - t*0.6, cx + t*0.6, cy + t*0.6], fill=E['core'] + (255,))
    ov = np.asarray(over).astype(float)/255
    base = out.astype(float)/255
    al = ov[..., 3:4]
    rgb = ov[..., :3]*al + base[..., :3]*(1 - al)
    A = np.maximum(base[..., 3:4], al)
    return (np.dstack([rgb, A])*255).astype(np.uint8)

MARKS = {
    'orb':  [".hh.", "hcch", "hcch", ".hh."],
    'wind': ["..h..", ".hhh.", "h.h.h", "..h..", "..c.."],
    'earth': ["..h..", ".hch.", "h.c.h", ".hch.", "..h.."],
}

def draw_mark(img, x, y, element, kind):
    """crisp hood mark at frame resolution: dark void, then glowing orb or rune"""
    E = ELEM[element]
    o = img.copy()
    S = o.shape[0]
    for yy in range(int(y) - 4, int(y) + 5):
        for xx in range(int(x) - 3, int(x) + 4):
            if 0 <= xx < S and 0 <= yy < S and o[yy, xx, 3] > 0:
                if ((xx + 0.5 - x)/3.1)**2 + ((yy + 0.5 - y)/3.9)**2 <= 1:
                    o[yy, xx, :3] = (12, 9, 18)
    pat = MARKS['orb' if kind == 'orb' else element]
    h_, w_ = len(pat), len(pat[0])
    x0, y0 = int(round(x - w_/2)), int(round(y - h_/2))
    # soft glow ring
    for j in range(-1, h_ + 1):
        for i in range(-1, w_ + 1):
            xx, yy = x0 + i, y0 + j
            inside = 0 <= j < h_ and 0 <= i < w_ and pat[j][i] != '.'
            if not inside and 0 <= xx < S and 0 <= yy < S and o[yy, xx, 3] > 0:
                near = any(0 <= j + b < h_ and 0 <= i + a < w_ and pat[j + b][i + a] != '.' for a in (-1, 0, 1) for b in (-1, 0, 1))
                if near:
                    o[yy, xx, :3] = (np.array(o[yy, xx, :3], float)*0.45 + np.array(E['mid'])*0.55).astype(np.uint8)
    for j, row in enumerate(pat):
        for i, ch in enumerate(row):
            xx, yy = x0 + i, y0 + j
            if ch != '.' and 0 <= xx < S and 0 <= yy < S:
                o[yy, xx, :3] = E['core'] if ch == 'c' else E['hi']; o[yy, xx, 3] = 255
    return o
