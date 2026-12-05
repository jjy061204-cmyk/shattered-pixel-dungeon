# GPT가 다듬어 온 시트(39칸)를 게임 시트에 넣기
import numpy as np
from PIL import Image
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
ORIG = Image.open(SRC).convert('RGBA')
sheet = Image.open('tiles_crystal_vein16_v5.png').convert('RGBA')
T = np.load('/home/claude/work/gptin2/tiles39.npy')
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]
G = [hx(c) for c in ('99ff34', '7bf700', '2ee62e', '00b33b', '02a437')]
R = [hx(c) for c in ('ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00')]
CRYS = set(B + G + R)
SHC = {(0x10, 0x0e, 0x0d), (0x12, 0x10, 0x0f), (0x0e, 0x0c, 0x0b), (0x03, 0x03, 0x03)}
CL = (0, 0, 0, 0)
def tile(i, s=None):
    s = s or sheet
    return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def put(i, im): sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]
def mix(p, q, a): return (round(p[0] * (1 - a) + q[0] * a), round(p[1] * (1 - a) + q[1] * a), round(p[2] * (1 - a) + q[2] * a), p[3])

PALL = np.array(sorted(set(p[:3] for p in sheet.getdata() if p[3]) | set(p[:3] for p in ORIG.getdata() if p[3])))
def snap(arr, clear_mag=False):
    im = Image.new('RGBA', (16, 16)); px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b = [int(v) for v in arr[y, x]]
            if clear_mag and r - g > 50 and b - g > 50: px[x, y] = CL; continue
            d = ((PALL - (r, g, b)) ** 2 * (0.3, 0.59, 0.11)).sum(1)
            c = PALL[int(d.argmin())]; px[x, y] = (int(c[0]), int(c[1]), int(c[2]), 255)
    return im
S = [snap(t, k in (28,)) for k, t in enumerate(T)]
def blueish(p): return p[3] and (p[2] - p[0] > 28 or p[1] - p[0] > 40)

# 벽면
for (k, idx) in ((0, [80, 81, 82, 83, 48]), (1, [96, 97, 98, 99, 52]), (2, [104]), (3, [105]), (4, [106]), (5, [84, 85, 86, 87, 49]),
                 (6, [100, 101, 102, 103, 53]), (7, [88, 89, 90, 91]), (8, [92, 93, 94, 95, 50, 108, 109, 110, 111, 54])):
    for i in idx: put(i, S[k])
# 바닥
BASEF = S[9]
for (k, i) in ((9, 0), (10, 6), (11, 12), (12, 1), (13, 7), (14, 2), (15, 8), (16, 4), (17, 10), (22, 25), (23, 26), (24, 27)):
    put(i, S[k])
# 수정이 번진 바닥 가장자리: 한쪽짜리 4장(위·오른쪽·아래·왼쪽)의 수정 부분을 겹쳐 15가지 조합
EDGE = {1: S[18], 2: S[19], 4: S[20], 8: S[21]}
SLOTS = [None, 138, 139, 140, 141, 142, 143, 247, 248, 249, 250, 251, 252, 253, 254, 255]
for m in range(1, 16):
    im = BASEF.copy(); px = im.load()
    for bit, e in EDGE.items():
        if not m & bit: continue
        ep = e.load()
        for y in range(16):
            for x in range(16):
                if blueish(ep[x, y]) or (lum(ep[x, y]) < lum(BASEF.load()[x, y]) - 25 and bit in (1,)): px[x, y] = ep[x, y]
                elif blueish(ep[x, y]) is False and ep[x, y] != BASEF.load()[x, y]:
                    # 수정 둘레 물든 바닥 (수정 가까이만)
                    near = any(blueish(ep[xx, yy]) for xx in range(max(0, x - 1), min(16, x + 2)) for yy in range(max(0, y - 1), min(16, y + 2)))
                    if near: px[x, y] = ep[x, y]
    put(SLOTS[m], im)
# 바닥 시설
for (k, i) in ((25, 16), (26, 22), (27, 17), (28, 18), (29, 19), (30, 20)): put(i, S[k])
# 사물: GPT는 한 칸짜리로 그려 왔으므로 제 칸 = 그 그림, 윗칸 겹침은 비움
for (k, flat, raised, over) in ((31, 66, 122, 234), (32, 69, 125, 237), (33, 67, 123, 235), (34, 70, 126, 238),
                                (35, 72, 128, 240), (36, 73, 129, 241), (37, 65, 121, 233)):
    put(raised, S[k]); put(flat, S[k]); put(over, Image.new('RGBA', (16, 16), CL))
# 수정 기둥: 원작 퀘스트 수정 그대로, 바닥만 새 바닥으로 + 둘레 수정빛
O0 = tile(0, ORIG).load()
def on_new_floor(i):
    op = tile(i, ORIG).load(); im = BASEF.copy(); px = im.load(); cr = set()
    for y in range(16):
        for x in range(16):
            if op[x, y] != O0[x, y] and op[x, y][3]:
                px[x, y] = op[x, y]; cr.add((x, y))
    for y in range(16):
        for x in range(16):
            if (x, y) in cr: continue
            dmin = min((max(abs(x - a), abs(y - b)) for (a, b) in cr), default=9)
            if dmin <= 2: px[x, y] = mix(px[x, y], B[4], 0.3 if dmin == 1 else 0.12)
    return im
for i in (132, 133, 134, 135, 136, 137, 76, 77, 78, 120, 64): put(i, on_new_floor(i))
put(74, tile(76)); put(130, tile(132)); put(75, tile(77)); put(131, tile(134))
sheet.save('tiles_crystal_vein16.png'); print('ok')
# 수정 새싹은 파랑 위주로 (초록은 다른 곳 포인트로만)
for i in (2, 8):
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p in G: px[x, y] = B[G.index(p)]
            elif p[3] and p[1] - p[0] > 30 and p[1] - p[2] > 20:
                l = lum(p); px[x, y] = B[2] if l > 150 else B[3] if l > 100 else B[4]
    put(i, im)
# 입구·출구: 수정빛 테두리로 눈에 띄게
for i in (16, 17, 22):
    im = tile(i); px = im.load(); ring = set()
    for t in range(16):
        for (x, y) in ((t, 0), (t, 15), (0, t), (15, t)):
            px[x, y] = B[3] if t % 4 else B[2]; ring.add((x, y))
    for (x, y) in ((0, 0), (15, 0), (0, 15), (15, 15)): px[x, y] = B[0]
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)): px[x, y] = B[1]
    for y in range(1, 15):
        for x in range(1, 15):
            if x in (1, 14) or y in (1, 14):
                if px[x, y] not in B: px[x, y] = mix(px[x, y], B[4], 0.38)
    put(i, im)
sheet.save('tiles_crystal_vein16.png'); print('ok2')
