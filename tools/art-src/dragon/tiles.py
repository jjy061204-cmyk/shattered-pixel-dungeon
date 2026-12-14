# 고룡의 둥지 타일 시트 (tiles_dragon_nest.png, 256x256, 원작 악마의 전당 시트와 같은 칸 배치)
#  1) 원작 시트의 명암 구조를 그대로 두고 빛깔만 옮김 (12-15 2판: 바닥 육각 판석은 회갈색 대리석으로 벽보다 어둡게, 벽은 흰 대리석, 붉은 균열은 금맥)
#  2) 특수 바닥(금 상감)·풀(금빛 풀)·불씨·뼈·룬 장식·높은 풀(잿더미)·물가·벽 장식(금빛 룬 창)은 새로 찍음
#  scale_floor(용 비늘 바닥)는 1판에서 쓰던 것 — 지금은 쓰지 않음
import sys, random, math
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from PIL import Image
from recolor import recolor, MARBLE, GOLD, ramp, lum

ENV = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
SRC = ENV + 'tiles_halls.png'
OUT = ENV + 'tiles_dragon_nest.png'

M0, M1, M2, M3, M4, M5, M6 = MARBLE
G0, G1, G2, G3, G4, G5, G6 = GOLD

def blank(): return Image.new('RGBA', (16, 16), (0, 0, 0, 0))
def put(sheet, col, row, im): sheet.paste(Image.new('RGBA', (16, 16)), (col * 16, row * 16)); sheet.alpha_composite(im, (col * 16, row * 16))
def h(x, y, k=0): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 0xffff

# ---------- 용 비늘 돌바닥 ----------
def scale_floor(seed=0, deco=None, alt=False):
    """엇갈려 겹친 반원 비늘이 깔린 흰 돌바닥 (비늘 8x5, 위 비늘이 아래 비늘에 덮임). 가끔 금빛 테 비늘"""
    im = blank(); p = im.load()
    sh = 4 if alt else 0
    # 바닥은 벽보다 한 단 어두운 크림빛 (벽과 구분되게), 비늘 대비는 낮게
    BODY_L, BODY, BODY_D, RIM, GAP = (226, 218, 202), (212, 202, 186), (198, 188, 172), (176, 164, 148), (150, 138, 124)
    for y in range(16):
        for x in range(16):
            yy = y + sh
            row = yy // 8; ly = yy % 8
            off = 4 if row % 2 else 0
            lx = (x + off) % 8
            dx = (lx - 3.5) / 4.1; dy = (ly + 1) / 8.2
            d = dx * dx + dy * dy
            if d >= 0.96: c = GAP                       # 비늘 사이 틈
            elif d >= 0.74: c = RIM                     # 비늘 아랫테
            elif dy < 0.32 and abs(dx) < 0.55: c = BODY_L
            elif dx > 0.35 or dy > 0.62: c = BODY_D
            else: c = BODY
            if (x * 5 + y * 3 + seed) % 23 == 0 and c in (BODY, BODY_D): c = RIM   # 돌결
            if deco == 'gold' and row == 1 and (x + off) // 8 == 1 and d < 0.96:   # 금박 입힌 비늘 하나
                c = {RIM: G2, BODY_L: G5, BODY: G4, BODY_D: G3}.get(c, G3)
            p[x, y] = c + (255,)
    if deco == 'bone':                          # 박힌 용의 뼈 조각
        for (x, y) in ((4, 9), (5, 9), (6, 10), (7, 10), (8, 11), (9, 11), (10, 12)):
            p[x, y] = M6 + (255,); p[x, y + 1] = M2 + (255,)
        for (x, y) in ((3, 8), (4, 8), (10, 11), (11, 12)): p[x, y] = M6 + (255,)
    if deco == 'rune':                          # 금 룬 조각
        for (x, y) in ((7, 5), (8, 5), (6, 6), (9, 6), (7, 7), (8, 7), (7, 8), (8, 8), (6, 9), (9, 9)):
            p[x, y] = G3 + (255,)
        p[7, 6] = G5 + (255,); p[8, 6] = G5 + (255,)
    if deco == 'embers':                        # 금빛 불씨
        rnd = random.Random(seed)
        for k in range(9):
            x, y = rnd.randrange(1, 15), rnd.randrange(1, 15)
            p[x, y] = rnd.choice((G4, G5, (240, 140, 60))) + (255,)
            if k % 3 == 0 and x + 1 < 16: p[x + 1, y] = G2 + (255,)
    return im

def gold_floor(alt=False):
    """특수 바닥: 흰 판석에 금 상감 테두리와 가운데 마름모"""
    im = blank(); p = im.load()
    for y in range(16):
        for x in range(16):
            c = M5 if (x + y) % 7 else M4
            if x in (0, 15) or y in (0, 15): c = G2
            elif x in (1, 14) or y in (1, 14): c = G4
            elif x in (2, 13) or y in (2, 13): c = M3
            d = abs(x - 7.5) + abs(y - 7.5)
            if 4.5 <= d <= 5.5: c = G3
            if d < 2: c = G4 if (x + y) % 2 else G5
            p[x, y] = c + (255,)
    if alt:
        for i in range(3, 13, 3): p[i, 3] = G5 + (255,); p[3, i] = G5 + (255,)
    return im

def gold_grass(seed=0):
    """비늘 바닥 위 금빛 풀 몇 포기"""
    im = scale_floor(seed + 30); p = im.load()
    rnd = random.Random(seed)
    for k in range(7):
        x0, y0 = rnd.randrange(1, 14), rnd.randrange(3, 15)
        for j in range(rnd.randrange(2, 4)):
            x, y = x0 + rnd.choice((-1, 0, 1)), y0 - j
            if 0 <= x < 16 and 0 <= y < 16: p[x, y] = (G4 if j else G2) + (255,)
        if 0 <= x0 + 1 < 16: p[x0 + 1, y0] = G3 + (255,)
    return im

# ---------- 잿더미 (높은 풀 자리) ----------
def ash_heap(seed):
    """잿빛 흰 재가 낮게 쌓인 더미 두세 덩이 + 금빛 불씨. 16x22 (위 6px는 윗칸에 걸침)"""
    W, H = 16, 22
    rnd = random.Random(seed)
    hgt = [0] * W
    for k in range(3):
        cx = rnd.uniform(3, 13); w = rnd.uniform(3.5, 6); top = rnd.uniform(7, 12)
        for x in range(W):
            t = 1 - ((x + .5 - cx) / w) ** 2
            if t > 0: hgt[x] = max(hgt[x], top * t ** 0.7)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
    base = H - 3
    for x in range(W):
        hx = int(round(hgt[x]))
        for y in range(base - hx, base + 2):
            if y < 0 or y >= H: continue
            fy = (y - (base - hx)) / max(1, hx + 2)
            slope = (hgt[min(W - 1, x + 1)] - hgt[max(0, x - 1)])
            c = (222, 216, 208) if fy < 0.25 else (194, 188, 180) if fy < 0.6 else (160, 154, 148)
            if slope < -1.2 and fy > 0.15: c = (150, 144, 140)
            if (x * 7 + y * 3 + seed) % 11 == 0: c = (176, 170, 164)
            p[x, y] = c + (255,)
    out = im.copy(); q = out.load()
    for y in range(H):
        for x in range(W):
            if p[x, y][3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and p[nx, ny][3]:
                    q[x, y] = (84, 76, 76, 255); break
    for k in range(4):
        x = rnd.randrange(2, 14); hx = int(hgt[x])
        if hx >= 3:
            y = base - hx + rnd.randrange(1, max(2, hx // 2))
            q[x, y] = rnd.choice((G5, G4, (240, 140, 60))) + (255,)
    return out

def water_bank(mask, floor):
    """물가 테두리 (원작 WATER 16칸: +1 위, +2 오른쪽, +4 아래, +8 왼쪽이 땅)
    땅 쪽부터: 판석 바닥 → 금 테두리 돌(밝은 윗면) → 물에 드리운 그늘 (반투명)"""
    from overlay import edge_depth
    im = Image.new('RGBA', (16, 16)); p = im.load(); f = floor.load()
    for y in range(16):
        for x in range(16):
            best = None; top = False
            for side, bit in (('n', 1), ('e', 2), ('s', 4), ('w', 8)):
                if not mask & bit: continue
                t, d = {'n': (x, y), 's': (x, 15 - y), 'w': (y, x), 'e': (y, 15 - x)}[side]
                r = d - edge_depth(side, t, 3)
                if best is None or r < best: best = r; top = side == 'n'
            if best is None: continue
            if best < -1: p[x, y] = f[x, y]
            elif best == -1: p[x, y] = (G5 if (x + y) % 5 else G6) + (255,)
            elif best == 0: p[x, y] = G2 + (255,)                       # 테두리 돌 옆면
            elif best == 1: p[x, y] = (96, 62, 30, 130 if top else 90)  # 물에 드리운 그늘
            elif best == 2 and top: p[x, y] = (96, 62, 30, 50)
    return im

FLOOR_ROWS = (0, 1, 2, 4)

def base_sheet(src):
    """12-15 2판: 원작 악마의 전당 시트의 명암 구조를 그대로 두고 빛깔만 옮김.
    바닥(육각 판석)은 차분한 회갈색 대리석으로 벽보다 어둡게, 벽은 밝은 흰 대리석, 붉은 균열은 금맥"""
    from recolor import smooth
    out = src.copy()
    for r in range(16):
        box = (0, r * 16, 256, r * 16 + 16)
        if r in FLOOR_ROWS: out = smooth(out, 0.30, 0.60, box, Lmin=0.04, Lmax=0.34)
        else:               out = smooth(out, 0.36, 1.0, box, Lmin=0.04, Lmax=0.70)
    return out

def hex_floor(src, col=0, seed=0):
    """12-15 5판 바닥: 원작 지옥 바닥의 육각 판석 모양을 그대로 따르고, 줄눈은 짙게(너무 검지 않은 흑갈색),
    판석마다 빛깔을 살짝 달리하고 위는 밝게·아래는 그늘지게 명암을 넣음.
    원작 칸의 빛깔로 자리를 가름: 줄눈 / 판석 / 아래 그늘 줄 / 위 밝은 줄 / 붉은 균열(→ 금맥)"""
    t = src.crop((col * 16, 0, col * 16 + 16, 16)).convert('RGBA'); q = t.load()
    KIND = {(26, 17, 17): 'g', (46, 31, 31): 's', (57, 31, 31): 'd', (57, 41, 41): 'h'}
    kind = {}
    for y in range(16):
        for x in range(16):
            c = q[x, y][:3]
            kind[(x, y)] = KIND.get(c, 'v')           # 'v' 붉은 균열
    GROUT = (98, 86, 78)                               # 짙은 줄눈 (너무 검지 않게)
    EDGE_D = (120, 107, 96)                            # 판석 아래 가장자리 그늘
    EDGE_H = (160, 147, 131)                           # 판석 위 가장자리 밝음
    BASE = (142, 128, 113)
    TONES = [(147, 133, 118), (138, 124, 110), (144, 130, 116), (136, 122, 109)]
    # 판석 덩어리 나누기 (칸 가장자리를 넘어 이어지는 판석은 같은 덩어리로 — 이웃 칸과 이어지게 BASE)
    comp = {}; n = 0
    for y in range(16):
        for x in range(16):
            if kind[(x, y)] not in 'sdh' or (x, y) in comp: continue
            stack = [(x, y)]; comp[(x, y)] = n; cells = []; wraps = False
            while stack:
                cx, cy = stack.pop(); cells.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if not (0 <= nx < 16 and 0 <= ny < 16): wraps = True; continue
                    if kind[(nx, ny)] in 'sdh' and (nx, ny) not in comp:
                        comp[(nx, ny)] = n; stack.append((nx, ny))
            n += 1
    rnd = random.Random(seed)
    tone_of = {}
    for (x, y), k in comp.items():
        if k in tone_of: continue
        cells = [c for c, kk in comp.items() if kk == k]
        edge = any(c[0] in (0, 15) or c[1] in (0, 15) for c in cells)
        tone_of[k] = BASE if edge else TONES[rnd.randrange(len(TONES))]
    im = blank(); p = im.load()
    for y in range(16):
        for x in range(16):
            k = kind[(x, y)]
            if k == 'g': c = GROUT
            elif k == 'v':
                v = q[x, y][0] / 170
                c = G4 if v > 0.75 else (G3 if v > 0.6 else G2)
            else:
                tone = tone_of[comp[(x, y)]]
                if k == 'h': c = tuple(max(t_, e) for t_, e in zip(tone, EDGE_H)) if False else tuple((a_ + b_ * 2) // 3 for a_, b_ in zip(tone, EDGE_H))
                elif k == 'd': c = tuple((a_ + b_ * 2) // 3 for a_, b_ in zip(tone, EDGE_D))
                else:
                    # 판석 안쪽 명암: 위쪽 두 줄은 조금 밝게, 아래쪽 두 줄은 조금 어둡게
                    up = sum(1 for d in (1, 2) if kind.get((x, (y - d) % 16)) in 'sdh')
                    dn = sum(1 for d in (1, 2) if kind.get((x, (y + d) % 16)) in 'sdh')
                    dlt = 4 if up < 2 else (-4 if dn < 2 else 0)
                    c = tuple(max(0, min(255, v_ + dlt)) for v_ in tone)
            p[x, y] = c + (255,)
    return im

def brick_floor(seed=0, layout='a', gold=False):
    """12-15 6판 바닥: 직사각형 대리석 돌(7~9 x 5~6)을 엇갈려 깔고, 짙되 너무 검지 않은 줄눈으로 이음.
    돌마다 명암 — 위·왼 가장자리는 빛을 받아 밝고 아래·오른 가장자리는 그늘, 안쪽에 아주 옅은 돌결 점.
    16칸마다 이어지게: 칸 가장자리에 걸친 돌은 늘 같은 빛깔이라 이웃 칸과 맞음.
    layout 'a'·'b' 는 돌 배치가 다른 두 가지(줄 높이는 같음). gold=True 면 줄눈 몇 토막을 금 상감으로"""
    BASE = (142, 128, 113)
    TONES = [(147, 133, 118), (139, 125, 111), (144, 130, 116), (136, 122, 109)]
    GROUT = (104, 92, 83)                # 줄눈: 돌보다 짙되 너무 검지 않게
    if layout == 'a': rows = [(5, [0, 9]), (5, [4, 12]), (6, [0, 7])]
    else:             rows = [(5, [2, 11]), (5, [6, 14]), (6, [3, 10])]
    im = blank(); p = im.load(); rnd = random.Random(seed)
    y0 = 0
    for (h, joints) in rows:
        js = sorted(joints)
        for i, j0 in enumerate(js):
            j1 = js[i + 1] if i + 1 < len(js) else js[0] + 16
            tone = TONES[rnd.randrange(len(TONES))] if (j0 > 0 and j1 < 16) else BASE
            for xx in range(j0, j1):
                x = xx % 16
                for dy in range(h):
                    y = y0 + dy
                    if dy == h - 1 or xx == j0:                 # 아래 줄눈·왼쪽 이음매
                        c = GROUT
                    else:
                        d = 0
                        if dy == 0: d += 8                       # 윗줄 빛
                        if xx == j0 + 1: d += 4                  # 왼줄 빛
                        if dy == h - 2: d -= 9                   # 아랫줄 그늘
                        if xx == j1 - 1: d -= 5                  # 오른줄 그늘
                        if dy == 0 and xx == j0 + 1: d = 12      # 왼쪽 위 모서리
                        if dy == h - 2 and xx == j1 - 1: d = -13 # 오른쪽 아래 모서리
                        if d == 0 and (x * 5 + y * 3 + seed) % 7 == 0: d = -3   # 옅은 돌결
                        c = tuple(max(0, min(255, v + d)) for v in tone)
                    p[x, y] = c + (255,)
        y0 += h
    if gold:                                                     # 줄눈 몇 토막을 금 상감으로
        for x in range(1, 9): p[x, 4] = (G3 if x % 2 else G4) + (255,)
        for x in range(5, 12): p[x, 9] = (G3 if x % 2 else G4) + (255,)
        for y in range(5, 9): p[12, y] = G3 + (255,)
    return im

def floor_tile(sheet, col=0):
    return sheet.crop((col * 16, 0, col * 16 + 16, 16))

def deco_on(base, deco, seed=0):
    """판석 위 장식: 용의 뼈 조각 / 금 룬 / 금빛 풀"""
    im = base.copy(); p = im.load()
    if deco == 'bone':
        for (x, y) in ((4, 9), (5, 9), (6, 10), (7, 10), (8, 11), (9, 11), (10, 12)):
            p[x, y] = M5 + (255,); p[x, y + 1] = M2 + (255,)
        for (x, y) in ((3, 8), (4, 8), (10, 11), (11, 12)): p[x, y] = M5 + (255,)
    if deco == 'rune':
        for (x, y) in ((7, 5), (8, 5), (6, 6), (9, 6), (7, 7), (8, 7), (7, 8), (8, 8), (6, 9), (9, 9)):
            p[x, y] = G3 + (255,)
        p[7, 6] = G4 + (255,); p[8, 6] = G4 + (255,)
    if deco == 'embers':                        # 금빛 불씨 몇 알 (원작 불씨 칸은 검은 점이 많아 지저분해서 새로)
        rnd = random.Random(seed)
        for k in range(7):
            x, y = rnd.randrange(1, 15), rnd.randrange(1, 15)
            p[x, y] = rnd.choice((G4, G5, (240, 140, 60))) + (255,)
            if k % 2 == 0 and y + 1 < 16: p[x, y + 1] = G1 + (255,)
    if deco == 'grass':
        rnd = random.Random(seed)
        for k in range(7):
            x0, y0 = rnd.randrange(1, 14), rnd.randrange(3, 15)
            for j in range(rnd.randrange(2, 4)):
                x, y = x0 + rnd.choice((-1, 0, 1)), y0 - j
                if 0 <= x < 16 and 0 <= y < 16: p[x, y] = (G4 if j else G2) + (255,)
            if 0 <= x0 + 1 < 16: p[x0 + 1, y0] = G3 + (255,)
    return im

def build():
    src = Image.open(SRC).convert('RGBA')
    sheet = base_sheet(src)
    # 바닥 무늬: 직사각형 대리석 돌 + 짙되 너무 검지 않은 줄눈 + 돌마다 명암 (12-15 6판, 빛깔은 2판 그대로)
    # (5판 육각 판석 hex_floor 는 남겨 두지만 쓰지 않음)
    fl = brick_floor(1); fl_alt = brick_floor(5, 'b')
    put(sheet, 0, 0, fl); put(sheet, 1, 0, brick_floor(2, gold=True)); put(sheet, 6, 0, fl_alt)
    # 바닥: FLOOR 0·ALT 6 대리석 돌, DECO 1 금 상감 줄눈, EMBERS 3·9 → 판석 위 금빛 불씨
    # GRASS 2·8 → 금빛 풀, FLOOR_SP 4·ALT_SP 10 → 금 상감 판석, ALT 7 → 금 룬 조각, ALT_2 12 → 용의 뼈 조각
    put(sheet, 2, 0, deco_on(fl, 'grass', 3)); put(sheet, 8, 0, deco_on(fl_alt, 'grass', 7))
    put(sheet, 4, 0, gold_floor()); put(sheet, 10, 0, gold_floor(True))
    put(sheet, 7, 0, deco_on(fl_alt, 'rune')); put(sheet, 12, 0, deco_on(fl, 'bone'))
    put(sheet, 3, 0, deco_on(fl, 'embers', 4)); put(sheet, 9, 0, deco_on(fl_alt, 'embers', 8))
    # 높은 풀 → 잿더미: 납작 그림 (4줄 2·3·5·6칸), 솟은 그림 (7줄 10·11·13·14칸 + 14줄 같은 칸 윗부분)
    for i, (col, row) in enumerate(((2, 4), (3, 4), (5, 4), (6, 4))):
        a = ash_heap(i + 1); flat = Image.new('RGBA', (16, 16)); flat.alpha_composite(fl); flat.alpha_composite(a.crop((0, 6, 16, 22)))
        put(sheet, col, row, flat)
    for i, col in enumerate((10, 11, 13, 14)):
        a = ash_heap(i + 11)
        put(sheet, col, 7, a.crop((0, 6, 16, 22)))
        top = Image.new('RGBA', (16, 16)); top.alpha_composite(a.crop((0, 0, 16, 6)), (0, 10))
        put(sheet, col, 14, top)
    # 물가 테두리 (3줄 0~15칸): 원작의 어두운 바위 물가 대신 비늘 바닥 + 금 테두리 + 그늘
    for m in range(16): put(sheet, m, 2, water_bank(m, fl))
    # 벽 장식(스테인드글라스) → 금빛 룬 창: 채도 높은 칸을 밝기에 따라 금으로
    p = sheet.load(); q = Image.open(SRC).convert('RGBA').load()
    import colorsys
    for (c0, r0, c1, r1) in ((1, 3, 1, 3), (5, 3, 5, 3), (4, 5, 7, 6), (4, 13, 7, 13), (4, 1, 4, 1)):
        for y in range(r0 * 16, (r1 + 1) * 16):
            for x in range(c0 * 16, (c1 + 1) * 16):
                r, g, b, a = q[x, y]
                if not a: continue
                hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if s > 0.4 and v > 0.25:
                    L = lum((r, g, b)) / 255
                    p[x, y] = ramp(GOLD, min(1, 0.25 + L * 1.1)) + (255,)
    return sheet

if __name__ == '__main__':
    s = build(); s.save(OUT)
    if len(sys.argv) > 1:
        bg = Image.new('RGBA', s.size, (60, 60, 70, 255)); bg.alpha_composite(s); bg.resize((1024, 1024), Image.NEAREST).save(sys.argv[1])
