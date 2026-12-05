"""Crisp pixel-art downscale: palette quantise the supersampled canvas, then take the weighted mode per block."""
import numpy as np
from PIL import Image

def make_palette(pm, n=32):
    a = pm[..., 3]
    m = a > 128
    rgb = np.where(a[..., None] > 0, pm[..., :3]/np.maximum(a[..., None], 1e-3)*255, 0)
    px = np.clip(rgb[m], 0, 255).astype(np.uint8)
    pim = Image.fromarray(px.reshape(1, -1, 3), 'RGB').quantize(colors=n, method=Image.Quantize.MEDIANCUT, kmeans=3)
    return np.array(pim.getpalette()[:n*3]).reshape(-1, 3)

def mode_down(pm, S, k, pal, dark=1.7, cover=0.34):
    a = pm[..., 3]
    rgb = np.where(a[..., None] > 0, pm[..., :3]/np.maximum(a[..., None], 1e-3)*255, 0)
    flat = rgb.reshape(-1, 3)
    # nearest palette index (chunked)
    idx = np.empty(flat.shape[0], np.int32)
    for s in range(0, flat.shape[0], 65536):
        d = ((flat[s:s+65536, None, :] - pal[None, :, :])**2).sum(2)
        idx[s:s+65536] = d.argmin(1)
    idx = idx.reshape(S*k, S*k)
    opq = a > 128
    lum = pal.mean(1)/255
    w = 1 + dark*(1 - lum)**2              # dark (line) colours win ties
    blocks_i = idx.reshape(S, k, S, k).transpose(0, 2, 1, 3).reshape(S, S, k*k)
    blocks_o = opq.reshape(S, k, S, k).transpose(0, 2, 1, 3).reshape(S, S, k*k)
    out = np.zeros((S, S, 4), np.uint8)
    n = len(pal)
    cnt = np.zeros((S, S, n))
    for j in range(k*k):
        ii = blocks_i[..., j]; oo = blocks_o[..., j]
        np.add.at(cnt, (np.arange(S)[:, None].repeat(S, 1), np.arange(S)[None, :].repeat(S, 0), ii), oo*1.0)
    cnt *= w[None, None, :]
    best = cnt.argmax(2)
    cov = blocks_o.mean(2)
    m = cov >= cover
    out[m, :3] = pal[best[m]]
    out[m, 3] = 255
    return out

def cleanup(img, passes=1):
    """replace lone pixels whose four neighbours share one (similar) colour"""
    o = img.copy().astype(int)
    for _ in range(passes):
        up = np.roll(o, 1, 0); dn = np.roll(o, -1, 0); lf = np.roll(o, 1, 1); rt = np.roll(o, -1, 1)
        same = (up == dn).all(2) & (up == lf).all(2) & (up == rt).all(2)
        diff = ~(up == o).all(2)
        close = np.abs(up[..., :3] - o[..., :3]).sum(2) < 120
        sel = same & diff & close & (o[..., 3] > 0) & (up[..., 3] > 0)
        sel[0, :] = sel[-1, :] = sel[:, 0] = sel[:, -1] = False
        o[sel] = up[sel]
    return o.astype(np.uint8)

def outline(img, col=(16, 10, 20)):
    m = img[..., 3] > 0
    o = np.zeros_like(m)
    o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    o &= ~m
    r = img.copy(); r[o, :3] = col; r[o, 3] = 255
    return r
