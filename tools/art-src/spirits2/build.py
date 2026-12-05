import sys; sys.path.insert(0, '.')
import numpy as np
from load import prep, load
from proc import Base, finish, preview, sheet
import anim, fx

def mk(img, S, h, maxw=None, cx=None, foot=2):
    return Base(img, S, h, maxw=maxw or S - 2, cx=cx, foot=foot)

def spec_for(kind, base, extra=None):
    S = base.S
    big = S/64
    if kind == 'water':
        def f(img, mode, k, tf):
            img = fx.bubbles(img, k/6, seed=4)
            if mode == 'attack':
                img = fx.water_attack(img, k, fx.anchor(img, 0.42))
            return img
        return dict(float=1.2*big, fx=f, die=lambda b, p, o, k: fx.die_melt(b, p, o, k))
    if kind == 'earth':
        def f(img, mode, k, tf):
            img = fx.motes(img, k/6, ['#c8a070', '#8a6a48'], seed=5, n=3)
            if mode == 'attack':
                x, y = fx.anchor(img, 0.92, push=10)
                img = fx.rock_burst(img, k, (x, y))
            return img
        return dict(float=0, hop=1.5*big, lean=1.5*big, fx=f, die=lambda b, p, o, k: fx.die_crumble(b, p, o, k),
                    atk=[(-1.5, -0.5, 1.04), (-3.0, -1.0, 1.06), (4.0, 1.5, 0.94), (4.0, 1.5, 0.94), (2.0, 0.8, 0.98), (0.6, 0.2, 1.0)])
    if kind == 'wind':
        def f(img, mode, k, tf):
            img = fx.leaves(img, k/6, seed=6)
            if mode == 'attack':
                img = fx.wind_slash(img, k, fx.anchor(img, 0.45), big=big)
            return img
        return dict(float=1.6*big, fx=f, die=lambda b, p, o, k: fx.die_scatter(b, p, o, k))
    if kind == 'fire':
        def f(img, mode, k, tf):
            img = fx.motes(img, k/6, ['#ffc040', '#ff7020', '#ffe080'], seed=7, n=5)
            if extra and 'flames' in extra:
                img = fx.flames_at(img, extra['flames'](img, mode, k), k/6, seed=3)
            if mode == 'attack':
                img = fx.fire_breath(img, k, extra['mouth'](img) if extra and 'mouth' in extra else fx.anchor(img, 0.35))
            return img
        return dict(float=0, hop=1.5*big, fx=f, die=lambda b, p, o, k: fx.die_embers(b, p, o, k))
