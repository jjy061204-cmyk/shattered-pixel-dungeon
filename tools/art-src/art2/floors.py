# 가게별 바닥 타일 (modern_floors.png, 256x32)
# 0번 줄: 가게 종류 o 마다 2칸 (o*2, o*2+1) / 1번 줄: 문 앞 깔개 (16 + o)
import random
from PIL import Image
from px import mix
T = Image.new('RGBA', (256, 32), (0, 0, 0, 0))
def tilef(idx, fn):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 255)); p = im.load()
    for y in range(16):
        for x in range(16): p[x, y] = fn(x, y) + (255,)
    T.paste(im, ((idx % 16) * 16, (idx // 16) * 16))
R = random.Random(7)
def noise(c, a=6): 
    d = R.randint(-a, a); return tuple(max(0, min(255, v + d)) for v in c)
# 편의점: 흰색·연회색 바둑판 비닐 타일
def conv(v):
    def f(x, y):
        a = ((x // 8) + (y // 8) + v) % 2
        c = (242, 244, 246) if a else (214, 220, 228)
        if x % 8 == 7 or y % 8 == 7: c = mix(c, (170, 176, 190), 0.4)
        if x % 8 == 0 or y % 8 == 0: c = mix(c, (255, 255, 255), 0.4)
        return noise(c, 3)
    return f
# 카페: 따뜻한 나무 마루 (엇갈린 판자)
def cafe(v):
    def f(x, y):
        row = y // 4; off = (row * 7 + v * 5) % 16
        base = [(176, 116, 70), (164, 106, 62), (186, 126, 78), (170, 110, 66)][(row + v) % 4]
        c = base
        if y % 4 == 3: c = mix(base, (90, 52, 30), 0.6)
        if (x + off) % 16 == 0: c = mix(base, (100, 60, 34), 0.6)
        if (x * 3 + y * 5 + v) % 11 == 0: c = mix(c, (210, 150, 96), 0.3)
        return c
    return f
# 약국: 민트와 흰색 작은 타일
def pharm(v):
    def f(x, y):
        c = (226, 244, 238) if ((x // 4) + (y // 4) + v) % 3 else (176, 226, 210)
        if x % 4 == 3 or y % 4 == 3: c = (196, 214, 210)
        return noise(c, 2)
    return f
# 서점: 짙은 호두나무 헤링본
def book(v):
    def f(x, y):
        k = ((x + y + v * 4) // 4) % 2
        if k: c = (110, 70, 44) if ((x - y) // 4) % 2 else (96, 60, 38)
        else: c = (124, 80, 50) if ((x - y) // 4) % 2 else (104, 66, 42)
        if (x + y) % 4 == 0: c = mix(c, (60, 36, 22), 0.5)
        return noise(c, 3)
    return f
# 철물점: 콘크리트 + 노란 안전선 (v=1)
def hard(v):
    def f(x, y):
        c = noise((150, 152, 154), 10)
        if (x * 13 + y * 7) % 23 == 0: c = (120, 122, 124)
        if v == 1 and 6 <= y <= 9:
            c = (240, 196, 40) if ((x + y) // 3) % 2 else (40, 40, 44)
        return c
    return f
# 옷가게: 분홍빛 대리석 광택 바닥
def cloth(v):
    def f(x, y):
        c = (244, 222, 222) if v == 0 else (236, 214, 216)
        if (x + 2 * y + v * 5) % 19 in (0, 1) and (x - y) % 3 == 0: c = mix(c, (200, 160, 170), 0.5)
        if x == 0 or y == 0: c = mix(c, (255, 248, 248), 0.6)
        if x == 15 or y == 15: c = mix(c, (210, 180, 186), 0.5)
        return c
    return f
# 금은방: 짙은 자주색 카펫과 금색 마름모
def jewel(v):
    def f(x, y):
        c = noise((92, 26, 44), 4)
        d = abs(x - 7.5) + abs(y - 7.5)
        if 6.5 <= d <= 7.5: c = (200, 160, 70)
        if d < 1.5 and v == 0: c = (220, 180, 80)
        return c
    return f
FNS = [conv, cafe, pharm, book, hard, cloth, jewel]   # ModernClerk.Shop 순서
for o, fn in enumerate(FNS):
    tilef(o * 2, fn(0)); tilef(o * 2 + 1, fn(1))
# 문 앞 깔개 (가게 색)
COL = [(46, 150, 80), (122, 76, 46), (40, 150, 122), (60, 80, 150), (214, 110, 30), (150, 70, 144), (30, 34, 70)]
for o, c in enumerate(COL):
    base = FNS[o](0)
    def f(x, y, c=c, base=base):
        if 1 <= x <= 14 and 2 <= y <= 13:
            k = c
            if x in (1, 14) or y in (2, 13): k = mix(c, (0, 0, 0), 0.35)
            elif (x + y) % 3 == 0: k = mix(c, (255, 255, 255), 0.15)
            return k
        return base(x, y)
    tilef(16 + o, f)
T.save('modern_floors.png')
pv = Image.new('RGBA', (7 * 3 * 16, 32), (0, 0, 0, 255))
for o in range(7):
    for k in range(2): pv.paste(T.crop((o * 32 + k * 16, 0, o * 32 + k * 16 + 16, 16)), (o * 48 + k * 16, 0))
    pv.paste(T.crop(((16 + o) % 16 * 16, 16, (16 + o) % 16 * 16 + 16, 32)), (o * 48 + 32, 0))
    pv.paste(T.crop((o * 32, 0, o * 32 + 32, 16)), (o * 48, 16))
pv.resize((pv.width * 4, 128), Image.NEAREST).save('floors_preview.png'); print('ok')
