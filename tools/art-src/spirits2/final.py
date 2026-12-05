import sys; sys.path.insert(0, '.')
from build import *
import fx
import numpy as np
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
SAL = 'out3/salamander_19_cut.png'
EARTH = 'out3/king_earth_23_clean.png'

def undine():
    im = prep('out2/undine_31_cut.png', mag=1.5, rk=1.9); im[440:, :215, 3] = 0
    b = mk(im, 64, 58); return anim.row(b, spec_for('water', b))
def salamander():
    im = load(SAL)
    b = mk(im, 64, 40, maxw=62)
    def flames(img, mode, k):
        x0, y0, x1, y1 = fx.bbox(img)
        pts = []
        for i, fr_ in enumerate((0.12, 0.3, 0.5)):
            x = int(x0 + (x1 - x0)*fr_)
            col = np.where(img[:, x, 3] > 0)[0]
            if len(col): pts.append((x, col.min() + 2, 4.5 - i*0.8, 1.4, -0.6))
        return pts
    def mouth(img):
        x, y = fx.front(img, 0.42)
        return (min(x - 1, 64 - 20), y)
    return anim.row(b, spec_for('fire', b, extra=dict(mouth=mouth, flames=flames)))
def gnome():
    im = prep('out2/gnome_29_cut.png', mag=1.2, rk=1.4)
    b = mk(im, 64, 46); return anim.row(b, spec_for('earth', b))
def sylph():
    im = prep('out2/sylph_5_cut.png', mag=1.5, rk=1.9)
    b = mk(im, 64, 54); return anim.row(b, spec_for('wind', b))
def king(f, kind, mag, h):
    im = prep(f, mag=mag, rk=1.7)
    b = mk(im, 80, h); return anim.row(b, spec_for(kind, b))

if __name__ == '__main__':
    gs = [undine(), salamander(), gnome(), sylph()]
    sheet(gs, 64, A + 'greater_spirits.png')
    ks = [king('out2/king_fire_29_cut.png', 'fire', 1.3, 74), king('out2/king_water_47_cut.png', 'water', 1.25, 74),
          king('out2/king_wind_5_cut.png', 'wind', 1.25, 72), king(EARTH, 'earth', 1.2, 72)]
    sheet(ks, 80, A + 'spirit_kings.png')
    preview([f for r in gs for f in r[0:24:2]], 64, 'final_gs.png', scale=3, cols=12)
    preview([f for r in ks for f in r[0:24:2]], 80, 'final_ks.png', scale=2, cols=12)
    print('ok')
