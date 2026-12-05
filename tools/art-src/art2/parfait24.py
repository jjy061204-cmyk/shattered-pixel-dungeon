# 딸기 파르페 24x24 (16x16과 32x32 사이 세밀함)
from PIL import Image
from px import M, render, count_colors
N = 24
g = [['.'] * N for _ in range(N)]
def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: g[y][x] = c
def ell(cx, cy, rx, ry, c):
    for y in range(N):
        for x in range(N):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: put(x, y, c)
def row(y, x0, x1, c):
    for x in range(x0, x1 + 1): put(x, y, c)
TOP, BOT = 10, 17
def bowl(y):
    t = (y - TOP) / (BOT - TOP)
    half = 8.0 - t * t * 4.0 - t * 0.6
    return int(round(11.5 - half)), int(round(11.5 + half))
LAY = [(TOP, 'V'), (TOP + 2, 'J'), (TOP + 3, 'G'), (TOP + 5, 'P'), (TOP + 7, 'G')]
for y in range(TOP, BOT + 1):
    x0, x1 = bowl(y); mat = 'V'
    for sy, m in LAY:
        if y >= sy: mat = m
    row(y, x0, x1, mat); put(x0, y, 'g'); put(x1, y, 'g')
for x, y in ((7, TOP + 3), (13, TOP + 4), (10, TOP + 7)): put(x, y, 'o')
put(8, TOP + 5, 'B'); put(14, TOP + 5, 'B'); put(11, TOP + 1, 'B')
x0, x1 = bowl(BOT); row(BOT + 1, x0 + 1, x1 - 1, 'g')
for y in range(BOT + 2, 21): row(y, 10, 13, 'g')
row(21, 7, 16, 'F'); row(22, 6, 17, 'F')
for y in range(TOP + 1, BOT): 
    x0, _ = bowl(y); put(x0 + 1, y, 'h')
# 위쪽
ell(11.5, 8.6, 7.4, 2.8, 'C'); ell(11.5, 6.4, 5.0, 2.4, 'C'); ell(11.5, 4.6, 2.8, 1.8, 'C')
put(8, 8, 'c'); put(15, 8, 'c'); put(11, 6, 'c'); put(12, 6, 'c')
ell(5.0, 8.4, 2.4, 2.3, 'S'); ell(5.0, 9.0, 1.2, 1.0, 'q')
ell(18.0, 8.4, 2.4, 2.3, 'S'); ell(18.0, 9.0, 1.2, 1.0, 'q')
ell(11.5, 2.6, 2.0, 1.9, 'R'); put(11, 2, 'r'); put(12, 0, 's'); put(13, 0, 's')
for i in range(6):
    put(15 + i // 2 + (i % 2), 6 - i, 'W'); put(16 + i // 2 + (i % 2), 6 - i, 'W')
put(17, 4, 'w'); put(18, 2, 'w')
ell(7.6, 4.2, 1.6, 1.0, 'L'); put(7, 4, 'l')
filled = [[g[y][x] != '.' for x in range(N)] for y in range(N)]
for y in range(N):
    for x in range(N):
        if filled[y][x]: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N and filled[ny][nx] and g[ny][nx] not in 's':
                g[y][x] = 'k'; break
MATS = {
    'g': M((214, 236, 248), 'even', gloss=True, lo=3), 'F': M((214, 236, 248), 'hcyl', gloss=True, lo=3),
    'V': M((252, 246, 226), 'cyl', gloss=True, edge=False, spread=0.7),
    'J': M((190, 26, 52), 'cyl', gloss=True, edge=False, spread=0.6),
    'G': M((226, 166, 76), 'cyl', edge=False, spread=0.7), 'o': ('G', 1),
    'P': M((250, 164, 192), 'cyl', gloss=True, edge=False, spread=0.6),
    'B': M((60, 70, 150), 'even'),
    'C': M((252, 250, 244), 'sphere', gloss=True, light=(0.35, 0.25)), 'c': ('C', 2),
    'S': M((226, 40, 52), 'sphere', gloss=True, light=(0.3, 0.3)), 'q': M((255, 196, 196), 'even'),
    'R': M((200, 20, 40), 'sphere', gloss=True, light=(0.3, 0.3)),
    'W': M((240, 200, 120), 'even'), 'w': ('W', 1),
    'L': M((80, 190, 110), 'even', gloss=True), 'l': ('L', 1),
}
FIXED = {'h': (255, 255, 255), 's': (90, 120, 60), 'r': (255, 230, 236)}
HD = render('\n'.join(''.join(r) for r in g), MATS, FIXED)
assert HD.size == (24, 24), HD.size
pal = list(set(HD.getpixel((x, y))[:3] for x in range(24) for y in range(24) if HD.getpixel((x, y))[3] > 0))
def nearest(c): return min(pal, key=lambda p: sum((p[i] - c[i]) ** 2 for i in range(3)))
SD = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y in range(16):
    for x in range(16):
        xs = range(int(x * 1.5), min(24, int(x * 1.5) + 2)); ys = range(int(y * 1.5), min(24, int(y * 1.5) + 2))
        px = [HD.getpixel((a, b)) for a in xs for b in ys]
        vis = [p for p in px if p[3] > 0]
        if len(vis) * 2 >= len(px):
            avg = tuple(sum(p[i] for p in vis) // len(vis) for i in range(3))
            SD.putpixel((x, y), nearest(avg) + (255,))
if __name__ == '__main__':
    print(count_colors(HD))
    big = Image.new('RGBA', (24 * 12 + 40, 24 * 12 + 20), (52, 44, 36, 255))
    b = HD.resize((24 * 12, 24 * 12), Image.NEAREST); big.paste(b, (20, 10), b)
    big.save('parfait24_preview.png')
