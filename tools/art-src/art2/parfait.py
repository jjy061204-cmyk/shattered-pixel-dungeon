# 실험용 32x32 음식: 딸기 파르페
# 32x32로 그린 뒤, 게임에서는 16x16 자리 크기에 두 배 촘촘하게 그려짐
from PIL import Image
from px import M, render, preview, count_colors, ramp, mix

N = 32
g = [['.'] * N for _ in range(N)]

def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: g[y][x] = c
def ell(cx, cy, rx, ry, c, only=None):
    for y in range(N):
        for x in range(N):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                if only is None or g[y][x] in only: put(x, y, c)
def row(y, x0, x1, c, only=None):
    for x in range(x0, x1 + 1):
        if only is None or g[y][x] in only: put(x, y, c)
def line(x0, y0, x1, y1, c, w=1):
    n = max(abs(x1 - x0), abs(y1 - y0)) + 1
    for i in range(n):
        x = round(x0 + (x1 - x0) * i / (n - 1)); y = round(y0 + (y1 - y0) * i / (n - 1))
        for d in range(w): put(x + d, y, c)

# ---- 유리잔 (가장자리 12줄, 아래로 좁아짐) ----
TOP, BOT = 13, 24
def bowl(y):
    t = (y - TOP) / (BOT - TOP)
    half = 11.0 - t * t * 5.5 - t * 1.0
    return int(round(15.5 - half)), int(round(15.5 + half))
LAYERS = [  # (시작 줄, 재질)
    (TOP, 'V'), (TOP + 2, 'J'), (TOP + 4, 'G'), (TOP + 7, 'P'), (TOP + 9, 'J'), (TOP + 10, 'G')]
for y in range(TOP, BOT + 1):
    x0, x1 = bowl(y)
    mat = 'V'
    for sy, m in LAYERS:
        if y >= sy: mat = m
    row(y, x0, x1, mat)
    put(x0, y, 'g'); put(x1, y, 'g')
# 층 경계를 살짝 물결치게 + 시리얼 알갱이
prev = None
for y in range(TOP, BOT + 1):
    x0, x1 = bowl(y)
    cur = [g[y][x] for x in range(N)]
    if prev is not None:
        for x in range(x0 + 1, x1):
            if cur[x] != prev[x] and prev[x] not in '.g' and cur[x] == 'G' and x % 4 == 1:
                put(x, y, prev[x])
    for x in range(x0 + 1, x1):
        if g[y][x] == 'G' and (x * 5 + y * 3) % 7 == 0: put(x, y, 'o')
    prev = cur
# 블루베리가 유리 너머로 보임
for bx, by in ((10, TOP + 7), (19, TOP + 7), (14, TOP + 3)):
    ell(bx + .5, by + .5, 1.4, 1.3, 'B')
# 바닥 줄
x0, x1 = bowl(BOT)
row(BOT + 1, x0 + 1, x1 - 1, 'g')
# ---- 다리와 받침 ----
for y in range(BOT + 2, 29): row(y, 14, 17, 'g')
row(29, 10, 21, 'F'); row(30, 9, 22, 'F')
# 유리 반사광
for y in range(TOP + 1, BOT - 1):
    x0, _ = bowl(y)
    if y % 6 != 5: put(x0 + 2, y, 'h')
put(15, BOT + 3, 'h'); put(14, BOT + 2, 'h')

# ---- 위쪽: 생크림, 딸기, 체리, 웨하스, 민트 ----
ell(15.5, 11.6, 10.0, 3.6, 'C')                  # 크림 둔덕
ell(15.5, 8.6, 7.0, 3.2, 'C')
ell(15.5, 6.2, 4.0, 2.4, 'C')
for x in (9, 13, 18, 22):                         # 크림 주름
    put(x, 10, 'c'); put(x, 11, 'c')
put(12, 7, 'c'); put(19, 7, 'c'); put(15, 9, 'c'); put(16, 9, 'c')
# 딸기 반쪽 (왼쪽, 오른쪽)
ell(7.5, 10.8, 3.2, 3.0, 'S'); ell(7.5, 11.5, 1.8, 1.6, 'q')
ell(24.5, 10.8, 3.2, 3.0, 'S'); ell(24.5, 11.5, 1.8, 1.6, 'q')
for x, y in ((6, 9), (9, 10), (5, 12), (23, 9), (26, 10), (27, 12), (22, 12)):
    if g[y][x] == 'S': put(x, y, 'e')
# 체리
ell(15.5, 3.6, 2.6, 2.5, 'R')
line(16, 1, 18, 0, 's'); put(16, 0, '.')
put(14, 2, 'r')
# 웨하스 막대 (오른쪽으로 비스듬히)
for i in range(9):
    x = 20 + i // 2 * 1 + (i % 2); y = 9 - i
    put(x, y, 'W'); put(x + 1, y, 'W'); put(x + 2, y, 'W')
for i in range(0, 9, 2):
    x = 20 + i // 2 + (i % 2); y = 9 - i
    put(x + 1, y, 'w')
# 민트 잎
ell(11.0, 5.4, 2.2, 1.3, 'L'); ell(9.2, 6.6, 1.8, 1.2, 'L')
put(11, 5, 'l'); put(10, 6, 'l')
# 블루베리 하나 크림 위에
ell(19.0, 6.8, 1.4, 1.3, 'B')

# ---- 바깥 외곽선 ----
filled = [[g[y][x] != '.' for x in range(N)] for y in range(N)]
for y in range(N):
    for x in range(N):
        if filled[y][x]: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N and filled[ny][nx] and g[ny][nx] not in 's':
                g[y][x] = 'k'; break

art = '\n'.join(''.join(r) for r in g)
MATS = {
    'g': M((214, 236, 248), 'even', gloss=True, lo=3),
    'F': M((214, 236, 248), 'hcyl', gloss=True, lo=3),
    'V': M((252, 246, 226), 'cyl', gloss=True, edge=False, spread=0.7),
    'J': M((190, 26, 52), 'cyl', gloss=True, edge=False, spread=0.6),
    'G': M((226, 166, 76), 'cyl', edge=False, spread=0.7),
    'o': ('G', 1),
    'P': M((250, 164, 192), 'cyl', gloss=True, edge=False, spread=0.6),
    'B': M((60, 70, 150), 'sphere', gloss=True, light=(0.3, 0.3)),
    'C': M((252, 250, 244), 'sphere', gloss=True, light=(0.35, 0.25)),
    'c': ('C', 2),
    'S': M((226, 40, 52), 'sphere', gloss=True, light=(0.3, 0.3)),
    'q': M((255, 196, 196), 'even'),
    'R': M((200, 20, 40), 'sphere', gloss=True, light=(0.3, 0.3)),
    'W': M((236, 190, 110), 'flat'),
    'w': ('W', 1),
    'L': M((80, 190, 110), 'sphere', gloss=True), 'l': ('L', 1),
}
FIXED = {'h': (255, 255, 255), 'e': (255, 236, 160), 'r': (255, 230, 236), 's': (90, 120, 60)}
HD = render(art, MATS, FIXED)
assert HD.size == (32, 32), HD.size

# ---- 16x16 대체 그림 (색 평균 후 원래 색으로 맞춤) ----
pal = list(set(p[:3] for p in HD.getdata() if p[3] > 0))
def nearest(c):
    return min(pal, key=lambda p: sum((p[i] - c[i]) ** 2 for i in range(3)))
SD = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y in range(16):
    for x in range(16):
        px = [HD.getpixel((x * 2 + dx, y * 2 + dy)) for dx in (0, 1) for dy in (0, 1)]
        vis = [p for p in px if p[3] > 0]
        if len(vis) >= 2:
            avg = tuple(sum(p[i] for p in vis) // len(vis) for i in range(3))
            SD.putpixel((x, y), nearest(avg) + (255,))

if __name__ == '__main__':
    HD.save('/home/claude/work/art2/parfait32.png'); SD.save('/home/claude/work/art2/parfait16.png')
    big = Image.new('RGBA', (32 * 12 + 16 * 12 + 40, 32 * 12 + 20), (52, 44, 36, 255))
    b1 = HD.resize((32 * 12, 32 * 12), Image.NEAREST); big.paste(b1, (10, 10), b1)
    b2 = SD.resize((16 * 12, 16 * 12), Image.NEAREST); big.paste(b2, (32 * 12 + 30, 10), b2)
    big.save('/home/claude/work/art2/parfait_preview.png')
    print(count_colors(HD), 'colors')
