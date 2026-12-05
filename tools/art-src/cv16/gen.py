# 수정 광맥 16칸 타일: 원작 광산(수정 채굴 퀘스트 시트)을 바탕으로, 원작 수정 그림체로 침식시킴
from PIL import Image

SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]   # 원작 푸른 수정 (밝음 → 어두움)
SH = [hx('100e0d'), hx('030303')]                                         # 원작 수정 밑 그늘
CL = (0, 0, 0, 0)

sheet = Image.open(SRC).convert('RGBA')
def tile(i, src=None):
    s = src or sheet
    return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def put(i, im): sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
ORIG = sheet.copy()
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]

def to_crystal(p):
    l = lum(p)
    return B[0 if l > 185 else 1 if l > 150 else 2 if l > 110 else 3 if l > 75 else 4]

def is_gold(p):
    r, g, b, a = p
    return a > 0 and r > 100 and b < 45 and r - b > 80

# ───────── 원작 수정 그림체 ─────────
# 몸통 한 줄: 왼쪽 가장자리가 가장 밝고(0) 오른쪽으로 어두워짐(3). 줄마다 0/1이 번갈아 결이 보임.
BODY = {1: ([1], [2]), 2: ([0, 3], [1, 3]), 3: ([0, 2, 3], [1, 2, 3]),
        4: ([0, 1, 2, 3], [0, 0, 2, 3]), 5: ([0, 0, 2, 2, 3], [0, 1, 2, 2, 3])}

def crystal(px, x, base, h, w, shadow=True, W=16, H=16):
    """원작 수정 기둥: 끝은 가운데 한 점(0) → 세 칸(0 0 3) → 몸통. 밑동엔 그늘이 스며듦."""
    def setp(X, Y, c):
        if 0 <= X < W and 0 <= Y < H: px[X, Y] = c
    for k in range(h):
        y = base - k
        top = h - 1 - k
        if top == 0 and w >= 2:
            setp(x + w // 2 - (1 if w % 2 == 0 else 0), y, B[0]); continue
        if top == 1 and w >= 4:
            s = x + (w - 3) // 2
            for c, t in enumerate((0, 0, 3)): setp(s + c, y, B[t])
            continue
        row = BODY[w][k % 2]
        for c, t in enumerate(row): setp(x + c, y, B[t])
    if shadow:
        for c in range(w):                     # 밑동 바로 아래 그늘 (원작처럼 군데군데)
            X = x + c
            if 0 <= X < W and 0 <= base + 1 < H and px[X, base + 1] not in B and (c % 2 == 1 or c == 0):
                px[X, base + 1] = SH[0] if c == 0 else SH[1]

def shard(px, tx, ty, d, n, W=16, H=16):
    """원작 곁가지 결정: 끝(tx,ty)에서 기둥 쪽으로 비스듬히 내려오는 쐐기.
    d=1 오른쪽 곁가지(그늘 쪽: 2·3·4), d=-1 왼쪽 곁가지(빛 쪽: 0·1·2)."""
    pal = ((2, 3), (2, 2, 3), (3, 4)) if d > 0 else ((0, 0), (0, 0, 1), (0, 2))
    for i in range(n):
        y = ty + i
        cols = pal[0] if i == 0 else (pal[2] if i == n - 1 else pal[1])
        x0 = tx - d * i
        if d < 0: x0 -= 0
        for c, t in enumerate(cols):
            X = x0 + c if d > 0 else x0 - (len(cols) - 1) + c
            if 0 <= X < W and 0 <= y < H and px[X, y] not in B[:2]:
                px[X, y] = B[t]

def speck(px, x, y, k=2, W=16, H=16):
    if 0 <= x < W and 0 <= y < H: px[x, y] = B[k]

def draw(px, spec, W=16, H=16):
    for it in spec:
        if it[0] == 'c': crystal(px, *it[1:], W=W, H=H)
        elif it[0] == 's': shard(px, *it[1:], W=W, H=H)
        else: speck(px, *it[1:], W=W, H=H)

# 1) 금맥 → 수정맥 : 벽 장식, 벽 윗면의 금빛 반짝임까지 전부 원작 수정 색으로
def swap_gold(i):
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if is_gold(p): px[x, y] = to_crystal((p[0], p[1] + 60, p[2] + 120, 255))
            elif p[:3] == (255, 255, 255): px[x, y] = B[0]
    put(i, im)
for i in list(range(48, 64)) + list(range(80, 112)) + list(range(144, 208)):
    swap_gold(i)

# 2) 벽 침식
#   기본 벽: 원작 바위 그대로.
#   다른 무늬 벽(절반 확률): 바닥 쪽에서 수정이 타고 올라옴.
def wall_mod(i, spec):
    im = tile(i); px = im.load(); draw(px, spec); put(i, im)
for i in (96, 97, 98, 99, 52):
    wall_mod(i, [('c', 10, 15, 6, 3, False), ('s', 13, 11, 1, 3), ('c', 7, 15, 3, 2, False), ('p', 5, 14, 3)])
#   수정맥 벽: 금덩이 자리가 수정 덩이로 바뀐 것에 더해, 바위를 뚫고 나온 결정 끝
for i in (84, 85, 86, 87, 49):
    wall_mod(i, [('c', 9, 14, 5, 3, False), ('p', 12, 9, 1)])
for i in (100, 101, 102, 103, 53):
    wall_mod(i, [('c', 4, 14, 6, 3, False), ('s', 2, 10, -1, 3), ('p', 8, 12, 2)])

# 3) 바닥 침식
def floor_mod(i, spec, base=None):
    im = tile(i) if base is None else base.copy(); px = im.load(); draw(px, spec); put(i, im)
floor_mod(12, [('c', 7, 12, 6, 3, True), ('s', 6, 10, -1, 2), ('c', 10, 13, 3, 2, True), ('p', 4, 13, 3)])   # 드문 다른 바닥(5%): 막 돋은 수정

def recolor(i, test, fn):
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p[3] and test(p): px[x, y] = fn(p)
    put(i, im)
FLOORC = {(0x2c, 0x29, 0x27), (0x30, 0x2c, 0x2a), (0x29, 0x24, 0x23)}
# 바닥 장식: 원작 자갈 → 깨진 수정 조각
def pebble(p): return abs(p[0] - p[2]) < 25 and lum(p) > 70
# 바닥 장식: 원작 자갈은 그대로 두고, 자갈 틈에서 작은 수정이 돋음
floor_mod(1, [('c', 10, 12, 4, 3, True), ('p', 13, 11, 3), ('p', 4, 4, 2)])
floor_mod(7, [('c', 4, 12, 4, 3, True), ('p', 7, 12, 3), ('p', 12, 5, 2)])
# 이끼(풀): 원작 이끼 무늬 그대로, 색만 수정 가루빛으로
def moss(p): return p[:3] not in FLOORC and not (abs(p[0] - p[1]) < 6 and abs(p[1] - p[2]) < 6)
def moss_c(p):
    l = lum(p)
    return B[3] if l > 120 else B[4] if l > 60 else (40, 50, 92, 255)
for i in (2, 8): recolor(i, moss, moss_c)

# 4) 결정 덤불(긴 풀) / 짓밟힌 덤불: 원작 수정 스프라이트를 그대로 잘라 씀
SHC = {(0x10, 0x0e, 0x0d), (0x12, 0x10, 0x0f), (0x0e, 0x0c, 0x0b), (0x03, 0x03, 0x03)}
def orig_object(raised_i, over_i=244):
    """원작 수정(윗칸 겹침 + 제 칸)을 16x32로 붙이고 바닥 배경을 걷어냄"""
    im = Image.new('RGBA', (16, 32), CL)
    im.alpha_composite(tile(over_i, ORIG), (0, 0)); im.alpha_composite(tile(raised_i, ORIG), (0, 16))
    px = im.load()
    for y in range(32):
        for x in range(16):
            p = px[x, y]
            if p[3] and p not in B and p[:3] not in SHC: px[x, y] = CL
    return im

def shorten(obj, T):
    """가운데 큰 기둥(6~10열)만 T줄 낮추고 끝을 원작 모양(0 / 0 0 3 / 0 0 2 3 3)으로 다시 세움"""
    px = obj.load()
    top = 11 + T
    for y in range(0, top):
        for x in range(5, 12): px[x, y] = CL
    for x, t in ((8, 0),): px[x, top] = B[t]
    for x, t in zip(range(7, 10), (0, 0, 3)): px[x, top + 1] = B[t]
    for x, t in zip(range(6, 11), (0, 0, 2, 3, 3)): px[x, top + 2] = B[t]
    for x in (5, 11):
        for y in range(top, top + 3): px[x, y] = CL
    return obj

def shift(obj, dx, dy):
    out = Image.new('RGBA', obj.size, CL); out.alpha_composite(obj, (0, 0)) if False else out.paste(obj, (dx, dy)); return out

def thicket(v):
    if v == 0: o = shift(shorten(orig_object(132), 3), 0, 4)
    else:      o = shift(shorten(orig_object(133), 4), -1, 4)
    return o.crop((0, 12, 16, 32))      # 16x20 (위 4줄은 윗칸)

def broken(v):
    """짓밟힌 덤불: 원작 수정의 밑동(곁가지와 그늘)만 남은 그루터기"""
    o = orig_object(132 if v == 0 else 133)
    px = o.load()
    for y in range(0, 22):
        for x in range(16): px[x, y] = CL
    # 잘린 단면: 가운데 기둥 윗줄을 밝게
    for x in range(6, 11):
        if px[x, 22] in B: px[x, 22] = B[0] if x < 8 else B[1]
    o = shift(o, 0, 3)
    obj = o.crop((0, 16, 16, 32)).copy(); p2 = obj.load()
    for (x, y, k) in ((2, 4, 2), (12, 2, 3), (14, 8, 1), (5, 1, 3)) if v == 0 else ((3, 2, 3), (11, 5, 2), (1, 9, 1), (13, 1, 2)):
        p2[x, y] = B[k]
    return obj

def place_object(obj, flat_i, raised_i, over_i, under=None):
    under = under or tile(0, ORIG)
    o = obj.height - 16
    low = obj.crop((0, o, 16, obj.height))
    r = under.copy(); r.alpha_composite(low); put(raised_i, r)
    oh = Image.new('RGBA', (16, 16), CL)
    if o: oh.alpha_composite(obj.crop((0, 0, 16, o)), (0, 16 - o))
    put(over_i, oh)
    f = under.copy(); f.alpha_composite(low); put(flat_i, f)

place_object(thicket(0), 66, 122, 234)
place_object(thicket(1), 69, 125, 237)
for (fi, ri, oi, v) in ((67, 123, 235, 0), (70, 126, 238, 1)):
    place_object(broken(v), fi, ri, oi)

# 5) 수정 기둥(바위 무더기 자리): 원작 채굴 퀘스트 수정 그대로
put(74, tile(76)); put(130, tile(132)); put(242, tile(244))
put(75, tile(77)); put(131, tile(133)); put(243, tile(244))

# 6) 석상: 수정이 다리와 옆구리를 타고 오름
for i in (72, 128):
    im = tile(i); px = im.load()
    draw(px, [('c', 1, 14, 8, 3, True), ('s', 1, 8, -1, 2), ('c', 12, 14, 6, 3, True), ('s', 15, 9, 1, 2), ('p', 13, 5, 3)])
    put(i, im)

sheet.save('tiles_crystal_vein16.png')
print('ok')
