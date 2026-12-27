# 현대 도시 상점가 (12-27, 예전 공원 자리와 그 아래): 치킨집·과일가게·사탕가게·패스트푸드점·밀키트 가게의 집기·간판·바닥·점원
#   python3 market_art.py write            → modern_props.png 256~, modern_floors.png 32~, clerks.png 17~21줄
#   python3 market_art.py 확인.png          → 모아 보기
# 상품 그림은 market_items.py, 도시 바깥(광장·골목·간판 아치)은 ../city/city.py
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('art2', 'cinema'): sys.path.insert(0, os.path.join(HERE, '..', p))
os.chdir(os.path.join(HERE, '..', 'art2'))            # props2 등이 옆의 그림을 상대 경로로 읽음
from PIL import Image
from px import M, render, mix
import props2
from props2 import G, mats, on_floor, counter_grid, sign, clerk as mkclerk
ASSETS = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
ENV = os.path.join(ASSETS, 'environment', 'custom_tiles'); SPR = os.path.join(ASSETS, 'sprites')
E = lambda c, **k: M(c, 'even', edge=False, **k)

# ======================= 간판 =======================
SM = dict(i=M((255, 255, 255), 'even', lo=4, hi=5), y=M((250, 210, 90), 'flat', gloss=True), r=M((226, 54, 48), 'sphere', gloss=True),
          b=M((186, 104, 44), 'sphere', gloss=True), B=M((236, 176, 92), 'hcyl', gloss=True), g=M((96, 190, 84), 'even'), p=M((255, 140, 190), 'even', lo=4), c=M((120, 210, 240), 'even', lo=4))
def i_drum(g):                                   # 닭다리
    g.ell(9.5, 5.5, 3.2, 2.7, 'b'); g.put(6, 7, 'i'); g.put(5, 8, 'i'); g.put(4, 7, 'i'); g.put(5, 7, 'i'); g.put(4, 8, 'i')
def i_apple(g):
    g.ell(6.3, 6.4, 2.4, 2.4, 'r'); g.put(6, 3, 'g'); g.put(7, 3, 'g'); g.ell(11, 6.4, 2.2, 2.2, 'y'); g.put(11, 3, 'g')
def i_candy(g):
    g.ell(8, 5.8, 2.6, 2.4, 'p'); g.put(8, 5, 'i'); g.put(7, 6, 'i'); g.put(9, 6, 'i')
    for x, d in ((4, 1), (12, -1)): g.vl(x, 4, 7, 'c'); g.put(x + d, 5, 'c'); g.put(x + d, 6, 'c')
def i_burger(g):
    g.hl(5, 11, 3, 'B'); g.hl(4, 12, 4, 'B'); g.hl(4, 12, 5, 'g'); g.hl(4, 12, 6, 'b'); g.hl(4, 12, 7, 'y'); g.hl(4, 12, 8, 'B')
def i_pot(g):
    g.rect(5, 5, 11, 8, 'i'); g.put(4, 6, 'i'); g.put(12, 6, 'i'); g.hl(5, 11, 4, 'c'); g.put(8, 3, 'c'); g.put(6, 6, 'r'); g.put(8, 6, 'g'); g.put(10, 6, 'y')
SIGNS = [lambda: sign((196, 60, 34), i_drum, SM, trim=(250, 200, 80)), lambda: sign((56, 150, 70), i_apple, SM, trim=(240, 236, 210)),
         lambda: sign((238, 112, 168), i_candy, SM, trim=(255, 240, 246)), lambda: sign((206, 38, 44), i_burger, SM, trim=(250, 200, 60)),
         lambda: sign((40, 120, 128), i_pot, SM, trim=(220, 244, 240))]

# ======================= 치킨집 =======================
STEEL = M((186, 192, 204), 'flat', gloss=True); STEEL_D = M((120, 126, 140), 'flat'); BRN = M((186, 104, 44), 'sphere', gloss=True); BRN_L = M((226, 150, 70), 'even', edge=False)
def fryer():
    g = G(); g.rect(1, 3, 14, 14, 'S'); g.hl(1, 14, 3, 's'); g.rect(2, 4, 6, 7, 'O'); g.rect(9, 4, 13, 7, 'O')
    for x in (3, 5, 10, 12): g.put(x, 5, 'b')
    g.put(4, 6, 'b'); g.put(11, 6, 'n'); g.put(5, 4, 'n'); g.put(12, 4, 'n')
    g.vl(4, 0, 4, 'D'); g.vl(11, 0, 4, 'D'); g.hl(3, 5, 0, 'D'); g.hl(10, 12, 0, 'D')      # 튀김망 손잡이
    g.rect(3, 9, 5, 10, 'K'); g.rect(10, 9, 12, 10, 'K'); g.put(7, 9, 'R'); g.put(8, 9, 'G'); g.hl(2, 13, 12, 'd'); g.hl(1, 14, 15, 'K')
    g.outline(); return on_floor(render(g.art(), mats(S=STEEL, s=('S', 5), d=('S', 1), O=M((214, 160, 50), 'even', edge=False), n=BRN_L, b=E((178, 96, 40)),
                                K=M((40, 44, 54), 'even'), R=E((236, 70, 60)), G=E((90, 220, 120)))))
def chicken_case():
    g = G(); g.rect(1, 1, 14, 10, 'g'); g.hl(1, 14, 0, 'L'); g.hl(1, 14, 5, 'f'); g.hl(1, 14, 10, 'f')
    for x, y in ((2, 3), (5, 3), (8, 3), (11, 3), (3, 8), (6, 8), (9, 8), (12, 8)): g.ell(x + .9, y + .6, 1.5, 1.3, 'c' if (x + y) % 2 else 'C')
    g.rect(1, 11, 14, 14, 'R'); g.hl(1, 14, 12, 'Y'); g.hl(1, 14, 15, 'b'); g.outline()
    return on_floor(render(g.art(), mats(g=M((250, 214, 150), 'flat', edge=False), L=M((255, 240, 170), 'even', lo=5), c=BRN, C=M((214, 60, 36), 'sphere', gloss=True), R=M((170, 40, 30), 'flat', gloss=True), Y=E((250, 200, 80)))), shadow=False)
def wall_menu(bg, rows):
    g = G(); g.rect(0, 1, 15, 12, 'F'); g.rect(1, 2, 14, 11, 'P')
    for i, k in enumerate(rows):
        y = 3 + i * 3; g.rect(2, y, 4, y + 1, k); g.hl(6, 10, y, 'W'); g.put(12, y + 1, 'Y'); g.put(13, y + 1, 'Y'); g.hl(6, 8, y + 1, 'w')
    g.outline(); return on_floor(render(g.art(), mats(F=M((70, 50, 40), 'flat', gloss=True), P=M(bg, 'even', edge=False), W=E((255, 250, 236), lo=5), w=E((214, 200, 180)), Y=E((250, 210, 80)),
                                c=E((206, 120, 50)), r=E((216, 60, 40)), y=E((250, 196, 70)), G=E((110, 190, 90)))), shadow=False)
def soda_tower():
    g = counter_grid(); g.rect(3, 0, 12, 6, 'D'); g.rect(4, 1, 11, 2, 'L')
    for x, k in ((4, 'c'), (6, 'o'), (9, 'u'), (11, 'y')): g.put(x, 1, k); g.put(x, 2, k); g.vl(x, 4, 5, 'f')
    g.rect(1, 3, 2, 6, 'W'); g.hl(1, 2, 2, 'c'); g.outline()
    return on_floor(render(g.art(), mats(L=M((40, 60, 80), 'flat', edge=False), c=E((230, 60, 60)), o=E((250, 160, 60)), u=E((80, 200, 240)), y=E((250, 220, 80)))), shadow=False)
def _round(draw, top=(244, 242, 236)):
    g = G(); g.ell(7.5, 6.0, 7.2, 4.4, 't'); g.hl(2, 13, 10, 'u'); g.vl(7, 11, 12, 'D'); g.vl(8, 11, 12, 'D'); g.ell(7.5, 13.8, 3.6, 1.2, 'D'); ex = draw(g); g.outline()
    return on_floor(render(g.art(), mats(t=M(top, 'top', gloss=True), u=M(mix(top, (0, 0, 0), .25), 'even'), **ex)))
def chicken_table():
    def d(g):
        g.ell(6.5, 6, 4, 2.6, 'P')
        for x, y in ((5, 4), (7, 4), (4, 6), (6, 6), (8, 6)): g.ell(x + .5, y + .4, 1.3, 1.1, 'c')
        g.rect(11, 2, 12, 6, 'K'); g.hl(11, 12, 2, 'W'); g.rect(10, 7, 11, 8, 'w')
        return dict(P=M((220, 60, 50), 'top'), c=BRN, K=M((110, 50, 30), 'cyl', gloss=True), w=E((240, 244, 250)))
    return _round(d, (206, 150, 96))

# ======================= 패스트푸드점 =======================
RED = M((206, 40, 46), 'flat', gloss=True)
def grill():
    g = G(); g.rect(1, 3, 14, 14, 'S'); g.rect(1, 3, 14, 7, 'K'); g.hl(1, 14, 8, 's')
    for x in (3, 7, 11): g.ell(x + .5, 5.4, 1.8, 1.5, 'm')
    for x in (3, 8, 12): g.put(x, 2, 'v'); g.put(x - 1, 1, 'v'); g.put(x, 0, 'v')
    for x in (3, 7, 11): g.ell(x + .5, 11, 1.2, 1.2, 'D')
    g.hl(1, 14, 15, 'b'); g.outline(' v'); return on_floor(render(g.art(), mats(S=STEEL, s=('S', 5), K=M((58, 56, 64), 'even'), m=M((120, 62, 36), 'sphere', gloss=True), v=E((226, 230, 238)))))
def fry_station():
    g = G(); g.rect(1, 1, 14, 3, 'S'); g.hl(2, 13, 3, 'L'); g.vl(1, 4, 8, 'S'); g.vl(14, 4, 8, 'S'); g.rect(1, 9, 14, 14, 'S'); g.rect(2, 7, 13, 9, 'T')
    for x in (3, 6, 9, 12):
        g.vl(x - 1, 5, 6, 'y'); g.vl(x, 4, 6, 'y'); g.vl(x + 1, 5, 6, 'Y'); g.rect(x - 1, 7, x + 1, 9, 'R'); g.put(x, 8, 'Y')
    g.hl(2, 13, 12, 'd'); g.hl(1, 14, 15, 'b'); g.outline()
    return on_floor(render(g.art(), mats(S=STEEL, d=('S', 1), L=M((255, 190, 90), 'even', lo=5), T=STEEL_D, y=E((252, 214, 100)), Y=E((236, 180, 60)), R=E((214, 40, 46)))))
def burger_board(k):
    g = G(); g.rect(0, 0, 15, 12, 'F'); g.rect(1, 1, 14, 11, 'P')
    if k == 0:
        g.hl(3, 9, 3, 'B'); g.hl(2, 10, 4, 'B'); g.hl(2, 10, 5, 'g'); g.hl(2, 10, 6, 'm'); g.hl(2, 10, 7, 'y'); g.hl(2, 10, 8, 'B'); g.hl(3, 9, 9, 'B'); g.put(4, 3, 'W'); g.put(7, 3, 'W'); g.vl(12, 3, 4, 'W'); g.vl(12, 6, 9, 'y')
    else:
        g.rect(2, 5, 6, 9, 'R'); [g.vl(x, 2 + x % 2, 5, 'y') for x in range(2, 7)]; g.rect(9, 4, 12, 9, 'W'); g.hl(9, 12, 6, 'R'); g.hl(8, 13, 3, 'R'); g.vl(11, 1, 2, 'R')
    g.outline(); return on_floor(render(g.art(), mats(F=M((60, 30, 34), 'flat', gloss=True), P=M((255, 214, 110) if k == 0 else (236, 84, 70), 'even', edge=False, lo=4 if k == 0 else 3), B=M((224, 150, 70), 'hcyl', gloss=True),
                                g=E((110, 190, 80)), m=E((120, 62, 36)), y=E((250, 200, 60), lo=4), W=E((255, 255, 250), lo=5), R=E((200, 34, 42)))), shadow=False)
def burger_counter(reg=False):
    g = counter_grid()
    if reg: g.rect(3, 0, 11, 5, 'D'); g.rect(4, 1, 10, 4, 's'); g.hl(5, 9, 2, 'W'); g.rect(5, 3, 6, 3, 'y'); g.rect(8, 3, 9, 3, 'G')
    g.outline(); return on_floor(render(g.art(), mats(e=('T', 2), w=M((206, 40, 46), 'flat', gloss=True), d=E((250, 200, 60)), s=M((50, 70, 120), 'flat', edge=False), y=E((250, 200, 80)), G=E((240, 80, 90)))), shadow=False)
def tray_table():
    def d(g):
        g.rect(3, 4, 11, 8, 'P'); g.hl(4, 7, 4, 'B'); g.hl(4, 7, 5, 'm'); g.hl(4, 7, 6, 'B'); g.rect(8, 6, 9, 7, 'R'); g.put(8, 5, 'y'); g.put(9, 5, 'y'); g.rect(10, 2, 11, 5, 'W'); g.hl(10, 11, 3, 'R'); g.put(11, 1, 'R')
        return dict(P=E((236, 226, 206)), B=E((228, 156, 76)), m=E((120, 170, 70)), R=E((210, 40, 46)), y=E((252, 214, 100)))
    return _round(d, (250, 250, 248))
def red_chair(right):
    g = G(); bx = 3 if right else 10
    g.rect(bx, 1, bx + 2, 9, 'C'); g.rect(4, 7, 11, 10, 'S'); g.vl(4, 11, 14, 'f'); g.vl(11, 11, 14, 'f'); g.outline()
    return on_floor(render(g.art(), mats(C=RED, S=M((236, 74, 70), 'top', gloss=True))))
def tray_return():
    g = G(); g.rect(2, 2, 13, 14, 'W'); g.hl(2, 13, 2, 'R'); g.hl(2, 13, 3, 'R'); g.rect(4, 5, 11, 8, 'K'); g.hl(5, 10, 6, 'k'); g.rect(4, 0, 11, 1, 'B'); g.hl(4, 11, 0, 'y')
    g.put(7, 11, 'G'); g.put(8, 11, 'G'); g.put(7, 12, 'G'); g.hl(2, 13, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(R=RED, K=M((40, 40, 48), 'even'), B=E((160, 100, 60)), y=E((226, 170, 100)), G=E((80, 180, 100)))))

# ======================= 밀키트 가게 =======================
KIT = [(214, 66, 44), (250, 196, 80), (90, 170, 90), (240, 236, 226), (230, 130, 60), (150, 90, 170)]
def kit_fridge(seed):                            # 환하게 켜진 냉장고 — 칸마다 밀키트 상자 둘(흰 종이 상자에 음식 사진 창)
    g = G(); g.rect(1, 0, 14, 14, 'W'); g.hl(1, 14, 0, 'L'); g.rect(2, 1, 13, 13, 'g'); rnd = random.Random(seed); ex = {}
    for i, c in enumerate(KIT): ex['%d' % i] = E(c)
    for sy in (1, 5, 9):
        for x in (2, 8):
            a, b = rnd.sample('01234', 2); g.rect(x, sy + 1, x + 5, sy + 3, 'n'); g.hl(x + 1, x + 4, sy + 1, a); g.hl(x + 1, x + 4, sy + 2, a); g.put(x + 2, sy + 2, b); g.put(x + 3, sy + 1, b); g.vl(x + 5, sy + 1, sy + 3, 'm')
        g.hl(2, 13, sy + 4, 'f')
    g.hl(1, 14, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(L=M((150, 226, 240), 'even', lo=5), n=E((248, 246, 236)), m=E((190, 190, 186)), g=E((96, 150, 176)), **ex)))
def freezer(k):
    g = G(); x0, x1 = (1, 15) if k == 0 else (0, 14); g.rect(x0, 4, x1, 14, 'W'); g.rect(x0 + (k == 0), 4, x1 - (k == 1), 9, 'g'); rnd = random.Random(5 + k); ex = {}
    for i, c in enumerate(KIT): ex['%d' % i] = E(c)
    for x in range(x0 + 1, x1 - 1, 4):
        for y in (5, 8): g.rect(x, y, x + 2, y + 1, str(rnd.randrange(6)))
    g.hl(x0, x1, 3, 'c'); g.hl(x0, x1, 11, 'B'); g.hl(x0, x1, 15, 'b'); g.outline()
    if k == 0: [g.put(15, y, 'W' if y in (10, 12, 13, 14) else g.get(14, y)) for y in range(4, 15)]
    return on_floor(render(g.art(), mats(c=M((150, 160, 176), 'even', gloss=True), B=E((60, 150, 160)), g=M((206, 236, 250), 'even', edge=False), **ex)))
def sauce_shelf():
    g = G(); g.rect(1, 0, 14, 14, 'B'); g.vl(1, 0, 14, 'w'); g.vl(14, 0, 14, 'w'); g.hl(1, 14, 0, 'w'); rnd = random.Random(8); ex = {}
    for i, c in enumerate(((206, 52, 36), (236, 180, 60), (110, 70, 40), (110, 160, 70))): ex['%d' % i] = M(c, 'cyl', gloss=True)
    for sy in (1, 6, 11):
        for x in (2, 4, 6, 9, 11): c = str(rnd.randrange(4)); g.vl(x, sy + 1, sy + 2, c); g.vl(x + 1, sy + 1, sy + 2, c); g.put(x, sy, 'W')
        g.hl(2, 13, sy + 3, 'w')
    g.hl(1, 14, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(B=M((86, 70, 60), 'even'), **ex)))
def stove():
    g = counter_grid(); g.rect(2, 3, 13, 6, 'K'); g.ell(7.5, 3.4, 4.6, 2.2, 'P'); g.ell(7.5, 2.8, 3.4, 1.5, 'r'); g.put(6, 2, 'y'); g.put(8, 3, 'G'); g.put(9, 2, 'W'); g.put(2, 3, 'D'); g.put(13, 3, 'D'); g.put(6, 0, 'v'); g.put(9, 0, 'v')
    g.outline(' v'); return on_floor(render(g.art(), mats(e=('T', 2), K=M((46, 46, 54), 'even'), P=M((190, 196, 208), 'top', gloss=True), r=E((214, 70, 40)), y=E((250, 210, 90)), G=E((110, 190, 80)), v=E((230, 234, 242)), w=M((230, 236, 236), 'flat'), d=E((60, 150, 160)))), shadow=False)

# ======================= 과일가게 =======================
CRATE = M((206, 154, 92), 'flat', gloss=True)
def crate(fruit):
    """비스듬히 기운 나무 상자에 담긴 과일"""
    g = G(); g.rect(1, 5, 14, 13, 'C'); g.hl(1, 14, 10, 'c'); g.hl(1, 14, 13, 'c'); g.vl(2, 14, 15, 'C'); g.vl(13, 14, 15, 'C'); ex = {}
    P = [(3, 4), (6.5, 3.4), (10, 3.6), (13, 4.2), (4.6, 7), (8, 6.6), (11.6, 7)]
    if fruit in ('apple', 'orange', 'peach'):
        col = {'apple': (214, 44, 44), 'orange': (246, 148, 40), 'peach': (250, 176, 150)}[fruit]
        for i, (x, y) in enumerate(P): g.ell(x, y, 2.1, 2, 'F' if i % 2 else 'f')
        for i, (x, y) in enumerate(P): g.put(int(x), int(y) - 1, 'l' if fruit != 'orange' else 'w')
        ex = dict(F=M(col, 'sphere', gloss=True), f=M(mix(col, (255, 230, 120) if fruit != 'peach' else (236, 90, 100), .18), 'sphere', gloss=True), l=E((90, 150, 60)), w=E((255, 210, 130)))
    elif fruit == 'watermelon':
        for x, y in ((4, 4.4), (11, 4.4)): g.ell(x, y, 3.8, 3.8, 'F'); [g.vl(int(x) + d, int(y) - 2, int(y) + 2, 'l') for d in (-2, 0, 2)]
        g.hl(5, 10, 8, 'r'); g.hl(6, 9, 9, 'r'); g.put(7, 8, 'k'); g.put(9, 8, 'k'); ex = dict(F=M((70, 150, 66), 'sphere', gloss=True), l=E((36, 92, 48)), r=E((236, 70, 80)))
    elif fruit == 'grape':
        for cx, k in ((4, 'F'), (11, 'f')):
            for x, y in ((-2, 0), (0, 0), (2, 0), (-1, 2), (1, 2), (0, 4)): g.ell(cx + x + .5, 3 + y, 1.4, 1.3, k)
            g.put(cx, 0, 'l'); g.put(cx + 1, 1, 'l')
        ex = dict(F=M((120, 60, 160), 'sphere', gloss=True), f=M((150, 200, 90), 'sphere', gloss=True), l=E((90, 140, 60)))
    elif fruit == 'strawberry':
        for x in (3, 6, 9, 12):
            for y in (4, 7): g.rect(x - 1, y - 1, x + 1, y, 'F'); g.put(x, y + 1, 'F'); g.put(x, y - 2, 'l'); g.put(x - 1, y - 1, 'l') if y == 4 else None; g.put(x, y, 's')
        ex = dict(F=M((226, 44, 58), 'sphere', gloss=True), l=E((90, 170, 70)), s=E((255, 220, 140)))
    else:                                       # banana
        for x0, y0 in ((1, 1), (7, 2)):
            for j in range(3): [g.put(x0 + i + j, y0 + 1 + j + (i > 1) + (i > 4) * -0 + (2 if i in (2, 3, 4) else 0), 'F' if j % 2 == 0 else 'f') for i in range(6)]
            g.put(x0, y0, 't'); g.put(x0 + 1, y0, 't')
        ex = dict(F=M((250, 214, 70), 'hcyl', gloss=True), f=M((234, 184, 50), 'hcyl'), t=E((110, 80, 40)))
    g.outline(); return on_floor(render(g.art(), mats(C=CRATE, c=('C', 1), **ex)))
def fruit_scale():
    g = counter_grid(); g.rect(4, 4, 11, 6, 'S'); g.hl(3, 12, 3, 'f'); g.ell(6, 2, 1.7, 1.6, 'r'); g.ell(9.4, 2, 1.7, 1.6, 'o'); g.rect(6, 5, 9, 5, 'G'); g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), S=STEEL, r=M((214, 44, 44), 'sphere', gloss=True), o=M((246, 148, 40), 'sphere', gloss=True), G=E((120, 230, 130)))), shadow=False)

# ======================= 사탕가게 =======================
CAN = [(240, 80, 110), (250, 200, 70), (90, 200, 220), (150, 220, 110), (190, 130, 240), (255, 150, 60)]
CX = {str(i): M(c, 'sphere', gloss=True) for i, c in enumerate(CAN)}
def jar_shelf(seed):
    g = G(); g.rect(1, 0, 14, 14, 'B'); g.vl(1, 0, 14, 'P'); g.vl(14, 0, 14, 'P'); g.hl(1, 14, 0, 'P'); rnd = random.Random(seed)
    for sy in (1, 8):
        for x in (2, 6, 10):
            c = rnd.randrange(6); g.rect(x, sy + 2, x + 3 - (x == 10) + (x == 10), sy + 5, 'j'); g.hl(x + 1, x + 2, sy + 1, 'L')
            for k in range(8): g.put(x + k % 4, sy + 3 + k // 4 + (k % 3 == 0), str((c + (k % 3 == 1)) % 6))
        g.hl(2, 13, sy + 6, 'P')
    g.hl(1, 14, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(B=M((252, 224, 236), 'even'), P=M((240, 130, 180), 'flat', gloss=True), j=M((226, 244, 250), 'flat', gloss=True, edge=False), L=E((250, 250, 250), lo=4), **CX)))
def gumball():
    g = G(); g.ell(7.5, 5, 5, 5, 'j'); rnd = random.Random(3)
    for y in range(2, 9):
        for x in range(3, 13):
            if g.get(x, y) == 'j' and y > 3 and rnd.random() < .85: g.put(x, y, str(rnd.randrange(6)))
    g.hl(5, 10, 0, 'R'); g.rect(4, 10, 11, 12, 'R'); g.put(7, 11, 'f'); g.put(8, 11, 'f'); g.rect(5, 13, 10, 14, 'R'); g.hl(4, 11, 15, 'R'); g.outline()
    return on_floor(render(g.art(), mats(j=M((226, 244, 252), 'sphere', gloss=True, edge=False), R=RED, **{k: M(v.rgb, 'even', edge=False) for k, v in CX.items()})))
def lolly_stand():
    g = G(); g.rect(2, 11, 13, 14, 'W'); g.hl(2, 13, 12, 'p')
    for i, (x, y) in enumerate(((3, 4), (7.5, 2.4), (12, 4), (5.2, 7), (10, 7))): g.vl(int(x), int(y), 11, 's'); g.ell(x + .4, y + .4, 2.1, 2.1, str(i)); g.put(int(x), int(y), 'h')
    g.hl(2, 13, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(p=E((240, 130, 180)), s=E((250, 248, 240)), h=E((255, 255, 255), lo=5), **CX)))
def cotton_machine():
    g = G(); g.ell(8, 4, 4.4, 3.8, 'c'); g.ell(5.4, 5, 2.4, 2.2, 'c'); g.ell(11, 5, 2.2, 2, 'C'); g.vl(8, 6, 8, 's'); g.ell(7.5, 8.6, 6.4, 1.8, 'S'); g.rect(3, 10, 12, 14, 'P'); g.put(5, 12, 'y'); g.put(7, 12, 'y'); g.hl(3, 12, 15, 'b'); g.outline()
    return on_floor(render(g.art(), mats(c=M((255, 176, 212), 'sphere', gloss=True), C=M((170, 220, 250), 'sphere', gloss=True), s=E((250, 248, 240)), S=M((200, 206, 218), 'top', gloss=True), P=M((240, 120, 172), 'flat', gloss=True), y=E((250, 214, 90)))))
def choco_case():
    g = G(); g.rect(0, 2, 15, 11, 'g'); g.hl(0, 15, 2, 'L')
    for i, x in enumerate((1, 4, 7, 10, 13)): g.rect(x, 5, x + 1, 6, 'cwd'[i % 3]); g.rect(x, 8, x + 1, 9, 'dcw'[i % 3]); g.put(x, 5, 'r') if i % 2 else None
    g.hl(0, 15, 7, 'f'); g.hl(0, 15, 10, 'f'); g.rect(0, 11, 15, 14, 'P'); g.hl(0, 15, 15, 'b'); g.put(1, 4, 'h'); g.put(2, 3, 'h')
    return on_floor(render(g.art(), mats(L=M((255, 236, 244), 'even', gloss=True), c=M((120, 66, 40), 'sphere', gloss=True), w=M((250, 238, 214), 'sphere'), d=M((74, 40, 30), 'sphere', gloss=True), r=E((230, 60, 90)), P=M((240, 130, 180), 'flat', gloss=True))), shadow=False)
def candy_bins():
    g = G(); g.rect(1, 3, 14, 14, 'W'); rnd = random.Random(12)
    for y in (4, 9):
        for x in (2, 6, 10):
            c = rnd.randrange(6)
            for yy in range(y, y + 3):
                for xx in range(x, x + 4 if x == 10 else x + 3): g.put(xx, yy, str((c + ((xx + yy) % 2)) % 6))
        g.hl(1, 14, y + 4, 'p')
    g.hl(1, 14, 15, 'b'); g.outline(); return on_floor(render(g.art(), mats(p=E((240, 130, 180)), **{k: M(v.rgb, 'even', edge=False) for k, v in CX.items()})))
def pink_counter(reg=False):
    g = counter_grid()
    if reg: g.rect(3, 0, 11, 5, 'D'); g.rect(4, 1, 10, 4, 's'); g.hl(5, 9, 2, 'W'); g.put(12, 5, '0'); g.put(13, 5, '2'); g.put(13, 4, '1')
    g.outline(); return on_floor(render(g.art(), mats(e=('T', 2), w=M((240, 130, 180), 'flat', gloss=True), d=E((255, 236, 244)), s=M((120, 200, 230), 'flat', edge=False), **CX)), shadow=False)
def giant_lolly():
    g = G(); g.ell(7.5, 5.4, 5.6, 5.6, '0'); g.outline()
    for x, y in ((7, 5), (8, 5), (9, 6), (8, 7), (6, 7), (5, 5), (6, 3), (8, 2), (10, 3), (11, 5), (10, 8), (7, 9), (4, 8), (3, 5), (4, 3)): g.put(x, y, 'w')
    g.vl(7, 11, 14, 's'); g.vl(8, 11, 14, 's'); g.hl(5, 10, 15, 'b'); return on_floor(render(g.art(), mats(w=E((255, 250, 252), lo=4), s=E((250, 248, 240)), **CX)))

# 번호 = 256 + 차례 (ModernLevel.MARKET_KEYS 와 같은 차례)
PROPS = [*SIGNS,
         fryer, chicken_case, lambda: wall_menu((60, 44, 38), 'cry'), chicken_table, soda_tower,                            # 261~265
         grill, fry_station, lambda: burger_board(0), lambda: burger_board(1), tray_table, lambda: red_chair(True), lambda: red_chair(False), tray_return, burger_counter, lambda: burger_counter(True),   # 266~275
         lambda: kit_fridge(1), lambda: kit_fridge(7), lambda: freezer(0), lambda: freezer(1), sauce_shelf, stove,           # 276~281
         *[(lambda f=f: crate(f)) for f in ('apple', 'orange', 'watermelon', 'grape', 'strawberry', 'banana', 'peach')], fruit_scale,   # 282~289
         lambda: jar_shelf(2), lambda: jar_shelf(9), gumball, lolly_stand, cotton_machine, choco_case, candy_bins, pink_counter, lambda: pink_counter(True), giant_lolly]    # 290~299

# ======================= 바닥 (32 + 가게*2 + v) 과 문 앞 깔개 (48 + 가게) =======================
def tile(fn):
    im = Image.new('RGBA', (16, 16)); p = im.load()
    for y in range(16):
        for x in range(16): p[x, y] = tuple(max(0, min(255, int(v))) for v in fn(x, y)) + (255,)
    return im
R = random.Random(27)
def noise(c, a=3): d = R.randint(-a, a); return tuple(v + d for v in c)
def f_chicken(v):                                # 짙은 나무 마루에 밝은 마디
    def f(x, y):
        r = y // 4; b = [(134, 82, 50), (122, 74, 44), (144, 90, 56), (128, 78, 46)][(r + v * 2) % 4]; o = (r * 5 + v * 7) % 16
        if y % 4 == 3 or (x + o) % 16 == 0: b = mix(b, (60, 34, 20), .6)
        elif y % 4 == 0: b = mix(b, (190, 130, 84), .25)
        return noise(b)
    return tile(f)
def f_fruit(v):                                  # 초록·크림 큰 네모 타일
    def f(x, y):
        c = (236, 232, 212) if v == 0 else (176, 206, 150)
        if x == 15 or y == 15: c = mix(c, (120, 130, 100), .5)
        if x == 0 or y == 0: c = mix(c, (255, 255, 245), .5)
        return noise(c, 2)
    return tile(f)
def f_candy(v):                                  # 분홍·흰 바둑판
    def f(x, y):
        a = ((x // 8) + (y // 8) + v) % 2; c = (255, 214, 230) if a else (255, 246, 250)
        if x % 8 == 7 or y % 8 == 7: c = mix(c, (236, 160, 190), .45)
        return noise(c, 2)
    return tile(f)
def f_burger(v):                                 # 검정·흰 바둑판 (옛 햄버거 가게)
    def f(x, y):
        a = ((x // 8) + (y // 8) + v) % 2; c = (238, 236, 230) if a else (72, 66, 72)
        if x % 8 == 0 or y % 8 == 0: c = mix(c, (255, 255, 255), .22)
        return noise(c, 2)
    return tile(f)
def f_kit(v):                                    # 밝은 회색 타일에 가는 민트 줄
    def f(x, y):
        c = (224, 230, 230) if v == 0 else (212, 222, 222)
        if x == 15 or y == 15: c = (176, 190, 192)
        if y == 7 and v == 1: c = (120, 196, 190)
        return noise(c, 2)
    return tile(f)
def mat(c, trim):
    def f(x, y):
        if x in (0, 15) or y in (0, 15): return trim
        return noise(mix(c, (0, 0, 0), .12) if (x + y) % 2 else c, 3)
    return tile(f)
FLOORS = {}
for i, fn in enumerate((f_chicken, f_fruit, f_candy, f_burger, f_kit)):
    for v in (0, 1): FLOORS[32 + i * 2 + v] = fn(v)
for i, (c, t) in enumerate((((170, 50, 34), (250, 200, 80)), ((56, 130, 64), (230, 226, 200)), ((236, 110, 166), (255, 236, 244)), ((200, 38, 44), (250, 200, 60)), ((40, 116, 124), (214, 240, 236)))): FLOORS[48 + i] = mat(c, t)

# ======================= 점원 (clerks.png 17~21줄) =======================
P_ = M((60, 62, 78), 'flat'); O_ = M((46, 40, 46), 'even'); W_ = M((250, 250, 246), 'flat')
STAFF = [
    ("""
....kkkkkk....
...kRRRRRRk...
..kRRRyyRRRk..
..kYYYYYYYYk..
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kWWWWWWWWk..
.kWRRRRRRRRWk.
.ksRRRyyRRRsk.
..kRRRRRRRRk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(R=M((196, 54, 34), 'flat', gloss=True), Y=M((250, 200, 80), 'even'), y=M((250, 214, 110), 'even'), H=M((52, 40, 38), 'flat'), W=W_, P=P_, O=O_)),
    ("""
....kkkkkk....
...kTTTTTTk...
.kTTTTTTTTTTk.
..kGgGGgGGgk..
..kHssssssHk..
..kHeesseeHk..
..kssssssssk..
...kssmmssk...
..kCCCCCCCCk..
.kCGGGGGGGGCk.
.ksGGGrGGGGsk.
..kGGGGGGGGk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(T=M((226, 190, 116), 'flat', gloss=True), G=M((64, 150, 74), 'flat', gloss=True), g=M((44, 112, 56), 'even'), H=M((150, 150, 158), 'flat'), C=M((244, 226, 170), 'flat'), r=E((226, 50, 50)), P=P_, O=O_)),
    ("""
...kk....kk...
..kVVkkkkVVk..
..kVPPPPPPVk..
...kPPPPPPk...
..kPPssssPPk..
.kPPeesseePPk.
.kPPssssssPPk.
..kPssmmssPk..
..kwwwwwwwwk..
.kwpppppppwwk.
.kspppwwpppsk.
..kppppppppk..
...kLLkkLLk...
...kOOk.kOOk..
""", dict(V=M((120, 210, 240), 'sphere', gloss=True), P=M((250, 156, 196), 'flat', gloss=True), w=M((255, 250, 252), 'flat'), p=M((244, 120, 172), 'flat', gloss=True), L=M((250, 236, 242), 'flat'), O=M((220, 80, 130), 'even'))),
    ("""
....kkkkkk....
...kWRRRRWk...
..kWWRRRRWWk..
.kRRRRRRRRRk..
..kHssssssHk..
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kRRRRRRRRk..
.kRRWWyyWWRRk.
.ksRWWWWWWRsk.
..kRRRRRRRRk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(R=M((210, 40, 46), 'flat', gloss=True), W=M((250, 250, 246), 'flat', gloss=True), y=E((250, 204, 60)), H=M((206, 150, 74), 'flat', gloss=True), P=M((44, 44, 56), 'flat'), O=O_)),
    ("""
....kkkkkk....
...kWWWWWWk...
..kWWWWWWWWk..
...kWWWWWWk...
..kHssssssHk..
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kTTTTTTTTk..
.kTTWWWWWWTTk.
.ksTWWtWWWTsk.
..kTWWWWWWTk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(W=M((252, 252, 250), 'flat', gloss=True), T=M((56, 146, 154), 'flat', gloss=True), t=E((240, 110, 60)), H=M((86, 58, 44), 'flat'), P=P_, O=O_)),
]

if __name__ == '__main__':
    props = [f() for f in PROPS]; print('props', 256, '~', 255 + len(props))
    if 'write' in sys.argv:
        old = Image.open(os.path.join(ENV, 'modern_props.png')).convert('RGBA'); im = Image.new('RGBA', (256, 512)); im.paste(old.crop((0, 0, 256, 256)), (0, 0))
        for i, p in enumerate(props): im.paste(p, ((256 + i) % 16 * 16, (256 + i) // 16 * 16))
        im.save(os.path.join(ENV, 'modern_props.png'))
        old = Image.open(os.path.join(ENV, 'modern_floors.png')).convert('RGBA'); im = Image.new('RGBA', (256, 64)); im.paste(old.crop((0, 0, 256, 32)), (0, 0))
        for i, p in FLOORS.items(): im.paste(p, (i % 16 * 16, i // 16 * 16))
        im.save(os.path.join(ENV, 'modern_floors.png'))
        old = Image.open(os.path.join(SPR, 'clerks.png')).convert('RGBA'); im = Image.new('RGBA', (28, (17 + len(STAFF)) * 14)); im.paste(old.crop((0, 0, 28, 17 * 14)), (0, 0))
        for r, (art, ex) in enumerate(STAFF):
            for k, bl in enumerate((True, False)):
                a = mkclerk(art, ex, bl); assert a.size == (14, 14), (r, a.size); im.paste(a, (k * 14, (17 + r) * 14))
        im.save(os.path.join(SPR, 'clerks.png'))
    for a in sys.argv[1:]:
        if not a.endswith('.png'): continue
        z = 5; cols = 12; rows = (len(props) + cols - 1) // cols; o = Image.new('RGBA', (cols * 18 * z, (rows * 18 + 42) * z), (120, 114, 110, 255))
        for i, p in enumerate(props): o.alpha_composite(p.resize((16 * z, 16 * z), Image.NEAREST), (i % cols * 18 * z + z, i // cols * 18 * z + z))
        for i, (k, p) in enumerate(FLOORS.items()): o.alpha_composite(p.resize((16 * z, 16 * z), Image.NEAREST), (i % 15 * 14 * z, (rows * 18 + 2) * z))
        for i, (art, ex) in enumerate(STAFF): o.alpha_composite(mkclerk(art, ex, False).resize((14 * z, 14 * z), Image.NEAREST), (i * 18 * z + z, (rows * 18 + 22) * z))
        o.save(a); print(o.size)
