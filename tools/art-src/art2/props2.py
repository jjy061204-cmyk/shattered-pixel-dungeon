# 현대 세계 가게 집기 · 간판 · 점원 (3차: 재질별 자동 명암, 색조 이동, 색 외곽선, 바닥 그림자)
import random
from PIL import Image
from px import M, render, preview, ramp, mix, count_colors

T = Image.open('/home/claude/work/tiles/tiles_modern.png').convert('RGBA')
def tile(c, r): return T.crop(((c-1)*16, (r-1)*16, c*16, r*16))
FLOOR = tile(5, 1)            # 가게 바닥
FACADE = tile(1, 6)           # 건물 앞면

class G:
    """16x16 글자 격자에 도형을 그린 뒤 render()로 명암을 넣음"""
    def __init__(self, w=16, h=16):
        self.w, self.h = w, h
        self.g = [['.'] * w for _ in range(h)]
    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.g[y][x] = c
    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else '.'
    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): self.put(x, y, c)
    def hl(self, x0, x1, y, c): self.rect(x0, y, x1, y, c)
    def vl(self, x, y0, y1, c): self.rect(x, y0, x, y1, c)
    def ell(self, cx, cy, rx, ry, c):
        for y in range(self.h):
            for x in range(self.w):
                if ((x+.5-cx)/rx)**2 + ((y+.5-cy)/ry)**2 <= 1: self.put(x, y, c)
    def outline(self, skip=''):
        filled = [[self.g[y][x] != '.' for x in range(self.w)] for y in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                if filled[y][x]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and filled[ny][nx] and self.g[ny][nx] not in skip:
                        self.g[y][x] = 'k'; break
    def art(self): return '\n'.join(''.join(r) for r in self.g)

# 공통 재질
WOOD   = M((178, 124, 78), 'flat')
WOOD_D = M((120, 80, 52), 'flat')
TOPM   = M((240, 238, 230), 'top', gloss=True)
METAL  = M((170, 176, 188), 'cyl', gloss=True)
METALF = M((170, 176, 188), 'flat', gloss=True)
DARK   = M((58, 62, 74), 'flat', gloss=True)
GLASS  = M((196, 226, 242), 'flat', gloss=True, edge=False)
BASE   = M((92, 88, 96), 'even')
WHITE  = M((242, 242, 238), 'flat', gloss=True)

TRANSPARENT = True   # 가게 바닥은 게임에서 가게별 바닥 그림을 따로 깔므로 집기는 배경 없이 그림
def on_floor(im, shadow=True):
    """바닥 위에 올리고, 아래·오른쪽으로 옅은 그림자"""
    t = Image.new('RGBA', (16, 16), (0, 0, 0, 0)) if TRANSPARENT else FLOOR.copy()
    if shadow:
        sh = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
        for y in range(16):
            for x in range(16):
                if im.getpixel((x, y))[3] > 0:
                    for dx, dy in ((1, 1), (0, 1), (1, 0)):
                        nx, ny = x+dx, y+dy
                        if nx < 16 and ny < 16 and im.getpixel((nx, ny))[3] == 0:
                            sh.putpixel((nx, ny), (20, 20, 50, 90))
        t = Image.alpha_composite(t, sh)
    return Image.alpha_composite(t, im)

def mats(**kw):
    d = {'w': WOOD, 'd': ('w', 1), 'T': TOPM, 'm': METAL, 'f': METALF, 'D': DARK, 'g': GLASS,
         'b': BASE, 'W': WHITE, 'h': ('g', 5)}
    d.update(kw); return d

# ---------------- 계산대 ----------------
def counter_grid():
    g = G()
    g.rect(0, 3, 15, 6, 'T')           # 상판
    g.hl(0, 15, 7, 'e')                # 상판 모서리
    g.rect(0, 8, 15, 14, 'w')          # 앞판
    for x in (3, 7, 11): g.vl(x, 8, 14, 'd')
    g.hl(0, 15, 15, 'b')
    return g
def counter():
    g = counter_grid()
    return on_floor(render(g.art(), mats(e=('T', 2))), shadow=False)
def counter_register():
    g = counter_grid()
    g.rect(4, 0, 10, 4, 'D'); g.rect(5, 1, 9, 3, 's')            # 계산 화면
    g.put(6, 2, 'S'); g.put(7, 2, 'S'); g.put(8, 1, 'S')
    g.rect(6, 5, 8, 5, 'D')                                       # 받침
    g.rect(11, 3, 13, 6, 'D'); g.put(12, 4, 'S')                  # 카드 단말기
    g.rect(2, 4, 3, 6, 'p')                                       # 영수증
    return on_floor(render(g.art(), mats(e=('T', 2), s=M((90, 210, 170), 'flat', gloss=True), S=('s', 5),
                                         p=M((252, 252, 248), 'even'))), shadow=False)
def counter_espresso():
    g = counter_grid()
    g.rect(3, 0, 12, 5, 'm'); g.hl(3, 12, 0, 'f')
    g.rect(5, 2, 6, 3, 'D'); g.rect(9, 2, 10, 3, 'D')
    g.put(5, 5, 'c'); g.put(10, 5, 'c'); g.put(7, 1, 'r'); g.put(8, 1, 'G')
    return on_floor(render(g.art(), mats(e=('T', 2), c=M((250, 250, 250), 'even'), r=M((230, 70, 60), 'even'),
                                         G=M((90, 210, 140), 'even'))), shadow=False)

# ---------------- 음료 냉장고 ----------------
CAN = [(220, 60, 60), (250, 210, 60), (70, 180, 90), (240, 240, 240), (80, 140, 230), (250, 140, 50), (190, 110, 220)]
def fridge():
    g = G()
    g.rect(1, 0, 14, 14, 'W')
    g.rect(1, 0, 14, 1, 'L')                                      # 위쪽 조명 띠
    g.rect(2, 2, 13, 13, 'g')
    g.vl(7, 2, 13, 'W'); g.vl(8, 2, 13, 'W')                      # 문 두 짝
    rnd = random.Random(4)
    cm = {}
    for i, c in enumerate(CAN): cm[str(i)] = M(c, 'cyl', gloss=True)
    for sy in (3, 7, 11):
        g.hl(2, 13, sy + 2, 'f')
        for x in (2, 4, 9, 11):
            c = str(rnd.randrange(len(CAN)))
            g.vl(x, sy, sy + 1, c); g.vl(x + 1, sy, sy + 1, c)
            if rnd.random() < 0.5: g.put(x, sy - 1 if sy > 3 else sy, c)
    g.vl(6, 5, 9, 'f'); g.vl(9, 5, 9, 'f')                        # 손잡이
    g.put(3, 2, 'h'); g.put(4, 3, 'h'); g.put(10, 2, 'h'); g.put(11, 3, 'h')
    g.hl(1, 14, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(L=M((110, 190, 250), 'even', gloss=True), h=(255, 255, 255) and ('g', 5), **cm)))

# ---------------- 진열대 ----------------
def shelf(goods, seed, frame='f', back='B'):
    g = G()
    g.rect(1, 0, 14, 14, back)
    g.vl(1, 0, 14, frame); g.vl(14, 0, 14, frame); g.hl(1, 14, 0, frame)
    rnd = random.Random(seed)
    extra = {}
    for sy in (1, 6, 11):
        g.hl(2, 13, sy + 3, frame)
        goods(g, sy, rnd, extra)
    g.hl(1, 14, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(B=M((204, 208, 216), 'even'), **extra)))
def _mat(extra, key, rgb, shape='flat', gloss=True):
    extra[key] = M(rgb, shape, gloss=gloss); return key
def snacks(g, sy, rnd, ex):
    cols = [(230, 80, 60), (250, 200, 50), (80, 160, 220), (120, 200, 90), (240, 140, 60), (200, 90, 180)]
    x = 2
    while x < 13:
        w = rnd.choice((2, 3)); i = rnd.randrange(len(cols))
        k = _mat(ex, '123456'[i], cols[i], 'sphere')
        g.rect(x, sy, min(13, x + w - 1), sy + 2, k)
        x += w + (1 if rnd.random() < 0.4 else 0)
def noodles(g, sy, rnd, ex):
    _mat(ex, 'c', (250, 248, 242), 'cyl')
    bands = [(230, 70, 50), (240, 170, 40), (60, 140, 200)]
    for x in range(2, 13, 3):
        i = rnd.randrange(3); k = _mat(ex, '789'[i], bands[i], 'cyl')
        g.rect(x, sy, x + 1, sy + 2, 'c'); g.hl(x, x + 1, sy + 1, k)
def meds(g, sy, rnd, ex):
    _mat(ex, 'c', (250, 250, 250), 'cyl')
    boxes = [(120, 200, 150), (130, 170, 240), (240, 150, 150), (240, 220, 140)]
    _mat(ex, 'o', (160, 96, 44), 'cyl')
    x = 2
    while x < 13:
        r = rnd.random()
        if r < 0.35:
            g.vl(x, sy + 1, sy + 2, 'c'); g.put(x, sy, 'q'); ex['q'] = M((80, 170, 120), 'even'); x += 2
        elif r < 0.6:
            g.vl(x, sy, sy + 2, 'o'); x += 2
        else:
            i = rnd.randrange(4); k = _mat(ex, '1234'[i], boxes[i])
            g.rect(x, sy, min(13, x + 1), sy + 2, k); x += 3
def books(g, sy, rnd, ex):
    cols = [(170, 60, 60), (60, 100, 170), (70, 140, 90), (220, 180, 70), (120, 80, 150), (230, 230, 220), (200, 120, 60)]
    for x in range(2, 14):
        i = rnd.randrange(len(cols)); k = _mat(ex, '1234567'[i], cols[i], 'cyl')
        top = sy + rnd.choice((0, 0, 1))
        g.vl(x, top, sy + 2, k)
    if rnd.random() < 0.6:
        x = rnd.randrange(3, 12); g.vl(x, sy, sy + 2, '.'); g.vl(x, sy + 1, sy + 2, '.')

# ---------------- 공구 진열판 ----------------
def tool_rack():
    g = G()
    g.rect(1, 0, 14, 13, 'P')
    for y in range(1, 13, 2):
        for x in range(2, 14, 2): g.put(x, y, 'o')
    g.vl(3, 3, 10, 'H'); g.rect(2, 2, 5, 3, 'f')                   # 망치
    g.vl(8, 3, 10, 'f'); g.rect(7, 2, 9, 3, 'f'); g.put(8, 2, 'P'); g.rect(7, 10, 9, 11, 'f'); g.put(8, 11, 'P')   # 렌치
    g.rect(11, 2, 12, 7, 'f'); g.rect(11, 8, 13, 9, 'R')            # 드라이버
    g.rect(4, 11, 5, 12, 'Y')                                       # 줄자
    g.hl(1, 14, 14, 'w'); g.hl(1, 14, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(P=M((206, 170, 120), 'flat'), o=('P', 1), H=M((140, 92, 56), 'cyl'),
                                         R=M((220, 60, 50), 'cyl', gloss=True), Y=M((250, 200, 40), 'sphere', gloss=True))))

# ---------------- 옷걸이 ----------------
def clothes_rack():
    g = G()
    g.hl(1, 14, 1, 'f'); g.vl(1, 1, 14, 'f'); g.vl(14, 1, 14, 'f')
    cols = [(220, 90, 90), (90, 130, 210), (240, 240, 236), (90, 170, 120)]
    ex = {}
    for i, x in enumerate(range(2, 13, 3)):
        k = '1234'[i]; ex[k] = M(cols[i], 'flat', gloss=True)
        g.put(x + 1, 2, 'f')
        g.rect(x, 3, x + 2, 10, k)
        g.put(x + 1, 3, 'n'); g.put(x + 1, 4, 'n')
    g.hl(0, 15, 14, 'b'); g.hl(0, 15, 15, 'b')
    ex['n'] = M((60, 60, 70), 'even')
    g.outline()
    return on_floor(render(g.art(), mats(**ex)))

def mannequin():
    g = G()
    g.ell(7.5, 1.5, 1.6, 1.6, 'S')                                   # 머리
    g.hl(7, 8, 3, 'S')                                                # 목
    g.rect(5, 4, 10, 10, 'J'); g.hl(4, 11, 4, 'J')                    # 재킷 몸통과 어깨
    g.vl(3, 5, 9, 'J'); g.vl(12, 5, 9, 'J')                           # 소매
    g.put(3, 10, 'S'); g.put(12, 10, 'S')
    g.vl(7, 4, 10, 'z'); g.put(6, 4, 'n'); g.put(9, 4, 'n'); g.put(6, 5, 'n'); g.put(9, 5, 'n')   # 지퍼와 깃
    g.put(5, 7, 'p'); g.put(10, 7, 'p')                               # 주머니
    g.vl(7, 11, 12, 'f'); g.vl(8, 11, 12, 'f'); g.rect(5, 13, 10, 14, 'f')
    g.outline()
    return on_floor(render(g.art(), mats(S=M((240, 226, 206), 'sphere', gloss=True), J=M((60, 92, 170), 'flat', gloss=True),
                                         z=M((210, 214, 226), 'even'), n=M((40, 60, 120), 'even'), p=M((44, 70, 140), 'even'))))
def armor_stand():
    g = G()
    g.ell(7.5, 2.0, 3.0, 2.2, 'm'); g.hl(5, 10, 2, 'D')               # 투구
    g.rect(3, 4, 12, 10, 'A'); g.vl(7, 5, 9, 'a'); g.vl(8, 5, 9, 'a')  # 흉갑
    g.vl(6, 11, 12, 'w'); g.vl(9, 11, 12, 'w'); g.rect(4, 13, 11, 14, 'w')
    g.put(5, 6, 'h'); g.put(4, 5, 'h')
    g.outline()
    return on_floor(render(g.art(), mats(A=M((186, 192, 206), 'sphere', gloss=True, light=(0.3, 0.2)), a=('A', 2), h=('A', 5))))

# ---------------- 카페 ----------------
def cafe_table():
    g = G()
    for x0 in (0, 13):                                                # 의자 (등받이 + 다리)
        g.rect(x0, 2, x0 + 2, 6, 'C'); g.rect(x0, 7, x0 + 2, 8, 'c')
        g.vl(x0, 9, 12, 'C'); g.vl(x0 + 2, 9, 12, 'C')
    g.ell(7.5, 6.0, 5.0, 2.4, 't')                                    # 둥근 탁자 상판
    g.hl(4, 11, 8, 'u')                                               # 상판 두께
    g.vl(7, 9, 13, 'D'); g.vl(8, 9, 13, 'D'); g.hl(5, 10, 14, 'D')
    g.rect(4, 4, 5, 5, 'W'); g.put(6, 5, 'W'); g.put(4, 4, 'K')        # 커피잔
    g.hl(8, 11, 6, 'P'); g.rect(9, 4, 10, 5, 'q'); g.put(9, 4, 'r')    # 접시와 케이크
    g.outline()
    return on_floor(render(g.art(), mats(C=M((150, 100, 64), 'flat', gloss=True), c=('C', 4),
                                         t=M((214, 170, 120), 'flat', gloss=True), u=('t', 1),
                                         K=M((110, 66, 40), 'even'), P=M((236, 238, 244), 'even'),
                                         q=M((252, 228, 200), 'flat'), r=M((230, 40, 60), 'even'))))
def cake_showcase():
    g = G()
    g.rect(0, 2, 15, 12, 'g'); g.hl(0, 15, 2, 'L')
    for x, k in ((2, '1'), (7, '2'), (11, '3')):
        g.rect(x, 7, x + 3, 10, k); g.hl(x, x + 3, 7, 'W'); g.put(x + 1, 6, 'r')
    g.hl(0, 15, 11, 'f')
    g.rect(0, 12, 15, 14, 'w'); g.hl(0, 15, 15, 'b')
    g.put(1, 4, 'h'); g.put(2, 3, 'h'); g.put(9, 4, 'h')
    return on_floor(render(g.art(), mats(L=M((255, 236, 180), 'even', gloss=True), **{'1': M((252, 236, 214), 'flat'),
                                         '2': M((120, 70, 50), 'flat', gloss=True), '3': M((250, 196, 210), 'flat')},
                                         r=M((220, 30, 50), 'sphere', gloss=True))), shadow=False)
def espresso_back():
    g = G()
    g.rect(0, 6, 15, 14, 'w'); g.hl(0, 15, 6, 'T'); g.hl(0, 15, 15, 'b')
    for x in (2, 5, 8, 11): g.vl(x, 7, 14, 'w')
    g.rect(2, 0, 9, 5, 'm'); g.rect(3, 2, 8, 3, 'D'); g.put(4, 4, 'c'); g.put(7, 4, 'c'); g.put(5, 1, 'G')   # 머신
    g.rect(11, 1, 13, 5, 'D'); g.rect(11, 0, 13, 1, 'g'); g.put(12, 1, 'n')                                   # 그라인더
    for x in (2, 6, 10):                                                                                     # 원두 통
        g.rect(x, 9, x + 2, 12, 'J'); g.hl(x, x + 2, 9, 'j'); g.rect(x, 11, x + 2, 12, 'n')
    return on_floor(render(g.art(), mats(c=M((252, 252, 250), 'even'), G=M((90, 210, 140), 'even'),
                                         J=M((210, 230, 240), 'cyl', gloss=True), j=M((160, 120, 90), 'even'),
                                         n=M((110, 66, 36), 'even'))), shadow=False)
def kiosk():
    g = G()
    g.rect(4, 0, 11, 10, 'D'); g.rect(5, 1, 10, 7, 's')
    g.hl(6, 9, 2, 'W'); g.rect(6, 4, 7, 5, 'y'); g.rect(8, 4, 9, 5, 'G'); g.hl(6, 9, 6, 'W')
    g.rect(6, 8, 9, 9, 'f')
    g.vl(7, 11, 13, 'f'); g.vl(8, 11, 13, 'f'); g.hl(5, 10, 14, 'D')
    g.outline()
    return on_floor(render(g.art(), mats(s=M((110, 180, 240), 'flat', gloss=True), y=M((250, 200, 80), 'even'), G=M((110, 220, 140), 'even'))))
def plant():
    g = G()
    rnd = random.Random(9)
    for y in range(0, 10):
        for x in range(2, 14):
            if (x - 7.5) ** 2 / 1.3 + (y - 4.5) ** 2 <= 22 and rnd.random() < 0.9:
                g.put(x, y, 'L')
    for (x, y) in ((4, 3), (10, 2), (7, 5), (11, 6), (5, 7), (8, 1)):
        g.put(x, y, 'l')
    g.rect(5, 10, 10, 14, 'p'); g.hl(4, 11, 10, 'q')
    g.outline()
    return on_floor(render(g.art(), mats(L=M((80, 160, 80), 'sphere', gloss=True, light=(0.35, 0.3)), l=('L', 1),
                                         p=M((196, 112, 70), 'cyl'), q=M((214, 130, 86), 'even', gloss=True))))
def magazine():
    g = G()
    g.rect(2, 2, 13, 14, 'D')
    cols = [(230, 90, 90), (90, 150, 230), (250, 210, 80), (120, 200, 120)]
    ex = {}
    for i, c in enumerate(cols):
        k = '1234'[i]; ex[k] = M(c, 'flat', gloss=True)
        x = 3 + (i % 2) * 5; y = 3 + (i // 2) * 5
        g.rect(x, y, x + 4, y + 4, k); g.hl(x + 1, x + 3, y + 1, 'W'); g.put(x + 2, y + 3, 'W')
    g.hl(2, 13, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(**ex)))

# ---------------- 금은방 (새 집기) ----------------
GOLD = M((240, 196, 70), 'sphere', gloss=True, light=(0.3, 0.3))
VELVET = M((70, 30, 60), 'flat', edge=False)
def jewel_counter():          # 19: 유리 진열 계산대
    g = G()
    g.rect(0, 2, 15, 7, 'v'); g.hl(0, 15, 2, 'g')
    for x in (2, 6, 10, 13):
        g.put(x, 4, 'o'); g.put(x + 1, 4, 'o'); g.put(x, 5, 'o'); g.put(x + 1, 5, 'O')
    g.put(4, 6, 'p'); g.put(8, 3, 'e'); g.put(12, 6, 'p')
    g.hl(0, 15, 8, 'y')                                               # 금색 테두리
    g.rect(0, 9, 15, 14, 'n'); g.hl(0, 15, 15, 'b')
    for x in (3, 7, 11): g.vl(x, 9, 14, 'N')
    g.put(1, 3, 'h'); g.put(9, 3, 'h')
    return on_floor(render(g.art(), mats(v=VELVET, o=GOLD, O=('o', 1), p=M((250, 250, 255), 'even', gloss=True), e=M((90, 210, 230), 'even', gloss=True),
                                         y=M((230, 186, 70), 'hcyl', gloss=True), n=M((80, 44, 40), 'flat', gloss=True), N=('n', 1))), shadow=False)
def jewel_cabinet():          # 20: 벽 진열장 (목걸이, 시계)
    g = G()
    g.rect(1, 0, 14, 14, 'n'); g.rect(2, 1, 13, 13, 'v')
    g.hl(2, 13, 1, 'L')                                               # 진열장 조명
    for sy in (5, 9):
        g.hl(2, 13, sy, 'g')
    # 목걸이
    for i, x in enumerate((3, 9)):
        g.put(x, 2, 'o'); g.put(x + 3, 2, 'o'); g.put(x + 1, 3, 'o'); g.put(x + 2, 3, 'o'); g.put(x + 1, 4, 'e' if i else 'r'); g.put(x + 2, 4, 'O')
    # 시계
    for x in (3, 7, 11):
        g.put(x, 7, 'o'); g.put(x + 1, 7, 'w'); g.put(x + 1, 8, 'o'); g.put(x, 8, 'O')
    # 반지 받침
    for x in (3, 6, 9, 12):
        g.put(x, 11, 'o'); g.put(x, 12, 'O')
    g.hl(1, 14, 14, 'y'); g.hl(1, 14, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(v=VELVET, n=M((80, 44, 40), 'flat', gloss=True), o=GOLD, O=('o', 1),
                                         L=M((255, 236, 170), 'even', gloss=True), e=M((90, 210, 230), 'even', gloss=True),
                                         r=M((230, 40, 70), 'even', gloss=True), w=M((250, 250, 250), 'even'),
                                         y=M((230, 186, 70), 'hcyl', gloss=True))))
def safe():                   # 21: 금고
    g = G()
    g.rect(2, 1, 13, 14, 'S'); g.hl(2, 13, 1, 's')
    g.rect(3, 3, 12, 12, 'Q')
    g.ell(7.5, 7.5, 2.6, 2.6, 'c'); g.put(7, 7, 'C'); g.put(8, 7, 'C'); g.put(7, 6, 'c')
    g.rect(10, 6, 11, 9, 'f')
    g.put(4, 4, 'y'); g.put(11, 4, 'y'); g.put(4, 11, 'y'); g.put(11, 11, 'y')
    g.hl(3, 4, 15, 'b'); g.hl(11, 12, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(S=M((70, 96, 90), 'flat', gloss=True), s=('S', 4), Q=M((84, 110, 104), 'flat', gloss=True),
                                         c=M((200, 204, 214), 'sphere', gloss=True), C=M((60, 60, 70), 'even'),
                                         y=M((230, 186, 70), 'even', gloss=True))))
def scale_counter():          # 22: 계산대 + 저울 + 금괴
    g = counter_grid()
    g.vl(7, 0, 4, 'y'); g.hl(3, 12, 0, 'y')                           # 저울 막대
    g.vl(3, 1, 2, 'm'); g.vl(12, 1, 2, 'm')
    g.hl(2, 4, 3, 'y'); g.hl(11, 13, 3, 'y')                          # 접시
    g.rect(6, 5, 9, 5, 'y')
    g.put(2, 2, 'o'); g.put(3, 2, 'o'); g.put(12, 2, 'O')             # 금 조각
    g.rect(10, 5, 13, 6, 'o'); g.hl(10, 13, 5, 'O')                   # 금괴
    return on_floor(render(g.art(), mats(e=('T', 2), y=M((220, 176, 70), 'even', gloss=True), o=GOLD, O=('o', 5))), shadow=False)
def price_board():            # 23: 오늘의 금 시세 전광판
    g = G()
    g.rect(1, 0, 14, 10, 'D'); g.rect(2, 1, 13, 9, 'K')
    g.hl(3, 6, 2, 'y'); g.hl(8, 12, 2, 'W')                           # 제목줄
    g.hl(3, 5, 4, 'y'); g.hl(8, 11, 4, 'r'); g.put(12, 4, 'r')         # 금 ▲
    g.hl(3, 5, 6, 'W'); g.hl(8, 11, 6, 'G'); g.put(12, 6, 'G')         # 은 ▼
    g.hl(3, 5, 8, 'p'); g.hl(8, 11, 8, 'r')
    g.vl(7, 11, 13, 'f'); g.vl(8, 11, 13, 'f'); g.hl(4, 11, 14, 'D')
    g.outline()
    return on_floor(render(g.art(), mats(K=M((24, 22, 32), 'even'), y=M((255, 210, 80), 'even'), r=M((255, 80, 70), 'even'),
                                         G=M((90, 230, 120), 'even'), p=M((220, 230, 250), 'even'))))

PROPS = [counter, counter_register, counter_espresso, fridge,
         lambda: shelf(snacks, 1), lambda: shelf(noodles, 2), lambda: shelf(meds, 3, back='B'), lambda: shelf(books, 4, frame='w', back='d'),
         tool_rack, clothes_rack, mannequin, cafe_table, kiosk, plant, magazine, cake_showcase,
         armor_stand, espresso_back, lambda: shelf(meds, 11, back='B'),
         jewel_counter, jewel_cabinet, safe, scale_counter, price_board]

# ---------------- 간판 (건물 앞면 위에 덧그림) ----------------
def sign(bg, icon, iconmats, trim=None):
    g = G()
    g.rect(1, 2, 15, 9, 'Z')
    if trim: g.hl(1, 15, 2, 't'); g.hl(1, 15, 9, 't')
    icon(g)
    g.outline()
    im = render(g.art(), dict(Z=M(bg, 'flat', gloss=True, edge=False), t=M(trim or (0, 0, 0), 'hcyl', gloss=True), **iconmats))
    return Image.alpha_composite(FACADE.copy(), im)
IW = M((255, 255, 255), 'even', lo=4, hi=5)
def i_basket(g):
    g.rect(5, 5, 11, 7, 'i'); g.put(4, 5, 'i'); g.put(12, 5, 'i'); g.put(6, 4, 'i'); g.put(10, 4, 'i'); g.hl(7, 9, 3, 'i')
    g.put(7, 6, 'Z'); g.put(9, 6, 'Z')
def i_cup(g):
    g.rect(5, 5, 9, 7, 'i'); g.hl(6, 8, 8, 'i'); g.put(10, 5, 'i'); g.put(11, 6, 'i'); g.put(10, 7, 'i')
    g.hl(4, 11, 8, 'c'); g.put(6, 3, 'c'); g.put(7, 4, 'c'); g.put(8, 3, 'c')
def i_pill(g):
    g.rect(4, 5, 7, 6, 'i'); g.rect(8, 5, 11, 6, 'y'); g.put(3, 5, 'c'); g.put(12, 6, 'y')
    g.hl(5, 10, 4, 'c'); g.hl(5, 10, 7, 'c')
def i_book(g):
    g.rect(4, 3, 7, 8, 'i'); g.rect(9, 3, 12, 8, 'i'); g.vl(8, 3, 8, 'c')
    for y in (4, 6): g.hl(5, 6, y, 'Z'); g.hl(10, 11, y, 'Z')
def i_hammer(g):
    g.rect(5, 3, 11, 5, 'i'); g.rect(8, 6, 9, 8, 'y')
def i_shirt(g):
    g.rect(6, 3, 10, 8, 'i'); g.rect(4, 3, 5, 5, 'i'); g.rect(11, 3, 12, 5, 'i'); g.put(8, 3, 'Z')
def i_ring(g):
    g.ell(8, 6.4, 2.7, 2.2, 'y'); g.ell(8, 6.6, 1.5, 1.1, 'Z')         # 반지
    g.rect(7, 3, 9, 4, 'e'); g.put(8, 2, 'e')                         # 보석
SM = dict(i=IW, c=M((230, 230, 240), 'even', lo=3, hi=4), y=M((250, 210, 90), 'flat', gloss=True), e=M((120, 220, 240), 'sphere', gloss=True))
SIGNS = [sign((40, 140, 72), i_basket, SM), sign((120, 76, 46), i_cup, SM), sign((40, 150, 120), i_pill, SM),
         sign((60, 80, 150), i_book, SM), sign((214, 110, 30), i_hammer, SM), sign((150, 70, 140), i_shirt, SM),
         sign((30, 34, 70), i_ring, SM, trim=(230, 186, 70))]

# ---------------- 점원 (14x14, 2프레임, 가게마다 한 줄) ----------------
SKIN = M((250, 212, 182), 'flat', gloss=False)
SKIN.r[0] = (96, 60, 54)     # 피부 외곽선은 짙은 갈색
SKIN.r[1] = (222, 164, 140)
SKIN.r[2] = (238, 186, 158)
def clerk(art, extra, blink):
    if blink:
        art = art.replace('e', 'l')
    m = dict(s=SKIN, l=('s', 1), e=M((44, 32, 44), 'even', edge=False), m=M((200, 116, 108), 'even', edge=False))
    m.update(extra)
    return render(art, m)

# 몸 기본형: H 머리카락, s 피부, e 눈, m 입, A 윗옷, B 앞치마·겉옷, P 바지, O 신발
CLERKS = [
    # 편의점: 초록 모자와 초록 조끼, 이름표
    ("""
....kkkkkk....
...kCCCCCCk...
..kCCCCCCCCk..
.kccccccccccc.
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kAVVVnVVVVAk.
.ksVVVVVVVVsk.
..kVVVVVVVVk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(C=M((40, 150, 80), 'flat', gloss=True), c=M((30, 110, 60), 'even'), H=M((60, 46, 40), 'flat'),
          A=M((246, 246, 250), 'flat'), V=M((50, 160, 84), 'flat', gloss=True), n=M((250, 250, 240), 'even'),
          P=M((60, 64, 80), 'flat'), O=M((40, 40, 48), 'even'))),
    # 카페: 갈색 머리 묶음, 흰 셔츠, 갈색 앞치마
    ("""
.....kkk......
....kHHHk.....
...kkHHHkk....
..kHHHHHHHk...
..kHHsssHHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kABBBBBBBBAk.
.ksBBBnnBBBsk.
..kBBBBBBBBk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((120, 76, 44), 'flat', gloss=True), A=M((248, 248, 246), 'flat'), B=M((120, 78, 50), 'flat', gloss=True),
          n=M((230, 200, 150), 'even'), P=M((50, 50, 60), 'flat'), O=M((70, 44, 32), 'even'))),
    # 약국: 회색 머리, 안경, 흰 가운, 파란 셔츠
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
..kHssssssHk..
..kGeeGGeeGk..
..ksGGssGGsk..
..kssssssssk..
...kssmmssk...
..kWWAAAAWWk..
.kWWWAAAAWWWk.
.ksWWWWWWWqsk.
..kWWWWWWWWk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((176, 178, 186), 'flat', gloss=True), G=M((70, 80, 110), 'even'), A=M((150, 190, 240), 'flat'),
          W=M((248, 248, 252), 'flat', gloss=True), q=M((80, 140, 220), 'even'), P=M((90, 96, 116), 'flat'), O=M((40, 40, 48), 'even'))),
    # 서점: 긴 적갈색 머리, 둥근 안경, 겨자색 카디건
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
.kHHssssssHHk.
.kHgegssgegHk.
.kHsggssggsHk.
.kHssssssssHk.
.kHHssmmssHHk.
.kHAAAAAAAAHk.
.kBBBBAABBBBk.
.ksBBBBBBBBsk.
..kBBBnnBBBk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((160, 76, 44), 'flat', gloss=True), g=M((150, 110, 60), 'even'), A=M((250, 248, 236), 'flat'),
          B=M((214, 168, 64), 'flat', gloss=True), n=M((250, 240, 210), 'even'), P=M((70, 60, 80), 'flat'), O=M((60, 40, 30), 'even'))),
    # 철물점: 노란 안전모, 주황 작업 조끼와 반사띠
    ("""
....kkkkkk....
...kYYYYYYk...
..kYYYYYYYYk..
.kyyyyyyyyyyk.
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kAVVVAAVVVAk.
.ksRRRRRRRRsk.
..kVVVVVVVVk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(Y=M((250, 200, 40), 'sphere', gloss=True, light=(0.35, 0.3)), y=M((220, 160, 30), 'even'), H=M((50, 40, 34), 'flat'),
          A=M((80, 86, 104), 'flat'), V=M((250, 130, 40), 'flat', gloss=True), R=M((230, 236, 240), 'even', gloss=True),
          P=M((60, 70, 100), 'flat'), O=M((90, 60, 40), 'even'))),
    # 옷가게: 보라 머리, 검은 옷, 분홍 스카프
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
.kHHHsssssHk..
.kHseesseesk..
.kHssssssssk..
.kHssssssssk..
.kHHssmmssk...
..kFFFFFFFFk..
.kAAAAAFAAAAk.
.ksAAAAAAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((160, 86, 190), 'flat', gloss=True), F=M((250, 120, 160), 'flat', gloss=True), A=M((50, 50, 62), 'flat', gloss=True),
          P=M((40, 40, 50), 'flat'), O=M((180, 40, 60), 'even'))),
    # 금은방: 단정한 검은 머리, 남색 조끼, 금색 넥타이, 확대경
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
..kHssssssHk..
..kseesseeLk..
..kssssssLLk..
..kssssssssk..
...kssmmssk...
..kAAAyyAAAk..
.kVVVAyyAVVVk.
.ksVVVyyVVVsk.
..kVVVVVVVVk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((36, 34, 44), 'flat', gloss=True), L=M((200, 230, 250), 'even', gloss=True), A=M((248, 248, 252), 'flat'),
          V=M((40, 50, 100), 'flat', gloss=True), y=M((240, 196, 70), 'flat', gloss=True), P=M((36, 36, 46), 'flat'), O=M((60, 36, 30), 'even'))),
]

def build():
    sheet = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
    props = [fn() for fn in PROPS]
    for i, im in enumerate(props):
        sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
    for i, sg in enumerate(SIGNS):
        sheet.paste(sg, (i * 16, 32))
    csheet = Image.new('RGBA', (28, 14 * len(CLERKS)), (0, 0, 0, 0))
    for i, (art, ex) in enumerate(CLERKS):
        a = clerk(art, ex, True); b = clerk(art, ex, False)
        assert a.size == (14, 14) and b.size == (14, 14), (i, a.size)
        csheet.paste(a, (0, i * 14)); csheet.paste(b, (14, i * 14))
    return sheet, csheet, props

if __name__ == '__main__':
    sheet, csheet, props = build()
    sheet.save('/home/claude/work/art2/modern_props.png'); csheet.save('/home/claude/work/art2/clerks.png')
    S = 5
    pv = Image.new('RGBA', (12 * 16 * S + 20, 3 * 16 * S + 14 * S + 50), (52, 44, 36, 255))
    for i, im in enumerate(props):
        big = im.resize((16 * S, 16 * S), Image.NEAREST); pv.paste(big, (10 + (i % 12) * 16 * S, 10 + (i // 12) * 16 * S))
    for i in range(7):
        sg = sheet.crop((i * 16, 32, i * 16 + 16, 48)).resize((16 * S, 16 * S), Image.NEAREST)
        pv.paste(sg, (10 + i * 16 * S, 20 + 32 * S))
    for i in range(len(CLERKS)):
        c = csheet.crop((14, i * 14, 28, i * 14 + 14)).resize((14 * S, 14 * S), Image.NEAREST)
        pv.paste(c, (10 + i * 18 * S, 30 + 48 * S), c)
    pv.save('/home/claude/work/art2/props_preview.png')
    print('ok')
