# 현대 세계 맵 전체를 지금 게임 자료 그대로 한 장으로 그림 (게임을 돌리지 않고 확인용)
#  ModernCityData.java(바닥·기물·위쪽 그림 번호, 지형 글자) + ModernLevel.java(가게 자리·집기 배치) + 그림 파일들을 겹침.
#  벽은 tiles_modern.png로 원작 방식을 흉내 냄 (아래가 벽이 아닌 벽은 가게 앞면, 나머지는 어두운 벽 윗면).
#  python3 render_now.py [출력.png] [배율]   → 기본 /tmp/modern_city.png, 배율 2
import os, re, sys
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
JAVA = os.path.join(ROOT, 'core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/')
A = os.path.join(ROOT, 'core/src/main/assets/')
AL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

data = open(JAVA + 'ModernCityData.java', encoding='utf-8').read()
lvl = open(JAVA + 'ModernLevel.java', encoding='utf-8').read()

def jstr(name):
    m = re.search(r'private static final String ' + name + r' =(.*?);', data, re.S)
    return ''.join(re.findall(r'"([^"]*)"', m.group(1)))
def decode(s):
    return [-1 if s[i] == '-' else AL.index(s[i]) * 64 + AL.index(s[i + 1]) for i in range(0, len(s), 2)]
W, H = map(int, re.search(r'W = (\d+), H = (\d+)', data).groups())
TER = re.findall(r'"([^"]*)"', re.search(r'String\[\] TER = \{(.*?)\};', data, re.S).group(1))
GROUND, BASE, TOP = decode(jstr('GROUND')), decode(jstr('BASE')), decode(jstr('TOP'))
VX = list(map(int, re.search(r'VENDOR_X = \{([^}]*)\}', data).group(1).split(',')))
VY = list(map(int, re.search(r'VENDOR_Y = \{([^}]*)\}', data).group(1).split(',')))
VT = re.findall(r'"(\w+)"', re.search(r'VENDOR_TYPE = \{([^}]*)\}', data).group(1))

SHOP_POS = [tuple(map(int, p)) for p in re.findall(r'\{(\d+), (\d+)\}', re.search(r'SHOP_POS = \{(.*?)\};', lvl, re.S).group(1))]
SHOP_ORDER = ['CONVENIENCE', 'CAFE', 'PHARMACY', 'BOOKSTORE', 'HARDWARE', 'CLOTHING', 'JEWELRY',
              'TTEOKBOKKI', 'FISHBREAD', 'SKEWER', 'POTATO', 'CINEMA', 'CONCESSION',
              'CHICKEN', 'FRUIT', 'CANDY', 'BURGER', 'MEALKIT']
SHOP_TYPES = [SHOP_ORDER.index(t) for t in re.findall(r'ModernClerk\.Shop\.(\w+)', re.search(r'SHOP_TYPES = \{(.*?)\};', lvl, re.S).group(1))]
lb = lvl[lvl.index('String[][] SHOP_LAYOUTS'):lvl.index('//집기 그림 번호')]
LAYOUTS = [re.findall(r'"([^"]*)"', blk) for blk in re.findall(r'\{ //[^\n]*\n(.*?)\n\t\t\}', lb, re.S)]
PROP_IMG = {c: int(n) for c, n in re.findall(r"PROP_IMG\.put\('(.)', (\d+)\)", lvl)}
for i, c in enumerate(re.search(r'String m = "([^"]*)"', lvl).group(1).replace(' ', '')): PROP_IMG[c] = 261 + i   # 상점가 집기
# 상점가 가게(CHICKEN부터)는 그림 자리가 따로 (ModernLevel.signImg·floorImg·matImg)
MK = SHOP_ORDER.index('CHICKEN')
def sign_img(o): return 256 + o - MK if o >= MK else 32 + o
def floor_img(o, v): return 32 + (o - MK) * 2 + v if o >= MK else o * 2 + v
def mat_img(o): return 48 + o - MK if o >= MK else 16 + o
def clerk_row(o): return 17 + o - MK if o >= MK else o
# 영화관 (ModernLevel.buildCinema 와 같은 규칙)
def jarr(name): return re.findall(r'"([^"]*)"', re.search(name + r' = \{(.*?)\};', lvl, re.S).group(1))
CIN_LOBBY, CIN_HALL = jarr('CINEMA_LOBBY'), jarr('CINEMA_HALL')
CIN_IMG = {c: int(n) for c, n in re.findall(r"CINEMA_IMG\.put\('(.)', (\d+)\)", lvl)}
GOERS = [tuple(map(int, g)) for g in re.findall(r'\{(\d+), (\d+), (\d+), (\d+)\}', re.search(r'GOERS = \{(.*?)\};', lvl, re.S).group(1))]
CIN_X, CIN_LOBBY_Y, CIN_HALL_Y = 20, 33, 39
def cinema():
    """(바닥 {칸: 번호}, 집기 [(x, y, 그림)], 직원·관객 [(x, y, clerks 줄)])"""
    fl, pr, people = {}, [], []
    for i in range(4): pr.append((22 + i, 32, 176 + i)); pr.append((30 + i, 32, 180 + i))
    for i in range(8): pr.append((24 + i, 38, 193 + i))
    for part, (lay, top) in enumerate(((CIN_LOBBY, CIN_LOBBY_Y), (CIN_HALL, CIN_HALL_Y))):
        scr = 0
        for y, row in enumerate(lay):
            for x, c in enumerate(row):
                cx, cy = CIN_X + x, top + y
                if part == 0: f = 28 if c == 'm' else 24 + (cx + cy) % 2
                elif y == 0 and 4 <= x <= 11: f = 29
                else: f = 27 if x in (0, 7, 8, 15) else 26
                fl[(cx, cy)] = f
                if c == '1': people.append((cx, cy, 11))
                elif c == '2': people.append((cx, cy, 12))
                elif c == 'S': pr.append((cx, cy, 202 + scr)); scr += 1
                elif c in CIN_IMG: pr.append((cx, cy, CIN_IMG[c]))
    for (x, y, look, seat) in GOERS: people.append((x, y, 13 + look))
    return fl, pr, people

def sheet(p): return Image.open(A + p).convert('RGBA')
def cut(im, i, cols=16): return im.crop(((i % cols) * 16, (i // cols) * 16, (i % cols) * 16 + 16, (i // cols) * 16 + 16))
TM, GR, CI, CT = sheet('environment/tiles_modern.png'), sheet('environment/custom_tiles/modern_ground.png'), \
    sheet('environment/custom_tiles/modern_city.png'), sheet('environment/custom_tiles/modern_city_top.png')
FL, PR, CL = sheet('environment/custom_tiles/modern_floors.png'), sheet('environment/custom_tiles/modern_props.png'), sheet('sprites/clerks.png')
def tm(c, r): return TM.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))

def at(x, y): return TER[y][x] if 0 <= y < H and 0 <= x < len(TER[y]) else '#'

def render():
    img = Image.new('RGBA', (W * 16, H * 16), (0, 0, 0, 255))
    for i, g in enumerate(GROUND):                              # 바닥
        if g >= 0: img.alpha_composite(cut(GR, g), ((i % W) * 16, (i // W) * 16))
    floors = {}
    for s, (left, top) in enumerate(SHOP_POS):                  # 가게 바닥 + 문 앞 깔개
        o = SHOP_TYPES[s]; lay = LAYOUTS[s]
        for y in range(len(lay)):
            for x in range(len(lay[0])):
                v = 1 if (x * 7 + y * 13) % 5 == 0 else 0
                if SHOP_ORDER[o] == 'HARDWARE': v = 1 if y == 5 else 0
                if SHOP_ORDER[o] in ('CONVENIENCE', 'PHARMACY', 'CANDY', 'BURGER'): v = 0
                if SHOP_ORDER[o] == 'FRUIT': v = (x + y) % 2
                if SHOP_ORDER[o] == 'CHICKEN': v = x % 2
                if SHOP_ORDER[o] == 'MEALKIT': v = 1 if y == 3 else 0
                floors[(left + x, top + y)] = floor_img(o, v)
        maty = top if at(left + 4, top - 1) == '+' else top + len(lay) - 1
        floors[(left + 4, maty)] = mat_img(o)
    cfl, cpr, cpeople = cinema()
    floors.update(cfl)
    for (x, y), f in floors.items(): img.alpha_composite(cut(FL, f), (x * 16, y * 16))
    over = []
    for y in range(H):                                          # 벽·문 (원작 벽 그리기 흉내)
        for x in range(W):
            ch = at(x, y); X, Y = x * 16, y * 16
            if ch in '#s':
                if at(x, y + 1) not in '#s+':
                    v = (1 if at(x + 1, y) not in '#s' else 0) | (2 if at(x - 1, y) not in '#s' else 0)
                    img.paste(tm(v, 5 if x % 2 else 6), (X, Y))
                    over.append((X, Y - 16, tm(0, 12)))
                else:
                    img.paste(Image.new('RGBA', (16, 16), (24, 24, 30, 255)), (X, Y))
            elif ch == '+':
                img.paste(tm(0, 7), (X, Y))
    for i, b in enumerate(BASE):                                # 도시 기물 아래쪽
        if b >= 0: img.alpha_composite(cut(CI, b), ((i % W) * 16, (i // W) * 16))
    clerks = []
    for s, (left, top) in enumerate(SHOP_POS):                  # 간판·가게 집기·점원
        o = SHOP_TYPES[s]; lay = LAYOUTS[s]
        img.alpha_composite(cut(PR, sign_img(o)), ((left + 3) * 16, (top + len(lay)) * 16))
        for y, row in enumerate(lay):
            for x, c in enumerate(row):
                if c in PROP_IMG: img.alpha_composite(cut(PR, PROP_IMG[c]), ((left + x) * 16, (top + y) * 16))
                if c == '@': clerks.append(((left + x) * 16 + 1, (top + y) * 16 + 1, clerk_row(o)))
    for (x, y, i) in cpr: img.alpha_composite(cut(PR, i), (x * 16, y * 16))
    for (x, y, r) in cpeople: clerks.append((x * 16 + 1, y * 16 + 1, r))
    for X, Y, t in over:
        if Y >= 0: img.alpha_composite(t, (X, Y))
    for X, Y, r in clerks: img.alpha_composite(CL.crop((14, r * 14, 28, r * 14 + 14)), (X, Y))
    for x, y, t in zip(VX, VY, VT):
        r = SHOP_ORDER.index(t); img.alpha_composite(CL.crop((14, r * 14, 28, r * 14 + 14)), (x * 16 + 1, y * 16 + 1))
    for i, t in enumerate(TOP):                                 # 나무 잎·가로등 머리·천막 (캐릭터보다 위)
        if t >= 0: img.alpha_composite(cut(CT, t), ((i % W) * 16, (i // W) * 16))
    for y in range(H):                                          # 도착 지점 표시
        for x in range(W):
            if at(x, y) == '@':
                d = ImageDraw.Draw(img); d.rectangle([x * 16 + 2, y * 16 + 2, x * 16 + 13, y * 16 + 13], outline=(255, 230, 0, 255), width=2)
    return img

def grid(img, z):
    """칸 번호 눈금 (8칸마다)"""
    big = img.resize((img.width * z, img.height * z), Image.NEAREST)
    out = Image.new('RGBA', (big.width + 28, big.height + 18), (20, 20, 26, 255)); out.alpha_composite(big, (28, 18))
    d = ImageDraw.Draw(out)
    for x in range(0, W + 1, 4):
        X = 28 + x * 16 * z; d.line([(X, 14), (X, 18)], fill=(255, 230, 0)); d.text((X + 2, 2), str(x), fill=(255, 230, 0))
    for y in range(0, H + 1, 4):
        Y = 18 + y * 16 * z; d.line([(24, Y), (28, Y)], fill=(255, 230, 0)); d.text((2, Y + 2), str(y), fill=(255, 230, 0))
    return out

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/modern_city.png'
    z = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    grid(render(), z).save(out)
    print(W, H, len(SHOP_POS), 'shops', [len(l) for l in LAYOUTS])
