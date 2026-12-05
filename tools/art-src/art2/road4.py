# 4차선 도로 표시: 2048 x 64 (지도 1번 칸부터 66칸까지)
from PIL import Image
ROAD_W = 66
road = Image.new('RGBA', (2048, 64), (0, 0, 0, 0)); rp = road.load()
WHITE = (244, 244, 238, 255); WHITE_S = (190, 192, 196, 255)
YELLOW = (246, 200, 56, 255); SHADOW = (38, 40, 46, 255); CURB = (120, 122, 128, 255)
CROSS = (5, 27, 49, 60)        # 횡단보도 가운데 칸 (지도 칸 번호)
def in_cross(x):
    for c in CROSS:
        if (c - 2) * 16 - 8 <= x < (c + 1) * 16 + 8: return True
    return False
for x in range(ROAD_W * 16):
    rp[x, 0] = SHADOW; rp[x, 1] = (50, 52, 58, 255)
    rp[x, 63] = CURB; rp[x, 62] = (60, 62, 68, 255)
    if in_cross(x): continue
    rp[x, 30] = YELLOW; rp[x, 33] = YELLOW                  # 가운데 노란 두 줄
    if (x // 12) % 2 == 0:                                  # 차선 흰 점선
        rp[x, 15] = WHITE; rp[x, 16] = WHITE
        rp[x, 47] = WHITE; rp[x, 48] = WHITE
for c in CROSS:
    x0 = (c - 2) * 16
    # 차가 다니는 방향과 나란한 굵은 흰 막대를 위에서 아래로 쌓음
    for y0 in range(4, 60, 7):
        for y in range(y0, y0 + 4):
            for x in range(x0 + 2, x0 + 46):
                rp[x, y] = WHITE
        for x in range(x0 + 3, x0 + 46):                    # 막대 아래쪽 옅은 그늘
            rp[x, y0 + 4] = (70, 72, 80, 255)
    for y in range(3, 61):                                  # 정지선 (양쪽)
        for x in (x0 - 7, x0 - 6, x0 - 5, x0 + 52, x0 + 53, x0 + 54):
            if 0 <= x < ROAD_W * 16: rp[x, y] = WHITE
def manhole(cx, cy):
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= 25:
                c = (74, 76, 82, 255) if d > 16 else (90, 92, 98, 255)
                if d <= 16 and (x + y) % 3 == 0: c = (70, 72, 78, 255)
                rp[x, y] = c
for cx, cy in ((12, 8), (36, 40), (44, 24), (56, 56)): manhole(cx * 16 + 8, cy)
road.save('modern_road4.png')
pv = Image.new('RGBA', (66 * 16, 64), (64, 66, 72, 255)); pv.alpha_composite(road.crop((0, 0, 66 * 16, 64)))
pv.crop((0, 0, 520, 64)).resize((1560, 192), Image.NEAREST).save('road4_preview.png')
print('ok')
