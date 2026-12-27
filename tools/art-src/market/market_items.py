# 상점가 상품 그림 29종 (items.png 58·59줄) — python3 market_items.py [write] [확인.png]
#  write 는 그림을 붙이고 ItemSpriteSheet 에 넣을 줄(상수·크기)을 화면에 찍음
import os, sys
from market_art import *
def R_(g, m, **k): g.outline(k.get('skip', '')); return render(g.art(), m)
def pts(g, ch, *P): [g.put(x, y, ch) for x, y in P]
FRY = M((206, 126, 52), 'sphere', gloss=True); FRY_L = E((236, 178, 92)); FRY_D = E((160, 86, 34))

def chicken(col, extra=None, box=(240, 236, 226), stripe=(206, 50, 40)):
    g = G(); g.rect(1, 9, 14, 13, 'B'); [g.vl(x, 9, 13, 'R') for x in (2, 5, 8, 11, 14)]; g.hl(2, 13, 14, 'B')
    for x, y, r in ((4, 6.4, 2.8), (8.4, 5, 3.1), (12, 6.6, 2.6), (6, 8.4, 2.2), (10, 8.4, 2.2)): g.ell(x + .3, y + .3, r, r * .9, 'c')
    pts(g, 'l', (3, 5), (7, 3), (8, 4), (12, 5), (10, 7)); pts(g, 'd', (5, 7), (9, 6), (13, 7), (7, 8)); pts(g, 'w', (13, 3), (14, 2), (14, 3), (13, 4))
    if extra: extra(g)
    return R_(g, dict(B=M(box, 'flat', gloss=True), R=E(stripe), c=M(col, 'sphere', gloss=True), l=E(mix(col, (255, 236, 160), .45)), d=E(mix(col, (60, 20, 10), .4)), w=E((250, 246, 236)), s=E((250, 236, 190)), g=E((110, 180, 70))))
def fried(): return chicken((210, 130, 54))
def spicy(): return chicken((206, 48, 30), lambda g: pts(g, 's', (6, 4), (9, 3), (11, 6), (4, 7), (8, 7)), stripe=(236, 150, 40))
def soy(): return chicken((128, 70, 36), lambda g: pts(g, 'g', (6, 4), (9, 3), (11, 6), (4, 7), (8, 6)), stripe=(60, 50, 60))
def gangjeong():
    g = G(); [(g.hl(3 + k, 12 - k, 9 + y, 'W')) for y, k in ((0, 0), (1, 0), (2, 0), (3, 1), (4, 1), (5, 1))]; g.hl(3, 12, 11, 'r')
    for x, y in ((4, 7), (7, 6), (10, 7), (5.6, 4.6), (9, 4.4)): g.ell(x + .5, y + .5, 1.9, 1.8, 'c')
    pts(g, 's', (4, 6), (8, 5), (10, 7), (6, 4), (9, 3)); g.vl(12, 1, 6, 't'); return R_(g, dict(t=E((236, 206, 150)), W=M((250, 248, 240), 'cyl', gloss=True), r=E((206, 50, 40)), c=M((200, 74, 30), 'sphere', gloss=True), s=E((255, 230, 170))))
def radish():
    g = G(); g.rect(2, 5, 13, 13, 'j'); g.rect(3, 6, 12, 8, 'q'); g.hl(1, 14, 4, 'L'); g.hl(2, 13, 3, 'L')
    for x, y in ((3, 6), (6, 5), (9, 6), (11, 7), (4, 8), (7, 7)): g.rect(x, y, x + 1, y + 1, 'w')
    g.rect(2, 9, 13, 11, 'G'); g.hl(4, 11, 10, 'W'); return R_(g, dict(j=M((214, 236, 214), 'flat', gloss=True), q=E((196, 226, 206)), L=M((240, 244, 240), 'hcyl', gloss=True), w=E((255, 255, 250), lo=5), G=M((74, 160, 84), 'flat', gloss=True), W=E((255, 255, 250), lo=5)))

def apple():
    g = G(); g.ell(5.8, 8.8, 4.4, 4.6, 'r'); g.ell(9.8, 8.8, 4.4, 4.6, 'r'); g.vl(8, 2, 5, 'b'); g.hl(9, 11, 3, 'g'); g.hl(9, 10, 2, 'g'); pts(g, 'h', (4, 6), (4, 7), (5, 6)); return R_(g, dict(r=M((216, 40, 44), 'sphere', gloss=True), b=E((110, 70, 40)), g=M((100, 180, 70), 'even'), h=E((255, 200, 190), lo=5)))
def banana():
    g = G()
    for j, c in enumerate('Yyn'):
        for i in range(10):
            t = i / 9; x = 3 + i + j * .2; y = 3 + j * 2.2 + 9 * (t ** .5) * (1 - t * .25) - j * t * 1.2; g.rect(int(x), int(y), int(x) + 1, int(y) + 1, c)
    pts(g, 'b', (3, 2), (4, 2), (3, 3), (12, 12), (13, 11)); return R_(g, dict(Y=M((252, 220, 80), 'hcyl', gloss=True), y=M((244, 204, 60), 'hcyl', gloss=True), n=M((228, 180, 44), 'hcyl'), b=E((110, 80, 40))))
def strawberry():
    g = G()
    for y, (a, b) in enumerate(((3, 12), (2, 13), (2, 13), (3, 12), (3, 12), (4, 11), (5, 10), (6, 9), (7, 8))): g.hl(a, b, 5 + y, 'r')
    pts(g, 's', (4, 7), (7, 6), (10, 7), (12, 6), (5, 9), (8, 9), (11, 9), (7, 11)); g.hl(4, 11, 4, 'g'); pts(g, 'g', (3, 5), (6, 5), (9, 5), (12, 5), (5, 3), (10, 3), (7, 2), (8, 2), (7, 3), (8, 3)); return R_(g, dict(r=M((226, 40, 56), 'sphere', gloss=True), s=E((255, 226, 150)), g=M((90, 180, 76), 'even')))
def grapes():
    g = G()
    for x, y in ((3.5, 5.6), (7, 5), (10.5, 5.6), (5.2, 8.4), (8.8, 8.4), (7, 11.4)): g.ell(x + .6, y + .4, 2.1, 2, 'pq'[int(x) % 2])
    for x, y in ((3, 5), (7, 4), (10, 5), (5, 7), (8, 7), (7, 10)): g.put(x, y, 'h')
    g.vl(8, 1, 3, 'b'); g.hl(9, 12, 2, 'g'); g.hl(10, 12, 1, 'g'); return R_(g, dict(p=M((116, 56, 160), 'sphere', gloss=True), q=M((134, 70, 178), 'sphere', gloss=True), h=E((214, 180, 240), lo=5), b=E((120, 90, 50)), g=M((110, 180, 70), 'even')))
def watermelon():
    g = G()
    for i in range(12): g.hl(8 - i * 7 // 11 - 0, 8 + i * 6 // 11, 2 + i * 10 // 11, 'r')
    g.hl(1, 14, 12, 'w'); g.hl(1, 14, 13, 'g'); g.hl(2, 13, 14, 'G'); pts(g, 's', (8, 5), (6, 8), (9, 8), (4, 10), (7, 11), (11, 10)); return R_(g, dict(r=M((238, 66, 78), 'flat', gloss=True), w=E((236, 244, 206)), g=M((86, 170, 74), 'even'), G=M((44, 110, 54), 'even'), s=E((40, 26, 30))))
def tangerine():
    g = G(); g.ell(7.6, 8.8, 6.2, 5.2, 'o'); pts(g, 'g', (7, 3), (8, 3), (6, 3), (9, 2), (10, 2)); pts(g, 'd', (4, 9), (6, 11), (10, 10), (11, 7), (8, 12)); pts(g, 'h', (4, 6), (5, 6), (4, 7)); return R_(g, dict(o=M((248, 150, 36), 'sphere', gloss=True), g=M((90, 160, 66), 'even'), d=E((224, 116, 24)), h=E((255, 226, 160), lo=5)))
def peach():
    g = G(); g.ell(5.8, 8.8, 4.6, 4.8, 'p'); g.ell(9.8, 8.8, 4.6, 4.8, 'q'); g.vl(8, 4, 9, 'd'); pts(g, 'g', (9, 3), (10, 2), (11, 2), (10, 3), (11, 3)); pts(g, 'h', (4, 6), (4, 7)); return R_(g, dict(p=M((255, 190, 170), 'sphere', gloss=True), q=M((246, 134, 134), 'sphere', gloss=True), d=E((214, 96, 104)), g=M((110, 180, 80), 'even'), h=E((255, 244, 236), lo=5)))

def lollipop():
    g = G(); g.ell(9, 5.6, 5.2, 5.2, 'r'); [g.put(x, y, 'w') for x, y in ((9, 5), (10, 5), (11, 6), (10, 7), (8, 8), (6, 7), (6, 5), (7, 3), (9, 2), (12, 3), (13, 5), (12, 8), (9, 10), (5, 9))]
    for i in range(6): g.put(6 - i, 10 + i - (i > 4), 's'); 
    pts(g, 's', (5, 10), (4, 11), (3, 12), (2, 13)); return R_(g, dict(r=M((240, 70, 110), 'sphere', gloss=True), w=E((255, 246, 250), lo=5), s=E((250, 248, 240))))
def cotton():
    g = G()
    for x, y, r in ((5, 5, 3), (9.6, 4.6, 3.2), (7.4, 3.6, 3), (7.6, 7, 3.4), (11, 6.6, 2.4), (4.4, 7, 2.2)): g.ell(x + .4, y + .4, r, r * .9, 'p')
    pts(g, 'l', (5, 3), (8, 2), (4, 6), (9, 5)); pts(g, 'c', (10, 7), (11, 6), (9, 8), (12, 7)); g.vl(7, 10, 14, 's'); g.vl(8, 10, 14, 's'); return R_(g, dict(p=M((255, 170, 208), 'sphere', gloss=True), l=E((255, 226, 240), lo=5), c=E((180, 214, 250)), s=E((248, 244, 232))))
def gummy():
    g = G()
    def bear(x, y, c): g.rect(x + 1, y + 1, x + 4, y + 7, c); pts(g, c, (x, y), (x + 1, y), (x + 4, y), (x + 5, y), (x, y + 5), (x + 5, y + 5), (x, y + 8), (x + 1, y + 8), (x + 4, y + 8), (x + 5, y + 8)); g.put(x + 2, y + 2, 'h')
    bear(1, 1, 'r'); bear(9, 2, 'y'); bear(5, 6, 'g'); return R_(g, dict(r=M((234, 60, 70), 'sphere', gloss=True), y=M((250, 200, 60), 'sphere', gloss=True), g=M((90, 200, 100), 'sphere', gloss=True), h=E((255, 255, 250), lo=5)))
def starcandy():
    g = G()
    def st(x, y, c): pts(g, c, (x, y - 2), (x - 2, y), (x + 2, y), (x, y + 2)); g.rect(x - 1, y - 1, x + 1, y + 1, c); g.put(x - 1, y - 1, 'h')
    st(4, 4, 'p'); st(11, 3, 'y'); st(7, 8, 'b'); st(12, 10, 'g'); st(3, 11, 'v'); return R_(g, dict(p=M((255, 150, 190), 'even', gloss=True), y=M((252, 214, 90), 'even', gloss=True), b=M((130, 210, 246), 'even', gloss=True), g=M((160, 226, 130), 'even', gloss=True), v=M((200, 150, 240), 'even', gloss=True), h=E((255, 255, 255), lo=5)))
def dalgona():
    g = G(); g.ell(8, 6.8, 6.2, 5.8, 'c'); [g.put(x, y, 'd') for x, y in ((8, 3), (7, 4), (9, 4), (7, 5), (9, 5), (4, 6), (5, 6), (6, 6), (10, 6), (11, 6), (12, 6), (5, 7), (11, 7), (6, 8), (10, 8), (5, 9), (8, 9), (11, 9), (6, 9), (10, 9), (5, 10), (11, 10), (7, 9), (9, 9))]
    g.vl(8, 12, 15, 's'); g.vl(7, 12, 15, 's'); return R_(g, dict(c=M((224, 152, 60), 'sphere', gloss=True), d=E((166, 98, 34)), s=E((246, 240, 224))))
def mint():
    g = G(); g.ell(7.6, 7.6, 4.4, 4.4, 'w'); pts(g, 'm', (7, 4), (8, 4), (8, 5), (11, 7), (11, 8), (10, 8), (7, 11), (7, 10), (8, 11), (4, 7), (4, 8), (5, 7), (7, 7), (8, 8), (5, 5), (10, 10), (10, 5), (5, 10))
    for x0, d in ((3, -1), (12, 1)): g.vl(x0 + d * 0, 7, 8, 't'); g.vl(x0 + d, 6, 9, 't'); g.vl(x0 + d * 2, 5, 10, 'T')
    return R_(g, dict(w=M((252, 254, 254), 'sphere', gloss=True), m=E((60, 190, 166)), t=M((150, 228, 214), 'even', gloss=True), T=M((110, 210, 194), 'even', gloss=True)))

def burger(double=False):
    g = G(); top = 2 if double else 3; g.ell(7.6, top + 2.4, 6.4, 3.2, 'B'); g.rect(1, top + 3, 14, top + 3, 'B'); pts(g, 's', (5, top + 1), (8, top), (10, top + 1), (3, top + 2), (7, top + 2)); y = top + 4
    seq = [('g', 'wavy'), ('m', 2), ('y', 'drip'), ('m', 2), ('y', 'drip')] if double else [('g', 'wavy'), ('r', 1), ('m', 2), ('y', 'drip')]
    for c, k in seq:
        if y > 12: break
        n = k if isinstance(k, int) else 1
        g.rect(1, y, 14, y + n - 1, c)
        if k == 'wavy': [g.put(x, y + 1, c) for x in (2, 5, 8, 11, 14)]
        y += n
    for x in (4, 10): g.put(x, y - 1 + 1, 'y')
    g.rect(1, y, 14, min(14, y + 1), 'C') if not double else g.rect(1, 13, 14, 14, 'C'); pts(g, 'y', (4, y), (10, y))
    return R_(g, dict(B=M((226, 150, 70), 'sphere', gloss=True, light=(.35, .1)), C=M((214, 138, 62), 'hcyl', gloss=True), s=E((255, 240, 206), lo=5), g=M((120, 196, 80), 'even'), r=M((224, 60, 50), 'even'), m=M((110, 56, 34), 'hcyl'), y=E((252, 206, 70), lo=4)))
def fries():
    g = G()
    for i, (x, y) in enumerate(((3, 3), (5, 1), (7, 2), (9, 0), (11, 2), (12, 4), (4, 4), (8, 3))): g.rect(x, y + 1, x + 1, 8, 'yY'[i % 2])
    for y in range(7, 15): k = (y - 7) // 3; g.hl(2 + k, 13 - k, y, 'R')
    pts(g, 'R', (2, 6), (13, 6)); g.ell(7.6, 10.6, 2, 1.7, 'w'); return R_(g, dict(y=M((254, 220, 110), 'cyl', gloss=True), Y=M((240, 190, 74), 'cyl'), R=M((214, 40, 46), 'flat', gloss=True), w=E((255, 214, 80), lo=4)))
def onion():
    g = G()
    for cx, cy, c in ((5, 5, 'o'), (10.4, 6.4, 'p'), (6.4, 10.2, 'o')):
        g.ell(cx + .2, cy + .2, 4.2, 3.8, c)
        for y in range(16):
            for x in range(16):
                if ((x + .5 - cx - .2) / 1.9) ** 2 + ((y + .5 - cy - .2) / 1.6) ** 2 <= 1: g.put(x, y, '.')
    return R_(g, dict(o=M((226, 152, 66), 'sphere', gloss=True), p=M((214, 136, 54), 'sphere', gloss=True)))
def nuggets():
    g = G()
    for y in range(8, 15): k = (y - 8) // 4; g.hl(1 + k, 14 - k, y, 'R')
    for x, y in ((3.6, 6.6), (8, 5.6), (12, 6.8), (5.8, 3.6), (10.2, 3.4)): g.ell(x + .3, y + .3, 2.6, 2.1, 'c')
    pts(g, 'l', (3, 5), (7, 4), (5, 3), (10, 2), (12, 6)); g.hl(3, 12, 11, 'y'); return R_(g, dict(R=M((250, 246, 236), 'flat', gloss=True), y=E((214, 40, 46)), c=M((222, 150, 64), 'sphere', gloss=True), l=E((250, 206, 120))))
def shake():
    g = G()
    for y in range(6, 15): k = (y - 6) // 4; g.hl(3 + k, 12 - k, y, 'p')
    g.hl(2, 13, 5, 'j'); g.ell(7.6, 4, 4, 2.2, 'w'); g.put(7, 1, 'r'); g.put(8, 1, 'r'); g.put(7, 2, 'r'); g.vl(11, 0, 4, 's'); g.vl(4, 7, 11, 'h'); g.hl(4, 11, 10, 'q'); return R_(g, dict(p=M((255, 182, 200), 'cyl', gloss=True), q=E((240, 130, 160)), j=M((236, 240, 246), 'hcyl', gloss=True), w=M((255, 252, 246), 'sphere', gloss=True), r=M((224, 40, 50), 'sphere', gloss=True), s=E((230, 60, 70)), h=E((255, 236, 240), lo=5)))

def kit(draw, col):
    """밀키트: 투명 뚜껑 상자에 손질된 재료 + 빛깔 띠지"""
    g = G(); g.rect(1, 2, 14, 13, 'K'); g.rect(2, 3, 13, 12, 'g'); ex = draw(g); g.rect(5, 2, 7, 13, 'L'); g.put(6, 6, 'W'); g.put(6, 7, 'W'); g.put(6, 8, 'W'); pts(g, 'h', (2, 3), (3, 3), (2, 4), (12, 3))
    return R_(g, dict(K=M((52, 56, 66), 'flat', gloss=True), g=M((70, 74, 84), 'even', edge=False), L=M(col, 'flat', gloss=True), W=E((255, 255, 250), lo=5), h=E((220, 236, 246), lo=5), **ex))
def army():
    def d(g): g.rect(3, 4, 4, 7, 'o'); g.rect(3, 9, 4, 11, 's'); g.rect(8, 4, 9, 6, 's'); g.rect(11, 4, 12, 6, 'r'); g.rect(8, 8, 9, 11, 'n'); g.rect(11, 8, 12, 11, 'G'); return dict(o=E((240, 150, 60)), s=E((226, 110, 100)), r=E((206, 50, 34)), n=E((250, 220, 130)), G=E((110, 180, 80)))
    return kit(d, (206, 60, 40))
def gambas():
    def d(g): pts(g, 'p', (3, 5), (4, 5), (4, 6), (3, 7), (8, 5), (9, 5), (9, 6), (8, 7), (11, 9), (12, 9), (12, 10), (11, 11)); g.rect(3, 9, 4, 10, 'w'); g.rect(8, 9, 9, 10, 'w'); g.rect(11, 4, 12, 6, 'r'); pts(g, 'G', (3, 11), (8, 11), (10, 6)); return dict(p=E((255, 150, 110)), w=E((250, 240, 206), lo=4), r=E((214, 44, 40)), G=E((110, 180, 80)))
    return kit(d, (236, 178, 60))
def pasta():
    def d(g): [g.hl(8, 12, y, 'y' if y % 2 else 'Y') for y in range(4, 9)]; g.rect(3, 4, 4, 6, 'b'); g.rect(3, 8, 4, 11, 'w'); g.rect(8, 10, 12, 11, 'm'); return dict(y=E((252, 226, 140)), Y=E((236, 196, 96)), b=E((206, 90, 80)), w=E((255, 250, 236), lo=5), m=E((196, 160, 120)))
    return kit(d, (120, 160, 90))
def malatang():
    def d(g): g.rect(3, 4, 4, 7, 'G'); g.rect(3, 9, 4, 11, 'n'); g.rect(8, 4, 12, 7, 'r'); pts(g, 'k2'[1], (9, 5), (11, 6)); g.rect(8, 9, 9, 11, 'm'); g.rect(11, 9, 12, 11, 'b'); return {'G': E((100, 180, 80)), 'n': E((236, 226, 190)), 'r': E((190, 30, 30)), '2': E((255, 160, 60)), 'm': E((90, 60, 50)), 'b': E((230, 120, 110))}
    return kit(d, (150, 30, 60))
def steak():
    def d(g): g.ell(10.4, 6.6, 3, 2.6, 'r'); pts(g, 'w', (9, 5), (10, 6), (12, 7), (9, 8)); g.rect(3, 4, 4, 6, 'G'); g.rect(3, 8, 4, 9, 'o'); g.rect(3, 11, 4, 11, 'y'); g.hl(8, 12, 11, 'G'); return dict(r=M((200, 56, 62), 'sphere', gloss=True), w=E((250, 210, 206)), G=E((90, 160, 80)), o=E((236, 140, 60)), y=E((250, 226, 120)))
    return kit(d, (60, 70, 130))

ITEMS = [('FRIED_CHICKEN', fried), ('SPICY_CHICKEN', spicy), ('SOY_CHICKEN', soy), ('DAKGANGJEONG', gangjeong), ('PICKLED_RADISH', radish),
         ('APPLE', apple), ('BANANA', banana), ('STRAWBERRY', strawberry), ('GRAPES', grapes), ('WATERMELON', watermelon), ('TANGERINE', tangerine), ('PEACH', peach),
         ('LOLLIPOP', lollipop), ('COTTON_CANDY', cotton), ('GUMMY_BEARS', gummy), ('STAR_CANDY', starcandy), ('DALGONA', dalgona), ('MINT_CANDY', mint),
         ('HAMBURGER', burger), ('DOUBLE_CHEESEBURGER', lambda: burger(True)), ('FRENCH_FRIES', fries), ('ONION_RINGS', onion), ('CHICKEN_NUGGETS', nuggets), ('MILKSHAKE', shake),
         ('ARMY_STEW_KIT', army), ('GAMBAS_KIT', gambas), ('CREAM_PASTA_KIT', pasta), ('MALATANG_KIT', malatang), ('STEAK_KIT', steak)]
if __name__ == '__main__':
    ims = []
    for n, f in ITEMS: im = f(); ims.append(im.crop(im.getbbox()))
    if 'write' in sys.argv:
        p = os.path.join(SPR, 'items.png'); old = Image.open(p).convert('RGBA'); im = Image.new('RGBA', (256, 59 * 16)); im.paste(old.crop((0, 0, 256, min(old.height, 57 * 16))), (0, 0))
        for i, a in enumerate(ims): im.paste(a, (i % 16 * 16, (57 + i // 16) * 16))
        im.save(p)
        for i, (n, _) in enumerate(ITEMS): print('	public static final int %-20s= MOD_MARKET+%d;' % (n, i))
        for (n, _), a in zip(ITEMS, ims): print('		assignItemRect(%s, %d, %d);' % (n, *a.size))
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            z = 6; o = Image.new('RGBA', (10 * 18 * z, 3 * 18 * z), (70, 66, 74, 255))
            for i, im in enumerate(ims): o.alpha_composite(im.resize((im.width * z, im.height * z), Image.NEAREST), (i % 10 * 18 * z + z, i // 10 * 18 * z + z))
            o.save(a); print(o.size)
