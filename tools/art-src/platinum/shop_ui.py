# 도박사 전용 상점(플래티넘 라운지 '래빗 홀') 창 그림 (12-20)
#  - interfaces/platinum_shop.png : 나인패치(판·카드·고른 카드·탭·단추·말풍선·칩 알약)와 작은 칩 아이콘
#  - interfaces/platinum_keeper.png : 상점 주인(사용자가 준 GPT 그림 keeper_src.png를 원래 도트 격자 가까이 110x100으로, 게임에서 1/2로 그림 — 사용자가 이 판을 고름)
#  - (0,32) 꾸민 말풍선 24x20(여백 7) · (24,38) 꼬리 7x7 · (32,32) 이름표 14x9(여백 4)
# 좌표는 WndPlatinumShop 의 상수와 맞출 것. 실행: python3 shop_ui.py [write]
import sys, os
import numpy as np
from PIL import Image, ImageFilter

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/home/claude/work/shop/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

SHEET = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
P = SHEET.load()

def box(x0, y0, w, h, rings, fill, top=None, bottom=None, round_=True):
    """rings: 바깥에서 안으로 테두리 색 목록"""
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            if round_ and (x in (0, w - 1)) and (y in (0, h - 1)):
                continue
            if d < len(rings):
                c = rings[d]
            else:
                c = fill
                if top and y == len(rings): c = top
                if bottom and y == h - 1 - len(rings): c = bottom
            P[x0 + x, y0 + y] = hexc(c)

# 판: 검붉은 벨벳 + 금 테
box(0, 0, 24, 24, ['#140810', '#e0b040', '#7a5418', '#24090f'], '#3a1424', top='#2a0c18')
# 카드
box(24, 0, 24, 24, ['#100810', '#5e5266', '#1e1420'], '#2c1e2a', top='#3c2c3a', bottom='#221822')
# 고른 카드: 금 테 두 겹
box(48, 0, 24, 24, ['#100810', '#ffd860', '#b8861e', '#2a1620'], '#3e2634', top='#54344a')
# 탭 / 고른 탭
box(72, 0, 16, 14, ['#100810', '#4a3a48'], '#241822', top='#302230')
box(88, 0, 16, 14, ['#100810', '#e0b040'], '#7a1a2a', top='#9a2a3a', bottom='#5a1020')
# 금 단추 / 꺼진 단추 (위에서 아래로 밝음 → 어두움)
def btn(x0, cols, edge, hi):
    w, h = 24, 16
    for y in range(h):
        t = y / (h - 1)
        c0, c1 = hexc(cols[0]), hexc(cols[1])
        c = tuple(int(c0[i] * (1 - t) + c1[i] * t) for i in range(3)) + (255,)
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)): continue
            if x in (0, w - 1) or y in (0, h - 1): P[x0 + x, y] = hexc(edge)
            elif y == 1: P[x0 + x, y] = hexc(hi)
            else: P[x0 + x, y] = c
btn(104, ('#ffe48a', '#c48a1c'), '#4a2c08', '#fff6c8')
btn(128, ('#8a8290', '#4e4854'), '#1e1a22', '#aaa2b0')
# 말풍선 + 꼬리(왼쪽)
box(152, 0, 16, 16, ['#5a3a3a', '#fff8ec'], '#fbf2e4')
tail = ["....kk", "..kkWk", "kkWWWk", "..kkWk", "....kk"]
for j, r in enumerate(tail):
    for i, ch in enumerate(r):
        if ch == 'k': P[168 + i, 1 + j] = hexc('#5a3a3a')
        elif ch == 'W': P[168 + i, 1 + j] = hexc('#fbf2e4')
# 작은 플래티넘 칩 7x7
chip = [".kkkkk.", "kSWSWSk", "kWCCCWk", "kSCcCSk", "kWCCCWk", "kSWSWSk", ".kkkkk."]
pal = {'k': '#1a1220', 'S': '#c8d0e0', 'W': '#ffffff', 'C': '#8aa8d8', 'c': '#d8e8ff'}
for j, r in enumerate(chip):
    for i, ch in enumerate(r):
        if ch != '.': P[176 + i, j] = hexc(pal[ch])
# 칩 알약(가진 칩 표시)
box(184, 0, 16, 11, ['#0c0810', '#8a92a8'], '#1c1824', top='#2a2634')
# 금 줄 장식 48x3
for x in range(48):
    P[x, 24] = hexc('#7a5418'); P[x, 25] = hexc('#f0c050'); P[x, 26] = hexc('#7a5418')
for x in (0, 47): P[x, 25] = hexc('#7a5418')

def keeper():
    # 사용자가 고른 판: 원래 도트 격자 가까이(110x113) 48색, 카운터 아래는 잘라 110x100 → 게임에서 1/2로 그림
    src = Image.open(os.path.join(HERE, 'keeper_src.png')).convert('RGB')
    c = src.crop((60, 22, 1220, 1210)).filter(ImageFilter.MedianFilter(5))
    s = c.resize((110, 113), Image.BOX)
    q = s.quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    a = np.array(q).astype(int)
    alpha = np.full(a.shape[:2], 255, np.uint8)
    dark = a.sum(2) < 45
    h, w = dark.shape; seen = np.zeros_like(dark)
    st = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    while st:
        y, x = st.pop()
        if 0 <= y < h and 0 <= x < w and not seen[y, x] and dark[y, x]:
            seen[y, x] = 1; st += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    alpha[seen.astype(bool)] = 0
    im = Image.fromarray(np.dstack([a.astype('uint8'), alpha]), 'RGBA')
    return im.crop((0, 0, 110, 100))

# ---- 12-20 꾸민 말풍선: 갈색 외곽선 + 금테(오른쪽·아래는 짙은 금) + 크림 안쪽(아래 두 줄 그늘) + 네 귀퉁이 금 마름모 ----
def bubble2():
    W, H = 24, 20
    rows = []
    for y in range(H):
        r = ''
        for x in range(W):
            d = min(x, y, W - 1 - x, H - 1 - y)
            corner = (x in (0, W - 1)) and (y in (0, H - 1))
            if corner: r += '.'
            elif d == 0: r += 'k'
            elif d == 1: r += 'D' if (x == W - 2 or y == H - 2) else 'G'
            elif d == 2: r += 'w'
            else: r += 's' if y >= H - 5 else 'c'
        rows.append(list(r))
    for (cx, cy) in ((4, 4), (W - 5, 4), (4, H - 5), (W - 5, H - 5)):
        rows[cy][cx] = 'G'; rows[cy - 1][cx] = 'g'; rows[cy + 1][cx] = 'D'; rows[cy][cx - 1] = 'g'; rows[cy][cx + 1] = 'D'
    pal = {'k': '#3a1e22', 'G': '#e8b840', 'g': '#fff0a0', 'D': '#a06c14', 'w': '#fffaf0', 'c': '#fbf0dc', 's': '#f0e0c4'}
    for y in range(H):
        for x in range(W):
            ch = rows[y][x]
            if ch != '.': P[x, 32 + y] = hexc(pal[ch])
    tail = ["......k", "....kkG", "..kkGww", "kkGwwcc", "..kkGww", "....kkD", "......k"]
    for j, r in enumerate(tail):
        for i, ch in enumerate(r):
            if ch != '.': P[24 + i, 32 + 6 + j] = hexc(pal[ch])
    # 이름표 14x9 (여백 4): 포도주빛 + 금테
    for y in range(9):
        for x in range(14):
            d = min(x, y, 13 - x, 8 - y)
            if (x in (0, 13)) and (y in (0, 8)): continue
            c = '#3a1e22' if d == 0 else ('#e8b840' if d == 1 else ('#9a2234' if y < 4 else '#7a1828'))
            P[32 + x, 32 + y] = hexc(c)

bubble2()

if __name__ == '__main__':
    k = keeper()
    SHEET.resize((256 * 4, 64 * 4), Image.NEAREST).save(OUT + 'shop_ui_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        SHEET.save(A + 'platinum_shop.png')
        k.save(A + 'platinum_keeper.png')
        print('written')
