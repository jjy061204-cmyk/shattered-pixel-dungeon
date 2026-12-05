# 원작 타일 시트 배치(DungeonTileSheet)에 32x32 그림을 끼워 512x512 시트를 만듦
from PIL import Image
from hd import T, zoom, h2

CITY = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_city.png'

# 카펫 테두리 칸 (bits 1~15): 132~143, 244~246  (자바 쪽 표와 같아야 함)
def carpet_slot(bits):
    return 131 + bits if bits <= 12 else 231 + bits

def blank(w=T, h=T):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def solid(c, w=T, h=T):
    return Image.new('RGBA', (w, h), c)

def crop(im, x, y, w, h):
    return im.crop((x, y, x + w, y + h))

def city_mask(i):
    im = Image.open(CITY).convert('RGBA')
    m = im.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
    return zoom(m, 2)

def city_mask_hd(i):
    """원작 도시 물가 모양(16칸)을 32칸으로: 쌍선형으로 키운 뒤 반을 기준으로 잘라 계단을 둥글게"""
    im = Image.open(CITY).convert('RGBA')
    t = im.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16)).load()
    m = [[1.0 if t[x, y][3] > 0 else 0.0 for x in range(16)] for y in range(16)]
    def at(x, y):
        return m[min(15, max(0, y))][min(15, max(0, x))]
    out = [[False] * T for _ in range(T)]
    for y in range(T):
        for x in range(T):
            fx = (x + 0.5) / 2.0 - 0.5; fy = (y + 0.5) / 2.0 - 0.5
            x0, y0 = int(fx // 1), int(fy // 1)
            ax, ay = fx - x0, fy - y0
            v = (at(x0, y0) * (1 - ax) + at(x0 + 1, y0) * ax) * (1 - ay) + \
                (at(x0, y0 + 1) * (1 - ax) + at(x0 + 1, y0 + 1) * ax) * ay
            out[y][x] = v >= 0.5
    return out

def mix(c, t, k):
    return (int(c[0] * (1 - k) + t[0] * k), int(c[1] * (1 - k) + t[1] * k), int(c[2] * (1 - k) + t[2] * k), 255)

def water_edge(i, floor, E):
    """핏물 웅덩이 가장자리: 바닥 쪽은 피에 젖어 어둡게, 물 쪽 첫 줄은 둥근 물 테
    (위·왼쪽 테는 빛을 받아 밝고 아래·오른쪽 테는 어두움). 칸 밖 이웃은 자기와 같다고 봄"""
    M = city_mask_hd(i)
    im = blank()
    fp = floor.load()
    def solid(x, y, me):
        if 0 <= x < T and 0 <= y < T:
            return M[y][x]
        return me
    for y in range(T):
        for x in range(T):
            me = M[y][x]
            if me:
                # 바닥: 물까지 거리
                d1 = any(not solid(x + dx, y + dy, True) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                d2 = (not d1) and any(not solid(x + dx, y + dy, True) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)))
                c = fp[x, y]
                if d1: c = mix(c, E['wet'], 0.62)
                elif d2: c = mix(c, E['wet'], 0.28)
                im.putpixel((x, y), c)
            else:
                up = solid(x, y - 1, False); lf = solid(x - 1, y, False)
                dn = solid(x, y + 1, False); rt = solid(x + 1, y, False)
                if up or lf:
                    c = E['lit'][1] if h2(i, x, y) < 0.25 else E['lit'][0]
                    im.putpixel((x, y), c)
                elif dn or rt:
                    im.putpixel((x, y), E['dark'])
                else:
                    # 테 바로 안쪽 한 줄: 위·왼쪽 가장자리 아래는 반투명 그늘
                    up2 = solid(x, y - 2, False); lf2 = solid(x - 2, y, False)
                    if up2 or lf2:
                        im.putpixel((x, y), (0, 0, 0, 70))
    return im

def squash(obj, H=T):
    """키 큰 물건을 납작한 정보 창 그림으로: 윗줄과 가장 비슷한 줄부터 지움"""
    rows = [list(obj.crop((0, y, obj.width, y + 1)).getdata()) for y in range(obj.height)]
    keep = list(range(obj.height))
    while len(keep) > H:
        best, bi = None, None
        for k in range(1, len(keep)):
            a, b = rows[keep[k - 1]], rows[keep[k]]
            d = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) + abs(p[3] - q[3]) for p, q in zip(a, b))
            if best is None or d < best:
                best, bi = d, k
        keep.pop(bi)
    out = blank(obj.width, H)
    for ny, y in enumerate(keep):
        out.alpha_composite(obj.crop((0, y, obj.width, y + 1)), (0, ny))
    return out

def object_tiles(obj, under):
    """obj: 폭 32, 높이 H. 아래 32줄은 제 칸(바닥 위), 위로 넘치는 부분은 윗칸 겹침"""
    H = obj.height
    raised = under.copy()
    raised.alpha_composite(crop(obj, 0, max(0, H - T), T, min(H, T)), (0, max(0, T - H)))
    oh = blank()
    top = H - T
    if top > 0:
        oh.alpha_composite(crop(obj, 0, 0, T, top), (0, T - top))
    flat = under.copy()
    sq = squash(obj) if H > T else obj
    flat.alpha_composite(sq, (0, T - sq.height))
    return raised, oh, flat

def build(A):
    sheet = Image.new('RGBA', (T * 16, T * 16), (0, 0, 0, 0))
    def setp(i, im):
        assert im.size == (T, T), (i, im.size)
        sheet.paste(im, ((i % 16) * T, (i // 16) * T))

    F = A.floor_tiles()
    floor = F['FLOOR']
    setp(0, F['FLOOR']); setp(6, F['FLOOR_ALT1']); setp(12, F['FLOOR_ALT2'])
    setp(1, F['FLOOR_DECO']); setp(7, F['FLOOR_DECO_ALT'])
    setp(2, F['GRASS']); setp(8, F['GRASS_ALT'])
    setp(3, F['EMBERS']); setp(9, F['EMBERS_ALT'])
    setp(4, F['FLOOR_SP']); setp(10, F['FLOOR_SP_ALT'])
    setp(16, F['ENTRANCE']); setp(22, F['ENTRANCE'])
    setp(17, F['EXIT'])
    setp(18, F['WELL']); setp(19, F['EMPTY_WELL']); setp(20, F['PEDESTAL'])
    edges = A.carpet_edges()
    if edges:
        for b, im in edges.items():
            setp(carpet_slot(b), im)

    setp(24, solid((0, 0, 0, 255)))
    setp(25, F['CHASM_FLOOR']); setp(26, F['CHASM_FLOOR_SP'])
    cw = A.face('wall', False, False).copy()
    px = cw.load()
    for y in range(T):
        k = 0.9 - y * 0.0375
        for x in range(T):
            p = px[x, y]
            px[x, y] = (0, 0, 0, 255) if k <= 0 else (int(p[0] * k), int(p[1] * k), int(p[2] * k), 255)
    setp(27, cw)
    setp(28, F['CHASM_WATER'])

    setp(32, blank())
    for k in range(1, 16):
        setp(32 + k, water_edge(32 + k, floor, A.WATER_EDGE))

    for v in range(4):
        ol, orr = bool(v & 2), bool(v & 1)
        setp(80 + v, A.face('wall', ol, orr))
        setp(84 + v, A.face('deco', ol, orr))
        setp(88 + v, A.face('door', ol, orr))
        setp(92 + v, A.face('shelf_a', ol, orr))
        setp(96 + v, A.face('wall_alt', ol, orr))
        setp(100 + v, A.face('deco_alt', ol, orr))
        setp(104 + v, A.face('door', ol, orr))
        setp(108 + v, A.face('shelf_b', ol, orr))

    setp(48, A.face('wall', False, False)); setp(49, A.face('deco', False, False))
    setp(50, A.face('shelf_a', False, False))
    setp(52, A.face('wall_alt', False, False)); setp(53, A.face('deco_alt', False, False))
    setp(54, A.face('shelf_b', False, False))

    D = A.doors()     # 각 32x40: 위 8줄은 윗칸 겹침
    def door_cell(im):
        out = solid((0, 0, 0, 255))
        out.alpha_composite(crop(im, 0, 8, T, T))
        return out
    def door_top(im):
        out = blank()
        out.alpha_composite(crop(im, 0, 0, T, 8), (0, T - 8))
        return out
    cells = {k: door_cell(D[k]) for k in ('closed', 'open', 'locked', 'crystal')}
    setp(56, cells['closed']); setp(57, cells['open']); setp(58, cells['locked']); setp(59, cells['crystal'])
    ue, le = A.exits()
    setp(60, ue); setp(61, le)
    setp(112, cells['closed']); setp(113, cells['open']); setp(114, cells['locked']); setp(115, cells['crystal'])
    setp(116, A.threshold())

    objs = A.objects()
    slots = {'alchemy': (64, 120, 232), 'barricade': (65, 121, 233), 'high_grass': (66, 122, 234),
             'furrowed': (67, 123, 235), 'high_grass_alt': (69, 125, 237), 'furrowed_alt': (70, 126, 238),
             'statue': (72, 128, 240), 'statue_sp': (73, 129, 241), 'region_deco': (74, 130, 242),
             'region_deco_alt': (75, 131, 243)}
    for name, (fi, ri, oi) in slots.items():
        obj, under = objs[name]
        raised, oh, flat = object_tiles(obj, under)
        setp(fi, flat); setp(ri, raised); setp(oi, oh)

    for b in range(16):
        setp(144 + b, A.internal(b, False))
        setp(160 + b, A.internal(b, False))
        setp(176 + b, A.internal(b, A.WOODEN_TOPS))

    S = A.side_door()   # dict: leaf, leaf_crystal (12x28), lock (작은 자물쇠), jamb (열린 문틀 색 둘)
    for b in range(4):
        setp(192 + b, A.overhang(b, False))
        setp(196 + b, A.overhang(b, False))
        setp(200 + b, A.overhang(b, A.WOODEN_TOPS))
        base = A.overhang(b, False)
        o = base.copy()
        for y in range(0, 10):
            for x in (10, 11):
                o.putpixel((x, y), S['jamb'][0])
            for x in (20, 21):
                o.putpixel((x, y), S['jamb'][1])
        setp(208 + b, o)
        for (k, kind) in [(212, 'closed'), (216, 'locked'), (220, 'crystal')]:
            o = base.copy()
            leaf = S['leaf_crystal'] if kind == 'crystal' else S['leaf']
            o.alpha_composite(crop(leaf, 0, 18, 12, 10), (10, 0))
            if kind == 'locked':
                o.alpha_composite(crop(S['lock'], 0, 2, S['lock'].width, S['lock'].height - 2), (12, 0))
            setp(k + b, o)

    setp(224, door_top(D['closed'])); setp(225, door_top(D['open'])); setp(226, door_top(D['crystal']))
    for (k, kind) in [(227, 'closed'), (228, 'locked'), (229, 'crystal')]:
        o = blank()
        leaf = S['leaf_crystal'] if kind == 'crystal' else S['leaf']
        o.alpha_composite(crop(leaf, 0, 0, 12, 18), (10, 14))
        if kind == 'locked':
            o.alpha_composite(S['lock'], (12, 20))
        setp(k, o)
    ue_top = blank()
    ue_top.alpha_composite(crop(A.overhang(0, False), 0, 16, T, 4), (0, 0))
    setp(230, ue_top)
    return sheet

def save_preview(sheet, path, scale=2):
    bg = Image.new('RGBA', sheet.size, (255, 0, 255, 255))
    bg.alpha_composite(sheet)
    zoom(bg, scale).save(path)
