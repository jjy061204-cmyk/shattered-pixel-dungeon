# 흡혈귀의 성(13~15층) 타일 그림 — 칸마다 손으로 찍은 ASCII 도트
# 빛은 왼쪽 위에서. 바닥(청회색 판석)은 벽(보랏빛 마름돌)보다 어둡게 해서 벽과 바닥이 또렷이 갈리게 함.
import sys
sys.path.insert(0, '/home/claude/work/vc2')
from px import Pal

PAL = Pal({
    # 벽 돌 (보랏빛 회색, 어둠→밝음)
    '0': '#0b0a0f', '1': '#1b1921', '2': '#2b2832', '3': '#3e3a46', '4': '#55505e',
    '5': '#6d6877', '6': '#888393', '7': '#a6a1b0', '8': '#c4bfcc',
    # 바닥 판석 (청회색)
    'a': '#16181f', 'b': '#1f222b', 'c': '#292d38', 'd': '#333844', 'e': '#3e4452', 'f': '#4b5262',
    # 진홍 (카펫·태피스트리·장미)
    'r': '#2a0a10', 's': '#470e18', 't': '#681422', 'u': '#8c1e2c', 'v': '#b2303a', 'Y': '#d75b55',
    # 바랜 금
    'g': '#46321a', 'h': '#745627', 'i': '#a5843e', 'j': '#d2b96a',
    # 검은 참나무
    'k': '#1a100b', 'l': '#2a1a12', 'm': '#3c261a', 'n': '#513422', 'o': '#69452d', 'z': '#84593a',
    # 쇠
    'p': '#0e0e13', 'q': '#1f2029', 'w': '#32343f', 'x': '#4c4f5c', 'y': '#717584', '9': '#9aa0b0',
    # 스테인드글라스
    'A': '#3a0c19', 'B': '#711a29', 'C': '#bb3846', 'D': '#1b193d', 'E': '#363178', 'F': '#6b63c2', 'W': '#b8c3ff',
    # 잎
    'G': '#0f1712', 'H': '#19261c', 'I': '#253a28', 'J': '#365236', 'X': '#4d6f44',
    # 수정
    'T': '#1f4d55', 'U': '#3a8a8e', 'V': '#8fd8d0',
    # 불꽃
    'O': '#fff3b8', 'P': '#f3b14b', 'Q': '#c45a25',
    # 재
    'R': '#2e2e34', 'S': '#48474e',
    # 뼈
    'K': '#3e3a30', 'L': '#6a6352', 'M': '#958c76', 'N': '#c4bba2',
    'Z': '#000000',
})

def R(*parts):
    s = ''.join(parts)
    assert len(s) == 16, (len(s), s)
    return s

# ───────────────────────── 바닥: 판석 (7x7 판석 + 1칸 줄눈, 줄눈은 늘 x=15·y=15) ─────────────────────────

FLOOR = [  # 판석 넷: 왼위·오른위(실금)·왼아래(닳아 반들)·오른아래(어두운 돌)
    "feeeeedafeeeeeda",
    "edddddcaedddbdca",
    "edddddcaeddbddca",
    "edcdddcaeddbddca",
    "edddddcaedbdddca",
    "edddddcaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
    "feeeeedaedddddca",
    "edddddcadcccccba",
    "edddddcadcccccba",
    "eddeedcadccbccba",
    "eddeddcadcccccba",
    "edddddcadcccccba",
    "dcccccbacbbbbbaa",
    "aaaaaaaaaaaaaaaa",
]

FLOOR_ALT1 = [  # 위는 긴 판석 하나, 아래 오른쪽 판석은 모서리가 떨어져 나감
    "feeeeeeeedeeeeda",
    "edddddddddddddca",
    "edddddddddddddca",
    "edddcdddddddddca",
    "eddddddddddccdca",
    "edddddddddddddca",
    "dcccccccccccccba",
    "aaaaaaaaaaaaaaaa",
    "edddddcafeeeebaa",
    "dcccccbaedddddba",
    "dcccccbaedddddca",
    "dcccccbaedddddca",
    "dccbccbaedddddca",
    "dcccccbaedddddca",
    "cbbbbbaadcccccba",
    "aaaaaaaaaaaaaaaa",
]

FLOOR_ALT2 = [  # 왼쪽은 세로로 긴 판석(실금), 오른쪽은 판석 둘
    "feeeeedafeeeeeda",
    "edddcdcaedddddca",
    "edddcdcaeddcddca",
    "eddcddcaedddddca",
    "eddcddcaedddddca",
    "edcdddcaedddddca",
    "edddddcadcccccba",
    "edddddcaaaaaaaaa",
    "edddddcafeeeeeda",
    "edddddcaedddddca",
    "edddddcaedddddca",
    "eddddecaedddddca",
    "edddddcaeddddcca",
    "edddddcaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
]

FLOOR_DECO = [  # 갈라진 판석, 떨어져 나간 귀퉁이, 굴러다니는 돌 부스러기
    "feeeeedafeeeeeda",
    "ebddddcaedddbdca",
    "edadddcaeddbddca",
    "edbaddcaeddbddca",
    "eddbadcaedbdddca",
    "edddbacaedddddca",
    "dccccabadcccccba",
    "aaaaaaaaaaaaaaaa",
    "feeeebaaedddddca",
    "edddddbadcccccba",
    "edddddcadcccccba",
    "eddeedcadcefccba",
    "eddeddcadcbbccba",
    "eeddddcadcccccba",
    "dbccccbacbbbbbaa",
    "aaaaaaaaaaaaaaaa",
]

# 오래 말라붙은 핏자국 (FLOOR_ALT1 위에)
BLOODSTAIN = [
    "................",
    "................",
    "..r.............",
    "................",
    "............s...",
    "................",
    "................",
    "................",
    "................",
    "..........ss....",
    "......s..stss...",
    ".........rssr...",
    "....r.....rs....",
    ".............s..",
    "................",
    "................",
]

# 시든 장미 꽃잎과 마른 잎 (풀)
PETALS_A = [
    "................",
    ".............on.",
    "..uv........nm..",
    "...t............",
    "..........tu....",
    "...........s....",
    "................",
    "................",
    "................",
    "................",
    "....ut..........",
    ".....s......vu..",
    "......u.....t...",
    "..no............",
    ".m.......ut.....",
    "................",
]
PETALS_B = [
    "................",
    "................",
    ".tu.............",
    "..s.......vu....",
    "..........ts....",
    "................",
    "....on..........",
    "...nm...........",
    "................",
    "..........ut....",
    ".........us.....",
    "...v............",
    "..ut.........no.",
    "............m...",
    "......tu........",
    "................",
]

# 재와 불씨
ASH_A = [
    "................",
    "................",
    ".........RR.....",
    "........RSRR....",
    ".........RQR....",
    "..........RR....",
    "................",
    "................",
    "................",
    "..RRR...........",
    ".RSRRR..........",
    ".RRPRR......R...",
    "..RRQ......RSR..",
    "...R........Q...",
    "................",
    "................",
]
ASH_B = [
    "................",
    "...RR...........",
    "..RSRR..........",
    "..RRQR..........",
    "...RR...........",
    "................",
    "................",
    "..........RRR...",
    ".........RRSRR..",
    ".........RPRRR..",
    "..........RQR...",
    "................",
    "....R...........",
    "...RQR..........",
    "....R...........",
    "................",
]

# ───────────────────────── 진홍 카펫: 금실 마름모 (16칸마다 되풀이, 이음매 없음) ─────────────────────────

def carpet(worn=False):
    rows = []
    for y in range(16):
        r = ''
        for x in range(16):
            def near(cx, cy):
                dx = (x - cx + 8) % 16 - 8
                dy = (y - cy + 8) % 16 - 8
                return dx, dy
            ch = 't'
            for (cx, cy) in ((0, 0), (8, 8)):
                dx, dy = near(cx, cy)
                if dx == 0 and dy == 0: ch = 'j'
                elif abs(dx) + abs(dy) == 1: ch = 'i'
                elif abs(dx) == 1 and abs(dy) == 1: ch = 'h'
            if ch == 't':
                for (cx, cy) in ((8, 0), (0, 8)):
                    dx, dy = near(cx, cy)
                    if dx == 0 and dy == 0: ch = 'v'
                    elif abs(dx) + abs(dy) == 1: ch = 'u'
            if ch == 't' and ((x - y) % 16 == 0 or (x + y) % 16 == 0):
                ch = 's'
            r += ch
        rows.append(r)
    if worn:
        # 닳아서 색이 바랜 자리와 오래된 얼룩
        fix = {(11, 3): 's', (12, 4): 'u', (12, 3): 's', (13, 4): 's', (4, 12): 'r', (5, 12): 's',
               (4, 13): 's', (8, 8): 'i', (3, 10): 'u'}
        rows = [list(r) for r in rows]
        for (x, y), c in fix.items():
            rows[y][x] = c
        rows = [''.join(r) for r in rows]
    return rows

# ───────────────────────── 계단 ─────────────────────────

def _tread_top():  return R('2', '5', '5', '5', 'i', 'u' * 6, 'i', '5', '4', '4', '1')
def _tread_nose(): return R('2', '6', '7', '6', '6', 'v' * 6, '6', '6', '5', '4', '1')
def _riser_top():  return R('1', '4', '3' * 3, 't' * 6, '3' * 3, '3', '1')
def _riser_bot():  return R('1', '3', '2' * 3, 's' * 6, '2' * 3, '2', '1')

ENTRANCE = [  # 진홍 카펫이 깔린 오르는 돌계단 (금빛 고정 막대)
    _tread_top(), _tread_nose(), _riser_top(), _riser_bot(),
    _tread_top(), _tread_nose(), _riser_top(), _riser_bot(),
    _tread_top(), _tread_nose(), _riser_top(), _riser_bot(),
    _tread_top(), _tread_nose(), _riser_top(), _riser_bot(),
]

EXIT = [  # 어둠 속으로 내려가는 계단: 앞(아래)일수록 밝고 깊을수록 어두움
    R('d' * 15, 'a'),
    R('d', '1', '0' * 12, '1', 'a'),
    R('d', '2', '0' * 12, '2', 'a'),
    R('d', '2', '1' * 4, 'r' * 4, '1' * 4, '2', 'a'),
    R('d', '3', '1' * 4, 'r' * 4, '1' * 4, '2', 'a'),
    R('d', '3', '0' * 12, '2', 'a'),
    R('d', '4', '2' * 4, 's' * 4, '2' * 4, '2', 'a'),
    R('d', '4', '3' * 4, 's' * 4, '2' * 4, '2', 'a'),
    R('d', '4', '1' * 12, '2', 'a'),
    R('d', '5', '3' * 4, 't' * 4, '3' * 4, '3', 'a'),
    R('d', '5', '4' * 4, 'u' * 4, '3' * 4, '3', 'a'),
    R('d', '5', '1' * 12, '3', 'a'),
    R('d', '6', '4' * 4, 'u' * 4, '4' * 4, '3', 'a'),
    R('d', '6', '5' * 4, 'v' * 4, '5' * 4, '4', 'a'),
    R('d', '7', '7' * 12, '5', 'a'),
    R('c', 'b' * 14, 'a'),
]

# ───────────────────────── 우물(핏물 샘)·빈 우물·받침대 ─────────────────────────
# '~' 투명(아래 물 텍스처가 비침), '=' 반투명 어둠, '.' 바닥 그대로

OUTER = {1: (5, 10), 2: (3, 12), 3: (2, 13), 4: (2, 13), 5: (1, 14), 6: (1, 14), 7: (1, 14), 8: (1, 14),
         9: (1, 14), 10: (1, 14), 11: (2, 13), 12: (2, 13), 13: (3, 12), 14: (5, 10)}
INNER = {3: (6, 9), 4: (4, 11), 5: (3, 12), 6: (3, 12), 7: (3, 12), 8: (3, 12), 9: (3, 12), 10: (3, 12),
         11: (4, 11), 12: (6, 9)}

def basin(full=True):
    rows = []
    for y in range(16):
        r = ''
        for x in range(16):
            ch = '.'
            if y in OUTER and OUTER[y][0] <= x <= OUTER[y][1]:
                inner = y in INNER and INNER[y][0] <= x <= INNER[y][1]
                if inner:
                    if full:
                        ch = '=' if (y <= 4 or x == INNER[y][0]) else '~'
                    else:
                        ch = '1' if y <= 4 else ('2' if (x + y) % 7 else '1')
                else:
                    # 테두리 돌: 왼쪽 위는 밝고 오른쪽 아래는 어두움
                    lo, hi = OUTER[y]
                    edge = (x == lo or x == hi or y == min(OUTER) or y == max(OUTER) or
                            (y - 1 in OUTER and not (OUTER[y - 1][0] <= x <= OUTER[y - 1][1])) or
                            (y + 1 in OUTER and not (OUTER[y + 1][0] <= x <= OUTER[y + 1][1])))
                    s = (x - 7.5) + (y - 7.5)
                    if s < -6: ch = '7'
                    elif s < -2: ch = '6'
                    elif s < 3: ch = '5'
                    elif s < 7: ch = '4'
                    else: ch = '3'
                    if edge and s > 2: ch = '2'
                    if edge and s <= 2 and ch in '567': ch = chr(ord(ch) + 1) if ch != '7' else '8'
            r += ch
        rows.append(r)
    if not full:
        # 바닥에 말라붙은 핏자국 고리
        rows = [list(r) for r in rows]
        for (x, y) in [(5, 10), (6, 11), (7, 11), (8, 11), (9, 10), (10, 9), (4, 9)]:
            rows[y][x] = 's'
        for (x, y) in [(6, 10), (8, 10)]:
            rows[y][x] = 'r'
        rows = [''.join(r) for r in rows]
    # 바닥에 지는 그림자
    rows = [list(r) for r in rows]
    for (x, y) in [(15, 8), (15, 9), (15, 10), (14, 11), (14, 12), (13, 13), (12, 14), (11, 15), (10, 15), (9, 15)]:
        if rows[y][x] == '.':
            rows[y][x] = 'b'
    return [''.join(r) for r in rows]

PEDESTAL = [  # 금테를 두른 돌 받침대 (위에서 본 모습)
    "................",
    "................",
    "..677777777776..",
    "..765555555554b.",
    "..75hiiiiiih44b.",
    "..75i444444h43b.",
    "..75i4hjjh4h43b.",
    "..75i4jYvj4h43b.",
    "..75i4jvuj4h43b.",
    "..75i4hjjh4h43b.",
    "..75i444444g43b.",
    "..75hhhhhhgg43b.",
    "..754444444433b.",
    "..633333333332b.",
    "...bbbbbbbbbbbb.",
    "................",
]

# ───────────────────────── 벽면 (갓돌 0~3 · 그늘 4 · 마름돌 두 단 5~15) ─────────────────────────

COPING = [
    "7777777577777775",
    "6666666466666664",
    "5555555355555553",
    "3333333233333332",
]

WALL = COPING + [
    "1111111111111111",
    "6651666666516666",
    "4431544444315444",
    "4431544344315444",
    "3321433333214333",
    "1111111111111111",
    "6666665146666651",
    "5444443144444431",
    "5445443154444431",
    "5444443154444431",
    "4333332143333321",
    "1111111111111111",
]

WALL_ALT = COPING + [  # 쇠고리가 박힌 돌, 금 간 돌, 더 어둡게 바랜 돌
    "1111111111111111",
    "6651666666516666",
    "4431544w44315444",
    "443154x4x4315444",
    "3321433y23214333",
    "1111111111111111",
    "6666665166666651",
    "5434443153333331",
    "5442443153333331",
    "5443443153333331",
    "4333332142222221",
    "1111111111111111",
]

# 장식 벽 1: 뾰족 아치 스테인드글라스 창 (x4~10, 창턱 x3~11). '.'은 마름돌 그대로
WINDOW = [
    "................",
    "................",
    "................",
    "................",
    "......676.......",
    ".....63F36......",
    "....63EWE35.....",
    "....6DE0ED5.....",
    "....6BC0BA5.....",
    "....6BC0CB5.....",
    "....6000005.....",
    "....6EF0ED5.....",
    "....6DE0DD5.....",
    "....6DD0DA5.....",
    "...777777776....",
    "...333333332....",
]

# 장식 벽 2: 금빛 성배 문장을 수놓은 진홍 태피스트리 (제비꼬리 끝)
TAPESTRY = [
    "................",
    "................",
    "................",
    "................",
    "..giiiiiiiiig...",
    "...hsuuuuuth....",
    "...htuvuuuth....",
    "...htjiiijth....",
    "...htuhjihth....",
    "...htuuihuth....",
    "...htuuihuth....",
    "...htuhiihth....",
    "...hsuuuuusth...",
    "...htsuuutsh....",
    "...hts..sth.....",
    "...hs....sh.....",
]

# 옆으로 선 문 위의 벽: 아치 통로의 윗부분
DOORWAY = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......6776......",
    ".....675574.....",
    "....6721124.....",
    "....6200014.....",
    "....6100013.....",
    "....6000003.....",
    "....6000003.....",
    "....6000003.....",
    "....5000002.....",
]

# 책장 (검은 참나무, 가죽 장정의 책·해골 장식 / 촛대·두루마리)
SHELF_A = [
    "noooooooooooooom",
    "mnnnnnnnnnnnnnnl",
    "lmmmmmmmmmmmmmmk",
    "kkkkkkkkkkkkkkkk",
    "nutkkJonkkkkkkkl",
    "nutEDJhgkkvkkkkl",
    "nihEDJonkkuILNLl",
    "nutihJhgkutIkMkl",
    "nutEDIonktsHLkLl",
    "noooooooooooooom",
    "mllllllllllllllk",
    "nEutkkkonukkkkkl",
    "nEihJIkonuEDuutl",
    "nDutJIkhguEDoonl",
    "nDutIHkontDDEEDl",
    "lkkkkkkkkkkkkkkk",
]
SHELF_B = [
    "noooooooooooooom",
    "mnnnnnnnnnnnnnnl",
    "lmmmmmmmmmmmmmmk",
    "kkkkkkkkkkkkkkkk",
    "nonkutkkEDkkkOkl",
    "nhgJutkkEDIkkPkl",
    "nonJutkkihIukNkl",
    "nonJihEEEDIukMkl",
    "nonIutuuEDHthihl",
    "noooooooooooooom",
    "mllllllllllllllk",
    "nuEDkkoJkJvukkkl",
    "nuihkonJIJvukkkl",
    "ntEDonkhIhutNNMl",
    "ntEDnkkJHJutMLLl",
    "lkkkkkkkkkkkkkkk",
]

# ───────────────────────── 문 (뾰족 아치의 참나무 문, 쇠띠·고리) ─────────────────────────

DOOR = [
    "7777777887777775",
    "6666666776666664",
    "5555556nn6555553",
    "333336onnm433332",
    "11116onnnnm41111",
    "667onmnnmnnml466",
    "446xywwwywwyq344",
    "446nmlmmlmmlk344",
    "335onmnnmyxml233",
    "116onmnnmxqml311",
    "667xywwwywwyq451",
    "546nmlmmlmmlk331",
    "545onmnnmnnml231",
    "545lkkkkkkkkk231",
    "434bbbbbbbbbb221",
    "111aaaaaaaaaa111",
]

DOOR_OPEN = [  # 열린 문: 문짝은 안쪽 왼편으로 젖혀지고 통로 너머가 어둠 속에 보임
    "7777777887777775",
    "6666666776666664",
    "5555556006555553",
    "3333360000433332",
    "1111600000041111",
    "667om00000000466",
    "446om00000000344",
    "446om00000000344",
    "335om00000000233",
    "116omaaaaaaaa311",
    "667omaaaaaaaa451",
    "546omabbbbbbb331",
    "545lkbbbbbbbb231",
    "545kbcccccccc231",
    "434bccdddddcc221",
    "111aaaaaaaaaa111",
]

PADLOCK = [  # 문 가운데에 얹는 쇠 자물쇠 (x5~10, y6~11)
    "..xx..",
    ".x..x.",
    "y99yyx",
    "y9pyyx",
    "xypyyw",
    "wxxxxq",
]
CRYSTAL_LOCK = [
    "..UU..",
    ".U..U.",
    "UVVVUT",
    "UVTVUT",
    "TUTUUT",
    "TTTTTT",
]

# 옆으로 선 문짝 (폭 6): 0~8줄은 문 위 벽 칸(7~15줄), 9~13줄은 문 칸(0~4줄)
SIDE_LEAF = [
    "657764",
    "6nonm3",
    "6xyxw3",
    "6nonm3",
    "6nonm3",
    "6nonm3",
    "6xyxw3",
    "6nonm3",
    "6nonm3",
    "6nonm3",
    "6xyxw3",
    "6nonm3",
    "6mnml3",
    "5lkkl2",
]

THRESHOLD = [  # 옆문 아래 돌 문턱 (문 칸 맨 위)
    "....57777774....",
    "....46666663....",
    "....23333331....",
]

# ───────────────────────── 서 있는 물건 (아래 16줄은 제 칸, 위는 윗칸에 겹침) ─────────────────────────

def plinth(w0=2, w1=13, top='7', face='5', low='4', base='2'):
    def row(l, m, r):
        return '.' * w0 + l + m * (w1 - w0 - 1) + r + '.' * (15 - w1)
    return [row('6', top, '5'), row('6', face, '3'), row('5', low, '2'), row('2', base, '1')]

ARMOR = [  # 창을 짚고 선 기사의 갑옷 16x26
    "...9............",
    "..y9x...........",
    "..xyw.....uv....",
    "...x.....tuvu...",
    "...x....qxxqut..",
    "...x...qx99xqt..",
    "...x...wyyyxw...",
    "...x...wp00pw...",
    "...x...qxyyxq...",
    "...x....wxxw....",
    "...x.qxy9yyxyxq.",
    "..xyxqyxwyywxyw.",
    "..wxw.qx9yyxqyw.",
    "...x..wy9yxwqxw.",
    "...x..wxyyxwqxq.",
    "...x..qwiiwqqyw.",
    "...x..qxwxxwq...",
    "...x...wxqxw....",
    "...x...x9.9x....",
    "...x...wx.xw....",
    "...x...wx.xw....",
    "...x..qwxqxwq...",
] + plinth()

LORDSTATUE = [  # 높은 깃의 망토를 두른 흡혈 군주의 석상 16x26 (눈만 붉게 살아 있음)
    "................",
    ".......444......",
    "....5.45554.4...",
    "....656C7C653...",
    "....65678765 3..".replace(' ', '3'),
    "....5437673432..",
    "...456666665432.",
    "..45677777765432".replace('2', '3')[:16],
    "..4567666665432.",
    "..456778877543..",
    "..4567777776432.",
    "..456666666543..",
    "..4566565655432.",
    ".45665656565432.",
    ".45665656565432.",
    ".456656565654332",
    "4566565656554332",
    "4566565656554321",
    "4556565656544321",
    "3455454545443321",
    "2344343434332211",
    ".23333333333221.",
] + plinth(1, 14)

FONT = [  # 돌 받침 위의 핏물 성수반 16x22
    "....56666665....",
    "..5677777777653.",
    ".567rssssssr7653",
    ".56rtuuvvuutr652",
    ".46rtuvYvuutr542",
    "..5rsttuuttsr53.",
    "..45666666665431",
    "...4555555554321",
    "....34444443321.",
    ".....345543321..",
    "......4554321...",
    "......5664321...",
    "......4553321...",
    "......5664321...",
    "......4553321...",
    "......5664321...",
    ".....456654321..",
    "....45677765431.",
    "...4566666665431",
    "...3555555554321",
    "...2333333333211",
    "....1111111111..",
]

COLUMN = [  # 반쯤 무너진 성의 기둥 16x22 (홈 새김, 깨진 윗면, 돌 부스러기)
    "......7.........",
    ".....676..6.....",
    "....56765676....",
    "....57654665....",
    "....5765465543..",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "....57654665431.",
    "...4677777765431",
    "...5666666665431",
    "..467777777776431".replace('7', '7', 1)[:16],
    "..4566666666654 31".replace(' ', '')[:16],
    "..3555555555543.",
    ".46.2333333333221",
    "4552.1111111111.1"[:16],
]

CAULDRON = [  # 다리 셋 달린 쇠솥 16x20, '~'는 솥 안 (핏물이 비침)
    "................",
    "................",
    "....xy9yyyx.....",
    "..xyx~~~~~~xyx..",
    ".xw=~~~~~~~~~wx.",
    ".xw~~~~~~~~~~wx.",
    ".xww~~~~~~~~wwx.",
    ".wxy9wwwwwwyxxw.",
    ".qwxy9yyyyyyxwq.",
    ".qwxxyyyyyyxxwq.",
    ".qwwxxxxxxxxwwq.",
    "..qwwxxxxxxwwq..",
    "..qqwwwwwwwwqq..",
    "...qqqqqqqqqq...",
    "...xq..qq..qx...",
    "...wq..wq..qw...",
    "..1xq1.wq.1qx1..",
    "...11..11..11...",
    "................",
    "................",
]

BARRICADE = [  # 쓰러뜨린 의자와 못 박은 판자 더미 16x20
    "................",
    "................",
    "................",
    "..mo............",
    "..no.........on.",
    "..nzo.......ozn.",
    "..mnzo.....oznm.",
    "...mnzoooooznml.",
    "...lmnzzzzznml..",
    "zzzzzzzzzzzzzzzo",
    "onnnnxnnnnnxnnnm",
    "lmmmmmmmmmmmmmml",
    ".lmo.lmo..omlmo.",
    "..lmoo.lmzzoml..",
    "zzzzzzzzzzzzzzzo",
    "onnxnnnnnnxnnnnm",
    "lmmmmmmmmmmmmmml",
    ".kl.lk...lk.lkk.",
    "..k..k....k..k..",
    "................",
]

def rose_bush(v):
    """가시 장미 덤불 16x24: 또렷한 잎(밝은 면·그늘·윤곽), 가시 줄기, 검붉은 장미 송이"""
    if v == 0:
        rows = [
            "................",
            "................",
            "......G.........",
            ".....GJG...GG...",
            "....GJXJG.GJJG..",
            "...GIJJIGGJXIG..",
            "...GsuvsGIJIG...",
            "..GIsvYuIGIGG...",
            "..GJGsutIHGGIG..",
            "..GXJGsGHIGJXJG.",
            ".GIJIGGHIJGsuvG.",
            ".GHIGIJXJIGsvYsG",
            ".GGHGIJJIHGIsusG",
            "GJIGGHIIHGIJGsG.",
            "GXJIGGHGGIJXJGG.",
            "GJIHGsuvGHIJIHG.",
            ".GHGGsvYsGHIGHG.",
            ".GIJGIsusGIJIGG.",
            "GIXJIGGsGHIXJIG.",
            "GHIJIHGGHIJJIHGG",
            ".GHIHGHIHGHIIHG.",
            "..GGH.GHG.GHGG..",
            "...G..l.G..l.G..",
            "......k....k....",
        ]
    else:
        rows = [
            "................",
            "................",
            "..........G.....",
            "....GG...GJG....",
            "...GJJG.GJXJG...",
            "...GJXIGGIJJG...",
            "..GIJIGsuvsGG...",
            "..GGIGsvYusIG...",
            "..GIGGIsutGJXG..",
            ".GJXJGHGsGIJIG..",
            ".GsuvGHIGGHIGGG.",
            "GsvYsGIJXJGIJJG.",
            "GIsusGIJJIGIXIG.",
            ".GGsGHIIHGGHIG..",
            ".GJIGGHGGIJGGIG.",
            "GJXJIGHIGHsuvsG.",
            "GHIJGGGIGsvYusG.",
            ".GHIGIJIGIsutIG.",
            ".GIJIGIXJGGsGJG.",
            "GGHIJIHIJIHGIJIG",
            ".GHIHGHIHGHIIHG.",
            "..GHG.GGHG.GHG..",
            "...G.l..G..l.G..",
            ".....k.....k....",
        ]
    return rows

def trampled(v):
    """짓밟힌 장미 덤불 16x18: 꺾인 줄기, 뭉개진 잎, 흩어진 꽃잎"""
    if v == 0:
        rows = [
            "................",
            "................",
            "......G.....G...",
            ".....GJG...GJG..",
            "..G..GIGG.GIG...",
            ".GJG.GHIJGGHG...",
            ".GIJGGHIGIJG....",
            "..GHIJGGIJIG.s..",
            "...GHIJIJIGsvs..",
            ".s.GGHIHIGGsus..",
            "sutGJGGHGJGGs...",
            ".s.GIJGIGIJG....",
            "...GHIGGGHIG..u.",
            "..GHGIJJIGHIG.t.",
            ".GHIJIHGHIJIHG..",
            "..GHGHG.GHGHG...",
            "...l..k...l.....",
            "................",
        ]
    else:
        rows = [
            "................",
            "................",
            "....G......G....",
            "...GJG....GJG...",
            "...GIGG..GIGG...",
            "....GHIG.GIJG...",
            "..u.GIJGGIHG..s.",
            ".tut.GHIGHIG.svs",
            "..s.GGIJIGG...s.",
            "...GJIGHIGJG....",
            "..GIJGGIGGIJG...",
            "..GHGsGIGHIG....",
            "..GGsvsGIJGG.u..",
            ".GHIGsHGGHIG....",
            ".GHIJIHGHIJIHG..",
            "..GHGHG..GHGHG..",
            "....l...k..l....",
            "................",
        ]
    return rows

# ───────────────────────── 다시 찍은 석상·기둥 (줄 길이를 R()로 확인) ─────────────────────────

LORDSTATUE = [
    "................",
    "....5.4554.5....",
    "....65577543....",
    "....64C77C33....",
    "....64687533....",
    "....54366332....",
    "..456666666543..",
    R('.', '4', '5', '6', '7' * 7, '6', '5', '4', '3', '.'),
    R('.', '4', '5', '6', '6', '7', '8', '8', '7', '7', '6', '6', '5', '4', '3', '.'),
    R('.', '4', '5', '6', '5', '6', '7', '7', '6', '6', '5', '5', '5', '4', '3', '.'),
    R('.', '4', '5', '6', '5', '5', '6', '5', '5', '6', '5', '5', '5', '4', '3', '.'),
    R('.', '4', '5', '6', '5', '4', '6', '5', '4', '6', '5', '4', '5', '4', '3', '.'),
    R('4', '5', '6', '6', '5', '4', '6', '5', '4', '6', '5', '4', '5', '4', '3', '2'),
    R('4', '5', '6', '5', '5', '4', '6', '5', '4', '6', '5', '4', '4', '4', '3', '2'),
    R('4', '5', '6', '5', '4', '4', '6', '5', '4', '6', '4', '4', '4', '3', '3', '2'),
    R('4', '5', '6', '5', '4', '4', '5', '5', '4', '5', '4', '4', '4', '3', '3', '2'),
    R('4', '5', '5', '5', '4', '3', '5', '4', '4', '5', '4', '3', '4', '3', '2', '2'),
    R('3', '4', '5', '4', '4', '3', '5', '4', '3', '5', '4', '3', '3', '3', '2', '1'),
    R('3', '4', '4', '4', '3', '3', '4', '4', '3', '4', '3', '3', '3', '2', '2', '1'),
    R('2', '3', '4', '3', '3', '2', '4', '3', '3', '4', '3', '2', '3', '2', '2', '1'),
    R('2', '3', '3', '3', '2', '2', '3', '3', '2', '3', '2', '2', '2', '2', '1', '1'),
    R('.', '2' * 12, '1', '1', '.'),
] + plinth(1, 14)

def _shaft(crack=False):
    return R('.' * 4, '5', '7', '6' if not crack else '3', '5', '6', '4', '4', '3', '2', '.' * 3)

COLUMN = [
    R('.' * 5, '6', '7', '.' * 9),
    R('.' * 4, '5', '8', '7', '5', '.' * 8),
    R('.' * 4, '5', '7', '6', '7', '6', '.' * 7),
    R('.' * 4, '5', '7', '6', '5', '7', '6', '.' * 6),
    R('.' * 4, '5', '7', '6', '5', '6', '6', '5', '4', '2', '.' * 3),
    _shaft(), _shaft(), _shaft(), _shaft(True), _shaft(True), _shaft(), _shaft(), _shaft(), _shaft(), _shaft(),
    R('.' * 3, '4', '6', '7', '7', '7', '7', '7', '6', '5', '4', '2', '.' * 2),
    R('.' * 3, '4', '5', '6', '6', '6', '6', '6', '5', '4', '3', '2', '.' * 2),
    R('.' * 2, '5', '7' * 8, '6', '5', '3', '.' * 2),
    R('.' * 2, '5', '6' * 8, '5', '4', '2', '.' * 2),
    R('.', '.', '4', '5' * 8, '4', '3', '2', '.', '.'),
    R('5', '4', '3', '3' * 8, '3', '2', '1', '.', '4'),
    R('3', '2', '.', '1' * 8, '1', '1', '.', '5', '3'),
]

# ───────────────────────── 조립에 쓰는 이름들 ─────────────────────────

def _merge(base, top):
    return [''.join(t if t not in '. ' else b for b, t in zip(br, tr)) for br, tr in zip(base, top)]

def _recolor(rows, m):
    return [''.join(m.get(c, c) for c in r) for r in rows]

FLOOR_DECO_ALT = _merge(FLOOR_ALT1, BLOODSTAIN)
GRASS = _merge(FLOOR, PETALS_A)
GRASS_ALT = _merge(FLOOR_ALT2, PETALS_B)
EMBERS = _merge(FLOOR, ASH_A)
EMBERS_ALT = _merge(FLOOR_ALT2, ASH_B)
FLOOR_SP = carpet()
FLOOR_SP_ALT = carpet(True)
WELL = basin(True)
EMPTY_WELL = basin(False)

WATER_RIM1, WATER_RIM2 = 's', 'c'

CHASM_FLOOR = [
    R('c' * 7, 'b', 'c' * 7, 'a'),
    R('b' * 7, 'a', 'b' * 7, 'a'),
    R('b', 'a', 'b', 'b', 'a', 'a', 'b', 'a', 'b', 'b', 'a', 'b', 'a', 'b', 'a', 'a'),
    R('Z', 'a', 'Z', 'Z', 'Z', 'a', 'Z', 'Z', 'Z', 'Z', 'a', 'Z', 'Z', 'Z', 'Z', 'Z'),
    'Z' * 16, 'Z' * 16,
    R('Z' * 4, 'b', 'Z' * 11),
    'Z' * 16, 'Z' * 16,
    R('Z' * 11, 'a', 'Z' * 4),
    'Z' * 16, 'Z' * 16,
    R('Z' * 6, 'a', 'Z' * 9),
    'Z' * 16, 'Z' * 16, 'Z' * 16,
]
CHASM_FLOOR_SP = [
    carpet()[0],
    R('t', 's', 't', 't', 'u', 't', 's', 't', 't', 's', 't', 'u', 't', 't', 's', 't'),
    R('s', 'r', 's', 't', 't', 's', 'r', 's', 't', 'r', 's', 't', 's', 's', 'r', 's'),
    R('h', 'Z', 'h', 'Z', 'i', 'Z', 'h', 'Z', 'h', 'Z', 'i', 'Z', 'h', 'Z', 'h', 'Z'),
    R('g', 'Z', 'Z', 'Z', 'h', 'Z', 'Z', 'Z', 'g', 'Z', 'Z', 'Z', 'h', 'Z', 'Z', 'Z'),
] + ['Z' * 16] * 11
CHASM_WATER = [
    R('u', 'v', 'u', 't', 'u', 'u', 'v', 'u', 't', 'u', 'v', 'u', 'u', 't', 'u', 'v'),
    R('t', 'u', 'v', 't', 't', 'u', 'u', 'v', 't', 't', 'u', 'v', 't', 't', 'u', 'u'),
    R('s', 'u', 'u', 's', 's', 't', 'u', 'u', 's', 's', 't', 'u', 's', 's', 't', 'u'),
    R('r', 't', 'u', 'r', 'Z', 's', 'u', 'u', 'r', 'Z', 's', 'u', 'r', 'Z', 's', 't'),
    R('Z', 't', 'u', 'Z', 'Z', 's', 't', 'u', 'Z', 'Z', 'r', 't', 'Z', 'Z', 'r', 't'),
    R('Z', 's', 't', 'Z', 'Z', 'r', 't', 't', 'Z', 'Z', 'Z', 't', 'Z', 'Z', 'Z', 's'),
    R('Z', 's', 't', 'Z', 'Z', 'Z', 's', 't', 'Z', 'Z', 'Z', 's', 'Z', 'Z', 'Z', 's'),
    R('Z', 'r', 's', 'Z', 'Z', 'Z', 's', 's', 'Z', 'Z', 'Z', 's', 'Z', 'Z', 'Z', 'r'),
    R('Z', 'Z', 's', 'Z', 'Z', 'Z', 'r', 's', 'Z', 'Z', 'Z', 'r', 'Z', 'Z', 'Z', 'Z'),
    R('Z', 'Z', 'r', 'Z', 'Z', 'Z', 'Z', 's', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z'),
    R('Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'r', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z'),
    R('Z', 'Z', 's', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'Z', 'r', 'Z', 'Z', 'Z', 'Z'),
    'Z' * 16,
    R('Z' * 7, 'r', 'Z' * 8),
    'Z' * 16, 'Z' * 16,
]

RIM_END_L = '6653'
RIM_END_R = '5432'
QUOIN_L = '6554' + '1' + '65554'
QUOIN_R = '4332' + '1' + '43332'
RIM_V_L = ["6874", "5763", "5763", "5763", "5763", "5763", "5652", "3332"]
RIM_V_R = ["4876", "3765", "3765", "3765", "3765", "3765", "2654", "2333"]
RIM_V_CAP = '3332'
WOOD_V_L = ["oznl", "onnl", "onnl", "onnl", "onnl", "onnl", "nmml", "lkkk"]
WOOD_V_R = ["lnzo", "lnno", "lnno", "lnno", "lnno", "lnno", "lmmn", "kkkl"]
WOOD_V_CAP = 'lllk'
WOOD_BAND = SHELF_A[:4]
WOOD_END_L = 'zonk'
WOOD_END_R = 'lkkk'
SHELF_END_L = 'zonk' + 'o' * 11 + 'k'
SHELF_END_R = 'mlkk' + 'k' * 12
WOODEN_TOPS = True

WALL_DECO = WINDOW
WALL_DECO_ALT = TAPESTRY
DECO_ALT_ON_ALT = False

_CRYSTAL = {'o': 'V', 'z': 'V', 'n': 'U', 'm': 'U', 'l': 'T', 'k': 'T', 'x': 'U', 'y': 'V', 'w': 'T', 'q': 'T', '9': 'V'}
DOOR_CRYSTAL = DOOR[:5] + _recolor(DOOR[5:14], {k: v for k, v in _CRYSTAL.items()}) + DOOR[14:]
# 돌 부분(숫자)은 그대로 두고 나무·쇠만 수정으로
DOOR_CRYSTAL = [''.join((_CRYSTAL.get(c, c) if c not in '0123456789' or c == '9' else c) for c in r) if 2 <= i <= 13 else r
                for i, r in enumerate(DOOR)]
SIDE_LEAF_CRYSTAL = [r[0] + ''.join(_CRYSTAL.get(c, c) for c in r[1:5]) + r[5] for r in SIDE_LEAF]
MINI_LOCK = [".xx.", "x..x", "y99x", "ypyx", "wxxq"]

EXIT_ARCH = [
    "................",
    "................",
    "......6776......",
    ".....67007 4.....".replace(' ', '')[:16],
    "....6700000 4....".replace(' ', '')[:16],
    "...670000000 4...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...600000000 3...".replace(' ', '')[:16],
    "...6aaaaaaaa 3...".replace(' ', '')[:16],
    "...5bbbbbbbb 2...".replace(' ', '')[:16],
    "...5cccccccc 2...".replace(' ', '')[:16],
    "...1aaaaaaaa 1...".replace(' ', '')[:16],
]
UNLOCKED_EXIT = _merge(WALL, EXIT_ARCH)
_BARS = [r[:4] + ''.join('x' if (x % 2 == 0 and c in '0abc') else c for x, c in enumerate(r[4:12], 4)) + r[12:]
         for r in EXIT_ARCH]
_BARS = [r if i not in (7, 11) else r[:4] + ''.join('w' if c in '0abcx' else c for c in r[4:12]) + r[12:]
         for i, r in enumerate(_BARS)]
LOCKED_EXIT = _merge(WALL, _BARS)

STATUE = ARMOR
STATUE_SP = LORDSTATUE
REGION_DECO = FONT
REGION_DECO_ALT = COLUMN
ALCHEMY = CAULDRON
HIGH_GRASS = [rose_bush(0), rose_bush(1)]
FURROWED = [trampled(0), trampled(1)]

# ═════════════════════════ 2차: 다시 찍은 칸들 ═════════════════════════

FLOOR = [  # 기본 바닥은 고르게 (금·어두운 돌은 대체 칸에서만)
    "feeeeedafeeeeeda",
    "edddddcaedddddca",
    "edddddcaedddddca",
    "edcdddcaedddddca",
    "edddddcaeddddeca",
    "edddddcaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
    "feeeeedafeeeeeda",
    "edddddcaedddddca",
    "edddddcaedddddca",
    "eddeedcaeddcddca",
    "eddeddcaedddddca",
    "edddddcaedddddca",
    "dcccccbadcccccba",
    "aaaaaaaaaaaaaaaa",
]

# 꽃잎은 2~3칸짜리 모양 + 바닥에 지는 그림자(b), 떨어진 장미 송이 하나
PETALS_A = [
    "................",
    "................",
    "..vu............",
    "..utb......uv...",
    "...b.......tsb..",
    "............b...",
    "................",
    "................",
    "................",
    ".......vu.......",
    "......vtub......",
    "......stb.......",
    ".......b...uv...",
    "...vu......stb..",
    "...tsb.......b..",
    "................",
]
PETALS_B = [
    "................",
    "...........vu...",
    ".uv........tsb..",
    ".tsb.........b..",
    "..b.............",
    ".........J......",
    ".......vuJ......",
    "......vtus......",
    "......stsb......",
    ".......bb.......",
    "................",
    ".............vu.",
    "..vu.........ts.",
    "..tsb.........b.",
    "...b............",
    "................",
]
GRASS = _merge(FLOOR, PETALS_A)
GRASS_ALT = _merge(FLOOR_ALT2, PETALS_B)
EMBERS = _merge(FLOOR, ASH_A)

def rose_bush(v):
    """가시 장미 덤불 16x24: 비늘처럼 겹친 잎(윗면 밝게), 사이사이 깊은 그늘, 검붉은 장미 송이(밝은 심)"""
    a = [
        "................",
        "................",
        "................",
        "......GGG.......",
        ".....GXJIG.GG...",
        "....GXJJIHGXJG..",
        "...GXJIHGtvuGIG.",
        "...GJIHGHvYsHG..",
        "..GXJGGIGussIHG.",
        "..GJIHGXJGGIGXJG",
        ".GXIHGXJJIGXJIHG",
        ".GJHtvuGIHGJIHG.",
        "GXJGvYsHGXJGXJG.",
        "GJIGussIGJIHJIHG",
        "GIHGGGHGXJIGtvuG",
        ".GXJIGXJIHGHvYsG",
        ".GJIHGJIHGXJussG",
        "GXJGXJGHGJIHGGHG",
        "GJIHJIHGXJGtvuG.",
        "GIHGIHGXJIHvYsG.",
        ".GHGGHGJIHGussG.",
        "..GG.GHGGHGGHG..",
        "....l.k..l.k....",
        "....k....k......",
    ]
    if v == 0:
        return a
    b = [r[::-1] for r in a]
    # 뒤집은 그림에서 장미 송이 모양만 다시 바로잡음 (밝은 면이 왼쪽 위)
    fixed = []
    for r in b:
        fixed.append(r.replace('uvt', 'tvu').replace('sYv', 'vYs').replace('ssu', 'uss'))
    return fixed

def trampled(v):
    a = [
        "................",
        "................",
        "................",
        "................",
        ".....G....GG....",
        "....GXG..GXJG...",
        "..G.GJIG.GJIG...",
        ".GXGGIHGGIHG.vu.",
        ".GJIGHGIJHG..tsb",
        "..GIHGGXJIG...b.",
        ".vuGHGXJIHGG....",
        ".tsbGGJIHGXJG...",
        "..bGXJGHGJIHG.u.",
        "..GJIHGIGHIHG.sb",
        ".GHIGHIGHGIHGG..",
        "..GHGG.l.GHGG...",
        "...l..k...l.....",
        "................",
    ]
    return a if v == 0 else [r[::-1].replace('bsu', 'usb').replace('bst', 'tsb').replace('uv', 'vu').replace('st', 'ts') for r in a]

LORDSTATUE = [
    "................",
    "...6........4...",
    "...64.34543.43..",
    "..65436C7C53432.",
    "..6543678753432.",
    "..6543367533332.",
    "..6544345433332.",
    ".66554444443332.",
    R('.', '6', '5', '5', '4', '6', '7', '7', '7', '7', '6', '4', '3', '3', '2', '.'),
    R('.', '6', '5', '4', '6', '7', '8', '7', '7', '6', '7', '6', '3', '3', '2', '.'),
    R('.', '6', '5', '4', '4', '5', '6', '6', '6', '5', '5', '4', '3', '3', '2', '.'),
    R('6', '5', '5', '4', '3', '4', '4', '3', '4', '4', '3', '4', '3', '3', '2', '2'),
    R('6', '5', '5', '4', '3', '4', '4', '3', '4', '4', '3', '4', '3', '3', '2', '1'),
    R('6', '5', '4', '4', '3', '4', '4', '3', '4', '4', '3', '4', '3', '2', '2', '1'),
    R('6', '5', '4', '4', '3', '4', '4', '3', '4', '3', '3', '4', '3', '2', '2', '1'),
    R('6', '5', '4', '3', '3', '4', '4', '3', '4', '3', '3', '3', '3', '2', '2', '1'),
    R('6', '5', '4', '3', '3', '4', '3', '3', '4', '3', '3', '3', '2', '2', '1', '1'),
    R('6', '4', '4', '3', '3', '4', '3', '3', '3', '3', '2', '3', '2', '2', '1', '1'),
    R('5', '4', '4', '3', '2', '3', '3', '2', '3', '3', '2', '3', '2', '1', '1', '1'),
    R('5', '4', '3', '3', '2', '3', '3', '2', '3', '2', '2', '2', '2', '1', '1', '1'),
    R('4', '3', '3', '2', '2', '3', '2', '2', '2', '2', '2', '2', '1', '1', '1', '1'),
    R('.', '2' * 10, '1', '1', '1', '1', '.'),
] + plinth(1, 14)
STATUE_SP = LORDSTATUE
HIGH_GRASS = [rose_bush(0), rose_bush(1)]
FURROWED = [trampled(0), trampled(1)]

# ── 문: 위 4줄은 윗칸(문 위 겹침)에 걸치는 뾰족 아치 머리, 아래 16줄은 문 칸 ──
DOOR20 = [
    R('.' * 7, '7', '6', '.' * 7),
    R('.' * 6, '7', '7', '5', '4', '.' * 6),
    R('.' * 5, '7', '6', '1', '1', '5', '4', '.' * 5),
    R('.' * 4, '7', '6', '1', 'n', 'n', '1', '5', '4', '.' * 4),
    R('6', '6', '6', '7', '6', '1', 'o', 'n', 'n', 'm', '1', '5', '4', '4', '4', '3'),
    R('6', '6', '7', '6', '1', 'o', 'n', 'n', 'n', 'n', 'm', '1', '5', '4', '4', '3'),
    R('6', '7', '6', '1', 'o', 'n', 'm', 'n', 'n', 'm', 'n', 'm', '1', '5', '4', '3'),
    R('7', '6', '1', 'onmnnmnnml', '1', '5', '4'),
    R('7', '6', '1', 'xywwwywwyq', '1', '5', '4'),
    R('6', '5', '1', 'nmlmmlmmlk', '1', '4', '3'),
    R('7', '6', '1', 'onmnnmyxml', '1', '5', '4'),
    R('6', '5', '1', 'onmnnmxqml', '1', '4', '3'),
    R('7', '6', '1', 'onmnnmnnml', '1', '5', '4'),
    R('7', '6', '1', 'xywwwywwyq', '1', '5', '4'),
    R('6', '5', '1', 'nmlmmlmmlk', '1', '4', '3'),
    R('7', '6', '1', 'onmnnmnnml', '1', '5', '4'),
    R('6', '5', '1', 'onmnnmnnml', '1', '4', '3'),
    R('5', '4', '1', 'lkkkkkkkkk', '1', '3', '2'),
    R('4', '3', '1', 'bbbbbbbbbb', '1', '2', '2'),
    R('2', '2', '1', 'aaaaaaaaaa', '1', '1', '1'),
]

def _inner(y, x):
    """문짝 자리인가 (아치 안쪽)"""
    rng = {3: (7, 8), 4: (6, 9), 5: (5, 10), 6: (4, 11)}
    lo, hi = rng.get(y, (3, 12))
    return 2 <= y <= 17 and lo <= x <= hi

def _door_variant(kind):
    rows = [list(r) for r in DOOR20]
    for y in range(20):
        for x in range(16):
            if not _inner(y, x):
                continue
            c = rows[y][x]
            if kind == 'open':
                rows[y][x] = '0' if y <= 12 else ('a' if y <= 14 else 'b')
            elif kind == 'crystal':
                rows[y][x] = _CRYSTAL.get(c, c)
    if kind == 'open':
        for y in range(7, 18):  # 안쪽 왼편으로 젖혀진 문짝
            rows[y][3] = 'y' if y in (8, 13) else 'o'
            rows[y][4] = 'x' if y in (8, 13) else 'm'
        rows[17][3], rows[17][4] = 'l', 'k'
    if kind == 'locked':
        for dy, r in enumerate(PADLOCK):
            for dx, c in enumerate(r):
                if c != '.':
                    rows[9 + dy][5 + dx] = c
    if kind == 'crystal':
        for dy, r in enumerate(CRYSTAL_LOCK):
            for dx, c in enumerate(r):
                if c != '.':
                    rows[9 + dy][5 + dx] = c
    return [''.join(r) for r in rows]

DOORS = {k: (_door_variant(k) if k != 'closed' else DOOR20) for k in ('closed', 'open', 'locked', 'crystal')}

# ── 3차: 풀 = 돌 틈의 이끼 + 시든 장미 꽃잎 (점이 고르게 흩뿌려진 느낌 대신 줄눈을 따라 자란 이끼) ──
MOSS_A = [
    "................",
    ".......I........",
    ".......J........",
    "......XI........",
    ".......I....vu..",
    ".......H....tsb.",
    "......JI.....b..",
    "..HIJIXJIJ......",
    "........J.......",
    "........I.......",
    "................",
    "...vu...........",
    "...tsb..........",
    "....b.........X.",
    "..............IJ",
    "..........HIJIXI",
]
MOSS_B = [
    "................",
    "................",
    "..........vu....",
    "..........tsb...",
    "...........b....",
    "................",
    "........JI......",
    ".......XIJIHI...",
    "................",
    "......JI........",
    ".......I........",
    ".......J........",
    "..vu...I........",
    "..tsb..H........",
    "...b...IX.......",
    "...HIJIXJIH.....",
]
GRASS = _merge(FLOOR, MOSS_A)
GRASS_ALT = _merge(FLOOR_ALT2, MOSS_B)
