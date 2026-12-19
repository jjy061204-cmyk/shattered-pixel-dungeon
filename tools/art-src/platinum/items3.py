# 도박사 전용 상점 물건 그림 3판 (12-20): 원작 녹픽던 아이템 도트 방식으로 다시 찍음
#  - 원작처럼: 반투명 검은 외곽선(0,0,0,102), 재질마다 3~5색, 왼쪽 위 빛, 작은 크기(16칸 안 가운데)
#  - 유리·마개·양피지 색은 원작 물약·두루마리 팔레트를 그대로 씀
#  - sprites/items.png 51줄 + 52줄 1~3칸 (ItemSpriteSheet.MOD_PLAT 차례) 만 덮음. 슬롯 릴 그림은 items2.py 그대로
# 실행: python3 items3.py [write]
import sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/px3/'

def C(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

OL = (0, 0, 0, 102)
# 원작 물약 유리
GL = {'e': C('cccccc'), 'f': C('ffffff'), 'g': C('999999'), 'h': C('808080')}
# 플래티넘(은백) 4색
PL = {'p': C('dfe3ee'), 'q': C('ffffff'), 'r': C('9aa1b8'), 's': C('6a7088')}
# 원작 두루마리 양피지
PA = {'b': C('b39f72'), 'c': C('d9c9a1'), 'd': C('fff4d0'), 'e': C('9d8861'), 'f': C('715e47')}

def draw(rows, pal):
    h = len(rows); w = max(len(r) for r in rows)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    ox = (16 - w) // 2; oy = (16 - h) // 2
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.': continue
            px[ox + x, oy + y] = OL if ch == 'a' else pal[ch]
    return im

# ---------- 영약 4종: 어깨가 각진 병 + 플래티넘 마개 (원작 물약과 다른 실루엣) ----------
TONIC = [
 "...aaaa...",
 "..aqpppa..",
 "..apprsa..",
 "...aaaa...",
 "...afga...",
 "..afaaha..",
 ".afaaaaha.",
 "afjjjjiiga",
 "aejiiiikga",
 "aeiiikklga",
 "agikkklmga",
 "agkklllmha",
 ".ahhgghha.",
 "..aaaaaa..",
]
def tonic(i, j, k, l, m):
    return draw(TONIC, {**GL, **PL, 'i': C(i), 'j': C(j), 'k': C(k), 'l': C(l), 'm': C(m)})

# ---------- 아르카나 카드: 금 테두리 보랏빛 카드, 가운데 별 ----------
ARCANA = [
 "aaaaaaaaaa",
 "abbbbbbbca",
 "abiiiiijca",
 "abijjjjkca",
 "abijkfjkca",
 "abjkfffkca",
 "abjjkfkkca",
 "abijjkjkca",
 "abijkkkkca",
 "abjkkkkkca",
 "abcccccdca",
 "acdddddddа".replace('а', 'a'),
 "aaaaaaaaaa",
]
def arcana():
    return draw(ARCANA, {'b': C('ffe262'), 'c': C('d97a00'), 'd': C('a34c0f'),
                         'i': C('b98cf0'), 'j': C('8a5ad0'), 'k': C('5a3498'), 'f': C('fff8b0')})

# ---------- 미니 앙크: 원작 앙크를 줄인 은빛 앙크 + 붉은 보석 ----------
ANKH = [
 ".aaaaaa.",
 "aaqqqpaa",
 "aqraapra",
 "aqraapra",
 "aaprpraa",
 "aaaqraaa",
 "aqqqtprа".replace('а', 'a'),
 "aprrrrra",
 "aaaqraaa",
 "..aqra..",
 "..aqra..",
 "..apsa..",
 "..aaaa..",
]
def ankh():
    return draw(ANKH, {**PL, 't': C('ff5428')})

# ---------- 부착물 7종: 위에 작은 은 고리 하나 + 장식 (원작 장신구 크기) ----------
# 원작 장신구(쥐 해골·석화 씨앗 등)처럼 고리 없이 물건만 찍음
def charm(rows, pal):
    return draw(rows, pal)

def whetstone():   # 숫돌: 길쭉한 회청색 숫돌, 윗면 밝은 날 선
    return charm([
     "..aaaaaaa..",
     ".affffffba.",
     "abbbbbbccda",
     "abfbbbcccda",
     "abbbcccddda",
     "acccccdddea",
     ".adddddeea.",
     "..aaaaaaa..",
    ], {'b': C('a9b4bd'), 'c': C('848f9a'), 'd': C('5f6a76'), 'e': C('454d57'), 'f': C('e8f0f4')})

def feather():     # 깃털: 비스듬한 흰 깃(양쪽 깃가지), 끝이 금빛 (설명: 끝이 금빛으로 물든 하얀 깃털)
    return charm([
     "........aaaa",
     "......aabbba",
     ".....abbbbca",
     "....abbbbfca",
     "...abbbbfcca",
     "..abbbbfccda",
     "..abbbfccda.",
     ".abbbfcccda.",
     ".aiifccdaa..",
     ".aiifcdaa...",
     ".aafaaa.....",
     "afaa........",
     "aa..........",
    ], {'b': C('ffffff'), 'c': C('dde6ec'), 'd': C('aebdc8'), 'f': C('d97a00'), 'i': C('ffe262')})

def ribbon():      # 리본: 붉은 나비매듭 + 늘어진 두 끈
    return charm([
     ".aaa...aaa.",
     "abbbaaacdca",
     "abfbbkccdda",
     "abbbbkccdda",
     "abbbakacdda",
     ".aaabkcaaa.",
     "..abda.acda",
     "..aaa...aaa",
    ], {'b': C('ff5c5c'), 'c': C('e02828'), 'd': C('a0101e'), 'f': C('ffd0c8'), 'k': C('7a0016')})

def chip():        # 칩 펜던트: 플래티넘 칩을 깎은 작은 은빛 칩(하늘빛 눈금)
    return charm([
     "..aaaaa..",
     ".abfbfca.",
     "afbbbbcfa",
     "abbffbcda",
     "afbffccfa",
     "abbbccdda",
     ".afcdcfa.",
     "..aaaaa..",
    ], {'b': C('dfe3ee'), 'c': C('9aa1b8'), 'd': C('6a7088'), 'f': C('8fd8ff')})

def bell():        # 서리 방울: 얼음빛 종
    return charm([
     "....aaa....",
     "...abbca...",
     "..abfbcca..",
     "..abbbcca..",
     ".abfbbccda.",
     ".abbbcccda.",
     "abbbccccdda",
     "addddddddda",
     ".aaaeeeaaa.",
     "....aaa....",
    ], {'b': C('c8f0ff'), 'c': C('8ad0f0'), 'd': C('4a98d0'), 'e': C('2a5a98'), 'f': C('ffffff')})

def knot():        # 피의 매듭: 핏빛 끈 매듭 + 술
    return charm([
     "...aaaaa...",
     "..abbacca..",
     ".abaabaaca.",
     ".abaaicaca.",
     "..abbiicaa.",
     ".abaaicaca.",
     ".abaabaaca.",
     "..abbacca..",
     "...aiiia...",
     "...aijia...",
     "...ajkja...",
     "...aaaaa...",
    ], {'b': C('ff5c5c'), 'c': C('b3001e'), 'i': C('ec2208'), 'j': C('a0101e'), 'k': C('6a0010')})

def fang():        # 송곳니: 상아색 굽은 이빨
    return charm([
     "..aaaaaa..",
     ".abbbbcca.",
     ".abfbbcda.",
     "..abbcdda.",
     "..abbcda..",
     "..abcdda..",
     "...abcda..",
     "...abcda..",
     "....acda..",
     "....aea...",
     "....aa....",
    ], {'b': C('fffdf2'), 'c': C('e5e2cf'), 'd': C('b3b0a1'), 'e': C('807d73'), 'f': C('ffffff')})

# ---------- 부적 5종: 원작 양피지 색의 세로 부적 + 붉은 끈, 무늬 색으로 구분 ----------
def talisman(sym, k, l):
    base = [
     "..aaa..",
     "..ata..",
     "aaauaaa",
     "addddca",
     "adSSSca",
     "adSSSca",
     "adSSSca",
     "acSSSba",
     "acdddba",
     "acmmmba",
     "acdddba",
     "abbbbea",
     "aaaaaaa",
    ]
    rows = []; si = 0
    for r in base:
        if 'S' in r:
            r = r.replace('SSS', sym[si].replace('.', 'd')); si += 1
        rows.append(r)
    return draw(rows, {**PA, 't': C('ff5c5c'), 'u': C('a0101e'), 'k': C(k), 'l': C(l), 'm': C(l)})

def platinum_chip():   # 플래티넘 칩: 은백 칩 + 가장자리 눈금 + 가운데 다이아
    return draw([
     "...aaaaaa...",
     "..aqpqqpra..",
     ".aqpppppprra",
     "aqppaaaaprsa",
     "appaqkkkarsa",
     "aqpakkqkarra",
     "appakkkkarsa",
     "arpaakkaarra",
     "arraaaaarssa",
     ".arsrssrssa.",
     "..arrsrssa..",
     "...aaaaaa...",
    ], {**PL, 'k': C('8fd8ff')})

def items():
    return [
        tonic('c890ff', 'f2dcff', 'a050e8', '7028b8', '481478'),   # 역전: 보랏빛
        tonic('ffe262', 'fff8b0', 'eea616', 'd97a00', 'a34c0f'),   # 행운: 금빛
        tonic('ff5428', 'ff9a78', 'ec2208', 'b3001e', '7a0016'),   # 배수진: 핏빛
        tonic('7ee8f0', 'e0fcff', '30b8d8', '1a80a8', '0e5070'),   # 필중: 청록
        arcana(), ankh(),
        whetstone(), feather(), ribbon(), chip(), bell(), knot(), fang(),
        talisman([".k.", ".kk", "kkl", "lll"], 'ff9a3c', 'e04010'),  # 불: 불꽃
        talisman([".k.", "kkk", "klk", ".l."], '8ee05a', '3a9a28'),  # 독: 물방울
        talisman(["kkk", ".k.", ".k.", ".l."], 'fff06a', 'c8a018'),  # 마비: 못
        talisman(["k.k", ".k.", "k.k", "..."], '8ad8ff', '3a88d0'),  # 서리: 눈송이
        talisman(["..k", ".k.", "kkl", ".l."], 'c89aff', '7a3ad8'),  # 번개
        platinum_chip(),
    ]

if __name__ == '__main__':
    ims = items()
    pv = Image.new('RGBA', (16 * len(ims) + 2 * len(ims), 20), (40, 36, 46, 255))
    for i, im in enumerate(ims): pv.alpha_composite(im, (i * 18 + 1, 2))
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save(OUT + 'items3_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        for i, im in enumerate(ims):
            n = i; x = (n % 16) * 16; y = (50 + n // 16) * 16
            it.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); it.alpha_composite(im, (x, y))
        it.save(A + 'sprites/items.png')
        print('written')
