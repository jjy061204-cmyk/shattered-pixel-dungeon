import sys; sys.path.insert(0, '.')
from build import *
import fx, hood
import numpy as np
from load import load, prep
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'

def undine():
    im = prep('out4/undine_71_clean.png', mag=1.25, rk=1.8)
    b = mk(im, 64, 57); return anim.row(b, spec_for('water', b))
def salamander():
    im = load('out4/salamander_26_clean.png')
    b = mk(im, 64, 46, maxw=62)
    def flames(img, mode, k):
        x0, y0, x1, y1 = fx.bbox(img)
        pts = []
        for i, fr_ in enumerate((0.55, 0.68)):
            x = int(x0 + (x1 - x0)*fr_)
            col = np.where(img[:, x, 3] > 0)[0]
            if len(col): pts.append((x, col.min() + 2, 5.0 - i, 1.5, -0.5))
        # tail tip (left end)
        col = np.where(img[:, x0 + 2, 3] > 0)[0]
        if len(col): pts.append((x0 + 2, col.min() + 1, 4.0, 1.3, -0.8))
        return pts
    def mouth(img):
        x, y = fx.front(img, 0.3)
        return (min(x - 1, 64 - 20), y)
    return anim.row(b, spec_for('fire', b, extra=dict(mouth=mouth, flames=flames)))
def gnome():
    im = prep('out4/gnome_26_cut.png', mag=1.1, rk=1.6)
    b = mk(im, 64, 57); return anim.row(b, spec_for('earth', b))
def sylph():
    im = prep('out4/sylph_14_cut.png', mag=1.25, rk=1.8)
    b = mk(im, 64, 56); return anim.row(b, spec_for('wind', b))

KINGS = {}
def amber(im, amt=0.42, col=(170, 105, 40)):
    im = im.copy(); rgb = im[..., :3].astype(float); lum = rgb.mean(2, keepdims=True)/255
    w = np.clip((lum - 0.05)/0.3, 0, 1)*amt
    tgt = np.array(col, float)*np.clip(lum*2.4, 0, 1.3)
    im[..., :3] = np.clip(rgb*(1 - w) + tgt*w, 0, 255).astype(np.uint8)
    return im
import kinganim
def king_spec(element):
    if element == 'fire':
        amb = lambda img, m, k, tf: fx.motes(img, k/6, ['#ffc040', '#ff7020', '#ffe080'], seed=7, n=4)
        atk = lambda img, k, tf: fx.fire_breath(img, k, fx.anchor(img, 0.36))
        die = lambda b, p, o, k: fx.die_embers(b, p, o, k)
    elif element == 'water':
        amb = lambda img, m, k, tf: fx.bubbles(img, k/6, seed=4, n=4)
        atk = lambda img, k, tf: fx.water_attack(img, k, fx.anchor(img, 0.36))
        die = lambda b, p, o, k: fx.die_melt(b, p, o, k)
    elif element == 'wind':
        amb = lambda img, m, k, tf: fx.leaves(img, k/6, seed=6, n=3)
        atk = lambda img, k, tf: fx.wind_slash(img, k, fx.anchor(img, 0.36))
        die = lambda b, p, o, k: fx.die_scatter(b, p, o, k)
    else:
        amb = lambda img, m, k, tf: fx.motes(img, k/6, ['#e0b060', '#a07040'], seed=5, n=3)
        atk = lambda img, k, tf: fx.rock_burst(img, k, fx.anchor(img, 0.92, push=10))
        die = lambda b, p, o, k: fx.die_crumble(b, p, o, k)
    return dict(ambient=amb, attack=atk, die=die)

def king(src, element, mark, cx, cy, r, tint=None, seed=0):
    im = load(src)
    if tint: im = tint(im)
    im = hood.paint(im, element, 'none', cx=cx, cy=cy, r=r)
    b = mk(im, 64, 56, foot=2)
    sp = king_spec(element)
    d0 = sp['die']
    def die(bb, pal, ol, k):
        img = d0(bb, pal, ol, k)
        if k == 0:
            x, y = b.map_point(cx, cy)
            img = hood.draw_mark(img, x, y, element, mark)
        return img
    sp['die'] = die
    return kinganim.row(b, sp, element, (cx, cy), mark, seed)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'gs'):
        gs = [undine(), salamander(), gnome(), sylph()]
        sheet(gs, 64, A + 'greater_spirits.png')
        preview([f for r in gs for f in r[0:24:2]], 64, 'final_gs.png', scale=3, cols=12)
    if which in ('all', 'ks'):
        ks = [king('out4/king_fire_2_cut.png', 'fire', 'orb', 222, 128, 22, seed=1),
              king('out4/king_water_26_cut.png', 'water', 'orb', 232, 115, 22, seed=2),
              king('out4/king_wind_26_cut.png', 'wind', 'rune', 228, 112, 22, seed=3),
              king('out4/king_earth_48_cut.png', 'earth', 'rune', 222, 76, 24, tint=amber, seed=4)]
        sheet(ks, 64, A + 'spirit_kings.png')
        preview([f for r in ks for f in r[0:12]], 64, 'final_ks.png', scale=3, cols=12)
        preview([f for r in ks for f in r[12:24]], 64, 'final_ks2.png', scale=3, cols=12)
        import pickle; pickle.dump(ks, open('ks.pkl', 'wb'))
    print('ok')
