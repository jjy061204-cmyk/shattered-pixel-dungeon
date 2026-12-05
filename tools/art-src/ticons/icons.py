# 유물수집가 특성·전직 아이콘 (16x16). 원작처럼 단색 배경 + 굵은 검은 외곽선 + 작은 배지
from PIL import Image

PAL = {
    'K': (0, 0, 0), 'W': (255, 255, 255), 'w': (206, 206, 216), 'g': (140, 140, 152), 'd': (78, 78, 92),
    'Y': (255, 228, 110), 'O': (228, 166, 44), 'o': (150, 96, 22),
    'C': (190, 252, 255), 'c': (70, 206, 236), 'b': (24, 120, 168),
    'R': (238, 52, 52), 'r': (150, 22, 26), 'P': (206, 140, 255), 'p': (124, 60, 190),
    'G': (126, 226, 96), 'h': (44, 136, 56), 'B': (178, 112, 56), 'n': (108, 64, 30), 'T': (232, 196, 132),
    'L': (96, 150, 255), 'l': (36, 72, 176), 'A': (255, 176, 48), 'S': (255, 214, 176), 's': (206, 152, 112),
    'M': (236, 214, 170), 'm': (184, 152, 104),
}

def spr(rows):
    return [r for r in rows]

PLATE = spr([
    "...wwwww...",
    ".wwWWWWWww.",
    ".wWWBBBWWw.",
    "wWWBTTTBWWw",
    "wWBTTnTTBWw",
    "wWBTnTTTBWw",
    "wWBTTTnTBWw",
    "wWWBTTTBWWg",
    ".wWWBBBWWg.",
    ".wwWWWWWgg.",
    "...wgggg...",
])
CROSS = spr([".RR.", "RRRR", "RRRR", ".RR."])
CROSS = spr(["..r..", ".rRr.", "rRWRr", ".rRr.", "..r.."])
REDCROSS = spr([
    ".WWW.",
    "WWRWW",
    "WRRRW",
    "WWRWW",
    ".WWW.",
])
FLASK = spr([
    ".ww.",
    ".wg.",
    "wGGw",
    "GGGG",
    "hGGh",
    ".hh.",
])
GEM = spr([
    "..C..",
    ".CCc.",
    "CCccb",
    ".cbb.",
    "..b..",
])
GEM_BIG = spr([
    "...C...",
    "..CCc..",
    ".CWCcc.",
    "CCCccbb",
    ".ccbbb.",
    "..cbb..",
    "...b...",
])
SWORD = spr([
    "...........WW",
    "..........WwW",
    ".........WwW.",
    "........WwW..",
    ".......WwW...",
    "......WwW....",
    ".....WwW.....",
    ".O..WwW......",
    ".oOWwW.......",
    "..oOW........",
    "..nOo........",
    ".nn.oO.......",
    "nn...........",
])
SHIELD = spr([
    "wwwwwwwwww",
    "wWWWWWWWgw",
    "wWWWWWWWgw",
    "wWWWWWWWgw",
    "wWWWWWWWgw",
    ".wWWWWWgw.",
    ".wWWWWWgw.",
    "..wWWWgw..",
    "...wWgw...",
    "....ww....",
])
SCROLL = spr([
    ".MMMMMMMMMm.",
    "MmMMMMMMMMMm",
    ".MMMMMMMMMm.",
    ".MMmmmmmMMm.",
    ".MMMMMMMMMm.",
    ".MMmmmmMMMm.",
    ".MMMMMMMMMm.",
    "MmMMMMMMMMMm",
    ".mmmmmmmmmm.",
])
HEART = spr([
    ".RR.RR.",
    "RWRRRRr",
    "RRRRRRr",
    ".RRRRr.",
    "..RRr..",
    "...r...",
])
BOLT = spr([
    "...YY",
    "..YYO",
    ".YYO.",
    "YYYYO",
    "..YO.",
    ".YO..",
    "YO...",
])
GLASS = spr([
    "..ggggg...",
    ".gCCCCCg..",
    "gCWCCCCcg.",
    "gCCCCCCcg.",
    "gCCCCCccg.",
    "gCCCCccbg.",
    ".gcccbbg..",
    "..gggggnn.",
    ".......nnn",
    "........nn",
])
AMULET = spr([
    "..o...o..",
    "...o.o...",
    "....o....",
    "..OOOOO..",
    ".OOYCYOO.",
    ".OYCCcYO.",
    ".OOcbcOO.",
    "..OOOOO..",
])
CHALICE = spr([
    "OYYYYYO",
    "OYRRRYO",
    ".OYYYO.",
    "..OYO..",
    "...O...",
    "..OOO..",
    ".OOOOO.",
])
RING = spr([
    ".www.",
    "wC.Cw",
    "w...w",
    "w...w",
    ".www.",
])
CYCLE = spr([
    "...PPPPP....",
    "..P.....PP..",
    ".P.......PP.",
    "P.........P.",
    "P........PPP",
    "P.........P.",
    ".P..........",
    "...........P",
    ".P.........P",
    "PPP........P",
    ".P.........P",
    ".PP.......P.",
    "..PP.....P..",
    "....PPPPP...",
])
GLOVE = spr([
    "...B.B.B....",
    "..BTBTBTB...",
    "..BTBTBTB...",
    "..BTTTTTB.B.",
    ".BTTTTTTBBTB",
    ".BTTTTTTTTB.",
    ".BTTTTTTTB..",
    "..BTTTTTB...",
    "..nnnnnnn...",
    "..nBBBBBn...",
])
BATTERY = spr([
    "...ww...",
    "wwwwwwww",
    "wGGGGGGw",
    "wGGGGGGw",
    "wGGGGGGw",
    "wddddddw",
    "wddddddw",
    "wwwwwwww",
])
ARROW_BACK = spr([
    "..R...",
    ".RR...",
    "RRRRRR",
    ".RR...",
    "..R...",
])
UP = spr([
    "..A..",
    ".AAA.",
    "AAAAA",
    ".AAA.",
    ".AAA.",
])

def arc(img, cx, cy, r, col, a0, a1, step=0.05):
    import math
    t = a0
    while t <= a1:
        x = int(round(cx + r*math.cos(t))); y = int(round(cy + r*math.sin(t)))
        if 0 <= x < 16 and 0 <= y < 16: img[(x, y)] = col
        t += step

class Icon:
    def __init__(s, bg):
        s.bg = bg; s.px = {}
    def put(s, sp, ox, oy, flipx=False):
        for y, row in enumerate(sp):
            for x, ch in enumerate(row[::-1] if flipx else row):
                if ch == '.': continue
                s.px[(ox+x, oy+y)] = PAL[ch]
    def dot(s, x, y, ch): s.px[(x, y)] = PAL[ch]
    def render(s, outline=True):
        im = Image.new('RGBA', (16, 16), s.bg + (255,))
        if outline:
            for (x, y) in list(s.px):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x+dx, y+dy)
                    if q not in s.px and 0 <= q[0] < 16 and 0 <= q[1] < 16:
                        im.putpixel(q, (0, 0, 0, 255))
        for (x, y), c in s.px.items():
            if 0 <= x < 16 and 0 <= y < 16: im.putpixel((x, y), c + (255,))
        return im

def badge(ic, sp, x, y):
    ic.put(sp, x, y)

ICONS = {}

# 224 수집가의 식사: 접시 위 빵 + 빨간 십자
ic = Icon((58, 170, 62)); ic.put(PLATE, 1, 1); ic.put(REDCROSS, 10, 10); ICONS[224] = ic
# 225 수집가의 안목: 돋보기로 들여다본 목걸이
ic = Icon((44, 118, 220)); ic.put(AMULET, 0, 0); ic.put(GLASS, 5, 5); ICONS[225] = ic
# 226 유물의 울림: 검 + 청록 울림
ic = Icon((34, 42, 96)); ic.put(SWORD, 1, 2)
arc(ic.px, 11, 11, 3, PAL['c'], -1.2, 2.8); arc(ic.px, 11, 11, 5, PAL['C'], -0.9, 2.5, 0.08)
ic.put(GEM, 1, 1); ICONS[226] = ic
# 227 유물의 가호: 방패 + 보석
ic = Icon((26, 150, 150)); ic.put(SHIELD, 3, 3); ic.put(GEM, 5, 5); ICONS[227] = ic
# 228 연금술사의 식사: 접시 + 플라스크
ic = Icon((58, 170, 62)); ic.put(PLATE, 1, 1); ic.put(FLASK, 11, 9); ICONS[228] = ic
# 229 새겨진 유물: 두루마리 + 빛나는 보석
ic = Icon((178, 132, 70)); ic.put(SCROLL, 2, 4); ic.put(GEM_BIG, 7, 1); ICONS[229] = ic
# 230 충전 순환: 도는 화살표 안의 보석
ic = Icon((104, 58, 176)); ic.put(CYCLE, 2, 1); ic.put(GEM_BIG, 5, 5)
ICONS[230] = ic
# 231 비상 충전: 반쪽 하트 + 번개
ic = Icon((176, 40, 44)); ic.put(HEART, 1, 3)
for (x, y) in [(5, 3), (6, 4), (6, 5), (5, 6), (5, 7), (4, 8)]: ic.dot(x, y, 'd')
ic.put(BOLT, 9, 5); ic.put(BOLT, 8, 1); ICONS[231] = ic
# 232 빠른 손놀림: 장갑 + 속도선
ic = Icon((234, 140, 40)); ic.put(GLOVE, 3, 3)
for y in (5, 8, 11):
    for x in range(0, 3): ic.dot(x, y, 'W')
ic.put(GEM, 10, 0); ICONS[232] = ic
# 233 과충전: 넘치는 보석과 번개
ic = Icon((58, 36, 120)); ic.put(GEM_BIG, 4, 5); ic.put(BOLT, 10, 0); ic.put(BOLT, 1, 8)
for (x, y) in [(3, 2), (12, 12), (13, 9), (2, 13)]: ic.dot(x, y, 'Y')
ICONS[233] = ic
# 234 수집품의 자부심: 성배·반지·목걸이 진열
ic = Icon((196, 146, 38)); ic.put(AMULET, 7, 1); ic.put(CHALICE, 1, 6); ic.put(RING, 10, 10)
ic.put(UP, 10, 9) if False else None
ICONS[234] = ic
# 235 공명 폭발: 타격점에서 터지는 고리
ic = Icon((0, 166, 176))
BURST = spr([
    "....C....",
    ".C..C..C.",
    "..C.W.C..",
    "...WWW...",
    "CCWWYWWCC",
    "...WWW...",
    "..C.W.C..",
    ".C..C..C.",
    "....C....",
])
ic.put(BURST, 7, 0); ic.put(SWORD, 0, 3)
ICONS[235] = ic
# 236 남는 울림: 옅어지는 고리
ic = Icon((22, 92, 112)); ic.put(GEM_BIG, 1, 4)
arc(ic.px, 4, 7, 6, PAL['C'], -1.0, 1.0, 0.06); arc(ic.px, 4, 7, 9, PAL['c'], -0.8, 0.8, 0.05); arc(ic.px, 4, 7, 11, PAL['b'], -0.6, 0.6, 0.04)
ICONS[236] = ic
# 237 충전 타격: 검 + 번개
ic = Icon((58, 60, 150)); ic.put(SWORD, 0, 3); ic.put(BOLT, 10, 0); ic.put(GEM, 10, 10); ICONS[237] = ic
# 238 수호의 유물: 방패 + 목걸이 + 위 화살표
ic = Icon((140, 150, 186)); ic.put(SHIELD, 1, 3); ic.put(GEM, 3, 5); ic.put(UP, 11, 1); ICONS[238] = ic
# 239 안정된 충전: 방패 뒤 배터리
ic = Icon((46, 116, 170)); ic.put(SHIELD, 0, 1); ic.put(BATTERY, 7, 7); ICONS[239] = ic
# 240 되받아치는 보호막: 방패에 튕기는 화살
ic = Icon((86, 84, 150)); ic.put(SHIELD, 6, 3); ic.put(ARROW_BACK, 0, 6)
for (x, y) in [(5, 2), (4, 1), (5, 13), (4, 14)]: ic.dot(x, y, 'W')
ICONS[240] = ic

# 전직 아이콘
HERO = {}
ic = Icon((40, 120, 140)); ic.put(SWORD, 1, 2)
arc(ic.px, 11, 11, 3, PAL['C'], 0, 6.3); arc(ic.px, 11, 11, 5, PAL['c'], 0, 6.3, 0.06)
ic.put(GEM, 9, 9); HERO[12] = ic        # 공명술사
ic = Icon((34, 44, 96)); ic.put(SHIELD, 3, 2); ic.put(GEM_BIG, 4, 3); ic.put(BOLT, 11, 8); HERO[13] = ic   # 보관인

if __name__ == '__main__':
    base = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
    t = Image.open(base + 'talent_icons.png').convert('RGBA')
    for idx, ic in ICONS.items():
        x, y = (idx % 32)*16, (idx // 32)*16
        t.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y))
        t.paste(ic.render(), (x, y))
    t.save('talent_icons.png')
    h = Image.open(base + 'hero_icons.png').convert('RGBA')
    for idx, ic in HERO.items():
        x, y = (idx % 8)*16, (idx // 8)*16
        h.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y))
        h.paste(ic.render(), (x, y))
    h.save('hero_icons.png')
    pv = Image.new('RGBA', (19*17+1, 18), (40, 40, 48, 255))
    for i, idx in enumerate(sorted(ICONS)):
        pv.paste(ICONS[idx].render(), (1+i*17, 1))
    for j, idx in enumerate(sorted(HERO)):
        pv.paste(HERO[idx].render(), (1+(17+j)*17, 1))
    pv.resize((pv.width*5, pv.height*5), Image.NEAREST).save('new.png')
