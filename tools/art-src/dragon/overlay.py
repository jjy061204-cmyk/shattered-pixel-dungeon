# 고룡의 둥지 덧그림 (custom_tiles/dragon_nest.png, 256x32)
#  0~3 용암 수로 (붉은 주황 녹은 돌, 검붉은 결 — 12-15 물과 확실히 구분되게)   4~7 요그의 타락 (검보라 촉수가 바닥을 뒤덮음, 반투명)
#  8~11 벽화 (흰 벽면 위 금선 그림: 맹약·잠·봉인·타락)   물은 water_dragon_nest.png 32x32 금빛 샘
#  16~31 용암 테두리 16가지 (16 + 용암이 아닌 이웃: 1 위·2 오른쪽·4 아래·8 왼쪽)
import sys, math, random
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from PIL import Image
from recolor import GOLD, MARBLE

ENV = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'

def lava(seed):
    """용암: 붉은 주황 녹은 돌이 물결치고, 물결 골에 식어 가는 검붉은 결"""
    im = Image.new('RGBA', (16, 16)); p = im.load(); rnd = random.Random(seed)
    for y in range(16):
        for x in range(16):
            # 16칸마다 이어지게 2π 주기
            v = math.sin((x + y) * math.pi / 8) * 0.7 + math.sin((2 * x - y) * math.pi / 8 + 1.0) * 0.45 + math.sin((x - 3 * y) * math.pi / 8 + 2.0) * 0.25
            if v > 1.05: c = (255, 232, 140)
            elif v > 0.45: c = (255, 168, 52)
            elif v > -0.3: c = (232, 92, 30)
            else: c = (178, 46, 26)
            p[x, y] = c + (255,)
    # 식어 가는 검붉은 결 몇 칸 (점처럼 보이지 않게 물결 골을 따라 가늘게)
    for y in range(16):
        for x in range(16):
            v = math.sin((x + y) * math.pi / 8) * 0.7 + math.sin((2 * x - y) * math.pi / 8 + 1.0) * 0.45 + math.sin((x - 3 * y) * math.pi / 8 + 2.0) * 0.25
            if v < -1.05: p[x, y] = (122, 30, 22, 255)
    return im

def corruption(seed):
    im = Image.new('RGBA', (16, 16)); p = im.load(); rnd = random.Random(seed)
    # 촉수 두세 가닥 (구불구불한 굵은 선, 가운데 밝은 보라 줄무늬)
    for k in range(3):
        x, y = rnd.uniform(0, 16), rnd.choice((0.0, 16.0)) if k % 2 else rnd.uniform(0, 16)
        ang = rnd.uniform(0, 6.28); w = rnd.uniform(1.2, 2.0)
        for step in range(40):
            ang += rnd.uniform(-0.5, 0.5); x += math.cos(ang) * 0.6; y += math.sin(ang) * 0.6
            for yy in range(int(y - 2), int(y + 3)):
                for xx in range(int(x - 2), int(x + 3)):
                    if 0 <= xx < 16 and 0 <= yy < 16:
                        d = math.hypot(xx + .5 - x, yy + .5 - y)
                        if d < w: p[xx, yy] = ((92, 52, 112, 235) if d < w * 0.45 else (34, 16, 44, 235))
            w = max(0.7, w - 0.02)
    # 촉수 둘레에만 옅은 검보라 번짐 (칸 전체를 덮으면 네모가 드러나서 12-15에 바꿈)
    solid = {(x, y) for y in range(16) for x in range(16) if p[x, y][3] > 200}
    for y in range(16):
        for x in range(16):
            if (x, y) in solid: continue
            d = min((abs(x - a) + abs(y - b) for a, b in solid), default=99)
            if d <= 1: p[x, y] = (40, 20, 52, 110)
            elif d <= 2: p[x, y] = (40, 20, 52, 55)
    # 눈 하나 (가끔)
    if seed % 2 == 0:
        cx, cy = rnd.randrange(4, 12), rnd.randrange(4, 12)
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): p[cx + dx, cy + dy] = (30, 10, 30, 255)
        p[cx, cy] = (214, 60, 80, 255)
    return im

MURAL = [
    # 0 맹약: 왕(작은 사람)이 검을 들고 고룡 머리 앞에
    ["................",
     "..GGGGGGGGGGGG..",
     ".G............G.",
     ".G.......gg...G.",
     ".G......gggg..G.",
     ".G..k....gg.g.G.",
     ".G..k...gggggg..",
     ".G.ppp...gggg.G.",
     ".G..p.....gg..G.",
     ".G.p.p........G.",
     ".G............G.",
     "..GGGGGGGGGGGG..",
     "................"],
    # 1 잠: 몸을 말고 잠든 고룡
    ["................",
     "..GGGGGGGGGGGG..",
     ".G............G.",
     ".G...gggggg...G.",
     ".G..g......g..G.",
     ".G.g..gggg..g.G.",
     ".G.g.g.oo.g.g.G.",
     ".G..g.gggg.g..G.",
     ".G...g....g...G.",
     ".G....gggg....G.",
     ".G............G.",
     "..GGGGGGGGGGGG..",
     "................"],
    # 2 봉인: 문과 검, 룬 원
    ["................",
     "..GGGGGGGGGGGG..",
     ".G.....gggg...G.",
     ".G....g....g..G.",
     ".G...g..k...g.G.",
     ".G...g..k...g.G.",
     ".G...g.kkk..g.G.",
     ".G...g..k...g.G.",
     ".G....g....g..G.",
     ".G.....gggg...G.",
     ".G............G.",
     "..GGGGGGGGGGGG..",
     "................"],
    # 3 타락: 고룡 머리에 박힌 눈, 검은 촉수
    ["................",
     "..GGGGGGGGGGGG..",
     ".G............G.",
     ".G...gggg.....G.",
     ".G..gggggg.v..G.",
     ".G..gg.e.g.v..G.",
     ".G..gggggg..v.G.",
     ".G...gggg..v..G.",
     ".G.v.....v.v..G.",
     ".G..v.v.v.....G.",
     ".G............G.",
     "..GGGGGGGGGGGG..",
     "................"],
]
def mural(i):
    face = Image.open(ENV + 'tiles_dragon_nest.png').convert('RGBA').crop((0, 5 * 16, 16, 6 * 16))   # 솟은 벽 앞면 바탕
    im = face.copy(); p = im.load()
    cols = {'G': GOLD[2], 'g': GOLD[4], 'k': (250, 247, 238), 'p': GOLD[3], 'o': GOLD[5], 'e': (214, 60, 80), 'v': (52, 24, 62)}
    for y, row in enumerate(MURAL[i]):
        for x, ch in enumerate(row):
            if ch in cols:
                yy = y + 2
                if yy < 16: p[x, yy] = cols[ch] + (255,)
    return im

def water():
    """금빛이 비치는 맑은 샘물 (32x32 이어 붙는 무늬): 밝은 크림 바탕에 금빛 물결 줄"""
    im = Image.new('RGBA', (32, 32)); p = im.load()
    for y in range(32):
        for x in range(32):
            v = math.sin(x * math.pi / 16 + math.sin(y * math.pi / 16) * 1.5) * 0.6 + math.sin(y * math.pi / 8 + x * math.pi / 16) * 0.5
            c = (236, 220, 170) if v > 0.8 else (220, 200, 146) if v > 0.1 else (204, 182, 128) if v > -0.6 else (190, 166, 112)
            p[x, y] = c + (255,)
    return im

def edge_depth(side, t, base=2):
    """가장자리 띠 두께: 칸 끝(t=0,15)에서는 base로 모여 이웃 칸과 이어지고, 가운데는 물결"""
    k = {'n': 0.0, 'e': 1.7, 's': 3.1, 'w': 4.6}[side]
    mid = math.sin(t * math.pi / 15)          # 0 → 1 → 0
    return base + round(mid * (0.8 + 0.9 * math.sin(t * 0.9 + k)))

def lava_rim(mask):
    """용암 테두리 (mask: 1 위, 2 오른쪽, 4 아래, 8 왼쪽이 용암이 아님)
    바깥부터: 검붉게 식은 껍질 → 달아오른 금빛 줄 → 주황 번짐 (반투명)"""
    im = Image.new('RGBA', (16, 16)); p = im.load()
    sides = [('n', 1), ('e', 2), ('s', 4), ('w', 8)]
    for y in range(16):
        for x in range(16):
            best = None
            for side, bit in sides:
                if not mask & bit: continue
                t, d = {'n': (x, y), 's': (x, 15 - y), 'w': (y, x), 'e': (y, 15 - x)}[side]
                dep = edge_depth(side, t)
                r = d - dep          # 음수면 껍질 안
                if best is None or r < best: best = r
            if best is None: continue
            if best < -1: c = (64, 30, 26, 255)
            elif best < 0: c = (104, 44, 30, 255)
            elif best == 0: c = (255, 222, 130, 255)
            elif best == 1: c = (255, 176, 70, 200)
            elif best == 2: c = (255, 150, 60, 90)
            else: continue
            p[x, y] = c
    return im

if __name__ == '__main__':
    sheet = Image.new('RGBA', (256, 32))
    for i in range(4): sheet.alpha_composite(lava(i + 1), (i * 16, 0))
    for i in range(4): sheet.alpha_composite(corruption(i + 10), ((4 + i) * 16, 0))
    for i in range(4): sheet.alpha_composite(mural(i), ((8 + i) * 16, 0))
    for m in range(16): sheet.alpha_composite(lava_rim(m), (m * 16, 16))
    sheet.save(ENV + 'custom_tiles/dragon_nest.png')
    water().save(ENV + 'water_dragon_nest.png')
    if len(sys.argv) > 1:
        bg = Image.new('RGBA', (256, 32), (226, 218, 202, 255)); bg.alpha_composite(sheet)
        bg.resize((1024, 128), Image.NEAREST).save(sys.argv[1])
