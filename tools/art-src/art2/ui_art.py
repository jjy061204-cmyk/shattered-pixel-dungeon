# 자판기 화면 그림(vending_ui.png)과 가게 화면 그림(modern_ui.png)
from PIL import Image, ImageDraw
from px import mix

def R(d, x0, y0, x1, y1, c): d.rectangle([x0, y0, x1, y1], fill=c + (255,) if len(c) == 3 else c)
def bevel(d, x0, y0, x1, y1, face, light, dark, inset=False):
    R(d, x0, y0, x1, y1, face)
    a, b = (dark, light) if inset else (light, dark)
    d.line([x0, y0, x1, y0], fill=a + (255,)); d.line([x0, y0, x0, y1], fill=a + (255,))
    d.line([x0, y1, x1, y1], fill=b + (255,)); d.line([x1, y0, x1, y1], fill=b + (255,))

V = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(V)
W, H = 128, 152
OUT = (60, 14, 26); BODY = (196, 40, 52); BL = (230, 78, 80); BD = (142, 24, 40); BDD = (110, 18, 34)
CHR = (222, 226, 234); CHM = (176, 182, 196); CHD = (118, 124, 140)
# 몸체 (둥근 모서리)
R(d, 1, 0, W - 2, H - 1, OUT); R(d, 0, 1, W - 1, H - 2, OUT)
R(d, 1, 1, W - 2, H - 2, BODY)
for y in range(1, H - 1):                                  # 왼쪽 밝게, 오른쪽 어둡게
    V.putpixel((1, y), BL + (255,)); V.putpixel((2, y), mix(BL, BODY, .5) + (255,))
    V.putpixel((W - 2, y), BDD + (255,)); V.putpixel((W - 3, y), BD + (255,))
d.line([2, 1, W - 3, 1], fill=BL + (255,))
# 위쪽 조명 간판
bevel(d, 4, 3, W - 5, 16, (255, 244, 214), (255, 255, 240), (200, 150, 110), inset=True)
for x in range(6, W - 6):
    V.putpixel((x, 5), (255, 255, 250, 255))
# 유리 진열창
GX0, GY0, GX1, GY1 = 5, 19, 94, 106
R(d, GX0 - 1, GY0 - 1, GX1 + 1, GY1 + 1, CHD)
for y in range(GY0, GY1 + 1):
    t = (y - GY0) / (GY1 - GY0)
    c = mix((236, 246, 252), (176, 202, 224), t)
    d.line([GX0, y, GX1, y], fill=c + (255,))
d.line([GX0, GY0 - 1, GX1, GY0 - 1], fill=CHR + (255,))
R(d, GX0 + 2, GY0 + 1, GX1 - 2, GY0 + 2, (255, 255, 255))      # 형광등
# 칸: 2줄 x 4칸 (각 22 x 43)
for r in range(2):
    sy = GY0 + r * 44
    for i in range(4):
        sx = GX0 + 1 + i * 22
        # 가격표
        bevel(d, sx + 1, sy + 22, sx + 20, sy + 30, (250, 250, 246), (255, 255, 255), (140, 140, 150))
        # 버튼 구멍
        R(d, sx + 5, sy + 32, sx + 16, sy + 38, (36, 28, 34)); d.line([sx + 5, sy + 38, sx + 16, sy + 38], fill=(90, 80, 90, 255))
    # 선반 받침
    R(d, GX0, sy + 40, GX1, sy + 42, CHM); d.line([GX0, sy + 40, GX1, sy + 40], fill=CHR + (255,)); d.line([GX0, sy + 42, GX1, sy + 42], fill=CHD + (255,))
# 오른쪽 조작판
PX0, PY0, PX1, PY1 = 97, 19, 124, 106
bevel(d, PX0, PY0, PX1, PY1, (186, 190, 202), (232, 234, 242), (110, 114, 130))
# 금액 표시창
bevel(d, 99, 21, 122, 33, (14, 22, 16), (60, 64, 70), (200, 204, 214), inset=True)
# 동전 투입구
bevel(d, 101, 37, 120, 52, CHR, (250, 250, 255), CHD)
R(d, 110, 40, 111, 49, (20, 16, 22)); d.line([112, 40, 112, 49], fill=(250, 250, 255, 255))
for k, (x, y) in enumerate(((104, 44), (105, 45), (104, 46))): V.putpixel((x, y), (240, 140, 40, 255))
# 지폐 투입구
bevel(d, 99, 55, 122, 68, (60, 62, 72), (110, 114, 126), (30, 30, 36))
R(d, 102, 63, 119, 64, (14, 14, 18)); d.line([102, 66, 119, 66], fill=(80, 230, 120, 255))
# 작은 숫자 (3x5): 동전 10, 지폐 50
GL = {'1': ['.#.', '##.', '.#.', '.#.', '###'], '0': ['###', '#.#', '#.#', '#.#', '###'], '5': ['###', '#..', '###', '..#', '###']}
def num(txt, x, y, c):
    for k, ch in enumerate(txt):
        for yy, rowg in enumerate(GL[ch]):
            for xx, v in enumerate(rowg):
                if v == '#': V.putpixel((x + k * 4 + xx, y + yy), c + (255,))
num('10', 102, 39, (70, 70, 84))
num('50', 101, 57, (210, 214, 224))
# 반환 레버 (둥근 버튼)
d.ellipse([103, 71, 118, 86], fill=CHD + (255,)); d.ellipse([103, 70, 117, 84], fill=CHR + (255,))
d.ellipse([106, 73, 115, 82], fill=(220, 60, 60, 255)); d.ellipse([107, 73, 112, 77], fill=(250, 140, 130, 255))
# 거스름돈 받는 곳
bevel(d, 103, 90, 118, 102, (40, 34, 40), (20, 16, 20), (120, 124, 140), inset=True)
# 아래 취출구
OX0, OY0, OX1, OY1 = 10, 111, 89, 138
bevel(d, OX0 - 2, OY0 - 2, OX1 + 2, OY1 + 2, CHM, CHR, CHD)
for y in range(OY0, OY1 + 1):
    d.line([OX0, y, OX1, y], fill=mix((26, 22, 30), (56, 50, 62), (y - OY0) / (OY1 - OY0)) + (255,))
# 오른쪽 아래 스티커 (눈꽃)
bevel(d, 96, 111, 124, 138, (60, 130, 210), (120, 180, 240), (30, 80, 150))
for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0), (-3, -3), (3, 3), (-3, 3), (3, -3), (0, 0), (0, -2), (0, 2), (-2, 0), (2, 0)):
    V.putpixel((110 + dx, 124 + dy), (240, 250, 255, 255))
# 받침
R(d, 2, 142, W - 3, H - 2, (64, 62, 74)); d.line([2, 142, W - 3, 142], fill=(110, 108, 120, 255))
R(d, 8, H - 2, 18, H - 1, (40, 38, 46)); R(d, W - 19, H - 2, W - 9, H - 1, (40, 38, 46))
# 나사
for x, y in ((4, 108), (W - 5, 108), (4, 140), (W - 5, 140)): V.putpixel((x, y), CHR + (255,))

# ---- 부품 (x 136부터) ----
# 버튼 불빛: 초록(살 수 있음) / 회색(코인 부족) / 빨강(품절)
for i, (face, hi) in enumerate((((80, 220, 110), (200, 255, 210)), ((120, 120, 130), (170, 170, 180)), ((220, 50, 50), (255, 150, 140)))):
    y = i * 6
    R(d, 136, y, 145, y + 4, face); d.line([137, y, 144, y], fill=hi + (255,)); V.putpixel((137, y + 1), hi + (255,))
# 유리 반사광 (반투명)
for k in range(90 * 88):
    pass
G = Image.new('RGBA', (90, 88), (0, 0, 0, 0)); gd = ImageDraw.Draw(G)
for off, w, a in ((8, 6, 46), (22, 2, 34), (60, 5, 30)):
    gd.polygon([(off, 0), (off + w, 0), (off + w - 40, 88), (off - 40, 88)], fill=(255, 255, 255, a))
V.paste(G, (136, 24))
# 취출구 덮개 (반투명 플라스틱)
F = Image.new('RGBA', (80, 14), (70, 70, 84, 150)); fd = ImageDraw.Draw(F)
fd.line([0, 0, 79, 0], fill=(170, 170, 190, 220)); fd.line([0, 13, 79, 13], fill=(30, 30, 40, 200))
V.paste(F, (136, 120))
V.save('vending_ui.png')

# ---- 가게 화면: 차양, 상품 카드, 동전 아이콘 ----
U = Image.new('RGBA', (256, 64), (0, 0, 0, 0)); u = ImageDraw.Draw(U)
# 차양 (흰색과 연회색 줄무늬, 아래는 물결) 128 x 12 — 코드에서 가게 색으로 물들임
for x in range(128):
    stripe = (x // 8) % 2 == 0
    c = (255, 255, 255) if stripe else (196, 196, 204)
    depth = 9 + (1 if (x % 8) in (3, 4) else 0) + (1 if (x % 8) in (2, 3, 4, 5) else 0)
    for y in range(depth):
        cc = mix(c, (150, 150, 160), 0.35) if y == 0 else c
        if y == depth - 1: cc = mix(c, (120, 120, 130), 0.5)
        U.putpixel((x, y), cc + (255,))
# 상품 카드 30 x 40 (둥근 모서리, 아래 그림자)
CW, CH = 29, 40
u.rectangle([1, 16, CW - 2, 16 + CH - 1], fill=(120, 110, 104, 255)); u.rectangle([0, 17, CW - 1, 16 + CH - 2], fill=(120, 110, 104, 255))
u.rectangle([1, 17, CW - 2, 16 + CH - 3], fill=(252, 250, 244, 255))
u.line([2, 16 + CH - 2, CW - 3, 16 + CH - 2], fill=(200, 192, 184, 255))
for y in range(18, 40):     # 위쪽 상품 자리: 아주 옅은 바탕
    u.line([2, y, CW - 3, y], fill=mix((244, 240, 232), (232, 226, 216), (y - 18) / 22) + (255,))
# 가격표 띠
u.rectangle([2, 41, CW - 3, 48], fill=(255, 236, 160, 255)); u.line([2, 41, CW - 3, 41], fill=(230, 200, 110, 255))
# 작은 코인 아이콘 7x7 (x 32)
u.ellipse([32, 16, 38, 22], fill=(150, 160, 180, 255)); u.ellipse([32, 16, 37, 21], fill=(214, 224, 238, 255))
u.point((34, 18), fill=(120, 200, 220, 255)); u.point((35, 18), fill=(120, 200, 220, 255))
from digits import PRICE, PRICE_ORDER, led_glyph, LED_ORDER
# 가격 글꼴: y 0, x 136부터 한 글자당 5칸
for i, ch in enumerate(PRICE_ORDER):
    for yy, rowg in enumerate(PRICE[ch]):
        for xx, v in enumerate(rowg):
            if v == '#': U.putpixel((136 + i * 5 + xx, yy), (255, 255, 255, 255))
# 전광판 글꼴: y 8, x 136부터 한 글자당 6칸
for i, ch in enumerate(LED_ORDER):
    for yy, rowg in enumerate(led_glyph(ch)):
        for xx, v in enumerate(rowg):
            if v == '#': U.putpixel((136 + i * 6 + xx, 8 + yy), (255, 255, 255, 255))
U.save('modern_ui.png')
big = V.crop((0, 0, 256, 160)).resize((768, 480), Image.NEAREST)
bg = Image.new('RGBA', big.size, (40, 36, 44, 255)); bg.alpha_composite(big); bg.save('vending_preview.png')
big = U.resize((1024, 256), Image.NEAREST); bg = Image.new('RGBA', big.size, (40, 36, 44, 255)); bg.alpha_composite(big); bg.save('modern_ui_preview.png')
print('ok')
