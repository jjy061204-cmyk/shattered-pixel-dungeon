# 어나더 마스터 특성 아이콘 11개 (talent_icons 386~396, 12-08)
#  talenticons.py(도박사)와 같은 원작 특성 아이콘 문법. 마스터는 금빛·자수정빛을 많이 씀
# 실행: python3 mastericons.py [write]
import sys
from PIL import Image
import talenticons as T
from talenticons import icon, A

T.PAL.update({'A': '#d9aeff', 'a': '#8a50d0', 'E': '#f8e8c0'})

# 황금 만찬: 닭다리 + 금빛 칩
GILDED_FEAST = icon('food1', [
 "................",
 "..kkkk..........",
 ".kTTTTk.........",
 "kTTtTTTk........",
 "kTTTTtTk........",
 "kTtTTTTk........",
 ".kTTTTkk........",
 "..kkkkWk..kkkk..",
 "......kWkkYYYYk.",
 ".......kkYyYYyYk",
 "........kYYkkYYk",
 "........kYykkyYk",
 "........kYyYYyYk",
 ".........kYYYYk.",
 "..........kkkk..",
])

# 하우스의 눈: 큰 눈, 눈동자는 금빛 칩
HOUSE_EYE = icon('ident', [
 "................",
 "................",
 "................",
 ".....kkkkkk.....",
 "...kkWWWWWWkk...",
 "..kWWWWkkWWWWk..",
 ".kWWWWkYYkWWWWk.",
 "kWWWWkYkkYkWWWWk",
 ".kWWWWkYYkWWWWk.",
 "..kWWWWkkWWWWk..",
 "...kkWWWWWWkk...",
 ".....kkkkkk.....",
])

# 금 간 아르카나: 금이 간 타로 카드 (가운데 별)
CRACKED_ARCANA = icon('navy', [
 "................",
 "....kkkkkkkk....",
 "....kEEEEEEk....",
 "....kEkEEEEk....",
 "....kEEkEYEk....",
 "....kEEEkYYk....",
 "....kEYYYkEk....",
 "....kEEYEkEk....",
 "....kEEEkEEk....",
 "....kEEkEEEk....",
 "....kEkEEEEk....",
 "....kkEEEEEk....",
 "....kEEEEEEk....",
 "....kkkkkkkk....",
])

# 냉정한 응수: 금화를 꿰뚫고 되돌아가는 칼날
COLD_COUNTER = icon('navy', [
 "................",
 "...........kk...",
 "..........kWWk..",
 ".........kWWk...",
 "..kkkk..kWWk....",
 ".kYYYYkkWWk.....",
 "kYyYYykWWk......",
 "kYYkkYWWk.......",
 "kYYkWWkYk.......",
 "kYyWWYyYk.......",
 ".kWWYYYk........",
 "kWkkkkk.........",
 "kk..............",
])

# 이계의 공명: 자수정 결정과 퍼지는 고리
RESONANCE = icon('ident', [
 "................",
 "..k..........k..",
 ".kA....kk....Ak.",
 ".kA...kAAk...Ak.",
 "kA...kAWAak...Ak",
 "kA..kAWAAaak..Ak",
 "kA..kAAAAaak..Ak",
 "kA..kAAAaaak..Ak",
 "kA...kAAaak...Ak",
 ".kA...kAak...Ak.",
 ".kA....kk....Ak.",
 "..k..........k..",
])

# 칩 이자: 칩 더미 위로 오르는 화살표
CHIP_INTEREST = icon('orange', [
 "................",
 "...........kk...",
 "..........kGGk..",
 ".........kGGGGk.",
 "........kkkGGkk.",
 "...........GG...",
 "..kkkkkk...GG...",
 ".kYYYYYYk..kk...",
 ".kyyyyyyk.......",
 ".kYYYYYYk.......",
 ".kyyyyyyk.......",
 ".kYYYYYYk.......",
 ".kyyyyyyk.......",
 "..kkkkkk........",
])

# 다시 섞기: 두 장의 카드와 도는 화살표
RESHUFFLE = icon('orange', [
 "................",
 "..kkkkk.........",
 ".kWWWWWk........",
 ".kWRWWWkkkkk....",
 ".kWWWkkWWWWWk...",
 ".kWWWkWWWRWWk...",
 ".kWWWkWWRRRWk...",
 ".kWWWkWWWRWWk...",
 "..kkkkWWWWWWk...",
 "......kkkkkk....",
 ".kk.........kk..",
 "kYk.........kYk.",
 "kYYkkkkkkkkkYYk.",
 ".kYYYYYYYYYYYk..",
 "..kkkkkkkkkkk...",
])

# 승자의 여유: 금빛 별과 하트
WINNERS_GRACE = icon('orange', [
 "................",
 ".......kk.......",
 "......kYYk......",
 "..kkkkkYYkkkkk..",
 "..kYYYYYYYYYYk..",
 "...kYYYyyYYYk...",
 "....kYYYYYYk....",
 "...kYYYkkYYYk...",
 "...kYYk..kYYk...",
 "...kkk....kkk...",
 "........kk.kk...",
 ".......kRRkRRk..",
 ".......kRRRRRk..",
 "........kRRRk...",
 ".........kRk....",
 "..........k.....",
])

# 돌파의 비결: 겹쳐 오르는 금빛 꺾쇠 다섯
BREAKTHROUGH = icon('navy', [
 "................",
 ".......kk.......",
 "......kYYk......",
 ".....kYkkYk.....",
 "....kYk..kYk....",
 "....kk.kk.kk....",
 "......kYYk......",
 ".....kYkkYk.....",
 "....kYk..kYk....",
 "....kk.kk.kk....",
 "......kAAk......",
 ".....kAkkAk.....",
 "....kAk..kAk....",
 "....kk....kk....",
])

# 운명 거부: 해골 카드를 가로지르는 금빛 사선
DEFY_FATE = icon('navy', [
 "................",
 "....kkkkkkkk.kk.",
 "....kEEEEEEkkYk.",
 "....kEkkkkEkYk..",
 "....kkWWWWkYk...",
 "....kWkWWkYk....",
 "....kWWWWYk.....",
 "....kEkWYkEk....",
 "....kEEYkEEk....",
 "....kEYkEEEk....",
 "....kYkEEEEk....",
 "...kYkkkkkkk....",
 "..kYk...........",
 "..kk............",
])

# 하우스 마스터: 자수정이 박힌 금 왕관
HOUSE_MASTER = icon('orange', [
 "................",
 "................",
 "................",
 ".kk....kk....kk.",
 "kYYk..kYYk..kYYk",
 "kYYk.kYYYYk.kYYk",
 ".kYkkYYYYYYkkYk.",
 ".kYYYYYAAYYYYYk.",
 ".kYYYYAaaAYYYYk.",
 ".kYyYYYAAYYYyYk.",
 ".kYYYYYYYYYYYYk.",
 ".kyyyyyyyyyyyyk.",
 "..kkkkkkkkkkkk..",
])

ICONS = [GILDED_FEAST, HOUSE_EYE, CRACKED_ARCANA, COLD_COUNTER, RESONANCE, CHIP_INTEREST, RESHUFFLE,
         WINNERS_GRACE, BREAKTHROUGH, DEFY_FATE, HOUSE_MASTER]
FIRST = 386

if __name__ == '__main__':
    pv = Image.new('RGBA', (len(ICONS) * 18 + 2, 20), (40, 36, 46, 255))
    for i, im in enumerate(ICONS):
        pv.alpha_composite(im, (2 + i * 18, 2))
    pv.resize((pv.width * 6, pv.height * 6), Image.NEAREST).save('/tmp/mastericons_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        ti = Image.open(A).convert('RGBA')
        for i, im in enumerate(ICONS):
            idx = FIRST + i
            x, y = (idx % 32) * 16, (idx // 32) * 16
            ti.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); ti.alpha_composite(im, (x, y))
        ti.save(A)
        print('written', ti.size)
