# 원작 타일 시트 배치(DungeonTileSheet)에 새 그림을 끼워 시트를 만듦
import sys
sys.path.insert(0, '/home/claude/work/vc2')
sys.path.insert(0, '/home/claude/work/vc3')
from PIL import Image
from px import img, blank, solid, crop, zoom

P = None

def C(ch):
    return P[ch]

def paint(im, x, y, ch):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), C(ch))

def overlay(im, rows, ox=0, oy=0):
    out = im.copy()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            paint(out, ox + x, oy + y, ch)
    return out

def check(name, rows, w=16):
    for i, r in enumerate(rows):
        assert len(r) == w, '%s row %d has %d: %r' % (name, i, len(r), r)
        for ch in r:
            assert ch in '.~= ' or ch in P, '%s row %d: no colour %r' % (name, i, ch)

def tile(rows):
    check('tile', rows)
    return img([r.replace('~', '.').replace('=', '.') for r in rows], P)

def over_floor(floor, rows):
    out = floor.copy()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '~':
                out.putpixel((x, y), (0, 0, 0, 0))
            elif ch == '=':
                out.putpixel((x, y), (0, 0, 0, 90))
            elif ch not in '. ':
                out.putpixel((x, y), C(ch))
    return out

# ───── 갓돌 띠 ─────

def hrim(A, open_l=False, open_r=False):
    im = tile(A.COPING + ['.' * 16] * 12).crop((0, 0, 16, 4))
    if open_l:
        for y, ch in enumerate(A.RIM_END_L):
            paint(im, 0, y, ch)
    if open_r:
        for y, ch in enumerate(A.RIM_END_R):
            paint(im, 15, y, ch)
    return im

def vrim(A, side, cut=None, wooden=False):
    """세로 갓돌 (폭 4). side 'l'은 왼쪽 가장자리, 'r'은 오른쪽"""
    s = blank(4, 16)
    block = (A.WOOD_V_L if side == 'l' else A.WOOD_V_R) if wooden else (A.RIM_V_L if side == 'l' else A.RIM_V_R)
    end = 16 if cut is None else cut + 1
    for y in range(end):
        for x in range(4):
            paint(s, x, y, block[y % len(block)][x])
    if cut is not None:
        cap = A.WOOD_V_CAP if wooden else A.RIM_V_CAP
        for x in range(4):
            paint(s, x, cut, cap[x if side == 'l' else 3 - x])
    return s

def internal(A, bits, wooden=False):
    im = solid((0, 0, 0, 255))
    if bits & 1 or bits & 2:
        im.paste(vrim(A, 'r', None if bits & 2 else 11, wooden), (12, 0))
        if not bits & 2:
            for y in range(12, 16):
                for x in range(12, 16):
                    im.putpixel((x, y), (0, 0, 0, 255))
    if bits & 8 or bits & 4:
        im.paste(vrim(A, 'l', None if bits & 4 else 11, wooden), (0, 0))
        if not bits & 4:
            for y in range(12, 16):
                for x in range(0, 4):
                    im.putpixel((x, y), (0, 0, 0, 255))
    return im

def overhang(A, bits, wooden=False):
    im = blank()
    if wooden:
        band = tile(A.WOOD_BAND + ['.' * 16] * 12).crop((0, 0, 16, 4))
        if bits & 1:
            for y, ch in enumerate(A.WOOD_END_R): paint(band, 15, y, ch)
        if bits & 2:
            for y, ch in enumerate(A.WOOD_END_L): paint(band, 0, y, ch)
    else:
        band = hrim(A, open_l=bool(bits & 2), open_r=bool(bits & 1))
    im.alpha_composite(band, (0, 8))
    for y in range(12, 16):
        for x in range(16):
            im.putpixel((x, y), (0, 0, 0, 255))
    if bits & 1:
        im.paste(crop(vrim(A, 'r', wooden=wooden), 0, 4, 4, 4), (12, 12))
    if bits & 2:
        im.paste(crop(vrim(A, 'l', wooden=wooden), 0, 4, 4, 4), (0, 12))
    return im

# ───── 벽면 ─────

def face(A, rows, open_l, open_r, kind='stone'):
    rows = [list(r) for r in rows]
    if kind == 'stone':
        if open_l:
            for y, ch in enumerate(A.RIM_END_L): rows[y][0] = ch
            for y in range(5, 15):
                if rows[y][0] not in '01': rows[y][0] = A.QUOIN_L[y - 5]
        if open_r:
            for y, ch in enumerate(A.RIM_END_R): rows[y][15] = ch
            for y in range(5, 15):
                if rows[y][15] not in '01': rows[y][15] = A.QUOIN_R[y - 5]
    else:
        if open_l:
            for y, ch in enumerate(A.SHELF_END_L): rows[y][0] = ch
        if open_r:
            for y, ch in enumerate(A.SHELF_END_R): rows[y][15] = ch
    return tile([''.join(r) for r in rows])

def merge(base, top):
    """'.'이 아닌 칸만 덮어쓴 행"""
    out = []
    for b, t in zip(base, top):
        out.append(''.join(tc if tc not in '. ' else bc for bc, tc in zip(b, t)))
    return out

# ───── 물건 ─────

def split_object(obj, floor):
    H = obj.height
    raised = floor.copy()
    raised.alpha_composite(crop(obj, 0, H - 16, 16, 16), (0, 0))
    oh = blank()
    top = H - 16
    if top > 0:
        oh.alpha_composite(crop(obj, 0, 0, 16, top), (0, 16 - top))
    flat = floor.copy()
    sq = obj
    if H > 16:
        drop = H - 16
        step = H / float(drop + 1)
        rm = set(int(step * (k + 1)) for k in range(drop))
        keep = [y for y in range(H) if y not in rm][:16]
        sq = blank(16, len(keep))
        for ny, y in enumerate(keep):
            sq.alpha_composite(crop(obj, 0, y, 16, 1), (0, ny))
    flat.alpha_composite(sq, (0, 16 - sq.height))
    return raised, oh, flat

def object_tiles(rows, floor, holes=False):
    check('object', rows)
    obj = img([r.replace('~', '.').replace('=', '.') for r in rows], P)
    raised, oh, flat = split_object(obj, floor)
    if holes:
        H = len(rows)
        for y in range(H):
            for x in range(16):
                ch = rows[y][x]
                if ch not in '~=':
                    continue
                col = (0, 0, 0, 0) if ch == '~' else (0, 0, 0, 90)
                ty = y - (H - 16)
                if 0 <= ty < 16:
                    if ch == '~': raised.putpixel((x, ty), col)
                    else:
                        p = raised.getpixel((x, ty))
                        raised.putpixel((x, ty), (p[0] // 2, p[1] // 2, p[2] // 2, 255) if p[3] else col)
                oy = 16 - (H - 16) + y
                if y < H - 16 and 0 <= oy < 16:
                    oh.putpixel((x, oy), col)
        flat = floor.copy()
        top = [r for r in rows[:14]]
        for y, r in enumerate(top):
            for x, ch in enumerate(r):
                if ch == '~': flat.putpixel((x, y + 2), (0, 0, 0, 0))
                elif ch == '=': flat.putpixel((x, y + 2), (0, 0, 0, 90))
                elif ch != '.': flat.putpixel((x, y + 2), C(ch))
    return raised, oh, flat

# ───── 물가 ─────

CITY = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_city.png'

def city_tile(i):
    im = Image.open(CITY).convert('RGBA')
    return crop(im, (i % 16) * 16, (i // 16) * 16, 16, 16)

def water_edge(i, floor, rim1, rim2):
    m = city_tile(i)
    mp = m.load()
    im = blank()
    solid_px = [[mp[x, y][3] > 0 for x in range(16)] for y in range(16)]
    def near(x, y, d):
        for dy in range(-d, d + 1):
            for dx in range(-d, d + 1):
                if abs(dx) + abs(dy) > d:
                    continue
                X, Y = x + dx, y + dy
                if 0 <= X < 16 and 0 <= Y < 16 and not solid_px[Y][X]:
                    return True
        return False
    fp = floor.load()
    for y in range(16):
        for x in range(16):
            if not solid_px[y][x]:
                continue
            if near(x, y, 1): im.putpixel((x, y), C(rim1))
            elif near(x, y, 2): im.putpixel((x, y), C(rim2))
            else: im.putpixel((x, y), fp[x, y])
    return im

# ───── 시트 ─────

def build(A):
    global P
    P = A.PAL
    sheet = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    def setp(i, im):
        assert im.size == (16, 16), (i, im.size)
        sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))

    F = [tile(A.FLOOR), tile(A.FLOOR_ALT1), tile(A.FLOOR_ALT2)]
    floor = F[0]
    black = solid((0, 0, 0, 255))

    setp(0, F[0]); setp(6, F[1]); setp(12, F[2])
    setp(1, tile(A.FLOOR_DECO))
    setp(7, tile(A.FLOOR_DECO_ALT))
    setp(2, tile(A.GRASS)); setp(8, tile(A.GRASS_ALT))
    setp(3, tile(A.EMBERS)); setp(9, tile(A.EMBERS_ALT))
    setp(4, tile(A.FLOOR_SP)); setp(10, tile(A.FLOOR_SP_ALT))
    setp(16, tile(A.ENTRANCE)); setp(22, tile(A.ENTRANCE))
    setp(17, tile(A.EXIT))
    setp(18, over_floor(floor, A.WELL))
    setp(19, over_floor(floor, A.EMPTY_WELL))
    setp(20, over_floor(floor, A.PEDESTAL))

    # 낭떠러지
    setp(24, black)
    setp(25, tile(A.CHASM_FLOOR))
    setp(26, tile(A.CHASM_FLOOR_SP))
    cw = tile(A.WALL)
    for y in range(16):
        for x in range(16):
            p = cw.getpixel((x, y))
            k = 0.9 - y * 0.075
            cw.putpixel((x, y), (0, 0, 0, 255) if k <= 0 else (int(p[0] * k), int(p[1] * k), int(p[2] * k), 255))
    setp(27, cw)
    setp(28, tile(A.CHASM_WATER))

    # 물가
    setp(32, blank())
    for k in range(1, 16):
        setp(32 + k, water_edge(32 + k, floor, A.WATER_RIM1, A.WATER_RIM2))

    # 벽면
    walls = {
        'wall': A.WALL, 'wall_alt': A.WALL_ALT,
        'deco': merge(A.WALL, A.WALL_DECO), 'deco_alt': merge(A.WALL_ALT if A.DECO_ALT_ON_ALT else A.WALL, A.WALL_DECO_ALT),
        'door': merge(A.WALL, A.DOORWAY),
    }
    for v in range(4):
        ol, orr = bool(v & 2), bool(v & 1)
        setp(80 + v, face(A, walls['wall'], ol, orr))
        setp(84 + v, face(A, walls['deco'], ol, orr))
        setp(88 + v, face(A, walls['door'], ol, orr))
        setp(92 + v, face(A, A.SHELF_A, ol, orr, 'shelf'))
        setp(96 + v, face(A, walls['wall_alt'], ol, orr))
        setp(100 + v, face(A, walls['deco_alt'], ol, orr))
        setp(104 + v, face(A, walls['door'], ol, orr))
        setp(108 + v, face(A, A.SHELF_B, ol, orr, 'shelf'))

    # 납작한 벽·문 (정보 창 그림)
    setp(48, face(A, walls['wall'], False, False))
    setp(49, face(A, walls['deco'], False, False))
    setp(50, face(A, A.SHELF_A, False, False, 'shelf'))
    setp(52, face(A, walls['wall_alt'], False, False))
    setp(53, face(A, walls['deco_alt'], False, False))
    setp(54, face(A, A.SHELF_B, False, False, 'shelf'))
    # 문 그림은 20줄: 위 4줄은 윗칸(문 위 겹침), 아래 16줄은 문 칸 (빈 곳은 검게)
    def door_cell(rows):
        return tile([r.replace('.', 'Z') for r in rows[4:20]])
    def door_top(rows):
        return tile(['.' * 16] * 12 + rows[0:4])
    closed, opened, locked, crystal = (door_cell(A.DOORS[k]) for k in ('closed', 'open', 'locked', 'crystal'))
    setp(56, closed); setp(57, opened); setp(58, locked); setp(59, crystal)
    setp(60, tile(A.UNLOCKED_EXIT)); setp(61, tile(A.LOCKED_EXIT))

    # 문
    setp(112, closed); setp(113, opened); setp(114, locked); setp(115, crystal)
    setp(116, over_floor(floor, A.THRESHOLD + ['.' * 16] * 13))

    # 물건
    objs = [
        (A.ALCHEMY, 64, 120, 232, True),
        (A.BARRICADE, 65, 121, 233, False),
        (A.HIGH_GRASS[0], 66, 122, 234, False),
        (A.FURROWED[0], 67, 123, 235, False),
        (A.HIGH_GRASS[1], 69, 125, 237, False),
        (A.FURROWED[1], 70, 126, 238, False),
        (A.STATUE, 72, 128, 240, False),
        (A.STATUE_SP, 73, 129, 241, False),
        (A.REGION_DECO, 74, 130, 242, False),
        (A.REGION_DECO_ALT, 75, 131, 243, False),
    ]
    for (rows, fi, ri, oi, holes) in objs:
        raised, oh, flat = object_tiles(rows, floor, holes)
        setp(fi, flat); setp(ri, raised); setp(oi, oh)

    # 벽 윗면
    for b in range(16):
        setp(144 + b, internal(A, b))
        setp(160 + b, internal(A, b))
        setp(176 + b, internal(A, b, wooden=A.WOODEN_TOPS))

    # 벽 위 겹침 + 옆으로 선 문
    leaf = tile([r + '.' * 10 for r in A.SIDE_LEAF] + ['.' * 16] * 2).crop((0, 0, 6, 14))
    leaf_c = tile([r + '.' * 10 for r in A.SIDE_LEAF_CRYSTAL] + ['.' * 16] * 2).crop((0, 0, 6, 14))
    for b in range(4):
        setp(192 + b, overhang(A, b))
        setp(196 + b, overhang(A, b))
        setp(200 + b, overhang(A, b, wooden=A.WOODEN_TOPS))
        base = overhang(A, b)
        o = base.copy()
        for y in range(0, 5):
            paint(o, 5, y, A.SIDE_LEAF[0][0]); paint(o, 10, y, A.SIDE_LEAF[1][5])
        setp(208 + b, o)
        for (k, kind) in [(212, 'closed'), (216, 'locked'), (220, 'crystal')]:
            o = base.copy()
            o.alpha_composite(crop(leaf_c if kind == 'crystal' else leaf, 0, 9, 6, 5), (5, 0))
            if kind == 'locked':
                o = overlay(o, A.MINI_LOCK[1:], 6, 0)
            setp(k + b, o)

    # 문 위 겹침
    setp(224, door_top(A.DOORS['closed'])); setp(225, door_top(A.DOORS['open'])); setp(226, door_top(A.DOORS['crystal']))
    for (k, kind) in [(227, 'closed'), (228, 'locked'), (229, 'crystal')]:
        o = blank()
        o.alpha_composite(crop(leaf_c if kind == 'crystal' else leaf, 0, 0, 6, 9), (5, 7))
        if kind == 'locked':
            o = overlay(o, A.MINI_LOCK, 6, 10)
        setp(k, o)
    ue = blank()
    ue.alpha_composite(hrim(A).crop((0, 0, 16, 2)), (0, 0))
    setp(230, ue)
    return sheet

def save_preview(sheet, path, scale=3):
    bg = Image.new('RGBA', sheet.size, (255, 0, 255, 255))
    bg.alpha_composite(sheet)
    zoom(bg, scale).save(path)
