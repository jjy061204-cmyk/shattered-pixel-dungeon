# 플래티넘 라운지 창 그림 4판 (12-20 저녁): 원작 녹픽던 창 문법(네 귀퉁이 징 박힌 판·안으로 파인 칸·꺾인 탭·
# 빛 받은 윗줄이 있는 단추)을 라운지 빛깔(바랜 금·포도주빛)로 다시 찍음
#  - interfaces/platinum_shop.png 256x64
#      0줄(y 0~31): 판 PANEL(0,0,24,24,7) · 칸 SLOT(24,0,20,20,4) · 고른 칸 SLOT_SEL(44,0,20,20,5)
#                   탭 TAB(64,0,12,16 / 3,4,3,2) · 고른 탭 TAB_SEL(76,0,12,18 / 3,4,3,3)
#                   단추 BTN(88,0,16,14,4) · 눌림 BTN_DOWN(104,0,16,14,4) · 꺼짐 BTN_OFF(120,0,16,14,4)
#                   알약 PILL(136,0,14,11,4) · 파인 칸 INSET(150,0,14,14,4) · 작은 칩(176,0,7,7)
#                   안쪽 판 GRID(184,0,24,24,6) · 금줄 DIV(208,0,24,3 / 4,0,4,0) · 품절 띠 SOLD(208,4,14,9,4)
#                   값 띠 PRICE(232,0,12,9,4) · 화살표 좌우 켜짐/꺼짐(208,14 / 214,14 / 220,14 / 226,14, 5x7)
#                   보유 표시 HAVE(232,10,10,7,3)
#      1줄(y 32~): 말풍선(0,32,24,20,7) · 꼬리(24,38,7,7) · 이름표(32,32,14,9,4)  ← shop_ui.py 그대로
#  - interfaces/platinum_lounge.png : 머리 판 안쪽 배경(라운지 벽) — 세로 화면 120x52 (0,0), 가로 화면 80x86 (128,0)
# 실행: python3 shop_ui2.py [write]
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_ui as S1

A = S1.A
OUT = '/home/claude/work/px3/'

def hx(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

SHEET = S1.SHEET
P = SHEET.load()
for y in range(32):
    for x in range(256):
        if not (176 <= x < 183 and y < 7): P[x, y] = (0, 0, 0, 0)

K = '#140810'
G1, G2, G3, G4 = '#fff0a8', '#e2b444', '#b08024', '#6e4a14'
W1, W2, W3 = '#3a1424', '#2a0c1a', '#4c1c32'
S0, S1c, S2 = '#12080e', '#22131d', '#4e3448'

def put(x, y, c):
    P[x, y] = hx(c) if isinstance(c, str) else c

def frame(x0, y0, w, h, layers, fill, cut=True):
    """layers: 바깥부터 (위·왼 색, 아래·오른 색) 쌍 목록"""
    for y in range(h):
        for x in range(w):
            if cut and (x in (0, w - 1)) and (y in (0, h - 1)): continue
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d < len(layers):
                tl, br = layers[d]
                lower = (y == h - 1 - d) or (x == w - 1 - d)
                upper = (y == d) or (x == d)
                c = br if (lower and not (upper and min(x, y) == d and (x == d or y == d) and not lower)) else tl
                if lower: c = br
                put(x0 + x, y0 + y, c)
            else:
                put(x0 + x, y0 + y, fill)

def rivet(x0, y0):
    # 원작 창 귀퉁이처럼 네모 징 판 6x6: 바깥 검은 줄, 금판(위·왼 밝음), 가운데 어두운 구멍과 빛점
    pat = ["KKKKKK",
           "KhggdK",
           "KgDDdK",
           "KgDsdK",
           "KdddeK",
           "KKKKKK"]
    pal = {'K': K, 'h': G1, 'g': G2, 'd': G3, 'e': G4, 'D': '#2a1608', 's': G1}
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            put(x0 + i, y0 + j, pal[ch])

# ---- 판 24x24 (여백 7): 검은 줄 · 금테(위·왼 빛) · 짙은 금 홈 · 안쪽 그늘 · 포도주빛 바탕, 네 귀퉁이 징 ----
frame(0, 0, 24, 24, [(K, K), (G2, G3), (G4, G4), (W2, W1)], W1, cut=False)
for x in range(1, 23): put(x, 1, G1)
for y in range(1, 23): put(1, y, G1 if y < 22 else G3)
for (rx, ry) in ((0, 0), (18, 0), (0, 18), (18, 18)): rivet(rx, ry)

# ---- 안쪽 판(카드 깔린 곳) 24x24 (여백 6): 원작 TAB_SET처럼 얇은 테 + 더 어두운 바탕 ----
frame(184, 0, 24, 24, [(K, K), (G4, G3), (S0, W2)], '#1e0a16', cut=False)
for (cx, cy) in ((184, 0), (204, 0), (184, 20), (204, 20)):
    for j in range(4):
        for i in range(4):
            put(cx + i, cy + j, K if i in (0, 3) or j in (0, 3) else (G2 if (i, j) == (1, 1) else G3))

# ---- 칸 20x20 (여백 4): 안으로 파인 칸 (위·왼 어두움, 아래·오른 밝음) ----
frame(24, 0, 20, 20, [(S0, S2), ('#1a0e16', '#36222f')], S1c)
for x in range(2, 18): put(24 + x, 2, '#1c0f18')
# ---- 고른 칸 20x20 (여백 5): 금테 두 겹 + 밝은 바탕 + 네 귀퉁이 금 점 ----
frame(44, 0, 20, 20, [(K, K), (G1, G3), (G4, G4)], '#40182c')
for x in range(3, 17): put(44 + x, 3, '#561f3a')
for (cx, cy) in ((2, 2), (17, 2), (2, 17), (17, 17)): put(44 + cx, cy, G1)

# ---- 탭 12x16 (꺾인 윗모서리, 아래는 열림) ----
def tab(x0, h, edge, fill, top, hi, sel):
    for y in range(h):
        for x in range(12):
            if y == 0 and x in (0, 1, 10, 11): continue
            if y == 1 and x in (0, 11): continue
            corner = (y == 0) or (y == 1 and x in (1, 10)) or x in (0, 11)
            if corner:
                if sel and y >= h - 3: c = fill
                else: c = K
            elif y == 1 or (y == 2 and x in (2, 9)) or x in (1, 10):
                c = edge if not (sel and y >= h - 3 and x in (1, 10)) else fill
                if y == 1 or (y == 2): c = hi
            elif y == 2: c = top
            else: c = fill
            put(x0 + x, y, c)
tab(64, 16, '#4a3446', '#241520', '#302030', '#5a4256', False)
tab(76, 18, G3, '#1e0a16', '#2c1222', G1, True)
# 고른 탭 옆 테: 왼쪽 금, 오른쪽 짙은 금
for y in range(3, 15):
    put(76 + 1, y, G2); put(76 + 10, y, G3)

# ---- 단추 16x14 (원작 RedButton처럼: 검은 줄 · 빛 받은 윗줄 · 위에서 아래로 어두워짐 · 아래 그늘 두 줄) ----
def button(x0, top, bot, hi, sh, dk, pressed=False):
    w, h = 16, 14
    for y in range(h):
        t = y / (h - 1)
        c0, c1 = hx(top), hx(bot)
        mid = tuple(int(c0[i] * (1 - t) + c1[i] * t) for i in range(3)) + (255,)
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)): continue
            if x in (0, w - 1) or y in (0, h - 1): c = K
            elif y == 1 and not pressed: c = hi
            elif y >= h - 3 and not pressed: c = sh if y == h - 3 else dk
            elif x == 1 and not pressed: c = hi
            elif x == w - 2: c = sh
            else: c = mid
            put(x0 + x, y, c)
button(88, '#ffe07a', '#d09a24', '#fff6c8', '#a06c14', '#6e4a14')
button(104, '#d09a24', '#a87414', '#d09a24', '#7a5418', '#6e4a14', pressed=True)
button(120, '#6e6474', '#4a4250', '#8a8290', '#3a3440', '#2a2430')

# ---- 알약 14x11 / 파인 칸 14x14 / 값 띠 12x9 / 보유 10x7 ----
frame(136, 0, 14, 11, [(hx('#06030a', 200), hx('#06030a', 200)), (hx('#8a92a8'), hx('#4e5468'))], hx('#140c18', 215))
frame(150, 0, 14, 14, [(S0, S2), ('#1a0e16', '#36222f')], '#1a0c14')
frame(232, 0, 12, 9, [(hx('#000000', 0), hx('#000000', 0)), (hx('#08040a', 170), hx('#08040a', 170))], hx('#08040a', 170))
frame(232, 10, 10, 7, [(K, K)], '#5a2a10')
for x in range(1, 9): put(232 + x, 11, '#8a4a18')

# ---- 금줄 24x3: 양끝 마름모 + 가운데 줄 ----
for x in range(24):
    put(208 + x, 1, G3)
for ex in (0, 21):
    put(208 + ex + 1, 0, G2); put(208 + ex, 1, G2); put(208 + ex + 1, 1, G1); put(208 + ex + 2, 1, G2); put(208 + ex + 1, 2, G4)
# ---- 품절 띠 14x9 ----
frame(208, 4, 14, 9, [(K, K), ('#ff6a6a', '#8a1020')], '#c81e30')
# ---- 화살표 5x7 ----
arrow = ["..k..", ".kgk.", "kgggk", ".kgk.", "..k.."]
arrow = ["...kk", "..kgk", ".kggk", "kgggk", ".kggk", "..kgk", "...kk"]
for n, (gx, col, flip) in enumerate([(208, G2, True), (214, G2, False), (220, '#5a4256', True), (226, '#5a4256', False)]):
    for j, r in enumerate(arrow):
        for i, ch in enumerate(r):
            if ch == '.': continue
            xx = (4 - i) if not flip else i
            put(gx + xx, 14 + j, K if ch == 'k' else col)

# ---- 말풍선 2판 (12-20 밤): 어두운 포도주빛 안쪽 + 금테 — 원래 글꼴(글자마다 검은 테두리)을 밝은 크림색으로 쓰면 또렷함 ----
def dark_bubble():
    Wd, Hd = 24, 20
    for y in range(Hd):
        for x in range(Wd):
            P[x, 32 + y] = (0, 0, 0, 0)
            if (x in (0, Wd - 1)) and (y in (0, Hd - 1)): continue
            d = min(x, y, Wd - 1 - x, Hd - 1 - y)
            if d == 0: c = K
            elif d == 1: c = G3 if (x == Wd - 2 or y == Hd - 2) else (G1 if (y == 1 or x == 1) else G2)
            elif d == 2: c = G4
            elif y <= 4: c = '#3e1a2c'
            elif y >= Hd - 5: c = '#24091a'
            else: c = '#2e1022'
            put(x, 32 + y, c)
    for (cx, cy) in ((4, 4), (Wd - 5, 4), (4, Hd - 5), (Wd - 5, Hd - 5)):
        put(cx, 32 + cy, G2); put(cx, 32 + cy - 1, G1); put(cx - 1, 32 + cy, G1); put(cx + 1, 32 + cy, G3); put(cx, 32 + cy + 1, G3)
    tail = ["......k", "....kkG", "..kkGww", "kkGwwww", "..kkGww", "....kkD", "......k"]
    pal = {'k': K, 'G': G2, 'D': G3, 'w': '#2e1022'}
    for j, r in enumerate(tail):
        for i, ch in enumerate(r):
            P[24 + i, 38 + j] = (0, 0, 0, 0)
            if ch != '.': put(24 + i, 38 + j, pal[ch])

dark_bubble()

# ---------------- 라운지 벽 (머리 판 안쪽) ----------------
def lounge(w, h, rail_y, lamps):
    im = Image.new('RGBA', (w, h), hx('#26091a'))
    p = im.load()
    # 다마스크 벽지: 8x10 무늬를 엇갈려 반복 (아주 옅게)
    motif = ["...a....",
             "..aba...",
             ".a.b.a..",
             "..aba...",
             "...b....",
             "..a.a...",
             "........",
             "........",
             "........",
             "........"]
    for y in range(rail_y):
        for x in range(w):
            mx = (x + (4 if (y // 10) % 2 else 0)) % 8; my = y % 10
            ch = motif[my][mx]
            if ch == 'a': p[x, y] = hx('#33101f')
            elif ch == 'b': p[x, y] = hx('#3c1426')
    # 위 몰딩
    for x in range(w):
        p[x, 0] = hx(G4); p[x, 1] = hx(G3); p[x, 2] = hx('#1a0610')
    # 등불 빛무리 + 등
    for (lx, ly) in lamps:
        for y in range(h):
            for x in range(w):
                d = math.hypot(x - lx, (y - ly) * 1.2)
                if d < 22:
                    a = (1 - d / 22) ** 2 * 0.28
                    r, g, b, _ = p[x, y]
                    p[x, y] = (int(r + (255 - r) * a * 0.9), int(g + (200 - g) * a * 0.7), int(b + (120 - b) * a * 0.4), 255)
        for y in range(3, ly - 2): p[lx, y] = hx(G4)
        lamp = [".kkk.", "kGgGk", "kyYyk", "kYyYk", ".kGk.", "..k.."]
        pal = {'k': K, 'G': G3, 'g': G2, 'y': '#fff8d0', 'Y': '#ffd870'}
        for j, r in enumerate(lamp):
            for i, ch in enumerate(r):
                if ch != '.': p[lx - 2 + i, ly - 2 + j] = hx(pal[ch])
    # 의자 높이 금 난간
    for x in range(w):
        p[x, rail_y] = hx(K); p[x, rail_y + 1] = hx(G2); p[x, rail_y + 2] = hx(G4); p[x, rail_y + 3] = hx('#1a0a08')
    # 아래 나무 판벽: 판마다 밝은 위·왼, 어두운 아래·오른
    for y in range(rail_y + 4, h):
        for x in range(w):
            p[x, y] = hx('#3a1c12')
    pw = 14
    for px0 in range(2, w - 4, pw + 2):
        x1 = min(w - 3, px0 + pw)
        for y in range(rail_y + 6, h - 2):
            for x in range(px0, x1):
                edge_tl = (y == rail_y + 6 or x == px0)
                edge_br = (y == h - 3 or x == x1 - 1)
                p[x, y] = hx('#5a2e1a') if edge_tl else (hx('#24100a') if edge_br else hx('#44220f'))
    return im

def write_lounge():
    sheet = Image.new('RGBA', (256, 96), (0, 0, 0, 0))
    port = lounge(120, 52, 38, [(28, 8), (66, 8)])
    land = lounge(80, 86, 62, [(16, 14), (64, 14)])
    sheet.alpha_composite(port, (0, 0)); sheet.alpha_composite(land, (128, 0))
    return sheet

if __name__ == '__main__':
    lg = write_lounge()
    pv = Image.new('RGBA', (256, 160), (40, 36, 46, 255))
    pv.alpha_composite(SHEET, (0, 0)); pv.alpha_composite(lg, (0, 64))
    pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save(OUT + 'shop_ui2_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        SHEET.save(A + 'platinum_shop.png')
        lg.save(A + 'platinum_lounge.png')
        print('written')
