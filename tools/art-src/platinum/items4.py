# 도박사 전용 상점 물건 그림 4판 (12-20 저녁): 3판(원작식 외곽선·적은 색)을 바탕으로 더 자세히 + 새 물건 12종
#  - 영약 4종은 병 모양을 저마다 다르게(모래시계 병·리본 단 둥근 병·띠 두른 시험관·눈 붙은 삼각 플라스크)
#  - 새 물건: 음식 4(플래티넘 스테이크·금박 마카롱·바니의 당근 케이크·잭팟 칵테일),
#    소모품 4(행운의 주사위·비상 탈출 칩·연막 카드·응급 붕대), 금화 장치 4(황금 향로·황금 인장·황금 모래시계·황금 저울)
#  - sprites/items.png 51줄 16칸 + 52줄 15칸 (ItemSpriteSheet.MOD_PLAT 차례 0~30)
# 실행: python3 items4.py [write]
import sys
from PIL import Image
import items3 as I3
from items3 import C, OL, GL, PL, PA

A = I3.A
OUT = I3.OUT

def draw(rows, pal, name='?'):
    w = max(len(r) for r in rows)
    for i, r in enumerate(rows):
        if len(r) != w: print('줄 너비 다름', name, i, len(r), w)
        for ch in r:
            if ch not in '.a' and ch not in pal: print('색 없음', name, repr(ch))
    return I3.draw([r.ljust(w, '.') for r in rows], pal)

GOLD = {'y': C('fff8b0'), 'Y': C('ffe262'), 'o': C('eea616'), 'O': C('d97a00'), 'z': C('a34c0f')}

def liquid(i, j, k, l, m):
    return {'i': C(i), 'j': C(j), 'k': C(k), 'l': C(l), 'm': C(m)}

# ---------- 영약 ----------
def reversal():   # 역전: 모래시계 병 — 보랏빛 물약이 위쪽 방울에 거꾸로 고여 있고 아래 방울엔 기포가 올라감
    return draw([
     "...aaaaa...",
     "..aqpppra..",
     "..arrrrsa..",
     "...afgha...",
     "..afjjiha..",
     ".aejjiikga.",
     ".aeiikklga.",
     "..agkllga..",
     "...ahmha...",
     "..afaaaha..",
     ".aeaakaaga.",
     ".aeaaaajga.",
     ".agajaaaha.",
     "..ahhhhha..",
     "...aaaaa...",
    ], {**GL, **PL, **liquid('c890ff', 'f2dcff', 'a050e8', '7028b8', '481478')}, 'reversal')

def fortune():    # 행운: 둥근 병 + 목에 붉은 리본, 금빛 물약 속 금박 반짝임
    return draw([
     "....aaaa....",
     "...aqppra...",
     "...arrrsa...",
     "..atuaaua...",
     "..aautuaa...",
     "...aefha....",
     "..aeaaaga...",
     ".aeaaaaaga..",
     "aefjjjjiiga.",
     "aejiifikkga.",
     "aeiikkkfkga.",
     "agikfkkllga.",
     ".agkklllga..",
     "..ahhhhha...",
     "...aaaaa....",
    ], {**GL, **PL, **liquid('ffe262', 'fff8b0', 'eea616', 'd97a00', 'a34c0f'),
        't': C('ff5c5c'), 'u': C('a0101e')}, 'fortune')

def laststand():  # 배수진: 은 띠 세 줄을 두른 긴 시험관, 핏빛 물약
    return draw([
     "..aaaa..",
     ".aqppra.",
     ".arrrsa.",
     "..afha..",
     ".apqpra.",
     ".afjjha.",
     ".aejiga.",
     ".aeiiga.",
     ".apqpra.",
     ".aekkga.",
     ".agklga.",
     ".aglmga.",
     ".apqpra.",
     "..ahha..",
     "...aa...",
    ], {**GL, **PL, **liquid('ff5428', 'ff9a78', 'ec2208', 'b3001e', '7a0016')}, 'laststand')

def focus():      # 필중: 삼각 플라스크 + 눈 그림 딱지, 청록 물약
    return draw([
     "....aaaa....",
     "...aqppra...",
     "...arrrsa...",
     "....afha....",
     "....afha....",
     "...afaaha...",
     "...aeaaga...",
     "..aejjjiga..",
     "..aeiwwkga..",
     ".aeiwxxwkga.",
     ".agiiwwklga.",
     "aeikkkkllmga",
     "agkklllmmmha",
     ".ahhhhhhhha.",
     "..aaaaaaaa..",
    ], {**GL, **PL, **liquid('7ee8f0', 'e0fcff', '30b8d8', '1a80a8', '0e5070'),
        'w': C('fff4d0'), 'x': C('2a1a3a')}, 'focus')

# ---------- 아르카나 카드: 백지 카드(크림색·금테·보랏빛 물음표) + 뒤에 비치는 보랏빛 카드 ----------
def arcana():
    return draw([
     "....aaaaaaaa.",
     "....aJJJJJJKa",
     "aaaaaaaaaaJKa",
     "ayYYYYYYoaJKa",
     "aYddddddOaJKa",
     "aYddDDddOaJKa",
     "aYdDcdDdOaJKa",
     "aYddcdDdOaKKa",
     "aYdddDcdOaKKa",
     "aYdddDcdOaKaa",
     "aYddcccdOaa..",
     "aYdddDddOa...",
     "aYccccccOa...",
     "aoOOOOOOza...",
     "aaaaaaaaaa...",
    ], {**GOLD, 'd': C('fff4d0'), 'c': C('d9c9a1'), 'D': C('8a5ad0'), 'J': C('8a5ad0'), 'K': C('5a3498')}, 'arcana')

# ---------- 미니 앙크: 은빛 + 붉은 보석, 고리 안쪽 그늘 ----------
def ankh():
    return draw([
     ".aaaaaa.",
     "aaqqqpaa",
     "aqraapsa",
     "aqraapsa",
     "aapqprsa",
     ".aaqraaa",
     "aqqqtprа".replace('а', 'a'),
     "aprrurrs",
     "aaaqraaa",
     "..aqra..",
     "..aqra..",
     "..aprs..",
     "..apsa..",
     "..aaaa..",
    ], {**PL, 't': C('ff7a5a'), 'u': C('b3001e')}, 'ankh')

# ---------- 부착물 (3판 + 손질) ----------
def whetstone():   # 숫돌: 물기 어린 윗면 줄 + 아랫면 거친 점
    return draw([
     "..aaaaaaa..",
     ".affffffba.",
     "abbffbbccda",
     "abfbbbcccda",
     "abbbcbcdcda",
     "acccccddeda",
     ".adddedeea.",
     "..aaaaaaa..",
    ], {'b': C('a9b4bd'), 'c': C('848f9a'), 'd': C('5f6a76'), 'e': C('454d57'), 'f': C('e8f0f4')}, 'whet')

def bell():        # 서리 방울: 위 고리 + 얼음빛 종 + 아래 추, 표면 서리 반짝
    return draw([
     "....aaa....",
     "...apaqa...",
     "....aaa....",
     "...abbca...",
     "..abfbcca..",
     "..abbbcca..",
     ".abfbbccda.",
     ".abbbcfcda.",
     "abbbccccdda",
     "addddddddda",
     ".aaaeeeaaa.",
     "....aaa....",
    ], {**PL, 'b': C('c8f0ff'), 'c': C('8ad0f0'), 'd': C('4a98d0'), 'e': C('2a5a98'), 'f': C('ffffff')}, 'bell')

def fang():        # 송곳니: 끈에 꿴 송곳니 (위에 갈색 끈 고리)
    return draw([
     "...aaaaa...",
     "..avvwwwa..",
     "..aaaaaaa..",
     "..abbbbcca.",
     "..abfbbcda.",
     "...abbcdda.",
     "...abbcda..",
     "...abcdda..",
     "....abcda..",
     "....abcda..",
     ".....acda..",
     ".....aea...",
     ".....aa....",
    ], {'b': C('fffdf2'), 'c': C('e5e2cf'), 'd': C('b3b0a1'), 'e': C('807d73'), 'f': C('ffffff'),
        'v': C('a67336'), 'w': C('815828')}, 'fang')

# ---------- 부적: 위 접힌 끈 + 색 무늬 + 아래 붉은 도장 ----------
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
     "acdddba",
     "acdnuba",
     "acdddba",
     "abbbbea",
     "aaaaaaa",
    ]
    rows = []; si = 0
    for r in base:
        if 'S' in r:
            r = r.replace('SSS', sym[si].replace('.', 'd')); si += 1
        rows.append(r)
    return draw(rows, {**PA, 't': C('ff5c5c'), 'u': C('a0101e'), 'n': C('e02828'), 'k': C(k), 'l': C(l)}, 'tal')

# ---------- 새 음식 ----------
def steak():       # 플래티넘 스테이크: 석쇠 자국·마블링, 위에 은박 한 조각, 왼쪽 뼈
    return draw([
     ".....aaaaaa....",
     "...aabbbqqbaa..",
     "..abbFbbbpqcda.",
     ".abbbeFbbebcdda",
     "awwbbbebFbecdda",
     "awwbFbbebbbcdda",
     "aawbbbFbbebcdea",
     ".acbbebbbbccdea",
     "..accddddddddea",
     "...aaeeeeeeeea.",
     ".....aaaaaaaa..",
    ], {**PL, 'b': C('c0603a'), 'c': C('8a3a22'), 'd': C('6a2818'), 'e': C('4a1a10'), 'F': C('f0b090'),
        'w': C('fffdf2')}, 'steak')

def macaron():     # 금박 마카롱: 연보라 꼬끄 + 크림 + 금박 조각
    return draw([
     "...aaaaaa...",
     "..abbYbbca..",
     ".abYbbbbcda.",
     "abbbbbbccdda",
     "addddddddeea",
     "awwwwwwwwwva",
     "abbYbbbbccda",
     "acbbbbbccdda",
     ".acdddddddea",
     "..aaaaaaaa..",
    ], {**GOLD, 'b': C('e8c8f0'), 'c': C('c8a0e0'), 'd': C('9a70c0'), 'e': C('6a4890'),
        'w': C('fff8ec'), 'v': C('e8d8c0')}, 'macaron')

def cake():        # 바니의 당근 케이크: 조각 케이크 + 크림 + 당근 장식
    return draw([
     "......aaa....",
     ".....aGHa....",
     "....aaGaa....",
     "...aOooaa....",
     "..aaaOaawwaa.",
     ".awwwwwwwwwwa",
     "aWwwwwwwwwwva",
     "aCCCCCCCCccca",
     "awwwwwwwwwwva",
     "aCCcCCCCcCcca",
     "aCCCCCCCcccda",
     ".aaaaaaaaaaa.",
    ], {**GOLD, 'G': C('6ad06a'), 'H': C('2e8a3a'), 'w': C('fff8ec'), 'W': C('ffffff'), 'v': C('e8d8c0'),
        'C': C('d88a4a'), 'c': C('b0663a'), 'd': C('8a4a2a')}, 'cake')

def cocktail():    # 잭팟 칵테일: 마티니 잔 + 붉은 칵테일 + 체리 + 금 빨대 테
    return draw([
     ".........aaa.",
     "........aRSa.",
     "........aSTa.",
     "aaaaaaaaaaaa.",
     "afjjjjjjjjga.",
     ".aeiiiiikga..",
     "..aeiikkga...",
     "...aeikga....",
     "....aega.....",
     ".....ag......",
     ".....ag......",
     ".....ag......",
     "...aaghaa....",
     "..aeeeeggha..",
     "...aaaaaa....",
    ], {**GL, **liquid('ff5c8a', 'ffc0d4', 'e0285a', 'a0103a', '700020'),
        'R': C('ff6a6a'), 'S': C('c81030'), 'T': C('6ad06a')}, 'cocktail')

# ---------- 새 소모품 ----------
def die():         # 행운의 주사위: 흰 주사위(윗면 밝음·오른쪽 그늘), 금빛 눈 다섯
    return draw([
     ".aaaaaaaaa.",
     "aqqqqqqqqpa",
     "aqYqqqqYqra",
     "aqqppqppqra",
     "aqqqqYqqqra",
     "aqppqqqppra",
     "aqYqqqqYqra",
     "appppppprsa",
     "arrrrrrrrsa",
     ".aaaaaaaaa.",
    ], {**PL, 'Y': C('d97a00')}, 'die')

def escape_chip(): # 비상 탈출 칩: 초록 칩 + 흰 위쪽 화살표(계단으로)
    return draw([
     "...aaaaa...",
     "..abwbwca..",
     ".abbbwbcca.",
     "awbbwwwccwa",
     "abbwwwwwcda",
     "awbbbwbccwa",
     "abbbbwbccda",
     "awcbbwbcdwa",
     ".acccccdda.",
     "..adwdwda..",
     "...aaaaa...",
    ], {'b': C('6ad06a'), 'c': C('2e9a3a'), 'd': C('1a6a28'), 'w': C('f4fff0')}, 'escape')

def smoke_card():  # 연막 카드: 검은 카드 + 잿빛 연기 소용돌이, 은테
    return draw([
     "aaaaaaaaaa",
     "aprrrrrrsa",
     "arkkkkkkka",
     "arkkkmmkka",
     "arkkmMMmka",
     "arkmmMmmka",
     "armMMmmMma",
     "armmmmmmma",
     "arkmmkmmka",
     "arkkkkkkka",
     "asssssssza",
     "aaaaaaaaaa",
    ], {**PL, 'k': C('2a2630'), 'm': C('8a8694'), 'M': C('d8d4e0'), 'z': C('4a4f60')}, 'smoke')

def bandage():     # 응급 붕대: 말린 흰 붕대 + 붉은 십자 + 풀린 끝
    return draw([
     "..aaaaaaa....",
     ".awwwwwwca...",
     "awvvwwwwcda..",
     "avwvwwRwcda..",
     "avvvwRRRcda..",
     "avwvwwRwcdaaa",
     "awvvwwwwcdwwa",
     ".awwwwwwcdcca",
     "..aaaaaaaaaa.",
    ], {'w': C('fffdf2'), 'v': C('d8d4c4'), 'c': C('b3b0a1'), 'd': C('807d73'), 'R': C('e02828')}, 'bandage')

# ---------- 금화 장치 ----------
def censer():      # 황금 향로: 사슬에 매달린 금빛 향로, 구멍에서 연기
    return draw([
     ".....a.....",
     "....aOa....",
     "....aoa..a.",
     "....aOa.ama",
     "...aaoaaama",
     "..ayYYYoa..",
     ".ayYzYzYoa.",
     "aYYYYYYYoOa",
     "aYzYzYzYoOa",
     "aoYYYYYoOza",
     ".aoooOOOza.",
     "..aaOzOaa..",
     "...aOOza...",
     "...aaaaa...",
    ], {**GOLD, 'm': C('c8c4d0')}, 'censer')

def seal():        # 황금 인장: 둥근 손잡이(루비)·잘록한 목·도장 면
    return draw([
     "...aaaa...",
     "..ayYYoa..",
     "..aYttOa..",
     "..aoYOza..",
     "...aYOa...",
     "...aYOa...",
     "..aYYOOa..",
     ".ayYYYoOa.",
     "aYYYYYYoOa",
     "aoooooOOza",
     "auuuuuuuva",
     "aaaaaaaaaa",
    ], {**GOLD, 't': C('ff5c5c'), 'u': C('c81030'), 'v': C('7a0016')}, 'seal')

def hourglass():   # 황금 모래시계: 금 틀·유리·흘러내리는 금모래
    return draw([
     "aaaaaaaaaa",
     "ayYYYYYYoa",
     "aoOOOOOOza",
     ".aeYYYYga.",
     ".aeyYYoga.",
     "..aeYoga..",
     "...aega...",
     "...agYa...",
     "..aeaYga..",
     ".aeaaoaga.",
     ".aeYYoOga.",
     "ayYYYYYYoa",
     "aoOOOOOOza",
     "aaaaaaaaaa",
    ], {**GOLD, **GL}, 'hourglass')

def scales():      # 황금 저울: 가운데 기둥과 팔, 양쪽 접시(한쪽에 금화)
    return draw([
     "......aa......",
     ".....aYoa.....",
     "aaaaaayYaaaaaa",
     "ayYYYYYYYYYYoa",
     "aaoaaaYOaaaOaa",
     ".ao...aYa..Oa.",
     "ao.oa.aYa.aOza",
     "aYYYoaaYa.aOza",
     ".aooa.aYaaYYoa",
     "......aYa.aoa.",
     ".....aYYOa....",
     "....ayYYoOa...",
     "....aaaaaaa...",
    ], {**GOLD}, 'scales')

def items():
    return [
        reversal(), fortune(), laststand(), focus(),
        arcana(), ankh(),
        whetstone(), I3.feather(), I3.ribbon(), I3.chip(), bell(), I3.knot(), fang(),
        talisman([".k.", ".kk", "kkl", "lll"], 'ff9a3c', 'e04010'),
        talisman([".k.", "kkk", "klk", ".l."], '8ee05a', '3a9a28'),
        talisman(["kkk", ".k.", ".k.", ".l."], 'fff06a', 'c8a018'),
        talisman(["k.k", ".k.", "k.k", "..."], '8ad8ff', '3a88d0'),
        talisman(["..k", ".k.", "kkl", ".l."], 'c89aff', '7a3ad8'),
        I3.platinum_chip(),
        steak(), macaron(), cake(), cocktail(),
        die(), escape_chip(), smoke_card(), bandage(),
        censer(), seal(), hourglass(), scales(),
    ]

def preview(ims, path, z=7):
    pv = Image.new('RGBA', (10 * 18, ((len(ims) + 9) // 10) * 18), (40, 36, 46, 255))
    for i, im in enumerate(ims): pv.alpha_composite(im, ((i % 10) * 18 + 1, (i // 10) * 18 + 1))
    pv.resize((pv.width * z, pv.height * z), Image.NEAREST).save(path)

if __name__ == '__main__':
    ims = items()
    preview(ims, OUT + 'items4_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        for n, im in enumerate(ims):
            x = (n % 16) * 16; y = (50 + n // 16) * 16
            it.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); it.alpha_composite(im, (x, y))
        it.save(A + 'sprites/items.png')
        print('written', len(ims))
