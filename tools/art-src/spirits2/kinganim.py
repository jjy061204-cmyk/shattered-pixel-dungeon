"""Spirit kings: slow hover, humming glow pulse, twinkles, trailing robe hem. Small, imposing motion."""
import math
import numpy as np
from scipy import ndimage
import anim, fx, hood
from crisp import make_palette

N = 6

def emissive(img):
    rgb = img[..., :3].astype(int)
    mx = rgb.max(2); mn = rgb.min(2)
    sat = (mx - mn)/np.maximum(mx, 1)
    return (img[..., 3] > 0) & (mx >= 140) & (sat >= 0.38)

def pulse(img, k, element, seed=0, strength=1.0):
    E = hood.ELEM[element]
    p = 0.5 + 0.5*math.sin(2*math.pi*k/N - math.pi/2)      # 0 -> 1 -> 0 over the loop
    o = img.copy().astype(float)
    em = emissive(img)
    # glowing parts swell and dim
    gain = 0.82 + 0.36*p*strength
    o[em, :3] = np.clip(o[em, :3]*gain + np.array(E['hi'])*0.18*p*strength, 0, 255)
    # light bleeding onto the dark robe around them
    ring = ndimage.binary_dilation(em, iterations=1) & ~em & (img[..., 3] > 0)
    a = (0.10 + 0.22*p)*strength
    o[ring, :3] = o[ring, :3]*(1 - a) + np.array(E['mid'])*a
    # faint aura just outside the silhouette, near the glowing parts
    sil = img[..., 3] > 0
    near = ndimage.binary_dilation(em, iterations=3)
    aura = ndimage.binary_dilation(sil, iterations=1) & ~sil & near
    o[aura, :3] = E['glow']; o[aura, 3] = int(40 + 70*p*strength)
    # twinkles on the glowing parts
    ys, xs = np.where(em)
    if len(ys):
        rng = np.random.default_rng(seed*31 + k)
        for i in rng.choice(len(ys), size=min(2, len(ys)), replace=False):
            y, x = ys[i], xs[i]
            o[y, x, :3] = E['core']; o[y, x, 3] = 255
            if p > 0.5:
                for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy_, x + dx_
                    if 0 <= yy < o.shape[0] and 0 <= xx < o.shape[1] and o[yy, xx, 3] > 0:
                        o[yy, xx, :3] = o[yy, xx, :3]*0.4 + np.array(E['hi'])*0.6
    return o.astype(np.uint8)

def row(base, spec, element, mark_xy, mark, seed=0):
    pal = make_palette(base.canvas(), 32)
    ol = (18, 12, 22)
    cx, cy = mark_xy
    def body_mark(tf, k, strength=1.0):
        img = anim.body(base, pal, ol, **tf)
        x, y = base.map_point(cx, cy, **tf)
        img = hood.draw_mark(img, x, y, element, mark)
        return pulse(img, k, element, seed, strength)
    frames = []
    HOVER = [0, -0.25, -1, -1.25, -1, -0.25]          # slow hover, about one pixel
    # idle: hover + humming glow + hem barely swaying
    for k in range(N):
        tf = dict(dy=round(HOVER[k]), hem=0.6*math.sin(2*math.pi*k/N), hem_phase=2*math.pi*k/N)
        frames.append(spec['ambient'](body_mark(tf, k), 'idle', k, tf))
    # move: glide, tiny lean, robe hem trailing behind and rippling
    for k in range(N):
        tf = dict(dy=round(HOVER[k]) - 1, shear=-0.6/60, hem=2.2 + 0.4*math.sin(2*math.pi*k/N), hem_phase=2*math.pi*k/N)
        frames.append(spec['ambient'](body_mark(tf, k), 'run', k, tf))
    # attack: restrained raise and thrust, the glow flares
    ATK = [(-0.6, -0.3, 0.0), (-1.0, -0.5, 0.0), (1.6, 0.8, 0.0), (1.8, 0.9, 0.0), (1.0, 0.5, 0.0), (0.3, 0.1, 0.0)]
    for k in range(N):
        top, dx, _ = ATK[k]
        tf = dict(dx=dx, shear=-top/60, dy=-1, hem=-0.8*top)
        img = body_mark(tf, [3, 4, 3, 3, 2, 1][k] % N, strength=1.25)
        frames.append(spec['attack'](img, k, tf))
    for k in range(N):
        frames.append(spec['die'](base, pal, ol, k))
    return frames
