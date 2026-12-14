# 현대 도시 나무 여러 종류 (배경 없이, city.py 가 큰 그림 위에 배치)
# 은행나무·벚나무·단풍나무·느티나무(가로수), 소나무·자작나무·버드나무·메타세쿼이아(공원), 둥근 향나무(광장 화분)
import sys, random, math
sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image
from px import M, render, mix
from props2 import G, mats

def _specks(g, rnd, n, src, chars):
    for i in range(n):
        x, y = rnd.randrange(g.w), rnd.randrange(g.h)
        if g.get(x, y) == src: g.put(x, y, rnd.choice(chars))

def _blob_canopy(g, rnd, cx, cy, rx, ry, blobs, br=(3.5, 6), bry=(3, 5), spread=(1.6, 1.4), ch='L'):
    g.ell(cx, cy, rx, ry, ch)
    for i in range(blobs):
        a = rnd.random() * 6.28; r = rnd.uniform(0.25, 0.55)
        bx = cx + math.cos(a) * (rx - 2.5) * r * spread[0]
        by = cy + math.sin(a) * (ry - 2.5) * r * spread[1]
        g.ell(bx, by, rnd.uniform(*br), rnd.uniform(*bry), ch)

def _trunk(g, x0, x1, y0, y1, ch='B', roots=True):
    g.rect(x0, y0, x1, y1, ch)
    if roots:
        g.put(x0 - 1, y1, ch); g.put(x1 + 1, y1, ch); g.put(x0 - 1, y1 - 1, ch)

def _layers(w, h, trunk_art, trunk_mats, can_img, can_xy=(0, 0)):
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    img.alpha_composite(render(trunk_art, trunk_mats))
    img.alpha_composite(can_img, can_xy)
    return img


def clump_canopy(w, h, clumps, mat_list, seed, specks=('l', 'h'), nspeck=None, extra=None):
    """잎 덩어리를 하나씩 따로 둥글게 칠해 겹침 (뒤에서 앞 순서). mat_list: 덩어리마다 돌아가며 쓸 기준색"""
    rnd = random.Random(seed)
    chars = 'LMNOPQ'
    g = G(w, h)
    for i, (cx, cy, rx, ry) in enumerate(clumps):
        g.ell(cx, cy, rx, ry, chars[i % len(chars)])
    m = {}
    for i, ch in enumerate(chars):
        m[ch] = M(mat_list[i % len(mat_list)], 'sphere', gloss=True, light=(0.3, 0.22))
    # 잎 결: 덩어리 안쪽에 어두운·밝은 점
    n = nspeck if nspeck is not None else w * h // 9
    for i in range(n):
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = g.get(x, y)
        if c in chars:
            k = chars.index(c)
            g.put(x, y, ('d' if (x + y) % 3 else 'u') + str(k))
    art_rows = []
    sub = {}
    for k, ch in enumerate(chars):
        sub['d' + str(k)] = chr(ord('a') + k); sub['u' + str(k)] = chr(ord('r') + k)
    grid = [[sub.get(c, c) if isinstance(c, str) and len(c) == 2 else c for c in row] for row in g.g]
    g.g = grid
    for k, ch in enumerate(chars):
        m[chr(ord('a') + k)] = (ch, 2); m[chr(ord('r') + k)] = (ch, 5)
    if extra: extra(g, rnd, m)
    g.outline()
    return render(g.art(), m)

def envelope_clumps(rnd, n, fn, size=(3.5, 5.5), squash=0.8):
    """fn(x, y) 안쪽인 곳에 덩어리 n 개 (위쪽 것부터 그려 아래쪽 덩어리가 앞에 옴)"""
    out = []
    tries = 0
    while len(out) < n and tries < 5000:
        tries += 1
        x, y = rnd.uniform(0, 1), rnd.uniform(0, 1)
        if fn(x, y):
            r = rnd.uniform(*size)
            out.append((x, y, r, r * squash))
    out.sort(key=lambda c: c[1])
    return out

BARK = M((120, 84, 56), 'cyl', gloss=True)

# ---------------- 가로수 (34x52, 줄기 아래가 칸 바닥) ----------------
def _scaled(cl, w, h, pad=4):
    return [(pad + x * (w - 2 * pad), pad + y * (h - 2 * pad), r, ry) for (x, y, r, ry) in cl]

def ginkgo(seed, autumn=False):
    """은행나무: 위로 길쭉한 달걀꼴. 가을이면 노랑"""
    rnd = random.Random(seed)
    cols = [(236, 192, 48), (246, 214, 74)] if autumn else [(120, 170, 66), (138, 184, 76)]
    def env(x, y):
        half = 0.12 + 0.38 * math.sin(min(1, y * 1.1) * math.pi * 0.6)
        return abs(x - 0.5) < half
    cl = _scaled([(0.5, 0.55, 8, 11)] + envelope_clumps(rnd, 30, env, size=(3.6, 5.2), squash=0.85), 30, 38, 4)
    can = clump_canopy(30, 38, cl, cols, seed)
    g = G(34, 52)
    _trunk(g, 16, 18, 30, 47)
    g.put(14, 28, 'B'); g.put(15, 29, 'B'); g.put(20, 28, 'B'); g.put(19, 29, 'B')
    return _layers(34, 52, g.art(), mats(B=BARK), can, (2, 0))

def cherry(seed):
    """벚나무: 넓게 퍼진 분홍 꽃구름, 흰 꽃점, 두 갈래 짙은 줄기"""
    rnd = random.Random(seed)
    def env(x, y): return ((x - 0.5) / 0.5) ** 2 + ((y - 0.5) / 0.48) ** 2 < 1
    cl = _scaled([(0.5, 0.5, 10, 6)] + envelope_clumps(rnd, 24, env, size=(3.6, 5.4), squash=0.75), 34, 28, 5)
    def flowers(g, r, m):
        for i in range(70):
            x, y = r.randrange(g.w), r.randrange(g.h)
            if g.get(x, y) in 'LMNOPQ': g.put(x, y, 'w')
        m['w'] = M((255, 238, 242), 'even', edge=False)
    can = clump_canopy(34, 28, cl, [(236, 150, 182), (246, 174, 200)], seed, extra=flowers)
    g = G(34, 52)
    _trunk(g, 16, 18, 34, 47)
    for i in range(7):
        g.put(15 - i, 33 - i, 'B'); g.put(14 - i, 33 - i, 'B')
        g.put(19 + i, 33 - i, 'B'); g.put(20 + i, 33 - i, 'B')
    img = _layers(34, 52, g.art(), mats(B=M((96, 62, 58), 'cyl', gloss=True)), can, (0, 6))
    px = img.load()
    for i in range(8):
        x, y = rnd.randrange(4, 30), rnd.randrange(47, 52)
        if px[x, y][3] == 0: px[x, y] = (250, 196, 214, 255)
    return img

def maple(seed):
    """단풍나무: 붉은·주황·노랑 덩어리가 섞인 둥근 나무"""
    rnd = random.Random(seed)
    def env(x, y): return ((x - 0.5) / 0.5) ** 2 + ((y - 0.52) / 0.5) ** 2 < 1
    cl = _scaled([(0.5, 0.5, 9, 8)] + envelope_clumps(rnd, 22, env, size=(3.8, 5.6), squash=0.85), 32, 30, 4)
    can = clump_canopy(32, 30, cl, [(210, 60, 42), (232, 110, 44), (200, 48, 52), (236, 156, 56)], seed)
    g = G(34, 52)
    _trunk(g, 16, 17, 30, 47)
    g.put(14, 30, 'B'); g.put(15, 31, 'B'); g.put(20, 29, 'B'); g.put(19, 30, 'B')
    img = _layers(34, 52, g.art(), mats(B=M((104, 70, 52), 'cyl', gloss=True)), can, (1, 3))
    px = img.load()
    for i in range(6):
        x, y = rnd.randrange(4, 30), rnd.randrange(48, 52)
        if px[x, y][3] == 0: px[x, y] = rnd.choice([(220, 80, 50, 255), (236, 150, 60, 255)])
    return img

def zelkova(seed, base=(70, 150, 64)):
    """느티나무: 위가 납작하고 옆으로 넓게 퍼짐, 가지가 부채처럼"""
    rnd = random.Random(seed)
    def env(x, y): return ((x - 0.5) / 0.5) ** 2 + ((y - 0.55) / 0.48) ** 2 < 1
    cl = _scaled([(0.5, 0.55, 11, 6)] + envelope_clumps(rnd, 24, env, size=(4, 6), squash=0.7), 34, 26, 5)
    b2 = tuple(min(255, int(v * 1.12)) for v in base)
    can = clump_canopy(34, 26, cl, [base, b2], seed)
    g = G(34, 52)
    _trunk(g, 16, 18, 28, 47)
    for i in range(5):
        g.put(15 - i, 27 - i, 'B'); g.put(19 + i, 27 - i, 'B')
    g.vl(17, 20, 27, 'B')
    return _layers(34, 52, g.art(), mats(B=M((110, 90, 72), 'cyl', gloss=True)), can, (0, 6))

# ---------------- 공원 나무 (40x54) ----------------
def pine(seed):
    """소나무: 붉은 줄기가 살짝 휘고, 납작한 잎 덩어리가 층층이"""
    rnd = random.Random(seed)
    tiers = [(20, 9, 8, 3.6), (12, 17, 8.5, 3.8), (27, 19, 9, 4), (19, 28, 12, 4.6)]
    cl = []
    for (x, y, rx, ry) in tiers:
        for i in range(6):
            cl.append((x + rnd.uniform(-rx * 0.55, rx * 0.55), y + rnd.uniform(-1, 0.5), rnd.uniform(3, 4.6), rnd.uniform(2.2, 3)))
    can = clump_canopy(40, 34, cl, [(42, 100, 64), (52, 116, 70)], seed)
    g = G(40, 54)
    for y in range(20, 51):
        off = int(round(math.sin((y - 20) / 30.0 * 2.2) * 2.2))
        g.rect(18 + off, y, 20 + off, y, 'B')
    g.put(17, 50, 'B'); g.put(22, 50, 'B')
    for i in range(6): g.put(17 - i, 30 - i // 2, 'B'); g.put(21 + i, 24 - i // 2, 'B')
    return _layers(40, 54, g.art(), mats(B=M((156, 80, 56), 'cyl', gloss=True)), can, (0, 0))

def birch(seed):
    """자작나무: 흰 줄기 둘에 검은 무늬, 가볍고 작은 연두 잎"""
    rnd = random.Random(seed)
    def env(x, y): return ((x - 0.5) / 0.5) ** 2 + ((y - 0.5) / 0.5) ** 2 < 1
    cl = _scaled([(0.5, 0.5, 6, 7)] + envelope_clumps(rnd, 16, env, size=(3, 4.4), squash=0.9), 24, 28, 4)
    can = clump_canopy(24, 28, cl, [(130, 188, 84), (150, 200, 96)], seed)
    cl2 = _scaled([(0.5, 0.5, 4, 5)] + envelope_clumps(rnd, 10, env, size=(2.6, 3.8), squash=0.9), 18, 20, 3)
    can2 = clump_canopy(18, 20, cl2, [(130, 188, 84), (150, 200, 96)], seed + 1)
    g = G(40, 54)
    g.rect(18, 22, 19, 50, 'B'); g.put(17, 50, 'B'); g.put(20, 50, 'B')
    g.rect(25, 28, 25, 49, 'B')
    for y in range(24, 50, 4): g.put(18 + (y // 4) % 2, y, 'K')
    for y in range(31, 48, 5): g.put(25, y, 'K')
    tr = mats(B=M((238, 236, 226), 'cyl', gloss=True), K=M((50, 48, 50), 'even', edge=False))
    img = Image.new('RGBA', (40, 54), (0, 0, 0, 0))
    img.alpha_composite(render(g.art(), tr))
    img.alpha_composite(can, (7, 0))
    img.alpha_composite(can2, (17, 14))
    return img

def willow(seed):
    """버드나무: 둥근 머리에서 가는 가지가 길게 늘어짐 (연못가)"""
    rnd = random.Random(seed)
    c = G(40, 46)
    c.ell(20, 10, 15, 8.5, 'L')
    for i in range(26):
        x = rnd.randrange(5, 36)
        top = 8 + int(abs(x - 20) * 0.2)
        ln = rnd.randrange(16, 34)
        for y in range(top, min(45, top + ln)):
            xx = x + int(round(math.sin(y / 6.0 + x) * 0.8))
            c.put(xx, y, 'L' if (y - top) < ln - 3 else 'l')
            if rnd.random() < 0.5: c.put(xx + 1, y, 'L')
    _specks(c, rnd, 260, 'L', 'llh')
    c.outline()
    can = render(c.art(), mats(L=M((118, 176, 80), 'sphere', gloss=True, light=(0.3, 0.2)), l=('L', 1), h=('L', 4)))
    g = G(40, 54)
    g.rect(18, 14, 21, 50, 'B'); g.put(17, 50, 'B'); g.put(22, 50, 'B'); g.put(16, 50, 'B')
    return _layers(40, 54, g.art(), mats(B=M((112, 92, 70), 'cyl', gloss=True)), can, (0, 2))

def metasequoia(seed):
    """메타세쿼이아: 곧게 선 좁은 원뿔"""
    rnd = random.Random(seed)
    cl = []
    for k in range(9):
        y = 4 + k * 4.6
        half = 1.5 + 8.5 * (y / 44.0)
        for x in (11 - half * 0.5, 11 + half * 0.5) if half > 3 else (11,):
            cl.append((x, y, max(2.2, half * 0.62), 2.6))
    can = clump_canopy(22, 48, cl, [(84, 134, 62), (100, 148, 70)], seed)
    g = G(40, 54)
    g.rect(19, 40, 20, 50, 'B'); g.put(18, 50, 'B'); g.put(21, 50, 'B')
    return _layers(40, 54, g.art(), mats(B=M((140, 86, 60), 'cyl', gloss=True)), can, (9, 0))

# ---------------- 광장 화분 (30x46) ----------------
def _pot(g):
    g.ell(15, 40, 12, 5, 'S'); g.rect(3, 36, 26, 42, 'S'); g.ell(15, 36, 12, 3.4, 's'); g.ell(15, 36, 10, 2.4, 'D')
POT_M = dict(S=M((190, 186, 178), 'cyl', gloss=True), s=M((214, 210, 204), 'even'), D=M((90, 66, 46), 'even'))

def topiary(seed):
    """둥글게 다듬은 향나무 두 단"""
    can = clump_canopy(26, 34, [(13, 9, 8.5, 7.5), (13, 23, 11.5, 9.5)], [(56, 128, 70), (60, 136, 74)], seed)
    g = G(30, 46)
    g.vl(14, 30, 36, 'B'); g.vl(15, 30, 36, 'B'); _pot(g); g.outline()
    return _layers(30, 46, g.art(), mats(B=M((120, 84, 56), 'cyl'), **POT_M), can, (2, 1))

def cone_planter(seed):
    """원뿔 모양 측백나무 화분"""
    cl = []
    for k in range(6):
        y = 4 + k * 5.2; half = 2 + 8 * (y / 30.0)
        cl.append((11, y, half, 3.4))
    can = clump_canopy(22, 36, cl, [(64, 140, 84), (74, 152, 92)], seed)
    g = G(30, 46); _pot(g); g.outline()
    return _layers(30, 46, g.art(), mats(**POT_M), can, (4, 0))

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/trees.png'
    items = [ginkgo(1), ginkgo(2, True), cherry(3), maple(4), zelkova(5), pine(6), birch(7), willow(8), metasequoia(9),
             topiary(10), cone_planter(11)]
    S = 4
    pv = Image.new('RGBA', (sum(i.width for i in items) * S + 12 * len(items), 56 * S), (150, 146, 138, 255))
    x = 4
    for im in items:
        pv.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (x, 56 * S - im.height * S - 4))
        x += im.width * S + 12
    pv.save(out)
