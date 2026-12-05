# 게임의 문·벽 그리기 규칙을 그대로 옮긴 작은 렌더러 (DungeonTerrainTilemap / DungeonWallsTilemap)
from PIL import Image
from compose import Sheet
WALLS = set('#DB')
OBJ = {'T': (132, 244), 'U': (128, 240), 'F': (129, 241), 'S': (130, 242), 's': (131, 243), 'P': (121, 233), 'G': (122, 234), 'g': (125, 237)}
FLOORS = {'.': None, ',': 1, '"': 2, '_': 4, '<': 16, '>': 17}
DOORS = {'+': 'closed', "'": 'open', 'L': 'locked'}
def render(sheet, rows, floor=0):
    h = len(rows); w = len(rows[0]); ts = sheet.ts
    def at(x, y):
        if x < 0 or y < 0 or x >= w or y >= h: return '#'
        return rows[y][x]
    wall = lambda c: c in WALLS
    im = Image.new('RGBA', (w * ts, h * ts), (0, 0, 0, 255))
    top = []
    for y in range(h):
        for x in range(w):
            c = at(x, y); below = at(x, y + 1); above = at(x, y - 1)
            t = None
            if wall(c):
                if wall(below): t = None
                elif below in DOORS: t = 88
                else:
                    base = {'#': 80, 'D': 84, 'B': 92}[c]
                    if c == '#' and (x * 7 + y * 3) % 5 == 0: base = 96
                    t = base + ((1 if not wall(at(x + 1, y)) else 0) + (2 if not wall(at(x - 1, y)) else 0) if c == '#' else 0)
                # 벽 위 층
                if not wall(below):
                    if below in DOORS:
                        s = DOORS[below]
                        top.append((x, y, {'closed': 227, 'locked': 228, 'open': None}[s]))
                else:
                    v = 144 + (1 if not wall(at(x + 1, y)) else 0) + (2 if not wall(at(x + 1, y + 1)) else 0) \
                        + (4 if not wall(at(x - 1, y + 1)) else 0) + (8 if not wall(at(x - 1, y)) else 0)
                    top.append((x, y, v))
            else:
                if c in DOORS:
                    s = DOORS[c]
                    t = 116 if wall(above) else {'closed': 112, 'open': 113, 'locked': 114}[s]
                elif c in OBJ:
                    t = OBJ[c][0]
                    top.append((x, y - 1, OBJ[c][1]))
                else:
                    f = FLOORS.get(c)
                    if f is None:
                        hsh = (x * 31 + y * 17) % 20
                        f = 6 if hsh < 8 else (12 if hsh == 9 else floor)
                    t = f
                if wall(below):
                    base = {'open': 208, 'closed': 212, 'locked': 216}.get(DOORS.get(c), 192)
                    v = base + (1 if not wall(at(x + 1, y + 1)) else 0) + (2 if not wall(at(x - 1, y + 1)) else 0)
                    top.append((x, y, v))
                elif below in DOORS:
                    top.append((x, y, 225 if DOORS[below] == 'open' else 224))
            if t is not None:
                if (c in DOORS or c in OBJ) and not wall(c): im.alpha_composite(sheet.t(floor), (x * ts, y * ts))
                im.alpha_composite(sheet.t(t), (x * ts, y * ts))
    for (x, y, v) in top:
        if v is not None: im.alpha_composite(sheet.t(v), (x * ts, y * ts))
    return im
FRONT = lambda d: ["#####", "#...#", "##" + d + "##", "#...#", "#####"]
SIDE = lambda d: ["#####", "#.#.#", "#." + "#" + ".#", "#." + d + ".#", "#.#.#", "#####"]
if __name__ == '__main__':
    A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
    vc = Sheet(A + 'tiles_vampire_castle.png', 24); city = Sheet(A + 'tiles_city.png', 16)
    out = Image.new('RGBA', (6 * 130, 2 * 150 + 10), (40, 40, 50, 255))
    for k, d in enumerate(['+', "'", 'L']):
        out.alpha_composite(render(vc, FRONT(d)), (k * 130, 0))
        out.alpha_composite(render(vc, SIDE(d)), ((k + 3) * 130, 0))
        out.alpha_composite(render(city, FRONT(d)), (k * 130, 160))
        out.alpha_composite(render(city, SIDE(d)), ((k + 3) * 130, 160))
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save('/tmp/doors_test.png')
