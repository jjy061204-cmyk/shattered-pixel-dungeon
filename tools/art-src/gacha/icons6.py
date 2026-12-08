# 어나더 마스터 6성 전설 장비 4종 (12-08)
#  - items.png 46줄(0부터 45) 7~10칸 (MOD_WEAPON4+6 ~ +9)
#  - 원작 아이템 문법은 icons3.py와 같음 (반투명 외곽선, 대각선 자루)
# 실행: python3 icons6.py [preview]
import sys
from PIL import Image
import icons3
import icons4  # 폭풍·스팀펑크 색
from icons3 import build, A
from icons4 import g, draw

icons3.PAL.update({
    # 전설 무지갯빛 (6성 별 색)
    '1': '#ffb8ec', '2': '#ff6ad8', '3': '#b83a9c',
})


def house():
    """하우스 오브 포춘: 넓은 강철 대검(가운데 금 홈에 일곱 개의 붉은 칩),
    룰렛 바퀴 날밑(금 테·빨강/검정 칸·초록 0), 보랏빛 손잡이, 왕관 폼멜"""
    grid = g()
    pts = []
    # 대각선 띠 다섯 겹 (x+y = 13 날끝 빛 · 14 강철 · 15 금 홈 · 16 그늘 · 17 어두운 날)
    for i in range(9):
        x, y = 14 - i, 1 + i
        pts += [(x - 1, y - 1, 'W'), (x - 1, y, 'L'), (x, y, 'G'), (x, y + 1, 'M'), (x + 1, y + 1, 'D')]
    for i in range(1, 8):
        pts.append((14 - i, 1 + i, 'R'))
    pts += [(15, 0, 'W'), (14, 0, 'W'), (13, 0, 'W'), (15, 1, 'L'), (15, 2, 'D'), (14, 1, 'Y')]
    # 룰렛 바퀴 날밑
    wheel = [
        ".GGG.",
        "GRkRG",
        "GkEkG",
        "GRkRG",
        ".GGG.",
    ]
    for j, row in enumerate(wheel):
        for i, ch in enumerate(row):
            if ch != '.': pts.append((3 + i, 8 + j, ch))
    pts += [(4, 8, 'Y'), (3, 9, 'Y')]
    # 손잡이 (보라 가죽 + 금 감개)
    pts += [(3, 12, 'p'), (2, 13, 'P'), (2, 12, 'G'), (1, 13, 'G'), (1, 14, 'p')]
    # 왕관 폼멜
    pts += [(0, 13, 'Y'), (0, 14, 'G'), (0, 15, 'H'), (1, 15, 'G'), (2, 15, 'Y'), (1, 14, 'R')]
    return draw(grid, pts)


def stormbringer():
    """스톰브링어: 흑철 대검, 날 가운데 번개 룬(푸른 빛), 날개처럼 벌어진 날밑,
    먹구름빛 손잡이, 번개 보석 폼멜, 날 둘레로 튀는 불꽃"""
    grid = g()
    pts = []
    for i in range(9):
        x, y = 14 - i, 1 + i
        pts += [(x - 1, y - 1, 'Q'), (x - 1, y, 'J'), (x, y, 'F'), (x, y + 1, 'J'), (x + 1, y + 1, 'x')]
    # 번개 룬: 가운데 줄에 빛나는 지그재그
    for i in range(1, 8):
        x, y = 14 - i, 1 + i
        pts.append((x, y, 'Z' if i % 3 == 1 else 'z'))
        if i % 3 == 1: pts.append((x, y + 1, 'z'))
    pts += [(15, 0, 'Z'), (14, 0, 'Q'), (13, 0, 'Q'), (15, 1, 'J'), (15, 2, 'x'), (14, 1, 'z')]
    # 날개 날밑
    pts += [(1, 7, 'V'), (2, 7, 'f'), (2, 8, 'Q'), (3, 8, 'f'), (3, 9, 'Q'), (4, 9, 'J'),
            (4, 10, 'V'), (5, 10, 'J'), (5, 11, 'Q'), (6, 11, 'f'), (6, 12, 'Q'), (7, 12, 'f'),
            (7, 13, 'f'), (8, 13, 'V')]
    # 손잡이
    pts += [(3, 11, 'F'), (2, 12, 'f'), (3, 12, 'Q'), (1, 13, 'F'), (2, 13, 'f')]
    # 폼멜 (번개 보석)
    pts += [(0, 14, 'z'), (1, 14, 'Q'), (0, 15, 'Q'), (1, 15, 'x')]
    # 튀는 불꽃
    pts += [(11, 0, 'Z'), (12, 1, 'z'), (15, 4, 'Z'), (15, 5, 'z'), (8, 2, 'z')]
    return draw(grid, pts)


# 증기 거신 갑주 '프라임 무버': 황동 중갑, 두 어깨 위로 솟은 굴뚝과 증기, 가슴 한가운데 압력계(흰 눈금판·빨간 바늘),
# 구리 리벳 띠, 허리의 피스톤 관
PRIME = g(
 ".Ss.........sS..",
 "SSss.......sSSs.",
 ".sK.........Ks..",
 "..Kk.......kK...",
 "..Kk.......kK...",
 ".aAAa.....aAAa..",
 "aAAAAaacccaAAAa.",
 "aAAaOccSSScOaAAa",
 "OaaOcSSSRSScOaaO",
 ".OO.cSSRSSScaOO.",
 "....aSSSSSSca...",
 "....acSSSScaa...",
 "....OaacccaaO...",
 "....cCcCcCcCc...",
 "....aAaO.aAaO...",
 "....OOO..OOOO...",
)


# 포르투나의 금화: 두툼한 금화(밝은 테두리·어두운 테), 가운데 행운의 여신 옆얼굴(어두운 금으로 새김)과
# 머리 위 별, 아래로 늘어진 분홍 리본
COIN = g(
 "................",
 ".....HHHHH......",
 "...HHGYYYGHH....",
 "..HGYGGGGGYGH...",
 "..HYGGGYGGGgH...",
 ".HGYGGYYYGGgGH..",
 ".HYGYYY1YYYGgH..",
 ".HYGGYY2YYGGgH..",
 ".HYGGGY3YGGGgH..",
 ".HGGGYGGGYGggH..",
 "..HGGGGGGGGgH...",
 "..HhgGGGGGggh...",
 "...hhggggghh....",
 "....2hhhhh2.....",
 "...2132..2312...",
 "...3........3...",
)

COIN = ['.' + r[:15] for r in COIN]  # 가운데로 한 칸

ICONS = [house(), stormbringer(), PRIME, COIN]

if __name__ == '__main__':
    ims = [build(r) for r in ICONS]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (len(ims) * 18 + 2, 20), (58, 48, 40, 255))
        for i, im in enumerate(ims):
            out.alpha_composite(im, (2 + i * 18, 2))
        out.resize((out.width * 8, out.height * 8), Image.NEAREST).save('/tmp/icons6_preview.png')
        print('preview')
    else:
        sheet = Image.open(A).convert('RGBA')
        for i, im in enumerate(ims):
            x, y = (6 + i) * 16, 45 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A)
        print('wrote', len(ims))
