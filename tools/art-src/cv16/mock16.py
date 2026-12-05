# 원작 타일 이어 붙이기 규칙(DungeonTileSheet·Terrain/Walls tilemap)을 옮겨 와서, 시트로 작은 방을 그려 봄
import random
from PIL import Image

T = dict(
    CHASM=0, EMPTY=1, GRASS=2, EMPTY_WELL=3, WALL=4, DOOR=5, OPEN_DOOR=6, ENTRANCE=7, EXIT=8, EMBERS=9,
    LOCKED_DOOR=10, PEDESTAL=11, WALL_DECO=12, BARRICADE=13, EMPTY_SP=14, HIGH_GRASS=15, FURROWED_GRASS=30,
    SECRET_DOOR=16, SECRET_TRAP=17, TRAP=18, INACTIVE_TRAP=19, EMPTY_DECO=20, LOCKED_EXIT=21, UNLOCKED_EXIT=22,
    WELL=24, BOOKSHELF=27, ALCHEMY=28, WATER=29, STATUE=25, STATUE_SP=26, CRYSTAL_DOOR=31,
    REGION_DECO=33, REGION_DECO_ALT=34,
)
G = T
CH = {
    '#': 'WALL', 'D': 'WALL_DECO', 'B': 'BOOKSHELF', '.': 'EMPTY', ',': 'EMPTY_DECO', '_': 'EMPTY_SP',
    '"': 'GRASS', 'T': 'HIGH_GRASS', 't': 'FURROWED_GRASS', '~': 'WATER', '+': 'DOOR', "'": 'OPEN_DOOR',
    'L': 'LOCKED_DOOR', 'c': 'CRYSTAL_DOOR', 'S': 'STATUE', 's': 'STATUE_SP', 'R': 'REGION_DECO',
    'r': 'REGION_DECO_ALT', '<': 'ENTRANCE', '>': 'EXIT', 'P': 'PEDESTAL', 'W': 'WELL', 'w': 'EMPTY_WELL',
    'A': 'ALCHEMY', 'X': 'BARRICADE', ' ': 'CHASM', 'e': 'EMBERS',
}

FLOOR = 0; FLOOR_DECO = 1; GRASS = 2; EMBERS = 3; FLOOR_SP = 4
FLOOR_ALT_1 = 6; FLOOR_DECO_ALT = 7; GRASS_ALT = 8; EMBERS_ALT = 9; FLOOR_SP_ALT = 10; FLOOR_ALT_2 = 12
ENTRANCE = 16; EXIT = 17; WELL = 18; EMPTY_WELL = 19; PEDESTAL = 20
CHASM = 24; CHASM_FLOOR = 25; CHASM_FLOOR_SP = 26; CHASM_WALL = 27; CHASM_WATER = 28
WATER = 32
RAISED_WALL = 80; RAISED_WALL_DECO = 84; RAISED_WALL_DOOR = 88; RAISED_WALL_BOOKSHELF = 92
RAISED_WALL_ALT = 96; RAISED_WALL_DECO_ALT = 100; RAISED_WALL_BOOKSHELF_ALT = 108
RAISED_DOOR = 112; RAISED_DOOR_OPEN = 113; RAISED_DOOR_LOCKED = 114; RAISED_DOOR_CRYSTAL = 115; RAISED_DOOR_SIDEWAYS = 116
RAISED_ALCHEMY = 120; RAISED_BARRICADE = 121; RAISED_HIGH_GRASS = 122; RAISED_FURROWED = 123
RAISED_HIGH_GRASS_ALT = 125; RAISED_FURROWED_ALT = 126; RAISED_STATUE = 128; RAISED_STATUE_SP = 129
RAISED_REGION_DECO = 130; RAISED_REGION_DECO_ALT = 131
WALL_INTERNAL = 144; WALL_INTERNAL_WOODEN = 176
WALL_OVERHANG = 192; WALL_OVERHANG_WOODEN = 200
DOOR_SIDEWAYS_OVERHANG = 208; DOOR_SIDEWAYS_OVERHANG_CLOSED = 212; DOOR_SIDEWAYS_OVERHANG_LOCKED = 216; DOOR_SIDEWAYS_OVERHANG_CRYSTAL = 220
DOOR_OVERHANG = 224; DOOR_OVERHANG_OPEN = 225; DOOR_OVERHANG_CRYSTAL = 226
DOOR_SIDEWAYS = 227; DOOR_SIDEWAYS_LOCKED = 228; DOOR_SIDEWAYS_CRYSTAL = 229
ALCHEMY_OVERHANG = 232; BARRICADE_OVERHANG = 233; HIGH_GRASS_OVERHANG = 234; FURROWED_OVERHANG = 235
HIGH_GRASS_OVERHANG_ALT = 237; FURROWED_OVERHANG_ALT = 238
STATUE_OVERHANG = 240; STATUE_SP_OVERHANG = 241; REGION_DECO_OVERHANG = 242; REGION_DECO_ALT_OVERHANG = 243

direct = {G['EMPTY']: FLOOR, G['GRASS']: GRASS, G['EMPTY_WELL']: EMPTY_WELL, G['ENTRANCE']: ENTRANCE, G['EXIT']: EXIT,
          G['EMBERS']: EMBERS, G['PEDESTAL']: PEDESTAL, G['EMPTY_SP']: FLOOR_SP, G['EMPTY_DECO']: FLOOR_DECO, G['WELL']: WELL}
alts = {FLOOR: ([52.5, 5], [FLOOR_ALT_1, FLOOR_ALT_2]), GRASS: ([50], [GRASS_ALT]), EMBERS: ([50], [EMBERS_ALT]),
        FLOOR_SP: ([50], [FLOOR_SP_ALT]), FLOOR_DECO: ([50], [FLOOR_DECO_ALT]),
        RAISED_WALL: ([50], [RAISED_WALL_ALT]), RAISED_WALL_DECO: ([50], [RAISED_WALL_DECO_ALT]),
        RAISED_WALL_BOOKSHELF: ([50], [RAISED_WALL_BOOKSHELF_ALT]),
        RAISED_HIGH_GRASS: ([50], [RAISED_HIGH_GRASS_ALT]), RAISED_FURROWED: ([50], [RAISED_FURROWED_ALT]),
        HIGH_GRASS_OVERHANG: ([50], [HIGH_GRASS_OVERHANG_ALT]), FURROWED_OVERHANG: ([50], [FURROWED_OVERHANG_ALT])}
wallSt = {G['WALL'], G['WALL_DECO'], G['SECRET_DOOR'], G['LOCKED_EXIT'], G['UNLOCKED_EXIT'], G['BOOKSHELF'], -1}
doorT = {G['DOOR'], G['LOCKED_DOOR'], G['CRYSTAL_DOOR'], G['OPEN_DOOR']}
waterSt = {G[k] for k in ['EMPTY', 'GRASS', 'EMPTY_WELL', 'ENTRANCE', 'EXIT', 'EMBERS', 'BARRICADE', 'HIGH_GRASS',
                          'FURROWED_GRASS', 'TRAP', 'EMPTY_DECO', 'WELL', 'STATUE', 'REGION_DECO', 'ALCHEMY',
                          'DOOR', 'OPEN_DOOR', 'LOCKED_DOOR', 'CRYSTAL_DOOR']}
chasmSt = {}
for k in ['EMPTY', 'GRASS', 'EMBERS', 'EMPTY_WELL', 'HIGH_GRASS', 'FURROWED_GRASS', 'EMPTY_DECO', 'WELL', 'STATUE',
          'REGION_DECO', 'BOOKSHELF', 'BARRICADE', 'PEDESTAL']:
    chasmSt[G[k]] = CHASM_FLOOR
chasmSt[G['EMPTY_SP']] = CHASM_FLOOR_SP; chasmSt[G['STATUE_SP']] = CHASM_FLOOR_SP
for k in ['WALL', 'DOOR', 'OPEN_DOOR', 'LOCKED_DOOR', 'WALL_DECO']:
    chasmSt[G[k]] = CHASM_WALL
chasmSt[G['WATER']] = CHASM_WATER

def render(rows, sheet_path, water_path, scale=3, seed=3, TS=24, carpet=True, water_k=1):
    rng = random.Random(seed)
    sheet = Image.open(sheet_path).convert('RGBA')
    water = Image.open(water_path).convert('RGBA')
    k = TS / (16.0 * water_k)
    if abs(k - 1) > 1e-6:
        water = water.resize((int(round(water.width * k)), int(round(water.height * k))), Image.NEAREST)
    h = len(rows); w = max(len(r) for r in rows)
    m = []
    for r in rows:
        r = r.ljust(w, '#')
        m.extend(G[CH[c]] for c in r)
    var = [rng.randint(0, 99) for _ in m]
    size = w * h

    def at(p):
        return m[p] if 0 <= p < size else -1

    def tile(i):
        return sheet.crop(((i % 16) * TS, (i // 16) * TS, (i % 16) * TS + TS, (i // 16) * TS + TS))

    def pcol(p):
        return 0 if var[p] < 50 else 1 if var[p] < 75 else 2

    def withAlts(v, p):
        if v in alts:
            ch, al = alts[v]
            for i in range(len(ch)):
                if var[p] < ch[i]:
                    v = al[i]
        return v

    FR = [None, 138, 139, 140, 141, 142, 143, 247, 248, 249, 250, 251, 252, 253, 254, 255]
    def src(q, vertical_above=False):
        tq = at(q)
        if tq in (G['WALL_DECO'], G['REGION_DECO'], G['REGION_DECO_ALT']): return True
        if vertical_above and tq in (G['WALL'], G['SECRET_DOOR']):
            return at(q - 1) == G['WALL_DECO'] or at(q + 1) == G['WALL_DECO']
        return False
    def terrain(p):
        t = m[p]
        if t == G['EMPTY']:
            b = 0
            if src(p - w, True): b |= 1
            if (p + 1) % w and src(p + 1): b |= 2
            if src(p + w): b |= 4
            if p % w and src(p - 1): b |= 8
            if b: return FR[b]
            near = any(at(p + dy * w + dx) in (G['WALL_DECO'], G['REGION_DECO'], G['REGION_DECO_ALT'])
                       for dy in range(-2, 3) for dx in range(-2, 3) if 0 <= p % w + dx < w)
            v = var[p]
            if near: return 12 if v < 25 else 6 if v < 62 else 0
            return 6 if v < 50 else 0
        if t == G['EMPTY_SP'] and carpet:
            b = 0
            if at(p - w) != G['EMPTY_SP']: b |= 1
            if (p + 1) % w == 0 or at(p + 1) != G['EMPTY_SP']: b |= 2
            if at(p + w) != G['EMPTY_SP']: b |= 4
            if p % w == 0 or at(p - 1) != G['EMPTY_SP']: b |= 8
            if b:
                return 131 + b if b <= 12 else 231 + b
        if t in direct:
            return withAlts(direct[t], p)
        if t == G['WATER']:
            r = WATER
            if at(p - w) in waterSt: r += 1
            if at(p + 1) in waterSt and (p + 1) % w: r += 2
            if at(p + w) in waterSt: r += 4
            if at(p - 1) in waterSt and p % w: r += 8
            return r
        if t == G['CHASM']:
            return chasmSt.get(at(p - w), CHASM)
        if t in doorT:
            above = at(p - w)
            if above in wallSt: return RAISED_DOOR_SIDEWAYS
            return {G['DOOR']: RAISED_DOOR, G['OPEN_DOOR']: RAISED_DOOR_OPEN, G['LOCKED_DOOR']: RAISED_DOOR_LOCKED,
                    G['CRYSTAL_DOOR']: RAISED_DOOR_CRYSTAL}[t]
        if t in wallSt:
            below = at(p + w)
            right = at(p + 1) if (p + 1) % w else -1
            left = at(p - 1) if p % w else -1
            if below == -1 or below in wallSt: return -1
            if below in doorT: res = RAISED_WALL_DOOR
            elif t in (G['WALL'], G['SECRET_DOOR']):
                l = left == G['WALL_DECO']; r = right == G['WALL_DECO']
                if l or r: return 106 if (l and r) else 104 if l else 105
                x0 = p % w
                dd = min([d for d in range(1, 5) if (x0 - d >= 0 and at(p - d) == G['WALL_DECO']) or (x0 + d < w and at(p + d) == G['WALL_DECO'])] or [99])
                r0 = 96 if dd <= 2 else 80
                if right not in wallSt: r0 += 1
                if left not in wallSt: r0 += 2
                return r0
            elif t == G['WALL_DECO']: res = RAISED_WALL_DECO
            elif t == G['BOOKSHELF']: res = RAISED_WALL_BOOKSHELF
            else: return -1
            res = withAlts(res, p)
            if right not in wallSt: res += 1
            if left not in wallSt: res += 2
            return res
        if t in (G['REGION_DECO'], G['REGION_DECO_ALT']):
            return 132 + 2 * pcol(p) + var[p] % 2
        return {G['STATUE']: RAISED_STATUE, G['STATUE_SP']: RAISED_STATUE_SP, G['ALCHEMY']: RAISED_ALCHEMY,
                G['BARRICADE']: RAISED_BARRICADE,
                G['HIGH_GRASS']: withAlts(RAISED_HIGH_GRASS, p), G['FURROWED_GRASS']: withAlts(RAISED_FURROWED, p)}.get(t, -1)

    def walls(p):
        t = m[p]
        below = at(p + w) if p + w < size else -1
        if t in wallSt:
            if p + w < size and below not in wallSt:
                if below == G['DOOR']: return DOOR_SIDEWAYS
                if below == G['LOCKED_DOOR']: return DOOR_SIDEWAYS_LOCKED
                if below == G['CRYSTAL_DOOR']: return DOOR_SIDEWAYS_CRYSTAL
                if below == G['OPEN_DOOR']: return -1
            else:
                right = at(p + 1) if (p + 1) % w else -1
                rb = at(p + 1 + w) if (p + 1) % w and p + w < size else -1
                bl = below if p + w < size else -1
                lb = at(p - 1 + w) if p % w and p + w < size else -1
                left = at(p - 1) if p % w else -1
                res = WALL_INTERNAL_WOODEN if (t == G['BOOKSHELF'] or bl == G['BOOKSHELF']) else (WALL_INTERNAL + 16 if t == G['WALL_DECO'] else WALL_INTERNAL)
                if right not in wallSt: res += 1
                if rb not in wallSt: res += 2
                if lb not in wallSt: res += 4
                if left not in wallSt: res += 8
                return res
        if p + w < size and below in wallSt:
            rb = at(p + 1 + w) if (p + 1) % w else -1
            lb = at(p - 1 + w) if p % w else -1
            if t == G['OPEN_DOOR']: v = DOOR_SIDEWAYS_OVERHANG
            elif t == G['DOOR']: v = DOOR_SIDEWAYS_OVERHANG_CLOSED
            elif t == G['LOCKED_DOOR']: v = DOOR_SIDEWAYS_OVERHANG_LOCKED
            elif t == G['CRYSTAL_DOOR']: v = DOOR_SIDEWAYS_OVERHANG_CRYSTAL
            elif below == G['WALL_DECO']: v = WALL_OVERHANG + 4
            elif below == G['BOOKSHELF']: v = WALL_OVERHANG_WOODEN
            else: v = WALL_OVERHANG
            if rb not in wallSt: v += 1
            if lb not in wallSt: v += 2
            return v
        if p + w < size:
            b = below
            if b in (G['DOOR'], G['LOCKED_DOOR']): return DOOR_OVERHANG
            if b == G['OPEN_DOOR']: return DOOR_OVERHANG_OPEN
            if b == G['CRYSTAL_DOOR']: return DOOR_OVERHANG_CRYSTAL
            if b in (G['REGION_DECO'], G['REGION_DECO_ALT']): return 244 + pcol(p + w)
            return {G['STATUE']: STATUE_OVERHANG, G['STATUE_SP']: STATUE_SP_OVERHANG,
                    G['ALCHEMY']: ALCHEMY_OVERHANG, G['BARRICADE']: BARRICADE_OVERHANG,
                    G['HIGH_GRASS']: withAlts(HIGH_GRASS_OVERHANG, p + w),
                    G['FURROWED_GRASS']: withAlts(FURROWED_OVERHANG, p + w)}.get(b, -1)
        return -1

    out = Image.new('RGBA', (w * TS, h * TS), (0, 0, 0, 255))
    for y in range(0, h * TS, water.height):
        for x in range(0, w * TS, water.width):
            out.alpha_composite(water, (x, y))
    for p in range(size):
        v = terrain(p)
        if v >= 0:
            out.alpha_composite(tile(v), ((p % w) * TS, (p // w) * TS))
        elif m[p] in wallSt:
            out.alpha_composite(Image.new('RGBA', (TS, TS), (0, 0, 0, 255)), ((p % w) * TS, (p // w) * TS))
    for p in range(size):
        v = walls(p)
        if v >= 0:
            out.alpha_composite(tile(v), ((p % w) * TS, (p // w) * TS))
    return out.resize((out.width * scale, out.height * scale), Image.NEAREST)

ROOM = [
    "######################",
    "######################",
    "##DD####B###D###+###D##",
    "##..___..,..<...._..##",
    "##.._S_.......T.._..##",
    "##..___..T..R..TT...##",
    "#D..S.s..~~~...Tt..#D##",
    "##.......~~~~.\"\"\".r..'.",
    "##..A.X..~~~..\"\".....##",
    "##...........P.......##",
    "####D####L#####'##B####",
    "######################",
]

if __name__ == '__main__':
    import sys
    sheet = sys.argv[1] if len(sys.argv) > 1 else 'tiles_vampire_castle.png'
    water = sys.argv[2] if len(sys.argv) > 2 else 'water_blood.png'
    out = sys.argv[3] if len(sys.argv) > 3 else 'mock.png'
    render(ROOM, sheet, water, 3).save(out)
