# 수정 광맥 16칸 타일 (3차)
#  원작 광산의 모양은 그대로 두고, 살아 있는 수정이 바위를 파고든 모습:
#   - 수정은 원작 채굴 퀘스트 수정 그림체(왼쪽이 밝고 오른쪽이 어두운 결정, 밑동 그늘)와 색(푸른·초록·붉은)을 그대로
#   - 수정 둘레의 바위·바닥은 수정빛을 받아 푸르스름하게 물듦 (빛 번짐)
#   - 결정은 칸 안에 온전히 들어가거나(잘리지 않게), 이어 붙여도 이음새 없이 이어지게
#   - 뜬금없이 솟은 작은 가시 대신 바위·바닥에 박혀 들거나 바닥에 깔려 번지는 수정
import math, sys
from PIL import Image

SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]
G = [hx(c) for c in ('99ff34', '7bf700', '2ee62e', '00b33b', '02a437')]
R = [hx(c) for c in ('ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00')]
def dk(c, k): return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)
BD = [dk(B[4], .72), dk(B[4], .52), dk(B[4], .36)]
SH = [hx('100e0d'), hx('030303')]
CL = (0, 0, 0, 0)
GLOWC = B[4]

ROCK_TINT = 0.12   # 바위가 수정빛에 물든 정도
FLOOR_TINT = 0.06

sheet = Image.open(SRC).convert('RGBA')
ORIG = sheet.copy()
def tile(i, src=None):
    s = src or sheet
    return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def put(i, im): sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]
def mix(p, q, a): return (round(p[0] * (1 - a) + q[0] * a), round(p[1] * (1 - a) + q[1] * a), round(p[2] * (1 - a) + q[2] * a), p[3])
def darken(p, k): return (int(p[0] * k), int(p[1] * k), int(p[2] * k), p[3])
CRYS = set(B + G + R + BD)

class Cv:
    """타일 한 칸 위에 수정을 그리는 판. 그린 칸을 기억해 두었다가 둘레에 수정빛을 번지게 함"""
    def __init__(self, im):
        self.im = im.copy(); self.px = self.im.load(); self.W, self.H = self.im.size; self.cr = set()
    def get(self, x, y): return self.px[x, y]
    def set(self, x, y, c):
        if 0 <= x < self.W and 0 <= y < self.H:
            self.px[x, y] = c; self.cr.add((x, y))
    def shade(self, x, y, k):
        if 0 <= x < self.W and 0 <= y < self.H and (x, y) not in self.cr and self.px[x, y][3]:
            self.px[x, y] = darken(self.px[x, y], k)
    def glow(self, s1=0.34, s2=0.14, wrap=False):
        d = {}
        for (x, y) in self.cr:
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    X, Y = x + dx, y + dy
                    if wrap: X %= self.W; Y %= self.H
                    if not (0 <= X < self.W and 0 <= Y < self.H) or (X, Y) in self.cr: continue
                    r = max(abs(dx), abs(dy))
                    d[(X, Y)] = min(d.get((X, Y), 9), r)
        for (X, Y), r in d.items():
            p = self.px[X, Y]
            if p[3] and lum(p) > 8:
                self.px[X, Y] = mix(p, GLOWC, s1 if r == 1 else s2)
        return self

# ───────── 원작 수정 그림체 ─────────
# 몸통 한 줄 (왼쪽부터): 원작 5칸 기둥은 0 0 2 2 3 / 0 1 2 2 3 이 번갈아 결을 이룸
BODY = {1: ([1], [2]), 2: ([0, 3], [1, 3]), 3: ([0, 2, 3], [1, 2, 3]), 4: ([0, 1, 2, 3], [0, 0, 2, 3]),
        5: ([0, 0, 2, 2, 3], [0, 1, 2, 2, 3]), 6: ([0, 0, 1, 2, 2, 3], [0, 1, 1, 2, 3, 3]),
        7: ([0, 0, 1, 2, 2, 3, 3], [0, 1, 1, 2, 2, 3, 4])}

def prism(cv, x, base, h, w, P=B, lean=0, ground=True):
    """원작 결정 기둥. 끝은 가운데 한 점에서 몸통 폭까지 벌어짐. lean: 끝이 기우는 칸 수"""
    half = (w - 1) / 2
    tip = max(1, (w + 1) // 2)              # 끝 뿔 높이
    for k in range(h):
        y = base - k
        t = h - 1 - k
        off = round(lean * k / max(1, h - 1))
        if t < tip:
            ch = t * half / max(1, tip - 1) if tip > 1 else half
            lo = math.floor(half - ch + 0.001); hi = math.ceil(half + ch - 0.001)
            for c in range(lo, hi + 1):
                if t == 0: col = 0
                elif c < half: col = 0 if c == lo else 1
                elif c == half: col = 1
                else: col = 3 if c < hi else (4 if w >= 5 else 3)
                cv.set(x + c + off, y, P[col])
            continue
        row = BODY[w][k % 2]
        for c, t2 in enumerate(row):
            if ground and k == 0: t2 = min(4, t2 + 1)
            cv.set(x + c + off, y, P[t2])
    if ground:
        for c in range(w):
            cv.shade(x + c, base + 1, 0.45 if c % 2 else 0.6)

def gem(cv, x0, y0, w, h, P=B, shadow=True):
    """바위·바닥에 박힌 수정 (정면): 모서리를 깎은 덩어리, 왼쪽 위가 밝고 오른쪽 아래가 어두움"""
    for y in range(h):
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)) and w > 2 and h > 2: continue
            d = (x / max(1, w - 1)) * 1.1 + (y / max(1, h - 1)) * 0.9
            col = 0 if d < 0.35 else 1 if d < 0.8 else 2 if d < 1.2 else 3 if d < 1.6 else 4
            cv.set(x0 + x, y0 + y, P[col])
    if w >= 4 and h >= 3: cv.set(x0 + 1, y0 + 1, P[0])
    if shadow:
        for x in range(1, w + 1): cv.shade(x0 + x, y0 + h, 0.55)
        for y in range(1, h): cv.shade(x0 + w, y0 + y, 0.6)

def sliver(cv, pts, P=B):
    """가는 수정 줄기 (바위 결을 따라): 점마다 밝기 번갈아"""
    for n, (x, y, k) in enumerate(pts):
        cv.set(x, y, P[k])

def crack(cv, pts, k=0.45):
    for (x, y) in pts: cv.shade(x, y, k)

def sprout(cv, x, y, P=B, tall=2):
    """아주 작은 결정 싹: 끝 한 점 + 밑동 두 칸(왼쪽 밝고 오른쪽 어둡게)"""
    cv.set(x, y - tall + 1, P[0])
    for t in range(1, tall):
        cv.set(x, y - tall + 1 + t, P[1]); cv.set(x + 1, y - tall + 1 + t, P[3])
    cv.shade(x, y + 1, 0.6); cv.shade(x + 1, y + 1, 0.5)


def crust_blob(cv, ellipses, seeds, P=B):
    """바닥을 덮은 수정 더께 (위에서 봄): 잔 결정면이 맞물린 납작한 덩어리. 면마다 왼쪽 위 밝고 오른쪽 아래 어두움"""
    inside = set()
    for (cx, cy, rx, ry) in ellipses:
        for y in range(16):
            for x in range(16):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0: inside.add((x, y))
    def cell(x, y):
        return min(range(len(seeds)), key=lambda n: (x - seeds[n][0]) ** 2 + (y - seeds[n][1]) ** 2 * 1.3)
    tones = [P[3], P[4], P[2], P[4], P[3]]
    for (x, y) in inside:
        n = cell(x, y)
        c = tones[n % len(tones)]
        if (x - 1, y) not in inside or (x, y - 1) not in inside: c = P[2] if c != P[2] else P[1]
        elif cell(x - 1, y) != n or cell(x, y - 1) != n: c = P[1] if n % 2 else P[2]
        elif cell(x + 1, y) != n or cell(x, y + 1) != n or (x + 1, y) not in inside or (x, y + 1) not in inside: c = BD[0]
        cv.set(x, y, c)
    for (x, y) in inside:
        if (x, y + 1) not in inside: cv.shade(x, y + 1, 0.55)

def druse(cv, ellipses, pts, P=B):
    """정동(晶洞)처럼 잔 결정이 빽빽이 돋은 더께: 바닥엔 어두운 결정층, 그 위로 작은 결정 끝들이 뒤에서 앞으로 겹쳐 섬"""
    inside = set()
    for (cx, cy, rx, ry) in ellipses:
        for y in range(16):
            for x in range(16):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0: inside.add((x, y))
    for (x, y) in inside:
        cv.set(x, y, P[4] if (x + y) % 3 else BD[0])
    for (x, y) in inside:
        if (x, y + 1) not in inside: cv.shade(x, y + 1, 0.55)
    for (x, y, h) in sorted(pts, key=lambda p: p[1]):
        # 작은 결정: 끝(0) / 몸통 왼쪽 밝고(1) 오른쪽 어둡게(3) / 밑동 어둡게
        cv.set(x, y - h + 1, P[0])
        for t in range(1, h):
            yy = y - h + 1 + t
            cv.set(x, yy, P[1] if t < h - 1 else P[2]); cv.set(x + 1, yy, P[3])
            if h >= 3 and t == h - 1: cv.set(x - 1, yy, P[2])

def lying(cv, x0, y0, n, P=B, d=1):
    """바닥에 누운 수정 조각 (비스듬히): 윗면 밝고 옆면 어둡고 아래에 그늘"""
    for i in range(n):
        x = x0 + i; y = y0 - (i * d) // 2 if d else y0
        top = 0 if i == n // 2 else 1
        if i == 0 or i == n - 1:
            cv.set(x, y, P[2])
        else:
            cv.set(x, y, P[top]); cv.set(x, y + 1, P[3])
    for i in range(n):
        x = x0 + i; y = y0 - (i * d) // 2 if d else y0
        cv.shade(x + 1, y + 2 if 0 < i < n - 1 else y + 1, 0.55)

# ═════════════ 0. 바탕: 원작 광산을 수정빛에 살짝 물들임 ═════════════
COOL = (70, 86, 150, 255)
def tint_tile(i, a, test=lambda p: True):
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p[3] and lum(p) > 10 and test(p): px[x, y] = mix(p, COOL, a)
    put(i, im)

def is_gold(p):
    r, g, b, a = p
    return a > 0 and r > 100 and b < 45 and r - b > 80
def gold_to_crystal(p):
    l = lum((p[0], p[1] + 60, p[2] + 120))
    return B[0] if l > 175 else B[1] if l > 145 else B[2] if l > 118 else B[3] if l > 95 else B[4]

WALLS = list(range(48, 64)) + list(range(80, 112)) + list(range(144, 208))
for i in WALLS:
    im = tile(i); px = im.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if is_gold(p): px[x, y] = gold_to_crystal(p)
            elif p[:3] == (255, 255, 255): px[x, y] = B[0]
    put(i, im)
# 바위 벽·테두리만 (책장·문 나무는 제외) 수정빛에 물들임
def rocky(p): return abs(p[0] - p[2]) < 28 and p not in CRYS
for i in list(range(80, 92)) + list(range(96, 108)) + list(range(144, 176)) + list(range(192, 200)) + [48, 49, 52, 53, 24, 25, 27]:
    tint_tile(i, ROCK_TINT, rocky)
FLOORS = [0, 1, 2, 3, 6, 7, 8, 9, 12, 16, 17, 18, 19, 20, 22] + list(range(32, 48)) + [66, 67, 69, 70, 72, 73, 74, 75, 76, 77, 78] + list(range(120, 142))
for i in FLOORS:
    tint_tile(i, FLOOR_TINT, lambda p: p not in CRYS)
BASEF = tile(0)
# ── GPT 타일 불러오기 (칸마다 16x16으로 줄인 것) ──
import numpy as np
GPT = np.load('/home/claude/work/gptin/tiles.npy', allow_pickle=True).item()
_cur = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_crystal_vein.png').convert('RGBA')
PALSET = set(p[:3] for p in _cur.getdata() if p[3]) | set(p[:3] for p in ORIG.getdata() if p[3])
PALL = np.array(sorted(PALSET))
def snap(arr, magenta_clear=False):
    im = Image.new('RGBA', (16, 16)); px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b = [int(v) for v in arr[y, x]]
            if magenta_clear and r - g > 50 and b - g > 50: px[x, y] = CL; continue
            d = ((PALL - (r, g, b)) ** 2 * (0.3, 0.59, 0.11)).sum(1)
            c = PALL[int(d.argmin())]
            px[x, y] = (int(c[0]), int(c[1]), int(c[2]), 255)
    return im
GW = [snap(t) for t in GPT['walls']]
GF = [snap(t) for t in GPT['floors']]
GX = [snap(t, True) for t in GPT['feats']]
FLOORRAMP = [(0x23, 0x21, 0x1f), (0x29, 0x24, 0x23), (0x2c, 0x29, 0x27), (0x30, 0x2c, 0x2a), (0x3a, 0x35, 0x32)]
def snap_floor(arr):
    """바닥: 수정색은 수정 팔레트로, 나머지는 밝기 순위대로 원작 바닥 색으로 (원작 광산 바닥 톤 유지)"""
    im = snap(arr); px = im.load()
    rest = []
    for y in range(16):
        for x in range(16):
            r, g, b = [int(v) for v in arr[y, x]]
            if max(r, g, b) - min(r, g, b) < 26: rest.append((0.3 * r + 0.59 * g + 0.11 * b, x, y))
    rest.sort()
    n = len(rest)
    for k, (l, x, y) in enumerate(rest):
        q = k / max(1, n - 1)
        px[x, y] = FLOORRAMP[0 if q < .15 else 1 if q < .45 else 2 if q < .8 else 3 if q < .97 else 4] + (255,)
    return im
def on_floor(arr, magenta_clear=False):
    """원작 바닥 톤의 회색은 기본 바닥 픽셀로 바꿔 이음새 없이, 나머지(수정·돌·나무)는 팔레트로"""
    im = snap(arr, magenta_clear); px = im.load(); bf = BASEF.load()
    for y in range(16):
        for x in range(16):
            r, g, b = [int(v) for v in arr[y, x]]
            l = 0.3 * r + 0.59 * g + 0.11 * b
            if max(r, g, b) - min(r, g, b) < 24 and 28 <= l <= 82: px[x, y] = bf[x, y]
    return im
for k in (2, 3, 4, 5, 6, 9):
    GF[k] = on_floor(GPT['floors'][k])
GF[0] = BASEF; GF[1] = tile(6)
for k in range(6):
    GX[k] = on_floor(GPT['feats'][k], True)

def mod(i, fn, glow=True, wrap=False, base=None):
    cv = Cv(base if base is not None else tile(i)); fn(cv)
    if glow: cv.glow(wrap=wrap)
    put(i, cv.im); return cv.im

# ═════════════ 1. 벽 ═════════════
# 1-1. 일반 바위 벽: 바위 결을 따라 스민 수정 줄기 (칸 안에서 시작해 칸 안에서 끝남)
def wall_base(cv):
    sliver(cv, [(3, 13, 3), (4, 12, 2), (5, 11, 2), (6, 10, 1), (7, 9, 2), (8, 8, 3)])
    sliver(cv, [(9, 8, 4), (10, 7, 3), (11, 6, 2)])
    gem(cv, 6, 11, 3, 2, B, False)
for i in (80, 81, 82, 83, 48): mod(i, wall_base)

# 1-2. 다른 무늬 벽: 바위가 갈라진 틈에서 수정 무리가 자라 나옴 (칸 안에서 온전히)
def wall_alt(cv):
    crack(cv, [(2, 14), (3, 14), (4, 13), (5, 13), (6, 13), (7, 14), (8, 14), (9, 13), (10, 13), (11, 13), (12, 12), (13, 12)])
    prism(cv, 3, 13, 6, 3, B)
    prism(cv, 6, 13, 9, 3, B)
    prism(cv, 9, 12, 5, 3, B)
    sliver(cv, [(12, 11, 3), (13, 10, 2), (13, 9, 3), (12, 6, 4), (13, 5, 3)])
for i in (96, 97, 98, 99, 52): mod(i, wall_alt)

# 1-3. 수정맥 벽: 바위가 통째로 수정이 됨. 맞붙은 결정 기둥들이 벽면을 채우고, 기둥은 칸 안에서 온전히 끝남
def facet_mass(seeds, tones, edge=B[4], dark=BD[2]):
    """이어 붙여도 이음새 없는 그늘진 수정 덩어리"""
    im = Image.new('RGBA', (16, 16), CL); px = im.load()
    def near(x, y):
        best = None
        for n, (sx, sy) in enumerate(seeds):
            for ox in (-16, 0, 16):
                for oy in (-16, 0, 16):
                    dx, dy = x - sx - ox, y - sy - oy
                    u = dx * 0.8 + dy * 0.6; v = -dx * 0.6 + dy * 0.8
                    d = u * u * 0.5 + v * v * 1.6
                    if best is None or d < best[0]: best = (d, n)
        return best[1]
    cell = [[near(x, y) for x in range(16)] for y in range(16)]
    for y in range(16):
        for x in range(16):
            n = cell[y][x]
            c = tones[n % len(tones)]
            if cell[(y - 1) % 16][x] != n or cell[y][(x - 1) % 16] != n: c = edge
            elif cell[(y + 1) % 16][x] != n or cell[y][(x + 1) % 16] != n: c = dark
            px[x, y] = c
    return im

def vein_face(cv, spec, sparks):
    for (kind, *a) in spec:
        if kind == 'p': prism(cv, *a)
        else: gem(cv, *a)
    for (x, y, c) in sparks: cv.set(x, y, c)
    # 윗단(0~3줄)은 위에서 빛을 받는 수정 윗면: 덩어리 부분만 한 단계 밝힘
    for y in range(4):
        for x in range(16):
            if (x, y) in cv.cr: continue
            p = cv.px[x, y]
            cv.px[x, y] = B[4] if p == BD[0] else BD[0] if p == BD[1] else B[3] if p == B[4] else BD[1]

MASS = facet_mass([(2, 3), (9, 1), (13, 7), (5, 10), (11, 13), (1, 14)], [BD[1], BD[0], BD[1], (36, 45, 92, 255)])
def vein84(cv):
    vein_face(cv, [('p', 1, 15, 9, 3, B, 0, False), ('p', 4, 15, 14, 5, B, 0, False), ('p', 10, 15, 11, 3, G, 0, False),
                   ('p', 12, 15, 7, 3, B, 0, False)], [(6, 6, B[0]), (5, 9, B[0])])
def vein100(cv):
    vein_face(cv, [('p', 1, 15, 12, 5, B, 0, False), ('p', 7, 15, 7, 3, R, 0, False), ('p', 9, 15, 13, 5, B, 0, False),
                   ('p', 13, 15, 6, 3, B, 0, False)], [(2, 7, B[0]), (10, 6, B[0])])
for i in (84, 85, 86, 87): mod(i, vein84, glow=False, base=MASS)
for i in (100, 101, 102, 103): mod(i, vein100, glow=False, base=MASS)
# 위에서 본 수정맥 벽 (평면 보기)
def vflat(cv, spec):
    for (x, y, w, h, P) in spec: gem(cv, x, y, w, h, P, False)
put(49, tile(84)); put(53, tile(100))     # 평면 보기도 같은 수정 벽면

# 1-4. 수정맥 벽 테두리(위에서 본 가장자리)도 수정으로
def rock_to_crystal(p, light=0):
    l = lum(p) + light
    return B[1] if l > 175 else B[2] if l > 145 else B[3] if l > 118 else B[4] if l > 92 else BD[0] if l > 66 else BD[1]
for i in list(range(160, 176)) + list(range(196, 200)):
    base = tile(i - 16 if i < 176 else i - 4, ORIG); px = base.load()
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p[3] and lum(p) > 30: px[x, y] = rock_to_crystal(p, -20)
    # 결정 결 (사선 빛줄) 몇 줄
    for (x, y) in ((13, 3), (12, 4), (2, 9), (3, 8), (13, 10), (5, 9), (6, 8)):
        if px[x, y][3] and px[x, y] in CRYS: px[x, y] = B[1]
    put(i, base)

# 1-5. 일반 벽 테두리: 군데군데 수정으로 굳은 마디
for i in range(145, 160):
    cv = Cv(tile(i))
    if i % 4 == 1:
        for (x, y, k) in ((13, 4, 2), (13, 5, 3), (14, 5, 3), (12, 6, 4)):
            if cv.px[x, y][3] and lum(cv.px[x, y]) > 50: cv.set(x, y, B[k])
    if i % 4 == 3:
        for (x, y, k) in ((2, 9, 2), (2, 10, 3), (1, 10, 4)):
            if cv.px[x, y][3] and lum(cv.px[x, y]) > 50: cv.set(x, y, B[k])
    cv.glow(0.25, 0.1); put(i, cv.im)
for i in range(192, 196):
    cv = Cv(tile(i))
    for (x, y, k) in ((6, 9, 2), (7, 9, 3), (7, 10, 4)):
        if cv.px[x, y][3] and lum(cv.px[x, y]) > 50: cv.set(x, y, B[k])
    cv.glow(0.25, 0.1); put(i, cv.im)

# 1-6. 문 위 벽, 책장: 바위 틈·책 사이로 스민 수정
def over_door(cv):
    sliver(cv, [(2, 13, 3), (3, 12, 2), (4, 11, 3)]); sliver(cv, [(12, 12, 3), (13, 11, 2)])
for i in (88, 89, 90, 91): mod(i, over_door)
def shelf(cv):
    # 아래 칸 오른쪽 책 두 권이 수정으로 굳음 (책 모양 그대로)
    for x in (11, 12, 13):
        for y in range(10, 15):
            p = cv.px[x, y]
            if p[3] and lum(p) > 25 and not (abs(p[0] - p[1]) < 10 and p[0] > 90 and p[2] < 70):
                cv.set(x, y, B[1] if x == 11 else B[2] if x == 12 else B[3])
for i in (92, 93, 94, 95, 108, 109, 110, 111, 50, 54): mod(i, shelf)

# ═════════════ 2. 바닥 ═════════════
# 흔한 다른 바닥: 바닥에 박힌 잔 수정 조각
# 흔한 다른 바닥은 원작 그대로 (수정빛만 살짝)
# 드문 다른 바닥: 바닥을 타고 번진 수정 더께 (납작하게 깔림) + 가운데 낮은 결정
def crust(cv, cells, P=B):
    for (x, y, w, h) in cells: gem(cv, x, y, w, h, P, True)
def floor_rare(cv):
    crack(cv, [(2, 12), (3, 12), (4, 11), (5, 12), (6, 12), (7, 11), (8, 11), (9, 12), (10, 12), (11, 11), (12, 11), (13, 12)])
    prism(cv, 4, 11, 5, 3, B); prism(cv, 7, 11, 8, 3, B); prism(cv, 10, 11, 4, 3, G)
    sprout(cv, 2, 11); sprout(cv, 12, 11)
mod(12, floor_rare)
# 바닥 장식: 원작 자갈 + 떨어져 누운 수정 조각
# 바닥 장식: 바닥을 타고 번진 수정 더께 (수정맥 벽·수정 기둥 둘레에 번져 있음)
def deco1(cv):
    # 바닥 틈에서 돋은 작은 수정 무리 하나 (칸 가운데, 가장자리에 안 닿게)
    crack(cv, [(4, 12), (5, 12), (6, 11), (7, 12), (8, 12), (9, 11), (10, 12), (11, 12)])
    prism(cv, 5, 11, 4, 3, B); prism(cv, 8, 11, 6, 3, B)
def deco7(cv):
    crack(cv, [(4, 11), (5, 12), (6, 12), (7, 11), (8, 12), (9, 12), (10, 11), (11, 12)])
    prism(cv, 6, 11, 5, 3, B); prism(cv, 9, 11, 3, 2, G)
mod(1, deco1, base=BASEF); mod(7, deco7, base=BASEF)
# 수정 가루(풀): 원작 이끼 자리에 잔 수정이 바닥을 덮으며 번짐
FLOORC = set(p[:3] for p in tile(0).getdata())
def moss_px(p): return p[3] and p[:3] not in FLOORC and not (abs(p[0] - p[1]) < 8 and abs(p[1] - p[2]) < 8)
def dust(i, P, extra):
    cv = Cv(tile(i)); px = cv.px
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if moss_px(p):
                l = lum(p)
                cv.set(x, y, P[2] if l > 125 else P[3] if l > 90 else P[4])
    for (x, y, k) in extra: cv.set(x, y, P[k] if k < 5 else B[0])
    cv.glow(0.28, 0.1); put(i, cv.im)
def sprouts(i, pts):
    cv = Cv(BASEF)
    for (x, y, P) in pts: druse(cv, [], [(x, y, 3)], P)
    cv.glow(0.28, 0.1); put(i, cv.im)
sprouts(2, [(5, 7, B), (11, 12, B)])
sprouts(8, [(10, 6, B), (4, 12, B)])

# 결정 바닥 (특수 바닥): 드워프 철판 자리마다 수정판이 굳음. 판 테두리는 빛줄·그늘, 판 속엔 비스듬한 빛 반사와 결
def cplate(variant):
    im = Image.new('RGBA', (16, 16), BD[1]); px = im.load()
    for y in range(16):
        for x in range(16):
            u = (x - y) % 16 if variant == 0 else (x + y) % 16
            c = BD[1]
            if u in (3, 4): c = BD[0]
            if u == 4: c = B[4]
            if u in (10,): c = BD[0]
            if (x + 2 * y) % 13 == 0 and variant == 0: c = BD[2]
            if (2 * x - y) % 11 == 0 and variant == 1: c = BD[2]
            px[x, y] = c
    for i in range(16):
        px[i, 0] = B[4] if i < 15 else BD[0]
        px[0, i] = B[4] if i < 15 else BD[0]
        px[i, 15] = BD[2]; px[15, i] = BD[2]
    px[0, 0] = B[3]
    for (x, y, c) in (((5, 2, B[1]), (4, 3, B[3]), (11, 9, B[2])) if variant == 0 else ((10, 2, B[1]), (11, 3, B[3]), (3, 10, B[2]))):
        px[x, y] = c
    return im
put(4, cplate(0)); put(10, cplate(1))
# 낭떠러지 단면
def cliff(i, fn):
    cv = Cv(tile(i)); fn(cv); cv.glow(0.25, 0.1); put(i, cv.im)
im26 = tile(26); px = im26.load()
for y in range(16):
    for x in range(16):
        p = px[x, y]
        if p[3] and lum(p) > 25: px[x, y] = BD[0] if y <= 1 else BD[1] if y <= 2 else BD[2]
put(26, im26)
cliff(25, lambda cv: sliver(cv, [(4, 4, 3), (5, 3, 2), (11, 5, 3), (12, 4, 4)]))
cliff(27, lambda cv: sliver(cv, [(3, 3, 3), (4, 2, 2), (5, 2, 4), (10, 6, 3), (11, 5, 2)]))

# 사다리·구멍·우물·받침대: 돌 테두리와 판이 군데군데 수정으로 굳음 (솟지 않고 박혀 듦)
def stone_crys(i, region, P=B):
    cv = Cv(tile(i)); px = cv.px
    for (x, y) in region:
        p = px[x, y]
        if p[3] and lum(p) > 70:
            l = lum(p)
            cv.set(x, y, P[1] if l > 170 else P[2] if l > 135 else P[3] if l > 100 else P[4])
    cv.glow(0.28, 0.1); put(i, cv.im)
def box(x0, y0, x1, y1): return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
def corner(c, n):
    """모서리에서 비스듬히 번진 자리 (c: 'bl' 왼쪽 아래, 'tr' 오른쪽 위, 'br', 'tl'), n: 크기"""
    out = []
    for y in range(16):
        for x in range(16):
            d = {'bl': x + (15 - y), 'tr': (15 - x) + y, 'br': (15 - x) + (15 - y), 'tl': x + y}[c]
            if d < n: out.append((x, y))
    return out
for i in (18, 19): stone_crys(i, corner('bl', 8) + corner('tr', 6))
stone_crys(20, corner('br', 9) + corner('tl', 5))



# ═════════════ 3. 덤불·석상·수정 기둥·방책 ═════════════
SHC = {(0x10, 0x0e, 0x0d), (0x12, 0x10, 0x0f), (0x0e, 0x0c, 0x0b), (0x03, 0x03, 0x03)}
def orig_object(raised_i, over_i=244):
    im = Image.new('RGBA', (16, 32), CL)
    im.alpha_composite(tile(over_i, ORIG), (0, 0)); im.alpha_composite(tile(raised_i, ORIG), (0, 16))
    px = im.load()
    for y in range(32):
        for x in range(16):
            p = px[x, y]
            if p[3] and p not in CRYS and p[:3] not in SHC: px[x, y] = CL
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
    obj = o.crop((0, 16, 16, 32)).copy()
    return obj

def glow_under(under, obj_low):
    """물체 둘레 바닥이 수정빛에 물듦"""
    cv = Cv(under)
    opx = obj_low.load()
    for y in range(16):
        for x in range(16):
            if opx[x, y][3]: cv.cr.add((x, y))
    cv.glow(0.3, 0.12)
    return cv.im

def place_object(obj, flat_i, raised_i, over_i, under=None):
    under = under or BASEF
    o = obj.height - 16
    low = obj.crop((0, o, 16, obj.height))
    g = glow_under(under, low)
    r = g.copy(); r.alpha_composite(low); put(raised_i, r)
    oh = Image.new('RGBA', (16, 16), CL)
    if o: oh.alpha_composite(obj.crop((0, 0, 16, o)), (0, 16 - o))
    put(over_i, oh)
    f = g.copy(); f.alpha_composite(low); put(flat_i, f)

place_object(thicket(0), 66, 122, 234)
place_object(thicket(1), 69, 125, 237)
for (fi, ri, oi, v) in ((67, 123, 235, 0), (70, 126, 238, 1)):
    place_object(broken(v), fi, ri, oi)

# 수정 기둥: 원작 채굴 퀘스트 수정 그대로, 밑동 둘레 바닥만 수정빛에 물듦 (게임에선 칸마다 색을 고름)
for (ri, P) in ((132, B), (133, B), (134, G), (135, G), (136, R), (137, R)):
    im = tile(ri); cv = Cv(im); px = cv.px
    for y in range(16):
        for x in range(16):
            if px[x, y] in CRYS or px[x, y][:3] in SHC: cv.cr.add((x, y))
    cv.glow(0.3, 0.12)
    # 원래 그림(수정·그늘)은 그대로 되살림
    o = tile(ri, ORIG).load()
    for (x, y) in cv.cr: cv.px[x, y] = o[x, y]
    put(ri, cv.im)
for fi in (76, 77, 78):
    im = tile(fi); cv = Cv(im); px = cv.px
    o = tile(fi, ORIG).load()
    for y in range(16):
        for x in range(16):
            if o[x, y] in CRYS or o[x, y][:3] in SHC: cv.cr.add((x, y))
    cv.glow(0.3, 0.12)
    for (x, y) in cv.cr: cv.px[x, y] = o[x, y]
    put(fi, cv.im)
put(74, tile(76)); put(130, tile(132)); put(242, tile(244))
put(75, tile(77)); put(131, tile(134)); put(243, tile(245))

# 석상: 발치부터 수정으로 굳어 오름 (석상 모양 그대로, 아래쪽 절반이 수정)
def statue_c(p, y, top):
    l = lum(p)
    return B[0] if l > 175 else B[1] if l > 150 else B[2] if l > 125 else B[3] if l > 100 else B[4] if l > 75 else BD[0]
FL = set(p[:3] for p in tile(0, ORIG).getdata()) | set(p[:3] for p in tile(0).getdata())
for i in (72, 128):
    cv = Cv(tile(i)); px = cv.px
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            # 수정이 차오른 경계: 왼쪽 아래에서 오른쪽 위로 비스듬히
            if p[3] and p[:3] not in FL and lum(p) > 40 and y + (x // 3) >= 10:
                cv.set(x, y, statue_c(p, y, 10))
    cv.glow(0.3, 0.12); put(i, cv.im)
# 수정 석상: 통째로 수정
SPFLOOR = set(c[:3] for c in tile(4, ORIG).getdata())
for i in (129, 73):
    cv = Cv(tile(i, ORIG)); px = cv.px
    for y in range(16):
        for x in range(16):
            p = px[x, y]
            if p[3] and p[:3] not in SPFLOOR and lum(p) > 40: cv.set(x, y, statue_c(p, y, 0))
    put(i, cv.im)
cv = Cv(tile(241, ORIG))
for y in range(16):
    for x in range(16):
        p = cv.px[x, y]
        if p[3] and lum(p) > 40: cv.set(x, y, statue_c(p, y, 0))
put(241, cv.im)
# 석상 윗부분(겹침)은 원작 그대로 돌 (수정은 발치부터 차오름)

# 방책: 나무 판자 사이 틈으로 수정이 스밈
def barricade(cv):
    sliver(cv, [(3, 12, 2), (4, 12, 3), (5, 11, 2)]); sliver(cv, [(10, 7, 3), (11, 7, 2)])
for i in (121, 65): mod(i, barricade)

# ── GPT 타일 덮어쓰기 ──
for (idx, im) in zip([[96, 97, 98, 99, 52], None, [84, 85, 86, 87, 49], [100, 101, 102, 103, 53], None,
                      [92, 93, 94, 95, 50], [108, 109, 110, 111, 54]], GW):
    if idx:
        for i in idx: put(i, im)
for (i, im) in zip([0, 6, 12, 1, 7, 2, 8, 4, 10, 25, 26, 27], GF):
    if i in (4, 10, 25, 26, 27): put(i, im)   # 바닥 장식·풀·드문 바닥은 깔끔한 기존 그림
for (i, im) in zip([16, 22, 17, 18, 19, 20], GX): put(i, im)
# 기본 벽: 원작 바위 그대로(수정빛만 살짝) → 화면이 덜 어지럽게. 수정 줄기는 다른 무늬 벽(절반)에만
ROCKW = tile(80, ORIG); _p = ROCKW.load()
for y in range(16):
    for x in range(16):
        q = _p[x, y]
        if q[3] and lum(q) > 10: _p[x, y] = mix(q, COOL, ROCK_TINT)
for i in (80, 81, 82, 83, 48): put(i, ROCKW)
# 수정맥 벽 옆 이음 벽: 바위가 수정맥 쪽에서부터 먹혀 들어감 (104 왼쪽이 수정맥, 105 오른쪽, 106 양쪽)
import random as _r
def seam(side):
    rnd = _r.Random(7 + side)
    vein = tile(84).load(); cv = Cv(ROCKW); px = cv.px
    # 칸마다 경계 위치: 위(윗단)는 조금, 아래로 갈수록 깊이 먹힘 + 들쭉날쭉
    depth = []
    for y in range(16):
        d = 3 + (y * 4) // 15 + rnd.choice((0, 0, 1, -1))
        depth.append(max(2, d))
    def put_side(fromleft):
        for y in range(16):
            for k in range(depth[y]):
                x = k if fromleft else 15 - k
                cv.set(x, y, vein[x, y])
            # 경계 바로 앞 갈라진 틈
            x = depth[y] if fromleft else 15 - depth[y]
            cv.shade(x, y, 0.62)
        # 경계에서 바위 쪽으로 뻗은 가는 수정 줄기 두 가닥
        for (y0, n) in ((5, 4), (11, 3)):
            for i in range(n):
                x = depth[y0] + 1 + i if fromleft else 14 - depth[y0] - i
                y = y0 - i // 2
                cv.set(x, y, B[2] if i % 2 == 0 else B[3])
    if side in (0, 2): put_side(True)
    if side in (1, 2): put_side(False)
    cv.glow(0.3, 0.12)
    return cv.im
put(104, seam(0)); put(105, seam(1)); put(106, seam(2))
# 일반 벽 테두리의 수정 알갱이는 지움 (원작 테두리 그대로)
for i in range(144, 160):
    put(i, tile(i, ORIG) if True else tile(i))
for i in range(192, 196):
    im = tile(i, ORIG); _q = im.load()
    for y in range(16):
        for x in range(16):
            q = _q[x, y]
            if q[3] and lum(q) > 10 and rocky(q): _q[x, y] = mix(q, COOL, ROCK_TINT)
    put(i, im)
for i in range(144, 160):
    im = tile(i); _q = im.load()
    for y in range(16):
        for x in range(16):
            q = _q[x, y]
            if q[3] and lum(q) > 10 and rocky(q): _q[x, y] = mix(q, COOL, ROCK_TINT)
    put(i, im)

# ════════ 5차: 침식이 이어지게 ════════
VEIN = GW[2].load()                       # GPT 수정맥 벽 = 수정 재질
def rock_tinted(i):
    im = tile(i, ORIG); p = im.load()
    for y in range(16):
        for x in range(16):
            q = p[x, y]
            if q[3] and lum(q) > 10: p[x, y] = mix(q, COOL, ROCK_TINT)
    return im
def climb(rock, heights):
    """벽 밑동에서 수정이 타고 오름: 열마다 높이만큼 수정맥 재질, 꼭대기는 밝은 끝, 그 위 바위는 수정빛"""
    cv = Cv(rock)
    for x in range(16):
        h = heights[x]
        for k in range(h):
            y = 15 - k
            cv.set(x, y, VEIN[x, y])
        if 0 < h < 16:
            top = 16 - h
            cv.set(x, top, B[1] if (x == 0 or heights[x - 1] < h) else B[2])   # 결정 끝 (왼쪽 빛)
            if x < 15 and heights[x + 1] < h: cv.set(x, top, B[2]); cv.set(x, top + 1, B[3]) if h > 1 else None
    cv.glow(0.32, 0.13)
    return cv.im
# 열마다 높이: 가장자리(0,15열)는 2로 맞춰 어느 벽끼리 붙어도 수정 띠가 이어짐
H_BASE = [2, 2, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 2, 2, 2]
H_ALT  = [2, 3, 4, 6, 4, 3, 5, 8, 10, 7, 5, 3, 4, 3, 2, 2]
for i in (80, 81, 82, 83, 48): put(i, climb(rock_tinted(80), H_BASE))
for i in (96, 97, 98, 99, 52): put(i, climb(rock_tinted(96), H_ALT))
# 이음 벽: 수정맥 쪽으로 갈수록 높아져 끝 열은 통째로 수정 (수정맥 벽과 이어짐)
def ramp(side):
    h = []
    for x in range(16):
        tl = [16, 14, 13, 11, 9, 10, 7, 5, 6, 4, 3, 4, 3, 2, 2, 2][x]     # 왼쪽이 수정맥
        tr = tl if False else [2, 2, 3, 4, 3, 4, 6, 5, 7, 10, 9, 11, 13, 13, 15, 16][x]
        h.append(max(tl, tr) if side == 2 else tl if side == 0 else tr)
    return h
put(104, climb(rock_tinted(80), ramp(0))); put(105, climb(rock_tinted(80), ramp(1))); put(106, climb(rock_tinted(80), ramp(2)))

# 바닥 가장자리로 번진 수정 (수정맥·이음 벽·수정 기둥에 닿은 바닥): 위1 오른쪽2 아래4 왼쪽8 → 15칸
FR_D = [2, 3, 3, 2, 2, 3, 4, 3, 2, 2, 3, 3, 2, 2, 3, 2]          # 가장자리 따라 깊이 (16칸 주기라 이어 붙음)
FR_CRUMB = [(1, 1), (4, 2), (7, 1), (9, 3), (12, 1), (14, 2)]  # 띠 바깥으로 흩어진 부스러기 (위치, 띠에서 떨어진 칸)
FR_TIPS = [(3, 3), (8, 4), (12, 3)]
def fringe(mask):
    cv = Cv(BASEF)
    def bed(x, y, edge):
        c = B[4] if (x * 3 + y * 5) % 7 else BD[0]
        if edge: c = B[3] if (x + y) % 3 else B[2]          # 띠 안쪽 끝은 빛을 받아 밝음
        cv.set(x, y, c)
    def tipat(x, y, h):
        cv.set(x, y - h + 1, B[0])
        for t in range(1, h):
            yy = y - h + 1 + t
            cv.set(x, yy, B[1] if t < h - 1 else B[2]); cv.set(x + 1, yy, B[3])
    side = {1: (0, 1), 4: (0, -1), 8: (1, 0), 2: (-1, 0)}
    for t in range(16):
        d = FR_D[t] if mask in (1, 4) or True else 2
        for bit in (1, 2, 4, 8):
            if not mask & bit: continue
            dd = d if bit in (1, 4) else max(1, d - 1)
            for k in range(dd):
                x, y = {1: (t, k), 4: (t, 15 - k), 8: (k, t), 2: (15 - k, t)}[bit]
                bed(x, y, k == dd - 1)
    for (p, off) in FR_CRUMB:
        for bit in (1, 2, 4, 8):
            if not mask & bit: continue
            dd = FR_D[p] if bit in (1, 4) else max(1, FR_D[p] - 1)
            k = dd + off
            x, y = {1: (p, k), 4: (p, 15 - k), 8: (k, p), 2: (15 - k, p)}[bit]
            if 0 <= x < 16 and 0 <= y < 16 and (x, y) not in cv.cr: cv.set(x, y, B[3] if off == 1 else B[4])
    if mask & 4:
        for (p, h) in FR_TIPS: tipat(p, 15 - FR_D[p] + 1, h)
    cv.glow(0.3, 0.12)
    return cv.im
FRINGE_SLOTS = [None, 138, 139, 140, 141, 142, 143, 247, 248, 249, 250, 251, 252, 253, 254, 255]
for m in range(1, 16): put(FRINGE_SLOTS[m], fringe(m))


# 바닥 금 따라 번진 수정 (풀·바닥 장식): 칸 가장자리 같은 자리(위·아래 5열, 좌·우 10행)로 금이 드나들어 이웃 칸끼리 이어짐
def line(p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)]
def cracks(paths, clusters=(), sparks=()):
    cv = Cv(BASEF)
    for path in paths:
        pts = []
        for a, b in zip(path, path[1:]): pts += line(a, b)
        for k, (x, y) in enumerate(pts):
            edge = min(x, y, 15 - x, 15 - y)
            c = BD[0] if edge == 0 else (B[3] if k % 4 == 1 else B[4])
            cv.shade(x + 1, y + 1, 0.7)
            cv.set(x, y, c)
    for (x, y) in sparks: cv.set(x, y, B[1])
    for (x, base, h, w, P) in clusters: prism(cv, x, base, h, w, P)
    cv.glow(0.22, 0.08)
    return cv.im
T, Bo, L, Rr = (5, 0), (5, 15), (0, 10), (15, 10)
put(2, cracks([[T, (6, 4), (5, 8), (7, 12), Bo], [L, (3, 9), (5, 8)], [(7, 12), (11, 11), Rr]], sparks=[(5, 8), (11, 11)]))
put(8, cracks([[T, (4, 5), (2, 8), L], [Bo, (6, 11), (10, 9), Rr], [(4, 5), (8, 6), (10, 9)]], sparks=[(4, 5), (10, 9)]))
put(1, cracks([[T, (5, 5), (7, 9)], [L, (4, 10), (7, 9)], [(7, 9), (10, 10), Rr], [(7, 9), (6, 12), Bo]],
              clusters=[(6, 9, 5, 3, B), (9, 10, 3, 2, B)]))
put(7, cracks([[T, (4, 4), (6, 8)], [L, (3, 9), (6, 8)], [(6, 8), (11, 9), Rr], [(6, 8), (5, 12), Bo]],
              clusters=[(5, 8, 4, 3, B), (8, 9, 3, 2, G)]))

# 입구·출구: 원작처럼 크고 또렷하게 (원작 사다리·구멍 그대로), 둘레를 수정빛 테두리로 밝혀 눈에 띄게
def landmark(i):
    cv = Cv(tile(i, ORIG)); px = cv.px; o0 = tile(0, ORIG).load()
    # 원작 바닥 부분은 새 바닥으로
    op = tile(i, ORIG).load()
    for y in range(16):
        for x in range(16):
            if op[x, y] == o0[x, y]: px[x, y] = BASEF.load()[x, y]
    # 칸 테두리 안쪽 한 줄에 수정 테 (모서리엔 작은 결정)
    for t in range(16):
        for (x, y) in ((t, 0), (t, 15), (0, t), (15, t)):
            cv.set(x, y, B[3] if (t % 4) else B[2])
    for (x, y) in ((0, 0), (15, 0), (0, 15), (15, 15)): cv.set(x, y, B[0])
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)): cv.set(x, y, B[1])
    cv.glow(0.38, 0.16)
    return cv.im
for i in (16, 17, 22): put(i, landmark(i))

# 낭떠러지 벽 단면은 원작처럼 아래로 갈수록 어둠 속으로
im = tile(27); px = im.load()
for y in range(10, 16):
    for x in range(16): px[x, y] = darken(px[x, y], max(0.0, 1 - (y - 9) * 0.17))
put(27, im)
# 원작 바닥 위에 그려진 사물 칸은 바닥을 새 바닥으로 바꾸고 수정빛을 다시 번지게
O0 = tile(0, ORIG).load(); NF = BASEF.load()
for i in [64, 65, 72, 76, 77, 78, 120, 121, 128, 132, 133, 134, 135, 136, 137]:
    cv = Cv(tile(i)); op = tile(i, ORIG).load()
    for y in range(16):
        for x in range(16):
            if op[x, y] == O0[x, y]: cv.px[x, y] = NF[x, y]
            elif cv.px[x, y] in CRYS or cv.px[x, y][:3] in SHC: cv.cr.add((x, y))
    keep = {p: cv.px[p] for p in cv.cr}
    cv.glow(0.3, 0.12)
    put(i, cv.im)
put(74, tile(76)); put(130, tile(132)); put(75, tile(77)); put(131, tile(134))
sheet.save('tiles_crystal_vein16.png')
print('ok')
