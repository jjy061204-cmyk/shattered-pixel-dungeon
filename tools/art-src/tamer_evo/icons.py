"""진화형 전용 능력 아이콘 23개 → interfaces/partner_skills.png(16x16, 560번부터)·partner_skills_small.png(8x8)
 다른 고유 기술과 같은 방식(uskills/gen.py): 7x7 글자 격자, # 빛깔 + 밝게 o 어둡게.  python3 icons.py [write] [확인.png]"""
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces')
FIRST = 560
S = [  # 차례 = TamerPartner.Skill 의 EV_*
 (0xB4E04A, '.##.#.. ####.#+ #+#..#. .#..#+# #..#### .#..#+# #..#.#.'),   # 역병: 번지는 덩어리
 (0xA070E0, '##..... ###.... .o#.+.. ..#..+. ...+..# .+..+#+ ....#+#'),   # 독 뱉기
 (0xC89A58, '.#####. #.....# #.###.# #.#+#.# #.##..# #....#. .####..'),   # 휘감기
 (0x6AC05A, '..#.... ...#..+ o...#+. oo####+ o...#+. ...#..+ ..#....'),   # 선제 사격: 활
 (0xFF9040, '.##.... ###..## ##...## ##..### ####### .#####. ..###..'),   # 큰 집게발
 (0xF2A83A, '.#####. #+#+#+# #.....# #..++.# #.....# #+#+#+# .#####.'),   # 통째로 삼키기
 (0xE8E0C8, '##...## ###.### .#####. ..+++.. .#####. ###.### ##...##'),   # 뼈 덧대기
 (0x7AE8FF, '..+++.. ####### #.....# #.+++.# ####### #+++++# #######'),   # 축전지
 (0xE05040, '..###.. .#...#. .#...#. ####### ###+### ###+### #######'),   # 제압: 자물쇠
 (0xE03848, '...#... ..###.. .##+##. .#+#### .###### ..####. #..##.#'),   # 넘치는 피
 (0x9A6AF0, '.##.... #+.#... #..#.## .##.#.. ..#.#+# ...##.. ....###'),   # 옮는 저주: 고리
 (0xB070E0, '..###.. .#+###. .#+###. .#####. ..###.. #.....# .#.#.#.'),   # 알 슬기
 (0xD84040, '+....#. .+..#.. #.+#..# .##+.#. ..#.+.. .#.#.+. #...#.+'),   # 달려들기: 엇갈린 단검
 (0xF0B040, '#..#..+ .#..#.+ ..#+++# .....++ ..#+++# .#..#.+ #..#..+'),   # 이어 던지기
 (0xFF9A3A, '.#.#.#. ####### ##+++## .#+++#. ##+++## ####### .#.#.#.'),   # 비상 동력: 동력핵
 (0xF0C850, '###.### #+#.#+# #+#.#+# ###.### .#...#. ..###.. ..#+#..'),   # 군단의 대형: 방패들
 (0xE0506A, '...+... ...+... .+++++. ...+... ..###.. .#####. .##.##.'),   # 핏빛 기도
 (0xD03048, '#.....# .#...#. ..#+#.. ..+++.. ..#+#.. .#...#. #.....#'),   # 핏줄 잇기
 (0xF0D070, '#####.. #+++#.. #+#+#.+ #+++#+. .###+.. ..#+... ..+....'),   # 방패 반격
 (0xC03060, '#.....# ##...## ###.### ##+#+## .#####. ..###.. ...#...'),   # 박쥐 떼
 (0xC0A0FF, '+..+..+ .+.#.+. ..###.. +##+##+ ..###.. .+.#.+. +..+..+'),   # 눈부신 날개
 (0x9AE4FF, '...+... ..+#+.. .+#.#+. .+#.#+. .+#.#+. .##### . #######'.replace(' . ', '. ')),   # 수정 감옥
 (0x8AC8FF, '+..+..+ #.+#+.# ##.#.## .#####. ####### #+###+# .#####.'),   # 등가시
]
rgb = lambda c: ((c >> 16) & 255, (c >> 8) & 255, c & 255)
mix = lambda c, t, k: tuple(int(c[i] * (1 - k) + t[i] * k) for i in range(3))
def cols(c): return {'#': c, '+': mix(c, (255, 255, 255), .55), 'o': mix(c, (0, 0, 0), .45)}
def large(c, g):
    c = rgb(c); im = Image.new('RGBA', (16, 16)); p = im.load(); bg, bd = mix(c, (0, 0, 0), .72), mix(c, (0, 0, 0), .35); k = cols(c)
    for y in range(16):
        for x in range(16):
            if x in (0, 15) and y in (0, 15): continue
            p[x, y] = (bd if x in (0, 15) or y in (0, 15) else bg) + (255,)
    for y in range(14):
        for x in range(14):
            q = g[y // 2][x // 2]
            if q != '.': p[1 + x, 1 + y] = k[q] + (255,)
    return im
def small(c, g):
    im = Image.new('RGBA', (8, 8)); k = cols(rgb(c))
    for y in range(7):
        for x in range(7):
            if g[y][x] != '.': im.putpixel((x, y), k[g[y][x]] + (255,))
    return im
if __name__ == '__main__':
    G = [(c, t.split()) for c, t in S]
    for c, g in G: assert len(g) == 7 and all(len(r) == 7 for r in g), g
    rows = (FIRST + len(G) + 15) // 16
    for name, sz, f in (('partner_skills.png', 16, large), ('partner_skills_small.png', 8, small)):
        old = Image.open(os.path.join(A, name)).convert('RGBA'); im = Image.new('RGBA', (16 * sz, rows * sz)); im.paste(old.crop((0, 0, 16 * sz, FIRST // 16 * sz)), (0, 0))
        for i, (c, g) in enumerate(G): im.paste(f(c, g), ((FIRST + i) % 16 * sz, (FIRST + i) // 16 * sz))
        if 'write' in sys.argv: im.save(os.path.join(A, name))
        if sz == 16:
            for a in sys.argv[1:]:
                if a.endswith('.png'): im.crop((0, FIRST // 16 * 16, 256, rows * 16)).resize((1280, (rows - FIRST // 16) * 80), Image.NEAREST).save(a)
