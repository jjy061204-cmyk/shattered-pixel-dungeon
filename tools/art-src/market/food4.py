# 과일·사탕·밀키트·편의점 (food_eng.py)
from food3 import *
LEAF = '#5cac3c'; BR = '#7c4c28'
def leaf(c, x, y, a, l=6, col=LEAF):
    with c.at(x, y, a): c.P([(0, 0, 's'), (l*.4, -l*.32), (l, 0, 's'), (l*.4, l*.32)], col, R=1.8, shadow=.2); c.line([(l*.1, 0), (l*.85, 0)], .3, .2)
def shine(c, x, y): c.grid(x, y, ['.w', 'ww', 'w.'], w='#fff4ec')
def apple(c): c.P([(16, 8.4), (21, 6), (27, 8.4), (29.6, 15), (27, 24), (21, 30.4), (16, 28.6), (11, 30.4), (5, 24), (2.4, 15), (5, 8.4), (11, 6)], '#d82c34', R=10, lb=.02); c.blob(circ(16, 9, 4, 8, 1.8), -.4); c.LM([(16, 9.4, 1), (17.4, 5, .9), (19, 2, 1)], BR, R=1); leaf(c, 17.6, 5.4, -14, 8.6); shine(c, 7, 11)
def banana(c):
    for i, (dx, dy, col) in enumerate(((3.4, -1.6, '#e8b428'), (1, 1.4, '#f8cc3c'), (-1.6, 4.4, '#fcdc58'))): c.LM([(6+dx*.3, 3+dy*.4, 1.3), (6.4+dx, 11+dy, 3), (11+dx, 18.4+dy, 3.7), (19+dx*.8, 22+dy, 3.2), (26+dx*.4, 21.4+dy, 1.3)], col, R=3.4, shadow=.36); c.line([(6+dx, 9+dy), (11.4+dx, 17.4+dy), (19+dx*.8, 21+dy)], .45, .18)
    c.O(6.6, 3, 2.4, 1.8, '#7c5820', R=1.5); c.dots([(26, 25), (27, 22), (28, 20)], '#6c4818'); c.dots([(13, 25), (17, 27)], '#c08c20')
def strawberry(c):
    c.P([(3.4, 11), (8, 7), (16, 8), (24, 7), (28.6, 11), (27, 19), (21, 27), (16, 31), (11, 27), (5, 19)], '#e02c44', R=9, lb=.03)
    for x, y in ((8, 13), (14, 12), (20, 13), (25, 13), (11, 17), (17, 17), (22, 18), (9, 21), (15, 22), (20, 23), (16, 27)): c.grid(x, y, ['y', 'd'], y='#ffe89c', d='#a81430')
    for a in (-168, -140, -96, -50, -14, 178, 30, 150): leaf(c, 16, 8, a, 9.4 if abs(a) > 100 or abs(a) < 40 else 7, '#58a83c')
    c.LM([(16, 7), (17.4, 2)], '#6cb440', .9, R=1)
def grapes(c):
    for i, (x, y) in enumerate(((8, 11), (14, 9.4), (20.4, 9.8), (25, 13), (10.6, 16), (17, 15.4), (22.6, 17.6), (13.6, 21), (19.4, 22), (16.4, 27))): c.O(x, y, 3.9, 3.8, '#7c3cac' if i % 3 else '#9450c0', R=3.7, shadow=.42); c.grid(x-2, y-2, ['ab', 'b.'], a='#f4dcff', b='#c48ce4')
    c.LM([(15, 7), (16.4, 2)], BR, 1, R=1); leaf(c, 16.4, 5, -18, 10); leaf(c, 15.6, 5.4, 196, 8.6, '#7cc04c')
def watermelon(c):
    c.P([(1.4, 20, 's'), (4, 27), (10, 31), (22, 31), (28, 27), (30.6, 20, 's')], '#3c8c3c', R=5); c.P([(2.6, 19.4, 's'), (6, 25.4), (11, 28.4), (21, 28.4), (26, 25.4), (29.4, 19.4, 's')], '#e8f4c4', R=8, line=False, shadow=0); c.P([(3.8, 18.6, 's'), (7, 24), (12, 26.8), (20, 26.8), (25, 24), (28.2, 18.6, 's'), (16, 2, 's')], '#ec3c50', R=9, lb=.03, line=False, shadow=0, pat=noise(.05, 2, 3), smooth=True)
    for x, y in ((15, 8), (12, 14), (18, 13), (8, 20), (14, 20), (20, 19), (23, 22), (11, 24), (17, 24)): c.grid(x, y, ['k', 'k'], k='#3c1c20')
    for x in (8, 14, 20, 25): c.line([(x, 28.6), (x+.4, 31)], .5, -.34)
def tangerine(c): c.O(16, 18, 13.6, 12, '#f49424', R=11, lb=.03, pat=noise(.05, 1.6, 2)); c.blob(circ(16, 8.6, 3.4, 8, 1.5), -.34); c.O(16, 8, 1.7, 1.3, '#5c8c30', R=1.2); leaf(c, 16.6, 7.6, -20, 11); leaf(c, 15.6, 7.4, 200, 7, '#7cc04c'); c.dots([(9, 20), (13, 24), (20, 22), (24, 17), (18, 27), (22, 26), (11, 15)], '#dc7414'); shine(c, 7, 12)
def peach(c): c.P([(16, 9), (22, 6.6), (28, 11), (29, 19), (24, 26.6), (16, 30.6, 's'), (8, 26.6), (3, 19), (4, 11), (10, 6.6)], '#fca894', R=11, lb=.05); c.blob([(20, 9), (28, 12), (28, 20), (23, 27), (20, 20)], -.16); c.line([(16, 8.4), (13.6, 15), (14.6, 24), (16, 30)], .6, -.3); leaf(c, 16, 8, -24, 11); leaf(c, 16, 8, 202, 9, '#7cc04c'); shine(c, 6, 12)
def kiwi(c):
    c.O(21, 11, 9.4, 8.4, '#94683c', R=8, pat=noise(.14, 1.2, 3)); c.O(12, 20, 11, 10, '#94683c', R=3); c.O(12, 20, 9.6, 8.6, '#94cc3c', R=10, lb=.05, shadow=0, line=False); c.O(12, 20, 7, 6, '#b4dc5c', R=9, lb=.05, line=False, shadow=0)
    for i in range(12): a = i*math.pi/6; c.line([(12+3*math.cos(a), 20+2.6*math.sin(a)), (12+8*math.cos(a), 20+7*math.sin(a))], .3, .2)
    c.O(12, 20, 3, 2.4, '#fbfbd8', R=3, line=False, shadow=0, lb=.05); c.dots([(int(12+5*math.cos(a)), int(20+4.4*math.sin(a))) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)], '#2c2418')
def pineapple(c):
    for a, l, col in ((-150, 10, '#3c8c3c'), (-30, 10, '#3c8c3c'), (-128, 11, '#4c9c3c'), (-52, 11, '#4c9c3c'), (-108, 11, '#6cb44c'), (-72, 11, '#6cb44c'), (-90, 11.6, '#7cc45c')): leaf(c, 16, 12, a, l, col)
    c.O(16, 21, 8.6, 10, '#f0b030', R=8, lb=.02)
    for i in range(-3, 5): c.line([(7+i*4, 11), (17+i*4, 31)], .42, -.26); c.line([(25-i*4, 11), (15-i*4, 31)], .42, -.26)
    for x, y in ((12, 15), (16, 18), (20, 15), (12, 21), (20, 21), (16, 24), (12, 27), (20, 27)): c.dots([(x, y)], '#ffe88c')
def mango(c): c.P([(3, 19), (6, 11), (14, 6.6), (23, 7), (29, 13), (29.4, 20), (24, 26.6), (14, 28.6), (6, 26)], '#fcb438', R=11, lb=.04); c.blob([(22, 7), (29, 13), (29, 20), (25, 24), (22, 16)], -.2); c.P([(22, 8.4), (28, 12), (28.8, 19), (25.6, 23), (24, 15)], '#ec6440', R=8, line=False, shadow=0, lb=-.02); c.LM([(24, 8), (25.6, 4)], BR, 1, R=1); leaf(c, 24.6, 6, 196, 11); shine(c, 7, 13)
def blueberry(c):
    for x, y, r in ((9, 11, 6.8), (22.6, 11.4, 7), (16, 21.4, 8)): c.O(x, y, r, r*.96, '#4c64bc', R=r, shadow=.42, lb=.02); X, Y = int(x), int(y); c.grid(X-2, Y-2, ['.d.d.', 'dkkkd', '.kkk.', 'dkkkd', '.d.d.'], d='#7c94dc', k='#1c2450'); c.grid(x-r*.6, y-r*.62, ['w'], w='#dce8ff')
    leaf(c, 14, 5, -30, 9); leaf(c, 25, 21, 20, 6, '#7cc04c')
def cherry(c):
    c.LM([(9, 18), (12, 10), (20, 2.6)], '#7c9c3c', .75, R=.8); c.LM([(23, 18.6), (22.6, 10), (20, 2.6)], '#7c9c3c', .75, R=.8); leaf(c, 20, 3, 16, 11); leaf(c, 20, 3, 172, 8, '#7cc04c')
    for x, y in ((9, 23.4), (23, 23.8)): c.O(x, y, 7.2, 6.8, '#cc1c38', R=6.6, lb=.02); c.blob(circ(x, y-5.4, 2.4, 8, 1.2), -.4); shine(c, x-5, y-4)
# ── 사탕가게
def lollipop(c):
    c.LM([(15, 16), (5, 31)], '#fbf6ea', 1.1, R=1); c.O(19, 12, 11.4, 11.2, '#f04c7c', R=9, lb=.02)
    P = [(19+.7*t*math.cos(t*1.05), 12+.7*t*math.sin(t*1.05)) for t in np.linspace(1, 14.6, 34)]; c.FL(P, '#fff4f8', .95, .6, clip=True); shine(c, 11, 5)
def cotton(c):
    c.LM([(16, 18), (16, 31.4)], '#fbf4e4', 1.2, R=1.2); c.Q([(12, 20), (20, 20), (16.8, 29), (15.2, 29)], '#fbf4e4', R=3)
    for i, (x, y, r, col) in enumerate(((8, 14, 6, '#fcb0d0'), (24, 14, 6, '#b8dcf8'), (11, 7.6, 6, '#fcc4dc'), (20.6, 7, 6.4, '#fcb0d0'), (16, 18, 6.6, '#fcc4dc'), (15.4, 12, 7, '#fcb8d4'))): c.P([(x+r*(.92+.2*rnd(i*7+j))*math.cos(a), y+r*(.84+.2*rnd(i*3+j))*math.sin(a)) for j, a in enumerate(np.linspace(0, 2*math.pi, 9, endpoint=False))], col, R=r, shadow=.22, lb=.05, line=i > 2)
    for p in (((9, 6), (13, 4.4), (16, 6)), ((18, 11), (22, 9.4), (25, 12)), ((8, 14), (12, 16), (15, 14.4)), ((14, 19), (18, 20.4), (21, 18.4))): c.FL(p, '#fff0f8', .45, .6)
def bear(c, x, y, a, col, s=1):
    with c.at(x, y, a, 0, 0, s, s):
        for q in (-1, 1): c.O(q*3.2, -7.4, 1.7, 1.7, col, R=1.6); c.O(q*4.2, 5.6, 2.4, 2, col, R=2); c.O(q*4.6, -.4, 1.9, 2.4, col, R=2, ang=q*24)
        c.O(0, 2.4, 4.4, 5, col, R=4.6); c.O(0, -4.4, 4.3, 3.9, col, R=4, shadow=.3); c.O(0, 2.6, 2.4, 2.8, col, R=3, lb=.12, line=False, shadow=0)
        c.grid(-3, -7, ['w.', 'w.'], w='#ffffff'); c.dots([(-2, -5), (2, -5), (0, -3)], '#3c1c28')
def gummy(c): bear(c, 9.6, 11, -8, '#e83c4c'); bear(c, 23, 11.4, 10, '#fcc02c'); bear(c, 16.4, 21, 0, '#4cb84c')
def starcandy(c):
    for i, (x, y, r, col) in enumerate(((8, 9, 6, '#fc8cb8'), (22.6, 8, 6.4, '#fcd45c'), (15.4, 17.6, 6.4, '#8cc8f8'), (26, 21.6, 5, '#b48cf0'), (6.6, 24, 5.4, '#a0e08c'), (18, 27.4, 4, '#fcfcf4'))):
        for j in range(7): a = j*2*math.pi/7+i; c.O(x+math.cos(a)*r*.6, y+math.sin(a)*r*.6, r*.34, r*.34, col, R=r*.34, shadow=.26, line=False)
        c.O(x, y, r*.68, r*.68, col, R=r*.7, line=False, lb=.05, shadow=0); c.grid(x-2, y-2, ['w'], w='#ffffff')
def dalgona(c):
    c.LM([(16, 20), (16, 31.4)], '#fbf4e4', 1.2, R=1.2); c.O(16, 13, 13, 12, '#cc8430', R=3, lb=.02, pat=noise(.08, 1.8, 3))
    S5 = [(16+(6.6 if k % 2 == 0 else 3)*math.sin(k*math.pi/5), 13-(6.6 if k % 2 == 0 else 3)*math.cos(k*math.pi/5)) for k in range(11)]; c.line(S5, .6, -.4); c.line([(x+.8, y+.8) for x, y in S5], .35, .2); c.dots([(7, 9), (24, 18), (10, 20), (22, 6), (26, 12)], '#8c4c14')
def mintcandy(c):
    for x, s in ((7.6, -1), (24.4, 1)): c.P([(x, 16), (x+s*6, 9.4, 's'), (x+s*5, 13, 's'), (x+s*7.4, 16), (x+s*5, 19, 's'), (x+s*6, 22.6, 's')], '#b4ecdc', R=2.4); c.line([(x+s, 16), (x+s*5.4, 12.4)], .4, .2); c.line([(x+s, 16), (x+s*5.4, 19.6)], .4, -.2)
    c.O(16, 16, 8.8, 8.4, '#f4fcfa', R=8)
    for i in range(6): a = i*math.pi/3; c.P([(16, 16, 's'), (16+8.4*math.cos(a), 16+8*math.sin(a)), (16+8.6*math.cos(a+.3), 16+8.2*math.sin(a+.3)), (16+8*math.cos(a+.54), 16+7.6*math.sin(a+.54))], '#34b498', R=7, line=False, shadow=0, clip=True, lb=.04)
    shine(c, 10, 10)
def tanghulu(c):
    stick(c)
    for i, (x, y) in enumerate(((6.6, 25.6), (13, 19.2), (19.6, 12.6), (26, 6.2))): c.O(x, y, 4.9, 4.7, ['#e02c44', '#8c4cb4', '#f8a02c', '#e02c44'][i], R=4.4, shadow=.42, lb=.03); c.grid(x-3, y-3, ['.ww', 'w..', 'w..'], w='#ffffff'); c.grid(x+1, y+2, ['.h', 'h.'], h='#ffd8c0')
    for x, y in ((6, 24), (8, 27), (27, 7), (25, 9)): c.dots([(x, y)], '#ffe89c')
    leaf(c, 28, 4.6, -60, 4); c.P([(3, 28), (6, 30.4), (9, 29), (8, 31.4), (4, 31.4)], '#ffe0b0', R=1.2, line=False)
def marsh(c):
    for x, y, col, top in ((9, 9, '#fbf6ee', '#fffaf4'), (23, 11, '#fcc4d8', '#fcd8e4'), (14, 21.4, '#fbf6ee', '#fffaf4')):
        c.P([(x-7, y-3, 's'), (x+7, y-3, 's'), (x+7.2, y+4), (x+4.6, y+7.4), (x-4.6, y+7.4), (x-7.2, y+4)], col, R=6, shadow=.36); c.O(x, y-3.4, 7, 3.4, top, R=3.4, shadow=.06, lb=.02); c.blob(circ(x+.6, y-3.4, 4, 8, 1.7), -.2); c.FO(x+.4, y-3.4, 2.8, 1.2, '#ecb870', .6)
def jellybeans(c):
    for i, (x, y, a, col) in enumerate(((8, 7, 30, '#e83c4c'), (19, 6, -20, '#fcc42c'), (27, 12, 60, '#4c9cec'), (6.4, 16.4, -40, '#5cbc4c'), (16.4, 15, 14, '#b45cd8'), (25, 22, -26, '#fc8c34'), (9.6, 25.4, 20, '#fc8cc0'), (18.6, 27, -14, '#3cc4b4'))):
        with c.at(x, y, a): c.P([(-5, 0), (-3.4, -3.2), (0, -2.4), (3.4, -3.2), (5, 0), (3, 3.2), (-3, 3.2)], col, R=3.2, shadow=.4, lb=.03); c.grid(-3, -2, ['ww'], w='#ffffff')
def caramels(c):
    for x, y, a in ((21.6, 9.6, 10), (11, 21, -8)):
        with c.at(x, y, a):
            for s in (-1, 1): c.P([(s*6, 0), (s*10, -4.4, 's'), (s*9, 0), (s*10, 4.4, 's')], '#fbeed0', R=1.8)
            c.Q([(-6.6, -5), (6.6, -5), (6.6, 5), (-6.6, 5)], '#cc7c30', R=3.4, lb=.02); c.Q([(-6.6, -5), (-2.4, -5), (-2.4, 5), (-6.6, 5)], '#fbeed0', R=3, line=False, shadow=0); c.Q([(2.4, -5), (6.6, -5), (6.6, 5), (2.4, 5)], '#fbeed0', R=3, line=False, shadow=0); c.dots([(-1, -3), (0, -4)], '#ffd890')
    c.Q([(20, 21.6), (28.6, 20), (30, 27.4), (21.4, 29.4)], '#cc7c30', R=3.4, lb=.03); c.line([(21.4, 23.4), (27.6, 22)], .5, .24)
def truffles(c):
    for i, (x, y, col) in enumerate(((16, 8.6, '#7c4828'), (8.4, 18.6, '#4c2818'), (23.6, 18.6, '#fbeed8'))):
        c.P([(x-7, y+3, 's'), (x+7, y+3, 's'), (x+5.4, y+9.4, 's'), (x-5.4, y+9.4, 's')], '#e8b440', R=4, smooth=False, shadow=.36); [c.line([(x+q, y+4), (x+q*.8, y+9)], .4, -.26) for q in (-4.4, -1.4, 1.6, 4.6)]
        c.O(x, y, 6.6, 6.3, col, R=6.2, shadow=.3, pat=noise(.13 if i != 1 else .04, 1.1, i))
        if i == 1: [c.FL([(x-5, y-1+q), (x, y-3+q), (x+5, y-1+q)], '#a86c3c', .45, .6) for q in (-2, 1, 4)]
        if i == 2: c.dots([(20, 15), (25, 14), (22, 19), (27, 18), (24, 22)], '#e8506c', '#7cc04c')
def chocobar(c):
    with c.at(16, 16, -24):
        c.Q([(-14, -5.4), (0, -5.4), (0, 5.4), (-14, 5.4)], '#6c3c20', R=3, lb=.02); [c.Q([(q, -4), (q+3.6, -4), (q+3.6, 4), (q, 4)], '#7c4828', R=1.4, shadow=.2, lb=.05) for q in (-12.6, -8)]
        c.P([(-3.4, -6, 's'), (13, -6, 's'), (15.4, -5, 's'), (14.2, -2.6, 's'), (15.4, 0, 's'), (14.2, 2.6, 's'), (15.4, 5, 's'), (13, 6, 's'), (-3.4, 6, 's'), (-1.6, 3, 's'), (-4.4, .6, 's'), (-1.8, -2, 's')], '#d4303c', smooth=False, R=4.4, lb=.02); c.Q([(0, -3), (11, -3), (11, 3), (0, 3)], '#fcd04c', R=2.6, line=False, shadow=.1); c.line([(2, 0), (9, 0)], .7, -.4)
# ── 밀키트: 투명 뚜껑 상자
def kit(c, draw, band, col='#34343c'):
    c.Q([(1, 6), (31, 6), (31, 29), (1, 29)], col, R=2.4); c.Q([(3, 8), (29, 8), (29, 27), (3, 27)], '#54545e', R=1, line=False, shadow=0, lb=-.12); draw(c)
    c.line([(5, 9.4), (9, 9.4)], .5, .3); c.Q([(12.4, 5), (17.6, 5), (17.6, 30), (12.4, 30)], band, R=2, lb=.02); c.O(15, 17.4, 4, 4, '#fbf6e8', R=2.4, lb=.0, shadow=.2); c.FO(15, 17.4, 2, 2, band, .6)
def slot(c, x0, y0, x1, y1, col, **k): c.P([(x0, y0+1), (x0+1, y0), (x1-1, y0), (x1, y0+1), (x1, y1-1), (x1-1, y1), (x0+1, y1), (x0, y1-1)], col, R=2.4, **k)
def armykit(c): kit(c, lambda c: (slot(c, 4, 9, 12, 14, '#e87c70'), [c.line([(5, q), (12, q)], .4, -.24) for q in (10.6, 12.4)], [c.O(6+i*2.6, 17.6+(i % 2)*1.6, 2, 1.9, '#d8543c', R=1.8) for i in range(3)], slot(c, 4, 21, 12, 26, '#f8f4e4'), slot(c, 18, 9, 28, 17, '#fccc5c', pat=noise(.24, 1.2, 3)), slot(c, 18, 18.4, 28, 26, '#c8301c'), c.dots([(21, 20), (25, 23), (22, 24)], '#ff8c5c', '#6cbc4c')), '#d85c2c')
def gambaskit(c): kit(c, lambda c: ([ (c.LM([(5+dx, 10+dy, 1.8), (8+dx, 9.4+dy, 2), (10+dx, 12+dy, 1.6), (8.6+dx, 14+dy, 1)], '#fc9c74', R=1.8), c.dots([(9+dx, 14+dy)], '#e04c30')) for dx, dy in ((0, 0), (1, 6.4), (15, 0), (18.4, 5.4))], slot(c, 4, 22, 12, 26, '#fbf4e0'), slot(c, 18, 20, 28, 26, '#e0b840', lb=.04), c.dots([(20, 22), (24, 24), (26, 21), (6, 23), (10, 24)], '#d84030', '#fff4d0')), '#e8a830')
def pastakit(c): kit(c, lambda c: (slot(c, 18, 9, 28, 20, '#f8e0a0'), [c.line([(19, q), (23, q+1.2), (27.6, q)], .4, -.22) for q in (10.6, 13, 15.4, 17.8)], slot(c, 4, 9, 12, 16, '#fffaf0'), slot(c, 4, 18, 12, 26, '#e8a090'), [c.Q([(4, q), (12, q), (12, q+1.2), (4, q+1.2)], '#fbe4d8', R=1, line=False, shadow=0) for q in (20, 23)], slot(c, 18, 21.4, 28, 26, '#5c9c3c', pat=noise(.2, 1.2, 4))), '#7cac54')
def malakit(c): kit(c, lambda c: (slot(c, 18, 9, 28, 18, '#c42420'), c.dots([(20, 11), (24, 13), (22, 15), (26, 10)], '#fc8c4c', '#7c1410'), slot(c, 4, 9, 12, 16, '#7cc054', pat=noise(.2, 1.4, 3)), slot(c, 4, 18, 12, 26, '#8c5c3c', pat=noise(.2, 1.4, 5)), slot(c, 18, 19.4, 28, 26, '#f0e4cc'), [c.line([(19, q), (27, q+.6)], .4, -.2) for q in (21, 23, 25)]), '#a8243c')
def steakkit(c): kit(c, lambda c: (c.P([(18, 13), (20, 9.4), (25, 9), (28.4, 12), (28, 18), (24, 20), (19, 19)], '#b43838', R=3), c.P([(18.4, 13), (21, 10), (25, 9.6), (24, 11.6), (21, 13), (19.6, 17)], '#fbe8dc', R=1, line=False, shadow=0), c.line([(23, 13), (26, 17)], .4, .3), slot(c, 18, 21.4, 28, 26, '#58a040', pat=noise(.2, 1.3, 2)), [c.O(x, y, 2, 1.8, '#ecb858', R=1.8) for x, y in ((6.4, 11), (10, 12.4), (7, 15))], slot(c, 4, 18.6, 12, 26, '#6c3c20')), '#3c4c9c')
def nabekit(c): kit(c, lambda c: ([c.Q([(18+i*1.7, 9), (19.7+i*1.7, 9), (19.7+i*1.7, 26), (18+i*1.7, 26)], ['#a8d468', '#d8605c', '#f4f8d8'][i % 3], R=1, line=False, shadow=0, lb=.04) for i in range(6)], [c.O(7+(i % 2)*3, 11+i*1.6, 2, 1.8, '#f08c3c', R=1.6) for i in range(2)], [c.O(6.6+(i % 2)*3.4, 17+i*2.6, 2.4, 1.5, '#a87850', R=1.4) for i in range(3)]), '#5c9c4c')
def bibimkit(c): kit(c, lambda c: (c.O(23, 17.4, 5.6, 7, '#fbf8ee', R=3), *[c.P([(23, 17.4, 's'), (23+5*math.cos(a), 17.4+6.4*math.sin(a)), (23+5*math.cos(a+1.0), 17.4+6.4*math.sin(a+1.0))], col, R=1.6, line=False, shadow=.1) for a, col in zip(np.linspace(0, 2*math.pi, 6, endpoint=False), ('#58a03c', '#f08c30', '#8c5c3c', '#f4ecd0', '#e8c040', '#8c3c28'))], c.O(23, 17.4, 2.2, 2.2, '#fcb020', R=2), slot(c, 4, 9, 12, 16, '#c42c1c'), slot(c, 4, 18, 12, 26, '#5ca03c', pat=noise(.2, 1.3, 6))), '#dc6434')
def sundubukit(c): kit(c, lambda c: (slot(c, 18, 9, 28, 26, '#dc3c24'), [c.O(x, y, r, r*.8, '#fffaf0', R=1.6) for x, y, r in ((21, 12.6, 2.4), (25.4, 15.6, 2.4), (21.4, 19, 2.6), (25.4, 23, 2.2))], c.dots([(24, 11), (22, 16), (26, 19), (20, 23)], '#6cbc4c'), c.O(8, 12, 3.4, 3.6, '#ecc8a0', R=3), [c.P([(5+i*3.4, 22), (7+i*3.4, 18.6), (9+i*3, 22), (7+i*3.4, 24.4)], '#7c7c94', R=1.8) for i in range(2)]), '#e8e4d8')
def pajeonkit(c): kit(c, lambda c: (c.O(23, 17.4, 5.4, 7.6, '#ecc050', R=3, pat=noise(.12, 1.6, 2)), [c.FL([(20+i*2, 11+i % 2), (21+i*1.4, 24)], '#58a03c', .6, .6) for i in range(4)], [c.O(x, y, 1.5, 1.2, '#fc9474', R=1, line=False) for x, y in ((21, 14), (25, 18), (22, 21))], [c.LM([(5.6+i*2, 9.6), (5+i*2.2, 26)], ['#6cb44c', '#e8f4d0'][i % 2], .9, R=.9) for i in range(4)]), '#4c9464')
def galbikit(c): kit(c, lambda c: ([ (c.P([(x-4.4, y-2.6), (x+4.4, y-3), (x+4.8, y+2.4), (x-4.2, y+3)], '#8c4424', R=2.6), c.O(x-3, y, 1.4, 1.7, '#fbf0dc', R=1.2, line=False), c.grid(x, y-2, ['hh'], h='#e09c64')) for x, y in ((23, 11.6), (23, 17.6), (23, 23.4))], [c.O(6.4+(i % 2)*3.2, 11+i*2, 2, 1.8, '#f08430', R=1.7) for i in range(3)], [c.O(6+i*4, 22.6, 2.2, 2.2, '#c8843c', R=2) for i in range(2)]), '#94603c')
ALL4 = [apple, banana, strawberry, grapes, watermelon, tangerine, peach, kiwi, pineapple, mango, blueberry, cherry, lollipop, cotton, gummy, starcandy, dalgona, mintcandy, tanghulu, marsh, jellybeans, caramels, truffles, chocobar,
        armykit, gambaskit, pastakit, malakit, steakkit, nabekit, bibimkit, sundubukit, pajeonkit, galbikit]
if __name__ == '__main__': sheet([make(f) for f in ALL4], 8, 6).save(sys.argv[1])
