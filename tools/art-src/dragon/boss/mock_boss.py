# 25층 고룡 보스 방 확인용 장면 (게임을 돌리지 않고 타일·고룡 그림·예고 칸을 어림으로 겹침)
#  python3 mock_boss.py 출력.png [breath]
import sys, os, re, math
from PIL import Image, ImageDraw
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
J = A + '../java/com/shatteredpixel/shatteredpixeldungeon/levels/DragonBossLevel.java'
src = open(J, encoding='utf-8').read()
MAP = re.findall(r'"([#~.,$_PX=<]{31})"', src)
H, W = len(MAP), len(MAP[0])
T = Image.open(A + 'environment/tiles_dragon_nest.png').convert('RGBA')
O = Image.open(A + 'environment/custom_tiles/dragon_nest.png').convert('RGBA')
WAT = Image.open(A + 'environment/water_dragon_nest.png').convert('RGBA')
def t(c, r, im=T): return im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
def at(x, y): return MAP[y][x] if 0 <= y < H and 0 <= x < W else '#'
im = Image.new('RGBA', (W * 16, H * 16), (20, 18, 22, 255))
for y in range(H):
    for x in range(W):
        ch = at(x, y); X, Y = x * 16, y * 16
        if ch == '#':
            if at(x, y + 1) != '#':
                im.alpha_composite(t(x % 4, 5), (X, Y))
            else:
                im.alpha_composite(t(0, 9), (X, Y))
            continue
        base = {'.': (0, 0), ',': (1, 0), '$': (4, 0), '_': (4, 0), 'X': (4, 0), '<': (0, 1)}.get(ch, (0, 0))
        im.alpha_composite(t(*base), (X, Y))
        if ch == '~':
            im.alpha_composite(t((x * 7 + y * 3) % 4, 0, O), (X, Y))
            m = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if at(x + dx, y + dy) != '~')
            if m: im.alpha_composite(t(m, 1, O), (X, Y))
        if ch == '=':
            im.alpha_composite(WAT.crop(((x % 2) * 16, (y % 2) * 16, (x % 2) * 16 + 16, (y % 2) * 16 + 16)), (X, Y))
            m = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if at(x + dx, y + dy) not in '=#')
            im.alpha_composite(t(m, 2), (X, Y))
for y in range(H):
    for x in range(W):
        if at(x, y) == 'P':
            im.alpha_composite(t(0, 8), (x * 16, y * 16))
            im.alpha_composite(t(0, 15), (x * 16, y * 16 - 16))

breath = len(sys.argv) > 2 and sys.argv[2] == 'breath'
empty = len(sys.argv) > 2 and sys.argv[2] == 'empty'
FW, FH, AX, BY = 232, 208, 145, 193   # 게임 안에서는 2/3배
SC = 2 / 3
sheet = Image.open(A + 'sprites/dragon_boss.png').convert('RGBA')
def dragon(cx, cy, frame, facing):
    r, c = divmod(frame, 8)
    f = sheet.crop((c * FW, r * FH, (c + 1) * FW, (r + 1) * FH)).resize((round(FW * SC), round(FH * SC)), Image.LANCZOS)
    ax = AX
    if facing < 0:
        f = f.transpose(Image.FLIP_LEFT_RIGHT); ax = FW - AX
    x = int((cx + 0.5) * 16 - ax * SC); y = int((cy + 3) * 16 - 3 - BY * SC)
    im.alpha_composite(f, (x, y))
hero = Image.open(A + 'sprites/warrior.png').convert('RGBA').crop((0, 0, 12, 15))
def put_hero(x, y): im.alpha_composite(hero, (x * 16 + 2, y * 16 + 1))

def warn(cells):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (x, y) in cells:
        d.rectangle([x * 16 + 1, y * 16 + 1, x * 16 + 14, y * 16 + 14], fill=(255, 90, 30, 70), outline=(255, 90, 30, 200))
    im.alpha_composite(ov)

def line(a, b):
    # Bresenham (Ballistica 와 비슷)
    (x0, y0), (x1, y1) = a, b
    dx, dy = abs(x1 - x0), abs(y1 - y0); sx = 1 if x1 > x0 else -1; sy = 1 if y1 > y0 else -1
    pts = []; err = dx - dy; x, y = x0, y0
    while True:
        pts.append((x, y))
        if (x, y) == (x1, y1): break
        e2 = 2 * err
        if e2 > -dy: err -= dy; x += sx
        if e2 < dx: err += dx; y += sy
    return pts

if breath:
    cx, cy, f = 4, 14, 1
    mx, my = cx + 3 * f, cy - 1
    cells = []
    for y in range(4, 25):
        for x in range(2, 29):
            fx = (x - mx) * f; dy = y - my
            if fx < 0 or fx > 22 or abs(dy) > 1 + fx * 0.5: continue
            if abs(x - cx) <= 2 and abs(y - cy) <= 2: continue
            if at(x, y) in '#P~': continue
            ok = all(at(px, py) != 'P' for (px, py) in line((mx, my), (x, y))[1:-1])
            if ok: cells.append((x, y))
    warn(cells)
    dragon(cx, cy, 33, f)
    put_hero(10, 9)
elif not empty:
    dragon(15, 14, 0, 1)
    put_hero(15, 20)
im.save(sys.argv[1])
print('saved', sys.argv[1])
