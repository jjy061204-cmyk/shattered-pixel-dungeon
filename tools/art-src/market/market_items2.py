# 현대 도시 음식 60종 추가 (12-28, 사용자 요청: 음식 가게마다 다섯 가지씩) — items.png 60~63줄
#   python3 market_items2.py [write] [확인.png]     그림만. 코드·문구는 gen_foods2.py (표도 거기 있음)
import os, sys
from market_items import *
from market_items import SPR
def grid(rows, m, dy=0):
    g = G()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c not in ' .': g.put(x, y + dy, c)
    return R_(g, m)
CREAM = M((255, 250, 234), 'sphere', gloss=True); GOLD = M((226, 158, 70), 'sphere', gloss=True); STICK = E((232, 206, 156)); LEAF = M((104, 184, 76), 'even'); SES = E((255, 238, 200), lo=5)

# ── 편의점
def gimbap():
    g = G()
    def cut(cx, cy, r):
        g.ell(cx, cy, r, r, 'n'); g.ell(cx, cy, r - 1.1, r - 1.1, 'w'); x, y = int(cx), int(cy); pts(g, 'o', (x, y), (x - 1, y)); pts(g, 'y', (x, y - 1)); pts(g, 'G', (x - 1, y - 1), (x, y + 1)); g.put(x - 1, y + 1, 'p'); g.put(x + 1, y, 'p')
    cut(10.6, 5.6, 4.6); g.ell(5.4, 9.6, 5.5, 5.5, '.'); cut(5.4, 9.8, 4.8); return R_(g, dict(n=M((40, 52, 48), 'even'), w=M((250, 248, 238), 'sphere', gloss=True), o=E((240, 140, 50)), y=E((252, 214, 80)), G=E((90, 170, 70)), p=E((222, 110, 110))))
def eggsand():
    g = G()
    for y in range(2, 9): k = int((y - 2) * 1.05); g.hl(8 - k, 7 + k, y, 'b')
    for y in range(4, 8): k = int((y - 4) * 1.05); g.hl(8 - k, 7 + k, y + 1, 'w')
    g.hl(1, 14, 9, 'y'); g.hl(1, 14, 10, 'y'); pts(g, 'w', (4, 9), (9, 10), (12, 9)); g.hl(1, 14, 11, 'g'); g.rect(1, 12, 14, 13, 'b'); return R_(g, dict(b=M((236, 196, 128), 'flat', gloss=True), w=M((255, 246, 224), 'even', gloss=True), y=M((255, 220, 100), 'hcyl', gloss=True), g=M((120, 196, 80), 'even')))
def hoppang():
    g = G(); g.ell(7.6, 8.4, 6.6, 5.6, 'w'); pts(g, 'd', (7, 4), (8, 5), (6, 5), (9, 4), (5, 6), (10, 6)); g.ell(12.4, 6.4, 3, 3, '.'); g.ell(11.6, 7, 2.2, 2.2, 'r'); g.hl(3, 12, 13, 'p'); pts(g, 's', (4, 1), (9, 1), (8, 2)); return R_(g, dict(w=M((252, 248, 238), 'sphere', gloss=True), d=E((222, 210, 194)), r=M((130, 60, 56), 'sphere'), p=E((206, 224, 236)), s=E((230, 238, 246))), )
def bakedeggs():
    g = G(); g.ell(10.4, 6, 3.9, 4.6, 'b'); g.ell(5.2, 9, 4.6, 5.2, 'e'); g.ell(5.2, 9.8, 2.6, 2.9, 'y'); pts(g, 'h', (9, 3), (9, 4), (3, 6)); pts(g, 'c', (12, 6), (11, 8), (12, 4)); return R_(g, dict(b=M((176, 112, 70), 'sphere', gloss=True), e=M((222, 176, 122), 'sphere', gloss=True), y=M((250, 196, 70), 'sphere', gloss=True), h=E((255, 236, 210), lo=5), c=E((140, 82, 50))))
def icebar():
    g = G(); g.rect(4, 2, 11, 10, 'm'); g.hl(5, 10, 1, 'm'); g.vl(6, 3, 8, 'l'); g.vl(9, 3, 8, 'l'); pts(g, '.', (11, 1), (11, 2), (10, 1), (11, 3), (10, 2)); pts(g, 'w', (9, 2), (10, 3), (9, 1), (10, 4)); g.rect(7, 11, 8, 14, 's'); return R_(g, dict(m=M((150, 220, 150), 'cyl', gloss=True), l=E((112, 192, 122)), w=E((244, 255, 240), lo=5), s=STICK))
# ── 카페
def cup(liq, foam, extra=None, glass=(226, 238, 246), lid=True, **m):
    g = G()
    for y in range(4, 15): k = (y - 4) // 4; g.hl(3 + k, 12 - k, y, 'c')
    g.hl(3, 12, 4, 'f'); g.hl(3, 12, 5, 'f')
    if lid: g.hl(2, 13, 3, 'j'); g.hl(4, 11, 2, 'j')
    g.vl(4, 6, 10, 'h'); g.vl(10, 0, 3, 's')
    if extra: extra(g)
    return R_(g, dict(c=M(liq, 'cyl', gloss=True), f=M(foam, 'hcyl', gloss=True), j=M(glass, 'hcyl', gloss=True), h=E(mix(liq, (255, 255, 255), .6), lo=5), s=E((90, 170, 110)), **m))
def matcha(): return cup((134, 184, 92), (246, 250, 232), lambda g: (pts(g, 'g', (5, 5), (8, 5), (10, 4)), g.hl(5, 9, 12, 'g')), g=E((104, 156, 66)))
def lemonade():
    def d(g): g.ell(11.4, 4.2, 3.6, 3.6, 'y'); g.ell(11.4, 4.2, 2.4, 2.4, 'w'); pts(g, 'y', (11, 4), (10, 3), (12, 5), (12, 3), (10, 5)); pts(g, 'i', (6, 7), (7, 8), (9, 10), (6, 11)); pts(g, 'g', (4, 3), (5, 3), (5, 2), (6, 3))
    return cup((255, 226, 104), (255, 246, 196), d, lid=False, y=E((250, 206, 50)), w=E((255, 250, 206), lo=5), i=E((255, 252, 232), lo=5), g=LEAF)
def cheesecake():
    g = G()
    for y in range(3, 8): g.hl(max(1, 12 - (y - 3) * 3), 14, y, 't')
    g.hl(1, 14, 7, 't'); g.rect(1, 8, 14, 11, 'c'); g.hl(1, 14, 12, 'b'); g.hl(1, 14, 13, 'b'); pts(g, 'r', (11, 3), (12, 3), (11, 4), (12, 4), (10, 5)); g.put(12, 2, 'g'); return R_(g, dict(t=M((244, 190, 104), 'flat', gloss=True), c=M((255, 240, 186), 'flat', gloss=True), b=M((180, 116, 62), 'even'), r=M((226, 44, 60), 'sphere', gloss=True), g=LEAF))
def scone():
    g = G()
    for y, (a, b) in enumerate(((6, 9), (5, 11), (4, 12), (3, 12), (2, 13), (2, 14), (1, 14), (1, 14), (2, 13))): g.hl(a, b, 4 + y, 's')
    pts(g, 'c', (4, 9), (6, 9), (8, 10), (10, 9), (12, 9), (5, 10), (9, 9)); pts(g, 'r', (7, 6), (10, 7), (5, 8), (11, 11), (4, 11)); pts(g, 'h', (7, 4), (6, 5), (9, 5)); return R_(g, dict(s=M((232, 178, 98), 'sphere', gloss=True), c=E((190, 128, 60)), r=E((96, 44, 60)), h=E((255, 236, 186), lo=5)))
def tiramisu():
    g = G(); g.rect(2, 4, 13, 13, 'g'); g.rect(2, 4, 13, 5, 'k2'[1]); g.rect(2, 6, 13, 7, 'c'); g.rect(2, 8, 13, 9, 'b'); g.rect(2, 10, 13, 11, 'c'); g.rect(2, 12, 13, 13, 'b'); g.hl(1, 14, 3, 'j'); pts(g, '3', (4, 4), (7, 5), (10, 4), (12, 5)); g.vl(3, 6, 12, 'h')
    return R_(g, {'g': GOLD, '2': M((104, 62, 40), 'even'), 'c': M((255, 244, 214), 'hcyl', gloss=True), 'b': M((172, 112, 62), 'hcyl'), 'j': M((226, 238, 246), 'hcyl', gloss=True), '3': E((146, 94, 62)), 'h': E((255, 255, 250), lo=5)})
# ── 떡볶이 노점
def mandu():
    g = G()
    def one(ox, oy, c):
        for y, (a, b) in enumerate(((3, 6), (1, 8), (0, 9), (0, 9), (1, 8))): g.hl(ox + a, ox + b, oy + y, c)
        pts(g, 'd', (ox + 2, oy + 1), (ox + 4, oy), (ox + 6, oy + 1), (ox + 3, oy + 2), (ox + 5, oy + 2), (ox + 7, oy + 2)); g.hl(ox + 2, ox + 7, oy + 4, 'e')
    one(5, 2, 'm'); one(1, 8, 'm'); return R_(g, dict(m=M((246, 206, 134), 'sphere', gloss=True), d=E((206, 146, 76)), e=E((184, 110, 48))))
def roll2(col, core, end, batter=None):
    g = G()
    for oy, ox in ((2, 3), (8, 1)):
        g.rect(ox + 2, oy, ox + 11, oy + 4, 'c'); g.ell(ox + 2, oy + 2.5, 2.4, 2.7, 'e'); g.ell(ox + 2, oy + 2.5, 1.4, 1.6, 'i'); pts(g, 'h', (ox + 5, oy), (ox + 8, oy + 1), (ox + 10, oy)); pts(g, 'd', (ox + 6, oy + 3), (ox + 9, oy + 4), (ox + 11, oy + 2))
    return R_(g, dict(c=M(col, 'hcyl', gloss=True), e=M(end, 'even'), i=M(core, 'even', gloss=True), h=E(mix(col, (255, 246, 210), .5)), d=E(mix(col, (90, 40, 10), .35))))
def gimmari(): return roll2((232, 170, 82), (250, 246, 232), (50, 66, 54))
def squidfry():
    g = G()
    for k, (x, y, n) in enumerate(((2, 1, 11), (6, 0, 12), (10, 2, 11))):
        for i in range(n): d = (0, 0, 1, 1, 1, 0, 0)[(i + k * 2) % 7]; g.hl(x + d, x + d + 2, y + i, 'c')
        g.hl(x + 1, x + 2, y, 'w'); pts(g, 'h', (x + 1, y + 3), (x + 1, y + 7)); pts(g, 'd', (x + 2, y + 5), (x + 1, y + 9))
    for y in range(9, 15): k = (y - 9) // 3; g.hl(1 + k, 14 - k, y, 'P')
    [g.vl(x, 10, 14, 'r') for x in (4, 8, 12)]; return R_(g, dict(c=M((236, 176, 84), 'cyl', gloss=True), w=E((255, 246, 238), lo=5), h=E((255, 228, 160)), d=E((190, 118, 46)), P=M((250, 244, 230), 'flat', gloss=True), r=E((120, 160, 210))))
def bowl(draw, rim, body, **m):
    g = G(); g.ell(7.6, 6.6, 7, 3.8, 'R'); g.ell(7.6, 6.6, 6, 3, 's')
    for y in range(8, 14): k = (y - 8); g.hl(1 + k * k // 7 + (k > 1), 14 - k * k // 7 - (k > 1), y, 'B')
    g.ell(7.6, 6.6, 6, 3, 's'); draw(g); return R_(g, dict(R=M(rim, 'hcyl', gloss=True), B=M(body, 'cyl', gloss=True), **m))
def rabokki():
    def d(g): [g.put(x, y, 'n') for x, y in ((3, 6), (4, 5), (5, 6), (6, 5), (7, 6), (8, 5), (4, 7), (6, 7), (8, 7), (9, 6), (5, 8), (7, 8))]; g.ell(11, 6.4, 2, 1.9, 'w'); g.put(10, 6, 'y'); g.put(11, 6, 'y'); pts(g, 'r', (6, 4), (9, 8)); pts(g, 'g', (7, 4), (4, 8))
    return bowl(d, (244, 240, 230), (90, 150, 110), s=E((214, 48, 30)), n=E((255, 206, 96)), w=E((255, 252, 244), lo=5), y=E((252, 190, 50)), r=E((255, 120, 70)), g=E((110, 180, 70)))
def minigimbap():
    g = G()
    for i, (x, y) in enumerate(((2, 9), (4, 6), (6, 3))):
        g.rect(x + 1, y, x + 8, y + 2, 'n'); g.vl(x, y, y + 2, 'w'); g.put(x, y + 1, 'oyG'[i]); pts(g, 's', (x + 3, y), (x + 6, y + 1), (x + 5, y)); g.put(x + 8, y + 1, 'l')
    g.hl(1, 14, 13, 'p'); g.hl(2, 13, 12, 'p'); return R_(g, dict(n=M((44, 60, 52), 'hcyl', gloss=True), w=E((252, 250, 240), lo=5), o=E((240, 140, 50)), y=E((252, 210, 80)), G=E((90, 170, 70)), s=SES, l=E((90, 120, 100)), p=M((244, 236, 214), 'even')))
# ── 붕어빵 노점
def fishbread():
    return grid(('................', '.....eee........', '...eessseee...e.', '..essssssssee.ee', '.eskssfssfssseee', '.essssfssfssssee', 'cesssfssfssssse.', 'ccsssfssfsssseee', '.cessfssfssse.ee', '.c.eesssssee...e', 'cc...eeeee......', 'c...............'),
                dict(e=M((240, 190, 104), 'flat', gloss=True), s=M((252, 214, 130), 'sphere', gloss=True), k=E((90, 56, 36)), f=E((222, 160, 76)), c=E((255, 244, 170), lo=4)), 2)
def walnut():
    g = G()
    for cx, cy in ((4.6, 9.6), (11, 10), (7.8, 5)):
        g.ell(cx, cy, 3.9, 3.7, 'w'); x, y = int(cx), int(cy); pts(g, 'd', (x, y - 3), (x, y - 1), (x, y + 1), (x - 2, y), (x + 2, y - 1), (x - 2, y - 2), (x + 2, y + 1), (x, y + 2)); pts(g, 'h', (x - 1, y - 2))
    return R_(g, dict(w=M((212, 142, 70), 'sphere', gloss=True), d=E((152, 88, 38)), h=E((255, 220, 150), lo=5)))
def flowerbread():
    g = G()
    def fl(cx, cy, r, c, i):
        import math
        for k in range(8): a = k * math.pi / 4; g.ell(cx + math.cos(a) * r * .68, cy + math.sin(a) * r * .68, r * .42, r * .42, c)
        g.ell(cx, cy, r * .72, r * .72, c); g.ell(cx, cy, r * .36, r * .36, i)
        for k in range(8): a = k * math.pi / 4 + .39; g.put(int(cx + math.cos(a) * r * .66), int(cy + math.sin(a) * r * .66), 'd')
    fl(10, 5.4, 5.2, 'q', 'i'); fl(6, 9.6, 5.8, 'p', 'i'); return R_(g, dict(p=M((240, 184, 98), 'sphere', gloss=True), q=M((224, 164, 80), 'sphere', gloss=True), i=E((190, 118, 48)), d=E((186, 118, 50))))
def peanutbread():
    g = G()
    for ox, oy in ((5, 1), (1, 7)):
        g.ell(ox + 2.8, oy + 3.6, 2.9, 2.9, 'p'); g.ell(ox + 7.4, oy + 3, 2.7, 2.7, 'p'); g.rect(ox + 3, oy + 2, ox + 7, oy + 4, 'p'); pts(g, 'd', (ox + 2, oy + 3), (ox + 4, oy + 4), (ox + 7, oy + 2), (ox + 8, oy + 4), (ox + 5, oy + 3)); pts(g, 'h', (ox + 2, oy + 2), (ox + 7, oy + 1))
    return R_(g, dict(p=M((236, 180, 96), 'sphere', gloss=True), d=E((184, 116, 52)), h=E((255, 236, 180), lo=5)))
def seedhotteok():
    g = G(); g.ell(7.6, 6.2, 6.4, 5.2, 'h'); g.ell(7.6, 4.2, 4.8, 2.2, 'c'); pts(g, 'g', (4, 4), (8, 3), (10, 4)); pts(g, 'w', (6, 3), (9, 5), (5, 5)); pts(g, 'n', (7, 4), (7, 5), (10, 3)); pts(g, 'd', (3, 7), (12, 7), (6, 9), (10, 8))
    for y in range(8, 15): k = (y - 8) // 3; g.hl(3 + k, 12 - k, y, 'P')
    g.hl(4, 11, 11, 'r'); return R_(g, dict(h=M((226, 148, 62), 'sphere', gloss=True), c=E((140, 74, 30)), g=E((140, 190, 90)), w=E((255, 244, 214), lo=5), n=E((200, 140, 80)), d=E((176, 100, 36)), P=M((250, 244, 230), 'flat', gloss=True), r=E((224, 90, 60))))
# ── 꼬치 노점
def skewer(draw, **m):
    g = G()
    for i in range(14): g.put(1 + i, 14 - i, 's')
    draw(g); return R_(g, dict(s=STICK, **m))
def blobs(g, cs, r=2.3, at=((4.4, 11.4), (7.5, 8.4), (10.6, 5.4))): [g.ell(x + .3, y + .3, r, r, c) for (x, y), c in zip(at, cs)]
def tteokskewer(): return skewer(lambda g: ([[(g.put(x + a, y + a, 't'), g.put(x + a + 1, y + a, 't'), g.put(x + a, y + a + 1, 't')) for a in range(-2, 3)] for x, y in ((4, 11), (7, 8), (10, 5))], pts(g, 'w', (3, 10), (6, 7), (9, 4), (8, 9))), t=M((224, 64, 34), 'sphere', gloss=True), w=SES)
def lamb(): return skewer(lambda g: (blobs(g, 'mfmfm', 2, ((3.6, 12), (5.8, 9.8), (7.8, 7.8), (9.8, 5.8), (12, 3.8))), pts(g, 'r', (3, 11), (7, 7), (8, 9), (12, 3), (11, 5)), pts(g, 'c', (4, 13), (8, 7), (11, 3))), m=M((150, 78, 46), 'sphere', gloss=True), f=M((236, 200, 150), 'sphere', gloss=True), r=E((226, 70, 40)), c=E((90, 40, 26)))
def heart(): return skewer(lambda g: ([(g.rect(x - 1, y - 1, x + 1, y, 'h'), g.put(x, y + 1, 'h'), g.put(x + 1, y + 1, 'h'), g.put(x + 2, y, 'h'), g.put(x - 1, y - 1, 'l')) for x, y in ((3, 11), (6, 9), (8, 6), (11, 4))]), h=M((140, 54, 50), 'sphere', gloss=True), l=E((240, 150, 120)))
def shrimpskewer():
    def d(g):
        for x, y in ((4, 10), (9, 5)):
            g.ell(x + .5, y + .5, 3.2, 3.2, 'p'); pts(g, '.', (x + 1, y + 1), (x + 2, y + 2), (x + 2, y + 1), (x + 1, y + 2), (x + 3, y + 2), (x + 2, y + 3)); pts(g, 'o', (x - 1, y - 2), (x - 2, y), (x - 1, y + 2), (x + 1, y - 2)); pts(g, 'r', (x + 3, y), (x + 4, y - 1), (x + 4, y))
    return skewer(d, p=M((255, 156, 116), 'sphere', gloss=True), o=E((226, 96, 60)), r=E((214, 60, 40)))
def porkskewer(): return skewer(lambda g: (blobs(g, 'pGpGp', 2.1, ((3.4, 12), (5.6, 9.8), (7.8, 7.8), (9.8, 5.8), (12, 3.6))), pts(g, 'w', (5, 10), (10, 5), (4, 12), (8, 8), (12, 3)), pts(g, 'd', (3, 12), (7, 7), (11, 3))), p=M((222, 122, 92), 'sphere', gloss=True), G=M((120, 190, 84), 'sphere', gloss=True), w=E((255, 240, 222), lo=5), d=E((160, 70, 44)))
# ── 군고구마 노점
def corn():
    g = G()
    for i in range(0, 20):
        t = i / 19; x = 3.6 + 8.6 * t; y = 11.8 - 8.6 * t; r = 2.9 - 1.3 * max(0, t - .5) * 2; g.ell(x, y, r, r, 'y')
    [g.put(x, y, 'd') for x in range(16) for y in range(16) if g.get(x, y) == 'y' and (x + y) % 2 == 0 and (x - y) % 3 == 0]; pts(g, 'b', (6, 9), (9, 7), (10, 4), (8, 6)); pts(g, 'h', (5, 8), (7, 6), (9, 4))
    pts(g, 'g', (1, 12), (1, 13), (2, 13), (2, 14), (3, 14), (1, 11), (4, 14), (2, 12), (3, 13), (5, 13), (1, 10), (0, 11), (6, 13)); return R_(g, dict(y=M((255, 210, 70), 'sphere', gloss=True), d=E((226, 160, 40)), b=E((130, 74, 30)), h=E((255, 248, 190), lo=5), g=M((116, 180, 76), 'even', gloss=True)))
def butterpotato():
    g = G(); blobs(g, 'ppp', 3.1, ((4, 6.6), (11, 6.4), (7.6, 4.6))); g.rect(7, 3, 9, 4, 'b'); pts(g, 'G', (4, 5), (11, 5), (6, 7), (10, 7)); pts(g, 'd', (2, 7), (12, 7), (5, 8))
    for y in range(8, 15): k = (y - 8) // 3; g.hl(2 + k, 13 - k, y, 'P')
    [g.vl(x, 9, 13, 'r') for x in (4, 7, 10)]; return R_(g, dict(p=M((240, 200, 116), 'sphere', gloss=True), b=M((255, 240, 130), 'even', gloss=True), G=E((90, 160, 66)), d=E((190, 130, 60)), P=M((250, 244, 230), 'flat', gloss=True), r=E((222, 120, 60))))
def garaetteok():
    g = G()
    for i in range(14): g.put(1 + i, 14 - i, 's')
    for i in range(17): t = i / 16; g.ell(4 + 7.6 * t, 11.4 - 7.6 * t, 2.7, 2.7, 'w')
    for x, y in ((4, 10), (6, 8), (8, 6), (10, 4)): pts(g, 'b', (x, y), (x + 1, y + 1), (x + 2, y + 2))
    pts(g, 'y', (3, 12), (7, 10), (11, 6)); return R_(g, dict(s=STICK, w=M((252, 248, 236), 'sphere', gloss=True), b=E((196, 134, 70)), y=E((250, 200, 90))))
def jwipo():
    g = G(); g.ell(7.2, 7.4, 6, 5.4, 'f'); g.rect(12, 6, 14, 8, 'f'); pts(g, 'f', (14, 5), (14, 9), (6, 2), (7, 1), (6, 13)); [pts(g, 'd', (x, y), (x + 1, y - 1), (x + 2, y - 2)) for x, y in ((3, 7), (5, 9), (7, 11), (6, 6), (9, 8))]; pts(g, 'h', (4, 4), (5, 3)); pts(g, 'n', (3, 10), (11, 4)); return R_(g, dict(f=M((238, 186, 120), 'flat', gloss=True), d=E((186, 112, 58)), h=E((255, 236, 196), lo=5), n=E((160, 90, 44))))
def ginkgo():
    g = G()
    for ox in (0, 5):
        for i in range(10): g.put(1 + i + ox, 14 - i - (0 if ox == 0 else 1), 's')
        for j, (x, y) in enumerate(((3, 11), (5.4, 8.6), (7.8, 6.2))): g.ell(x + ox * .95 + .5, y - (ox > 0) + .5, 1.9, 1.8, 'gG'[j % 2]); g.put(int(x + ox * .95), int(y - (ox > 0)), 'h')
    return R_(g, dict(s=STICK, g=M((190, 206, 86), 'sphere', gloss=True), G=M((160, 190, 72), 'sphere', gloss=True), h=E((246, 252, 200), lo=5)))
# ── 영화관 매점
def carapop():
    g = G()
    for x, y, r in ((4, 5.4, 2.4), (8, 4, 2.8), (11.6, 5.4, 2.4), (6, 6.6, 2.2), (10, 6.6, 2.2)): g.ell(x + .2, y + .2, r, r * .9, 'c')
    pts(g, 'w', (3, 5), (7, 3), (9, 5), (12, 4), (5, 7)); pts(g, 'd', (5, 5), (10, 4), (8, 6), (12, 7), (4, 7))
    for y in range(8, 15): k = (y - 8) // 3; g.hl(2 + k, 13 - k, y, 'P'); [g.put(x, y, 'V') for x in (4, 5, 8, 9, 12 - (k > 1)) if 2 + k <= x <= 13 - k]
    return R_(g, dict(c=M((226, 146, 56), 'sphere', gloss=True), w=E((255, 232, 170), lo=5), d=E((160, 84, 28)), P=M((252, 244, 230), 'flat', gloss=True), V=M((130, 74, 160), 'flat', gloss=True)))
def buttersquid():
    g = G()
    for y, (a, b) in enumerate(((7, 8), (6, 9), (4, 11), (3, 12), (5, 10), (5, 10), (5, 10), (5, 10), (5, 10))): g.hl(a, b, 1 + y, 's')
    for x, y1 in ((3, 13), (5, 14), (7, 13), (8, 14), (10, 13), (12, 13)): g.vl(x, 11, y1, 't')
    g.hl(4, 11, 10, 't'); pts(g, 'e', (6, 9), (9, 9)); [g.hl(6, 9, y, 'd') for y in (4, 6)]; g.put(6, 3, 'h'); return R_(g, dict(s=M((244, 178, 96), 'cyl', gloss=True), t=M((230, 150, 74), 'even', gloss=True), e=E((70, 40, 30)), d=E((190, 108, 48)), h=E((255, 240, 200), lo=5)))
def churros():
    g = G()
    for ox in (0, 5):
        for i in range(10): x, y = 1 + i + ox * .9, 11 - i + (ox > 0) * 1; g.rect(int(x), int(y), int(x) + 2, int(y) + 1, 'c' if i % 2 else 'd')
    [g.put(x, y, 'w') for x, y in ((3, 9), (6, 6), (9, 3), (9, 8), (12, 5), (7, 10))]; g.ell(3.4, 12.6, 3, 2, 'P'); g.ell(3.4, 12, 2.2, 1.2, 'b'); return R_(g, dict(c=M((224, 150, 70), 'even', gloss=True), d=E((184, 108, 44)), w=E((255, 250, 236), lo=5), P=M((244, 244, 240), 'even'), b=E((90, 48, 30))))
def pretzel():
    return grid(('...ppp....ppp...', '..pppppppppppp..', '.ppp..pppp..ppp.', '.pp....pp....pp.', '.pp...pppp...pp.', '.pp..pp..pp..pp.', '.ppppp....ppppp.', '..ppp......ppp..', '..pppp....pppp..', '...pppppppppp...', '.....pppppp.....'), dict(p=M((190, 106, 46), 'sphere', gloss=True)), 2)
def slush():
    g = G()
    for y in range(6, 15): k = (y - 6) // 4; g.hl(3 + k, 12 - k, y, 'b' if y > 10 else 'r')
    pts(g, 'b', (5, 10), (8, 10), (9, 10)); g.ell(7.6, 5, 5, 3.6, 'd'); g.hl(2, 13, 6, 'j'); pts(g, 'w', (5, 3), (7, 2), (9, 4), (5, 8), (9, 9), (7, 12), (10, 12)); g.vl(9, 0, 3, 's'); return R_(g, dict(r=M((236, 70, 96), 'cyl', gloss=True), b=M((70, 140, 236), 'cyl', gloss=True), d=M((255, 170, 186), 'sphere', gloss=True), j=M((230, 240, 248), 'hcyl', gloss=True), w=E((255, 244, 250), lo=5), s=E((250, 206, 70))))
# ── 치킨집
def _ch(col, ex, m, stripe):
    im = chicken_(col, ex, m, stripe); return im
def chicken_(col, ex, m, stripe, box=(240, 236, 226)):
    g = G(); g.rect(1, 9, 14, 13, 'B'); [g.vl(x, 9, 13, 'R') for x in (2, 5, 8, 11, 14)]; g.hl(2, 13, 14, 'B')
    for x, y, r in ((4, 6.4, 2.8), (8.4, 5, 3.1), (12, 6.6, 2.6), (6, 8.4, 2.2), (10, 8.4, 2.2)): g.ell(x + .3, y + .3, r, r * .9, 'c')
    pts(g, 'd', (5, 7), (9, 6), (13, 7), (7, 8)); pts(g, 'l', (3, 5), (8, 4), (10, 7)); ex(g)
    return R_(g, dict(B=M(box, 'flat', gloss=True), R=E(stripe), c=M(col, 'sphere', gloss=True), l=E(mix(col, (255, 236, 160), .45)), d=E(mix(col, (60, 20, 10), .4)), **m))
def scallionchicken(): return chicken_((206, 128, 54), lambda g: (pts(g, 'g', (3, 4), (4, 3), (5, 4), (6, 3), (7, 2), (8, 3), (9, 2), (10, 3), (11, 4), (12, 5), (13, 4), (6, 5), (10, 5), (4, 6)), pts(g, 'G', (5, 3), (8, 2), (11, 3), (7, 4), (9, 4), (12, 4))), dict(g=E((130, 200, 90)), G=E((214, 240, 176), lo=4)), (80, 150, 80))
def garlicchicken(): return chicken_((198, 128, 58), lambda g: (pts(g, 'w', (3, 5), (5, 4), (7, 3), (10, 3), (9, 5), (12, 5), (6, 7), (10, 7), (13, 6)), pts(g, 'y', (4, 5), (8, 3), (11, 5), (5, 7))), dict(w=E((255, 248, 220), lo=5), y=E((246, 216, 140))), (216, 170, 80))
def cheesechicken(): return chicken_((240, 186, 84), lambda g: pts(g, 'y', (3, 4), (5, 5), (7, 3), (9, 3), (8, 5), (11, 5), (12, 5), (4, 7), (6, 6), (10, 6), (13, 6), (10, 8)), dict(y=E((255, 244, 150), lo=5)), (240, 190, 50))
def cheeseball():
    g = G(); blobs(g, 'cccc', 3, ((4, 5.6), (11.4, 5.4), (7.8, 3.8), (7.6, 8))); g.vl(11, 6, 9, 'y'); g.vl(12, 6, 10, 'y'); g.hl(10, 12, 6, 'y'); pts(g, 'h', (3, 4), (7, 2), (7, 6))
    for y in range(9, 14): k = (y - 9) // 3; g.hl(1 + k, 14 - k, y, 'P')
    g.vl(12, 9, 10, 'y'); g.hl(3, 12, 12, 'r'); return R_(g, dict(c=M((236, 166, 70), 'sphere', gloss=True), y=E((255, 240, 150), lo=5), h=E((255, 236, 180), lo=5), P=M((250, 246, 236), 'flat', gloss=True), r=E((214, 60, 44))))
def coleslaw():
    g = G()
    for y in range(6, 14): k = (y - 6) // 4; g.hl(2 + k, 13 - k, y, 'j')
    g.ell(7.6, 5.4, 6, 3, 'w'); pts(g, 'g', (3, 5), (5, 4), (8, 3), (11, 5), (9, 6), (6, 6)); pts(g, 'o', (4, 6), (7, 4), (10, 4), (12, 6), (8, 7)); pts(g, 'v', (6, 3), (10, 7), (4, 4)); g.hl(1, 14, 8, 'J'); g.hl(4, 11, 11, 'G'); return R_(g, dict(j=M((232, 244, 236), 'cyl', gloss=True), J=M((214, 232, 226), 'hcyl', gloss=True), w=M((252, 252, 236), 'sphere', gloss=True), g=E((150, 206, 110)), o=E((246, 150, 60)), v=E((170, 90, 160)), G=E((120, 190, 110))))
# ── 과일가게
def kiwi():
    g = G(); g.ell(10.6, 5.8, 4.4, 4.2, 'b'); g.ell(6, 9, 5.4, 5, 'b'); g.ell(6, 9, 4.4, 4, 'g'); g.ell(6, 9, 1.6, 1.4, 'w'); pts(g, 's', (4, 7), (7, 7), (3, 9), (8, 9), (4, 11), (7, 11), (6, 6), (6, 12)); return R_(g, dict(b=M((146, 104, 58), 'sphere', gloss=True), g=M((140, 204, 66), 'sphere', gloss=True), w=E((240, 252, 206), lo=5), s=E((44, 40, 30))))
def pineapple():
    g = G(); g.ell(7.6, 10, 4.6, 5, 'y'); [g.put(x, y, 'd') for x in range(16) for y in range(16) if g.get(x, y) == 'y' and ((x + y) % 4 == 0 or (x - y) % 4 == 0)]
    pts(g, 'g', (7, 5), (8, 5), (6, 5), (9, 5), (7, 4), (8, 4), (5, 4), (10, 4), (7, 3), (8, 3), (4, 3), (6, 3), (9, 3), (11, 3), (7, 2), (8, 2), (5, 2), (10, 2), (6, 1), (9, 1), (7, 1), (7, 0)); return R_(g, dict(y=M((252, 200, 64), 'sphere', gloss=True), d=E((212, 140, 36)), g=M((90, 170, 74), 'even', gloss=True)))
def mango():
    g = G(); g.ell(7.4, 8.8, 6.4, 4.8, 'm'); g.ell(10.6, 7.6, 3.8, 3.6, 'r'); g.ell(6, 9.2, 4.6, 4, 'm'); pts(g, 'b', (12, 4), (12, 3)); pts(g, 'g', (9, 2), (10, 2), (11, 2), (8, 3), (9, 3), (10, 3)); pts(g, 'h', (4, 7), (5, 6), (4, 8)); return R_(g, dict(m=M((255, 190, 60), 'sphere', gloss=True), r=M((242, 116, 70), 'sphere', gloss=True), b=E((110, 74, 40)), g=LEAF, h=E((255, 246, 200), lo=5)))
def blueberry():
    g = G()
    for x, y in ((4.4, 6), (11, 6), (7.6, 10.4)): g.ell(x + .2, y + .2, 3.5, 3.4, 'b'); X, Y = int(x), int(y); pts(g, 'd', (X, Y - 1), (X - 1, Y), (X + 1, Y), (X, Y + 1)); g.put(X, Y, 'n'); g.put(X - 2, Y - 1, 'h')
    pts(g, 'g', (7, 3), (8, 3), (7, 2), (8, 2), (9, 2), (6, 4)); return R_(g, dict(b=M((82, 104, 196), 'sphere', gloss=True), d=E((52, 60, 140)), n=E((30, 34, 84)), h=E((206, 220, 255), lo=5), g=LEAF))
def cherry():
    g = G(); g.ell(4.6, 10.4, 3.7, 3.6, 'r'); g.ell(11, 11, 3.6, 3.4, 'r'); pts(g, 's', (5, 7), (5, 6), (6, 5), (7, 4), (8, 3), (9, 2), (10, 1), (9, 3), (10, 4), (10, 5), (11, 6), (11, 7)); pts(g, 'g', (11, 1), (12, 1), (13, 2), (11, 2), (12, 2), (14, 3), (13, 3), (12, 3)); pts(g, 'h', (3, 9), (10, 10), (3, 10)); return R_(g, dict(r=M((212, 30, 56), 'sphere', gloss=True), s=E((110, 140, 60)), g=LEAF, h=E((255, 206, 214), lo=5)))
# ── 사탕가게
def tanghulu(): return skewer(lambda g: (blobs(g, 'rgoR', 2.4, ((3.8, 11.8), (6.6, 9), (9.4, 6.2), (12, 3.6))), pts(g, 'w', (3, 10), (6, 8), (9, 5), (11, 2)), pts(g, 'y', (4, 12), (12, 4)), g.put(13, 1, 'G')), r=M((230, 40, 56), 'sphere', gloss=True), R=M((230, 40, 56), 'sphere', gloss=True), g=M((150, 214, 90), 'sphere', gloss=True), o=M((250, 156, 44), 'sphere', gloss=True), w=E((255, 255, 255), lo=5), y=E((255, 220, 150)), G=LEAF)
def marsh():
    g = G()
    def one(x, y, c, t): g.rect(x, y + 2, x + 6, y + 5, c); g.hl(x + 1, x + 5, y + 6, c); g.ell(x + 3.5, y + 1.7, 3.6, 1.8, t); pts(g, 'b', (x + 2, y + 1), (x + 4, y + 2)); g.hl(x + 1, x + 5, y + 3, 's')
    one(1, 1, 'w', 't'); one(8, 3, 'p', 'q'); one(4, 8, 'w', 't'); return R_(g, dict(w=M((250, 246, 238), 'cyl', gloss=True), p=M((255, 186, 208), 'cyl', gloss=True), t=M((255, 236, 196), 'even', lo=4), q=E((255, 224, 236), lo=5), b=E((226, 170, 104)), s=E((222, 206, 196))))
def jellybeans():
    g = G()
    for x, y, c in ((2, 9, 'r'), (7, 10, 'y'), (11, 8, 'b'), (4, 5, 'g'), (9, 5, 'v'), (6, 1, 'o'), (12, 3, 'r'), (1, 2, 'b')): g.rect(x, y, x + 2, y + 2, c); g.put(x + 3, y + 1, c); g.put(x + 1, y + 3, c) if c in 'gy' else None; g.put(x, y, 'h')
    return R_(g, dict(r=M((232, 58, 74), 'sphere', gloss=True), y=M((252, 212, 70), 'sphere', gloss=True), b=M((90, 170, 240), 'sphere', gloss=True), g=M((120, 206, 100), 'sphere', gloss=True), v=M((180, 110, 220), 'sphere', gloss=True), o=M((250, 150, 60), 'sphere', gloss=True), h=E((255, 255, 255), lo=5)))
def caramel():
    g = G(); g.rect(6, 3, 12, 7, 'w'); pts(g, 'w', (4, 3), (5, 4), (4, 6), (5, 5), (5, 6), (14, 3), (13, 4), (14, 6), (13, 5), (13, 6), (5, 3), (13, 3), (4, 4)); g.rect(8, 4, 10, 6, 'c'); g.rect(1, 8, 7, 13, 'C'); g.hl(1, 7, 8, 'l'); g.hl(2, 6, 10, 'd'); return R_(g, dict(w=M((250, 236, 200), 'even', gloss=True), c=E((214, 132, 50)), C=M((206, 122, 46), 'flat', gloss=True), l=E((246, 186, 100)), d=E((166, 90, 30))))
def truffle():
    g = G()
    for x, y, c in ((7.6, 4.4, 'm'), (4, 8, 'c'), (11, 8, 'w')): g.ell(x + .2, y + .2, 3.4, 3.3, c)
    pts(g, 'd', (6, 3), (9, 4), (7, 6)); pts(g, 'l', (3, 7), (5, 8), (4, 9)); pts(g, 's', (10, 6), (12, 7), (11, 9), (10, 8)); [g.vl(x, 11 + (x % 2), 13, 'Y') for x in range(1, 8)]; [g.vl(x, 11 + (x % 2), 13, 'Y') for x in range(8, 15)]; return R_(g, dict(m=M((150, 92, 56), 'sphere', gloss=True), c=M((84, 48, 34), 'sphere', gloss=True), w=M((255, 242, 218), 'sphere', gloss=True), d=E((196, 140, 90)), l=E((180, 110, 70)), s=E((226, 90, 110)), Y=M((236, 186, 70), 'cyl', gloss=True)))
# ── 패스트푸드점
def burger2(fill, **m):
    g = G(); g.ell(7.6, 5, 6.4, 3.2, 'B'); g.rect(1, 5, 14, 5, 'B'); pts(g, 's', (5, 3), (8, 2), (10, 3), (3, 4), (7, 4)); fill(g); g.rect(1, 12, 14, 13, 'C')
    return R_(g, dict(B=M((232, 162, 80), 'sphere', gloss=True, light=(.35, .1)), C=M((218, 144, 66), 'hcyl', gloss=True), s=E((255, 240, 206), lo=5), g=M((120, 196, 80), 'even'), **m))
def shrimpburger():
    def d(g): g.hl(1, 14, 6, 'g'); [g.put(x, 7, 'g') for x in (1, 4, 8, 11, 14)]; g.hl(1, 14, 7, 'w'); pts(g, 'w', (3, 8), (7, 8), (12, 8)); g.rect(1, 9, 14, 11, 'c'); pts(g, 'w', (3, 9), (12, 9)); pts(g, 'p', (4, 10), (8, 10), (11, 11)); pts(g, 'h', (2, 9), (6, 9), (10, 9), (13, 10))
    return burger2(d, w=E((255, 250, 236), lo=5), c=M((230, 160, 72), 'hcyl', gloss=True), p=E((255, 150, 120)), h=E((255, 214, 140)))
def chickenburger():
    def d(g):
        g.hl(1, 14, 6, 'g'); [g.put(x, 7, 'g') for x in (2, 6, 9, 13)]; g.rect(0, 7, 15, 11, 'c'); pts(g, '.', (0, 7), (15, 7), (0, 11), (15, 11), (15, 10)); [g.put(x, 7, 'g') for x in (2, 6, 9, 13)]; pts(g, 'h', (3, 8), (7, 8), (11, 8), (5, 10), (13, 9)); pts(g, 'd', (4, 9), (8, 10), (10, 9), (2, 10), (12, 11), (6, 11))
    return burger2(d, c=M((214, 124, 50), 'sphere', gloss=True), h=E((255, 206, 124)), d=E((150, 74, 26)))
def cheesesticks():
    g = G()
    for x, y in ((2, 2), (6, 0), (10, 3)): g.rect(x, y + 1, x + 2, 10, 'c'); g.put(x + 1, y, 'c'); pts(g, 'h', (x, y + 2), (x + 1, y + 4)); pts(g, 'd', (x + 2, y + 3), (x + 1, y + 6))
    pts(g, 'y', (10, 3), (11, 3), (12, 3), (11, 2), (12, 2), (13, 1), (12, 4))
    for y in range(8, 15): k = (y - 8) // 3; g.hl(1 + k, 13 - k, y, 'R')
    g.hl(4, 10, 11, 'y'); return R_(g, dict(c=M((234, 170, 76), 'cyl', gloss=True), h=E((255, 224, 150)), d=E((186, 112, 40)), y=E((255, 236, 130), lo=5), R=M((214, 40, 46), 'flat', gloss=True)))
def applepie():
    g = G()
    for i in range(9): g.hl(5 + i // 2 - i // 4, 13 + i // 5, 2 + i, 'p')
    [pts(g, 'd', (x, y), (x + 1, y + 1)) for x, y in ((7, 3), (10, 3), (8, 6), (11, 6))]; pts(g, 'a', (13, 5), (13, 6), (14, 7), (13, 7), (14, 8)); pts(g, 'h', (6, 3), (6, 4))
    for y in range(6, 14): k = max(0, y - 10); g.hl(1 + k // 2, 9 - k // 2 + (y < 9), y, 'R')
    g.hl(2, 8, 9, 'w'); return R_(g, dict(p=M((238, 178, 88), 'flat', gloss=True), d=E((186, 112, 40)), a=E((250, 206, 100), lo=4), h=E((255, 236, 180), lo=5), R=M((206, 40, 46), 'flat', gloss=True), w=E((255, 240, 220), lo=5)))
def softcone():
    g = G(); g.ell(7.6, 7.4, 4.8, 2.2, 'w'); g.ell(7.6, 5.2, 3.8, 2, 'w'); g.ell(7.6, 3.2, 2.6, 1.8, 'w'); pts(g, 'w', (8, 1), (9, 0)); pts(g, 'd', (4, 8), (5, 8), (6, 8), (9, 6), (10, 6), (6, 5), (7, 4), (8, 4), (11, 8)); g.hl(3, 12, 9, 'c')
    for y in range(10, 15): k = (y - 10); g.hl(4 + k * 3 // 4, 11 - k * 3 // 4, y, 'c')
    pts(g, 'e', (5, 10), (7, 11), (9, 10), (6, 12), (8, 13), (10, 11)); return R_(g, dict(w=M((255, 252, 240), 'sphere', gloss=True), d=E((226, 214, 190)), c=M((232, 170, 92), 'cyl', gloss=True), e=E((186, 118, 50))))
# ── 밀키트 가게
def nabe():
    def d(g): [g.vl(x, 4, 11, 'vmw'[i % 3]) for i, x in enumerate((8, 9, 10, 11, 12))]; g.rect(3, 4, 4, 6, 'o'); g.rect(3, 8, 4, 11, 'b'); pts(g, 'w', (3, 9)); return dict(v=E((150, 206, 100)), m=E((214, 96, 90)), w=E((250, 250, 226), lo=4), o=E((244, 150, 60)), b=E((150, 100, 64)))
    return kit(d, (96, 160, 80))
def bibimbap():
    def d(g): g.ell(10.5, 7.6, 3.4, 3.6, 'w'); pts(g, 'v', (8, 6), (8, 7), (9, 5)); pts(g, 'o', (11, 4), (12, 5), (12, 6)); pts(g, 'n', (12, 9), (11, 10), (12, 8)); pts(g, 'm', (8, 9), (9, 10), (8, 8)); pts(g, 'y', (10, 7), (11, 7), (10, 8), (11, 8)); g.rect(3, 4, 4, 6, 'r'); g.rect(3, 9, 4, 11, 'v'); return dict(w=E((252, 250, 240), lo=5), v=E((90, 170, 70)), o=E((244, 140, 50)), n=E((250, 226, 140)), m=E((130, 70, 44)), y=E((255, 200, 40)), r=E((206, 40, 34)))
    return kit(d, (220, 96, 50))
def sundubu():
    def d(g): g.rect(8, 4, 12, 11, 'r'); pts(g, 'w', (8, 5), (9, 5), (9, 6), (11, 7), (12, 7), (11, 8), (8, 9), (9, 9), (9, 10), (12, 10)); pts(g, 'v', (11, 5), (10, 8), (12, 4)); g.ell(4, 5.6, 1.4, 1.6, 'e'); g.rect(3, 9, 4, 11, 'c'); return dict(r=E((222, 60, 36)), w=E((255, 252, 240), lo=5), v=E((120, 190, 80)), e=E((240, 200, 160)), c=E((110, 110, 130)))
    return kit(d, (236, 236, 226))
def pajeon():
    def d(g): g.ell(10.5, 7.6, 3.4, 4, 'y'); pts(g, 'v', (8, 6), (9, 7), (10, 8), (11, 9), (9, 4), (10, 5), (11, 6), (12, 7), (8, 9), (9, 10)); pts(g, 'p', (10, 6), (12, 9), (9, 8)); g.rect(3, 4, 4, 7, 'v'); g.rect(3, 9, 4, 11, 'p'); return dict(y=E((250, 214, 120)), v=E((90, 170, 70)), p=E((255, 150, 130)))
    return kit(d, (70, 120, 90))
def galbi():
    def d(g): g.rect(8, 4, 12, 6, 'm'); g.rect(8, 8, 12, 10, 'm'); pts(g, 'b', (12, 4), (12, 5), (8, 9), (8, 10)); pts(g, 'l', (9, 5), (11, 9)); pts(g, 's', (10, 4), (10, 8), (11, 5)); g.rect(3, 4, 4, 6, 'o'); g.rect(3, 8, 4, 9, 'c'); g.hl(3, 4, 11, 'v'); return dict(m=E((146, 70, 40)), b=E((250, 240, 214), lo=5), l=E((196, 110, 64)), s=SES, o=E((244, 146, 56)), c=E((150, 90, 56)), v=E((110, 180, 80)))
    return kit(d, (150, 100, 50))

ITEMS2 = [('GIMBAP', gimbap), ('EGG_SANDWICH', eggsand), ('STEAMED_BUN', hoppang), ('BAKED_EGGS', bakedeggs), ('ICE_BAR', icebar),
          ('MATCHA_LATTE', matcha), ('LEMONADE', lemonade), ('CHEESECAKE', cheesecake), ('SCONE', scone), ('TIRAMISU', tiramisu),
          ('FRIED_DUMPLINGS', mandu), ('SEAWEED_ROLLS', gimmari), ('SQUID_FRITTERS', squidfry), ('RABOKKI', rabokki), ('MINI_GIMBAP', minigimbap),
          ('CUSTARD_FISHBREAD', fishbread), ('WALNUT_CAKES', walnut), ('FLOWER_BREAD', flowerbread), ('PEANUT_BREAD', peanutbread), ('SEED_HOTTEOK', seedhotteok),
          ('RICECAKE_SKEWER', tteokskewer), ('LAMB_SKEWER', lamb), ('HEART_SKEWER', heart), ('SHRIMP_SKEWER', shrimpskewer), ('PORK_SKEWER', porkskewer),
          ('GRILLED_CORN', corn), ('BUTTER_POTATOES', butterpotato), ('GRILLED_RICECAKE', garaetteok), ('GRILLED_FILEFISH', jwipo), ('GINKGO_SKEWER', ginkgo),
          ('CARAMEL_POPCORN', carapop), ('BUTTER_SQUID', buttersquid), ('CHURROS', churros), ('PRETZEL', pretzel), ('SLUSH', slush),
          ('SCALLION_CHICKEN', scallionchicken), ('GARLIC_CHICKEN', garlicchicken), ('CHEESE_CHICKEN', cheesechicken), ('CHEESE_BALLS', cheeseball), ('COLESLAW', coleslaw),
          ('KIWI', kiwi), ('PINEAPPLE', pineapple), ('MANGO', mango), ('BLUEBERRIES', blueberry), ('CHERRIES', cherry),
          ('TANGHULU', tanghulu), ('MARSHMALLOWS', marsh), ('JELLY_BEANS', jellybeans), ('CARAMELS', caramel), ('TRUFFLES', truffle),
          ('SHRIMP_BURGER', shrimpburger), ('CHICKEN_BURGER', chickenburger), ('CHEESE_STICKS', cheesesticks), ('APPLE_PIE', applepie), ('SOFT_CONE', softcone),
          ('NABE_KIT', nabe), ('BIBIMBAP_KIT', bibimbap), ('SUNDUBU_KIT', sundubu), ('PAJEON_KIT', pajeon), ('GALBI_KIT', galbi)]
ROW = 59
def images(): return [(n, (lambda im: im.crop(im.getbbox()))(f())) for n, f in ITEMS2]
if __name__ == '__main__':
    ims = images()
    if 'write' in sys.argv:
        p = os.path.join(SPR, 'items.png'); old = Image.open(p).convert('RGBA'); im = Image.new('RGBA', (256, 1024)); im.paste(old.crop((0, 0, 256, min(old.height, ROW * 16))), (0, 0))
        for i, (n, a) in enumerate(ims): im.paste(a, (i % 16 * 16, (ROW + i // 16) * 16))
        im.save(p); print('items.png', im.size)
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            z = 7; o = Image.new('RGBA', (12 * 18 * z, 5 * 18 * z), (70, 66, 74, 255))
            for i, (n, im) in enumerate(ims): o.alpha_composite(im.resize((im.width * z, im.height * z), Image.NEAREST), (i % 12 * 18 * z + z, i // 12 * 18 * z + z))
            o.save(a); print(o.size)
