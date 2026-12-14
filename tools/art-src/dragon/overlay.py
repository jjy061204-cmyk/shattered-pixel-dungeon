# 고룡의 둥지 덧그림 (custom_tiles/dragon_nest.png, 256x32)
#  0~3 용암 수로 (붉은 주황 녹은 돌, 검붉은 결 — 12-15 물과 확실히 구분되게)   4~7 요그의 타락 (검보라 촉수가 바닥을 뒤덮음, 반투명)
#  8~11 벽화 (흰 벽면 위 금선 그림: 맹약·잠·봉인·타락)   물은 water_dragon_nest.png 32x32 청록 성수 샘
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
    # 바닥 전체에 옅은 검보라 막
    for y in range(16):
        for x in range(16):
            p[x, y] = (40, 20, 52, 70)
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
    """맑은 성수 샘 (32x32 이어 붙는 무늬): 용암과 헷갈리지 않게 차가운 물빛 — 청록 물결, 흰 반짝임, 가끔 금빛 윤슬"""
    im = Image.new('RGBA', (32, 32)); p = im.load()
    for y in range(32):
        for x in range(32):
            v = math.sin(x * math.pi / 16 + math.sin(y * math.pi / 16) * 1.5) * 0.6 + math.sin(y * math.pi / 8 + x * math.pi / 16) * 0.5
            c = (196, 240, 236) if v > 0.85 else (122, 204, 210) if v > 0.15 else (84, 170, 190) if v > -0.55 else (62, 138, 168)
            p[x, y] = c + (255,)
    for (x, y) in ((5, 7), (21, 3), (13, 20), (28, 25), (3, 28)):
        p[x, y] = (255, 255, 250, 255)
    for (x, y) in ((17, 12), (9, 15)):
        p[x, y] = (255, 226, 130, 255); p[x + 1, y] = (240, 200, 110, 255)
    return im

if __name__ == '__main__':
    sheet = Image.new('RGBA', (256, 32))
    for i in range(4): sheet.alpha_composite(lava(i + 1), (i * 16, 0))
    for i in range(4): sheet.alpha_composite(corruption(i + 10), ((4 + i) * 16, 0))
    for i in range(4): sheet.alpha_composite(mural(i), ((8 + i) * 16, 0))
    sheet.save(ENV + 'custom_tiles/dragon_nest.png')
    water().save(ENV + 'water_dragon_nest.png')
    if len(sys.argv) > 1:
        bg = Image.new('RGBA', (256, 32), (226, 218, 202, 255)); bg.alpha_composite(sheet)
        bg.resize((1024, 128), Image.NEAREST).save(sys.argv[1])
