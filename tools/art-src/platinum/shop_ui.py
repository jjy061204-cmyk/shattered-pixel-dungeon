# 도박사 전용 상점(플래티넘 라운지 '래빗 홀') 창 그림 (12-20)
#  - interfaces/platinum_shop.png : 나인패치(판·카드·고른 카드·탭·단추·말풍선·칩 알약)와 작은 칩 아이콘
#  - interfaces/platinum_keeper.png : 상점 주인(사용자가 준 GPT 그림 keeper_src.png를 게임 안 1배 도트 60x53으로, 검은 바탕은 투명, 1칸 외곽선)
# 좌표는 WndPlatinumShop 의 상수와 맞출 것. 실행: python3 shop_ui.py [write]
import sys, os
import numpy as np
from PIL import Image, ImageFilter

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/home/claude/work/shop/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

SHEET = Image.new('RGBA', (256, 32), (0, 0, 0, 0))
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
    # 12-20 도트판: 게임 안 1배(60x53)로 줄이고 바깥에 1칸 외곽선 (pixelize.py)
    sys.path.insert(0, HERE)
    from pixelize import pixelize
    src = Image.open(os.path.join(HERE, 'keeper_src.png'))
    c = src.crop((100, 20, 1190, 1075))
    im = pixelize(c, 60, 58, colors=36)
    return im.crop((0, 0, 60, 53))

if __name__ == '__main__':
    k = keeper()
    SHEET.resize((256 * 4, 32 * 4), Image.NEAREST).save(OUT + 'shop_ui_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        SHEET.save(A + 'platinum_shop.png')
        k.save(A + 'platinum_keeper.png')
        print('written')
