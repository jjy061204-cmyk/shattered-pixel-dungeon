# 정령사 v14 손도트: 줄마다 (x, 글자줄)로 칸을 찍어 elem14.txt를 만듦. 뒤 → 앞 차례로 찍고, '.'은 건너뜀(아래 칸 그대로).
#  글자 뜻은 art14.KEY:  금발 A(밝음)~I · 피부 s~z · 초록 0~7 · 크림 a~g · 금 y Y o O p · 에메랄드 j J k K · 눈 L(흰)M N Q R(짙음)
#                         선 x X · 입 m n · 볼 r
#  규격(뱀파이어 꼬마): 리본 꼭대기 7 · 머리 꼭대기 8 · 속눈썹 22 · 눈 23~25 · 턱 30 · 어깨 32~34 · 허리 리본 39~44 · 치맛단 55~56 · 발 61
import os
HERE = os.path.dirname(os.path.abspath(__file__))
F = 64
G = [['.'] * F for _ in range(F)]
PT = [['.'] * F for _ in range(F)]          # 부위 글자 (동작용): s 치마 · g 다리 · b 뒷팔 · t 윗몸 · w 허리 리본 · L R 드릴 · h 머리 · l r 리본 · a 앞팔
CUR = ['s']
def part(p): CUR[0] = p
def P(x, y, s):
    for i, ch in enumerate(s):
        if ch not in '. ' and 0 <= x + i < F and 0 <= y < F: G[y][x + i] = ch; PT[y][x + i] = CUR[0]
def B(x, y, rows_):
    for k, r in enumerate(rows_): P(x, y + k, r)

# ───────────────────────── 치마 (뒤 → 앞) ─────────────────────────
# 크림 속치마: 3단 프릴, 단마다 아래에 그늘 한 줄, 맨 아래는 물결 단
B(16, 43, [
    ".........abbbbbbbbbcc.........",
    "........abbbbbbbbbbccd........",
    ".......aabbbbbbbbbbcccd.......",
    "......abbbbbbbbbbbbbcccd......",
    ".....cdddddddddddddddeeef.....",   # 47 1단 끝 그늘
    ".....abbbbbbbbbbbbbbbcccde....",
    "....aabbbbbbbbbbbbbbbbcccde...",
    "....abbbbbbbbbbbbbbbbbbccdde..",
    "...cdddddddddddddddddddeeeff..",   # 51 2단 끝 그늘
    "...abbbbbbbbbbbbbbbbbbbbcccdee",
    "..aabbbbbbbbbbbbbbbbbbbbbccdde",
    ".abbbbbbbbbbbbbbbbbbbbbbbbccdee",
    "abbabbabbabbabbabbabbacbbcccdde",  # 55
    "dc.dc.dc.dc.dc.dc.dc.dc.dc.ddf.",  # 56 물결 끝
])
# 초록 겉치마: 앞이 갈라져 속치마가 보임. 왼쪽 자락은 빛을 받고 오른쪽은 짙음. 안쪽 가장자리·치맛단에 금테, 단 위에 금빛 잎 수
def lerp(a, b, t): return a + (b - a) * t
def panel(y0, y1, xo0, xo1, xi0, xi1, left):
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        tb = 1 - (1 - t) ** 1.7                          # 바깥선은 종 모양으로 일찍 퍼짐
        xo, xi = int(round(lerp(xo0, xo1, tb))), int(round(lerp(xi0, xi1, t)))
        a, b = (xo, xi) if left else (xi, xo)
        for x in range(a, b + 1):
            u = (x - a) / max(1, b - a)                  # 0 왼쪽 … 1 오른쪽
            lv = (1.0 + 2.6 * u + 0.6 * t) if left else (2.6 + 2.6 * u + 0.6 * t)
            # 세로 주름: 자락마다 두 줄
            fold = [int(0.35 * (b - a)), int(0.7 * (b - a))] if left else [int(0.4 * (b - a)), int(0.75 * (b - a))]
            if y > y0 + 1 and (x - a) in fold: lv += 1.2               # 주름 골
            elif y > y0 + 2 and (x - a + 1) in fold: lv -= 0.8         # 골 왼쪽은 빛 받는 마루
            P(x, y, str(max(0, min(7, int(round(lv))))))
        P(xi, y, 'Y' if left else 'o')                    # 안쪽 금테
        if y == y1:
            for x in range(a, b + 1): P(x, y, 'Y' if (left and x < a + (b - a) * 0.7) else ('o' if left or x < a + (b - a) * 0.5 else 'O'))
panel(42, 55, 25, 14, 31, 27, True)
panel(42, 55, 40, 51, 34, 38, False)
# 속치마 앞 갈라진 틈: 세로 잔주름(3칸마다 한 단 짙게)과 단 끝 레이스(밝은 점)
for y in range(44, 56):
    for x in range(26, 40):
        c = G[y][x]
        if c in 'abc' and (x % 3 == 1) and y not in (47, 51): P(x, y, 'bcd'['abc'.index(c)])
for x in range(19, 46, 2):
    if G[46][x] in 'abcd': P(x, 46, 'a')
    if G[50][x + 1] in 'abcd': P(x + 1, 50, 'a')
# 금빛 잎 수 (치맛단 위)
for (x, y) in [(18, 53), (21, 52), (24, 53), (41, 53), (44, 52), (47, 53)]:
    P(x, y, 'Y' if x < 33 else 'o'); P(x - 1, y - 1, 'o' if x < 33 else 'O'); P(x + 1, y - 1, 'o' if x < 33 else 'O')
# ───────────────────────── 다리 ─────────────────────────
part('g')
B(28, 57, [
    "abd...abd",
    "abd...abd",
    "4Jj5..4Jj5",
    "2345..2345",
    "45O6..45O6",
])
# ───────────────────────── 윗몸 ─────────────────────────
part('b')
# 뒷팔(화면 왼쪽): 부푼 소매 → 금 소맷단 → 종 모양 초록 소매(금테) → 크림 프릴 → 흰 장갑
P(20, 34, "0112")
P(19, 35, "0011223")
P(18, 36, "01112233")
P(18, 37, "11122334")
P(18, 38, "12223344")
P(19, 39, "2333445")
P(19, 40, "YYYYoo")
P(19, 41, "1122334")
P(18, 42, "11223344")
P(18, 43, "122233445")
P(16, 44, "11222334455")
P(16, 45, "YYYYYYooooO")
P(16, 46, "abcabcabcabd")
P(20, 47, "abbc")
P(21, 48, "bc")
part('t')
# 목 · 맨어깨 · 목 리본(에메랄드)
P(31, 31, "vuuv")
P(27, 32, "uttt" "23jJ45" "tttu")
P(24, 33, "vutttt" "t4" "tt" "5t" "tttuv")
# 오프숄더 금테 + 몸판(초록 옆판, 크림 앞판에 금 끈)
P(22, 34, "oYYYYYyyyyyyyyyyyYYYYo")
P(26, 35, "7122" "abbbbc" "3447")
P(26, 36, "7122" "bYbbYc" "3447")
P(26, 37, "7122" "bbYYcd" "3457")
P(26, 38, "7223" "bYbbYd" "3457")
P(27, 39, "23" "abbccd" "45")
part('w')
# 허리 큰 리본 + 에메랄드 브로치, 늘어진 끈 (고리마다 왼쪽 위가 밝음, 금 테두리)
B(25, 39, [
    ".oY..........oO.",
    "o012o......o123o",
    "o0112oYyyYo12234",
    ".01122OjJO12234.",
    ".11223OJkO23345.",
    "..1233.oO.3345..",
    "......123.34....",
    ".....123...345..",
    "....123.....34..",
    "....23.......4..",
])
# ───────────────────────── 머리 ─────────────────────────
# 드릴 (리본 아래에서 어깨 뒤로 늘어짐, 마디마다 엇갈림, 아래로 갈수록 가늘게)
COIL = {7: [".EDCCD.", "EDBAACE", "FECBBDF", ".GFEFG."],
        6: [".EDCD.", "EDBACE", "FECBDF", ".GFFG."],
        5: [".EDD.", "EDBCE", "FECDF", ".GFG."],
        4: [".ED.", "EBCE", "FCDF", ".GF."],
        2: ["DC", "FE", ".G"]}
def drill(spec):
    """드릴: (x, y, 폭) 마디를 위에서 아래로. 폭이 줄며 끝이 뾰족한 원뿔, 마디마다 한 칸씩 엇갈려 꼬인 것처럼"""
    for (x, y, w) in spec: B(x, y, COIL[w])
DRILL_L = [(16, 14, 7), (15, 18, 7), (16, 22, 6), (16, 26, 5), (16, 30, 5), (17, 34, 4), (18, 38, 2)]
DRILL_R = [(43, 13, 7), (44, 17, 7), (44, 21, 6), (45, 25, 5), (44, 29, 5), (45, 33, 4), (45, 37, 2)]
part('L'); drill(DRILL_L); part('R'); drill(DRILL_R)
part('h')
# 얼굴 바탕 (앞머리 아래까지 다 칠해 두고 머리카락을 위에 얹음)
for y, (a, b) in {16: (27, 38), 17: (26, 39), 18: (25, 40), 19: (25, 40), 20: (25, 40), 21: (25, 40)}.items():
    for x in range(a, b + 1): P(x, y, 't')
# 뒷머리 (얼굴 옆·드릴 사이로 보이는 짙은 머리)
for y in range(16, 30):
    P(22, y, 'G' if y < 20 else 'H'); P(21, y, 'H' if 18 < y < 27 else '.')
    P(43, y, 'H' if y < 28 else '.'); P(44, y, 'H' if 18 < y < 26 else '.')
# 머리 덩어리: 정수리 → 천사의 고리(11) → 그 아래 그늘 → 가닥(3칸 덩어리: 밝음·중간·짙은 가장자리)
P(28, 8, "EDCCCDDEE")
P(25, 9, "EDCBBBCCCDDDEEF")
P(23, 10, "EDCCCDDDDDDDDDDEEFF")
P(22, 11, "DBAAAAAAABBBBBBCCDEEF")
P(21, 12, "EDBBBBBCCCCCDDDDDEEEFFG")
#           x21 A(22-24) B(25-27) C(28-30) D(31-33) E(34-36) F(37-39) G(40-42) 43 44
P(21, 13, "E" "DEF" "CDE" "CDE" "BCD" "CDE" "DEF" "EFG" "GH")
P(20, 14, ".E" "DEF" "CDE" "CDE" "BCD" "CDE" "DEF" "EFG" "GH.")
P(20, 15, ".E" "DEF" "BCE" "CDE" "BCD" "CDE" "DEF" "EFG" "GH.")
P(20, 16, ".E" "DEF" "BCE" "CDF" "BCD" "CDE" "DEF" "EFG" "GH.")
P(20, 17, ".E" "DEF" "CDE" "CDF" "BCE" "CDF" "DEF" "EFG" "GH.")
P(21, 18, "E" "DEF" "CDF" "CDF" "CDE" "CDF" "EFG" "EFG" "G")
# 가닥 끝 (뾰족하게): B 끝 y20 x26 · C 끝 y21 x29 · D 끝 y19 x32 · E 끝 y21 x35 · F 끝 y20 x38
P(22, 19, "DEF" "DE.." "CDF" ".D." "CDF" "EF." "EFG")
P(22, 20, "DEF" ".E.." "DE." "...." ".DE" ".F" ".EFG")
P(29, 21, "E"); P(35, 21, "E")
# 옆머리 (얼굴 옆으로 내려와 끝이 뾰족)
for y in range(19, 28): P(22, y, "DDEF" if y > 21 else ".DEF"); P(40, y, "EFGG" if y > 21 else "EFG")
P(22, 28, "DEF"); P(22, 29, "EF"); P(22, 30, "FG"); P(23, 31, "G")
P(41, 28, "FGG"); P(42, 29, "GG"); P(42, 30, "GH"); P(42, 31, "H")
# 얼굴: 가닥 사이로 보이는 이마 · 앞머리 그늘 · 눈 · 볼 · 입 · 턱
P(27, 19, "t"); P(33, 19, "tt"); P(36, 19, "."); P(39, 19, "t"); P(40, 19, "t")
P(25, 20, "t"); P(27, 20, "tt"); P(30, 20, "u"); P(31, 20, "uuuu"); P(34, 20, "u"); P(37, 20, "u"); P(39, 20, "tt")
P(25, 21, "tutt"); P(30, 21, "utttu"); P(36, 21, "tutt"); P(40, 21, "u")
P(25, 22, "t" "xxxx" "ttttt" "xxxx" "tu")
P(25, 23, "tx" "LQR" "ttttt" "LQR" "x" "tu")
P(25, 24, "tt" "NNQ" "ttttt" "NNQ" "ttu")
P(25, 25, "tt" "MMN" "ttttt" "MMN" "ttu")
P(25, 26, "ttt" "vv" "ttttt" "vv" "ttuu")
P(25, 27, "trr" "tttttttt" "rr" "tuv")
P(25, 28, ".tttttt" "mn" "ttttu.")
P(25, 29, "..uttttttttttuv.")
P(25, 30, "....vuuuuuuuv...")
# 리본 (드릴 뿌리 위, 흰 꽃 + 에메랄드)
BOW = [
    ".oo...oo.",
    "o12OaO45o",
    "o23aJa56o",
    ".34OaO56.",
    ".456.567.",
    "..56.67..",
    "..6...7..",
]
part('l'); B(16, 9, BOW)
part('r'); B(40, 8, BOW)

part('a')
# 앞팔(화면 오른쪽, 드릴 앞): 부푼 소매 → 팔꿈치에서 올라온 아래팔 → 흰 장갑으로 지팡이를 쥠(GRIP 49,37) → 아래로 늘어진 종 모양 프릴
P(41, 34, "3445")
P(40, 35, "334456")
P(40, 36, "33445566")
P(40, 37, "34455667")
P(40, 38, "3445566")
P(41, 39, "45566")
P(44, 38, "45")
P(45, 37, "4")
P(48, 35, "ab")
P(47, 36, "abbc")
P(47, 37, "abbcd")
P(47, 38, "bccd")
P(44, 39, "4556")
P(43, 40, "345566")
P(43, 41, "3455667")
P(43, 42, "34556677")
P(43, 43, "ooooOOOO")
P(43, 44, "bcdbcdcd")

# 겹친 곳 그늘: 앞 부위와 맞닿은 뒤 부위 칸을 한두 단 짙게 (덩어리마다 경계가 또렷하고 입체감)
ORDER = {'s': 0, 'g': 1, 'b': 2, 't': 3, 'w': 4, 'L': 5, 'R': 5, 'h': 6, 'l': 7, 'r': 7, 'a': 8}
SAME = [{'h', 'l', 'r'}, {'t', 'w'}]
def shade_overlaps(n=2):
    import art14
    out = [row[:] for row in G]
    for y in range(F):
        for x in range(F):
            p = PT[y][x]; ch = G[y][x]
            if ch == '.' or ch not in art14.KEY: continue
            mat, lv = art14.KEY[ch]
            if mat in ('line', 'eye', 'mouth', 'blush', 'gem'): continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if not (0 <= X < F and 0 <= Y < F) or G[Y][X] == '.': continue
                q = PT[Y][X]
                if q == p or any(p in g and q in g for g in SAME): continue
                if ORDER[q] > ORDER[p]:
                    top = len(__import__('pix').RAMP[mat]) - 1
                    nl = top if mat == 'green' else min(top, lv + (1 if mat == 'gold' else n))
                    out[y][x] = art14.REV.get((mat, nl), ch); break
    return out
def fill_holes():
    """그림 안에 갇힌 빈칸은 가장 가까운 칸의 색·부위로 메움 (동작에서 빈틈 메우기와 같은 결과가 되게)"""
    import numpy as np
    from scipy import ndimage as ndi
    a = np.array([[c != '.' for c in r] for r in G])
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        for y, x in zip(*np.nonzero(holes)):
            c = G[iy[y, x]][ix[y, x]]; p = PT[iy[y, x]][ix[y, x]]
            if c in 'ABCDEFGHI': c, p = ('G' if y < 24 else 'H'), 'h'      # 머리 사이 빈틈 = 그늘진 뒷머리
            G[y][x] = c; PT[y][x] = p
def save():
    fill_holes()
    out = shade_overlaps()
    with open(os.path.join(HERE, 'elem14.txt'), 'w', encoding='utf-8') as f:
        for r in out: f.write(''.join(r) + '\n')
    with open(os.path.join(HERE, 'parts14.txt'), 'w', encoding='utf-8') as f:
        for y in range(F): f.write(''.join(PT[y][x] if G[y][x] != '.' else '.' for x in range(F)) + '\n')

if __name__ == '__main__':
    save(); print('saved')
