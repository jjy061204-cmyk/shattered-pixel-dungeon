import numpy as np
from PIL import Image
from scipy import ndimage
SRC = '/home/claude/artgen/'
def load(name, athr=128, drop_bottom_dark=None, keep_largest=True, cut_right=None, cut_below=None):
    im = np.asarray(Image.open(SRC + name).convert('RGBA')).copy()
    a = im[..., 3]
    m = a >= athr
    if drop_bottom_dark is not None:
        # remove dark, low-alpha-ish puddle/shadow pixels in the bottom band
        ys = np.where(m.any(1))[0]; y0, y1 = ys.min(), ys.max()
        band = int(y1 - (y1 - y0)*drop_bottom_dark)
        rgb = im[..., :3].astype(int)
        lum = rgb.mean(2)
        skin = (rgb[..., 0] > 170) & (rgb[..., 1] > 130)
        kill = (np.arange(im.shape[0])[:, None] >= band) & (lum < 110) & ~skin
        m &= ~kill
    if cut_right is not None: m[:, cut_right:] = False
    if cut_below is not None: m[cut_below:, :] = False
    m = ndimage.binary_opening(m, iterations=1)
    if keep_largest:
        lab, n = ndimage.label(m)
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n+1))
            keep = [i+1 for i, s in enumerate(sizes) if s >= sizes.max()*0.03]
            m = np.isin(lab, keep)
    im[..., 3] = np.where(m, 255, 0)
    return im

def face_center(im, top=0.45):
    a = im[..., 3] > 0
    ys, xs = np.where(a); y0, y1 = ys.min(), ys.max()
    rgb = im[..., :3].astype(int)
    skin = a & (rgb[..., 0] > 200) & (rgb[..., 1] > 150) & (rgb[..., 2] > 120) & (rgb[..., 0] >= rgb[..., 2] + 10)
    skin[int(y0 + (y1 - y0)*top):] = False
    lab, n = ndimage.label(skin)
    if n == 0: return None
    sizes = ndimage.sum(skin, lab, range(1, n+1)); i = np.argmax(sizes) + 1
    fy, fx = np.where(lab == i)
    return fx.mean(), fy.mean(), max(fx.max()-fx.min(), fy.max()-fy.min())

def bulge(im, cx, cy, R, mag):
    """magnify the disc of radius R around (cx,cy) by mag at the centre, smoothly back to 1 at R"""
    H, W = im.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = X - cx, Y - cy
    r = np.sqrt(dx*dx + dy*dy)
    f = np.clip(1 - (r/R)**2, 0, 1)**2
    s = 1 - (1 - 1/mag)*f
    sx, sy = cx + dx*s, cy + dy*s
    out = np.zeros_like(im)
    pm = im.astype(np.float32); pm[..., :3] *= pm[..., 3:4]/255
    ch = [ndimage.map_coordinates(pm[..., i], [sy, sx], order=1, mode='constant') for i in range(4)]
    o = np.dstack(ch)
    rgb = np.where(o[..., 3:4] > 0, o[..., :3]/np.maximum(o[..., 3:4], 1e-3)*255, 0)
    out = np.dstack([np.clip(rgb, 0, 255), np.where(o[..., 3] >= 128, 255, 0)]).astype(np.uint8)
    return out

def prep(name, mag=1.3, rk=1.6, dy=0.0, **kw):
    im = load(name, **kw)
    fc = face_center(im)
    if fc and mag != 1:
        cx, cy, sz = fc
        im = bulge(im, cx, cy + sz*dy, sz*rk, mag)
    return im

def keep_feet_only(im, band=0.1, half=0.12):
    """drop bottom-band pixels outside the central column (puddles, shadows)"""
    a = im[..., 3] > 0
    ys, xs = np.where(a); y0, y1 = ys.min(), ys.max(); x0, x1 = xs.min(), xs.max()
    yb = int(y1 - (y1 - y0)*band)
    cx = np.median(xs[ys > yb]) if (ys > yb).any() else (x0 + x1)/2
    o = im.copy()
    sel = np.zeros_like(a); sel[yb:, :] = True
    col = np.zeros_like(a); col[:, int(cx - (x1-x0)*half):int(cx + (x1-x0)*half)] = True
    rgb = im[..., :3].astype(int)
    skin = (rgb[..., 0] > 170) & (rgb[..., 1] > 120)
    o[sel & ~(col & (skin | (rgb.mean(2) > 90))), 3] = 0
    return o
