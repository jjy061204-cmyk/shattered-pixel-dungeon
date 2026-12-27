# 햄버거·치킨 가게 음식 (food_eng.py)
from food_eng import *
BUN = '#e0964a'; BUN2 = '#f0bc78'; PATTY = '#7c4226'; LET = '#6cb83c'; TOM = '#e04432'; CHE = '#fcb82c'; WHITE = '#fbf3e2'; FRY = '#d2842e'
def topbun(c, y=0, seeds=True, col=BUN, h=11.5):
    c.P([(2, 12.5+y, 's'), (2.4, 8.6+y), (6.4, 3.4+y), (16, 12.6-h+y), (25.6, 3.4+y), (29.6, 8.6+y), (30, 12.5+y, 's')], col, R=7, lb=.02)
    c.FL([(4, 12+y), (16, 12.7+y), (28, 12+y)], BUN2, .55, .62, clip=True)
    if seeds:
        for i, (x, sy) in enumerate(((8, 6.4), (12, 3.6), (17, 5.4), (21.6, 3.8), (24.4, 7.4), (13.4, 8.4), (19.4, 8.8))):
            c.grid(x, sy+y, ['WW', 'dd'] if i % 2 else ['Ww', '.d'], W='#fff6d4', w='#f8dca0', d='#b8662c')
def botbun(c, y0, y1, col=BUN):
    c.P([(2.4, y0, 's'), (29.6, y0, 's'), (29.6, y1-3), (27, y1), (5, y1), (2.4, y1-3)], col, R=3.4, lb=-.02)
    c.FL([(3.4, y0+.7), (28.6, y0+.7)], '#fbe0ac', .6, .6, clip=True)
def patty(c, y0, y1, col=PATTY, x0=2, x1=30):
    c.P([(x0+1.4, y0), (x1-1.4, y0), (x1, (y0+y1)/2), (x1-1.4, y1), (x0+1.4, y1), (x0, (y0+y1)/2)], col, R=2.2, pat=noise(.17, 1.0, 3), lb=.03)
def lettuce(c, y, col=LET, d=2.6, seed=0, x0=1, x1=31):
    n = 7; w = (x1-x0)/n; P = [(x0, y, 's'), (x1, y, 's')]
    for i in range(n, 0, -1):
        x = x0+w*i; P += [(x, y+1.6), (x-w*.5, y+d+rnd(i+seed)*1.4), (x-w*.92, y+1.2)]
    c.P(P, col, R=1.6, pat=noise(.10, 1.3, seed+2), lb=.08)
    for i in range(n): c.line([(x0+w*(i+.5), y+.4), (x0+w*(i+.5), y+d-.4)], .25, .16)
def cheese(c, y, drips=((7, 4.2), (17, 5.2), (25, 3.8)), col=CHE):
    c.Q([(2.4, y), (29.6, y), (29.6, y+1.4), (2.4, y+1.4)], col, R=1.2, lb=.1)
    for x, d in drips: c.Q([(x-3.4, y+.6), (x+3.4, y+.6), (x+.2, y+d)], col, R=1.4, lb=.06, shadow=.18)
def tomato(c, y, xs=((9, 6.4), (22, 6.4))):
    for x, r in xs: c.P([(x-r, y, 's'), (x+r, y, 's'), (x+r-.6, y+2), (x-r+.6, y+2)], TOM, R=1.1, lb=.06)
def hamburger(c):
    botbun(c, 22, 28.6); patty(c, 17.6, 22.6); cheese(c, 16.6, ((8, 5.4), (20, 6), (27, 3.4))); tomato(c, 14.6); lettuce(c, 12.2); topbun(c)
def doubleburger(c):
    botbun(c, 26, 31.4); patty(c, 22, 26.4); cheese(c, 21, ((6, 4.2), (15, 5), (25, 4.6))); patty(c, 17, 21.2, '#85482a'); cheese(c, 16, ((10, 5), (21, 4.4), (28, 3))); tomato(c, 14.2, ((16, 9),)); lettuce(c, 12, seed=4); topbun(c, 0)
def shrimpburger(c):
    botbun(c, 22, 28.6)
    c.P([(2, 17.4), (30, 17.4), (31, 20), (29.4, 22.8), (2.6, 22.8), (1, 20)], '#e8a03c', R=2.4, pat=noise(.2, .9, 7), lb=.04)
    for x, y in ((6, 20), (14.4, 21), (22, 19.6), (27, 21)): c.O(x, y, 1.5, 1.0, '#ff9c7c', R=1, shadow=.1)
    c.P([(3, 15.4), (29, 15.4), (28, 18.2), (25, 17.2), (22.6, 20), (20, 17.4), (14, 17.2), (11.4, 20.6), (9, 17.6), (5, 18.4)], WHITE, R=1.6, lb=.1)
    lettuce(c, 12.4, '#8ccc50', 3.0, 9); topbun(c)
def chickenburger(c):
    botbun(c, 23.4, 29.4); lettuce(c, 21.4, '#7cc44c', 2.6, 5)
    c.P([(.6, 17.6), (3, 14.6), (8, 14), (13, 14.8), (19, 13.8), (26, 14.4), (30.4, 16), (31.6, 19.4), (29, 22.6), (22, 22.2), (16, 23.6), (9, 22.4), (3, 23), (.8, 20.6)], FRY, R=3.2, pat=noise(.24, 1.1, 5), lb=.05)
    crust(c, ((5, 17), (10, 20), (15, 17.4), (20, 20.4), (25, 17.6), (28.4, 20)))
    c.P([(4, 12.6), (28, 12.6), (27, 15.2), (23.4, 14.8), (21, 17.2), (18.4, 14.8), (12, 14.6), (9.6, 16.6), (7.4, 14.8)], WHITE, R=1.4, lb=.1); topbun(c)
def crust(c, pts, hi='#f8cc78', lo='#8c4a18'):
    for i, (x, y) in enumerate(pts): c.grid(x, y, ('hh.', '.hd') if i % 3 == 0 else ('.h', 'hd', 'd.') if i % 3 == 1 else ('hhd', 'd..'), h=hi, d=lo)
def drum(c, x, y, ang, s=1.0, col=FRY, tex=.12, seed=1, bone=True, lb=.02, hi='#ffd98c', lo='#8c4a18', cr=True):
    """닭다리: (x,y)는 살 가운데, ang은 뼈가 향하는 쪽(도, 0 = 위)"""
    with c.at(x, y, ang, sx=s, sy=s):
        if bone:
            c.LM([(0, -5, 1.15), (0, -9.4, 1.05)], '#f4e6cc', R=1.2); c.O(-1.2, -10.2, 1.5, 1.4, '#fbf2de', R=1.2); c.O(1.2, -10.2, 1.5, 1.4, '#fbf2de', R=1.2, line=False)
        c.P([(-1.7, -6.4), (1.7, -6.4), (3.4, -2.4), (5.4, 1.6), (4.4, 5.4), (0, 7), (-4.4, 5.4), (-5.4, 1.6), (-3.4, -2.4)], col, R=4.6, pat=noise(tex, 1.7, seed), lb=lb, shadow=.34)
        if cr:
            for bx, by in ((-2.2, -.6), (1.6, 1.4), (-1.4, 3.8)): c.O(bx, by, 1.5, 1.1, col, R=1.1, lb=.12, shadow=.26, line=False)
def chunk(c, x, y, r, col=FRY, seed=1, lb=.02, tex=.12, cr=True, hi=None, lo=None, sq=.86):
    P = [(x+math.cos(a)*r*(.9+.24*rnd(seed*7+i)), y+math.sin(a)*r*sq*(.88+.22*rnd(seed*11+i))) for i, a in enumerate(np.linspace(0, 2*math.pi, 9, endpoint=False))]
    c.P(P, col, R=r*.95, pat=noise(tex, 1.7, seed), lb=lb, shadow=.36)
    if cr:
        for i in range(3): c.O(x-r*.5+r*.55*i+rnd(seed+i)-.5, y-r*.35+r*.5*rnd(seed*3+i), 1.3, .95, col, R=1, lb=.13, shadow=.28, line=False)
def bucket(c, y0=16, y1=31, x0=3.6, x1=28.4, k=3.2, a='#f8f2e6', b='#d6303a', n=7, logo=True):
    c.Q([(x0, y0), (x1, y0), (x1-k, y1), (x0+k, y1)], a, R=6, lb=.02)
    for i in range(n):
        if i % 2 == 0: continue
        f = lambda t, top: (x0+(x1-x0)*t) if top else (x0+k+(x1-x0-2*k)*t)
        c.Q([(f(i/n, 1), y0), (f((i+1)/n, 1), y0), (f((i+1)/n, 0), y1), (f(i/n, 0), y1)], b, R=6, lb=.02, line=False, shadow=0, clip=False)
    c.P([(x0-1, y0-1, 's'), (x1+1, y0-1, 's'), (x1+1, y0+1.4, 's'), (x0-1, y0+1.4, 's')], a, smooth=False, R=1.4, lb=.06)
def box(c, y0, y1, x0=1.4, x1=30.6, k=2.6, col='#f6eede', band=None):
    c.Q([(x0, y0), (x1, y0), (x1-k, y1), (x0+k, y1)], col, R=4, lb=.02); c.Q([(x0, y0), (x1, y0), (x1-.4, y0+1.6), (x0+.4, y0+1.6)], col, R=1, lb=.14, line=False, shadow=0)
    if band: c.Q([(x0+k*.36, y0+(y1-y0)*.4), (x1-k*.36, y0+(y1-y0)*.4), (x1-k*.68, y0+(y1-y0)*.74), (x0+k*.68, y0+(y1-y0)*.74)], band, R=2, line=False, shadow=0, lb=.02)
def heap(c, col=FRY, dy=0, seed=0, big=True, **k):
    """치킨 더미: 뒤 조각 → 다리 둘(비스듬히) → 앞 조각"""
    chunk(c, 13, 6.4+dy, 4.4, col, seed+3, **k); chunk(c, 5.6, 13+dy, 4.2, col, seed+8, **k); chunk(c, 27, 14+dy, 4, col, seed+5, **k)
    drum(c, 8.6, 10+dy, -58, .86, col, seed=seed+2, cr=k.get('cr', True), tex=k.get('tex', .12)); drum(c, 21.4, 9.4+dy, 40, 1.02, col, seed=seed+7, cr=k.get('cr', True), tex=k.get('tex', .12))
    chunk(c, 14, 12.6+dy, 4.8, col, seed+4, **k); chunk(c, 9, 16.2+dy, 4.4, col, seed+6, **k); chunk(c, 22.4, 16.4+dy, 4.8, col, seed+9, **k); chunk(c, 15.8, 17.4+dy, 4.2, col, seed+1, **k)
def friedchicken(c): heap(c); bucket(c, 18)
SPICY = '#d03418'
def glaze(c, pts, col='#ffb488'):
    for x, y in pts: c.grid(x, y, ['ab', 'a.'], a='#ffeccc', b=col)
def spicychicken(c):
    heap(c, SPICY, 3, 20, tex=.05, cr=False); glaze(c, ((11, 7), (4, 14), (12, 14), (20.6, 17), (7.4, 17.6), (19, 9), (25.6, 15)), '#ff9458')
    for i, (x, y) in enumerate(((15, 10), (8, 12), (17, 16), (24, 13), (10, 20), (14, 21), (24, 21), (5, 17), (20, 12), (27, 18))): c.grid(x, y, ['pq'] if i % 2 else ['p', 'q'], p='#fff0c0', q='#e0b070')
    box(c, 22.6, 30.6, band='#d6303a')
SOY = '#8a4418'
def soychicken(c):
    heap(c, SOY, 3, 40, tex=.05, cr=False); glaze(c, ((11, 7), (4, 14), (12, 14), (20.6, 17), (7.4, 17.6), (19, 9), (25.6, 15)), '#e09c54')
    for x, y in ((15, 10), (8, 12), (17, 16), (24, 13), (10, 20), (24, 21), (5, 17)): c.grid(x, y, ['s'], s='#fbecc0')
    for i, (x, y) in enumerate(((14, 8), (9, 15), (16, 19), (22, 14), (20, 21), (12, 18))): c.grid(x, y, ['gG'] if i % 2 else ['.g', 'G.'], g='#a4e068', G='#4c9834')
    box(c, 22.6, 30.6, col='#3c3440', band='#d8a848')
def dakgangjeong(c):
    k = dict(col='#d0541c', tex=.05, cr=False)
    for i, (x, y, r) in enumerate(((15.6, 4.8, 3.8), (9.6, 10.6, 4), (21.8, 10.4, 4), (15.8, 11, 4.2), (6.8, 17, 3.8), (25, 17, 3.8), (12.4, 17.2, 4.2), (19.6, 17, 4.2))): chunk(c, x, y, r, seed=i+1, lb=.02*(i % 3), **k)
    c.FL([(18, 6), (24.4, -.4)], '#f4d8a0', .55, .6, line=True)
    glaze(c, ((14, 3), (8, 9), (14, 9), (20.4, 8.8), (5.4, 15.6), (11, 15.4), (18, 15.4), (24, 15.6)), '#ffa858')
    for i, (x, y) in enumerate(((16, 6), (11, 12), (17, 13), (23, 12), (9, 18), (14, 19), (21, 19), (26, 18), (19, 7))): c.grid(x, y, ['s'] if i % 2 else ['sp'], s='#fff2c4', p='#e4b870')
    bucket(c, 20, 31.4, 5, 27, 3, n=5)
def scallionchicken(c):
    for i, (x, y, r) in enumerate(((6.6, 16.6, 5), (25.4, 16.6, 5), (11, 13, 5), (21, 13, 5), (16, 18, 5.4), (9.6, 19.4, 4), (23, 19.6, 4))): chunk(c, x, y, r, seed=i+2)
    for i in range(24):
        t = rnd(i*13+5); x = 5.6+21*t; y = 12.6-8*math.sin(t*math.pi)*(.35+.65*rnd(i*3+1)); a = (rnd(i*7)-.5)*4.4; d = 2.6+1.6*rnd(i*5)
        c.LM([(x-d, y+a*.6), (x, y-1.6*rnd(i+9)), (x+d, y-a*.6)], ['#d4f09c', '#8ccc50', '#f2f8d8', '#5ca83c'][i % 4], .55, R=.8, shadow=.3, lb=.04, line=False)
    for x, y in ((8, 17), (15, 16), (22, 17), (26, 15)): c.grid(x, y, ['mm', '.m'], m='#fcd44c')
    box(c, 22, 30.6, col='#f8f2e4', band='#58a044')
def garlicchicken(c):
    heap(c, '#c87c2c', 3, 60, tex=.08, cr=False)
    for i in range(30):
        x = 4+24*rnd(i*3+1); y = 7+14*rnd(i*5+2)
        if abs(x-16) > 5+(y-4)*.8: continue
        c.grid(x, y, (['gG'], ['Gg', '.g'], ['w', 'g'])[i % 3], g='#fdf2c8', G='#ecca80', w='#ffffff')
    for x, y in ((11, 13), (21, 17), (15, 9), (7, 17), (25, 15)): c.grid(x, y, ['p'], p='#58a83c')
    box(c, 22.6, 30.6, col='#f2e2bc', band='#8c5a30')
def cheesechicken(c):
    heap(c, '#eca838', 0, 80, tex=.08, cr=False)
    for i in range(34):
        x = 3+26*rnd(i*3+4); y = 3+15*rnd(i*7+1)
        if abs(x-16) > 5+(y-1): continue
        c.grid(x, y, ['yY'] if i % 3 else ['Y'], y='#ffe45c', Y='#fffac8')
    bucket(c, 18, a='#fff4c4', b='#f0ac20')
# ── 곁들임
RED = '#d62f36'; FRIES = '#f6c654'
def fries(c):
    for i, (x, t, a) in enumerate(((6.4, 7, -13), (10, 3, -8), (13.6, 5, -3), (17, 1.6, 1), (20.6, 4, 5), (24, 6.6, 10), (26.6, 10, 16), (8.4, 9, -10), (15.4, 8.6, 2), (22, 9, 8), (12, 10, -6), (18.8, 10.6, 4))):
        with c.at(x, t, a): c.Q([(-1.5, 0), (1.5, 0), (1.5, 20), (-1.5, 20)], [FRIES, '#f0b83c', '#fcd470'][i % 3], R=1.5, lb=.04, shadow=.3); c.Q([(-1.5, 0), (1.5, 0), (1.5, 1.3), (-1.5, 1.3)], '#fff0b8', R=1, line=False, shadow=0, lb=.05)
    c.P([(4.4, 14, 's'), (10, 17), (16, 18.2), (22, 17), (27.6, 14, 's'), (25.4, 31, 's'), (6.6, 31, 's')], RED, R=6, lb=.02)
    c.O(16, 24.4, 4.2, 4.2, '#ffd24a', R=3, line=False, shadow=.1); c.FL([(13.6, 25), (16, 26.8), (18.4, 25)], RED, .55, .5); c.dots([(14, 23), (17, 23)], '#b02028')
def onionrings(c):
    k = dict(pat=noise(.09, 1.6, 3), R=2.4, shadow=.4)
    for x, y, r, h in ((13, 25, 11.6, 6), (18, 18.6, 11, 5.8), (14, 12, 10.4, 5.6)): c.RING(x, y+1.4, r, h, 3.6, '#c47c28', 0, **k); c.RING(x, y, r, h, 3.4, '#eaa646', 0, **dict(k, shadow=.1))
    c.O(14, 12, 6.9, 2.2, '#5c3418', R=3, line=False, shadow=0, lb=-.05); c.line([(8.4, 13), (14, 14.2), (19.6, 13)], .5, .34)
    with c.at(22.6, 8.4, 24): c.RING(0, 0, 6.6, 7.4, 3, '#f0b254', 0, **k); c.RING(0, 0, 3.7, 4.5, .8, '#fff4d8', 0, R=.8, line=False, shadow=0)
    for x, y in ((5, 10), (10, 7), (22, 2), (27, 9), (9, 17), (26, 17), (5, 24), (12, 29), (20, 28)): c.grid(x, y, ['h'], h='#ffe4a0')
def nuggets(c):
    for i, (x, y, r) in enumerate(((8, 11, 5), (17, 8.4, 5), (13.4, 15, 5), (22, 15.6, 5), (6.4, 18, 4.4), (17.6, 19, 4.4))): chunk(c, x, y, r, '#dc9a40', i+31, sq=.78, cr=False, tex=.1)
    for x, y in ((5, 10), (15, 6), (12, 13), (21, 14), (17, 17)): c.grid(x, y, ['hh', '.h'] if x % 2 else ['h'], h='#fce0a0')
    c.Q([(1.6, 20), (24, 20), (22.4, 31), (3.2, 31)], RED, R=4); c.Q([(2.6, 23.6), (23.2, 23.6), (22.8, 27), (3, 27)], '#fbf3e2', R=2, line=False, shadow=0)
    c.Q([(20.6, 22.4), (31, 22.4), (29.8, 31), (21.8, 31)], '#fbf6ea', R=3); c.O(25.8, 22.6, 5, 2.3, '#fffaf0', R=1.6); c.O(25.8, 22.8, 3.8, 1.5, '#d8541c', R=1.4, shadow=.1); c.dots([(24, 22), (25, 22)], '#ffb070')
def cheesesticks(c):
    for i, (x, t, a) in enumerate(((8.4, 6, -14), (14, 2.4, -4), (24, 7, 15))):
        with c.at(x, t, a): c.P([(-2.5, 2), (0, 0), (2.5, 2), (2.7, 20, 's'), (-2.7, 20, 's')], '#e2a03e', R=2.4, pat=noise(.12, 1.4, i), shadow=.36); [c.grid(p, q, ['h'], h='#fce0a0') for p, q in ((-1, 3), (0, 7), (-1, 11))]
    with c.at(19, 6, 5):
        c.P([(-2.6, 0, 's'), (2.6, 0, 's'), (2.7, 18, 's'), (-2.7, 18, 's')], '#e6a644', R=2.4, pat=noise(.12, 1.4, 8), shadow=.36)
        c.P([(-2.3, 1.2), (-1.4, -3), (.4, -5.6), (1.6, -2.4), (2.4, 1.2)], '#fff2b8', R=1.6, lb=.08)
    c.P([(3.6, 16, 's'), (10, 18.2), (16, 18.8), (22, 18.2), (28.4, 16, 's'), (26, 31, 's'), (6, 31, 's')], RED, R=6); c.Q([(8.6, 22.6), (23.4, 22.6), (22.8, 26.6), (9.2, 26.6)], '#ffd24a', R=2, line=False, shadow=.1); c.line([(11, 24.6), (21, 24.6)], .4, -.3)
def applepie(c):
    with c.at(18, 12, 28):
        c.P([(-6.4, -11), (6.4, -11), (7.2, -9.6), (7.2, 12, 's'), (-7.2, 12, 's'), (-7.2, -9.6)], '#e6a648', R=2.6, pat=noise(.07, 2, 3)); [c.line([(-4, y+1.4), (4, y-1.4)], .55, -.34) for y in (-6, -2, 2)]
        c.P([(1.4, -12), (3, -8.6), (5.2, -9), (7.6, -5.6), (8.6, -12.6)], '#f0b83c', R=1.6, lb=.1); c.FO(4.4, -9.4, 1.6, 1.2, '#fbe088', .7)
    c.Q([(2, 16.4), (17.6, 8.6), (24.4, 22.6), (8.8, 31)], RED, R=5); c.Q([(5.2, 20), (19.4, 12.8), (21.4, 17), (7.2, 24.4)], '#fbf3e2', R=2, line=False, shadow=0); c.O(13.4, 18.6, 1.7, 1.7, '#e04432', R=1.4, line=False, shadow=0); c.dots([(14, 16)], '#4c9834')
def softcone(c):
    c.Q([(8.6, 18), (23.4, 18), (17.2, 31.6), (14.8, 31.6)], '#e0a04c', R=5, lb=.02)
    for a, b in (((10, 21), (15, 30.6)), ((13.6, 18.6), (18, 27)), ((18, 18.6), (20.8, 23)), ((22, 21), (17, 30.6)), ((18.4, 18.6), (13.6, 27)), ((14, 18.6), (11.2, 23))): c.line([a, b], .3, -.24)
    c.Q([(7.4, 16.6), (24.6, 16.6), (23.8, 19.6), (8.2, 19.6)], '#eab05c', R=1.6, lb=.04)
    for y, r, h in ((14.4, 9, 3.6), (10.4, 7.2, 3.4), (6.6, 5.2, 3)): c.O(16, y, r, h, '#fdf6e6', R=3, lb=.04, shadow=.3); c.line([(16-r+1.2, y+h*.4), (16, y+h*.86), (16+r-1.2, y-h*.1)], .4, -.14)
    c.P([(12.8, 5), (15, 2.4), (18.6, .6), (17.8, 3.4), (19.2, 5)], '#fdf6e6', R=2.4, lb=.06)
def milkshake(c):
    c.LM([(20, 8), (23.4, -.4)], '#e0445c', 1.1, R=1); c.Q([(7.4, 13), (24.6, 13), (22, 31), (10, 31)], '#f79ab4', R=7, lb=.04); c.V(10.8, 15, 28, .6, .2)
    c.F([(7.6, 14), (24.4, 14), (24, 17), (21, 16), (18.6, 18.4), (15.6, 16.4), (12.6, 19), (10, 16.6), (8, 17.6)], '#fff0f2', .62)
    c.O(16, 10.6, 8.2, 3.8, '#fff6f0', R=3, lb=.04); c.O(15.6, 7, 5.4, 3, '#fff6f0', R=2.6, lb=.04, shadow=.26); c.O(15.4, 4.4, 2.9, 2.2, '#fff6f0', R=2, lb=.05, shadow=.24)
    c.Q([(6.6, 12), (25.4, 12), (25, 14.4), (7, 14.4)], '#eef4f8', R=1.3, lb=.05); c.O(14.4, 2.8, 2.1, 2, '#d82038', R=1.8); c.dots([(14, 2)], '#ffd0d8'); c.dots([(11, 9), (19, 9), (15, 7), (21, 11), (12, 11)], '#ff7c9c', '#7cc8e8', '#ffd24a')
def cheeseballs(c):
    for i, (x, y, r) in enumerate(((9, 9.4, 5.6), (22, 10, 5.4), (6.6, 17, 4.6), (25.4, 17.4, 4.4), (15.6, 15, 6.2))): c.O(x, y, r, r*.96, '#e8a240', R=r, pat=noise(.07, 1.7, i), shadow=.36)
    for x, y in ((6, 7), (19, 7), (13, 11), (5, 15), (12, 13)): c.grid(x, y, ['hh', 'h.'] if x > 10 else ['h'], h='#fff0c0')
    c.P([(18, 12.6), (21.4, 14), (20.6, 18), (23.4, 21), (21.4, 25), (18.6, 21.4), (15.8, 18.4)], '#ffe88c', R=1.8, lb=.08)
    c.Q([(2, 20.4), (30, 20.4), (27.4, 31), (4.6, 31)], '#fbf5e8', R=4); c.P([(19.4, 19.6), (22.8, 19.6), (23, 24), (21.2, 26.4), (19.8, 24)], '#ffe88c', R=1.6, lb=.08, shadow=.2); c.Q([(4, 25.6), (18, 25.6), (18, 28), (4.8, 28)], '#f0ac20', R=1.4, line=False, shadow=0)
def coleslaw(c):
    c.Q([(4, 14), (28, 14), (24.8, 31), (7.2, 31)], '#eef6f2', R=6, lb=.02); c.O(16, 12.6, 11.4, 6.4, '#f6f8dc', R=4, pat=noise(.08, 1.6, 2))
    for i in range(30):
        x = 7+18*rnd(i*3+2); y = 7.6+7.4*rnd(i*7+3); d = (rnd(i*5)-.5)*2
        if ((x-16)/10.6)**2+((y-12)/5.8)**2 > 1: continue
        c.FL([(x-1.5, y-d), (x+1.5, y+d)], ['#a4d468', '#f08c30', '#d8f0a8', '#8a4c9c', '#7cb848'][i % 5], .5, .6)
    c.Q([(3, 15), (29, 15), (28.4, 18), (3.6, 18)], '#ffffff', R=1.6, lb=-.02); c.Q([(6.6, 21.4), (25.4, 21.4), (24.4, 26.6), (7.6, 26.6)], '#7cc05c', R=2, line=False, shadow=0); c.V(8.6, 19, 29, .4, .1)
def radish(c):
    c.Q([(3, 11), (29, 11), (27, 31), (5, 31)], '#e2f2ea', R=5)
    for i, (x, y) in enumerate(((5, 13), (10, 15), (15.6, 13), (21, 15), (7, 19), (12.6, 20.4), (18.4, 19), (23, 20.6))):
        with c.at(x+2, y+1.6, (rnd(i)-.5)*40): c.Q([(-2.3, -2), (2.3, -2), (2.3, 2), (-2.3, 2)], '#fdfdf4', R=1.6, lb=.06, shadow=.2); c.Q([(-2.3, -2), (2.3, -2), (2.3, -.9), (-2.3, -.9)], '#ffffff', R=.6, line=False, shadow=0, lb=.1)
    c.Q([(4.8, 23), (27.2, 23), (26.6, 28.4), (5.4, 28.4)], '#48a45c', R=2.4, line=False, shadow=0); c.FO(16, 25.7, 2, 2, '#fdfdf4', .65); c.V(6, 12, 22, .5, .2)
    c.Q([(1.6, 7), (30.4, 7), (29.6, 11.6), (2.4, 11.6)], '#f6faf8', R=2, lb=.02); c.Q([(5, 4.4), (27, 4.4), (28, 7.4), (4, 7.4)], '#ffffff', R=1.6, lb=-.02)
def setmenu(c, burger, s=.62):
    c.Q([(.6, 23), (31.4, 23), (29, 31.4), (3, 31.4)], '#a8623c', R=2.4); c.Q([(.6, 23), (31.4, 23), (30.8, 25), (1.2, 25)], '#d89a64', R=1, line=False, shadow=0, lb=.06)
    with c.at(17.6, -.6, 5, 0, 0, .52, .62): fries(c)
    c.LM([(8.6, 6), (11, -.2)], '#f6f6f6', .7, R=.7); c.Q([(2.6, 7), (13.4, 7), (11.8, 25.4), (4.2, 25.4)], RED, R=4, lb=.02); c.Q([(1.8, 5), (14.2, 5), (13.8, 7.8), (2.2, 7.8)], '#f8f8fa', R=1.4); c.FO(6.4, 11.6, 2, 2, '#fdf4e6', .62); c.V(11.6, 8.6, 14, .4, .16)
    with c.at(6.4, 11.4, 0, 0, 0, s, s): burger(c)
def sethamburger(c): setmenu(c, hamburger)
def setdouble(c): setmenu(c, doubleburger)
def setshrimp(c): setmenu(c, shrimpburger)
def setchicken(c): setmenu(c, chickenburger)
ALL1 = [hamburger, doubleburger, shrimpburger, chickenburger, sethamburger, setdouble, setshrimp, setchicken, friedchicken, spicychicken, soychicken, dakgangjeong, scallionchicken, garlicchicken, cheesechicken,
        fries, onionrings, nuggets, cheesesticks, applepie, softcone, milkshake, cheeseballs, coleslaw, radish]
if __name__ == '__main__': sheet([make(f) for f in ALL1[4:]], 7, 6).save(sys.argv[1])
