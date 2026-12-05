# 카페 탁자·의자, 나무, 버스 정류장, 분수 + 기존 집기를 합친 시트(256x128)
from PIL import Image
import props2
from props2 import G, M, render, on_floor, tile, mats, FLOOR
GRASS = tile(3, 1); WALK = tile(2, 1)

def on(bg, im, shadow=True):
    t = bg.copy()
    if shadow:
        sh = Image.new('RGBA', (im.width, im.height), (0, 0, 0, 0))
        for y in range(im.height):
            for x in range(im.width):
                if im.getpixel((x, y))[3] > 0:
                    for dx, dy in ((1, 1), (0, 1), (1, 0)):
                        nx, ny = x + dx, y + dy
                        if nx < im.width and ny < im.height and im.getpixel((nx, ny))[3] == 0:
                            sh.putpixel((nx, ny), (40, 40, 70, 80))
        t = Image.alpha_composite(t, sh)
    return Image.alpha_composite(t, im)

WOODC = M((170, 112, 66), 'flat', gloss=True)
def cafe_table():
    g = G()
    g.ell(7.5, 5.0, 6.6, 3.6, 't')            # 둥근 대리석 상판
    g.hl(2, 13, 8, 'u'); g.hl(3, 12, 9, 'u')  # 상판 두께
    g.vl(7, 10, 12, 'D'); g.vl(8, 10, 12, 'D')
    g.ell(7.5, 13.6, 3.6, 1.2, 'D')           # 받침
    g.rect(4, 3, 5, 5, 'W'); g.put(6, 4, 'W'); g.put(4, 3, 'K'); g.put(5, 3, 'K')   # 커피잔
    g.ell(10.5, 4.6, 2.0, 1.1, 'P'); g.rect(10, 3, 11, 4, 'q'); g.put(10, 3, 'r')    # 접시와 케이크
    g.outline()
    return on_floor(render(g.art(), mats(t=M((244, 242, 236), 'top', gloss=True), u=M((190, 186, 180), 'even'),
                                         K=M((110, 66, 40), 'even'), P=M((236, 238, 244), 'even'),
                                         q=M((252, 228, 200), 'flat'), r=M((230, 40, 60), 'even'))))
def chair(face_right):
    g = G()
    bx = 3 if face_right else 11                  # 등받이 쪽
    g.rect(bx, 1, bx + 1, 9, 'C')                 # 등받이
    sx0, sx1 = (4, 11) if face_right else (4, 11)
    g.rect(sx0, 7, sx1, 9, 'S')                   # 앉는 판
    g.hl(sx0, sx1, 10, 'c')
    for x in (sx0, sx1): g.vl(x, 11, 14, 'C')     # 다리
    g.vl(bx, 10, 14, 'C') if False else None
    g.outline()
    return on_floor(render(g.art(), mats(C=WOODC, S=M((196, 140, 90), 'top', gloss=True), c=('C', 1))))
def tree():
    g = G()
    g.ell(7.5, 6.0, 6.4, 5.6, 'L')
    for (x, y) in ((4, 4), (9, 3), (6, 7), (11, 6), (3, 8), (8, 9)): g.put(x, y, 'l')
    g.rect(7, 11, 8, 14, 'B')
    g.outline()
    return on(GRASS, render(g.art(), mats(L=M((70, 150, 70), 'sphere', gloss=True, light=(0.35, 0.3)), l=('L', 1),
                                          B=M((120, 80, 50), 'cyl'))))
def bus_stop():
    g = G()
    g.rect(1, 1, 14, 2, 'R')                       # 지붕
    g.vl(2, 3, 13, 'f'); g.vl(13, 3, 13, 'f')      # 기둥
    g.rect(3, 3, 12, 8, 'g')                       # 유리 벽
    g.rect(4, 4, 7, 7, 'A')                        # 광고판
    g.rect(3, 10, 12, 11, 'S'); g.vl(4, 12, 13, 'f'); g.vl(11, 12, 13, 'f')   # 의자
    g.rect(9, 4, 11, 5, 'Y')                       # 노선표
    g.outline()
    return on(WALK, render(g.art(), mats(R=M((50, 110, 200), 'hcyl', gloss=True), A=M((250, 150, 60), 'flat', gloss=True),
                                         S=M((150, 156, 170), 'top', gloss=True), Y=M((250, 220, 90), 'even'))))
def fountain():
    W, H = 96, 48
    g = G(W, H)
    g.ell(48, 25, 46.5, 22.5, 'r')                # 돌 테두리
    g.ell(48, 25, 42, 18.5, 'w')                  # 물
    g.ell(48, 23, 41, 16.0, 'W')                  # 물 위쪽 밝은 부분
    for (cx, cy, rx) in ((26, 30, 7), (68, 32, 8), (36, 18, 5), (62, 17, 6), (48, 36, 9)):   # 물결
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if g.get(x, cy) in 'wW': g.put(x, cy, 'v')
    g.ell(48, 27, 11, 6, 'p')                     # 가운데 받침대 아래
    g.ell(48, 25, 9, 4.2, 'P')
    g.rect(45, 13, 50, 25, 'P')                   # 기둥
    g.ell(48, 13, 9, 3.2, 'p'); g.ell(48, 12.4, 7.5, 2.2, 'w')   # 위쪽 그릇과 물
    for k in range(6):                            # 물줄기
        g.put(47, 5 + k, 's'); g.put(48, 4 + k, 's'); g.put(49, 5 + k, 's')
    for (x, y) in ((44, 6), (52, 6), (41, 9), (55, 9), (39, 13), (57, 13), (38, 16), (58, 16)):   # 떨어지는 물방울
        g.put(x, y, 's')
    g.outline()
    im = render(g.art(), dict(r=M((200, 196, 188), 'flat', gloss=True, edge=False), p=M((214, 210, 202), 'cyl', gloss=True),
                               P=M((200, 196, 188), 'cyl', gloss=True),
                               w=M((70, 150, 220), 'even', gloss=True), W=M((110, 186, 240), 'even', gloss=True),
                               v=M((200, 236, 255), 'even'), s=M((240, 250, 255), 'even', lo=4, hi=5)))
    bg = Image.new('RGBA', (W, H))
    for y in range(0, H, 16):
        for x in range(0, W, 16): bg.paste(WALK, (x, y))
    return on(bg, im)

def build():
    sheet0, csheet, props = props2.build()
    sheet = Image.new('RGBA', (256, 128), (0, 0, 0, 0))
    sheet.paste(sheet0, (0, 0))
    sheet.paste(cafe_table(), (11 * 16, 0))
    for i, im in ((24, chair(True)), (25, chair(False)), (26, tree()), (27, bus_stop())):
        sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
    sheet.paste(fountain(), (0, 48))
    return sheet, csheet

if __name__ == '__main__':
    sheet, cs = build()
    sheet.save('modern_props3.png')
    pv = Image.new('RGBA', (256, 128), (40, 36, 44, 255)); pv.alpha_composite(sheet)
    pv.resize((1024, 512), Image.NEAREST).save('props3_preview.png')
    sub = Image.new('RGBA', (160, 48), (40, 36, 44, 255))
    sub.alpha_composite(sheet.crop((11*16, 0, 12*16, 16)), (16, 16))
    sub.alpha_composite(sheet.crop((8*16, 16, 9*16, 32)), (0, 16)); sub.alpha_composite(sheet.crop((9*16, 16, 10*16, 32)), (32, 16))
    sub.alpha_composite(sheet.crop((10*16, 16, 12*16, 32)), (56, 16))
    sub.resize((640, 192), Image.NEAREST).save('cafe_preview.png')
    print('ok')
