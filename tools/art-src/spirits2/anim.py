"""Build the 24-frame row (idle 0-5, run 6-11, attack 12-17, die 18-23) from a Base figure."""
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/work/spirits')
from pix import Canvas, Mat, flame
from proc import Base, finish, over

from crisp import make_palette, mode_down, cleanup, outline as add_outline

def body(base, pal, outline, **tf):
    pm = base.canvas(**tf)
    out = mode_down(pm, base.S, base.k, pal)
    return add_outline(cleanup(out), outline)

def tint(img, col, amt):
    o = img.copy()
    m = o[..., 3] > 0
    o[m, :3] = np.clip(o[m, :3]*(1 - amt) + np.array(col)*amt, 0, 255)
    return o

def row(base, spec):
    S = base.S
    pal = make_palette(base.canvas(), spec.get('ncol', 32))
    ol = spec.get('outline', (18, 12, 22))
    fl = spec.get('float', 0.0)          # float amplitude (px)
    lean_run = spec.get('lean', 2.0)     # px lean at the top while moving
    H = base.h/base.k                    # figure height in frame px
    frames = []
    def shear_for(px_top):               # shear that moves the top by px_top (to the right)
        return -px_top/max(1, H)
    # idle
    for k in range(6):
        t = k/6; tw = 2*math.pi*t
        tf = dict(dy=-fl*math.sin(tw), sy=1 + 0.012*math.sin(tw), sx=1 - 0.006*math.sin(tw))
        img = body(base, pal, ol, **tf)
        frames.append(spec['fx'](img, 'idle', k, tf) if 'fx' in spec else img)
    # run
    for k in range(6):
        t = k/6; tw = 2*math.pi*t
        if fl > 0:
            dy = -fl*0.6 - fl*0.5*math.sin(2*tw)
        else:
            dy = -abs(math.sin(tw))*spec.get('hop', 2.0)
        tf = dict(dy=dy, shear=shear_for(lean_run), sy=1 + 0.02*math.cos(2*tw))
        img = body(base, pal, ol, **tf)
        frames.append(spec['fx'](img, 'run', k, tf) if 'fx' in spec else img)
    # attack: anticipation -> strike -> recover
    ATK = spec.get('atk', [(-1.0, -0.5, 1.03), (-2.0, -1.0, 1.04), (3.0, 1.5, 0.96), (3.5, 1.8, 0.96), (2.0, 1.0, 0.99), (0.6, 0.3, 1.0)])
    for k in range(6):
        top, dx, sy = ATK[k]
        tf = dict(dx=dx, shear=shear_for(top), sy=sy, sx=2 - sy, dy=-fl*0.5)
        img = body(base, pal, ol, **tf)
        frames.append(spec['fx'](img, 'attack', k, tf) if 'fx' in spec else img)
    # die
    for k in range(6):
        frames.append(spec['die'](base, pal, ol, k))
    return frames
