# 수정 광맥 16칸 타일 (2차): 원작 광산을 바탕으로, 살아 있는 수정 광맥이 광산 전체를 뒤덮은 모습
#  - 수정 색은 원작 수정 채굴 퀘스트의 푸른·초록·붉은 수정 팔레트를 그대로 씀
#  - 몇몇 타일은 아예 수정: 수정맥 벽(벽면·윗테두리·내부 테두리), 결정 바닥(특수 바닥), 수정 석상
#  - 나머지는 원작 광산 그대로 두고 구석구석 수정이 스며들게 함
from PIL import Image

SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]   # 원작 푸른 수정 (밝음 → 어두움)
G = [hx(c) for c in ('99ff34', '7bf700', '2ee62e', '00b33b', '02a437')]   # 원작 초록 수정
R = [hx(c) for c in ('ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00')]   # 원작 붉은 수정
def dk(c, k): return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)
BD = [dk(B[4], .72), dk(B[4], .52), dk(B[4], .36)]                         # 원작 가장 어두운 푸른색을 더 눌러 쓴 그늘
GD = [dk(G[4], .62), dk(G[4], .42)]
RD = [dk(R[4], .70), dk(R[4], .48)]
SH = [hx('100e0d'), hx('030303')]                                         # 원작 수정 밑 그늘
CL = (0, 0, 0, 0)
ALLC = set(B + G + R + BD + GD + RD)

sheet = Image.open(SRC).convert('RGBA')
ORIG = sheet.copy()
def tile(i, src=None):
    s = src or sheet
    return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def put(i, im): sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]

# ───────── 원작 수정 그림체 ─────────
BODY = {1: ([1], [2]), 2: ([0, 3], [1, 3]), 3: ([0, 2, 3], [1, 2, 3]),
        4: ([0, 1, 2, 3], [0, 0, 2, 3]), 5: ([0, 0, 2, 2, 3], [0, 1, 2, 2, 3])}

def setp(px, X, Y, c, W=16, H=16):
    if 0 <= X < W and 0 <= Y < H: px[X, Y] = c

def crystal(px, x, base, h, w, P=B, shadow=True, W=16, H=16, shift=0):
    """원작 수정 기둥: 끝 한 점(0) → 세 칸(0 0 3) → 몸통(왼쪽 밝고 오른쪽 어두움, 줄마다 결)."""
    for k in range(h):
        y = base - k
        top = h - 1 - k
        if top == 0 and w >= 2:
            setp(px, x + w // 2 - (1 if w % 2 == 0 else 0), y, P[0], W, H); continue
        if top == 1 and w >= 4:
            s = x + (w - 3) // 2
            for c, t in enumerate((0, 0, 3)): setp(px, s + c, y, P[t], W, H)
            continue
        for c, t in enumerate(BODY[w][k % 2]): setp(px, x + c, y, P[min(4, t + shift)], W, H)
    if shadow:
        for c in range(w):
            X = x + c
            if 0 <= X < W and 0 <= base + 1 < H and px[X, base + 1] not in ALLC and (c % 2 == 1 or c == 0):
                px[X, base + 1] = SH[0] if c == 0 else SH[1]

def shard(px, tx, ty, d, n, P=B, W=16, H=16):
    """원작 곁가지 결정: 끝에서 기둥 쪽으로 비스듬히 내려오는 쐐기 (d=1 오른쪽 그늘 쪽, d=-1 왼쪽 빛 쪽)"""
    pal = ((2, 3), (2, 2, 3), (3, 4)) if d > 0 else ((0, 0), (0, 0, 1), (0, 2))
    for i in range(n):
        y = ty + i
        cols = pal[0] if i == 0 else (pal[2] if i == n - 1 else pal[1])
        x0 = tx - d * i
        for c, t in enumerate(cols):
            X = x0 + c if d > 0 else x0 - (len(cols) - 1) + c
            if 0 <= X < W and 0 <= y < H and px[X, y] not in P[:2]:
                px[X, y] = P[t]

def draw(px, spec, W=16, H=16):
    for it in spec:
        k = it[0]
        if k == 'c':   # ('c', x, base, h, w, [P], [shadow])
            P = it[5] if len(it) > 5 else B
            sh = it[6] if len(it) > 6 else True
            crystal(px, it[1], it[2], it[3], it[4], P, sh, W, H)
        elif k == 's':  # ('s', tx, ty, d, n, [P])
            shard(px, it[1], it[2], it[3], it[4], it[5] if len(it) > 5 else B, W, H)
        else:          # ('p', x, y, k, [P])
            P = it[4] if len(it) > 4 else B
            setp(px, it[1], it[2], P[it[3]], W, H)

def mod(i, spec, src=None):
    im = tile(i, src); px = im.load(); draw(px, spec); put(i, im)

def recolor(i, test, fn, src=None):
    im = tile(i, src); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p[3] and test(p, x, y): px[x, y] = fn(p, x, y)
    put(i, im)

def is_gold(p):
    r, g, b, a = p
    return a > 0 and r > 100 and b < 45 and r - b > 80

def rock_to_crystal(p, light=0):
    """원작 바위 테두리 명암을 수정 명암으로 (밝은 바위 → 밝은 수정)"""
    l = lum(p) + light
    return B[0] if l > 175 else B[1] if l > 145 else B[2] if l > 118 else B[3] if l > 95 else B[4] if l > 70 else BD[0]

# ═════════════ 1. 벽 ═════════════
# 1-1. 수정맥 벽: 벽면이 통째로 수정. 원작 결정처럼 세로로 선 결정 기둥이 맞붙은 덩어리, 윗단은 그늘진 수정 위로 결정 끝이 솟음
def facet_bg(seed_pts, tones, top_band=True, ang=None):
    """주기적(이어 붙여도 이음새 없는) 결정면 배경: 씨앗 점마다 한 면. ang을 주면 면이 비스듬히 길쭉해짐(결정 결)"""
    import math
    im = Image.new('RGBA', (16, 16), CL); px = im.load()
    ca, sa = (math.cos(ang), math.sin(ang)) if ang is not None else (1, 0)
    def near(x, y):
        best = None
        for n, (sx, sy) in enumerate(seed_pts):
            for ox in (-16, 0, 16):
                for oy in (-16, 0, 16):
                    dx, dy = x - sx - ox, y - sy - oy
                    if ang is None: d = dx * dx + dy * dy * 1.4
                    else:
                        u = dx * ca + dy * sa; v = -dx * sa + dy * ca
                        d = u * u * 0.35 + v * v * 2.2
                    if best is None or d < best[0]: best = (d, n)
        return best[1]
    cell = [[near(x, y) for x in range(16)] for y in range(16)]
    for y in range(16):
        for x in range(16):
            n = cell[y][x]
            c = tones[n % len(tones)]
            if ang is None:
                if cell[(y + 1) % 16][x] != n or cell[y][(x + 1) % 16] != n: c = tones[-1] if len(tones) > 3 else BD[2]
                elif cell[(y - 1) % 16][x] != n or cell[y][(x - 1) % 16] != n: c = B[4]
            else:
                # 결정면 경계: 한쪽만 가는 빛줄, 반대쪽은 그대로 (깎인 돌처럼 보이지 않게)
                if cell[(y - 1) % 16][x] != n or cell[y][(x - 1) % 16] != n: c = BD[0] if (x + y) % 3 else B[4]
            px[x, y] = c
    return im

def vein_face(spec, seeds, sparks):
    """수정맥 벽면: 그늘진 수정 덩어리(결정면) 위로 원작 그림체 결정이 솟은 모습. 0~3줄 윗단은 위에서 빛을 받아 밝음"""
    im = facet_bg(seeds, [BD[1], BD[0], BD[1], BD[2]]); px = im.load()
    for y in range(4):
        for x in range(16):
            q = px[x, y]
            px[x, y] = B[3] if q == B[4] else B[4] if q == BD[0] else BD[0] if q == BD[1] else BD[1]
    draw(px, spec)
    for (x, y, k) in sparks: px[x, y] = B[k]
    # 바닥 쪽 밑동은 원작 수정처럼 어둡게
    for x in range(16):
        q = px[x, 15]
        for P in (B, G, R):
            if q in P[:4]: px[x, 15] = P[min(4, P.index(q) + 2)]
    return im

FACE = vein_face([('c', 5, 15, 14, 5), ('s', 3, 5, -1, 4), ('s', 11, 6, 1, 3), ('c', 11, 15, 9, 3, G), ('c', 0, 15, 7, 3),
                  ('c', 13, 15, 5, 3), ('c', 8, 15, 4, 3)],
                 [(2, 2), (9, 5), (14, 11), (4, 12), (12, 1)], [(1, 9, 1), (15, 4, 2)])
FACE_ALT = vein_face([('c', 1, 15, 12, 5), ('s', 7, 7, 1, 3), ('c', 9, 15, 15, 4), ('s', 8, 4, -1, 3), ('c', 6, 15, 6, 3, R),
                      ('c', 13, 15, 8, 3), ('c', 4, 15, 4, 3)],
                     [(3, 4), (11, 2), (7, 10), (14, 13), (1, 14)], [(14, 3, 1), (4, 1, 2)])
for i in (84, 85, 86, 87): put(i, FACE)
for i in (100, 101, 102, 103): put(i, FACE_ALT)

def vein_flat(spec):
    im = facet_bg([(3, 3), (11, 6), (6, 12), (14, 14)], [BD[1], BD[0], BD[1], BD[2]]); px = im.load()
    draw(px, spec)
    return im
put(49, vein_flat([('c', 0, 7, 7, 4), ('c', 6, 15, 12, 5), ('c', 11, 9, 8, 3, G), ('c', 12, 15, 5, 4), ('c', 1, 15, 6, 4),
                   ('s', 5, 5, -1, 3)]))
put(53, vein_flat([('c', 1, 15, 11, 5), ('c', 7, 8, 7, 3, R), ('c', 10, 15, 10, 4), ('c', 12, 6, 5, 3), ('s', 15, 9, 1, 3)]))

# 1-2. 수정맥 벽의 윗테두리(내부 테두리·위 칸에 걸치는 테두리): 바위 테두리가 수정으로
def all_px(im):
    return [(x, y) for y in range(16) for x in range(16)]
for i in range(160, 176):
    base = tile(i - 16, ORIG)        # 같은 모양의 일반 바위 테두리를 그대로 수정 명암으로
    px = base.load()
    for (x, y) in all_px(base):
        p = px[x, y]
        if p[3] and lum(p) > 30: px[x, y] = rock_to_crystal(p, -50)
    for (x, y) in ((13, 2), (2, 6), (13, 9), (2, 1)):
        if px[x, y][3] and px[x, y] in B: px[x, y] = B[0]
    put(i, base)
for i in range(196, 200):
    base = tile(i - 4, ORIG); px = base.load()
    for (x, y) in all_px(base):
        p = px[x, y]
        if p[3] and lum(p) > 30: px[x, y] = rock_to_crystal(p, -50)
    # 수정맥 벽 위로 결정 끝이 삐죽 솟음
    draw(px, [('c', 2, 8, 4, 3, B, False), ('c', 9, 8, 3, 2, B, False), ('c', 12, 8, 2, 2, G, False)])
    put(i, base)

# 1-3. 일반 바위 벽: 원작 그대로, 금빛은 전부 수정빛으로 (벽 윗테두리 반짝임 포함)
def swap_gold(i):
    recolor(i, lambda p, x, y: is_gold(p) or p[:3] == (255, 255, 255),
            lambda p, x, y: B[0] if p[:3] == (255, 255, 255) else rock_to_crystal((p[0], p[1] + 60, p[2] + 120, 255)))
for i in list(range(48, 64)) + list(range(80, 112)) + list(range(144, 208)):
    if i in (49, 53) or 84 <= i <= 87 or 100 <= i <= 103 or 160 <= i <= 175 or 196 <= i <= 199: continue
    swap_gold(i)

# 바위 결 틈으로 스민 가는 수정 (기본 벽), 벽 밑동에서 타고 오르는 수정 (다른 무늬 벽)
for i in (80, 81, 82, 83, 48):
    mod(i, [('p', 10, 8, 3), ('p', 11, 7, 2), ('p', 11, 8, 4)])
for i in (96, 97, 98, 99, 52):
    mod(i, [('c', 10, 15, 6, 3, B, False), ('s', 13, 11, 1, 3), ('c', 7, 15, 3, 2, B, False), ('p', 3, 8, 3), ('p', 4, 7, 2)])
# 문 위 벽: 문틀 옆에 작은 수정
for i in (88, 89, 90, 91):
    mod(i, [('c', 0, 15, 4, 2, B, False), ('p', 14, 13, 3)])

# 일반 벽 테두리(내부·위 칸 걸침)에도 군데군데 수정 알갱이
for i in range(145, 160, 3):
    im = tile(i); px = im.load()
    for (x, y, k) in ((13, 5, 2), (13, 6, 3), (2, 8, 3)):
        if px[x, y][3] and lum(px[x, y]) > 60 and px[x, y] not in ALLC: px[x, y] = B[k]
    put(i, im)
for i in range(192, 196):
    im = tile(i); px = im.load()
    for (x, y, k) in ((5, 9, 2), (6, 9, 3)):
        if px[x, y][3] and lum(px[x, y]) > 60 and px[x, y] not in ALLC: px[x, y] = B[k]
    put(i, im)

# 책장: 아래 칸 책 사이로 수정이 자람
for i in (92, 93, 94, 95, 108, 109, 110, 111, 50, 54):
    mod(i, [('c', 11, 14, 4, 3, B, False), ('p', 14, 13, 2)])

# ═════════════ 2. 바닥 ═════════════
FLOORC = {(0x2c, 0x29, 0x27), (0x30, 0x2c, 0x2a), (0x29, 0x24, 0x23)}
mod(12, [('c', 7, 12, 6, 3), ('s', 6, 10, -1, 2), ('c', 10, 13, 3, 2), ('c', 3, 13, 3, 2, G), ('p', 13, 12, 3)])  # 드문 바닥: 막 돋은 수정
# 자갈 틈에서 돋은 수정 (푸른 / 초록)
mod(1, [('c', 10, 12, 4, 3), ('p', 13, 11, 3), ('p', 4, 4, 2)])
mod(7, [('c', 4, 12, 4, 3, G), ('p', 7, 12, 3, G), ('p', 12, 5, 2)])
# 풀 → 수정 가루 (원작 이끼 무늬 그대로)
def moss(p, x, y): return p[:3] not in FLOORC and not (abs(p[0] - p[1]) < 6 and abs(p[1] - p[2]) < 6)
def moss_c(P, dark):
    def f(p, x, y):
        l = lum(p)
        return P[3] if l > 120 else P[4] if l > 60 else dark
    return f
recolor(2, moss, moss_c(B, BD[0]))
recolor(8, moss, moss_c(B, BD[0]))
mod(8, [('p', 3, 12, 3, G), ('p', 12, 3, 4, G)])

# 결정 바닥 (특수 바닥): 드워프가 깐 철판 위를 수정이 통째로 덮음. 철판 이음새 따라 결정 판이 갈리고, 리벳 자리엔 결정 알갱이
def crystal_floor(alt):
    """결정 바닥: 바닥을 통째로 덮은 수정. 비스듬히 맞물린 결정면, 이음새 없이 이어지고 밝기는 바닥답게 낮춤"""
    seeds = [(3, 2), (12, 5), (6, 10), (14, 13)] if not alt else [(5, 4), (13, 1), (2, 12), (10, 10)]
    tones = [BD[1], (36, 45, 92, 255), BD[2], (33, 41, 84, 255)]
    im = facet_bg(seeds, tones, ang=-0.6); px = im.load()
    if alt: draw(px, [('p', 9, 9, 1, G), ('p', 10, 9, 3, G), ('p', 9, 10, 3, G), ('p', 10, 10, 4, G), ('p', 3, 3, 2)])
    else:   draw(px, [('p', 11, 2, 2), ('p', 12, 2, 4), ('p', 4, 12, 1), ('p', 5, 12, 3), ('p', 4, 13, 3), ('p', 5, 13, 4)])
    return im
put(4, crystal_floor(False)); put(10, crystal_floor(True))
# 낭떠러지 단면 (결정 바닥 / 일반 바닥 / 벽)
recolor(26, lambda p, x, y: lum(p) > 25, lambda p, x, y: BD[0] if y <= 1 else BD[1] if y <= 2 else BD[2])
mod(25, [('p', 5, 4, 3), ('p', 12, 4, 4)])
mod(27, [('p', 3, 3, 2), ('p', 4, 2, 3), ('p', 5, 2, 4), ('p', 11, 7, 3), ('p', 12, 6, 2)])

# 사다리·구멍·우물·받침대 언저리에 돋은 수정
for i in (16, 22):
    mod(i, [('c', 0, 15, 4, 3), ('p', 14, 3, 3), ('p', 15, 14, 2)])
mod(17, [('c', 0, 3, 3, 2, B, False), ('c', 13, 3, 4, 3, B, False), ('p', 2, 13, 3)])
for i in (18, 19):
    mod(i, [('c', 0, 14, 5, 2, B, False), ('c', 13, 15, 4, 3, B, False), ('p', 15, 9, 3)])
mod(20, [('c', 12, 15, 6, 3), ('s', 15, 11, 1, 2), ('p', 2, 14, 3)])

# ═════════════ 3. 덤불·석상·수정 기둥·방책 ═════════════
SHC = {(0x10, 0x0e, 0x0d), (0x12, 0x10, 0x0f), (0x0e, 0x0c, 0x0b), (0x03, 0x03, 0x03)}
def orig_object(raised_i, over_i=244):
    im = Image.new('RGBA', (16, 32), CL)
    im.alpha_composite(tile(over_i, ORIG), (0, 0)); im.alpha_composite(tile(raised_i, ORIG), (0, 16))
    px = im.load()
    for y in range(32):
        for x in range(16):
            p = px[x, y]
            if p[3] and p not in B and p[:3] not in SHC: px[x, y] = CL
    return im

def shorten(obj, T):
    px = obj.load()
    top = 11 + T
    for y in range(0, top):
        for x in range(5, 12): px[x, y] = CL
    px[8, top] = B[0]
    for x, t in zip(range(7, 10), (0, 0, 3)): px[x, top + 1] = B[t]
    for x, t in zip(range(6, 11), (0, 0, 2, 3, 3)): px[x, top + 2] = B[t]
    for x in (5, 11):
        for y in range(top, top + 3): px[x, y] = CL
    return obj

def shift(obj, dx, dy):
    out = Image.new('RGBA', obj.size, CL); out.paste(obj, (dx, dy)); return out

def thicket(v):
    o = shift(shorten(orig_object(132), 3), 0, 4) if v == 0 else shift(shorten(orig_object(133), 4), -1, 4)
    return o.crop((0, 12, 16, 32))

def broken(v):
    o = orig_object(132 if v == 0 else 133)
    px = o.load()
    for y in range(0, 22):
        for x in range(16): px[x, y] = CL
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

# 수정 기둥: 원작 채굴 퀘스트 수정 그대로 (게임에선 칸마다 푸른·초록·붉은 수정 중 하나로 고름)
put(74, tile(76)); put(130, tile(132)); put(242, tile(244))
put(75, tile(77)); put(131, tile(134)); put(243, tile(245))

# 석상: 발치에서 수정이 다리와 옆구리를 타고 오름
for i in (72, 128):
    mod(i, [('c', 1, 14, 8, 3), ('s', 1, 8, -1, 2), ('c', 12, 14, 6, 3), ('s', 15, 9, 1, 2), ('p', 13, 5, 3)])
# 수정 석상: 석상이 통째로 수정이 됨 (받침대 아래 바닥은 그대로)
SPFLOOR = set(c[:3] for c in tile(4, ORIG).getdata())
def statue_px(p, x, y): return p[:3] not in SPFLOOR and lum(p) > 40
def statue_c(p, x, y):
    l = lum(p)
    return B[0] if l > 175 else B[1] if l > 150 else B[2] if l > 125 else B[3] if l > 100 else B[4] if l > 75 else BD[0]
recolor(129, statue_px, statue_c)
recolor(73, statue_px, statue_c)
recolor(241, lambda p, x, y: lum(p) > 40, statue_c)

# 방책: 나무 방책 밑동에 수정
for i in (121, 65):
    mod(i, [('c', 0, 15, 4, 3, B, False), ('c', 13, 15, 3, 2, B, False)])

sheet.save('tiles_crystal_vein16.png')
print('ok')
