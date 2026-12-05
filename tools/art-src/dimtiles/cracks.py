# 균열 그리기 (번개처럼 꺾인 선: 가운데 허공, 보랏빛 테두리, 반투명 진파랑 번짐, 하늘빛 반짝임)
import math, random
from PIL import Image
VOID   = (34, 10, 60)
RIM    = (110, 40, 190)
RIM_HI = (214, 132, 255)
CYAN   = (140, 236, 255)
WHITE  = (246, 240, 255)
DEEP   = (36, 48, 168)

def line(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
    return pts

def bolt(rng, start, angle, segs, seglen):
    x, y = start
    pts = []
    a = angle
    for i in range(segs):
        a2 = angle + rng.uniform(-0.9, 0.9)
        L = rng.randint(*seglen)
        nx, ny = round(x + math.cos(a2) * L), round(y + math.sin(a2) * L)
        pts += line(x, y, nx, ny)
        x, y = nx, ny
    return pts

def shape(rng, W, H, vertical=None, size=1.0, wide=False):
    if vertical is None: vertical = rng.random() < 0.5
    cx, cy = W / 2, H / 2
    ang = (math.pi / 2 if vertical else 0) + rng.uniform(-0.5, 0.5)
    half = int(min(W, H) * 0.42 * size)
    # 가운데에서 양쪽으로 뻗음
    segs = max(2, half // 4)
    sl = (3, 5) if half < 12 else (4, 6)
    a = bolt(rng, (round(cx), round(cy)), ang, segs, sl)
    b = bolt(rng, (round(cx), round(cy)), ang + math.pi, segs, sl)
    main = a[::-1] + b
    # 가운데 쪽은 두 칸 굵기
    thick = set()
    n = len(main)
    for i, (x, y) in enumerate(main):
        thick.add((x, y))
        if n // 4 < i < 3 * n // 4:
            if vertical: thick.add((x + 1, y))
            else: thick.add((x, y + 1))
        if wide and 2 * n // 5 < i < 3 * n // 5:
            if vertical: thick.add((x - 1, y))
            else: thick.add((x, y - 1))
    # 곁가지
    for _ in range(rng.randint(1, 2)):
        sx, sy = main[rng.randint(n // 4, 3 * n // 4)]
        br = bolt(rng, (sx, sy), ang + rng.choice([-1, 1]) * rng.uniform(0.8, 1.4), rng.randint(1, 2), (2, 4))
        thick.update(br)
    return {(x, y) for (x, y) in thick if 0 <= x < W and 0 <= y < H}

def dist_map(core, W, H, R=3):
    d = {}
    for (x, y) in core:
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                p = (x + dx, y + dy)
                if not (0 <= p[0] < W and 0 <= p[1] < H): continue
                k = max(abs(dx), abs(dy))
                if p not in d or k < d[p]: d[p] = k
    return d

def overlay(rng, W, H, vertical=None, size=1.0, glow=0.48, wide=False):
    """투명 바탕 위 균열 (덧그림). 가장자리에 잘리지 않을 때까지 다시 그림"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for _ in range(200):
        core = shape(rng, W + 40, H + 40, vertical, size * (W / (W + 40)) * 1.0, wide)
        core = {(x - 20, y - 20) for (x, y) in core}
        if core and all(3 <= x <= W - 4 and 3 <= y <= H - 4 for (x, y) in core) and len(core) > 10:
            break
    d = dist_map(core, W, H)
    px = im.load()
    for p, k in d.items():
        if k == 0: px[p] = VOID + (255,)
        elif k == 1: px[p] = (RIM_HI if rng.random() < 0.3 else RIM) + (235,)
        elif k == 2: px[p] = DEEP + (int(255 * glow),)
        elif k == 3: px[p] = DEEP + (int(255 * glow * 0.45),)
    cp = sorted(core)
    for p in rng.sample(cp, min(len(cp), 3)):
        px[p] = (CYAN if rng.random() < 0.65 else WHITE) + (255,)
    return im

def blend(c, over, a):
    return tuple(round(c[i] + (over[i] - c[i]) * a) for i in range(3))

def on_tile(tile, rng, size=0.9, glow=0.35):
    """불투명 타일 위에 직접 그림 (가는 균열)"""
    W, H = tile.size
    core = shape(rng, W, H, None, size)
    d = dist_map(core, W, H, 2)
    px = tile.load()
    for p, k in d.items():
        c = px[p]
        if c[3] == 0: continue
        if k == 0: px[p] = VOID + (c[3],)
        elif k == 1: px[p] = blend(c, RIM_HI if rng.random() < 0.25 else RIM, 0.7) + (c[3],)
        elif k == 2: px[p] = blend(c, DEEP, glow) + (c[3],)
    cp = sorted(core)
    for p in rng.sample(cp, min(len(cp), 1)):
        px[p] = CYAN + (px[p][3],)
    return tile
