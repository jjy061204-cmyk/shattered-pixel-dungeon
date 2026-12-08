# 도박사 기본 특성 아이콘 11개 (talent_icons 375~385, 12-08)
#  원작 특성 아이콘 문법: 모서리 한 칸을 비운 단색 판, 검은 외곽선 두른 큰 그림 하나
#  판 색도 원작 구분을 따름: 1티어 음식 초록 · 감정 하늘 · 전투 남색 / 2티어 음식 연두 · 그 밖 주황·남색·하늘
# 실행: python3 talenticons.py [write]
import sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/talent_icons.png'

BG = {'food1': '#00b300', 'ident': '#00a0ff', 'navy': '#004183', 'food2': '#00ff00', 'orange': '#f27318'}
PAL = {
    'k': '#000000', 'W': '#ffffff', 'w': '#d8d8d8', 'R': '#e8202a', 'r': '#a01018', 'Y': '#ffe040', 'y': '#d0a000',
    'o': '#906000', 'T': '#e8b060', 't': '#b07830', 'B': '#3070ff', 'b': '#1840b0', 'P': '#a050e0', 'p': '#602090',
    'G': '#40d040', 'g': '#208020', 'S': '#c8f0ff', 'D': '#404040', 'L': '#a0a0a0', 'C': '#ff70c0',
}

def hexc(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

def icon(bg, rows, ox=0, oy=0):
    im = Image.new('RGBA', (16, 16), hexc(BG[bg]))
    px = im.load()
    for c in ((0, 0), (15, 0), (0, 15), (15, 15)): px[c] = (0, 0, 0, 0)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': px[ox + i, oy + j] = hexc(PAL[ch])
    return im

# 운수 좋은 식사: 빵 한 덩이 + 오른쪽 아래 하트 카드
LUCKY_MEAL = icon('food1', [
 "................",
 "................",
 "...kkkkkk.......",
 "..kTTTTTTk......",
 ".kTTtTTtTTk.....",
 ".kTTTTTTTTk.....",
 ".kTtTTtTTTk.....",
 ".ktTTTTTtTk.....",
 "..kttttttkkkkk..",
 "...kkkkkkkWWWk..",
 ".........kWRWRk.",
 ".........kWRRRk.",
 ".........kWWRWk.",
 ".........kWWWWk.",
 ".........kkkkkk.",
])

# 꾼의 눈썰미: 커다란 눈, 눈동자는 빨간 다이아
GAMBLERS_EYE = icon('ident', [
 "................",
 "................",
 "................",
 ".....kkkkkk.....",
 "...kkWWWWWWkk...",
 "..kWWWWkkWWWWk..",
 ".kWWWWkRRkWWWWk.",
 "kWWWWkRRRRkWWWWk",
 ".kWWWWkRRkWWWWk.",
 "..kWWWWkkWWWWk..",
 "...kkWWWWWWkk...",
 ".....kkkkkk.....",
])

# 첫 패: 겹친 카드 두 장(같은 숫자 = 페어)과 금빛 반짝임
OPENING_HAND = icon('navy', [
 "............Y...",
 "...........YWY..",
 "..kkkkkk....Y...",
 "..kWWWWk........",
 "..kWkWWkkkkk....",
 "..kWkWWkWWWWk...",
 "..kWkWWkWkWWk...",
 "..kWWWWkWkWWk...",
 "..kWWWWkWkWWk...",
 "..kWWWWkWWWWk...",
 "..kkkkkkWWWWk...",
 "......kWWWWWk...",
 "......kkkkkkk...",
])

# 허세: 무표정한 흰 반가면 + 노란 위쪽 화살표(다음 공격 강화)
BLUFF = icon('navy', [
 "................",
 "..........kkk...",
 ".........kkYkk..",
 "........kYYYYk..",
 "..kkkkkkYYYYYYk.",
 ".kWWWWWkkkYYkkk.",
 "kWWWWWWWWkYYk...",
 "kWkkWWWkkkkk....",
 "kWWWWWWWWWk.....",
 "kWWWWWWWWWk.....",
 ".kWWWLLWWWk.....",
 ".kWWWWWWWk......",
 "..kWWWWWk.......",
 "...kkkkk........",
])

# 축배: 샴페인 잔과 거품, 옆에 작은 카드
TOAST = icon('food2', [
 "................",
 ".....W..........",
 "...kkkkkk.W.....",
 "...kYWYYk.......",
 "...kYYWYk.......",
 "...kYYYYk.kkkkk.",
 "....kYYk..kWWWk.",
 ".....kk...kWPWk.",
 ".....kk...kPPPk.",
 ".....kk...kWPWk.",
 "....kkkk..kWWWk.",
 "...kWWWWk.kkkkk.",
 "...kkkkkk.......",
])

# 판돈 올리기: 칩 더미 + 금빛 위쪽 화살표
RAISE_STAKES = icon('navy', [
 "................",
 "...........kk...",
 "..........kYYk..",
 ".........kYYYYk.",
 "........kYYYYYYk",
 "........kkkYYkkk",
 "..kkkkkkk.kYYk..",
 ".kRWRRWRRkkYYk..",
 ".krrrrrrrkkkkk..",
 ".kBWBBWBBk......",
 ".kbbbbbbbk......",
 ".kRWRRWRRk......",
 ".krrrrrrrk......",
 ".kDWDDWDDk......",
 "..kkkkkkk.......",
])

# 손기술: 흰 장갑 손끝에 집힌 A 카드
SLEIGHT = icon('orange', [
 "................",
 "..kkkkkk....Y...",
 "..kWWWWkkkkkkk..",
 "..kWWWkWWWWWWk..",
 "..kWWWkWWRRWWk..",
 "..kWWWkWRWWRWk..",
 "..kWWWkWRWWRWk..",
 "..kWWWkWRRRRWk..",
 "..kWWWkWRWWRWk..",
 "..kWWWkWRWWRWk..",
 "..kkkkkWWWWWWk..",
 "......kWWWWWWk..",
 "......kkkkkkkk..",
])
# 위 카드에 A 글자 (빨강)
def _ace(im):
    px = im.load()
    for (x, y) in ((8, 2), (9, 2), (7, 3), (10, 3), (7, 4), (8, 4), (9, 4), (10, 4)):
        px[x, y] = hexc(PAL['R'])
    return im


# 하우스 엣지: 금화 더미 + 위의 집 지붕(하우스)
HOUSE_EDGE = icon('ident', [
 ".......kk.......",
 "......kRRk......",
 ".....kRRRRk.....",
 "....kRRRRRRk....",
 "...kkWWWWWWkk...",
 ".....kWkkWk.....",
 ".....kWkkWk.....",
 "...kkkkkkkkkk...",
 "..kYYYYkYYYYk...",
 "..kyyyykyyyyk...",
 ".kYYYYkYYYYYYk..",
 ".kyyyykyyyyyyk..",
 ".kYYYYYYYkYYYk..",
 ".kyyyyyyykyyyk..",
 "..kkkkkkkkkkk...",
])

# 예비 카드: 겹친 카드 묶음 + 초록 더하기
SPARE_CARDS = icon('navy', [
 "................",
 "...kkkkkk.......",
 "...kWWWWkk......",
 "...kWPWWkWk.....",
 "...kPPPWkWWk....",
 "...kWPWWkWWk....",
 "...kWWWWkWWk....",
 "...kkkkkkWWk....",
 "....kWWWWWWk.kk.",
 "....kkkkkkkkkGk.",
 "...........kGGGk",
 "...........kkGkk",
 "............kGk.",
 "............kk..",
])

# 올인: 칩을 한가득 밀어 넣음 — 높은 칩 더미 셋과 금빛 별
ALL_IN = icon('orange', [
 "...........Y....",
 "..........YYY...",
 "...........Y....",
 "...kkkk.........",
 "..kRWRWk..kkkk..",
 "..krrrrk.kBWBWk.",
 "..kRWRWk.kbbbbk.",
 "..krrrrkkkBWBWk.",
 "..kRWRWkDWDWbbk.",
 "..krrrrkkkkkBWk.",
 "..kRWRWkDWDWbbk.",
 "..krrrrkkkkkBWk.",
 "..kRWRWkDWDWbbk.",
 "...kkkkkkkkkkk..",
])

# 연승: 차례로 높아지는 금빛 막대 셋과 왕관
WINNING_STREAK = icon('navy', [
 "................",
 "..........k.k.k.",
 "..........kYkYk.",
 "..........kYYYk.",
 "..........kkkkk.",
 "..........kYYk..",
 "......kkk.kYyk..",
 "......kYYkkYyk..",
 "......kYykkYyk..",
 "..kkk.kYykkYyk..",
 "..kYYkkYykkYyk..",
 "..kYykkYykkYyk..",
 "..kYykkYykkYyk..",
 "..kkkkkkkkkkkk..",
])

ICONS = [LUCKY_MEAL, GAMBLERS_EYE, OPENING_HAND, BLUFF, TOAST, RAISE_STAKES, SLEIGHT, HOUSE_EDGE, SPARE_CARDS, ALL_IN, WINNING_STREAK]
FIRST = 375

if __name__ == '__main__':
    pv = Image.new('RGBA', (len(ICONS) * 18 + 2, 20), (40, 36, 46, 255))
    for i, im in enumerate(ICONS):
        pv.alpha_composite(im, (2 + i * 18, 2))
    pv.resize((pv.width * 6, pv.height * 6), Image.NEAREST).save('/tmp/talenticons_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        ti = Image.open(A).convert('RGBA')
        need = ((FIRST + len(ICONS) - 1) // 32 + 1) * 16
        if ti.height < need:
            big = Image.new('RGBA', (ti.width, need), (0, 0, 0, 0)); big.paste(ti, (0, 0)); ti = big
        for i, im in enumerate(ICONS):
            idx = FIRST + i
            x, y = (idx % 32) * 16, (idx // 32) * 16
            ti.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); ti.alpha_composite(im, (x, y))
        ti.save(A)
        print('written', ti.size)
