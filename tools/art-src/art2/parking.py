# 주차장 바닥 표시 (modern_parking.png 512x256, 18x15칸)와 차 색·방향 변형
from PIL import Image, ImageOps
from props2 import G, M, render, tile, mats
from props3 import on
ROAD = tile(1, 1)
P = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); pp = P.load()
WHITE = (240, 240, 232, 255); WORN = (200, 202, 200, 255); YEL = (240, 196, 50, 255)
BLOCKS = [(1, 'L'), (6, 'R'), (8, 'L'), (13, 'R')]   # (왼쪽 칸, 등 쪽 선 위치)
def hline(x0, x1, y):
    for x in range(x0, x1 + 1):
        pp[x, y] = WHITE if (x * 7 + y) % 9 else WORN
def vline(x, y0, y1):
    for y in range(y0, y1 + 1):
        pp[x, y] = WHITE if (y * 5 + x) % 9 else WORN
for c, side in BLOCKS:
    x0, x1 = c * 16, c * 16 + 31
    for r in range(1, 15):
        hline(x0 + 1, x1 - 1, r * 16 - 1); hline(x0 + 1, x1 - 1, r * 16)
    bx = x0 if side == 'L' else x1
    vline(bx, 15, 224); vline(bx + (1 if side == 'L' else -1), 15, 224)
# 차로 화살표
def arrow(cx, cy, down):
    for i in range(7):
        y = cy + (i if down else -i)
        pp[cx, y] = WHITE; pp[cx + 1, y] = WHITE
    tip = cy + (7 if down else -7)
    for k in range(4):
        y = tip - (k if down else -k)
        pp[cx - k, y] = WHITE; pp[cx + 1 + k, y] = WHITE
for lane_x in (4 * 16 + 7, 11 * 16 + 7):
    for cy, down in ((48, True), (120, False), (184, True)):
        arrow(lane_x, cy, down)
# 둘레 노란 연석 표시
for x in range(0, 288):
    pp[x, 0] = YEL; pp[x, 239] = YEL
P.save('modern_parking.png')

# 차: 색 4가지 x 방향 2가지 (왼쪽 칸, 오른쪽 칸)
COLORS = [(60, 110, 200), (200, 50, 50), (236, 236, 240), (56, 58, 66)]
def car_sprite(col):
    g = G(32, 16)
    g.rect(2, 5, 29, 12, 'B'); g.rect(8, 1, 23, 5, 'B'); g.rect(9, 2, 15, 4, 'g'); g.rect(17, 2, 22, 4, 'g')
    g.hl(2, 29, 8, 'b'); g.rect(2, 6, 3, 7, 'L'); g.rect(28, 6, 29, 7, 'R'); g.vl(16, 6, 11, 'b')
    g.ell(8, 12.5, 2.4, 2.4, 'K'); g.ell(24, 12.5, 2.4, 2.4, 'K'); g.put(8, 12, 'm'); g.put(24, 12, 'm')
    g.outline()
    return render(g.art(), mats(B=M(col, 'flat', gloss=True), b=('B', 1), L=M((255, 240, 160), 'even'), R=M((220, 40, 40), 'even'),
                                K=M((36, 36, 42), 'sphere')))
def cars():
    out = []
    bg = Image.new('RGBA', (32, 16)); bg.paste(ROAD, (0, 0)); bg.paste(ROAD, (16, 0))
    for col in COLORS:
        s = car_sprite(col)
        left = on(bg, s)                                  # 앞이 왼쪽
        right = on(bg, ImageOps.mirror(s))                # 앞이 오른쪽
        out.append((left, right))
    return out
if __name__ == '__main__':
    pv = Image.new('RGBA', (288, 240), (64, 66, 72, 255)); pv.alpha_composite(P.crop((0, 0, 288, 240)))
    cs = cars()
    for i, (l, r) in enumerate(cs):
        pv.alpha_composite(r, (16, 16 + i * 16)); pv.alpha_composite(l, (96, 16 + i * 16))
        pv.alpha_composite(r, (128, 16 + i * 16)); pv.alpha_composite(l, (208, 32 + i * 16))
    pv.resize((864, 720), Image.NEAREST).save('parking_preview.png'); print('ok')
