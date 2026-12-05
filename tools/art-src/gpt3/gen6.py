# 수정 광맥 타일 (6차): 바탕은 원작 광산 그대로, 수정은 GPT 수정 시트에서 수정 픽셀만 가져와 얹음
import numpy as np, sys
from PIL import Image
from scipy import ndimage
sys.path.insert(0, '/home/claude/work/cv16')
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
CUR = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_crystal_vein.png'
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]
G = [hx(c) for c in ('99ff34', '7bf700', '2ee62e', '00b33b', '02a437')]
R = [hx(c) for c in ('ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00')]
def dk(c, k): return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)
BD = [dk(B[4], .72), dk(B[4], .52)]
CRYS = set(B + G + R + BD)
SHC = {(0x10, 0x0e, 0x0d), (0x12, 0x10, 0x0f), (0x0e, 0x0c, 0x0b), (0x03, 0x03, 0x03)}
CL = (0, 0, 0, 0)
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]
def mix(p, q, a): return (round(p[0] * (1 - a) + q[0] * a), round(p[1] * (1 - a) + q[1] * a), round(p[2] * (1 - a) + q[2] * a), p[3])

ORIG = Image.open(SRC).convert('RGBA')
CURS = Image.open(CUR).convert('RGBA')
sheet = ORIG.copy()
def tile(i, s=None):
    s = s or sheet
    return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def put(i, im): sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))

# ── GPT 시트 자르기 ──
a = np.asarray(Image.open('/home/claude/work/gpt3/sheet.png').convert('RGB')).astype(int)
bg = a[5, 5]
lab, n = ndimage.label(np.abs(a - bg).sum(2) > 18)
bs = []
for sl in ndimage.find_objects(lab):
    h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
    if h > 70 and w > 70: bs.append((sl[0].start, sl[1].start, h, w))
bs.sort(key=lambda b: (round(b[0] / 80), b[1]))
assert len(bs) == 38
def down(b):
    y0, x0, h, w = b
    t = np.zeros((16, 16, 3), int)
    for j in range(16):
        for i in range(16):
            reg = a[y0 + int((j + .25) * h / 16): y0 + int((j + .75) * h / 16) + 1, x0 + int((i + .25) * w / 16): x0 + int((i + .75) * w / 16) + 1]
            t[j, i] = np.median(reg.reshape(-1, 3), axis=0)
    return t
GT = [down(b) for b in bs]

def crystal_overlay(arr):
    """GPT 타일에서 수정 픽셀만: 색이 선명한 파랑·초록·주황. 원작 수정 팔레트로 맞춤"""
    ov = {}
    for y in range(16):
        for x in range(16):
            r, g, b = [int(v) for v in arr[y, x]]
            l = lum((r, g, b))
            if r > 150 and b > 150 and g < 110: continue          # 자주색(투명)
            if b - r > 45 and b > 95:
                P = B; k = 0 if l > 185 else 1 if l > 150 else 2 if l > 112 else 3 if l > 85 else 4
            elif g - r > 35 and g - b > 20 and g > 100:
                P = G; k = 1 if l > 170 else 2 if l > 130 else 3
            elif r - b > 90 and r > 150 and g > 50:
                P = R; k = 1 if l > 170 else 2 if l > 120 else 3
            else: continue
            ov[(x, y)] = P[k]
    # 외톨이 한 칸짜리 점은 지움 (지저분해 보이지 않게)
    out = {}
    for (x, y), c in ov.items():
        nb = sum((x + dx, y + dy) in ov for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
        if nb >= 1 or c in (B[0], B[1]): out[(x, y)] = c
    return out

def compose(base, ov, glow=0.22):
    im = base.copy(); px = im.load()
    for (x, y), c in ov.items():
        if px[x, y][3]: px[x, y] = c
    # 수정 둘레 1칸만 살짝 수정빛 (원작 바닥·바위 결은 그대로)
    if glow:
        near = set()
        for (x, y) in ov:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in ov: near.add(q)
        for q in near:
            p = px[q]
            if p[3] and lum(p) > 8: px[q] = mix(p, B[4], glow)
    return im

OV = [crystal_overlay(t) for t in GT]
def O(n): return OV[n - 1]          # 시트 번호(1~38)로

# 금맥 금빛 → 수정빛 (원작 벽 윗면 반짝임 자리)
def is_gold(p): return p[3] and p[0] > 100 and p[2] < 45 and p[0] - p[2] > 80
def gold_fix(i):
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if is_gold(p):
                l = lum((p[0], p[1] + 60, p[2] + 120))
                px[x, y] = B[0] if l > 175 else B[1] if l > 145 else B[2] if l > 118 else B[3] if l > 95 else B[4]
            elif p[:3] == (255, 255, 255): px[x, y] = B[0]
    put(i, im)
for i in list(range(48, 64)) + list(range(80, 112)) + list(range(144, 208)): gold_fix(i)

# ── 벽면 ──
W = lambda i: tile(i, ORIG)
put_many = lambda idx, im: [put(i, im) for i in idx]
put_many((80, 81, 82, 83, 48), compose(W(80), O(1)))
put_many((96, 97, 98, 99, 52), compose(W(96), O(2)))
put(104, compose(W(80), O(3))); put(105, compose(W(80), O(4))); put(106, compose(W(80), O(5)))
put_many((84, 85, 86, 87, 49), compose(W(80), O(6)))      # 수정맥 벽: 원작 바위에 수정 무리
put_many((100, 101, 102, 103, 53), compose(W(96), O(7)))
put_many((88, 89, 90, 91), compose(W(88), O(8)))
for i in (92, 93, 94, 95, 108, 109, 110, 111, 50, 54): put(i, compose(W(i), O(9)))
# 수정맥 벽 테두리(위에서 본 가장자리)는 지금 그림 유지
for i in list(range(160, 176)) + list(range(196, 200)): put(i, tile(i, CURS))

# ── 바닥 ──
F0 = W(0)
put(0, F0); put(6, W(6))      # 가장 흔한 바닥 둘은 원작 그대로 (반복 무늬 방지)
OV[15] = {k: (B[B.index(v)] if v in B else B[2]) for k, v in OV[15].items()}   # 수정 새싹 2: 초록 대신 파랑
for (i, n) in ((12, 12), (1, 13), (7, 14), (2, 15), (8, 16)):
    put(i, compose(F0, O(n)))
put(4, compose(W(4), O(17))); put(10, compose(W(10), O(18)))
# 수정이 번진 바닥 가장자리: 한쪽짜리 넷(19~22)을 합쳐 15가지
EDGE = {1: O(19), 2: O(20), 4: O(21), 8: O(22)}
FR = [None, 138, 139, 140, 141, 142, 143, 247, 248, 249, 250, 251, 252, 253, 254, 255]
for m in range(1, 16):
    ov = {}
    for bit, e in EDGE.items():
        if m & bit: ov.update(e)
    put(FR[m], compose(F0, ov))
for (i, n) in ((25, 23), (26, 24), (27, 25)): put(i, compose(W(i), O(n), 0.15))

# ── 바닥 시설 (원작 크기 사다리·구멍 그대로) ──
for (i, n) in ((16, 26), (22, 27), (17, 28), (18, 29), (19, 30), (20, 31)):
    put(i, compose(W(i), O(n)))

# ── 사물 ──
def on_floor_obj(raised, over, n, flat=None):
    r = compose(W(raised) if raised not in (122, 123, 125, 126) else F0, O(n))
    put(raised, r)
    if flat is not None: put(flat, r)
    if over is not None: put(over, Image.new('RGBA', (16, 16), CL))
on_floor_obj(122, 234, 32, 66); on_floor_obj(125, 237, 33, 69)
on_floor_obj(123, 235, 34, 67); on_floor_obj(126, 238, 35, 70)
put(128, compose(W(128), O(36))); put(72, compose(W(72), O(36)))
for i in (129, 73, 241): put(i, tile(i, CURS))             # 수정 석상은 지금 그림 (석상 모양 그대로 수정)
put(121, compose(W(121), O(38))); put(65, compose(W(65), O(38)))
# 수정 기둥: 원작 채굴 퀘스트 수정 그대로 (원작 바닥 위)
put(74, W(76)); put(130, W(132)); put(242, W(244)); put(75, W(77)); put(131, W(134)); put(243, W(245))

sheet.save('/home/claude/work/cv16/tiles_crystal_vein16.png')
print('ok')
