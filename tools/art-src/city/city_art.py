# 도시 바깥 기물 그림 (배경 없이). city.py 가 큰 그림 위에 배치함
import sys, random, math
sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image, ImageOps, ImageDraw
from px import M, render, mix, ramp
import props2, props3, street, stalls, parking
from props2 import G, mats

# 기존 기물 함수들이 배경을 깔지 않도록
_noop = lambda bg, im, shadow=True: im
street.on = _noop; stalls.on = _noop; props3.on = _noop

def trim(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im

# ---------------- 나무 ----------------
def canopy(w, h, base, seed, light=(0.32, 0.28), blobs=9):
    """둥근 잎 덩어리 여러 개로 된 나무 윗부분"""
    rnd = random.Random(seed)
    g = G(w, h)
    cx, cy = w / 2, h / 2
    g.ell(cx, cy + 1, w / 2 - 1.5, h / 2 - 2, 'L')
    for i in range(blobs):
        a = rnd.random() * 6.28
        r = rnd.uniform(0.25, 0.55)
        bx = cx + math.cos(a) * (w / 2 - 4) * r * 1.6
        by = cy + math.sin(a) * (h / 2 - 4) * r * 1.4
        g.ell(bx, by, rnd.uniform(3.5, 6), rnd.uniform(3, 5), 'L')
    # 잎 결: 밝고 어두운 점
    for i in range(w * h // 18):
        x, y = rnd.randrange(w), rnd.randrange(h)
        if g.get(x, y) == 'L':
            g.put(x, y, 'l' if (x + y) % 3 else 'h')
    g.outline()
    return render(g.art(), mats(L=M(base, 'sphere', gloss=True, light=light), l=('L', 1), h=('L', 4)))

def street_tree(seed, base=(70, 150, 64)):
    """가로수: 쇠 덮개가 있는 나무 구멍 + 줄기 + 큰 잎"""
    img = Image.new('RGBA', (34, 52), (0, 0, 0, 0))
    can = canopy(34, 30, base, seed)
    g = G(34, 52)
    g.rect(15, 26, 18, 47, 'B'); g.put(14, 44, 'B'); g.put(19, 45, 'B')     # 줄기
    g.vl(16, 30, 46, 'b')
    trunk = render(g.art(), mats(B=M((120, 84, 56), 'cyl', gloss=True), b=('B', 1)))
    img.alpha_composite(trunk)
    img.alpha_composite(can, (0, 4))
    return img

def tree_grate():
    """나무 구멍 쇠 덮개 (바닥에 그림)"""
    g = G()
    g.rect(1, 2, 14, 13, 'F'); g.rect(3, 4, 12, 11, 'S')
    for x in range(3, 13, 2): g.vl(x, 4, 11, 'F')
    g.rect(6, 6, 9, 9, 'D')
    return render(g.art(), mats(F=M((80, 84, 92), 'flat', gloss=True), S=M((90, 70, 50), 'even'), D=M((60, 46, 34), 'even')))

def park_tree(seed, kind=0):
    cols = [(64, 140, 60), (90, 160, 70), (52, 120, 72)]
    img = Image.new('RGBA', (40, 54), (0, 0, 0, 0))
    can = canopy(40, 36, cols[kind % 3], seed, blobs=12)
    g = G(40, 54)
    g.rect(18, 30, 21, 50, 'B'); g.put(17, 49, 'B'); g.put(22, 49, 'B'); g.put(16, 50, 'B'); g.put(23, 50, 'B')
    trunk = render(g.art(), mats(B=M((116, 80, 52), 'cyl', gloss=True)))
    img.alpha_composite(trunk)
    img.alpha_composite(can, (0, 2))
    return img

def shrub(seed, base=(60, 140, 60), flowers=None):
    rnd = random.Random(seed)
    g = G(16, 14)
    g.ell(8, 8, 7.4, 5.6, 'L'); g.ell(5, 6.5, 4, 3.5, 'L'); g.ell(11, 6, 4, 3.5, 'L')
    for i in range(10):
        x, y = rnd.randrange(16), rnd.randrange(14)
        if g.get(x, y) == 'L': g.put(x, y, 'l')
    if flowers:
        for i in range(6):
            x, y = rnd.randrange(3, 13), rnd.randrange(3, 10)
            if g.get(x, y) in 'Ll': g.put(x, y, 'f')
    g.outline()
    return render(g.art(), mats(L=M(base, 'sphere', gloss=True), l=('L', 1), f=M(flowers or (250, 120, 160), 'even')))

# ---------------- 거리 기물 ----------------
def lamp():
    """가로등: 기둥이 1칸 반 높이, 위에 등"""
    g = G(16, 44)
    g.rect(6, 41, 9, 43, 'D'); g.rect(7, 8, 8, 41, 'P')
    g.rect(8, 6, 13, 7, 'P')                     # 팔
    g.rect(10, 7, 14, 9, 'H'); g.hl(10, 14, 10, 'g')   # 등 머리와 불빛
    g.outline()
    return render(g.art(), mats(D=M((60, 64, 74), 'flat', gloss=True), P=M((70, 76, 90), 'cyl', gloss=True),
                                H=M((80, 86, 100), 'flat', gloss=True), g=M((255, 240, 170), 'even', lo=5, hi=5)))

def vending(color=(200, 40, 50)):
    g = G(16, 28)
    g.rect(1, 0, 14, 27, 'B'); g.rect(2, 2, 10, 15, 'w')
    for r, y in enumerate((3, 7, 11)):
        for i, x in enumerate((3, 5, 7, 9)):
            g.vl(x, y, y + 2, '1234'[(i + r) % 4])
    g.hl(2, 10, 6, 'm'); g.hl(2, 10, 10, 'm'); g.hl(2, 10, 14, 'm')
    g.rect(11, 3, 13, 14, 'p'); g.rect(11, 4, 13, 5, 'K'); g.put(12, 8, 'Y'); g.put(12, 11, 'R')
    g.rect(3, 18, 12, 21, 'K'); g.hl(2, 13, 24, 'b'); g.rect(1, 25, 14, 27, 'D')
    g.put(2, 2, 'h'); g.put(3, 3, 'h')
    g.outline()
    return render(g.art(), mats(B=M(color, 'flat', gloss=True), b=('B', 1), w=M((214, 236, 248), 'flat', gloss=True, edge=False),
                                p=M((186, 190, 202), 'flat', gloss=True), K=M((30, 30, 36), 'even'), Y=M((250, 200, 60), 'even'),
                                R=M((230, 60, 60), 'even'), D=M((60, 60, 70), 'even'), h=M((255, 255, 255), 'even', lo=5),
                                **{'1': M((220, 60, 60), 'cyl'), '2': M((60, 160, 90), 'cyl'), '3': M((250, 200, 60), 'cyl'), '4': M((60, 120, 220), 'cyl')}))

def trash_bin():
    g = G(12, 16)
    g.ell(6, 3, 5, 2, 'L'); g.rect(2, 3, 9, 14, 'B'); g.hl(2, 9, 7, 'b'); g.hl(2, 9, 11, 'b'); g.rect(5, 2, 6, 3, 'K')
    g.outline()
    return render(g.art(), mats(L=M((120, 126, 136), 'sphere', gloss=True), B=M((90, 110, 100), 'cyl', gloss=True), b=('B', 1),
                                K=M((30, 30, 34), 'even')))

def bench(facing_down=True):
    """두 칸짜리 나무 벤치 (등받이가 위쪽이면 아래를 봄)"""
    g = G(30, 16)
    if facing_down:
        g.rect(1, 2, 28, 4, 'W'); g.hl(1, 28, 3, 'w')          # 등받이
        g.rect(1, 7, 28, 10, 'S'); g.hl(1, 28, 8, 'w')          # 앉는 판
        for x in (3, 26): g.vl(x, 5, 13, 'I'); g.vl(x + 1, 5, 13, 'I')
    else:
        g.rect(1, 3, 28, 6, 'S'); g.hl(1, 28, 5, 'w')
        g.rect(1, 9, 28, 11, 'W'); g.hl(1, 28, 10, 'w')
        for x in (3, 26): g.vl(x, 6, 14, 'I'); g.vl(x + 1, 6, 14, 'I')
    g.outline()
    return render(g.art(), mats(W=M((170, 112, 62), 'hcyl', gloss=True), S=M((186, 126, 72), 'top', gloss=True), w=('W', 1),
                                I=M((50, 54, 62), 'flat', gloss=True)))

def bus_shelter():
    g = G(46, 36)
    g.rect(0, 0, 45, 4, 'R'); g.hl(0, 45, 5, 'r')              # 지붕
    g.vl(1, 6, 34, 'P'); g.vl(44, 6, 34, 'P')
    g.rect(2, 6, 43, 22, 'g')                                  # 유리 뒷벽
    g.rect(4, 8, 15, 20, 'A'); g.rect(5, 9, 14, 13, 'a')         # 광고판
    g.rect(30, 8, 41, 13, 'Y'); g.hl(31, 40, 10, 'K'); g.hl(31, 38, 12, 'K')   # 노선도
    g.rect(4, 24, 41, 27, 'S'); g.vl(6, 28, 33, 'P'); g.vl(39, 28, 33, 'P')    # 의자
    g.put(3, 7, 'h'); g.put(4, 8, 'h') if False else None
    g.outline()
    return render(g.art(), mats(R=M((40, 110, 200), 'hcyl', gloss=True), r=('R', 1), P=M((150, 156, 170), 'cyl', gloss=True),
                                g=M((190, 220, 236), 'flat', gloss=True, edge=False), A=M((250, 150, 60), 'flat', gloss=True),
                                a=M((255, 230, 160), 'even'), Y=M((250, 230, 120), 'even'), K=M((60, 60, 70), 'even'),
                                S=M((160, 166, 180), 'top', gloss=True)))

def bus_sign():
    g = G(10, 34)
    g.vl(4, 8, 33, 'P'); g.ell(5, 4, 4.4, 4.2, 'B'); g.rect(2, 3, 7, 5, 'W')
    g.outline()
    return render(g.art(), mats(P=M((150, 156, 170), 'cyl', gloss=True), B=M((40, 110, 200), 'sphere', gloss=True), W=M((250, 250, 250), 'even')))

def planter_box(seed, flowers=True):
    """돌 화분 상자 (2칸)"""
    rnd = random.Random(seed)
    g = G(30, 16)
    g.rect(1, 7, 28, 14, 'S'); g.hl(1, 28, 7, 's')
    for x in range(2, 28):
        top = 2 + rnd.randrange(3)
        g.vl(x, top, 6, 'L')
    if flowers:
        cols = 'rypw'
        for i in range(14):
            x = rnd.randrange(2, 28); y = rnd.randrange(2, 5)
            if g.get(x, y) == 'L': g.put(x, y, cols[rnd.randrange(4)])
    g.outline()
    return render(g.art(), mats(S=M((176, 172, 166), 'flat', gloss=True), s=M((210, 206, 200), 'even'), L=M((80, 160, 70), 'sphere'),
                                r=M((240, 70, 90), 'even'), y=M((250, 220, 60), 'even'), p=M((210, 120, 240), 'even'), w=M((250, 250, 250), 'even')))

def round_planter_tree(seed):
    """광장 화분 나무 (둥근 화분 + 작은 나무)"""
    img = Image.new('RGBA', (30, 46), (0, 0, 0, 0))
    can = canopy(28, 24, (80, 160, 70), seed, blobs=8)
    g = G(30, 46)
    g.vl(14, 20, 36, 'B'); g.vl(15, 20, 36, 'B')
    g.ell(15, 40, 12, 5, 'S'); g.rect(3, 36, 26, 42, 'S'); g.ell(15, 36, 12, 3.4, 's'); g.ell(15, 36, 10, 2.4, 'D')
    g.outline()
    pot = render(g.art(), mats(B=M((120, 84, 56), 'cyl'), S=M((190, 186, 178), 'cyl', gloss=True), s=M((214, 210, 204), 'even'),
                               D=M((90, 66, 46), 'even')))
    img.alpha_composite(pot)
    img.alpha_composite(can, (1, 0))
    return img

def booth():
    """주차장 관리 부스"""
    g = G(16, 30)
    g.rect(1, 2, 14, 4, 'R'); g.rect(2, 5, 13, 28, 'W'); g.rect(3, 8, 12, 15, 'g'); g.rect(4, 18, 11, 27, 'D'); g.put(10, 22, 'K')
    g.outline()
    return render(g.art(), mats(R=M((40, 110, 200), 'flat', gloss=True), W=M((236, 238, 242), 'flat', gloss=True),
                                g=M((180, 214, 236), 'flat', gloss=True), D=M((200, 204, 214), 'flat'), K=M((40, 40, 46), 'even')))

def gate_arm():
    g = G(32, 16)
    g.rect(1, 5, 5, 14, 'Y'); g.rect(5, 6, 31, 7, 'A')
    for x in range(8, 31, 6): g.rect(x, 6, x + 2, 7, 'R')
    g.outline()
    return render(g.art(), mats(Y=M((250, 200, 40), 'flat', gloss=True), A=M((250, 250, 250), 'hcyl', gloss=True), R=M((230, 60, 40), 'even')))

def tent(roof, roof2, display_fn, seed):
    """포장마차: 주황 천막 지붕, 투명 비닐 옆면, 앞 진열대 (3칸 x 3칸)"""
    g = G(48, 50)
    # 지붕 (위 2줄 칸) - 앞으로 살짝 내려옴
    for y in range(0, 14):
        inset = max(0, 6 - y // 2)
        g.hl(inset, 47 - inset, y, 'R' if (y // 3) % 2 == 0 else 'r')
    g.hl(0, 47, 14, 'e'); g.hl(0, 47, 15, 'e')
    for x in range(0, 48, 6): g.vl(x + 2, 16, 18, 'e')          # 지붕 끝 주름
    # 비닐 옆면과 뒤
    g.rect(1, 16, 46, 33, 'v'); g.rect(3, 18, 44, 31, 'b')
    g.vl(1, 16, 47, 'P'); g.vl(46, 16, 47, 'P')
    # 뒤쪽 선반
    g.rect(4, 22, 13, 24, 'S'); g.rect(34, 22, 43, 24, 'S')
    for x in (5, 8, 11): g.rect(x, 19, x + 1, 21, 'q')
    for x in (35, 38, 41): g.rect(x, 19, x + 1, 21, 'q')
    # 앞 진열대 (아래 1칸)
    g.rect(2, 34, 45, 47, 'C'); g.hl(2, 45, 34, 'T'); g.hl(2, 45, 35, 'T')
    g.rect(4, 40, 43, 41, 'c')
    extra = display_fn(g)
    g.outline()
    m = mats(R=M(roof, 'hcyl', gloss=True), r=M(roof2, 'hcyl', gloss=True), e=M(mix(roof, (0, 0, 0), 0.25), 'even'),
             v=M((200, 226, 236), 'flat', gloss=True, edge=False), b=M((110, 70, 50), 'flat'), P=M((150, 156, 170), 'cyl'),
             S=M((160, 120, 80), 'top'), q=M((220, 220, 230), 'cyl', gloss=True),
             C=M((190, 120, 64), 'flat', gloss=True), T=M((236, 226, 206), 'top', gloss=True), c=M((150, 90, 46), 'even'))
    m.update(extra)
    return render(g.art(), m)

def d_tteok(g):
    g.ell(16, 35, 10, 2.4, 'K'); g.ell(16, 34.6, 8.4, 1.6, 'r')
    for x in range(9, 24, 3): g.put(x, 34, '9')
    g.rect(30, 30, 40, 35, 'p'); g.hl(31, 39, 30, 'B')
    for x in (32, 35, 38): g.vl(x, 26, 30, 's')
    return {'K': M((50, 50, 56), 'sphere', gloss=True), 'r': M((220, 50, 40), 'sphere', gloss=True), '9': M((240, 140, 110), 'even'),
            'p': M((160, 160, 170), 'cyl', gloss=True), 'B': M((220, 190, 140), 'even'), 's': M((210, 170, 110), 'even')}
def d_fish(g):
    g.rect(6, 31, 27, 35, 'I')
    for x in range(8, 26, 4): g.rect(x, 32, x + 2, 33, 'f')
    for x in (32, 36, 40): g.ell(x, 34, 1.8, 1.4, 'h')
    g.rect(31, 29, 42, 30, 'W')
    return {'I': M((60, 60, 70), 'flat', gloss=True), 'f': M((230, 170, 70), 'sphere', gloss=True), 'h': M((210, 150, 70), 'sphere', gloss=True),
            'W': M((250, 240, 200), 'even')}
def d_skew(g):
    g.rect(6, 33, 41, 35, 'G')
    for x in range(8, 40, 4):
        g.vl(x, 28, 33, 's'); g.rect(x - 1, 29, x + 1, 31, 'c' if x % 8 else 'o')
    return {'G': M((50, 50, 56), 'flat'), 's': M((220, 200, 160), 'even'), 'c': M((170, 80, 40), 'sphere', gloss=True),
            'o': M((240, 230, 220), 'sphere', gloss=True)}
def d_potato(g):
    g.rect(6, 25, 18, 35, 'D'); g.vl(15, 18, 25, 'D'); g.hl(6, 18, 30, 'd')
    for x in (23, 28, 33, 38): g.ell(x, 34, 2.4, 1.4, 'p')
    for x in (25, 31, 37): g.put(x, 32, 'n')
    return {'D': M((50, 50, 56), 'cyl', gloss=True), 'd': M((200, 70, 40), 'even'), 'p': M((140, 60, 90), 'sphere', gloss=True),
            'n': M((120, 70, 40), 'sphere', gloss=True)}

def plastic_table(seed):
    """포장마차 둥근 플라스틱 탁자 + 양옆 둥근 의자 (2칸 너비)"""
    rnd = random.Random(seed)
    tabs = [(206, 52, 46), (52, 108, 200), (226, 140, 36)]
    col = tabs[seed % 3]
    stool = [(60, 120, 210), (214, 64, 52), (60, 150, 90)][(seed + 1 + rnd.randrange(2)) % 3]
    g = G(32, 22)
    # 양옆 의자: 윗면(밝은 타원) + 몸통 (탁자와 1칸 떨어뜨림)
    for x in (4, 27):
        g.rect(x - 2, 13, x + 2, 17, 'S'); g.ell(x, 17, 2.6, 1, 'S')
        g.ell(x, 12.6, 3, 1.5, 's')
    # 탁자 다리와 받침
    g.rect(15, 12, 16, 18, 'L'); g.ell(15.5, 18.5, 4, 1.2, 'L')
    # 탁자 윗면 (두께 2칸)
    g.ell(15.5, 9.5, 9.5, 4, 'D')
    g.ell(15.5, 8, 9.5, 4, 'T')
    # 위: 냄비, 접시, 초록 병, 잔
    g.ell(13, 7.6, 3.4, 2, 'P'); g.ell(13, 7.2, 2.4, 1.2, 'R')
    g.ell(19, 9, 1.8, 0.9, 'W'); g.put(19, 9, 'F')
    g.rect(21, 3, 22, 8, 'B'); g.put(21, 2, 'B'); g.put(22, 2, 'B')
    g.put(9, 9, 'w'); g.put(9, 8, 'w')
    g.outline()
    return render(g.art(), mats(T=M(col, 'top', gloss=True), D=M(mix(col, (0, 0, 0), 0.32), 'flat'),
                                L=M((150, 150, 160), 'cyl'), S=M(mix(stool, (0, 0, 0), 0.2), 'cyl'),
                                s=M(mix(stool, (255, 255, 255), 0.15), 'top', gloss=True),
                                P=M((190, 194, 204), 'top', gloss=True), R=M((214, 70, 40), 'even'),
                                W=M((250, 250, 250), 'even'), F=M((240, 160, 60), 'even'),
                                B=M((60, 170, 90), 'cyl', gloss=True), w=M((236, 244, 252), 'even')))

def lpg():
    g = G(10, 16)
    g.rect(2, 4, 7, 14, 'Y'); g.ell(4.5, 4, 2.6, 1.6, 'Y'); g.rect(3, 1, 6, 2, 'K')
    g.outline()
    return render(g.art(), mats(Y=M((230, 180, 40), 'cyl', gloss=True), K=M((60, 60, 66), 'even')))

def crate_stack(seed):
    rnd = random.Random(seed)
    g = G(16, 18)
    g.rect(1, 9, 14, 16, 'C'); g.hl(1, 14, 12, 'c'); g.rect(3, 2, 12, 8, 'B'); g.vl(7, 2, 8, 'b')
    g.outline()
    return render(g.art(), mats(C=M((60, 120, 210) if rnd.random() < 0.5 else (60, 170, 90), 'flat', gloss=True), c=('C', 1),
                                B=M((200, 150, 90), 'flat', gloss=True), b=M((230, 210, 170), 'even')))

def menu_board(text_col=(250, 250, 240)):
    g = G(14, 22)
    g.rect(1, 1, 12, 15, 'F'); g.rect(2, 2, 11, 14, 'K')
    for y in (4, 7, 10, 13): g.hl(3, 10 - (y % 3), y, 'W')
    g.vl(2, 16, 21, 'F'); g.vl(11, 16, 21, 'F')
    g.outline()
    return render(g.art(), mats(F=M((150, 100, 60), 'flat'), K=M((40, 56, 46), 'flat'), W=M(text_col, 'even')))

# 기존 기물 (배경 없는 판)
def hydrant(): return trim(street.hydrant())
def mailbox(): return trim(street.mailbox())
def bollard(): return trim(street.bollard())
def bikerack(): return trim(street.bikerack())
def cone(): return trim(street.cone())
def phonebooth(): return trim(street.phonebooth())
def recycle(): return trim(street.recycle())
def signpost(): return trim(street.signpost())
def scooter(): return trim(street.scooter())
def boxes(): return trim(street.boxes())
def paymachine(): return trim(street.paymachine())
def car(color, face_right):
    s = parking.car_sprite(color)
    return trim(ImageOps.mirror(s) if face_right else s)
def fountain():
    return props3.fountain()
def site(k):
    fn = {'barrier': stalls.barrier, 'csign': stalls.sign, 'sandpile': stalls.sandpile, 'pipes': stalls.pipes,
          'mixer': stalls.mixer, 'toilet': stalls.toilet}[k]
    return trim(fn())
def fence_panel():
    return stalls.fence(None)
def excavator(): return trim(stalls.excavator())
