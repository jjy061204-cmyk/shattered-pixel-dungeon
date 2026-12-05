# 현대 세계 가게 집기, 간판, 점원 도트
import random
from PIL import Image
import importlib.util, sys

spec = importlib.util.spec_from_file_location('mm', '/home/claude/work/tiles/make_modern.py')
# make_modern.py를 다시 실행하지 않고 함수만 쓰기 위해 필요한 부분을 여기서 다시 정의
def blank(): return Image.new('RGBA', (16, 16), (0, 0, 0, 0))
T = Image.open('/home/claude/work/tiles/tiles_modern.png').convert('RGBA')
def tile(c, r): return T.crop(((c-1)*16, (r-1)*16, c*16, r*16))
FLOOR = tile(5, 1)            # 가게 바닥
FACADE = tile(1, 6)           # 건물 앞면

def base(): return FLOOR.copy()
def S(p, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16: p[x, y] = tuple(c) + (255,) if len(c) == 3 else c
def rect(p, x0, y0, x1, y1, c):
    for y in range(y0, y1+1):
        for x in range(x0, x1+1): S(p, x, y, c)
def shadow(p, x0, x1, y):
    for x in range(x0, x1+1): S(p, x, y, (190, 190, 186))

OUT = (40, 36, 40)
WOOD, WOOD_D, WOOD_L = (176, 124, 76), (128, 86, 50), (204, 156, 104)
TOP, TOP_D = (238, 238, 232), (206, 206, 200)
METAL, METAL_D, METAL_L = (150, 156, 166), (104, 110, 120), (196, 202, 210)

# ---------------- 계산대 ----------------
def counter():
    t = base(); p = t.load()
    rect(p, 0, 3, 15, 5, TOP); rect(p, 0, 6, 15, 6, TOP_D)          # 상판
    rect(p, 0, 7, 15, 14, WOOD)                                      # 앞판
    for x in range(0, 16, 4): rect(p, x, 7, x, 14, WOOD_D)
    rect(p, 0, 7, 15, 7, WOOD_L); rect(p, 0, 15, 15, 15, (150, 150, 146))
    return t
def counter_register():
    t = counter(); p = t.load()
    rect(p, 4, 0, 11, 4, (60, 64, 74)); rect(p, 5, 1, 10, 2, (120, 220, 170))   # 계산기 화면
    rect(p, 4, 4, 11, 5, (84, 88, 98)); S(p, 6, 4, (230, 230, 230)); S(p, 8, 4, (230, 230, 230))
    rect(p, 12, 3, 13, 5, (40, 40, 48))                               # 카드 단말기
    return t
def counter_espresso():
    t = counter(); p = t.load()
    rect(p, 3, 0, 12, 5, METAL); rect(p, 3, 0, 12, 0, METAL_L); rect(p, 12, 0, 12, 5, METAL_D)
    rect(p, 5, 2, 6, 4, (40, 40, 44)); rect(p, 9, 2, 10, 4, (40, 40, 44))  # 추출구
    S(p, 5, 5, (250, 250, 250)); S(p, 9, 5, (250, 250, 250))                # 컵
    S(p, 7, 1, (230, 80, 60))
    return t
# ---------------- 냉장고 ----------------
CANS = [(220, 60, 60), (250, 210, 60), (70, 180, 90), (240, 240, 240), (90, 150, 230), (250, 140, 50), (200, 120, 220)]
def fridge():
    t = base(); p = t.load()
    rect(p, 1, 0, 14, 14, (220, 224, 230)); rect(p, 1, 0, 14, 1, (90, 160, 220))   # 위쪽 조명 띠
    rect(p, 2, 2, 13, 13, (190, 220, 236))                                        # 유리
    rnd = random.Random(4)
    for sy in (3, 7, 11):
        rect(p, 2, sy+2, 13, sy+2, (150, 160, 170))                               # 선반
        for x in range(3, 13, 2):
            c = rnd.choice(CANS); S(p, x, sy, c); S(p, x, sy+1, c)
    rect(p, 13, 5, 13, 9, METAL_D)                                                # 손잡이
    rect(p, 1, 15, 14, 15, (150, 150, 146))
    return t
# ---------------- 진열대 ----------------
def shelf(goods, seed):
    t = base(); p = t.load()
    rect(p, 1, 0, 14, 14, METAL_L); rect(p, 1, 0, 1, 14, METAL); rect(p, 14, 0, 14, 14, METAL_D)
    rnd = random.Random(seed)
    for sy in (1, 6, 11):
        rect(p, 2, sy+3, 13, sy+3, METAL_D)
        goods(p, sy, rnd)
    rect(p, 1, 15, 14, 15, (150, 150, 146))
    return t
def snacks(p, sy, rnd):
    x = 2
    while x < 13:
        w = rnd.choice((2, 3)); c = rnd.choice([(230, 80, 60), (250, 200, 50), (80, 160, 220), (120, 200, 90), (240, 140, 60)])
        rect(p, x, sy, min(12, x+w-1), sy+2, c); S(p, x, sy, tuple(min(255, v+40) for v in c))
        x += w + 1
def noodles(p, sy, rnd):
    for x in range(2, 13, 3):
        c = rnd.choice([(230, 70, 50), (250, 230, 200), (240, 170, 40)])
        rect(p, x, sy, x+1, sy+2, (250, 250, 246)); rect(p, x, sy+1, x+1, sy+1, c)
def meds(p, sy, rnd):
    for x in range(2, 13, 2):
        if rnd.random() < 0.5:
            rect(p, x, sy+1, x, sy+2, (250, 250, 250)); S(p, x, sy, rnd.choice([(80, 170, 120), (90, 140, 220), (230, 120, 120)]))
        else:
            c = rnd.choice([(150, 90, 50), (220, 200, 120), (180, 220, 240)])
            rect(p, x, sy, x, sy+2, c)
def books(p, sy, rnd):
    for x in range(2, 13):
        c = rnd.choice([(170, 60, 60), (60, 100, 170), (70, 140, 90), (220, 180, 70), (120, 80, 150), (230, 230, 220)])
        top = sy + rnd.choice((0, 0, 1))
        rect(p, x, top, x, sy+2, c)
# ---------------- 공구 진열판 ----------------
def tool_rack():
    t = base(); p = t.load()
    rect(p, 1, 0, 14, 13, (196, 160, 110))
    for y in range(1, 13, 2):
        for x in range(2, 14, 2): S(p, x, y, (160, 126, 84))                     # 구멍
    rect(p, 3, 2, 3, 9, (120, 80, 50)); rect(p, 2, 2, 5, 3, METAL)                # 망치
    rect(p, 8, 2, 8, 10, METAL); rect(p, 7, 2, 9, 3, METAL_D)                     # 렌치
    rect(p, 11, 3, 13, 8, METAL_L); rect(p, 11, 9, 13, 10, (200, 60, 50))         # 톱
    rect(p, 1, 14, 14, 14, WOOD_D); rect(p, 1, 15, 14, 15, (150, 150, 146))
    return t
# ---------------- 옷걸이 ----------------
def clothes_rack():
    t = base(); p = t.load()
    rect(p, 1, 1, 14, 1, METAL_D); rect(p, 1, 1, 1, 14, METAL_D); rect(p, 14, 1, 14, 14, METAL_D)
    cols = [(220, 90, 90), (90, 130, 210), (240, 240, 236), (90, 170, 120), (60, 60, 70)]
    for i, x in enumerate(range(2, 13, 3)):
        c = cols[i % len(cols)]
        S(p, x+1, 2, METAL)
        rect(p, x, 3, x+2, 10, c); rect(p, x, 3, x, 10, tuple(max(0, v-30) for v in c))
    rect(p, 0, 15, 15, 15, (150, 150, 146))
    return t
def mannequin():
    t = base(); p = t.load()
    rect(p, 6, 0, 9, 2, (236, 226, 210))                                           # 머리
    rect(p, 4, 3, 11, 9, (60, 90, 160)); rect(p, 4, 3, 11, 3, (90, 120, 190))      # 재킷
    rect(p, 3, 4, 3, 8, (236, 226, 210)); rect(p, 12, 4, 12, 8, (236, 226, 210))   # 팔
    rect(p, 7, 10, 8, 12, METAL_D); rect(p, 5, 13, 10, 14, METAL)                  # 받침대
    shadow(p, 4, 11, 15)
    return t
def armor_stand():
    t = base(); p = t.load()
    rect(p, 5, 0, 10, 3, METAL); rect(p, 6, 2, 9, 2, (40, 40, 48))                 # 투구
    rect(p, 3, 4, 12, 10, METAL_L); rect(p, 3, 4, 12, 4, (230, 234, 240)); rect(p, 12, 4, 12, 10, METAL)
    rect(p, 7, 5, 8, 9, METAL)
    rect(p, 7, 11, 8, 12, WOOD_D); rect(p, 4, 13, 11, 14, WOOD)
    shadow(p, 3, 12, 15)
    return t
# ---------------- 카페 ----------------
def cafe_table():
    t = base(); p = t.load()
    rect(p, 0, 4, 2, 11, WOOD_D); rect(p, 13, 4, 15, 11, WOOD_D)                  # 의자
    rect(p, 0, 4, 2, 5, WOOD_L); rect(p, 13, 4, 15, 5, WOOD_L)
    rect(p, 4, 5, 11, 8, WOOD_L); rect(p, 4, 9, 11, 9, WOOD_D)                    # 탁자 상판
    rect(p, 7, 10, 8, 13, (80, 80, 88)); rect(p, 5, 14, 10, 14, (80, 80, 88))
    S(p, 6, 6, (250, 250, 250)); S(p, 6, 5, (120, 70, 40))                         # 커피잔
    shadow(p, 4, 11, 15)
    return t
def cake_showcase():
    t = base(); p = t.load()
    rect(p, 0, 2, 15, 14, (200, 226, 238)); rect(p, 0, 2, 15, 2, (240, 250, 255))
    rect(p, 0, 13, 15, 14, WOOD)
    for x, c in ((2, (250, 240, 230)), (7, (120, 70, 50)), (11, (250, 200, 210))):
        rect(p, x, 8, x+3, 11, c); rect(p, x, 8, x+3, 8, (255, 255, 255)); S(p, x+1, 7, (220, 40, 50))
    rect(p, 0, 15, 15, 15, (150, 150, 146))
    return t
def espresso_back():
    t = base(); p = t.load()
    rect(p, 0, 6, 15, 14, WOOD_D); rect(p, 0, 6, 15, 6, WOOD_L)
    rect(p, 2, 0, 13, 6, METAL); rect(p, 2, 0, 13, 0, METAL_L); rect(p, 4, 2, 11, 3, (40, 40, 44))
    S(p, 5, 4, (250, 250, 250)); S(p, 10, 4, (250, 250, 250)); S(p, 7, 1, (120, 220, 170))
    for x in range(2, 14, 3): rect(p, x, 9, x+1, 11, (140, 90, 50))                # 원두 통
    return t
def kiosk():
    t = base(); p = t.load()
    rect(p, 4, 0, 11, 10, (50, 54, 64)); rect(p, 5, 1, 10, 7, (120, 190, 240))
    rect(p, 6, 2, 9, 2, (255, 255, 255)); rect(p, 6, 4, 7, 5, (250, 200, 80)); rect(p, 8, 4, 9, 5, (120, 220, 140))
    rect(p, 7, 11, 8, 13, (80, 84, 94)); rect(p, 5, 14, 10, 14, (80, 84, 94))
    shadow(p, 4, 11, 15)
    return t
def plant():
    t = base(); p = t.load()
    rnd = random.Random(9)
    for y in range(0, 9):
        for x in range(3, 13):
            if (x-8)**2 + (y-4)**2 <= 22 and rnd.random() < 0.85:
                S(p, x, y, rnd.choice([(70, 150, 70), (90, 180, 80), (50, 120, 60)]))
    rect(p, 5, 9, 10, 14, (190, 110, 70)); rect(p, 5, 9, 10, 9, (220, 140, 90))
    shadow(p, 5, 10, 15)
    return t
def magazine():
    t = base(); p = t.load()
    rect(p, 2, 2, 13, 14, METAL_D)
    for i, c in enumerate([(230, 90, 90), (90, 150, 230), (250, 210, 80), (120, 200, 120)]):
        x = 3 + (i % 2) * 5; y = 3 + (i // 2) * 5
        rect(p, x, y, x+4, y+4, c); rect(p, x+1, y+1, x+3, y+1, (255, 255, 255))
    rect(p, 2, 15, 13, 15, (150, 150, 146))
    return t

PROPS = [counter, counter_register, counter_espresso, fridge,
         lambda: shelf(snacks, 1), lambda: shelf(noodles, 2), lambda: shelf(meds, 3), lambda: shelf(books, 4),
         tool_rack, clothes_rack, mannequin, cafe_table, kiosk, plant, magazine, cake_showcase,
         armor_stand, espresso_back, lambda: shelf(meds, 11)]

# ---------------- 간판 (건물 앞면 위에 덧그림) ----------------
def sign(bg, icon):
    t = FACADE.copy(); p = t.load()
    rect(p, 1, 2, 15, 9, bg)
    rect(p, 1, 2, 15, 2, tuple(min(255, v+50) for v in bg))
    rect(p, 1, 9, 15, 9, tuple(max(0, v-60) for v in bg))
    icon(p)
    return t
W_ = (255, 255, 255)
def i_basket(p):
    rect(p, 5, 5, 11, 7, W_); S(p, 4, 5, W_); S(p, 12, 5, W_); S(p, 6, 4, W_); S(p, 10, 4, W_); S(p, 7, 3, W_); S(p, 8, 3, W_); S(p, 9, 3, W_)
    S(p, 7, 6, (40, 140, 72)); S(p, 9, 6, (40, 140, 72))
def i_cup(p):
    rect(p, 5, 5, 9, 7, W_); rect(p, 6, 8, 8, 8, W_)                    # 잔
    S(p, 10, 5, W_); S(p, 11, 6, W_); S(p, 10, 7, W_)                     # 손잡이
    rect(p, 3, 8, 11, 8, (230, 214, 190))                                 # 받침
    S(p, 6, 3, W_); S(p, 7, 4, W_); S(p, 8, 3, W_)                        # 김
def i_pill(p):
    rect(p, 4, 5, 7, 6, W_); rect(p, 8, 5, 11, 6, (250, 200, 80)); S(p, 3, 5, (220, 240, 230)); S(p, 12, 6, (250, 200, 80))
    rect(p, 5, 4, 10, 4, (220, 240, 230)); rect(p, 5, 7, 10, 7, (200, 220, 210))
def i_book(p):
    rect(p, 4, 3, 7, 8, W_); rect(p, 9, 3, 12, 8, W_); rect(p, 8, 3, 8, 8, (200, 200, 200))
    for y in (4, 6): rect(p, 5, y, 6, y, (120, 120, 140)); rect(p, 10, y, 11, y, (120, 120, 140))
def i_hammer(p):
    rect(p, 5, 3, 11, 5, W_); rect(p, 8, 6, 9, 8, (250, 220, 160))
def i_shirt(p):
    rect(p, 6, 3, 10, 8, W_); rect(p, 4, 3, 5, 5, W_); rect(p, 11, 3, 12, 5, W_); S(p, 8, 3, (180, 80, 160))
SIGNS = [sign((40, 140, 72), i_basket), sign((120, 76, 46), i_cup), sign((40, 150, 120), i_pill),
         sign((60, 80, 150), i_book), sign((214, 110, 30), i_hammer), sign((150, 70, 140), i_shirt)]

sheet = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
for i, fn in enumerate(PROPS):
    sheet.paste(fn(), ((i % 16)*16, (i // 16)*16))
for i, sg in enumerate(SIGNS):
    sheet.paste(sg, (i*16, 32))
sheet.save('/home/claude/work/tiles/modern_props.png')

# ---------------- 점원 (14x14, 2프레임, 가게마다 한 줄) ----------------
SKIN, SKIN_D = (250, 214, 186), (220, 176, 150)
def clerk(hair, hair_style, shirt, outfit, outfit_d, extra=None, blink=False):
    t = Image.new('RGBA', (14, 14), (0, 0, 0, 0)); p = t.load()
    def s(x, y, c):
        if 0 <= x < 14 and 0 <= y < 14: p[x, y] = tuple(c) + (255,)
    # 얼굴
    for y in range(3, 7):
        for x in range(4, 10): s(x, y, SKIN)
    s(4, 6, SKIN_D); s(9, 6, SKIN_D)
    if blink:
        s(5, 4, (90, 60, 50)); s(8, 4, (90, 60, 50))
    else:
        s(5, 4, (40, 30, 30)); s(8, 4, (40, 30, 30))
    s(6, 6, (200, 120, 110)); s(7, 6, (200, 120, 110))     # 입
    # 머리카락
    if hair_style == 'short':
        for x in range(4, 10): s(x, 1, hair); s(x, 2, hair)
        s(3, 2, hair); s(10, 2, hair); s(3, 3, hair); s(10, 3, hair)
    elif hair_style == 'bun':
        for x in range(4, 10): s(x, 2, hair)
        s(5, 1, hair); s(6, 0, hair); s(7, 0, hair); s(6, 1, hair); s(7, 1, hair); s(8, 1, hair)
        s(3, 3, hair); s(10, 3, hair); s(3, 4, hair); s(10, 4, hair)
    elif hair_style == 'long':
        for x in range(4, 10): s(x, 1, hair); s(x, 2, hair)
        for y in range(2, 9): s(3, y, hair); s(10, y, hair)
    elif hair_style == 'grey':
        for x in range(4, 10): s(x, 2, hair)
        s(3, 3, hair); s(10, 3, hair); s(3, 4, hair); s(10, 4, hair)
    # 몸통
    for x in range(3, 11): s(x, 7, shirt)
    for y in range(8, 11):
        s(2, y, shirt); s(11, y, shirt)
        for x in range(3, 11): s(x, y, outfit)
    s(2, 11, SKIN); s(11, 11, SKIN)                          # 손
    for x in range(4, 10): s(x, 11, outfit_d)
    s(4, 12, (60, 60, 72)); s(5, 12, (60, 60, 72)); s(8, 12, (60, 60, 72)); s(9, 12, (60, 60, 72))
    s(4, 13, (30, 30, 36)); s(5, 13, (30, 30, 36)); s(8, 13, (30, 30, 36)); s(9, 13, (30, 30, 36))
    if extra: extra(s)
    return t

def cap_green(s):          # 편의점: 초록 모자
    for x in range(4, 10): s(x, 1, (40, 140, 72)); s(x, 2, (40, 140, 72))
    for x in range(3, 12): s(x, 3, (30, 110, 56))
    s(7, 8, (250, 250, 250)); s(7, 9, (250, 250, 250))       # 이름표
def cafe_extra(s):         # 카페: 앞치마 끈과 셔츠 깃
    s(6, 7, (250, 250, 250)); s(7, 7, (250, 250, 250))
    s(3, 8, (90, 56, 36)); s(10, 8, (90, 56, 36))
def glasses(s):            # 약사: 안경과 청진기
    for x in (4, 5, 8, 9): s(x, 3, (60, 70, 90))
    s(6, 4, (60, 70, 90)); s(7, 4, (60, 70, 90))
    s(6, 8, (100, 140, 200)); s(6, 9, (100, 140, 200)); s(7, 10, (100, 140, 200))
def round_glasses(s):      # 서점: 둥근 안경
    s(4, 4, (140, 100, 60)); s(6, 4, (140, 100, 60)); s(7, 4, (140, 100, 60)); s(9, 4, (140, 100, 60))
    s(5, 3, (140, 100, 60)); s(8, 3, (140, 100, 60))
    s(7, 8, (250, 250, 240)); s(7, 9, (250, 250, 240))
def hard_hat(s):           # 철물점: 안전모와 반사띠
    for x in range(4, 10): s(x, 0, (250, 200, 40)); s(x, 1, (250, 200, 40)); s(x, 2, (230, 170, 30))
    for x in range(3, 11): s(x, 2, (230, 170, 30))
    for x in range(3, 11): s(x, 9, (230, 236, 240))
def scarf(s):              # 옷가게: 스카프
    for x in range(4, 10): s(x, 7, (250, 120, 160))
    s(9, 8, (250, 120, 160)); s(9, 9, (230, 90, 140))

CLERKS = [
    dict(hair=(50, 40, 36), hair_style='short', shirt=(250, 250, 250), outfit=(52, 156, 76), outfit_d=(34, 118, 58), extra=cap_green),
    dict(hair=(110, 70, 40), hair_style='bun', shirt=(250, 250, 250), outfit=(110, 70, 46), outfit_d=(80, 50, 32), extra=cafe_extra),
    dict(hair=(170, 170, 176), hair_style='grey', shirt=(200, 220, 240), outfit=(248, 248, 250), outfit_d=(214, 218, 224), extra=glasses),
    dict(hair=(150, 70, 40), hair_style='long', shirt=(250, 250, 240), outfit=(200, 160, 60), outfit_d=(160, 124, 40), extra=round_glasses),
    dict(hair=(40, 34, 30), hair_style='short', shirt=(70, 74, 90), outfit=(250, 130, 40), outfit_d=(214, 100, 30), extra=hard_hat),
    dict(hair=(150, 80, 170), hair_style='long', shirt=(40, 40, 48), outfit=(50, 50, 60), outfit_d=(34, 34, 42), extra=scarf),
]
csheet = Image.new('RGBA', (28, 14*len(CLERKS)), (0, 0, 0, 0))
for i, c in enumerate(CLERKS):
    csheet.paste(clerk(**c, blink=True), (0, i*14))     # 0번 프레임: 눈 감음
    csheet.paste(clerk(**c), (14, i*14))                # 1번 프레임: 기본
csheet.save('/home/claude/work/tiles/clerks.png')

# 미리보기
pv = Image.new('RGBA', (256*3, 64*3 + 14*3*1 + 20), (58, 49, 34, 255))
pv.paste(sheet.resize((768, 192), Image.NEAREST), (0, 0), sheet.resize((768, 192), Image.NEAREST))
row = Image.new('RGBA', (14*len(CLERKS)*2, 14), (0, 0, 0, 0))
for i in range(len(CLERKS)):
    row.paste(csheet.crop((14, i*14, 28, i*14+14)), (i*28, 0))
row = row.resize((row.width*3, 42), Image.NEAREST)
pv.paste(row, (0, 200), row)
pv.save('/home/claude/work/tiles/props_preview.png')
print('ok')
