# 거리 잡동사니 기물 (props 시트 96번부터)
from PIL import Image
from props2 import G, M, render, tile, mats
from props3 import on
WALK = tile(2, 1); GRASS = tile(3, 1); ROAD = tile(1, 1)
RED = M((214, 44, 44), 'cyl', gloss=True); METAL = M((176, 182, 196), 'cyl', gloss=True)

def hydrant():
    g = G(); g.ell(7.5, 4.0, 3.0, 2.4, 'R'); g.rect(5, 4, 10, 12, 'R'); g.rect(3, 7, 12, 8, 'r')
    g.put(7, 1, 'R'); g.put(8, 1, 'R'); g.rect(4, 13, 11, 14, 'D'); g.outline()
    return on(WALK, render(g.art(), mats(R=RED, r=M((190, 36, 36), 'hcyl', gloss=True))))
def mailbox():
    g = G(); g.rect(4, 2, 11, 11, 'R'); g.ell(7.5, 2.5, 3.6, 1.8, 'R'); g.hl(5, 10, 5, 'D'); g.rect(6, 7, 9, 9, 'W')
    g.vl(7, 12, 14, 'D'); g.vl(8, 12, 14, 'D'); g.outline()
    return on(WALK, render(g.art(), mats(R=RED, W=M((250, 250, 246), 'even'))))
def bollard():
    g = G(); g.rect(6, 4, 9, 13, 'Y'); g.ell(7.5, 4, 2.2, 1.4, 'Y'); g.hl(6, 9, 7, 'K'); g.hl(6, 9, 10, 'K'); g.outline()
    return on(WALK, render(g.art(), mats(Y=M((250, 200, 40), 'cyl', gloss=True), K=M((40, 40, 46), 'cyl'))))
def planter():
    g = G(); g.rect(1, 8, 14, 14, 'S')
    for x in range(2, 14):
        g.vl(x, 4 + (x * 7) % 3, 7, 'L')
    for x, c in ((3, 'r'), (6, 'y'), (9, 'p'), (12, 'r'), (4, 'y'), (11, 'p')):
        g.put(x, 3 + (x % 2), c)
    g.outline()
    return on(WALK, render(g.art(), mats(S=M((186, 182, 176), 'flat', gloss=True), L=M((80, 160, 70), 'sphere'),
                                         r=M((240, 60, 80), 'even'), y=M((250, 220, 60), 'even'), p=M((220, 120, 240), 'even'))))
def bikerack():
    g = G()
    g.vl(1, 6, 14, 'm'); g.vl(14, 6, 14, 'm'); g.hl(1, 14, 6, 'm')
    for cx in (4.5, 11.5):
        g.ell(cx, 11, 3.2, 3.2, 'B'); g.ell(cx, 11, 2.2, 2.2, '.'); g.put(int(cx), 11, 'm')
    for i in range(4): g.put(5 + i, 10 - i // 2, 'F'); g.put(8 + i // 2, 8 + i // 2, 'F')
    g.hl(5, 9, 8, 'F'); g.vl(6, 6, 8, 'F'); g.hl(5, 7, 5, 'K'); g.vl(10, 6, 8, 'F'); g.hl(9, 12, 6, 'K')
    g.outline()
    return on(WALK, render(g.art(), mats(B=M((40, 40, 48), 'even'), F=M((60, 130, 220), 'flat', gloss=True), K=M((40, 40, 48), 'even'))))
def cone():
    g = G()
    for y in range(3, 13):
        w = (y - 3) // 2 + 1
        g.hl(7 - w + 1, 8 + w - 1, y, 'O')
    g.hl(5, 10, 7, 'W'); g.hl(4, 11, 10, 'W'); g.rect(3, 13, 12, 14, 'O'); g.outline()
    return on(WALK, render(g.art(), mats(O=M((250, 120, 30), 'cyl', gloss=True), W=M((250, 250, 250), 'cyl'))))
def phonebooth():
    g = G(); g.rect(3, 0, 12, 15, 'F'); g.rect(4, 2, 11, 14, 'g'); g.hl(3, 12, 1, 'B')
    g.rect(6, 5, 9, 9, 'P'); g.put(9, 10, 'K'); g.vl(10, 6, 10, 'K'); g.put(4, 3, 'h'); g.put(5, 4, 'h'); g.outline()
    return on(WALK, render(g.art(), mats(F=M((170, 176, 190), 'flat', gloss=True), B=M((40, 110, 210), 'even', gloss=True),
                                         P=M((70, 74, 86), 'flat', gloss=True), K=M((30, 30, 36), 'even'))))
def recycle():
    g = G()
    for i, c in enumerate('BGY'):
        x = 1 + i * 5; g.rect(x, 4, x + 3, 14, c); g.hl(x, x + 3, 4, c.lower()); g.hl(x + 1, x + 2, 7, 'K')
    g.outline()
    return on(WALK, render(g.art(), mats(B=M((60, 120, 220), 'flat', gloss=True), b=('B', 4), G=M((60, 170, 90), 'flat', gloss=True), g=('G', 4),
                                         Y=M((240, 200, 50), 'flat', gloss=True), y=('Y', 4), K=M((30, 30, 36), 'even'))))
def signpost():
    g = G(); g.vl(7, 2, 14, 'm'); g.rect(2, 2, 13, 4, 'N'); g.put(13, 3, 'N'); g.put(14, 3, 'N')
    g.rect(2, 6, 12, 8, 'N'); g.put(1, 7, 'N'); g.hl(4, 10, 3, 'W'); g.hl(4, 9, 7, 'W'); g.rect(6, 14, 9, 15, 'D'); g.outline()
    return on(WALK, render(g.art(), mats(N=M((30, 120, 80), 'flat', gloss=True), W=M((250, 250, 250), 'even'))))
def foodcart():
    g = G(32, 16)
    g.rect(1, 0, 30, 3, 'A')
    for x in range(1, 31, 4): g.rect(x, 0, x + 1, 3, 'a')
    g.vl(2, 4, 12, 'm'); g.vl(29, 4, 12, 'm')
    g.rect(3, 6, 28, 11, 'C'); g.hl(3, 28, 6, 'T')
    g.ell(9, 6.5, 4, 1.5, 'P'); g.rect(7, 4, 11, 5, 's') if False else None
    for x in (6, 8, 10, 12): g.put(x, 4, 's'); g.put(x + 1, 3, 's')
    for x in (17, 20, 23, 26): g.rect(x, 5, x + 1, 6, 'Y')
    g.rect(14, 8, 24, 10, 'W'); g.ell(5, 13.5, 1.6, 1.6, 'K'); g.ell(26, 13.5, 1.6, 1.6, 'K')
    g.outline()
    im = render(g.art(), mats(A=M((230, 60, 50), 'hcyl', gloss=True), a=M((250, 240, 230), 'hcyl'), C=M((200, 120, 60), 'flat', gloss=True),
                               T=M((236, 220, 190), 'even'), P=M((150, 150, 160), 'sphere', gloss=True), s=M((250, 250, 255), 'even'),
                               Y=M((230, 170, 70), 'sphere', gloss=True), W=M((250, 240, 200), 'even'), K=M((40, 40, 46), 'sphere')))
    bg = Image.new('RGBA', (32, 16)); bg.paste(WALK, (0, 0)); bg.paste(WALK, (16, 0))
    return on(bg, im)
def car():
    g = G(32, 16)
    g.rect(2, 5, 29, 12, 'B'); g.rect(8, 1, 23, 5, 'B'); g.rect(9, 2, 15, 4, 'g'); g.rect(17, 2, 22, 4, 'g')
    g.hl(2, 29, 8, 'b'); g.rect(2, 6, 3, 7, 'L'); g.rect(28, 6, 29, 7, 'R')
    g.ell(8, 12.5, 2.4, 2.4, 'K'); g.ell(24, 12.5, 2.4, 2.4, 'K'); g.put(8, 12, 'm'); g.put(24, 12, 'm')
    g.outline()
    im = render(g.art(), mats(B=M((60, 110, 200), 'flat', gloss=True), b=('B', 1), L=M((255, 240, 160), 'even'), R=M((220, 40, 40), 'even'),
                               K=M((36, 36, 42), 'sphere')))
    bg = Image.new('RGBA', (32, 16)); bg.paste(ROAD, (0, 0)); bg.paste(ROAD, (16, 0))
    return on(bg, im)
def slide():
    g = G(); g.rect(2, 2, 5, 13, 'Y'); g.hl(2, 5, 2, 'R')
    for i in range(10): g.rect(5 + i, 3 + i, 6 + i, 4 + i, 'S')
    g.vl(2, 4, 14, 'm'); g.vl(5, 4, 14, 'm'); g.outline()
    return on(GRASS, render(g.art(), mats(Y=M((250, 200, 50), 'flat', gloss=True), R=M((230, 60, 50), 'even'), S=M((60, 170, 230), 'flat', gloss=True))))
def swing():
    g = G(); g.hl(1, 14, 1, 'R'); g.vl(1, 1, 14, 'R'); g.vl(14, 1, 14, 'R')
    for x in (4, 10): g.vl(x, 2, 9, 'm'); g.vl(x + 1, 2, 9, 'm'); g.rect(x - 1, 10, x + 2, 10, 'Y')
    g.outline()
    return on(GRASS, render(g.art(), mats(R=M((220, 60, 50), 'flat', gloss=True), Y=M((250, 200, 50), 'even'))))
def bush():
    g = G(); g.ell(7.5, 8.5, 6.5, 5.5, 'L')
    for x, y in ((4, 7), (9, 6), (6, 10), (11, 9)): g.put(x, y, 'l')
    for x, y in ((5, 5), (10, 10)): g.put(x, y, 'f')
    g.outline()
    return on(GRASS, render(g.art(), mats(L=M((60, 140, 60), 'sphere', gloss=True), l=('L', 1), f=M((250, 120, 160), 'even'))))
def scooter():
    g = G(); g.rect(9, 2, 14, 7, 'X'); g.hl(9, 14, 2, 'x')
    g.rect(3, 7, 12, 10, 'B'); g.vl(3, 3, 7, 'm'); g.hl(2, 4, 3, 'K')
    g.ell(4, 12.5, 2.2, 2.2, 'K'); g.ell(12, 12.5, 2.2, 2.2, 'K'); g.outline()
    return on(WALK, render(g.art(), mats(X=M((240, 240, 236), 'flat', gloss=True), x=M((230, 60, 50), 'even'), B=M((230, 60, 50), 'flat', gloss=True),
                                         K=M((36, 36, 42), 'sphere'))))
def boxes():
    g = G(); g.rect(1, 7, 8, 14, 'C'); g.rect(8, 9, 14, 14, 'C'); g.rect(3, 1, 10, 6, 'C')
    g.vl(4, 7, 14, 't'); g.vl(11, 9, 14, 't'); g.vl(6, 1, 6, 't'); g.outline()
    return on(WALK, render(g.art(), mats(C=M((200, 150, 90), 'flat', gloss=True), t=M((230, 210, 170), 'even'))))
def paymachine():
    g = G(); g.rect(4, 1, 11, 12, 'F'); g.rect(5, 2, 10, 5, 'S'); g.rect(6, 7, 9, 8, 'K'); g.put(8, 10, 'Y')
    g.vl(7, 13, 14, 'm'); g.vl(8, 13, 14, 'm'); g.outline()
    return on(ROAD, render(g.art(), mats(F=M((50, 110, 200), 'flat', gloss=True), S=M((120, 220, 160), 'flat', gloss=True),
                                         K=M((30, 30, 36), 'even'), Y=M((250, 200, 60), 'even'))))

SINGLES = [hydrant, mailbox, bollard, planter, bikerack, cone, phonebooth, recycle, signpost]   # 96..104
def build(sheet):
    for i, fn in enumerate(SINGLES):
        sheet.paste(fn(), ((i % 16) * 16, 96))
    sheet.paste(foodcart(), (9 * 16, 96))       # 105, 106
    sheet.paste(car(), (11 * 16, 96))           # 107, 108
    for i, fn in enumerate((slide, swing, bush, scooter, boxes, paymachine)):   # 109..114
        sheet.paste(fn(), ((13 + i) % 16 * 16, 96 + ((13 + i) // 16) * 16))
    return sheet
if __name__ == '__main__':
    sh = build(Image.new('RGBA', (256, 128)))
    c = sh.crop((0, 96, 256, 128)); bg = Image.new('RGBA', c.size, (40, 36, 44, 255)); bg.alpha_composite(c)
    bg.resize((1024, 128), Image.NEAREST).save('street_preview.png'); print('ok')
