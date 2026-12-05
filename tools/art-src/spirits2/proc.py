"""AI illustration -> HD-hero-style sprite frames (64px or 80px), animated by transforms."""
import math
SAT = 1.18
CON = 1.08
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

def cutout(path, thr=0.13, light=0.80, keep_min=60):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(float)/255
    mx = a.max(2); mn = a.min(2)
    sat = (mx - mn)/np.maximum(mx, 1e-6)
    bgl = (mx > light) & (sat < thr)
    lab, nl = ndimage.label(bgl)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=1)
    lab, nl = ndimage.label(fg)
    if nl:
        sizes = ndimage.sum(fg, lab, range(1, nl+1))
        big = max(sizes)
        keep = [i+1 for i, s in enumerate(sizes) if s >= max(keep_min, big*0.004)]
        fg = np.isin(lab, keep)
    fg = ndimage.binary_fill_holes(fg) | (fg)
    rgba = np.dstack([np.asarray(im), (fg*255).astype(np.uint8)])
    return rgba

def crop(rgba, pad=2):
    ys, xs = np.where(rgba[..., 3] > 0)
    return rgba[max(0, ys.min()-pad):ys.max()+pad+1, max(0, xs.min()-pad):xs.max()+pad+1]

def erase_box(rgba, x0, y0, x1, y1):
    r = rgba.copy(); r[y0:y1, x0:x1, 3] = 0; return r

class Base:
    """holds the cut-out illustration scaled so that the figure is `h` pixels tall at frame size `S`, kept at `k`x supersampling"""
    def __init__(self, rgba, S, h, k=4, cx=None, foot=2, maxw=None):
        self.S, self.k = S, k
        ys_, xs_ = np.where(rgba[..., 3] > 0)
        self.cx0, self.cy0 = max(0, xs_.min() - 2), max(0, ys_.min() - 2)
        c = crop(rgba)
        H, W = c.shape[:2]
        sc = h*k/H
        if maxw and W*sc > maxw*k: sc = maxw*k/W
        im = Image.fromarray(c, 'RGBA')
        rgb_ = im.convert('RGB').filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
        from PIL import ImageEnhance
        rgb_ = ImageEnhance.Color(rgb_).enhance(SAT)
        rgb_ = ImageEnhance.Contrast(rgb_).enhance(CON)
        im = Image.merge('RGBA', (*rgb_.split(), im.split()[3]))
        # premultiplied resize
        arr = np.asarray(im).astype(float)
        pm = arr.copy(); pm[..., :3] *= arr[..., 3:4]/255
        nw, nh = max(1, round(W*sc)), max(1, round(H*sc))
        self.sc = nw/W
        pr = np.dstack([np.asarray(Image.fromarray(pm[..., i].astype(np.float32), 'F').resize((nw, nh), Image.LANCZOS)) for i in range(4)])
        pr = np.clip(pr, 0, 255)
        rgb = pr[..., :3]/np.maximum(pr[..., 3:4], 1e-3)*255
        self.hi = np.dstack([np.clip(rgb, 0, 255), pr[..., 3]]).astype(np.float32)   # float RGBA, straight alpha
        self.w, self.h = nw, nh
        # placement in the supersampled frame: bottom-centred
        self.ox = ((cx if cx is not None else S/2)*k) - nw/2
        self.oy = (S - foot)*k - nh
        self.pal = None

    def map_point(self, x, y, dx=0, dy=0, sx=1.0, sy=1.0, shear=0.0, rot=0.0, alpha=1.0, pivot=None, **_):
        """source-image point -> frame pixel position under the same transform as canvas()"""
        k = self.k
        u, v = (x - self.cx0)*self.sc, (y - self.cy0)*self.sc
        px, py = pivot if pivot else (self.w/2, self.h)
        Y = (v - py)*sy
        X = (u - px)*sx + shear*Y
        return (X + self.ox + px + dx*k)/k, (Y + self.oy + py + dy*k)/k

    def canvas(self, dx=0, dy=0, sx=1.0, sy=1.0, shear=0.0, rot=0.0, alpha=1.0, pivot=None, hem=0.0, hem_phase=0.0, hem_from=0.55):
        """render the supersampled figure with an affine transform; pivot defaults to the feet (bottom-centre)"""
        S, k = self.S, self.k
        out = np.zeros((S*k, S*k, 4), np.float32)
        px, py = pivot if pivot else (self.w/2, self.h)
        # inverse mapping
        Y, X = np.mgrid[0:S*k, 0:S*k].astype(np.float32)
        X = X + 0.5 - (self.ox + px + dx*k); Y = Y + 0.5 - (self.oy + py + dy*k)
        if rot:
            a = -math.radians(rot); X, Y = X*math.cos(a) - Y*math.sin(a), X*math.sin(a) + Y*math.cos(a)
        Xs = (X - shear*Y)/sx + px
        Ys = Y/sy + py
        if hem:
            # robe hem trails / sways: lower part of the figure shifted sideways, rippling
            f = np.clip((Ys - self.h*hem_from)/(self.h*(1 - hem_from)), 0, 1)
            Xs = Xs + hem*k*f**1.6*(1 + 0.35*np.sin(hem_phase + f*6.0))
        coords = np.stack([Ys - 0.5, Xs - 0.5])
        pm = self.hi.copy(); pm[..., :3] *= pm[..., 3:4]/255
        ch = [ndimage.map_coordinates(pm[..., i], coords, order=1, mode='constant', cval=0) for i in range(4)]
        out = np.dstack(ch)
        out[..., 3] *= alpha
        return out    # premultiplied, supersampled

    def down(self, pm, dark=2.5):
        """downsample a premultiplied supersampled canvas to S x S straight RGBA; dark line-art pixels weigh more"""
        S, k = self.S, self.k
        a = pm[..., 3:4]
        rgb = np.where(a > 0, pm[..., :3]/np.maximum(a, 1e-3)*255, 0)
        lum = rgb.mean(2, keepdims=True)/255
        w = (1 + dark*(1 - lum)**3)*(a/255)
        num = (rgb*w).reshape(S, k, S, k, 3).sum((1, 3))
        den = w.reshape(S, k, S, k, 1).sum((1, 3))
        rgb = num/np.maximum(den, 1e-6)
        al = a.reshape(S, k, S, k, 1).mean((1, 3))
        out = np.dstack([np.clip(rgb, 0, 255), np.clip(al[..., 0], 0, 255)])
        return out

def finish(fr, pal=None, ncol=48, athr=110, outline=(18, 12, 22), soft=False):
    """quantize to a palette, binarize alpha, add a dark 1px outline (HD hero style)"""
    a = fr[..., 3]
    m = a >= athr
    rgb = fr[..., :3].astype(np.uint8)
    out = np.zeros((*a.shape, 4), np.uint8)
    if m.any():
        px = rgb[m]
        if pal is None:
            pim = Image.fromarray(px.reshape(1, -1, 3), 'RGB').quantize(colors=ncol, method=Image.Quantize.MEDIANCUT, kmeans=2)
            pal = np.array(pim.getpalette()[:ncol*3]).reshape(-1, 3)
        d = ((px[:, None, :].astype(int) - pal[None, :, :])**2).sum(2)
        out[m, :3] = pal[d.argmin(1)]
        out[m, 3] = 255
    # outline
    o = np.zeros_like(m)
    o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    o &= ~m
    out[o, :3] = outline; out[o, 3] = 255
    return out, pal

def over(base, top):
    b = base.astype(float)/255; t = top.astype(float)/255
    a = t[..., 3:4] + b[..., 3:4]*(1 - t[..., 3:4])
    rgb = np.where(a > 0, (t[..., :3]*t[..., 3:4] + b[..., :3]*b[..., 3:4]*(1 - t[..., 3:4]))/np.maximum(a, 1e-6), 0)
    return (np.concatenate([rgb, a], -1)*255 + 0.5).astype(np.uint8)

def sheet(rows, S, path):
    out = np.zeros((S*len(rows), S*24, 4), np.uint8)
    for r, fr in enumerate(rows):
        for i, f in enumerate(fr): out[r*S:(r+1)*S, i*S:(i+1)*S] = f
    Image.fromarray(out, 'RGBA').save(path)

def preview(frames, S, path, scale=3, cols=12, bg=(40, 44, 52)):
    rows = (len(frames)+cols-1)//cols
    pv = Image.new('RGBA', (cols*S*scale, rows*S*scale), bg+(255,))
    for i, f in enumerate(frames):
        pv.alpha_composite(Image.fromarray(f, 'RGBA').resize((S*scale, S*scale), Image.NEAREST), ((i % cols)*S*scale, (i//cols)*S*scale))
    pv.save(path)
