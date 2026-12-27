# 현대 세계 도시 전체를 한 장의 그림처럼 그린 뒤, 16x16 칸으로 잘라 게임에 넣음
# 층: 바닥(ground) / 기물 아래쪽(base, 캐릭터 아래) / 기물 위쪽(top, 캐릭터 위)
import sys, random, math, json
sys.path.insert(0, '/home/claude/work/city'); sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image, ImageDraw, ImageFilter
import city_art as A
import trees as TR
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/cinema')
from px import mix

W, H = 56, 62      # 12-27: 공원 자리를 상점가로 바꾸고 아래로 14줄 넓힘 (상점 셋 + 상점가 거리)
PW, PH = W * 16, H * 16
rnd = random.Random(2026)

# ======================= 1. 칸 종류 =======================
# 바닥 종류: X 없음(벽·가게 안), S 인도, P 광장, B 상점가 벽돌길, R 큰길, r 아랫길, K 주차장, A 골목, G 잔디, D 흙
GT = [['X'] * W for _ in range(H)]
TER = [['#'] * W for _ in range(H)]          # 게임 지형: # 벽, . 가게 안, s 간판 벽, + 문, _ 바깥 바닥, o 막힌 기물, @ 도착
def fillg(x0, y0, x1, y1, t, ter='_'):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            GT[y][x] = t; TER[y][x] = ter
SHOPS_TOP = (1, 12, 23, 34, 45)
for sx in SHOPS_TOP:
    for y in range(1, 8):
        for x in range(sx, sx + 10): TER[y][x] = '.'
    TER[8][sx + 3] = 's'; TER[8][sx + 4] = '+'
fillg(1, 9, 54, 10, 'S'); fillg(1, 11, 54, 14, 'R'); fillg(1, 15, 54, 16, 'S')
TER[17][4] = 's'; TER[17][5] = '+'; TER[17][48] = 's'; TER[17][49] = '+'
for y in range(18, 25):
    for x in range(1, 11): TER[y][x] = '.'
    for x in range(45, 55): TER[y][x] = '.'
fillg(12, 17, 43, 25, 'P')
fillg(1, 26, 54, 27, 'S'); fillg(1, 28, 54, 29, 'r'); fillg(1, 30, 54, 31, 'S')
fillg(37, 32, 37, 55, 'G'); fillg(38, 32, 54, 46, 'A')
# 상점가 (예전 공원·공사장 자리와 그 아래, 12-27)
#  과일가게(x1~7)·사탕가게(x12~18) y33~39, 앞면 y40 / 사이 골목 x9~10 / 작은 광장 y41~46
#  치킨집(x1~10)·패스트푸드점(x15~24)·밀키트 가게(x26~35) y48~54, 앞면 y55 / 광장에서 내려오는 골목 x12~13 / 주차장 x38~54 / 상점가 거리 y56~60
def shop(x0, x1, y0, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): TER[y][x] = '.'
    TER[y1 + 1][x0 + 3] = 's'; TER[y1 + 1][x0 + 4] = '+'
fillg(9, 32, 10, 40, 'B'); fillg(1, 41, 18, 46, 'B'); fillg(12, 47, 13, 55, 'B'); fillg(1, 56, 54, 60, 'B'); fillg(38, 47, 54, 55, 'K')
shop(1, 7, 33, 39); shop(12, 18, 33, 39); shop(1, 10, 48, 54); shop(15, 24, 48, 54); shop(26, 35, 48, 54)
# 영화관 (예전 주차장 자리, x19~36 y32~46): 앞벽(간판·포스터·문 둘) / 로비 y33~37 / 가운데 벽(상영관 문 둘) / 상영관 y39~45 / 뒷벽
for y in range(32, 47):
    for x in range(19, 37):
        TER[y][x] = '.' if (20 <= x <= 35 and (33 <= y <= 37 or 39 <= y <= 45)) else '#'
for x in range(22, 26): TER[32][x] = 's'
for x in range(30, 34): TER[32][x] = 's'
TER[32][27] = '+'; TER[32][28] = '+'
TER[38][21] = '+'; TER[38][34] = '+'
TER[23][27] = '@'
CROSS_MAIN = (5, 27, 49); CROSS_SIDE = (10, 27, 45)

# ======================= 2. 바닥 그리기 =======================
G = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
gp = G.load()
def h(x, y, k=0): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 0xffff
def jitter(c, a, x, y, k=0):
    d = (h(x, y, k) % (2 * a + 1)) - a
    return tuple(max(0, min(255, v + d)) for v in c)

def tex_sidewalk(px, py, cx, cy):
    """보도블록: 가로 8 x 세로 4 엇갈린 회색 블록, 가끔 붉은 블록"""
    lx, ly = px % 16, py % 16
    row = ly // 4; off = 4 if row % 2 else 0
    bx = (lx + off) // 8
    var = h(cx * 4 + bx, cy * 4 + row, 1) % 9
    base = (182, 178, 172) if var > 1 else ((176, 140, 128) if var == 0 else (164, 162, 158))
    c = jitter(base, 3, lx // 2, ly // 2, var)
    if ly % 4 == 3 or (lx + off) % 8 == 7: c = mix(c, (110, 106, 102), 0.55)
    if ly % 4 == 0 and (lx + off) % 8 != 7: c = mix(c, (220, 216, 210), 0.3)
    return c
def tex_plaza(px, py, cx, cy):
    """광장: 큰 화강암 판석, 분수 둘레와 가장자리에 짙은 띠"""
    lx, ly = px % 16, py % 16
    fx, fy = (px - 28 * 16) / 16.0, (py - 20.5 * 16) / 16.0
    ring = math.hypot(fx / 1.25, fy)
    band = 4.6 < ring < 5.4 or cy == 25 or cx in (12, 43)
    if band:
        c = (150, 142, 132)
        if lx % 8 == 7 or ly % 8 == 7: c = (120, 112, 104)
    else:
        v = h(cx, cy, 2) % 3
        c = [(212, 204, 190), (204, 198, 186), (218, 212, 200)][v]
        c = jitter(c, 2, lx // 4, ly // 4, cx + cy)
        if lx == 15 or ly == 15: c = (164, 158, 148)
        if lx == 0 or ly == 0: c = mix(c, (236, 232, 224), 0.5)
    return c
def tex_asphalt(px, py, cx, cy, base=(66, 68, 74)):
    lx, ly = px % 16, py % 16
    c = jitter(base, 5, lx, ly, h(cx, cy, 3) % 4)
    if h(lx, ly, h(cx, cy, 4) % 4) % 37 == 0: c = mix(c, (110, 112, 118), 0.5)
    return c
def tex_grass(px, py, cx, cy):
    lx, ly = px % 16, py % 16
    v = h(cx, cy, 5) % 4
    c = jitter((92, 156, 72), 6, lx, ly, v)
    k = h(lx, ly, v) % 23
    if k == 0: c = (70, 130, 58)
    elif k == 1: c = (126, 186, 92)
    elif k == 2 and ly > 0: c = (60, 116, 52)
    return c
def tex_dirt(px, py, cx, cy):
    lx, ly = px % 16, py % 16
    c = jitter((150, 116, 80), 8, lx, ly, h(cx, cy, 6) % 4)
    k = h(lx, ly, h(cx, cy, 7) % 4) % 29
    if k == 0: c = (120, 92, 62)
    elif k == 1: c = (186, 176, 158)
    return c
def tex_alley(px, py, cx, cy):
    lx, ly = px % 16, py % 16
    c = tex_asphalt(px, py, cx, cy, (88, 88, 92))
    if (h(cx, cy, 8) % 19 == 0) and (lx - 7) ** 2 + (ly - 7) ** 2 * 2 < 18 + h(cx, cy, 11) % 12: c = mix(c, (110, 106, 100), 0.6)   # 땜질 자국
    return c
def tex_brick(px, py, cx, cy):
    """상점가: 살구빛 벽돌을 엇갈려 깐 길, 가운데로 밝은 돌 띠"""
    lx, ly = px % 16, py % 16
    row = (py // 4); off = 4 if row % 2 else 0
    bx = (px + off) // 8
    v = h(bx, row, 21) % 6
    c = [(214, 172, 138), (204, 160, 126), (222, 182, 148), (208, 166, 134), (196, 150, 118), (216, 176, 142)][v]
    if cy in (43, 58):                                         # 가운데 띠: 네모 돌
        c = [(224, 214, 198), (214, 204, 188)][h(px // 8, py // 8, 22) % 2]
        if lx % 8 == 7 or ly % 8 == 7: c = (176, 160, 142)
        if ly in (0, 15): c = (150, 120, 98)
        return jitter(c, 2, lx // 2, ly // 2, cx)
    c = jitter(c, 3, lx // 2, ly // 2, v)
    if py % 4 == 3 or (px + off) % 8 == 7: c = mix(c, (128, 90, 70), 0.55)
    elif py % 4 == 0: c = mix(c, (246, 220, 192), 0.3)
    return c
TEX = {'S': tex_sidewalk, 'P': tex_plaza, 'B': tex_brick, 'R': tex_asphalt, 'r': tex_asphalt, 'K': tex_asphalt, 'A': tex_alley,
       'G': tex_grass, 'D': tex_dirt}
for cy in range(H):
    for cx in range(W):
        t = GT[cy][cx]
        if t not in TEX: continue
        fn = TEX[t]
        for ly in range(16):
            for lx in range(16):
                px, py = cx * 16 + lx, cy * 16 + ly
                gp[px, py] = fn(px, py, cx, cy) + (255,)

d = ImageDraw.Draw(G)
WHITE = (242, 242, 236, 255); YEL = (246, 200, 56, 255)
def line(x0, y0, x1, y1, c, w=1): d.line([x0, y0, x1, y1], fill=c, width=w)

# ---- 연석: 인도·광장과 도로가 만나는 곳 ----
def is_road(t): return t in 'RrKA'
CURB = (204, 200, 192, 255); CURB_D = (140, 136, 130, 255); CURB_SH = (40, 42, 48, 255)
for cy in range(H):
    for cx in range(W):
        t = GT[cy][cx]
        if t not in 'SPG': continue
        for (dx, dy) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < W and 0 <= ny < H): continue
            n = GT[ny][nx]
            if n in 'Rr':
                x0, y0 = cx * 16, cy * 16
                if dy == 1:
                    d.rectangle([x0, y0 + 13, x0 + 15, y0 + 15], fill=CURB); line(x0, y0 + 13, x0 + 15, y0 + 13, (230, 228, 222, 255))
                    line(x0, (cy + 1) * 16, x0 + 15, (cy + 1) * 16, CURB_SH)
                if dy == -1:
                    d.rectangle([x0, y0, x0 + 15, y0 + 2], fill=CURB); line(x0, y0 + 2, x0 + 15, y0 + 2, CURB_D)
            if n in 'GD' and t in 'SP':          # 잔디 둘레 경계석
                x0, y0 = nx * 16, ny * 16
                if dy == 1: d.rectangle([x0, y0, x0 + 15, y0 + 1], fill=(196, 192, 184, 255))
                if dy == -1: d.rectangle([x0, y0 + 14, x0 + 15, y0 + 15], fill=(196, 192, 184, 255))
                if dx == 1: d.rectangle([x0, y0, x0 + 1, y0 + 15], fill=(196, 192, 184, 255))
                if dx == -1: d.rectangle([x0 + 14, y0, x0 + 15, y0 + 15], fill=(196, 192, 184, 255))

# ---- 큰길: 4차선 ----
def road_marks(top, rows, cross, center_double=True, lanes=True):
    y0 = top * 16; y1 = (top + rows) * 16
    def in_cross(px): return any((c - 1) * 16 - 10 <= px < (c + 2) * 16 + 10 for c in cross)
    mid = (y0 + y1) // 2
    for px in range(16, (W - 1) * 16):
        if in_cross(px): continue
        if center_double:
            gp[px, mid - 2] = YEL; gp[px, mid + 1] = YEL
        else:
            if (px // 10) % 2 == 0: gp[px, mid - 1] = YEL; gp[px, mid] = YEL
        if lanes and (px // 12) % 2 == 0:
            gp[px, y0 + 16 + 0] = WHITE; gp[px, y0 + 16 - 1] = WHITE
            gp[px, y1 - 16] = WHITE; gp[px, y1 - 16 - 1] = WHITE
    for c in cross:
        x0 = (c - 1) * 16
        for yy in range(y0 + 3, y1 - 3, 7):
            d.rectangle([x0 + 2, yy, x0 + 45, yy + 3], fill=WHITE)
            line(x0 + 3, yy + 4, x0 + 45, yy + 4, (58, 60, 66, 255))
        for sx in (x0 - 7, x0 + 52):
            d.rectangle([sx, y0 + 2, sx + 2, y1 - 3], fill=WHITE)
road_marks(11, 4, CROSS_MAIN, True, True)
road_marks(28, 2, CROSS_SIDE, False, False)
def manhole(cx, cy):
    for yy in range(-5, 6):
        for xx in range(-5, 6):
            dd = xx * xx + yy * yy
            if dd <= 25:
                c = (78, 80, 86) if dd > 16 else (94, 96, 102)
                if dd <= 16 and (xx + yy) % 3 == 0: c = (72, 74, 80)
                gp[cx + xx, cy + yy] = c + (255,)
for (mx, my) in ((12 * 16 + 8, 11 * 16 + 9), (37 * 16 + 4, 13 * 16 + 6), (20 * 16 + 8, 28 * 16 + 8), (46 * 16 + 4, 45 * 16 + 4)):
    manhole(mx, my)
# 빗물받이 (도로 가장자리)
for cx in range(3, 54, 9):
    for cy, yy in ((11, 2), (14, 12), (28, 2)):
        if any(abs(cx - c) <= 2 for c in CROSS_MAIN + CROSS_SIDE): continue
        x0, y0 = cx * 16 + 3, cy * 16 + yy
        d.rectangle([x0, y0, x0 + 9, y0 + 2], fill=(46, 48, 54, 255))
        for k in range(x0 + 1, x0 + 9, 2): gp[k, y0 + 1] = (100, 104, 110, 255)

# ---- 점자블록 (횡단보도 끝) ----
def tactile(cx, cy):
    x0, y0 = cx * 16 + 1, cy * 16 + 1
    d.rectangle([x0, y0, x0 + 13, y0 + 13], fill=(232, 196, 40, 255))
    for yy in range(y0 + 2, y0 + 13, 3):
        for xx in range(x0 + 2, x0 + 13, 3):
            gp[xx, yy] = (250, 222, 90, 255); gp[xx + 1, yy + 1] = (190, 150, 20, 255)
for c in CROSS_MAIN:
    for x in (c - 1, c, c + 1): tactile(x, 10); tactile(x, 15)
for c in CROSS_SIDE:
    for x in (c - 1, c, c + 1): tactile(x, 27); tactile(x, 30)

# 골목: 가운데 배수로, 양옆 연석
for py in range(32 * 16, 47 * 16):
    gp[46 * 16 + 8, py] = (60, 60, 66, 255)
    if py % 6 < 2: gp[46 * 16 + 8, py] = (120, 120, 126, 255)
for py in range(32 * 16, 47 * 16):
    gp[38 * 16, py] = CURB; gp[38 * 16 + 1, py] = CURB_D

# ---- 공원: 굽은 흙길(벽돌), 연못, 꽃밭 ----
def disc(cx, cy, r, fn):
    for yy in range(int(cy - r) - 1, int(cy + r) + 2):
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            if 0 <= xx < PW and 0 <= yy < PH and (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                fn(xx, yy)
def path_px(xx, yy):
    lx, ly = xx % 16, yy % 16
    row = (yy // 4); off = 2 if row % 2 else 0
    c = (196, 150, 112) if ((xx + off) // 4 + row) % 3 else (184, 136, 100)
    if yy % 4 == 3 or (xx + off) % 4 == 3: c = (150, 112, 84)
    gp[xx, yy] = c + (255,)
def edge_px(xx, yy):
    if gp[xx, yy][:3] not in ((196, 150, 112), (184, 136, 100), (150, 112, 84)):
        gp[xx, yy] = (176, 170, 160, 255)
def curve(pts, r):
    for (a, b) in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2) + 1
        for i in range(n + 1):
            t = i / n
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            disc(x, y, r + 1.5, edge_px)
    for (a, b) in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2) + 1
        for i in range(n + 1):
            t = i / n
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            disc(x, y, r, path_px)
T = lambda cx, cy: (cx * 16 + 8, cy * 16 + 8)
# 꽃밭 (공원·광장 가장자리)
def flowerbed(x0, y0, x1, y1, seed):
    r = random.Random(seed)
    cols = [(240, 80, 100), (250, 210, 60), (220, 120, 240), (250, 250, 250), (250, 140, 60)]
    for yy in range(y0 * 16 + 2, y1 * 16 + 14):
        for xx in range(x0 * 16 + 2, x1 * 16 + 14):
            gp[xx, yy] = jitter((70, 52, 40), 8, xx, yy) + (255,)
    for i in range((x1 - x0 + 1) * (y1 - y0 + 1) * 10):
        xx = r.randrange(x0 * 16 + 3, x1 * 16 + 13); yy = r.randrange(y0 * 16 + 3, y1 * 16 + 13)
        gp[xx, yy] = (80, 150, 70, 255); gp[xx, yy - 1] = (100, 170, 80, 255)
        if r.random() < 0.6: gp[xx, yy - 2] = r.choice(cols) + (255,)
    d.rectangle([x0 * 16 + 1, y0 * 16 + 1, x1 * 16 + 14, y0 * 16 + 2], outline=None, fill=(190, 186, 178, 255))
    d.rectangle([x0 * 16 + 1, y1 * 16 + 13, x1 * 16 + 14, y1 * 16 + 14], fill=(160, 156, 148, 255))
    d.rectangle([x0 * 16 + 1, y0 * 16 + 1, x0 * 16 + 2, y1 * 16 + 14], fill=(176, 172, 164, 255))
    d.rectangle([x1 * 16 + 13, y0 * 16 + 1, x1 * 16 + 14, y1 * 16 + 14], fill=(160, 156, 148, 255))
flowerbed(12, 18, 13, 18, 1); flowerbed(42, 18, 43, 18, 2); flowerbed(12, 24, 13, 24, 3); flowerbed(42, 24, 43, 24, 4)
# 상점가 주차장: 칸 줄과 가운데 화살표
for y in range(48, 56):
    for x0, x1 in ((39 * 16 - 4, 41 * 16 + 4), (52 * 16 - 4, 54 * 16 + 4)): d.rectangle([x0, y * 16 - 1, x1, y * 16], fill=(214, 214, 210, 255))
for x in (39 * 16 - 5, 54 * 16 + 4): d.rectangle([x, 48 * 16 - 1, x, 55 * 16], fill=(214, 214, 210, 255))
for ax, dn in ((44, True), (48, False)):
    X, Y = ax * 16 + 8, 51 * 16
    d.rectangle([X - 1, Y - 10, X + 1, Y + 10], fill=(214, 214, 210, 255))
    for k in range(6): d.rectangle([X - k, (Y + 15 - k) if dn else (Y - 15 + k), X + k, (Y + 15 - k) if dn else (Y - 15 + k)], fill=(214, 214, 210, 255))

# ======================= 3. 기물 =======================
BASE = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
TOP = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
SH = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))     # 그림자 (바닥에 합침)
shd = ImageDraw.Draw(SH)
OBJ_KEY = [[None] * W for _ in range(H)]
SOLID = [[False] * W for _ in range(H)]
OBJS = []
SPECIAL = {'vendors': [], 'stalls': []}
def place(img, x, y, fw=1, fh=1, key=None, solid=True, dx=0, dy=0, shadow=(10, 4), ax=None):
    """img 를 칸 (x, y)를 바닥(아래 왼쪽)으로 하는 fw x fh 자리에 둠"""
    sw, sh = img.size
    px = x * 16 + (fw * 16 - sw) // 2 + dx if ax is None else x * 16 + ax
    py = (y + 1) * 16 - sh + dy
    OBJS.append((y, px, py, img, x, y, fw, fh, shadow))
    for yy in range(y - fh + 1, y + 1):
        for xx in range(x, x + fw):
            if key: OBJ_KEY[yy][xx] = key
            SOLID[yy][xx] = solid
            if solid: TER[yy][xx] = 'o'
def flush():
    for (_, px, py, img, x, y, fw, fh, shadow) in sorted(OBJS, key=lambda o: (o[0], o[1])):
        if shadow:
            cx = x * 16 + fw * 8; cy = (y + 1) * 16 - 3
            shd.ellipse([cx - shadow[0], cy - shadow[1], cx + shadow[0], cy + shadow[1] - 1], fill=(20, 24, 40, 70))
        foot_top = (y - fh + 1) * 16; foot_l = x * 16; foot_r = (x + fw) * 16
        b = Image.new('RGBA', img.size, (0, 0, 0, 0)); t = Image.new('RGBA', img.size, (0, 0, 0, 0))
        bp, tp, ip = b.load(), t.load(), img.load()
        for yy in range(img.height):
            for xx in range(img.width):
                p = ip[xx, yy]
                if p[3] == 0: continue
                gx, gy = px + xx, py + yy
                if gy >= foot_top and foot_l <= gx < foot_r: bp[xx, yy] = p
                else: tp[xx, yy] = p
        BASE.alpha_composite(b, (px, py)); TOP.alpha_composite(t, (px, py))

def free(x, y): return TER[y][x] == '_' and OBJ_KEY[y][x] is None

# ---- 위쪽 거리 ----
grate = A.tree_grate()
def street_tree(x, y, seed):
    # 나무 구멍 덮개는 바닥에, 나무는 기물
    G.alpha_composite(grate, (x * 16, y * 16))
    kind = TREE_PLAN.get((x, y), 'zelkova')
    img = {'ginkgo': lambda: TR.ginkgo(seed), 'ginkgo_gold': lambda: TR.ginkgo(seed, True), 'cherry': lambda: TR.cherry(seed),
           'maple': lambda: TR.maple(seed), 'zelkova': lambda: TR.zelkova(seed, rnd.choice([(70, 150, 64), (64, 138, 72)]))}[kind]()
    place(img, x, y, key=TREE_KEY[kind], shadow=(13, 4))
# 가로수 종류: 큰길 위쪽은 은행나무 길, 큰길 아래·아랫길은 느티나무·벚나무·단풍나무가 섞임
TREE_PLAN = {(9, 10): 'ginkgo', (21, 10): 'ginkgo_gold', (33, 10): 'ginkgo', (44, 10): 'ginkgo_gold',
             (8, 16): 'zelkova', (22, 16): 'cherry', (30, 16): 'zelkova', (47, 16): 'cherry',
             (3, 27): 'maple', (15, 27): 'cherry', (21, 27): 'zelkova', (33, 27): 'maple', (39, 27): 'cherry', (51, 27): 'ginkgo_gold',
             (4, 31): 'zelkova', (16, 31): 'maple', (40, 31): 'ginkgo', (50, 31): 'cherry'}
TREE_KEY = {'ginkgo': 'ginkgo', 'ginkgo_gold': 'ginkgo', 'cherry': 'cherry_tree', 'maple': 'maple_tree', 'zelkova': 'street_tree',
            'pine': 'pine_tree', 'birch': 'birch', 'willow': 'willow', 'metasequoia': 'metasequoia'}
def lamp(x, y): place(A.lamp(), x, y, key='lamp', shadow=(4, 2), dx=-3)
def bollard(x, y): place(A.bollard(), x, y, key='bollard', shadow=(3, 2))
for y in (10, 15):
    for c in CROSS_MAIN:
        bollard(c - 2, y); bollard(c + 2, y)
for x in (9, 21, 33, 44): street_tree(x, 10, x)
for x in (14, 38, 54): lamp(x, 10)
for x in (8, 22, 30, 47): street_tree(x, 16, x + 7)
for x in (10, 32, 44, 54): lamp(x, 15) if x != 54 else None
# 가게 앞 (건물 쪽 줄)
def vending(x, y, col=(200, 40, 50)): place(A.vending(col), x, y, key='vending', shadow=(7, 3))
vending(10, 9); vending(32, 9, (40, 110, 200)); vending(53, 9)
place(A.planter_box(1), 1, 9, 2, 1, key='planter'); place(A.planter_box(2), 19, 9, 2, 1, key='planter')
place(A.planter_box(3), 41, 9, 2, 1, key='planter'); place(A.planter_box(4), 30, 9, 2, 1, key='planter')
place(A.mailbox(), 13, 9, key='mailbox', shadow=(5, 2)); place(A.phonebooth(), 43, 9, key='phone_booth', shadow=(6, 2))
place(A.trash_bin(), 22, 9, key='trash_bin', shadow=(5, 2)); place(A.recycle(), 47, 9, key='recycle_bins', shadow=(7, 2))
place(A.hydrant(), 7, 15, key='hydrant', shadow=(4, 2)) if False else None
place(A.hydrant(), 19, 15, key='hydrant', shadow=(4, 2))
place(A.bikerack(), 13, 16, key='bike_rack', shadow=(7, 2)); place(A.bikerack(), 41, 16, key='bike_rack', shadow=(7, 2))
# 버스 정류장 (아래쪽 인도 차도 쪽)
place(A.bus_shelter(), 34, 16, 3, 1, key='bus_stop', shadow=(22, 3))
place(A.bus_sign(), 37, 15, key='bus_stop', shadow=(3, 2))
place(A.trash_bin(), 38, 16, key='trash_bin', shadow=(5, 2))
place(A.signpost(), 25, 16, key='signpost', shadow=(4, 2))
# ---- 광장 ----
place(A.fountain(), 25, 21, 6, 3, key='fountain', shadow=None)
for (x, y) in ((15, 19), (40, 19), (15, 23), (40, 23)):
    place((TR.topiary if x == 15 else TR.cone_planter)(x * 3 + y), x, y, key='planter_tree', shadow=(12, 3))
place(A.bench(True), 22, 18, 2, 1, key='bench'); place(A.bench(True), 32, 18, 2, 1, key='bench')
place(A.bench(False), 21, 24, 2, 1, key='bench'); place(A.bench(False), 33, 24, 2, 1, key='bench')
for (x, y) in ((19, 20), (36, 20), (19, 24), (36, 24)): lamp(x, y)
place(A.trash_bin(), 24, 18, key='trash_bin', shadow=(5, 2)); place(A.trash_bin(), 31, 24, key='trash_bin', shadow=(5, 2))
for x in (14, 20, 35, 41): bollard(x, 25)
place(A.planter_box(5), 16, 25, 2, 1, key='planter'); place(A.planter_box(6), 38, 25, 2, 1, key='planter')
# ---- 아래쪽 인도 ----
for y in (26, 31):
    for c in CROSS_SIDE:
        pass
for x in (3, 15, 21, 33, 39, 51): street_tree(x, 27, x * 11)
for x in (8, 36, 48): lamp(x, 27)
for x in (4, 16, 40, 50): street_tree(x, 31, x * 13 + 1)
for x in (33, 21): lamp(x, 30)
for c in CROSS_SIDE: bollard(c - 2, 27); bollard(c + 2, 27); bollard(c - 2, 30); bollard(c + 2, 30)
place(A.mailbox(), 2, 26, key='mailbox', shadow=(5, 2)); place(A.signpost(), 18, 26, key='signpost', shadow=(4, 2))
place(A.trash_bin(), 30, 26, key='trash_bin', shadow=(5, 2)); place(A.hydrant(), 44, 26, key='hydrant', shadow=(4, 2))
vending(24, 26, (60, 150, 90))
place(A.phonebooth(), 54, 31, key='phone_booth', shadow=(6, 2)); place(A.bikerack(), 1, 31, key='bike_rack', shadow=(7, 2))
# ---- 상점가 (12-27) ----
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/market')
import market_art as MA
def tree_at(x, y, k, seed):
    G.alpha_composite(grate, (x * 16, y * 16))
    fn = {'ginkgo': TR.ginkgo, 'ginkgo_gold': lambda q: TR.ginkgo(q, True), 'cherry': TR.cherry, 'maple': TR.maple, 'zelkova': TR.zelkova, 'pine': TR.pine, 'birch': TR.birch, 'metasequoia': TR.metasequoia, 'willow': TR.willow}[k]
    place(fn(seed), x, y, key=TREE_KEY[k], shadow=(13, 4))
def goods(fn, x, y, key): place(fn(), x, y, key=key, shadow=(7, 3))
# 광장: 가게 앞 진열, 나무 둘레 벤치, 화단
goods(lambda: MA.crate('orange'), 1, 41, 'fruit_stand'); goods(lambda: MA.crate('watermelon'), 2, 41, 'fruit_stand'); goods(lambda: MA.crate('apple'), 7, 41, 'fruit_stand')
goods(MA.gumball, 12, 41, 'gumball'); goods(MA.giant_lolly, 18, 41, 'giant_lolly')
tree_at(4, 45, 'cherry', 3); tree_at(15, 45, 'cherry', 8)
place(A.bench(True), 1, 44, 2, 1, key='bench'); place(A.bench(True), 6, 44, 2, 1, key='bench'); place(A.bench(True), 17, 44, 2, 1, key='bench')
place(A.planter_box(11), 1, 46, 2, 1, key='planter'); place(A.planter_box(12), 7, 46, 2, 1, key='planter'); place(A.planter_box(13), 17, 46, 2, 1, key='planter')
place(TR.topiary(5), 10, 44, key='planter_tree', shadow=(12, 3))
place(A.menu_board(), 9, 41, key='menu_board', shadow=(5, 2)) if False else None
lamp(11, 46); place(A.trash_bin(), 10, 46, key='trash_bin', shadow=(5, 2)); place(A.signpost(), 11, 42, key='signpost', shadow=(4, 2))
# 거리: 가로수·가로등·벤치 (아랫줄), 가게 앞 입간판과 야외 탁자
for x, k, sd in ((3, 'zelkova', 5), (10, 'maple', 4), (17, 'ginkgo_gold', 6), (24, 'cherry', 12), (31, 'pine', 3), (38, 'metasequoia', 2), (45, 'birch', 7), (52, 'willow', 4)): tree_at(x, 60, k, sd)
for x in (7, 21, 35, 49): lamp(x, 60)
for x in (5, 12, 19, 26, 33, 41, 47): place(A.bench(False), x, 60, 2, 1, key='bench') if free(x, 60) and free(x + 1, 60) else None
for i, (x, y) in enumerate(((1, 58), (7, 58))): place(A.plastic_table(i * 2), x, y, 2, 1, key='plastic_table', shadow=(14, 3))
place(A.menu_board(), 7, 56, key='menu_board', shadow=(5, 2)); place(A.menu_board((255, 220, 120)), 21, 56, key='menu_board', shadow=(5, 2)); place(A.menu_board(), 32, 56, key='menu_board', shadow=(5, 2))
place(A.planter_box(21), 1, 56, 2, 1, key='planter'); place(A.planter_box(22), 23, 56, 2, 1, key='planter'); place(A.planter_box(23), 26, 56, 2, 1, key='planter')
vending(14, 56, (60, 150, 90)); place(A.trash_bin(), 15, 56, key='trash_bin', shadow=(5, 2)); place(A.scooter(), 35, 56, key='scooter', shadow=(7, 2)); place(A.boxes(), 34, 56, key='boxes', shadow=(7, 2))
place(A.bikerack(), 37, 57, key='bike_rack', shadow=(7, 2)) if free(37, 57) else None
place(A.recycle(), 54, 60, key='recycle_bins', shadow=(7, 2)); place(A.phonebooth(), 54, 57, key='phone_booth', shadow=(6, 2))
# 주차장: 차 다섯, 정산기, 라바콘
for (x, y, col, right) in ((39, 48, (206, 60, 56), True), (39, 50, (240, 240, 236), True), (39, 53, (70, 110, 200), True), (52, 49, (64, 68, 80), False), (52, 52, (236, 186, 70), False)):
    place(A.car(col, right), x, y, 2, 1, key='parked_car', shadow=(14, 4))
place(A.paymachine(), 38, 55, key='pay_machine', shadow=(5, 2)) if free(38, 55) else None
place(A.cone(), 54, 55, key='cone', shadow=(4, 2)); place(A.cone(), 52, 55, key='cone', shadow=(4, 2)); place(A.lamp(), 46, 47, key='lamp', shadow=(4, 2), dx=-3)
# 생울타리 (이어진 덤불)
def hedge_col(x, y0, y1, gaps=()):
    for y in range(y0, y1 + 1):
        if y in gaps: continue
        img = A.shrub(x * 31 + y, base=(52, 124, 58))
        place(img, x, y, key='hedge', shadow=None, dy=1)
hedge_col(37, 33, 55)
# ---- 영화관 앞 ----
import cinema_art as CA
place(CA.lightbox(0), 24, 31, key='movie_poster', shadow=(7, 2)); place(CA.lightbox(1), 31, 31, key='movie_poster', shadow=(7, 2))
place(CA.lightbox(2), 34, 31, key='movie_poster', shadow=(7, 2))
# ---- 먹자골목: 천막 4개, 탁자, 줄전구 ----
TENTS = [(39, 'tteokbokki', A.d_tteok), (43, 'fishbread', A.d_fish), (47, 'skewer', A.d_skew), (51, 'potato', A.d_potato)]
ROOFS = [((210, 70, 40), (236, 110, 60)), ((220, 120, 40), (240, 160, 70)), ((214, 90, 40), (240, 140, 60)), ((200, 110, 50), (226, 150, 80))]
for i, (x, kind, fn) in enumerate(TENTS):
    place(A.tent(ROOFS[i][0], ROOFS[i][1], fn, i), x, 35, 3, 3, key='stall_' + kind, shadow=(26, 4))
    SOLID[34][x + 1] = False; TER[34][x + 1] = '_'          # 주인 자리
    SPECIAL['vendors'].append((x + 1, 34, kind.upper()))
    place(A.menu_board(), x + 3, 36, key='menu_board', shadow=(5, 2)) if x < 51 else None
for x in (42, 46, 50):
    place(A.lpg(), x, 34, key='lpg', shadow=(4, 2)); place(A.crate_stack(x), x, 33, key='crates', shadow=(6, 2))
TABLES = [(39, 38), (43, 38), (47, 38), (51, 38), (41, 41), (45, 41), (49, 41), (39, 44), (43, 44), (47, 44), (51, 44)]
for i, (x, y) in enumerate(TABLES):
    if free(x, y) and free(x + 1, y): place(A.plastic_table(i), x, y, 2, 1, key='plastic_table', shadow=(14, 3))
place(A.scooter(), 54, 46, key='scooter', shadow=(7, 2)); place(A.recycle(), 38, 46, key='recycle_bins', shadow=(7, 2))
place(A.boxes(), 53, 33, key='boxes', shadow=(7, 2)); place(A.boxes(), 38, 33, key='boxes', shadow=(7, 2))
vending(54, 38, (200, 40, 50))
# 줄전구 기둥과 전구 줄 (위층)
def pole(x, y): place(A.lamp() if False else pole_img, x, y, key='light_pole', shadow=(3, 2))
pg = G_ = None
from props2 import G as GG, render as RR, mats as MM, M as MM2
gg = GG(6, 40); gg.vl(2, 2, 39, 'P'); gg.vl(3, 2, 39, 'P'); gg.outline()
pole_img = RR(gg.art(), MM(P=MM2((90, 70, 50), 'cyl')))
for (x, y) in ((38, 37), (54, 37), (38, 42), (54, 42)): pole(x, y)
td = ImageDraw.Draw(TOP)
def lights(x0, y0, x1, y1, sag):
    pts = []
    n = 60
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        pts.append((x, y))
    td.line(pts, fill=(40, 34, 30, 255), width=1)
    cols = [(255, 230, 140), (255, 180, 120), (255, 250, 210)]
    for i in range(3, n, 5):
        x, y = pts[i]
        gl = Image.new('RGBA', (9, 9), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([0, 0, 8, 8], fill=(255, 210, 120, 46))
        TOP.alpha_composite(gl, (int(x) - 4, int(y) - 3))
        td.ellipse([x - 1, y, x + 1, y + 2], fill=cols[i % 3] + (255,))
for (yy) in (37, 42):
    lights(38 * 16 + 3, yy * 16 - 22, 54 * 16 + 3, yy * 16 - 22, 12)

# 상점가: 골목 입구 간판 아치와 줄전구 (위층)
def arch():
    g = MA.G(64, 34)
    g.rect(2, 8, 5, 33, 'P'); g.rect(58, 8, 61, 33, 'P'); g.rect(0, 5, 63, 17, 'Z'); g.rect(2, 7, 61, 15, 'z')
    for x in range(1, 63, 3): g.put(x, 5, 'b'); g.put(x, 17, 'b')
    CA.FONT.update({'K': ["101", "101", "110", "101", "101"], 'T': ["111", "010", "010", "010", "010"]})
    CA.text(g, 19, 9, 'MARKET', 'w')
    for x, c in ((6, 'r'), (10, 'y'), (51, 'g'), (55, 'r')): g.ell(x + 1, 11, 2, 2, c)
    g.hl(24, 39, 3, 'Z'); g.hl(27, 36, 2, 'Z'); g.hl(29, 34, 1, 'Z'); g.put(31, 2, 'b'); g.put(32, 2, 'b'); g.outline()
    return RR(g.art(), MM(P=MM2((92, 70, 54), 'cyl', gloss=True), Z=MM2((206, 92, 48), 'hcyl', gloss=True), z=MM2((66, 38, 34), 'flat', edge=False), b=MM2((255, 236, 150), 'even', lo=4, hi=5, edge=False),
                           w=MM2((255, 248, 226), 'even', lo=4, hi=5, edge=False), r=MM2((230, 60, 60), 'sphere', gloss=True), y=MM2((250, 206, 80), 'sphere', gloss=True), g=MM2((110, 200, 100), 'sphere', gloss=True)))
TOP.alpha_composite(arch(), (8 * 16, 31 * 16 - 2))
lights(1 * 16 + 2, 41 * 16 + 2, 19 * 16 - 2, 41 * 16 + 2, 12); lights(1 * 16 + 2, 44 * 16 - 4, 19 * 16 - 2, 44 * 16 - 4, 14)
for (a, b) in ((1, 12), (12, 14), (14, 25), (25, 37), (37, 55)): lights(a * 16, 56 * 16 + 4, b * 16, 56 * 16 + 4, 9 if b - a > 3 else 2)
flush()
# 그림자를 바닥에 합침 (바닥이 있는 곳만)
SHm = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
mask = G.split()[3]
SHm.paste(SH, (0, 0), mask)
G.alpha_composite(SHm)

# ======================= 4. 자르고 중복 제거 =======================
def slice_layer(img, want):
    tiles = []; index = {}; out = [[-1] * W for _ in range(H)]
    for cy in range(H):
        for cx in range(W):
            if not want(cx, cy): continue
            t = img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
            if t.getbbox() is None: continue
            key = t.tobytes()
            if key not in index:
                index[key] = len(tiles); tiles.append(t)
            out[cy][cx] = index[key]
    return tiles, out
gtiles, gidx = slice_layer(G, lambda x, y: GT[y][x] != 'X')
btiles, bidx = slice_layer(BASE, lambda x, y: True)
ttiles, tidx = slice_layer(TOP, lambda x, y: True)
print('tiles: ground', len(gtiles), 'base', len(btiles), 'top', len(ttiles))
def atlas(tiles, path):
    rows = max(1, (len(tiles) + 15) // 16)
    hh = 1
    while hh < rows * 16: hh *= 2
    a = Image.new('RGBA', (256, max(16, hh)), (0, 0, 0, 0))
    for i, t in enumerate(tiles): a.paste(t, ((i % 16) * 16, (i // 16) * 16))
    a.save(path)
    return a.size
OUT = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/custom_tiles/'
print(atlas(gtiles, OUT + 'modern_ground.png'), atlas(btiles, OUT + 'modern_city.png'), atlas(ttiles, OUT + 'modern_city_top.png'))
assert max(len(gtiles), len(btiles), len(ttiles)) <= 4096

# 열쇠 목록
KEYS = sorted(set(k for row in OBJ_KEY for k in row if k))
def enc(grid):
    AL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    s = []
    for y in range(H):
        for x in range(W):
            v = grid[y][x]
            s.append('--' if v < 0 else AL[v // 64] + AL[v % 64])
    return ''.join(s)
kgrid = [[KEYS.index(OBJ_KEY[y][x]) if OBJ_KEY[y][x] else -1 for x in range(W)] for y in range(H)]
sgrid = [[1 if SOLID[y][x] else 0 for x in range(W)] for y in range(H)]
json.dump({'W': W, 'H': H, 'ter': [''.join(r) for r in TER], 'ground': enc(gidx), 'base': enc(bidx), 'top': enc(tidx),
           'keys': KEYS, 'key': enc(kgrid), 'vendors': SPECIAL['vendors']}, open('/home/claude/work/city/city.json', 'w'))
G.save('/home/claude/work/city/ground_full.png'); BASE.save('/home/claude/work/city/base_full.png'); TOP.save('/home/claude/work/city/top_full.png')
print('keys', KEYS)
