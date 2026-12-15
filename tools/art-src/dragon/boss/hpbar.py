# 붉은 고룡 전용 보스 체력바 — interfaces/dragon_hp.png (136x82)
#  원작 boss_hp.png 그림을 그대로 두고 둘레에 고룡풍 테두리(검붉은 안쪽 줄 + 금 테두리 + 바깥 선, 네 귀 금 징)만 씌움
#  막대·초상 자리는 원작과 같고, 테두리만 바깥으로 BM(3)칸 넘침 — BossHealthBar 가 고룡일 때만 바꿔 끼움
#   (0,0,70,22)   작은 틀(테두리 포함)   (72,0,47,4) 작은 체력   (72,5,47,4) 작은 보호막   (122,0,12,12) 작은 용 머리
#   (0,22,134,36) 큰 틀(테두리 포함)     (0,58,96,9) 큰 체력     (0,67,96,9) 큰 보호막     (100,58,24,24) 큰 용 머리
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, cv2
from PIL import Image
from px2 import PAL, render, draw, grid

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
BM = 3

CRIMSON = (112, 28, 26, 255)     # 안쪽 줄
GOLD = (226, 172, 74, 255)       # 금 테두리
GOLD_HI = (255, 226, 140, 255)   # 위·왼 (빛)
GOLD_LO = (160, 102, 38, 255)    # 아래·오른 (그늘)
OUTLINE = (40, 14, 14, 255)      # 바깥 선
STUD = (255, 244, 196, 255)

def bordered(frame):
    # 원작 틀 그림 둘레에 테두리 세 겹
    h, w = frame.shape[:2]
    out = np.zeros((h + 2 * BM, w + 2 * BM, 4), np.uint8)
    out[BM:BM + h, BM:BM + w] = frame
    m = (out[..., 3] > 0).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    d1 = cv2.dilate(m, k); d2 = cv2.dilate(d1, k); d3 = cv2.dilate(d2, k)
    ring1 = (d1 > 0) & (m == 0)
    ring2 = (d2 > 0) & (d1 == 0)
    ring3 = (d3 > 0) & (d2 == 0)
    out[ring1] = CRIMSON
    out[ring3] = OUTLINE
    # 금 테두리: 위·왼은 빛, 아래·오른은 그늘
    ys, xs = np.nonzero(ring2)
    for y, x in zip(ys, xs):
        up = y > 0 and d1[y - 1, x] > 0
        left = x > 0 and d1[y, x - 1] > 0
        down = y + 1 < out.shape[0] and d1[y + 1, x] > 0
        right = x + 1 < out.shape[1] and d1[y, x + 1] > 0
        if down or right: c = GOLD_HI
        elif up or left: c = GOLD_LO
        else: c = GOLD
        out[y, x] = c
    # 금 테두리의 모서리(꺾이는 곳)마다 밝은 징
    for y, x in zip(ys, xs):
        n = sum(1 for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= y + dy < out.shape[0] and 0 <= x + dx < out.shape[1] and ring2[y + dy, x + dx])
        diag = sum(1 for dy, dx in ((-1, -1), (-1, 1), (1, -1), (1, 1))
                   if 0 <= y + dy < out.shape[0] and 0 <= x + dx < out.shape[1] and ring2[y + dy, x + dx])
        if n == 2 and diag == 0:
            up_or_down = (0 <= y - 1 and ring2[y - 1, x]) or (y + 1 < out.shape[0] and ring2[y + 1, x])
            left_or_right = (0 <= x - 1 and ring2[y, x - 1]) or (x + 1 < out.shape[1] and ring2[y, x + 1])
            if up_or_down and left_or_right: out[y, x] = STUD
    return out

HEAD_PAL = {'C':(250,236,196),'c':(222,192,138),'x':(168,128,84),'X':(120,86,56),
   'R':(206,62,48),'r':(156,38,36),'d':(104,24,28),'D':(70,16,20),'h':(238,112,72),'H':(255,160,112),
   'Y':(255,220,120),'y':(214,156,62),'O':(150,96,34),
   'E':(255,246,160),'e':(255,176,64),'K':(44,10,12),'f':(250,242,220),'F':(206,190,160),
   'g':(248,170,80),'G':(214,114,46),'q':(170,74,34)}

HEAD12 = grid([
"...C........",
"...cC.......",
"x...xC......",
".xxXdRcYy...",
"...dRhRKER..",
"..YdRRRrRRRh",
"...dRrRKfKfd",
".Yy.dRRKKKd.",
"...drRrfrd..",
".YydrRRgGq..",
"...drRrRgG..",
"..DdrRRRRgG.",
])
HEAD24 = grid([
"......C.................",
"......cC................",
".......cC...............",
"........xC..............",
"x.......ccC.............",
".xc......xcC............",
"..xcc.....ccC...........",
"....xcc..dRxcC..........",
"......XxdRhhRcCYyY......",
".......dRhHhRRRRYyyO....",
"......dRhRrRRRrKEeyRh...",
".....dRRRRRrRRRRrRRRKRhh",
"...YyOdRrRRRRrRRRRRRRRRd",
"..Yy..dRRrRRRrRRrrrrrrrd",
".....xdRrRRRKfKFKfKFKKd.",
"..YyOcXdRRRrKKKKKKKKKd..",
".Yy...drRRRRfKfKFKfrd...",
"......drRrRRRrrrrrdd....",
"..YyO.drRRRrgGqrr.......",
".Yy...drRrRRggGq........",
"......drRRrRqgGG........",
"..YyO.drRrRRRggGq.......",
".Yy...drRRRrRRggGq......",
"....DddrrRRRRRRRggGq....",
])

def head(rows, w, h):
    PAL.update(HEAD_PAL)
    return render(draw({}, rows), w, h)

def main():
    orig = np.asarray(Image.open(A + 'interfaces/boss_hp.png').convert('RGBA'))
    sheet = Image.new('RGBA', (136, 82), (0, 0, 0, 0))
    small = bordered(orig[0:16, 0:64]); large = bordered(orig[16:46, 0:128])
    sheet.alpha_composite(Image.fromarray(small), (0, 0))
    sheet.alpha_composite(Image.fromarray(large), (0, 22))
    # 막대는 원작 그대로
    sheet.alpha_composite(Image.fromarray(orig[0:4, 71:118].copy()), (72, 0))
    sheet.alpha_composite(Image.fromarray(orig[5:9, 71:118].copy()), (72, 5))
    sheet.alpha_composite(Image.fromarray(orig[46:55, 0:96].copy()), (0, 58))
    sheet.alpha_composite(Image.fromarray(orig[55:64, 0:96].copy()), (0, 67))
    sheet.alpha_composite(head(HEAD12, 12, 12), (122, 0))
    sheet.alpha_composite(head(HEAD24, 24, 24), (100, 58))
    out = sys.argv[1] if len(sys.argv) > 1 else A + 'interfaces/dragon_hp.png'
    sheet.save(out)
    print('saved', out)

if __name__ == '__main__':
    main()
