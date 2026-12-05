# 흡혈귀의 성 지하 묘지(11~12층) 타일 — 성과 같은 틀, 재질은 축축한 회녹색 막돌·흙빛 판석·뼈
import sys
sys.path.insert(0, '/home/claude/work/vc2')
sys.path.insert(0, '/home/claude/work/vc3')
from px import Pal
import art_castle as CS
from art_castle import R, plinth, _merge, _recolor

_p = dict(CS.PAL)
_p.update({
    # 막돌 (차갑고 축축한 회녹색)
    '0': '#0a0c0b', '1': '#171a18', '2': '#252925', '3': '#353a35', '4': '#495047',
    '5': '#5f665c', '6': '#798074', '7': '#969c8e', '8': '#b4b9a8',
    # 흙빛 판석
    'a': '#141310', 'b': '#1c1a16', 'c': '#26231d', 'd': '#302c24', 'e': '#3b362c', 'f': '#474034',
})
PAL = Pal({k: ('#%02x%02x%02x' % v[:3]) if isinstance(v, tuple) else v for k, v in _p.items()})
# 거미줄 (반투명)
PAL['%'] = (196, 196, 184, 110)
PAL['&'] = (222, 222, 210, 190)
PAL['+'] = (160, 160, 150, 70)

# ───────────────────────── 바닥: 닳고 이가 빠진 흙빛 판석 ─────────────────────────

FLOOR = [
    "feeeeedafeeeeda.",
    "edddddcaeddddcab",
    "eddcddcaedddddca",
    "edddddcaedddddca",
    "edddddcaeddcddca",
    "dddddccaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
    "feeeeedafeeeeeda",
    "edddddcaedddddca",
    "edddddcaedcdddca",
    "edddddcaedddddca",
    "eddddccaedddddca",
    "edddddcaedddddca",
    "dcccccbadccccbba",
    "aaaaaaaaaaaaaaaa",
]
FLOOR = [r.replace('.', 'b') for r in FLOOR]

FLOOR_ALT1 = [
    "feeeeeeeeeeeeda",
    "eddddddddddddcab",
    "edddddcddddddca",
    "edddddddddddddca",
    "eddddddddddcddca",
    "edddddddddddddca",
    "dcccccccccccccba",
    "aaaaaaaaaaaaaaaa",
    "feeeeedafeeeeeda",
    "edddddcaedddddca",
    "eddcddcaedddddca",
    "edddddcaeddddcca",
    "edddddcaedddddca",
    "edddddbaedddddca",
    "dccccbaadcccccba",
    "aaaaaaaaaaaaaaaa",
]
FLOOR_ALT1 = [R(r[:15].ljust(15, 'a'), r[15] if len(r) > 15 else 'a') if len(r) != 16 else r for r in FLOOR_ALT1]

FLOOR_ALT2 = [
    "feeeeedafeeeeeda",
    "edddddcaedddddca",
    "edcdddcaedddddca",
    "edcdddcaeddddcca",
    "eddcddcaedddddca",
    "edddddcaedddddca",
    "edddddcadcccccba",
    "edddddcaaaaaaaaa",
    "eddcddcafeeeeeda",
    "edddddcaedddddca",
    "eddddccaedddddca",
    "edddddcaeddcddca",
    "edddddcaedddddca",
    "edddddcaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
]

# 흩어진 뼈: 넓적다리뼈 하나, 갈비뼈 조각, 손가락뼈 몇 개 (밝은 면 + 바닥 그림자)
BONES_A = [
    "................",
    "................",
    "..MN........K...",
    "..NMLLLLLMN.....",
    "...b.MbbbNM.....",
    ".........bb.....",
    "................",
    "................",
    "................",
    "..........L.....",
    ".........M.L....",
    "........M...L...",
    "...N...Lb....b..",
    "..LMb...b.......",
    "...b............",
    "................",
]
BONES_B = [
    "................",
    "................",
    "...........NM...",
    "..........NMMLb.",
    "..........LN0Lb.",
    "...........LLb..",
    "............b...",
    "................",
    "..M.............",
    "..bN............",
    "....M...........",
    "....bL....MLLLM.",
    "......b...bbbbb.",
    "................",
    "................",
    "................",
]

# 축축한 이끼와 창백한 버섯
MOSS_A = [
    "................",
    ".......I........",
    ".......J........",
    "......XI...NM...",
    ".......I..NMML..",
    ".......H...bLb..",
    "......JI....b...",
    "..HIJIXJIJ......",
    "........J.......",
    "........I.......",
    "................",
    "..NML...........",
    "..bLb...........",
    "...b..........X.",
    "..............IJ",
    "..........HIJIXI",
]
MOSS_B = [
    "................",
    "................",
    "................",
    "................",
    ".........NM.....",
    "........NMML....",
    "........bLMb....",
    ".......XIJbHI...",
    "...........b....",
    "......JI........",
    ".......I........",
    ".......J....NL..",
    ".......I....Lb..",
    ".......H.....b..",
    ".......IX.......",
    "...HIJIXJIH.....",
]

# 묘석 (특수 바닥): 칸마다 한 장씩 박힌 비석, 홈을 파서 칼 / 해골을 새김
def _grave(mark):
    rows = []
    for y in range(16):
        r = ''
        for x in range(16):
            if x == 15 or y == 15:
                ch = 'a'
            elif x == 0 or y == 0:
                ch = '6' if (x + y) < 10 else '5'
            elif x == 14 or y == 14:
                ch = '3'
            elif (x in (2, 12) and 2 <= y <= 12) or (y in (2, 12) and 2 <= x <= 12):
                ch = '3'
            else:
                ch = '5'
            r += ch
        rows.append(r)
    rows = [list(r) for r in rows]
    for (x, y, c) in mark:
        rows[y][x] = c
    # 닳은 귀퉁이와 갈라진 금
    for (x, y, c) in [(14, 0, '4'), (0, 14, '4'), (13, 13, '4'), (1, 1, '7')]:
        rows[y][x] = c
    return [''.join(r) for r in rows]

SWORD = [(7, 3, '3'), (7, 4, '3'), (5, 5, '3'), (6, 5, '3'), (7, 5, '3'), (8, 5, '3'), (9, 5, '3'),
         (7, 6, '3'), (7, 7, '3'), (7, 8, '3'), (7, 9, '3'), (7, 10, '3'), (8, 6, '6'), (8, 7, '6'),
         (8, 8, '6'), (8, 9, '6'), (8, 10, '6'), (10, 5, '6'), (8, 4, '6'), (7, 11, '4'), (10, 9, '4'), (11, 10, '4')]
SKULLMARK = [(6, 4, '3'), (7, 4, '3'), (8, 4, '3'), (5, 5, '3'), (9, 5, '3'), (5, 6, '3'), (9, 6, '3'),
             (6, 6, '2'), (8, 6, '2'), (5, 7, '3'), (7, 7, '2'), (9, 7, '3'), (6, 8, '3'), (8, 8, '3'),
             (4, 10, '3'), (5, 9, '3'), (9, 9, '3'), (10, 10, '3'), (4, 9, '3'), (10, 9, '3'),
             (10, 4, '6'), (10, 5, '6'), (10, 6, '6'), (10, 7, '6'), (9, 8, '6'), (3, 3, '4')]
FLOOR_SP = _grave(SWORD)
FLOOR_SP_ALT = _grave(SKULLMARK)

# ───────────────────────── 계단 (카펫 없이 닳은 돌계단) ─────────────────────────

def _t():  return R('2', '5', '5' * 12, '4', '1')
def _n():  return R('2', '6', '7', '6' * 11, '5', '1')
def _r1(): return R('1', '4', '3' * 12, '3', '1')
def _r2(): return R('1', '3', '2' * 12, '2', '1')
ENTRANCE = [_t(), _n(), _r1(), _r2(), _t(), _n(), _r1(), _r2(), _t(), _n(), _r1(), _r2(), _t(), _n(), _r1(), _r2()]
ENTRANCE[4] = ENTRANCE[4][:9] + '4' + ENTRANCE[4][10:]   # 이 빠진 디딤돌
ENTRANCE[12] = ENTRANCE[12][:4] + '4' + ENTRANCE[12][5:]
EXIT = [
    R('d' * 15, 'a'),
    R('d', '1', '0' * 12, '1', 'a'),
    R('d', '2', '0' * 12, '2', 'a'),
    R('d', '2', '1' * 12, '2', 'a'),
    R('d', '3', '1' * 12, '2', 'a'),
    R('d', '3', '0' * 12, '2', 'a'),
    R('d', '4', '2' * 12, '2', 'a'),
    R('d', '4', '3' * 12, '2', 'a'),
    R('d', '4', '1' * 12, '2', 'a'),
    R('d', '5', '3' * 12, '3', 'a'),
    R('d', '5', '4' * 12, '3', 'a'),
    R('d', '5', '1' * 12, '3', 'a'),
    R('d', '6', '4' * 12, '3', 'a'),
    R('d', '6', '5' * 12, '4', 'a'),
    R('d', '7', '7' * 12, '5', 'a'),
    R('c', 'b' * 14, 'a'),
]

WELL = CS.basin(True)
EMPTY_WELL = CS.basin(False)
PEDESTAL = _recolor(CS.PEDESTAL, {'h': 'L', 'i': 'M', 'j': 'N', 'g': 'K', 'Y': '3', 'v': '2', 'u': '1'})

# ───────────────────────── 벽: 축축한 막돌 세 단 ─────────────────────────

COPING = [
    "6777667577767765",
    "5666556466656654",
    "4555445355545543",
    "2333223233323332",
]
WALL = COPING + [
    "1111111111111111",
    "6651666665166666",
    "4431544343154444",
    "3321433332143333",
    "1121111111112111",
    "6666651666665166",
    "5444431544443154",
    "4333321433332143",
    "1111111111111111",
    "6516666651666666",
    "4315444431544444",
    "1111111111111111",
]
WALL_ALT = COPING + [  # 물이 스민 얼룩, 줄눈의 이끼, 갈라진 돌
    "1111111111111111",
    "6651666665166366",
    "4431544343154344",
    "33214333I2143233",
    "112111111111I111",
    "6666651666665136",
    "5434431544443134",
    "4332321433332123",
    "11I1111111111I11",
    "6516666651666366",
    "4315443431544344",
    "1111111111111111",
]

def _skull(x0, y0, rows, grid):
    for dy, r in enumerate(rows):
        for dx, c in enumerate(r):
            if c != '.':
                grid[y0 + dy][x0 + dx] = c

SKULL5 = [".MNM.", "MNNNM", "N0N0M", "MN0NL", ".KLK."]
SKULL3 = ["MNM", "0N0", "LKL"]

def _niche():
    g = [['.'] * 16 for _ in range(16)]
    # 둥근 감실: 겉돌(밝은 왼쪽, 어두운 오른쪽)과 깊은 안쪽
    shape = {4: (5, 10), 5: (4, 11), 6: (3, 12)}
    for y in range(4, 15):
        lo, hi = shape.get(y, (3, 12))
        for x in range(lo, hi + 1):
            edge = x in (lo, hi) or y == 4
            if edge:
                g[y][x] = '7' if x < 8 else '4'
            else:
                g[y][x] = '0' if y < 9 else '1'
    _skull(5, 8, SKULL5, g)
    for x in range(2, 14):  # 감실 턱
        g[14][x] = '7' if x < 13 else '5'
        g[15][x] = '3'
    g[13][4], g[13][11] = 'L', 'K'  # 굴러다니는 뼛조각
    return [''.join(r) for r in g]
SKULL_NICHE = _niche()

EPITAPH = [  # 닳아 버린 비문 판 (위에 작은 해골 장식)
    "................",
    "................",
    "................",
    "................",
    "......MNM.......",
    "......0N0.......",
    "...7777LKL776...",
    "...7666666665...",
    "...76434344652..",
    "...7666666665 2.".replace(' ', '.')[:16],
    "...76343434652..",
    "...7666666665...",
    "...76434436652..",
    "...7666666665...",
    "...5444444443...",
    "....222222222...",
]
EPITAPH = [r[:16].ljust(16, '.') for r in EPITAPH]

DOORWAY = CS.DOORWAY

# 유골 벽감 (책장 자리): 두 층의 감실에 해골·뼈 다발·유골 단지
def _loculi(alt):
    g = [list(r) for r in WALL]
    cells = [(1, 4, 6, 8), (9, 4, 14, 8), (1, 10, 6, 14), (9, 10, 14, 14)]
    for (x0, y0, x1, y1) in cells:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0 or x == x0:
                    g[y][x] = '1'
                elif y == y1:
                    g[y][x] = '6' if x < x1 else '5'
                else:
                    g[y][x] = '0'
        g[y0 - 1][x0] = '7' if g[y0 - 1][x0] not in '1' else g[y0 - 1][x0]
    contents = [
        [(2, 5, SKULL3), (4, 6, ["LMN", "Kb."])],
        [(10, 5, [".no.", "nozn", "nonm", ".ml."])],
        [(2, 11, ["MNNMM", "LKLLK", "MNNML"])],
        [(10, 11, SKULL3), (12, 11, SKULL3)],
    ]
    if alt:
        contents = [
            [(2, 5, [".no.", "nozn", "nonm", ".ml."])],
            [(10, 5, SKULL3), (12, 6, ["NM", "LK"])],
            [(2, 11, SKULL3), (4, 11, SKULL3)],
            [(10, 12, ["MNNMM", "LKLLK"])],
        ]
    for group in contents:
        for (x0, y0, art) in group:
            for dy, r in enumerate(art):
                for dx, c in enumerate(r):
                    if c != '.':
                        g[y0 + dy][x0 + dx] = c
    return [''.join(r) for r in g]
SHELF_A = _loculi(False)
SHELF_B = _loculi(True)

# ───────────────────────── 문: 성과 같은 뾰족 아치 틀, 문짝은 징을 박고 쇠창살 들창을 낸 묵은 나무 ─────────────────────────

def _crypt_door():
    rows = [list(r) for r in CS.DOOR20]
    for y in range(20):
        for x in range(16):
            if not CS._inner(y, x):
                continue
            c = rows[y][x]
            if c in 'xywq':          # 쇠띠 대신 징 줄
                rows[y][x] = 'y' if (x % 3 == 1) else 'm'
            elif c in 'onzl':
                rows[y][x] = {'o': 'n', 'z': 'n', 'n': 'm', 'l': 'l'}[c]
    # 쇠창살 들창
    for y in range(6, 9):
        for x in range(6, 10):
            rows[y][x] = '9' if x in (7, 8) and y != 6 else ('0' if y > 6 else 'x')
    rows[9][6:10] = list('xxxx')
    return [''.join(r) for r in rows]
DOOR20 = _crypt_door()

def _variant(kind):
    keep = CS.DOOR20
    CS.DOOR20 = DOOR20
    try:
        return CS._door_variant(kind)
    finally:
        CS.DOOR20 = keep
DOORS = {'closed': DOOR20, 'open': _variant('open'), 'locked': _variant('locked'), 'crystal': _variant('crystal')}

PADLOCK = CS.PADLOCK
CRYSTAL_LOCK = CS.CRYSTAL_LOCK
SIDE_LEAF = CS.SIDE_LEAF
SIDE_LEAF_CRYSTAL = CS.SIDE_LEAF_CRYSTAL
MINI_LOCK = CS.MINI_LOCK
THRESHOLD = CS.THRESHOLD
UNLOCKED_EXIT = _merge(WALL, CS.EXIT_ARCH)
LOCKED_EXIT = _merge(WALL, CS._BARS)

# ───────────────────────── 서 있는 것 ─────────────────────────

MOURNER = [  # 두건을 쓰고 고개 숙인 채 손을 모은 애도자 석상 16x26
    "................",
    "................",
    "......5665......",
    ".....567765.....",
    "....5677766 4...".replace(' ', '5'),
    "....567222653...",
    "....56321165 3..".replace(' ', '4'),
    "....5621112543..",
    "....5662226543..",
    "...456677765432.",
    "...456777776532.",
    "...45667N7765432".replace('N', '8')[:16],
    "...456678876543.",
    "...456667665432.",
    "...45667666543 2".replace(' ', '3')[:16],
    "..4566676665432.",
    "..4566576655432.",
    "..4566576654432.",
    "..4565566554432.",
    "..4565565554322.",
    ".45655655543321.",
    ".33444444433221.",
] + plinth(1, 14)
MOURNER = [r[:16].ljust(16, '.') for r in MOURNER]

SARCOPHAGUS = [  # 뚜껑에 해골을 새긴 돌관 16x22
    "................",
    "................",
    "..677777777776..",
    ".67666666666654.",
    ".7665MNM5666543.",
    ".7665020566654 3".replace(' ', '4')[:16],
    ".76656L66666543.",
    ".7666666666654 3".replace(' ', '4')[:16],
    ".55555555555543.",
    ".3333333333333 2".replace(' ', '2')[:16],
    "4777777777777763",
    "4654444444445632",
    "4654555555545632",
    "4654544445545632",
    "4654555555545632",
    "4654444444445632",
    "4655555555555632",
    "4555555555555532",
    "3444444444444421",
    "2333333333333321",
    ".2222222222222 1.".replace(' ', '1')[:16],
    "..1111111111111.",
]
SARCOPHAGUS = [r[:16].ljust(16, '.') for r in SARCOPHAGUS]

SKULLS = [  # 산처럼 쌓인 해골 16x20
    "................",
    "................",
    "................",
    "................",
    "......MNM.......",
    ".....MNNNM......",
    ".....N0N0M......",
    "...MNMN0NLNM....",
    "..MNNNMKLMNNM...",
    "..N0N0MNMN0N0M..",
    "..MN0NLNNNMN0NL.",
    ".MNMKLKN0N0MLKL.",
    ".NNNMLMMN0NLMNM.",
    "MN0N0MLMMNLMN0N0",
    "MMN0NLMN0N0MMN0N",
    "LMLKLKLNMN0NLLKL",
    "KLKKLKKLLKLKKLKK",
    ".KKbKKbKKbKKbKK.",
    "..bb..bb..bb.bb.",
    "................",
]

def web(v):
    """두꺼운 거미줄 커튼 16x24 (반투명 실: + 엷게, % 보통, & 짙게)"""
    a = [
        "&..............&",
        ".%............%.",
        "..%....&.....%..",
        "...%...&....%...",
        "&...%..&...%...&",
        ".%%%%%%&%%%%%%%.",
        "..%....&&...%%..",
        "..%...%&.%..%...",
        "...%.%.&..%%....",
        "%%%%&%%&%%&%%%%%",
        "...%.%.&.%.%....",
        "..%...%&%...%...",
        ".%....&&&....%..",
        "%....%.&.%....%.",
        "&%%%%%%&%%%%%%%&",
        ".+...%.&.%...+..",
        "..+.%..&..%.+...",
        "...%+..&..+%....",
        "..%..+.&.+..%...",
        ".%....+&+....%..",
        "%......&......%.",
        "+......&......+.",
        "+......%......+.",
        "................",
    ]
    if v == 0:
        return a
    return [r[::-1] for r in a]

def torn_web(v):
    a = [
        "................",
        "................",
        "&..............&",
        ".%............%.",
        "..%.........%%..",
        "...%......%%....",
        "&%%%%.....%%%%%&",
        "...%%.......%...",
        "....%.......%...",
        "...%........%...",
        "..%.........%...",
        "............%...",
        "...........%....",
        "..+.........+...",
        "...+.......+....",
        "................",
        "................",
        "................",
    ]
    return a if v == 0 else [r[::-1] for r in a]

# ───────────────────────── 조립에 쓰는 이름들 ─────────────────────────

FLOOR_DECO = _merge(FLOOR, BONES_A)
FLOOR_DECO_ALT = _merge(FLOOR_ALT1, BONES_B)
GRASS = _merge(FLOOR, MOSS_A)
GRASS_ALT = _merge(FLOOR_ALT2, MOSS_B)
EMBERS = _merge(FLOOR, CS.ASH_A)
EMBERS_ALT = _merge(FLOOR_ALT2, CS.ASH_B)

WATER_RIM1, WATER_RIM2 = 's', 'c'
CHASM_FLOOR = CS.CHASM_FLOOR
CHASM_FLOOR_SP = [
    R('5' * 15, 'a'),
    R('3' * 15, 'a'),
    R('2', '1', '2', '2', '1', '1', '2', '1', '2', '2', '1', '2', '1', '2', '1', 'Z'),
    R('Z', '1', 'Z', 'Z', 'Z', '1', 'Z', 'Z', 'Z', 'Z', '1', 'Z', 'Z', 'Z', 'Z', 'Z'),
] + ['Z' * 16] * 12
CHASM_WATER = CS.CHASM_WATER

RIM_END_L = '6653'
RIM_END_R = '5432'
QUOIN_L = '6554' + '1' + '6551' + '6'
QUOIN_R = '4332' + '1' + '4321' + '4'
RIM_V_L = ["6874", "5763", "5663", "5763", "5753", "5763", "5652", "3332"]
RIM_V_R = ["4876", "3765", "3665", "3765", "3575", "3765", "2654", "2333"]
RIM_V_CAP = '3332'
WOOD_V_L, WOOD_V_R, WOOD_V_CAP = CS.WOOD_V_L, CS.WOOD_V_R, CS.WOOD_V_CAP
WOOD_BAND, WOOD_END_L, WOOD_END_R = CS.WOOD_BAND, CS.WOOD_END_L, CS.WOOD_END_R
SHELF_END_L = '6653' + '1' + '6554' + '1' + '6551' + '61'
SHELF_END_R = '5432' + '1' + '4332' + '1' + '4321' + '41'
WOODEN_TOPS = False

WALL_DECO = SKULL_NICHE
WALL_DECO_ALT = EPITAPH
DECO_ALT_ON_ALT = False

STATUE = MOURNER
STATUE_SP = CS.LORDSTATUE
REGION_DECO = SARCOPHAGUS
REGION_DECO_ALT = SKULLS
ALCHEMY = CS.CAULDRON
BARRICADE = CS.BARRICADE
HIGH_GRASS = [web(0), web(1)]
FURROWED = [torn_web(0), torn_web(1)]

# ── 2차: 유골 벽감에 돌 테(상인방·문설주·턱)를 둘러 감실이 또렷이 보이게 ──
def _loculi(alt):
    g = [list(r) for r in WALL]
    cells = [(1, 5, 7, 9), (8, 5, 14, 9), (1, 10, 7, 14), (8, 10, 14, 14)]
    for (x0, y0, x1, y1) in cells:
        for x in range(x0, x1 + 1):
            g[y0][x] = '7' if x < x1 else '5'
            g[y1][x] = '6' if x < x1 else '4'
        for y in range(y0 + 1, y1):
            g[y][x0] = '6'
            g[y][x1] = '3'
            for x in range(x0 + 1, x1):
                g[y][x] = '0' if y == y0 + 1 else '1'
    urn = [".nz.", "nonm", ".ml."]
    bundle = ["MNNMM", "LKLLK", "MNNML"]
    contents = [(2, 6, SKULL3), (5, 7, ["LM", "K."]), (9, 6, urn), (2, 11, bundle), (9, 11, SKULL3), (12, 11, ["no", "nm", "ml"])]
    if alt:
        contents = [(2, 6, urn), (9, 6, SKULL3), (12, 7, ["NM", "LK"]), (2, 11, SKULL3), (5, 11, ["nz", "nm", "ml"]), (9, 12, ["MNNMM", "LKLLK"])]
    for (x0, y0, art) in contents:
        for dy, r in enumerate(art):
            for dx, c in enumerate(r):
                if c != '.':
                    g[y0 + dy][x0 + dx] = c
    return [''.join(r) for r in g]
SHELF_A = _loculi(False)
SHELF_B = _loculi(True)
