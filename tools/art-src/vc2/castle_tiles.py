# 흡혈귀의 성 타일 (13~15층) — 원작 타일 배치(DungeonTileSheet)를 그대로 따르고 그림은 새로 찍음
#  - 바닥: 엇갈려 깐 큰 판석, 진홍 카펫(특수 바닥), 장미 꽃잎(풀), 가시 장미 덤불(긴 풀)
#  - 벽: 보랏빛 마름돌 + 갓돌, 장식 벽은 스테인드글라스 창과 태피스트리
#  - 문: 뾰족 아치의 검은 참나무 문, 계단, 갑옷 석상, 가고일, 흉상, 부러진 기둥
import sys
from PIL import Image
from px import *
from castle_pal import CASTLE as P

def C(ch):
    return P[ch]

def use_palette(p):
    global P
    P = p

def paint(im, x, y, ch):
    if ch in '. ':
        return
    put(im, x, y, C(ch))

def overlay(im, rows, ox=0, oy=0):
    """ASCII 덮어 그리기 ('.'는 그대로 둠)"""
    out = im.copy()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            paint(out, ox + x, oy + y, ch)
    return out

# ───────────────────────── 바닥 ─────────────────────────

def flagstones(ja=4, jb=12, tone=None):
    """엇갈려 깐 판석: 위 줄(0~7) 이음매 x=ja, 아래 줄(8~15) 이음매 x=jb"""
    im = blank()
    for y in range(16):
        A = y < 8
        ry = y % 8
        j = ja if A else jb
        for x in range(16):
            if ry == 0 or x == j:
                ch = 'b'
            elif ry == 1 and x != (j + 1) % 16:
                ch = 'e'
            elif x == (j + 1) % 16:
                ch = 'e' if ry < 6 else 'd'
            elif ry == 7:
                ch = 'c'
            elif x == (j - 1) % 16:
                ch = 'c' if ry > 2 else 'd'
            else:
                ch = 'd'
            paint(im, x, y, ch)
    return im

def floor_tile(v):
    seams = [(4, 12), (10, 1), (7, 14)][v]
    im = flagstones(*seams)
    if v == 0:
        for (x, y, ch) in [(9, 4, 'c'), (10, 4, 'c'), (1, 12, 'c'), (14, 13, 'e')]:
            paint(im, x, y, ch)
    elif v == 1:
        for (x, y, ch) in [(5, 3, 'c'), (13, 11, 'c'), (14, 11, 'c'), (6, 13, 'e')]:
            paint(im, x, y, ch)
    elif v == 2:
        # 핏물이 빠지던 쇠 배수구
        im = overlay(im, [
            "qwwwwq",
            "wpqpqw",
            "wqpqpw",
            "wpqpqw",
            "qwwwwq",
        ], 1, 9)
        paint(im, 11, 4, 'c')
    return im

def floor_deco(v):
    im = flagstones()
    if v == 0:
        # 깨진 판석 귀퉁이와 돌 부스러기
        im = overlay(im, [
            "....bb..",
            "...baab.",
            "..bacab.",
            "..bcceb.",
            "...bbf..",
        ], 7, 1)
        for (x, y, ch) in [(5, 4, 'f'), (13, 6, 'e'), (12, 3, 'f'), (3, 12, 'b'), (4, 13, 'b'), (5, 13, 'b'), (6, 14, 'b'), (10, 11, 'f')]:
            paint(im, x, y, ch)
    else:
        # 오래 말라붙은 핏자국
        im = overlay(im, [
            "....rr......",
            "..rsssr.....",
            ".rsstssr..r.",
            ".rssssssrr..",
            "..rsssssr...",
            "...rrssr..r.",
            ".....rr.....",
        ], 2, 5)
    return im

PETAL = [((0, 0), 'u'), ((1, 0), 'v'), ((0, 1), 't'), ((1, 1), 's')]
PETAL2 = [((0, 0), 't'), ((1, 0), 'u'), ((2, 0), 't'), ((1, 1), 's')]
LEAF = [((0, 0), 'J'), ((1, 0), 'I'), ((1, 1), 'H'), ((2, 1), 'G')]

def petals(base, v):
    """장미 꽃잎과 시든 잎이 떨어진 바닥 (원작의 풀)"""
    spots = [
        [(3, 3, PETAL), (10, 2, PETAL2), (6, 9, PETAL2), (12, 11, PETAL), (13, 6, LEAF), (2, 12, LEAF)],
        [(5, 1, PETAL2), (12, 5, PETAL), (2, 8, PETAL), (9, 12, PETAL2), (7, 6, LEAF), (13, 13, LEAF)],
    ][v]
    im = base.copy()
    for (x0, y0, shape) in spots:
        for ((dx, dy), ch) in shape:
            paint(im, (x0 + dx) % 16, (y0 + dy) % 16, ch)
    return im

def embers(base, v):
    im = base.copy()
    ash = [
        [(3, 3, 'R'), (4, 3, 'S'), (4, 4, 'R'), (5, 4, 'Q'), (10, 6, 'R'), (11, 6, 'R'), (11, 7, 'S'), (7, 10, 'R'), (8, 10, 'Q'),
         (8, 11, 'R'), (13, 12, 'S'), (2, 12, 'R'), (12, 2, 'Q'), (6, 13, 'R')],
        [(2, 5, 'R'), (3, 5, 'Q'), (9, 2, 'S'), (9, 3, 'R'), (13, 8, 'R'), (12, 8, 'Q'), (5, 9, 'S'), (5, 10, 'R'), (10, 13, 'R'),
         (11, 13, 'S'), (14, 14, 'Q'), (1, 14, 'R'), (7, 6, 'R')],
    ][v]
    for (x, y, ch) in ash:
        paint(im, x, y, ch)
    return im

def carpet(v):
    """진홍 카펫: 금실 마름모 격자. 이어 깔면 무늬가 이어짐"""
    im = solid(C('t'))
    for y in range(16):
        for x in range(16):
            # 결 (가로 줄무늬를 아주 옅게)
            if y % 4 == 3:
                paint(im, x, y, 's')
            # 금실 격자: 마름모 꼭짓점이 타일 가장자리 가운데
            d = abs(x - 7.5) + abs(y - 7.5)
            if 7.0 <= d < 8.0:
                paint(im, x, y, 'h')
    # 가운데 장식
    if v == 0:
        im = overlay(im, [
            "..u..",
            ".uiu.",
            "uijiu",
            ".uiu.",
            "..u..",
        ], 6 - 0, 6 - 0)
    else:
        im = overlay(im, [
            ".i.i.",
            "iuuui",
            ".uju.",
            "iuuui",
            ".i.i.",
        ], 6, 6)
    # 모서리 (네 장이 만나면 작은 금 매듭)
    for (x, y) in [(0, 0), (15, 0), (0, 15), (15, 15)]:
        paint(im, x, y, 'i')
    return im

# ───────────────────────── 벽 ─────────────────────────

def hrim(open_l=False, open_r=False, phase=0):
    """갓돌 띠 4줄 (가로). 8칸마다 이음매"""
    im = blank(16, 4)
    block = [
        "27777776",
        "26666665",
        "26555554",
        "14444443",
    ]
    for y in range(4):
        for x in range(16):
            paint(im, x, y, block[y][(x + phase) % 8])
    if open_l:
        for y, ch in enumerate("7654"):
            paint(im, 0, y, ch)
    if open_r:
        for y, ch in enumerate("3321"):
            paint(im, 15, y, ch)
        for y, ch in enumerate("665"):
            paint(im, 14, y, ch)
    return im

def vrim(h=16, cut=None):
    """세로 갓돌 띠 (폭 4). 8줄마다 이음매. cut: 그 줄에서 끝남"""
    im = blank(4, 16)
    block = [
        "1111",
        "7776",
        "6554",
        "6554",
        "6554",
        "6554",
        "6554",
        "5443",
    ]
    end = h if cut is None else cut + 1
    for y in range(end):
        for x in range(4):
            paint(im, x, y, block[y % 8][x])
    if cut is not None:
        for x, ch in enumerate("4332"):
            paint(im, x, cut, ch)
    return im

def masonry(alt=False):
    """벽면: 갓돌(0~3) · 그늘(4) · 마름돌 두 단(5~12) · 굽돌(13~15)"""
    im = blank()
    im.alpha_composite(hrim(), (0, 0))
    for x in range(16):
        paint(im, x, 4, '1')
    ja = (6, 14) if alt else (3, 11)
    jb = (2, 10) if alt else (7, 15)
    for (y0, js) in [(5, ja), (9, jb)]:
        for dy in range(4):
            y = y0 + dy
            for x in range(16):
                if dy == 3:
                    ch = '2'
                elif x in js:
                    ch = '2'
                elif dy == 0:
                    ch = '5'
                elif (x + 1) % 16 in js:
                    ch = '3'
                elif (x - 1) % 16 in js:
                    ch = '5'
                else:
                    ch = '4'
                paint(im, x, y, ch)
    # 굽돌
    for x in range(16):
        paint(im, x, 13, '6')
        paint(im, x, 14, '1' if x in ((1, 9) if alt else (5, 13)) else '3')
        paint(im, x, 15, '1' if x in ((1, 9) if alt else (5, 13)) else '2')
    # 손으로 낸 흠집
    chips = [(9, 6, '3'), (10, 6, '3'), (1, 10, '3'), (12, 10, '5'), (5, 11, '3')] if not alt else \
            [(2, 6, '3'), (11, 7, '3'), (12, 7, '3'), (6, 10, '5'), (13, 11, '3'), (4, 10, '3')]
    for (x, y, ch) in chips:
        paint(im, x, y, ch)
    if alt:
        # 조금 어두운 돌 하나
        for y in (10, 11):
            for x in range(3, 10):
                if x not in jb and (x + 1) % 16 not in jb:
                    paint(im, x, y, '3')
    return im

ART = {}

def face(kind, alt, open_l, open_r):
    if kind == 'bookshelf':
        im = ART['shelf'](alt) if 'shelf' in ART else bookshelf(alt)
        # 책장 위 판도 끝이 열리면 모서리
        stone = 'shelf' in ART
        if open_l:
            for y, ch in enumerate("765" if stone else "onm"):
                paint(im, 0, y, ch)
        if open_r:
            for y, ch in enumerate("332" if stone else "mlk"):
                paint(im, 15, y, ch)
        return im
    im = masonry(alt and kind == 'wall')
    if kind == 'window':
        im = overlay(im, ART.get('window', WINDOW), 0, 0)
    elif kind == 'tapestry':
        im = overlay(im, ART.get('tapestry', TAPESTRY), 0, 0)
    elif kind == 'doorframe':
        im = overlay(im, DOORFRAME, 0, 0)
    im.alpha_composite(hrim(open_l, open_r), (0, 0))
    if kind == 'tapestry' and 'tapestry' not in ART:
        # 걸이 막대는 갓돌 아래 그늘에 걸침
        im = overlay(im, TAPESTRY[:5], 0, 0)
    return im

WINDOW = [
    "................",
    "................",
    "................",
    "................",
    ".......77.......",
    "......6AA5......",
    ".....6ABBA5.....",
    "....6ABCCBA5....",
    "....6BCBBCB5....",
    "....6AB55BA5....",
    "....6DE55ED5....",
    "....6EF55FE5....",
    "....6DE55ED5....",
    "....6AB55BA5....",
    "...777777777776.",
    "...33333333333..",
]

TAPESTRY = [
    "................",
    "................",
    "................",
    "................",
    ".hiiiiiiiiiiiih.",
    "..vuuuuuuuuuut..",
    "..vutuuuuuutut..",
    "..vutujiijutut..",
    "..vutujiijutut..",
    "..vutuuiiuutut..",
    "..vutuuiiuutut..",
    "..vutuiiiiutut..",
    "..vutuuuuuutut..",
    "..ututuuuutuss..",
    "..uuuut..tuuss..",
    "..st.i....i.ts..",
]

DOORFRAME = [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......76.......",
    "......6116......",
    ".....611115.....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
    "....61000015....",
]

def bookshelf(alt):
    rows = [
        "oooooooooooooooo",
        "nnnnnnnnnnnnnnnn",
        "mmmmmmmmmmmmmmmm",
        "lkkkkkkkkkkkkkkl",
        "mkuvkJIkiEkoknkm",
        "mkutkIIkhDknkmsm",
        "mkutkIHkhDknkmsm",
        "mkstkHHkgDkmkmsm",
        "mkstkHGkgDkmklsm",
        "nooooooooooooooon",
        "mkEDkkwiRSkuvtkm",
        "mkEDknwhRRkutskm",
        "mkDDknqhRRkutskm",
        "mkDDkmqgRRksttkm",
        "mkkkkkkkkkkkkkkm",
        "lllllllllllllllm",
    ] if not alt else [
        "oooooooooooooooo",
        "nnnnnnnnnnnnnnnn",
        "mmmmmmmmmmmmmmmm",
        "lkkkkkkkkkkkkkkl",
        "mkkIJkEFkkMNkuvm",
        "mkoIIkEDkkLMktum",
        "mknHIkDDkMLKktsm",
        "mknHHkDDkLKkkstm",
        "mkmHHkDDkKkkksrm",
        "nooooooooooooooon",
        "mktukkiikIJkhkkm",
        "mkstkojikIIkhDkm",
        "mkstknhikHIkgDkm",
        "mksskmhgkHHkgDkm",
        "mkkkkkkkkkkkkkkm",
        "lllllllllllllllm",
    ]
    return img(rows, P)

# ───────────────────────── 문 ─────────────────────────

# 문 그림 16x16: 0~3줄은 문 위 칸(겹침)에, 4~15줄은 문 칸 0~11줄에
DOOR = [
    "6655566776655566",
    "665551lmml155566",
    "66551mnoonm15556",
    "6651mnnoonnm1556",
    "651mnnoklonnm155",
    "651nnoqkkqonm155",
    "651nwwxkkxwwm155",
    "651nnookkoonm155",
    "651nnookkoonm155",
    "651nnxokkoxnm155",
    "651nnokkkkonm155",
    "651nnookkoonm155",
    "651nwwxkkxwwm155",
    "651nnookkoonm155",
    "651nnookkoonm155",
    "541kkkkkkkkkkk14",
]

DOOR_OPEN = [
    "6655566776655566",
    "665551000000155566"[:16],
    "6655100000000155",
    "6651000000000155",
    "6510000000000155",
    "6510000000000155",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "651............5",
    "541............4",
]

LOCK = [
    "..xyyx..",
    ".x....x.",
    ".x....x.",
    "wxyyyyxw",
    "wyx00xyw",
    "wxx00xxw",
    "wwxxxxww",
]

CRYSTAL_LOCK = [
    "..UVVU..",
    ".U....U.",
    ".U....U.",
    "TUVVVVUT",
    "TVU00UVT",
    "TUU00UUT",
    "TTUUUUTT",
]

def door_img(kind):
    if kind == 'open':
        rows = [r for r in DOOR_OPEN]
        return img(rows, P)
    im = img(DOOR, P)
    if kind == 'locked':
        im = overlay(im, LOCK, 4, 7)
    elif kind == 'crystal':
        # 수정 문: 원작처럼 청록 수정이 박힌 문
        im = overlay(im, CRYSTAL_LOCK, 4, 7)
        for y in range(4, 15):
            for x in (3, 12):
                paint(im, x, y, 'T')
    return im

def door_tile(kind, floor):
    """문 칸: 위 12줄은 문, 아래 4줄은 바닥"""
    im = floor.copy()
    d = door_img(kind)
    im.alpha_composite(crop(d, 0, 4, 16, 12), (0, 0))
    if kind == 'open':
        # 열린 문 안쪽 바닥 위로 아치 그늘
        for x in range(3, 15):
            paint(im, x, 0, 'a')
            if x not in (3, 14):
                paint(im, x, 1, 'b')
    return im

def door_overhang(kind):
    im = blank()
    d = door_img(kind)
    im.alpha_composite(crop(d, 0, 0, 16, 4), (0, 12))
    if kind == 'open':
        # 열린 문은 아치 틀만
        for y in range(12, 16):
            for x in range(16):
                p = im.getpixel((x, y))
                if p == C('0'):
                    im.putpixel((x, y), (0, 0, 0, 0))
    return im

# 옆으로 선 문 (좌우로 지나는 문): 문짝 모서리만 보임
SIDE_LEAF = [
    "lnoonl",
    "lnoonl",
    "lwxxwl",
    "lnoonl",
    "lnoonl",
    "lnoonl",
    "lnoonl",
    "lwxxwl",
    "lnoonl",
    "lnoonl",
    "lmnnml",
    "lmnnml",
    "lmnnml",
    "lmnnml",
]

def side_leaf(kind):
    rows = SIDE_LEAF
    im = img(rows, P)
    if kind == 'crystal':
        for y in range(len(rows)):
            paint(im, 0, y, 'T'); paint(im, 5, y, 'T')
    return im

# ───────────────────────── 물건 (위 칸으로 솟는 것) ─────────────────────────
# 그림 높이 H: 아래 16줄은 제 칸, 위쪽은 윗칸 아래쪽에 겹침

ARMOR = [  # 갑옷 석상 16x26
    "......uu........",
    ".....uvu........",
    "......u.........",
    "......yy........",
    ".....yxxw.......",
    "....yxwwxw......",
    "....xw00wq......",
    "....xwwwwq......",
    ".....wwwq.......",
    "...yyxxxxwq.....",
    "..yxxyxxxwwq....",
    "..xwyxxxxwwq....",
    "..xwqyyxwwqq....",
    "..wq.xyxwqwq....",
    "..xw.xxwwq.qw...",
    "..wq.wwxwq.qw...",
    "..q.uutuuts.....",
    "....xwqwxwq.....",
    "....xwq.xwq.....",
    "....xwq.xwq.....",
    "...yxwq.xwqq....",
    "...xwwq.wwqq....",
    "..576666666653..",
    "..466555555543..",
    "..344444444432..",
    "...2222222222...",
]

GARGOYLE = [  # 날개를 접은 석상 16x26
    "..3........3....",
    "..43......34....",
    "..543....345....",
    "..5543..3455....",
    "..45543345543...",
    "...4554455543...",
    "...4554765543...",
    "...45476676543..",
    "...4546006543...",
    "...45466665543..",
    "....45666654....",
    "....456666543...",
    "....4566665543..",
    "....45666655443.",
    "...4556666655443",
    "...45566666554.3",
    "...455666665543.",
    "....5566666553..",
    "....556...6653..",
    "...6655...66553.",
    "...5544...44433.",
    "..576666666653..",
    "..466555555543..",
    "..344444444432..",
    "..344444444432..",
    "...2222222222...",
]

BUST = [  # 받침 위의 흉상 16x24
    "......7666......",
    ".....766665.....",
    ".....765555.....",
    ".....6505054....",
    ".....655554.....",
    "......6554......",
    "....77665554....",
    "...7666655554...",
    "...6666555554...",
    "...5555555543...",
    "....44444443....",
    "...hiiiiiiih....",
    "....5665554.....",
    ".....6554.......",
    ".....6554.......",
    ".....6554.......",
    ".....6554.......",
    ".....6554.......",
    ".....6554.......",
    "....766654......",
    "...76666554.....",
    "...55555543.....",
    "...44444443.....",
    "....222222......",
]

COLUMN = [  # 부러진 기둥 16x22
    "......67........",
    ".....6765.......",
    "....765654......",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "....6545434.....",
    "...766666655....",
    "...655555544....",
    "..7666666665.4..",
    "..6555555554.33.",
    "..4444444443..2.",
    "..3333333332.5..",
    "...222222222.43.",
    "................",
]

CAULDRON = [  # 쇠솥 16x20 (안쪽은 투명 → 아래의 핏물이 비침)
    "....xyyyyyyx....",
    "..xyx......xyx..",
    ".xw..........wx.",
    ".xw..........wx.",
    ".xww........wwx.",
    ".wxywwwwwwwwyxw.",
    ".qwxyyyyyyyyxwq.",
    ".qwxxxxxxxxxxwq.",
    ".qwwxxxxxxxxwwq.",
    "..qwwwwwwwwwwq..",
    "..qqwwwwwwwwqq..",
    "...qqqqqqqqqq...",
    "...xq......qx...",
    "...wq......qw...",
    "..3443....3443..",
    "...22......22...",
    "................",
    "................",
    "................",
    "................",
]

BARRICADE = [  # 부서진 의자와 판자 더미 16x20
    "...m........m...",
    "...nm......mn...",
    "...on......no...",
    "...nm.lllllnm...",
    "...nmmoooonnm...",
    "..knmlnnnnlnm...",
    ".kmnnmkkkkmnnmk.",
    "lonnnooommnoonnl",
    "kmnnnmnnmmnnmmlk",
    "lnooonllkooonmlk",
    "kmnnmklkknmnmmkk",
    ".kooonkknoooonk.",
    "kmnnmnlmnnmmnmlk",
    "lnmmlkkllkkmmnmk",
    ".kllkk.kkkk.kllk",
    "..kk.......kkk..",
    "................",
    "................",
    "................",
    "................",
]

def rose_bush(v):
    """가시 장미 덤불 16x22 (긴 풀 자리)"""
    a = [
        "......t.....u...",
        ".....tuv...uvt..",
        "..H...ts..I.t...",
        ".HJI..G..HJI....",
        "..IH.uvt.GIH..u.",
        "...G.tus..G..tuv",
        ".I..GG.HI.G..Gts",
        "HJIH.GHJIHG.HJI.",
        ".IHGGtuvGHGGIH..",
        "..GHItusIHJIGG..",
        ".uvGHGIHGHIHGuv.",
        "GtuHIHGHJIGIHtuG",
        "GGIHJIGHIHJIGGHG",
        "HIGHIHuvGHIGHIHG",
        "GHJIGGtuGJIHGGIH",
        ".GHIHGGGHIHGIHG.",
        "HGIHJIHGIHJIHGHG",
        ".GHGIHGHGIHGHGG.",
        "..GGHGGGGHGGGG..",
        "...GG.GG..GGG...",
        "................",
        "................",
    ]
    b = [
        "..u........t....",
        ".uvt......tuv...",
        "..ts..I....ts...",
        "...G.HJI..HG....",
        ".H.G..IH.G.I.uv.",
        "HJIG...G.GHJItus",
        ".IHGtuv.GHI.GGs.",
        "..GHtusGHJIG.HI.",
        ".HIGGGHGIHGHIHJI",
        "HJIHGHIHGGtuvIH.",
        ".IHGIHJIHGtusGG.",
        "uvGIHGHIGHGHIHuv",
        "tuIHJIGHJIHGIHtu",
        "GGHIHGGHIHJIGGHG",
        "HIGHuvHGIGHIHIHG",
        "GHJItuGHJIGGHGIH",
        ".GHIHGHGIHGIHGG.",
        "HGIHJIHGHIHJIHGH",
        ".GGHGIHGHGIHGGG.",
        "...GGGG.GGGGG...",
        "................",
        "................",
    ]
    return img(a if v == 0 else b, P)

def trampled(v):
    a = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....H......u...",
        "..u..IG....Gt...",
        ".GtH.GH...HI....",
        "..GIHG.u.GIH.Gu.",
        ".HG.GHGtGHG.HIt.",
        "GHIHGIH.HIGHIGG.",
        ".GHGu.GHGIHGtHG.",
        "HIGItGHIGHuGGIH.",
        ".GHGHGIHGGtHGHG.",
        "..GG.GGG..GGGG..",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    b = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "...u......H.....",
        "...tG....GI..u..",
        "....IH..HGG.Gt..",
        ".uGHIG.GI.HGH...",
        ".tHG.HGIHGtuGIH.",
        "GGIHGHGHGGIHGHG.",
        ".HGtHGIHGuGHIGH.",
        "GIHGIHGHGtGHGIG.",
        ".GHGGHGIHGGHGHG.",
        "..GGG.GGG.GGG...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    return img(a if v == 0 else b, P)

def split_object(obj, floor):
    """물건 그림 → (서 있는 칸, 윗칸 겹침, 납작한 칸)"""
    H = obj.height
    raised = floor.copy()
    raised.alpha_composite(crop(obj, 0, H - 16, 16, 16), (0, 0))
    oh = blank()
    top = H - 16
    if top > 0:
        oh.alpha_composite(crop(obj, 0, 0, 16, top), (0, 16 - top))
    # 납작한 칸: 위에서 본 모습 대신 물건 전체를 한 칸에 (위쪽 일부는 잘림)
    flat = floor.copy()
    sq = obj
    if H > 16:
        keep = [y for y in range(H)]
        # 가운데 줄들을 덜어 내 16줄로
        drop = H - 16
        step = H / float(drop + 1)
        rm = set(int(step * (k + 1)) for k in range(drop))
        keep = [y for y in range(H) if y not in rm][:16]
        sq = blank(16, len(keep))
        for ny, y in enumerate(keep):
            sq.alpha_composite(crop(obj, 0, y, 16, 1), (0, ny))
    flat.alpha_composite(sq, (0, 16 - sq.height))
    return raised, oh, flat

# ───────────────────────── 계단·우물·받침대 ─────────────────────────

ENTRANCE = [  # 올라가는 계단 (가운데 진홍 카펫)
    "2000000000000002",
    "3100000000000013",
    "4211111111111124",
    "5321223ss3221235",
    "5465555ts5555645",
    "4532222tt2222354",
    "5466666uu6666645",
    "4533333tt3333354",
    "5477777vu7777745",
    "4544444tt4444454",
    "5476666uu6666745",
    "4533333tt3333354",
    "6677777vv7777766",
    "5544444ut4444455",
    "3322222tt2222233",
    "2211111111111122",
]

EXIT = [  # 내려가는 계단 (어둠으로, 가운데 진홍 카펫)
    "bbbbbbbbbbbbbbbb",
    "b66666666666665b",
    "b44444444444443b",
    "b11111111111111b",
    "b00000000000000b",
    "b02222rrrr22220b",
    "b00000rrrr00000b",
    "b13333ssss33331b",
    "b01111rrrr11110b",
    "b24444tttt44442b",
    "b12222ssss22221b",
    "b35555uttu55553b",
    "b23333tsst33332b",
    "b46666vuuv66664b",
    "b35555uttu55553b",
    "bccccccccccccccb",
]

PEDESTAL = [
    "dddddddddddddddd",
    "d76666666666665d",
    "d6hiiiiiiiiiih4d",
    "d6i5555555555i4d",
    "d6i5444444445i4d",
    "d6i5476666545i4d",
    "d6i5465555445i4d",
    "d6i546jj55445i4d",
    "d6i546jj55445i4d",
    "d6i5465555445i4d",
    "d6i5455555445i4d",
    "d6i5444444445i4d",
    "d6i5555555555i4d",
    "d6hiiiiiiiiiih4d",
    "d54444444444443d",
    "dccccccccccccccd",
]


LORDSTATUE = [  # 망토를 두른 흡혈 군주의 석상 16x26
    "................",
    "......665.......",
    ".....66654......",
    ".....67764......",
    "..6..60604...5..",
    "..56.66654..45..",
    "..566.655..445..",
    "..5666.5..4445..",
    "...566666655543.",
    "..56676666655543",
    "..56676666655543",
    "..5667666665543.",
    "..566766566554..",
    "..566765566554..",
    "..56676556655443",
    "..56676556655443",
    "..56676556655443",
    ".566676556655443",
    ".566765556665443",
    ".566765556665443",
    ".44444444444443.",
    "..576666666653..",
    "..466555555543..",
    "..344444444432..",
    "..344444444432..",
    "...2222222222...",
]

FONT = [  # 핏물이 담긴 돌 성수반 16x22
    "................",
    "................",
    "................",
    "................",
    "................",
    "...7777777776...",
    "..76666666665b..",
    "..6sttttttts5b..",
    "..6tuvuttuts4b..",
    "..54sssssss43b..",
    "...544444443b...",
    "....5444443.....",
    ".....65543......",
    ".....65443......",
    ".....65443......",
    ".....65443......",
    "....7666654.....",
    "...766666554....",
    "...555555543....",
    "...444444443....",
    "....2222222.....",
    "................",
]

# 우물(핏물 샘): '~'는 투명(아래 핏물이 비침), '='는 반투명 어둠
WELL = [
    "dddd66666666dddd",
    "dd667777777766dd",
    "d67765555556776d",
    "d6754444444445 6"[:16],
    "d675========475d",
    "d675========475d",
    "d65=~~~~~~~~=45d",
    "d65=~~~~~~~~=45d",
    "d65=~~~~~~~~=45d",
    "d65=~~~~~~~~=45d",
    "d654=~~~~~~=443d",
    "d6544======4443d",
    "dd544444444443dd",
    "dd3333333333332d",
    "ddd2222222222ddd",
    "dddddddddddddddd",
]
WELL[3] = "d675444444445476"
WELL[3] = "d675444444444576"[:16]

EMPTY_WELL = [r.replace('~', 'a').replace('=', 'b') for r in WELL]

def with_holes(rows, base=None):
    """'~' 투명, '=' 반투명 검정"""
    im = base.copy() if base is not None else blank(16, len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '~':
                im.putpixel((x, y), (0, 0, 0, 0))
            elif ch == '=':
                im.putpixel((x, y), (0, 0, 0, 70))
            elif ch not in '. ':
                im.putpixel((x, y), C(ch))
    return im

CAULDRON_ROWS = [  # 16x20, '~'는 솥 안 (핏물이 비침)
    "....xyyyyyyx....",
    "..xyx~~~~~~xyx..",
    ".xw~~~~~~~~~~wx.",
    ".xw~~~~~~~~~~wx.",
    ".xww~~~~~~~~wwx.",
    ".wxywwwwwwwwyxw.",
    ".qwxyyyyyyyyxwq.",
    ".qwxxxxxxxxxxwq.",
    ".qwwxxxxxxxxwwq.",
    "..qwwwwwwwwwwq..",
    "..qqwwwwwwwwqq..",
    "...qqqqqqqqqq...",
    "...xq......qx...",
    "...wq......qw...",
    "..3443....3443..",
    "...22......22...",
    "................",
    "................",
    "................",
    "................",
]

def object_tiles(rows_or_img, floor, holes=None):
    obj = img([r.replace('~', '.').replace('=', '.') for r in rows_or_img], P) if isinstance(rows_or_img, list) else rows_or_img
    raised, oh, flat = split_object(obj, floor)
    if holes:
        H = len(holes)
        for y in range(H):
            for x in range(16):
                if holes[y][x] == '~':
                    ty = y - (H - 16)
                    if 0 <= ty < 16:
                        raised.putpixel((x, ty), (0, 0, 0, 0))
                    oy = 16 - (H - 16) + y
                    if 0 <= oy < 16 and y < H - 16:
                        oh.putpixel((x, oy), (0, 0, 0, 0))
        # 납작한 칸은 위에서 본 솥
        flat = floor.copy()
        top = with_holes(holes[:12])
        flat.alpha_composite(top, (0, 2))
        for y in range(12):
            for x in range(16):
                if holes[y][x] == '~':
                    flat.putpixel((x, y + 2), (0, 0, 0, 0))
    return raised, oh, flat

def internal(bits, wooden=False):
    im = solid((0, 0, 0, 255))
    def strip(cut):
        if wooden:
            s = blank(4, 16)
            for y in range(16 if cut is None else cut + 1):
                for x, ch in enumerate("onml"):
                    paint(s, x, y, ch)
                if y % 8 == 0:
                    for x in range(4):
                        paint(s, x, y, 'k')
            return s
        return vrim(cut=cut)
    if bits & 1 or bits & 2:
        im.paste(strip(None if bits & 2 else 11), (12, 0))
        if not bits & 2:
            for y in range(12, 16):
                for x in range(12, 16):
                    im.putpixel((x, y), (0, 0, 0, 255))
    if bits & 8 or bits & 4:
        im.paste(strip(None if bits & 4 else 11), (0, 0))
        if not bits & 4:
            for y in range(12, 16):
                for x in range(0, 4):
                    im.putpixel((x, y), (0, 0, 0, 255))
    return im

def overhang(bits, wooden=False):
    im = blank()
    if wooden:
        band = blank(16, 4)
        for x in range(16):
            for y, ch in enumerate("onml"):
                paint(band, x, y, ch)
        if bits & 1:
            for y, ch in enumerate("mlkk"):
                paint(band, 15, y, ch)
        if bits & 2:
            for y, ch in enumerate("oonm"):
                paint(band, 0, y, ch)
    else:
        band = hrim(open_l=bool(bits & 2), open_r=bool(bits & 1))
    im.alpha_composite(band, (0, 8))
    for y in range(12, 16):
        for x in range(16):
            im.putpixel((x, y), (0, 0, 0, 255))
    def piece():
        if wooden:
            s = blank(4, 4)
            for y in range(4):
                for x, ch in enumerate("onml"):
                    paint(s, x, y, ch)
            return s
        return crop(vrim(), 0, 4, 4, 4)
    if bits & 1:
        im.paste(piece(), (12, 12))
    if bits & 2:
        im.paste(piece(), (0, 12))
    return im

# ───────────────────────── 핏물 (물 텍스처 32x32) ─────────────────────────

def blood_water():
    """핏물 32x32: 어두운 진홍에 느린 물결 줄 (이어 붙여도 끊기지 않음)"""
    base = hexc('#3a0b13')
    w1 = hexc('#4a0f19'); w2 = hexc('#5e1421'); hi = hexc('#7e1f2c'); sp = hexc('#a33a44')
    im = solid(base, 32, 32)
    streaks = [(2, 2, 7), (18, 5, 9), (8, 10, 6), (24, 13, 8), (4, 18, 10), (16, 22, 6), (26, 26, 7), (10, 28, 9),
               (29, 8, 5), (13, 16, 4)]
    for (x0, y0, n) in streaks:
        for k in range(n):
            x = (x0 + k) % 32
            c = w1
            if 1 <= k < n - 1:
                c = w2
            if k == n // 2:
                c = hi
            im.putpixel((x, y0), c)
        # 물결 아래 옅은 그늘
        for k in range(1, n - 1):
            im.putpixel(((x0 + k) % 32, (y0 + 1) % 32), w1)
    for (x, y) in [(6, 2), (22, 5), (28, 13), (8, 18), (14, 28)]:
        im.putpixel((x, y), sp)
    return im

# ───────────────────────── 시트 조립 ─────────────────────────

CITY = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_city.png'

def city_tile(i):
    im = Image.open(CITY).convert('RGBA')
    return crop(im, (i % 16) * 16, (i // 16) * 16, 16, 16)

def water_edge(i, floor, rim1='s', rim2='b'):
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
            if near(x, y, 1):
                im.putpixel((x, y), C(rim1))
            elif near(x, y, 2):
                im.putpixel((x, y), C(rim2))
            else:
                im.putpixel((x, y), fp[x, y])
    return im

def build(variant='castle'):
    import crypt_art as CA
    ART.clear()
    crypt = variant == 'crypt'
    if crypt:
        use_palette(CA.CRYPT)
        ART['window'] = CA.SKULL_NICHE
        ART['tapestry'] = CA.EPITAPH
        ART['shelf'] = lambda alt: img(CA.LOCULI2 if alt else CA.LOCULI, P)
    else:
        from castle_pal import CASTLE
        use_palette(CASTLE)
    sheet = Image.new('RGBA', (256, 256), (0, 0, 0, 0))

    def setp(i, im):
        sheet.paste(im, ((i % 16) * 16, (i // 16) * 16))

    F = [floor_tile(0), floor_tile(1), floor_tile(2)]
    floor = F[0]
    black = solid((0, 0, 0, 255))

    # ── 바닥 (1~2줄)
    setp(0, F[0]); setp(6, F[1]); setp(12, F[2])
    if crypt:
        bones = F[0].copy(); bones.alpha_composite(img(CA.BONES, P))
        setp(1, bones); setp(7, floor_deco(0))
        for v in range(2):
            m = F[v].copy()
            for (x, y, ch) in CA.MOSS[v]:
                paint(m, x, y, ch)
            setp(2 + 6 * v, m)
        setp(4, img(CA.GRAVE, P)); setp(10, img(CA.GRAVE2, P))
    else:
        setp(1, floor_deco(0)); setp(7, floor_deco(1))
        setp(2, petals(F[0], 0)); setp(8, petals(F[1], 1))
        setp(4, carpet(0)); setp(10, carpet(1))
    setp(3, embers(F[0], 0)); setp(9, embers(F[1], 1))
    setp(16, img(ENTRANCE, P)); setp(22, img(ENTRANCE, P))
    setp(17, img(EXIT, P))
    setp(18, with_holes(WELL))
    setp(19, with_holes(EMPTY_WELL))
    setp(20, img(PEDESTAL, P))

    # ── 낭떠러지
    setp(24, black)
    ch = black.copy()
    for x in range(16):
        for y, c in enumerate("fdcb"):
            paint(ch, x, y, c)
    for (x, y) in [(2, 4), (3, 4), (9, 4), (13, 4), (6, 5)]:
        paint(ch, x, y, 'a')
    setp(25, ch)
    cs = black.copy()
    for x in range(16):
        for y, c in enumerate("tts"):
            paint(cs, x, y, c)
        if x % 2 == 0:
            paint(cs, x, 3, 's')
        if x % 4 == 1:
            paint(cs, x, 4, 'r')
    setp(26, cs)
    cw = masonry()
    for y in range(16):
        for x in range(16):
            p = cw.getpixel((x, y))
            k = 0.85 - y * 0.06
            if k <= 0:
                cw.putpixel((x, y), (0, 0, 0, 255))
            else:
                cw.putpixel((x, y), (int(p[0] * k), int(p[1] * k), int(p[2] * k), 255))
    setp(27, cw)
    cwt = city_tile(28)
    px_ = cwt.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px_[x, y]
            if r + g + b > 30:
                px_[x, y] = C('u')[:3] + (a,)
            else:
                px_[x, y] = (0, 0, 0, a)
    setp(28, cwt)

    # ── 핏물 가장자리 (3줄)
    setp(32, blank())
    for k in range(1, 16):
        setp(32 + k, water_edge(32 + k, floor))

    # ── 벽면
    for v in range(4):
        ol, orr = bool(v & 2), bool(v & 1)
        setp(80 + v, face('wall', False, ol, orr))
        setp(84 + v, face('window', False, ol, orr))
        setp(88 + v, face('doorframe', False, ol, orr))
        setp(92 + v, face('bookshelf', False, ol, orr))
        setp(96 + v, face('wall', True, ol, orr))
        setp(100 + v, face('tapestry', False, ol, orr))
        setp(104 + v, face('doorframe', False, ol, orr))
        setp(108 + v, face('bookshelf', True, ol, orr))

    # ── 납작한 벽 (4줄)
    setp(48, face('wall', False, False, False))
    setp(49, face('window', False, False, False))
    setp(50, face('bookshelf', False, False, False))
    setp(52, face('wall', True, False, False))
    setp(53, face('tapestry', False, False, False))
    setp(54, face('bookshelf', True, False, False))
    setp(56, door_img('closed'))
    od = floor.copy(); od.alpha_composite(door_img('open'))
    setp(57, od)
    setp(58, door_img('locked'))
    setp(59, door_img('crystal'))
    ex = face('doorframe', False, False, False)
    setp(60, ex)
    lx = ex.copy()
    for y in range(6, 16):
        for x in (5, 7, 8, 10):
            paint(lx, x, y, 'x')
    for y in (9, 13):
        for x in range(5, 11):
            paint(lx, x, y, 'w')
    setp(61, lx)

    # ── 문 (8줄)
    setp(112, door_tile('closed', floor))
    setp(113, door_tile('open', floor))
    setp(114, door_tile('locked', floor))
    setp(115, door_tile('crystal', floor))
    sd = floor.copy()
    sd = overlay(sd, ["777776", "666654", "444443"], 5, 0)
    setp(116, sd)

    # ── 물건 (5줄 납작, 8~9줄 서 있는 것, 15~16줄 겹침)
    if crypt:
        objs = [
            (CAULDRON_ROWS, 64, 120, 232, CAULDRON_ROWS),
            (BARRICADE, 65, 121, 233, None),
            (img(CA.web(0), P), 66, 122, 234, None),
            (img(CA.torn_web(0), P), 67, 123, 235, None),
            (img(CA.web(1), P), 69, 125, 237, None),
            (img(CA.torn_web(1), P), 70, 126, 238, None),
            (CA.MOURNER, 72, 128, 240, None),
            (LORDSTATUE, 73, 129, 241, None),
            (CA.SARCOPHAGUS, 74, 130, 242, None),
            (CA.SKULLS, 75, 131, 243, None),
        ]
    else:
        objs = [
            (CAULDRON_ROWS, 64, 120, 232, CAULDRON_ROWS),
            (BARRICADE, 65, 121, 233, None),
            (rose_bush(0), 66, 122, 234, None),
            (trampled(0), 67, 123, 235, None),
            (rose_bush(1), 69, 125, 237, None),
            (trampled(1), 70, 126, 238, None),
            (ARMOR, 72, 128, 240, None),
            (LORDSTATUE, 73, 129, 241, None),
            (FONT, 74, 130, 242, None),
            (COLUMN, 75, 131, 243, None),
        ]
    for (art, fi, ri, oi, holes) in objs:
        raised, oh, flat = object_tiles(art, floor, holes)
        setp(fi, flat); setp(ri, raised); setp(oi, oh)

    # ── 벽 윗면 (10~12줄)
    for b in range(16):
        setp(144 + b, internal(b))
        setp(160 + b, internal(b))
        setp(176 + b, internal(b, wooden=not crypt))

    # ── 벽 위 겹침 (13~14줄)
    for b in range(4):
        setp(192 + b, overhang(b))
        setp(196 + b, overhang(b))
        setp(200 + b, overhang(b, wooden=not crypt))
        base = overhang(b)
        frame = overlay(blank(), ["777776", "666654", "444443"], 5, 5)
        o = base.copy(); o.alpha_composite(frame); setp(208 + b, o)
        for (k, kind) in [(212, 'closed'), (216, 'locked'), (220, 'crystal')]:
            o = base.copy(); o.alpha_composite(frame)
            leaf = side_leaf(kind)
            o.alpha_composite(crop(leaf, 0, 9, 6, 5), (5, 0))
            if kind == 'locked':
                o = overlay(o, ["xyyx", "x00x"], 6, 1)
            setp(k + b, o)

    # ── 문 위 겹침 (15줄)
    setp(224, door_overhang('closed'))
    setp(225, door_overhang('open'))
    setp(226, door_overhang('crystal'))
    for (k, kind) in [(227, 'closed'), (228, 'locked'), (229, 'crystal')]:
        o = blank()
        leaf = side_leaf(kind)
        o.alpha_composite(crop(leaf, 0, 0, 6, 9), (5, 7))
        if kind == 'locked':
            o = overlay(o, ["..xyyx..", ".x....x.", "wxyyyyxw", "wyx00xyw", "wwxxxxww"], 4, 10)
        if kind == 'crystal':
            o = overlay(o, ["..UVVU..", ".U....U.", "TUVVVVUT", "TVU00UVT", "TTUUUUTT"], 4, 10)
        setp(k, o)
    ue = blank()
    ue.alpha_composite(crop(hrim(), 0, 0, 16, 2), (0, 0))
    setp(230, ue)

    return sheet, F

if __name__ == '__main__':
    s, F = build('castle')
    s.save('/home/claude/work/vc2/tiles_vampire_castle.png')
    bg = Image.new('RGBA', s.size, (255, 0, 255, 255)); bg.alpha_composite(s)
    zoom(bg, 3).save('/home/claude/work/vc2/castle_sheet_wip.png')
    s2, F2 = build('crypt')
    s2.save('/home/claude/work/vc2/tiles_vampire_crypt.png')
    bg = Image.new('RGBA', s2.size, (255, 0, 255, 255)); bg.alpha_composite(s2)
    zoom(bg, 3).save('/home/claude/work/vc2/crypt_sheet_wip.png')
    blood_water().save('/home/claude/work/vc2/water_blood.png')
