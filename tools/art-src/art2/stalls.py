# 노점 수레 4종, 노점 주인 4명, 노점 음식 9종, 공사장 기물
from PIL import Image
from px import M, render, preview
from props2 import G, tile, mats, clerk
from props3 import on
WALK = tile(2, 1); GRASS = tile(3, 1)

def cart(aw1, aw2, goods):
    g = G(32, 16)
    g.rect(1, 0, 30, 3, 'A')
    for x in range(1, 31, 4): g.rect(x, 0, x + 1, 3, 'a')
    g.vl(2, 4, 12, 'm'); g.vl(29, 4, 12, 'm')
    g.rect(3, 7, 28, 11, 'C'); g.hl(3, 28, 7, 'T')
    g.ell(5, 13.5, 1.6, 1.6, 'K'); g.ell(26, 13.5, 1.6, 1.6, 'K')
    extra = goods(g)
    g.outline()
    m = mats(A=M(aw1, 'hcyl', gloss=True), a=M(aw2, 'hcyl'), C=M((200, 120, 60), 'flat', gloss=True), T=M((236, 220, 190), 'even'),
             K=M((40, 40, 46), 'sphere'))
    m.update(extra)
    bg = Image.new('RGBA', (32, 16)); bg.paste(WALK, (0, 0)); bg.paste(WALK, (16, 0))
    return on(bg, render(g.art(), m))
def g_tteok(g):
    g.ell(10, 5.6, 6, 1.8, 'P'); 
    for x in (6, 8, 10, 12, 14): g.put(x, 5, 'r')
    g.rect(19, 3, 26, 6, 'p'); g.hl(20, 25, 3, 'w')
    for x in (20, 22, 24): g.vl(x, 1, 3, 's')
    g.rect(8, 9, 22, 10, 'W')
    return dict(P=M((60, 60, 70), 'sphere', gloss=True), r=M((220, 50, 40), 'sphere', gloss=True), p=M((150, 150, 160), 'cyl', gloss=True),
                w=M((230, 200, 150), 'even'), s=M((210, 170, 110), 'even'), W=M((250, 240, 200), 'even'))
def g_fish(g):
    g.rect(5, 4, 18, 6, 'I')
    for x in (6, 9, 12, 15): g.rect(x, 5, x + 1, 5, 'f')
    for x in (21, 24, 27): g.ell(x, 5.4, 1.4, 1.2, 'h')
    g.rect(8, 9, 22, 10, 'W')
    return dict(I=M((60, 60, 70), 'flat', gloss=True), f=M((230, 170, 70), 'sphere', gloss=True), h=M((210, 150, 70), 'sphere', gloss=True),
                W=M((250, 240, 200), 'even'))
def g_skew(g):
    g.rect(5, 5, 26, 6, 'G')
    for x in range(6, 26, 3):
        g.vl(x, 2, 4, 'k' if False else 's'); g.put(x, 3, 'c'); g.put(x + 1, 3, 'c') if x % 2 else g.put(x, 2, 'o')
    g.rect(8, 9, 22, 10, 'W')
    return dict(G=M((50, 50, 56), 'flat'), s=M((220, 200, 160), 'even'), c=M((170, 80, 40), 'sphere', gloss=True),
                o=M((240, 230, 220), 'sphere'), W=M((250, 240, 200), 'even'))
def g_potato(g):
    g.rect(5, 2, 13, 6, 'D'); g.vl(11, 0, 2, 'D'); g.hl(5, 13, 4, 'd')
    for x in (16, 19, 22, 25): g.ell(x, 5.2, 1.6, 1.0, 'p')
    for x in (17, 21, 25): g.put(x, 4, 'n')
    g.rect(8, 9, 22, 10, 'W')
    return dict(D=M((50, 50, 56), 'cyl', gloss=True), d=M((200, 70, 40), 'even'), p=M((140, 60, 90), 'sphere', gloss=True),
                n=M((120, 70, 40), 'sphere', gloss=True), W=M((250, 240, 200), 'even'))
CARTS = [cart((220, 50, 40), (250, 240, 230), g_tteok), cart((50, 110, 210), (250, 250, 250), g_fish),
         cart((240, 170, 30), (250, 240, 220), g_skew), cart((140, 90, 50), (240, 220, 180), g_potato)]

VENDORS = [
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
.kHHHsssssHHk.
.kHseesseesHk.
..kssssssssk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kBBBBBBBBBBk.
.ksBBBnnBBBsk.
..kBBBBBBBBk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((50, 36, 30), 'sphere', gloss=True), A=M((250, 240, 230), 'flat'), B=M((220, 50, 50), 'flat', gloss=True),
          n=M((250, 230, 200), 'even'), P=M((60, 60, 80), 'flat'), O=M((40, 40, 48), 'even'))),
    ("""
....kkkkkk....
...kNNNNNNk...
..kNNnNNnNNk..
..kNNNNNNNNk..
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kVVVAAAAVVVk.
.ksVVVAAVVVsk.
..kVVVVVVVVk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(N=M((40, 50, 100), 'sphere', gloss=True), n=M((230, 230, 240), 'even'), H=M((60, 46, 40), 'flat'),
          A=M((140, 140, 150), 'flat'), V=M((60, 120, 70), 'flat', gloss=True), P=M((60, 60, 80), 'flat'), O=M((70, 44, 32), 'even'))),
    ("""
....kkkkkk....
...kHHHHHHk...
..kWWWWWWWWk..
..kHssssssHk..
..kseesseesk..
..kssssssssk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kAAAAyyAAAAk.
.ksAAAAAAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((30, 28, 34), 'flat', gloss=True), W=M((250, 250, 250), 'hcyl'), A=M((40, 40, 48), 'flat', gloss=True),
          y=M((250, 190, 40), 'even'), P=M((70, 80, 120), 'flat'), O=M((250, 250, 250), 'even'))),
    ("""
....kkkkkk....
...kGGGGGGk...
..kGGGGGGGGk..
..kGssssssGk..
..kseesseesk..
..kssssssssk..
..kssGGGGssk..
...kssmmssk...
..kRRRRRRRRk..
.kJJJRRRRJJJk.
.ksJJJJJJJJsk.
..kJJJJJJJJk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(G=M((190, 190, 196), 'flat', gloss=True), R=M((200, 50, 50), 'hcyl', gloss=True), J=M((130, 90, 60), 'flat', gloss=True),
          P=M((60, 56, 50), 'flat'), O=M((40, 30, 26), 'even'))),
]

F = {}
F['tteokbokki'] = render("""
..s.....s.....
..s....s......
.kkkkkkkkkkkk.
kRrRRrRRrRrRRk
kRRrRRrRRRrRRk
kWWWWWWWWWWWWk
.kWWWWWWWWWWk.
.kWWWWWWWWWWk.
..kWWWWWWWWk..
...kkkkkkkk...
""", {'R': M((210, 50, 40), 'sphere', gloss=True), 'r': M((240, 120, 90), 'even'), 'W': M((250, 248, 240), 'cyl', gloss=True)},
    fixed={'s': (210, 170, 110)})
F['sundae'] = render("""
..kkk..kkk..kkk.
.kSSSkkSSSkkSSSk
kSsSsSSsSsSSsSsk
kSSsSSSSsSSSSsSk
.kSSSkkSSSkkSSSk
..kkk..kkk..kkk.
kPPPPPPPPPPPPPPk
.kkkkkkkkkkkkkk.
""", {'S': M((70, 40, 50), 'sphere', gloss=True), 's': M((180, 140, 150), 'even'), 'P': M((236, 236, 240), 'hcyl', gloss=True)})
F['odeng'] = render("""
.......s.......
.....kkskk.....
....kOOsOOk....
...kOOOsOOOk...
....kOOsOOk....
...kOOOsOOOk...
....kOOsOOk....
.kkkkkkkkkkkkk.
.kBBBBBBBBBBBk.
..kWWWWWWWWWk..
..kWWWWWWWWWk..
...kkkkkkkkk...
""", {'O': M((220, 170, 100), 'sphere', gloss=True), 'B': M((200, 160, 90), 'even'), 'W': M((250, 250, 250), 'cyl', gloss=True)},
    fixed={'s': (210, 170, 110)})
F['gyeranppang'] = render("""
...kkkkkkkk...
..kYYYYYYYYk..
.kYYYEEEYYYYk.
kBBYEEeEEYBBBk
kBBBYEEEYBBBBk
kBBBBBBBBBBBBk
.kBBBBBBBBBBk.
..kkkkkkkkkk..
""", {'Y': M((250, 236, 200), 'sphere', gloss=True), 'E': M((250, 200, 60), 'sphere', gloss=True), 'e': M((255, 230, 140), 'even'),
      'B': M((210, 150, 70), 'flat', gloss=True)})
F['hotteok'] = render("""
..kkkkkkkkkk..
.kHHHHHHHHHHk.
kHHHhHHHHhHHHk
kHHHHHSSHHHHHk
kHHhHHHHHHhHHk
kPPPPPPPPPPPPk
.kPPPPPPPPPPk.
..kPPPPPPPPk..
...kkkkkkkk...
""", {'H': M((210, 140, 60), 'sphere', gloss=True), 'h': M((160, 90, 40), 'even'), 'S': M((120, 60, 30), 'even'),
      'P': M((240, 230, 210), 'cyl')})
F['dakkochi'] = render("""
.............kk
...........kCCk
.........kkCCk.
........kCCCk..
......kkCCCk...
.....kCCCkk....
...kkCCCk......
..kCCCkk.......
..kCCk.........
.ks.k..........
ks.............
s..............
""", {'C': M((170, 70, 40), 'sphere', gloss=True)}, fixed={'s': (210, 180, 120)})
F['sotteok'] = render("""
.............kk
...........kSSk
..........kSSk.
.........kWWk..
........kWWk...
.......kSSk....
......kSSk.....
.....kWWk......
....kWWk.......
...kSSk........
..kSSk.........
.ks.k..........
ks.............
""", {'S': M((190, 70, 50), 'sphere', gloss=True), 'W': M((250, 240, 230), 'sphere', gloss=True)}, fixed={'s': (210, 180, 120)})
F['sweetpotato'] = render("""
.....kkkkk.....
...kkPPPPPkk...
..kPPPPPPPPPk..
.kPPPYYYYPPPPk.
kPPPYYyYYYPPPPk
kPPPPYYYYPPPPk.
.kPPPPPPPPPPk..
..kkPPPPPPkk...
....kkkkkk.....
""", {'P': M((130, 50, 80), 'sphere', gloss=True), 'Y': M((250, 200, 70), 'sphere', gloss=True), 'y': M((255, 230, 140), 'even')})
F['chestnut'] = render("""
...kkkkkkkk...
..kBBBBBBBBk..
.kBnnBnnBnnBk.
.knNnnNnnNnnk.
.kBBBBBBBBBBk.
.kBBBBBBBBBBk.
.kBBwwwwwwBBk.
.kBBBBBBBBBBk.
..kkkkkkkkkk..
""", {'B': M((220, 190, 140), 'flat', gloss=True), 'n': M((120, 70, 40), 'sphere', gloss=True), 'N': M((240, 220, 180), 'even'),
      'w': M((180, 60, 40), 'even')})

# ---- 공사장 ----
DIRT = Image.new('RGBA', (16, 16)); dp = DIRT.load()
import random
rr = random.Random(3)
for y in range(16):
    for x in range(16):
        v = rr.randint(-8, 8)
        c = (150 + v, 116 + v, 78 + v)
        if rr.random() < 0.06: c = (120, 92, 60)
        if rr.random() < 0.03: c = (180, 170, 150)
        dp[x, y] = c + (255,)
def fence(bg):
    g = G(); g.rect(0, 1, 15, 13, 'W'); g.hl(0, 15, 4, 'B'); g.hl(0, 15, 5, 'B'); g.hl(0, 15, 10, 'B')
    g.vl(0, 1, 14, 'm'); g.vl(15, 1, 14, 'm')
    for x in range(1, 15, 3): g.put(x, 7, 'Y'); g.put(x + 1, 7, 'K')
    return on(bg, render(g.art(), mats(W=M((240, 240, 236), 'flat', gloss=True), B=M((40, 110, 200), 'even'),
                                      Y=M((240, 200, 40), 'even'), K=M((40, 40, 46), 'even'))))
def barrier():
    g = G()
    g.rect(1, 4, 14, 7, 'Y')
    for x in range(1, 15):
        if (x // 2) % 2: g.vl(x, 4, 7, 'R')
    g.vl(2, 8, 14, 'm'); g.vl(13, 8, 14, 'm'); g.put(2, 2, 'L'); g.put(13, 2, 'L'); g.vl(2, 3, 3, 'm'); g.vl(13, 3, 3, 'm')
    g.outline()
    return on(DIRT, render(g.art(), mats(Y=M((250, 250, 250), 'flat', gloss=True), R=M((230, 60, 40), 'even'), L=M((250, 160, 40), 'sphere', gloss=True))))
def sign():
    g = G(); g.rect(2, 1, 13, 10, 'Y'); g.rect(3, 2, 12, 9, 'y')
    for i in range(5): g.put(5 + i, 3 + i, 'K')        # 사람 그림 대신 사선
    g.rect(5, 7, 10, 8, 'K'); g.vl(4, 11, 14, 'm'); g.vl(11, 11, 14, 'm'); g.outline()
    return on(DIRT, render(g.art(), mats(Y=M((40, 40, 46), 'even'), y=M((250, 200, 40), 'flat', gloss=True), K=M((40, 40, 46), 'even'))))
def sandpile():
    g = G(); g.ell(7.5, 10.5, 7.2, 4.8, 'S'); g.ell(7.5, 8, 4.5, 3.5, 'S'); g.put(4, 9, 's'); g.put(10, 11, 's'); g.put(8, 7, 's')
    g.vl(12, 2, 9, 'H'); g.rect(11, 9, 13, 10, 'm'); g.outline()
    return on(DIRT, render(g.art(), mats(S=M((220, 190, 130), 'sphere', gloss=True), s=('S', 1), H=M((150, 100, 60), 'even'))))
def pipes():
    g = G()
    for row, n in ((12, 4), (9, 3), (6, 2)):
        for i in range(n):
            cx = 3 + i * 3 + (4 - n) * 1.5; g.ell(cx, row, 1.6, 1.6, 'P'); g.put(int(cx), row, 'K')
    g.outline()
    return on(DIRT, render(g.art(), mats(P=M((170, 176, 190), 'sphere', gloss=True), K=M((60, 60, 66), 'even'))))
def excavator():
    g = G(32, 16)
    g.rect(2, 11, 17, 14, 'T'); for_ = None
    g.rect(4, 5, 14, 10, 'Y'); g.rect(10, 2, 14, 6, 'Y'); g.rect(11, 3, 13, 5, 'g')
    for i in range(8): g.put(15 + i, 6 - i // 3, 'A'); g.put(15 + i, 7 - i // 3, 'A')
    for i in range(6): g.put(23 + i // 2, 4 + i, 'A'); g.put(24 + i // 2, 4 + i, 'A')
    g.rect(25, 10, 29, 12, 'B'); g.put(29, 13, 'B')
    g.outline()
    im = render(g.art(), mats(T=M((50, 50, 56), 'hcyl', gloss=True), Y=M((250, 190, 30), 'flat', gloss=True), A=M((230, 170, 30), 'flat', gloss=True),
                               B=M((90, 90, 100), 'flat', gloss=True)))
    bg = Image.new('RGBA', (32, 16)); bg.paste(DIRT, (0, 0)); bg.paste(DIRT, (16, 0))
    return on(bg, im)
def mixer():
    g = G(); g.ell(8, 6.5, 5.5, 4.5, 'O'); g.hl(4, 12, 5, 'o'); g.hl(4, 12, 8, 'o'); g.rect(3, 11, 13, 12, 'm'); g.vl(4, 13, 14, 'm'); g.vl(12, 13, 14, 'm')
    g.outline()
    return on(DIRT, render(g.art(), mats(O=M((240, 120, 30), 'sphere', gloss=True), o=('O', 1))))
def toilet():
    g = G(); g.rect(3, 1, 12, 14, 'B'); g.hl(3, 12, 1, 'b'); g.rect(5, 4, 10, 13, 'D'); g.put(9, 8, 'm'); g.rect(6, 2, 9, 2, 'W'); g.outline()
    return on(DIRT, render(g.art(), mats(B=M((40, 110, 200), 'flat', gloss=True), b=('B', 4), D=M((30, 90, 170), 'flat', gloss=True), W=M((250, 250, 250), 'even'))))
CONSTRUCT = {'fence': fence(GRASS), 'barrier': barrier(), 'csign': sign(), 'sandpile': sandpile(), 'pipes': pipes(),
             'mixer': mixer(), 'toilet': toilet(), 'dirt': DIRT.copy()}
EXCAVATOR = excavator()
if __name__ == '__main__':
    pv = Image.new('RGBA', (320, 120), (40, 36, 44, 255))
    for i, c in enumerate(CARTS): pv.alpha_composite(c, (4 + i * 36, 4))
    for i, (art, ex) in enumerate(VENDORS):
        v = clerk(art, ex, False); pv.alpha_composite(v, (150 + i * 16, 4))
    for i, k in enumerate(F): im = F[k]; pv.alpha_composite(im, (4 + i * 18, 26))
    for i, k in enumerate(CONSTRUCT): pv.alpha_composite(CONSTRUCT[k], (4 + i * 18, 50))
    pv.alpha_composite(EXCAVATOR, (4, 70))
    pv.resize((1280, 480), Image.NEAREST).save('stalls_preview.png'); print({k: F[k].size for k in F})
