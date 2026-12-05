# 깨어진 이차원(26~29층) 타일: 원작 하수도·감옥·광산·드워프 도시 타일에
# 차원 균열 단검·현대 세계 균열(dimension_rift.png)의 보랏빛 + 반투명 진파랑을 섞어 군데군데 균열을 냄
import sys, random
from PIL import Image
ENV = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
REGIONS = ['sewers', 'prison', 'caves', 'city']
WATER = {'sewers': 'water0.png', 'prison': 'water1.png', 'caves': 'water2.png', 'city': 'water3.png'}

# 균열 팔레트 (dimension_rift.png·차원 균열 단검에서)
VOID   = (34, 10, 60)
RIM    = (110, 40, 190)
RIM_HI = (214, 132, 255)
CYAN   = (140, 236, 255)
WHITE  = (246, 240, 255)
DEEP   = (40, 52, 170)     # 반투명 진파랑

def tint(px, t=0.16):
    r, g, b, a = px
    if a == 0: return px
    # 보랏빛·진파랑 쪽으로 살짝 (명암은 그대로)
    l = (r * 0.3 + g * 0.59 + b * 0.11)
    tr, tg, tb = l * 0.78, l * 0.70, min(255, l * 1.12 + 14)
    return (round(r + (tr - r) * t), round(g + (tg - g) * t), round(b + (tb - b) * t), a)

def blend(c, over, a):
    return tuple(round(c[i] + (over[i] - c[i]) * a) for i in range(3))

def crack_path(rng, w=16, h=16, horizontal=None, length=None, x0=None, y0=None):
    """지그재그 균열 (픽셀 좌표 목록)"""
    if horizontal is None: horizontal = rng.random() < 0.5
    pts = []
    if horizontal:
        x = 0 if x0 is None else x0; y = rng.randint(4, h - 5) if y0 is None else y0
        end = w if length is None else min(w, x + length)
        while x < end:
            pts.append((x, y))
            r = rng.random()
            if r < 0.30 and y > 2: y -= 1; pts.append((x, y))
            elif r < 0.60 and y < h - 3: y += 1; pts.append((x, y))
            x += 1
    else:
        y = 0 if y0 is None else y0; x = rng.randint(4, w - 5) if x0 is None else x0
        end = h if length is None else min(h, y + length)
        while y < end:
            pts.append((x, y))
            r = rng.random()
            if r < 0.30 and x > 2: x -= 1; pts.append((x, y))
            elif r < 0.60 and x < w - 3: x += 1; pts.append((x, y))
            y += 1
    return pts

def paint_crack(tile, rng, glow=0.38, branch=True, **kw):
    """tile: 16x16 RGBA. 가운데 어두운 허공, 둘레 보랏빛 테두리, 그 바깥은 반투명 진파랑"""
    w, h = tile.size
    pts = crack_path(rng, w, h, **kw)
    if branch:
        bx, by = pts[rng.randint(len(pts) // 4, 3 * len(pts) // 4)]
        hor = rng.random() < 0.5
        pts += crack_path(rng, w, h, horizontal=not hor, length=rng.randint(3, 6), x0=bx, y0=by)
    core = set(pts)
    rim, halo = set(), set()
    for (x, y) in core:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                p = (x + dx, y + dy)
                if p not in core: rim.add(p)
    for (x, y) in rim:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                p = (x + dx, y + dy)
                if p not in core and p not in rim: halo.add(p)
    px = tile.load()
    def ok(p): return 0 <= p[0] < w and 0 <= p[1] < h and px[p][3] > 0
    for p in halo:
        if ok(p):
            c = px[p]; px[p] = blend(c, DEEP, glow * 0.75) + (c[3],)
    for p in rim:
        if ok(p):
            c = px[p]; m = RIM_HI if rng.random() < 0.25 else RIM
            px[p] = blend(c, m, 0.72) + (c[3],)
    for p in core:
        if ok(p): px[p] = VOID + (px[p][3],)
    # 반짝이는 점
    cp = [p for p in core if ok(p)]
    for p in rng.sample(cp, min(len(cp), 2)):
        px[p] = (CYAN if rng.random() < 0.6 else WHITE) + (px[p][3],)
    return tile

def tile_at(im, idx):
    x, y = (idx % 16) * 16, (idx // 16) * 16
    return x, y

FLOOR_ALT_2 = 12
def make_region(name, out_dir):
    src = Image.open(ENV + 'tiles_%s.png' % name).convert('RGBA')
    im = Image.new('RGBA', src.size)
    sp, dp = src.load(), im.load()
    for y in range(src.height):
        for x in range(src.width):
            dp[x, y] = tint(sp[x, y])
    rng = random.Random('dim-' + name)
    x, y = tile_at(im, FLOOR_ALT_2)
    t = im.crop((x, y, x + 16, y + 16))
    paint_crack(t, rng)
    im.paste(t, (x, y))
    im.save(out_dir + 'tiles_dim_%s.png' % name)
    w = Image.open(ENV + WATER[name]).convert('RGBA')
    wp = w.load()
    for yy in range(w.height):
        for xx in range(w.width):
            wp[xx, yy] = tint(wp[xx, yy], 0.28)
    w.save(out_dir + 'water_dim_%s.png' % name)

# 살아 움직이는 균열 덧그림 (바닥 4종 + 벽 4종), 바탕은 투명
def make_overlays(out):
    sheet = Image.new('RGBA', (16 * 8, 16), (0, 0, 0, 0))
    rng = random.Random('dim-overlay')
    for i in range(8):
        base = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
        wall = i >= 4
        # 덧그림은 바탕이 없으니 균열과 테두리·번짐만 칠함
        pts = crack_path(rng, 16, 16, horizontal=(not wall) and rng.random() < 0.6)
        bx, by = pts[rng.randint(len(pts) // 4, 3 * len(pts) // 4)]
        pts += crack_path(rng, 16, 16, horizontal=wall, length=rng.randint(3, 6), x0=bx, y0=by)
        core = set(pts)
        rim = {(x + dx, y + dy) for (x, y) in core for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - core
        halo = {(x + dx, y + dy) for (x, y) in rim for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - core - rim
        bp = base.load()
        def ok(p): return 0 <= p[0] < 16 and 0 <= p[1] < 16
        for p in halo:
            if ok(p): bp[p] = DEEP + (int(255 * 0.32),)
        for p in rim:
            if ok(p): bp[p] = (RIM_HI if rng.random() < 0.3 else RIM) + (int(255 * 0.85),)
        for p in core:
            if ok(p): bp[p] = VOID + (255,)
        cp = [p for p in core if ok(p)]
        for p in rng.sample(cp, min(len(cp), 2)):
            bp[p] = (CYAN if rng.random() < 0.6 else WHITE) + (255,)
        sheet.paste(base, (i * 16, 0))
    sheet.save(out)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else './'
    for r in REGIONS: make_region(r, out)
    make_overlays(out + 'dimension_cracks.png')
    print('ok')
