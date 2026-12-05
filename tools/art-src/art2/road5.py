# 큰길(4차선, 0~3줄)과 아랫길(2차선, 4~5줄): 2048 x 128
from PIL import Image
ROAD_W = 54
road = Image.new('RGBA', (2048, 128), (0, 0, 0, 0)); rp = road.load()
WHITE = (244, 244, 238, 255); YELLOW = (246, 200, 56, 255); SHADOW = (38, 40, 46, 255); CURB = (120, 122, 128, 255)
def crosswalk(c, top, bottom):
    x0 = (c - 2) * 16
    for y0 in range(top + 4, bottom - 3, 7):
        for y in range(y0, y0 + 4):
            for x in range(x0 + 2, x0 + 46): rp[x, y] = WHITE
        for x in range(x0 + 3, x0 + 46): rp[x, y0 + 4] = (70, 72, 80, 255)
    for y in range(top + 3, bottom - 2):
        for x in (x0 - 7, x0 - 6, x0 - 5, x0 + 52, x0 + 53, x0 + 54):
            if 0 <= x < ROAD_W * 16: rp[x, y] = WHITE
def in_cross(x, cross):
    return any((c - 2) * 16 - 8 <= x < (c + 1) * 16 + 8 for c in cross)
def edges(top, bottom):
    for x in range(ROAD_W * 16):
        rp[x, top] = SHADOW; rp[x, top + 1] = (50, 52, 58, 255)
        rp[x, bottom] = CURB; rp[x, bottom - 1] = (60, 62, 68, 255)
# 큰길
MAIN = (5, 27, 49)
edges(0, 63)
for x in range(ROAD_W * 16):
    if in_cross(x, MAIN): continue
    rp[x, 30] = YELLOW; rp[x, 33] = YELLOW
    if (x // 12) % 2 == 0:
        rp[x, 15] = WHITE; rp[x, 16] = WHITE; rp[x, 47] = WHITE; rp[x, 48] = WHITE
for c in MAIN: crosswalk(c, 0, 64)
# 아랫길
SIDE = (10, 27, 45)
edges(64, 95)
for x in range(ROAD_W * 16):
    if in_cross(x, SIDE): continue
    if (x // 10) % 2 == 0: rp[x, 79] = YELLOW; rp[x, 80] = YELLOW
for c in SIDE: crosswalk(c, 64, 96)
def manhole(cx, cy):
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= 25:
                c = (74, 76, 82, 255) if d > 16 else (90, 92, 98, 255)
                if d <= 16 and (x + y) % 3 == 0: c = (70, 72, 78, 255)
                rp[x, y] = c
for cx, cy in ((12, 8), (36, 40), (44, 24), (20, 72), (40, 88)): manhole(cx * 16 + 8, cy)
road.save('modern_road5.png'); print('ok')
