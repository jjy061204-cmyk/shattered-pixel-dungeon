# 현대 세계 타일 세트 생성기
# 드워프 도시 타일(tiles_city.png)의 칸 배치를 그대로 쓰고, 그림만 현대식으로 바꿈.
import random
from PIL import Image

SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
city = Image.open(SRC + 'tiles_city.png').convert('RGBA')
out = city.copy()

def box(c, r):            # 1부터 세는 칸 좌표 -> 픽셀 상자
    return ((c-1)*16, (r-1)*16, c*16, (r)*16)

def blank():
    return Image.new('RGBA', (16, 16), (0, 0, 0, 0))

def put(tile, c, r):
    out.paste(tile, box(c, r)[:2])

def clamp(v): return max(0, min(255, int(v)))

# ---------------------------------------------------------------
# 1) 남은 돌 장식(벽 윗면 테두리, 물가 테두리 등)을 콘크리트 회색으로
# ---------------------------------------------------------------
KEEP = set()   # 원작 그대로 둘 칸 (책장, 나무 벽)
for c in (3, 7): KEEP.add((c, 4))
for r in (6, 7):
    for c in (13, 14, 15, 16): KEEP.add((c, r))
for c in range(1, 17): KEEP.add((c, 12))           # 책장 옆 나무 벽 윗면
for c in (9, 10, 11, 12): KEEP.add((c, 13))         # 책장 위 나무 테두리

def to_concrete(p):
    r, g, b, a = p
    if a == 0: return p
    lum = 0.30*r + 0.59*g + 0.11*b
    if max(r, g, b) < 40: return p                   # 검은 부분 유지
    v = lum * 1.02
    return (clamp(v*0.96), clamp(v*0.98), clamp(v*1.04), a)

px = out.load()
for r in range(1, 17):
    for c in range(1, 17):
        if (c, r) in KEEP: continue
        x0, y0, x1, y1 = box(c, r)
        for y in range(y0, y1):
            for x in range(x0, x1):
                px[x, y] = to_concrete(px[x, y])

# 1-2) 벽 윗면: 검은 부분을 옥상 판넬 무늬로 (8칸마다 이음매, 가끔 환기구)
def roof_color(x, y):
    lx, ly = x % 16, y % 16
    c = (48, 50, 58)
    if lx % 8 == 0 or ly % 8 == 0: c = (58, 60, 68)
    if (lx % 8 == 4 and ly % 8 == 4): c = (40, 42, 48)
    return c + (255,)
ROOF_CELLS = [(c, r) for r in (10, 11) for c in range(1, 17)] + \
             [(c, 13) for c in range(1, 9)] + [(c, 14) for c in range(1, 17)]
px = out.load()
for (c, r) in ROOF_CELLS:
    x0, y0, x1, y1 = box(c, r)
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]
            if p[3] > 0 and p[0] < 8 and p[1] < 8 and p[2] < 8:
                px[x, y] = roof_color(x, y)

# ---------------------------------------------------------------
# 2) 바닥
# ---------------------------------------------------------------
def asphalt(seed, cracks=False):
    rnd = random.Random(seed)
    t = blank(); p = t.load()
    for y in range(16):
        for x in range(16):
            v = rnd.random()
            base = (58, 60, 67)
            if v < 0.18: base = (51, 53, 60)
            elif v > 0.985: base = (96, 98, 104)     # 밝은 자갈
            elif v > 0.95: base = (78, 80, 86)
            elif v > 0.88: base = (68, 70, 77)
            p[x, y] = base + (255,)
    if cracks:
        x, y = 3, 2
        for i in range(9):
            p[x, y] = (40, 41, 46, 255)
            x += rnd.choice((0, 1)); y += 1
    return t

def sidewalk(alt):
    # 8x8 보도블록, 줄마다 반 칸씩 엇갈림, 블록마다 살짝 다른 색
    t = blank(); p = t.load()
    shades = [(180, 180, 174), (172, 173, 168), (186, 184, 176), (168, 170, 166)]
    if alt: shades = shades[2:] + shades[:2]
    for y in range(16):
        for x in range(16):
            row = y // 8
            sx = x + (4 if row % 2 else 0)
            xx, yy = sx % 8, y % 8
            fill = shades[((sx // 8) + row * 3) % 4]
            c = fill
            if xx == 7 or yy == 7: c = (128, 129, 126)
            elif xx == 6 or yy == 6: c = (fill[0]-14, fill[1]-14, fill[2]-12)
            elif xx == 0 or yy == 0: c = (min(255, fill[0]+18), min(255, fill[1]+18), min(255, fill[2]+16))
            p[x, y] = c + (255,)
    if alt:  # 작은 얼룩
        p[11, 4] = (160, 160, 156, 255); p[3, 12] = (160, 160, 156, 255)
    return t

def shop_floor(alt):
    # 반들반들한 흰 타일 (가게 바닥)
    t = blank(); p = t.load()
    for y in range(16):
        for x in range(16):
            cx, cy = x // 8, y // 8
            c = (234, 234, 230) if (cx + cy) % 2 == 0 else (222, 223, 220)
            if alt: c = (c[0]-1, c[1]-1, c[2])
            if x % 8 == 7 or y % 8 == 7: c = (198, 199, 197)
            p[x, y] = c + (255,)
    p[2, 2] = (250, 250, 250, 255); p[10, 10] = (250, 250, 250, 255)   # 반짝임
    return t

def lawn(alt):
    rnd = random.Random(7 if alt else 3)
    t = blank(); p = t.load()
    for y in range(16):
        for x in range(16):
            v = rnd.random()
            c = (96, 166, 74)
            if v < 0.25: c = (78, 142, 60)
            elif v > 0.88: c = (124, 190, 94)
            p[x, y] = c + (255,)
    flowers = [(3, 4, (250, 120, 160)), (11, 9, (255, 220, 90)), (6, 12, (255, 255, 255))]
    if alt: flowers = [(10, 3, (255, 255, 255)), (4, 10, (250, 120, 160)), (13, 13, (255, 220, 90))]
    for x, y, c in flowers:
        p[x, y] = c + (255,); p[x+1, y] = (60, 120, 48, 255)
    return t

put(asphalt(1), 1, 1)                 # FLOOR (도로)
put(asphalt(2), 7, 1)                 # FLOOR_ALT_1
put(asphalt(3, cracks=True), 13, 1)   # FLOOR_ALT_2 (가끔 금 간 아스팔트)
put(sidewalk(False), 2, 1)            # FLOOR_DECO (보도)
put(sidewalk(True), 8, 1)             # FLOOR_DECO_ALT
put(lawn(False), 3, 1)                # GRASS (화단)
put(lawn(True), 9, 1)                 # GRASS_ALT
put(shop_floor(False), 5, 1)          # FLOOR_SP (가게 바닥)
put(shop_floor(True), 11, 1)          # FLOOR_SP_ALT

# ---------------------------------------------------------------
# 3) 건물 앞면 (유리 진열창 + 콘크리트)
# ---------------------------------------------------------------
GLASS_TOP = (86, 124, 160); GLASS_BOT = (56, 84, 118)
def facade(variant, sign=None, alt=False):
    t = blank(); p = t.load()
    for y in range(16):
        for x in range(16):
            if y <= 1:
                c = (182, 184, 190) if y == 0 else (156, 158, 164)
            elif y <= 11:
                k = (y - 2) / 9.0
                c = tuple(int(GLASS_TOP[i]*(1-k) + GLASS_BOT[i]*k) for i in range(3))
                # 대각선 반사광
                d = (x + y + (5 if alt else 0)) % 16
                if d in (3, 4): c = (150, 186, 214)
                if d == 10 and not alt: c = (118, 156, 190)
                if y == 3: c = tuple(max(0, v-18) for v in c)   # 위쪽 그늘
                if x == 8: c = (124, 130, 140)          # 가운데 창살
                if x == 0: c = (108, 112, 120)          # 창틀
                if y == 2: c = (96, 100, 108)
                if y == 11: c = (176, 180, 188)         # 창턱
            elif y <= 14:
                c = (138, 140, 146)
                if y == 12: c = (160, 162, 168)
            else:
                c = (98, 100, 106)
            p[x, y] = c + (255,)
    if sign is not None:
        bg, fg = sign
        for y in range(2, 8):
            for x in range(1, 16):
                p[x, y] = bg + (255,)
        for x in range(1, 16):
            p[x, 2] = tuple(min(255, v+40) for v in bg) + (255,)
            p[x, 7] = tuple(max(0, v-50) for v in bg) + (255,)
        # 알아볼 수 없는 '글자' 모양 점들
        for x in (3, 4, 6, 8, 9, 11, 13):
            p[x, 4] = fg + (255,)
        for x in (3, 5, 6, 8, 10, 11, 12):
            p[x, 5] = fg + (255,)
    if alt and sign is None:
        # 콘크리트 아랫단에 작은 실외기
        for y in range(12, 15):
            for x in range(9, 15):
                p[x, y] = (196, 198, 204, 255)
        for x in range(9, 15): p[x, 12] = (220, 222, 228, 255)
        for y in range(12, 15):
            for x in range(10, 13):
                if (x + y) % 2 == 0: p[x, y] = (110, 114, 122, 255)    # 팬 창살
        p[14, 15] = (80, 82, 88, 255); p[9, 15] = (80, 82, 88, 255)
    if not alt and sign is None and variant == 0:
        # 배수관
        for y in range(0, 16):
            p[13, y] = (150, 154, 162, 255); p[14, y] = (118, 122, 130, 255)
        p[13, 6] = p[14, 6] = (100, 104, 112, 255)
    if variant & 1:   # 오른쪽이 트여 있음
        for y in range(16): p[15, y] = (74, 76, 84, 255)
    if variant & 2:   # 왼쪽이 트여 있음
        for y in range(16): p[0, y] = (74, 76, 84, 255)
    return t

for v in range(4):
    put(facade(v), 1 + v, 6)                                         # RAISED_WALL
    put(facade(v, alt=True), 1 + v, 7)                               # RAISED_WALL_ALT
    put(facade(v, sign=((40, 140, 72), (240, 255, 240))), 5 + v, 6)  # 간판 (초록)
    put(facade(v, sign=((214, 96, 40), (255, 244, 224))), 5 + v, 7)  # 간판 (주황)
    put(facade(v), 9 + v, 6)                                         # 문 위 벽

# 평면 표시용 벽/간판
put(facade(0), 1, 4); put(facade(0, alt=True), 5, 4)
put(facade(0, sign=((40, 140, 72), (240, 255, 240))), 2, 4)
put(facade(0, sign=((214, 96, 40), (255, 244, 224))), 6, 4)

# ---------------------------------------------------------------
# 4) 유리문
# ---------------------------------------------------------------
def glass_door(open_):
    t = blank(); p = t.load()
    floor = sidewalk(False).load()
    for y in range(16):
        for x in range(16):
            if x <= 1 or x >= 14:
                c = (138, 140, 146) if x in (1, 14) else (112, 114, 120)
            elif y <= 1:
                c = (120, 124, 132)
            elif open_:
                c = floor[x, y][:3]
            else:
                if x in (2, 13) or y == 2:
                    c = (150, 154, 162)              # 금속 문틀
                elif x == 8 or x == 7:
                    c = (150, 154, 162)              # 가운데 문틀
                else:
                    k = y / 15.0
                    c = (int(170 - 30*k), int(214 - 30*k), int(236 - 25*k))
                    if (x + y) % 11 in (0, 1): c = (226, 244, 252)
            p[x, y] = c + (255,)
    if not open_:
        p[6, 8] = p[9, 8] = (60, 62, 70, 255)        # 손잡이
        p[6, 9] = p[9, 9] = (60, 62, 70, 255)
    else:
        for y in range(2, 16):                        # 열린 문짝이 옆에 붙어 있음
            p[2, y] = (190, 222, 240, 255); p[13, y] = (190, 222, 240, 255)
    return t

put(glass_door(False), 1, 8)   # RAISED_DOOR
put(glass_door(True), 2, 8)    # RAISED_DOOR_OPEN
put(glass_door(False), 9, 4)   # FLAT_DOOR
put(glass_door(True), 10, 4)   # FLAT_DOOR_OPEN

# ---------------------------------------------------------------
# 5) 구조물: 가로등, 자판기, 쓰레기통, 벤치 (아래쪽 칸 + 위로 튀어나온 부분)
# ---------------------------------------------------------------
def on_sidewalk():
    return sidewalk(False)

def shade(p, x, y, c):
    p[x, y] = c + (255,)

def street_lamp():
    low = on_sidewalk(); p = low.load()
    for y in range(13):                 # 기둥
        shade(p, 7, y, (78, 82, 92)); shade(p, 8, y, (58, 62, 72))
    for x in range(5, 11):              # 받침
        shade(p, x, 13, (92, 96, 104)); shade(p, x, 14, (66, 68, 76))
    for x in range(4, 12):              # 그림자
        if p[x, 15][3]: shade(p, x, 15, (140, 140, 136))
    top = blank(); q = top.load()
    for y in range(5, 16):
        shade(q, 7, y, (78, 82, 92)); shade(q, 8, y, (58, 62, 72))
    for x in range(4, 12):              # 등 갓
        shade(q, x, 2, (70, 74, 84))
    for x in range(5, 11):
        shade(q, x, 3, (255, 240, 170)); shade(q, x, 4, (255, 226, 130))
    shade(q, 7, 1, (90, 94, 104)); shade(q, 8, 1, (90, 94, 104))
    return low, top

CANS = [(220, 60, 60), (250, 210, 60), (70, 180, 90), (240, 240, 240), (90, 150, 230), (250, 140, 50)]
def vending():
    low = on_sidewalk(); p = low.load()
    body, dark, light = (44, 96, 178), (30, 64, 128), (90, 140, 214)
    for y in range(15):
        for x in range(1, 15):
            c = body
            if x == 1 or x == 14: c = dark
            if x == 2: c = light
            shade(p, x, y, c)
    # 진열창 아랫부분 (음료 두 줄)
    for y in range(0, 6):
        for x in range(3, 11):
            shade(p, x, y, (196, 222, 236) if y in (0, 3) else (40, 52, 70))
    for i, x in enumerate((3, 5, 7, 9)):
        shade(p, x+1, 1, CANS[(i+2) % 6]); shade(p, x+1, 2, CANS[(i+2) % 6])
        shade(p, x+1, 4, CANS[(i+4) % 6]); shade(p, x+1, 5, CANS[(i+4) % 6])
    # 선택 버튼
    for x in (4, 6, 8, 10):
        shade(p, x, 7, (255, 230, 120))
    # 돈 넣는 곳
    for y in range(6, 11):
        shade(p, 12, y, (200, 204, 212))
    shade(p, 12, 8, (40, 40, 48))
    # 꺼내는 곳
    for y in range(10, 13):
        for x in range(3, 11):
            shade(p, x, y, (20, 24, 32) if y > 10 else (70, 76, 90))
    for x in range(1, 15):
        shade(p, x, 14, (24, 40, 80))
    top = blank(); q = top.load()
    for y in range(4, 16):
        for x in range(1, 15):
            c = body
            if x == 1 or x == 14: c = dark
            if x == 2: c = light
            if y == 4: c = (70, 120, 200)
            shade(q, x, y, c)
    # 위쪽 조명 패널
    for x in range(3, 13):
        shade(q, x, 6, (250, 250, 240)); shade(q, x, 7, (230, 236, 240))
    # 진열창 윗부분 (음료 두 줄)
    for y in range(9, 16):
        for x in range(3, 11):
            shade(q, x, y, (196, 222, 236) if y in (9, 12, 15) else (40, 52, 70))
    for i, x in enumerate((3, 5, 7, 9)):
        shade(q, x+1, 10, CANS[i % 6]); shade(q, x+1, 11, CANS[i % 6])
        shade(q, x+1, 13, CANS[(i+1) % 6]); shade(q, x+1, 14, CANS[(i+1) % 6])
    return low, top

def trash_can():
    low = on_sidewalk(); p = low.load()
    for y in range(2, 15):
        for x in range(4, 12):
            c = (60, 128, 84)
            if x == 4: c = (88, 160, 110)
            if x == 11: c = (40, 92, 60)
            if y in (5, 10): c = (46, 104, 68)
            shade(p, x, y, c)
    for x in range(3, 13):
        shade(p, x, 1, (80, 84, 92)); shade(p, x, 0, (110, 114, 122))
    for x in range(4, 12):
        shade(p, x, 15, (140, 140, 136))
    top = blank(); q = top.load()
    for x in range(5, 11):
        shade(q, x, 14, (110, 114, 122)); shade(q, x, 15, (110, 114, 122))
    shade(q, 7, 13, (80, 84, 92)); shade(q, 8, 13, (80, 84, 92))
    return low, top

def bench():
    low = on_sidewalk(); p = low.load()
    wood, wood_d = (176, 120, 66), (128, 82, 42)
    for x in range(1, 15):              # 등받이
        shade(p, x, 1, wood); shade(p, x, 2, wood_d)
        shade(p, x, 4, wood); shade(p, x, 5, wood_d)
    for y in range(0, 9):
        shade(p, 2, y, (60, 62, 70)); shade(p, 13, y, (60, 62, 70))
    for x in range(1, 15):              # 앉는 판
        shade(p, x, 8, wood); shade(p, x, 9, wood); shade(p, x, 10, wood_d)
    for y in range(11, 15):             # 다리
        shade(p, 2, y, (60, 62, 70)); shade(p, 13, y, (60, 62, 70))
    for x in range(1, 15):
        shade(p, x, 15, (140, 140, 136))
    top = blank(); q = top.load()
    for y in range(13, 16):
        shade(q, 2, y, (60, 62, 70)); shade(q, 13, y, (60, 62, 70))
    for x in range(1, 15):
        shade(q, x, 14, wood); shade(q, x, 15, wood_d)
    return low, top

for i, fn in enumerate((street_lamp, vending, trash_can, bench)):
    low, top = fn()
    put(low, 1 + i, 9)          # RAISED_STATUE, _SP, REGION_DECO, REGION_DECO_ALT
    put(top, 1 + i, 16)         # 위로 튀어나온 부분
    put(low, 9 + i, 5)          # 평면 표시용

out.save('/home/claude/work/tiles/tiles_modern.png')

# ---------------------------------------------------------------
# 6) 분수 물: 맑은 파란색
# ---------------------------------------------------------------
w = Image.open(SRC + 'water3.png').convert('RGBA'); wp = w.load()
for y in range(w.height):
    for x in range(w.width):
        r, g, b, a = wp[x, y]
        lum = 0.30*r + 0.59*g + 0.11*b
        wp[x, y] = (clamp(lum*0.55), clamp(lum*1.05 + 20), clamp(lum*1.25 + 50), a)
w.save('/home/claude/work/tiles/water_modern.png')

# ---------------------------------------------------------------
# 7) 도로 표시 (중앙선, 횡단보도, 정지선, 연석 그늘, 맨홀), 54칸 x 2칸
# ---------------------------------------------------------------
ROAD_W = 54
road = Image.new('RGBA', (1024, 32), (0, 0, 0, 0)); rp = road.load()
WHITE = (236, 236, 228, 255); YELLOW = (240, 196, 60, 255)
SHADOW = (38, 40, 46, 255); CURB = (110, 112, 118, 255)
CROSS = (5, 27, 49)          # 횡단보도 가운데 칸 (지도 칸 번호)
def in_cross(x):
    for c in CROSS:
        if (c - 2) * 16 <= x < (c + 1) * 16: return True
    return False
for x in range(ROAD_W*16):
    rp[x, 0] = SHADOW; rp[x, 1] = (48, 50, 56, 255)        # 위쪽 연석 그늘
    rp[x, 31] = CURB                                       # 아래쪽 연석 모서리
    if not in_cross(x) and (x // 8) % 2 == 0:
        rp[x, 15] = YELLOW; rp[x, 16] = YELLOW
for c in CROSS:
    x0 = (c - 2) * 16                                      # 도로는 지도 1번 칸부터 시작
    for x in range(x0, x0 + 48):
        if (x - x0) % 8 < 5:
            for y in range(3, 29):
                rp[x, y] = WHITE
    for y in range(3, 29):                                 # 정지선
        for x in (x0 - 4, x0 - 3, x0 + 51, x0 + 52):
            if 0 <= x < ROAD_W*16: rp[x, y] = WHITE
def manhole(cx, cy):
    for y in range(cy-5, cy+6):
        for x in range(cx-5, cx+6):
            d = (x-cx)**2 + (y-cy)**2
            if d <= 25:
                c = (74, 76, 82, 255) if d > 16 else (88, 90, 96, 255)
                if d <= 16 and (x + y) % 3 == 0: c = (70, 72, 78, 255)
                rp[x, y] = c
manhole(12*16 + 8, 8); manhole(36*16 + 8, 24); manhole(44*16 + 8, 8)
road.save('/home/claude/work/tiles/modern_road.png')
print('ok')
