# 붉은 고룡 전용 보스 체력바 — interfaces/dragon_hp.png (128x72)
#  원작 boss_hp.png 와 같은 크기·자리(틀 64x16 / 128x30, 막대 47x4 / 96x9)에 맞춰 BossHealthBar 가 고룡일 때만 바꿔 끼움
#   (0,0,64,16)   작은 틀      (64,0,47,4) 작은 체력   (64,5,47,4) 작은 보호막   (112,0,12,12) 작은 용 머리
#   (0,16,128,30) 큰 틀        (0,46,96,9) 큰 체력     (0,55,96,9) 큰 보호막     (100,46,24,24) 큰 용 머리
#  틀: 검붉은 바탕 + 금 테두리 + 비늘 무늬, 숨결 단계(75·50·25%) 자리에 금 눈금
#  체력: 불길 빛깔(위 금빛 → 아래 검붉음), 보호막: 흰 금빛
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from px2 import PAL, render, draw, grid

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'

OL = (34, 14, 14, 255)          # 바깥 선
G1 = (255, 222, 128, 255)       # 금 밝음
G2 = (214, 156, 60, 255)        # 금
G3 = (150, 96, 34, 255)         # 금 그늘
B0 = (40, 12, 14, 255)          # 홈 바닥 (검붉음)
B1 = (62, 20, 22, 255)
B2 = (84, 28, 28, 255)          # 비늘 무늬
NOTCH = (255, 236, 170, 255)

def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), c)

def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): put(im, x, y, c)

def pane(im, x0, y0, s):
    # 초상 칸: 금 테두리(위·왼 밝게, 아래·오른 그늘) + 검붉은 바탕에 비늘 무늬 + 네 귀 금 징
    x1, y1 = x0 + s - 1, y0 + s - 1
    rect(im, x0, y0, x1, y1, OL)
    rect(im, x0 + 1, y0 + 1, x1 - 1, y1 - 1, G2)
    for x in range(x0 + 1, x1): put(im, x, y0 + 1, G1)
    for y in range(y0 + 1, y1): put(im, x0 + 1, y, G1)
    for x in range(x0 + 2, x1): put(im, x, y1 - 1, G3)
    for y in range(y0 + 2, y1): put(im, x1 - 1, y, G3)
    rect(im, x0 + 2, y0 + 2, x1 - 2, y1 - 2, OL)
    rect(im, x0 + 3, y0 + 3, x1 - 3, y1 - 3, B1)
    for y in range(y0 + 3, y1 - 2):
        for x in range(x0 + 3, x1 - 2):
            if (x - x0 + 2 * ((y - y0) // 2 % 2)) % 4 == 0 and (y - y0) % 2 == 0: put(im, x, y, B2)
    for (cx, cy) in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
        put(im, cx, cy, G1 if cy == y0 + 1 else G2)

def trough(im, x0, y0, x1, y1, fx0, fw, notches, horn):
    # 막대 홈: 바깥 선 → 금 테두리 → 안쪽(체력 자리) 검붉음. 끝에 금 뿔
    rect(im, x0, y0, x1, y1, OL)
    rect(im, x0 + 1, y0 + 1, x1 - 1, y1 - 1, G2)
    for x in range(x0 + 1, x1): put(im, x, y0 + 1, G1)
    for x in range(x0 + 1, x1): put(im, x, y1 - 1, G3)
    rect(im, x0 + 2, y0 + 2, x1 - 2, y1 - 2, B0)
    # 비늘 무늬 (홈 바닥: 체력이 줄면 드러남)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x + 2 * (y % 2)) % 4 == 0: put(im, x, y, B1)
    # 숨결 단계 눈금 (위·아래 테두리에 밝은 금, 홈 안에 옅은 줄)
    for n in notches:
        x = fx0 + round(fw * n)
        put(im, x, y0, G1); put(im, x, y0 + 1, NOTCH)
        put(im, x, y1, G1); put(im, x, y1 - 1, NOTCH)
        for y in range(y0 + 2, y1 - 1): put(im, x, y, B2)
    # 끝 뿔 (오른쪽으로 휘어 나온 금 뿔)
    for (dx, dy, c) in horn: put(im, x1 + dx, y0 + dy, c)

def fill(w, h, rows, ember):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w): im.putpixel((x, y), rows[y] + (255,))
    # 불티: 맨 위 줄 근처에 몇 칸 밝게 (불길 결)
    for x in range(w):
        if ember and (x * 7) % 11 == 0: im.putpixel((x, 1 if h > 4 else 0), ember + (255,))
        if h > 4 and (x * 5) % 13 == 0: im.putpixel((x, 2), rows[1] + (255,))
    return im

def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

HEAD12 = grid([
"...C........",
"...cC.......",
"x...cC......",
".xx.dRcYy...",
"...dRhRKER..",
"..YdRRRRRRRR",
"...dRcRKKKKd",
".Y.dRRRfrfd.",
"...drRRrdd..",
".Y.drRRgG...",
"...drRRRgG..",
"..ddrRRRRgG.",
])
HEAD24 = grid([
"......C.................",
"......cC................",
".......cC...............",
"........cC..............",
".........cC.............",
".x.......cCC............",
"..xx......cCC...........",
"....xx...dRcCC..........",
"......xxdRRRRcCYy.......",
".......dRRhRRRRRYYy.....",
"......dRRhhRRRRKEERRh...",
".....YdRRRRRRRRRRRRRKRR.",
"....YydRRRRRRRRRRRRRRRR.",
"......dRcRRRKKKKKKKKKKd.",
"...Y.cdRRRRRRfrfrfrfd...",
"..Yy..dRRRRRRRRRRRRd....",
"......drRRRRRrrrrdd.....",
"..Y..drRRRRgGrr.........",
".Yy..drRRRRggG..........",
".....drRRRRggG..........",
"..Y.drRRRRRggGr.........",
".Yy.drRRRRRRggGr........",
"....drRRRRRRRggGr.......",
"...ddrrRRRRRRRggGr......",
])

def head(rows, w, h):
    PAL.update({'C': (246, 228, 180), 'c': (214, 184, 128), 'x': (160, 122, 78), 'R': (206, 62, 48), 'r': (150, 36, 34),
                'd': (98, 22, 26), 'h': (240, 118, 74), 'Y': (255, 214, 110), 'y': (204, 146, 58), 'E': (255, 244, 150),
                'K': (46, 12, 14), 'f': (250, 240, 214), 'g': (246, 164, 72), 'G': (212, 110, 44)})
    return render(draw({}, rows), w, h)

def main():
    im = Image.new('RGBA', (128, 72), (0, 0, 0, 0))
    # 작은 틀 64x16: 초상 칸 0~15, 홈 14~63 x 1~8 (체력 자리 x15~61, y3~6)
    trough(im, 13, 1, 63, 8, 15, 47, (0.25, 0.5, 0.75), [])
    pane(im, 0, 0, 16)
    # 큰 틀 128x30: 초상 칸 0~29, 홈 28~126 x 16~28 (체력 자리 x30~125, y18~26)
    trough(im, 28, 16, 127, 28, 30, 96, (0.25, 0.5, 0.75), [])
    pane(im, 0, 16, 30)
    # 체력·보호막 막대
    fire_s = [(255, 188, 80), (236, 100, 34), (188, 42, 26), (120, 22, 18)]
    fire_l = [lerp((255, 214, 110), (255, 150, 50), 0), (255, 172, 64), (246, 120, 40), (226, 84, 30), (204, 58, 28),
              (178, 40, 26), (150, 30, 22), (120, 22, 18), (92, 16, 14)]
    sh_s = [(255, 246, 214), (240, 220, 160), (214, 184, 112), (168, 136, 76)]
    sh_l = [lerp((255, 250, 228), (150, 120, 66), t / 8) for t in range(9)]
    im.alpha_composite(fill(47, 4, fire_s, (255, 236, 150)), (64, 0))
    im.alpha_composite(fill(47, 4, sh_s, None), (64, 5))
    im.alpha_composite(fill(96, 9, fire_l, (255, 240, 170)), (0, 46))
    im.alpha_composite(fill(96, 9, sh_l, None), (0, 55))
    # 용 머리
    im.alpha_composite(head(HEAD12, 12, 12), (112, 0))
    im.alpha_composite(head(HEAD24, 24, 24), (100, 46))
    out = sys.argv[1] if len(sys.argv) > 1 else A + 'interfaces/dragon_hp.png'
    im.save(out)
    print('saved', out)

if __name__ == '__main__':
    main()
