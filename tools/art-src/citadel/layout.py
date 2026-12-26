"""왕도(뒤집힌 던전의 바깥, 12-26) 두 구역의 배치. python3 layout.py 를 돌리면 levels/CitadelMaps.java 를 새로 씀.
글자: # 붉은 지붕 집·성벽  S 푸른 지붕 집  W 창문  D 문  . 자갈길  , 풀 돋은 자갈길  _ 널빤지  \" 풀  h 꽃덤불  ~ 수로
      O 석상  b 통  x 짐더미  B 책장  E 성문(열림)  L 성문(잠김)  < 던전 계단  T 분수 가운데
      1 기사  2 미늘창 기사  3 석궁 기사  c 상자  i 떨어진 물건  (모두 길 위)"""
import os
class M:
    def __init__(s, w, h, f='.'): s.w, s.h, s.g = w, h, [[f] * w for _ in range(h)]
    def rect(s, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w): s.g[j][i] = c
    def put(s, c, *ps):
        for x, y in ps: s.g[y][x] = c
    def house(s, x, y, w, h, roof='#', win=(), inside=False):
        s.rect(x, y, w, h, roof)
        s.rect(x, y + h - 1, w, 1, '#')
        for i in win: s.g[y + h - 1][x + i] = 'W'
        if inside: s.rect(x + 1, y + 1, w - 2, h - 2, '_')
    def rows(s): return [''.join(r) for r in s.g]

def street():
    m = M(43, 48)
    m.rect(0, 0, 43, 48, '#'); m.rect(1, 3, 41, 43, '.')
    m.put('W', *[(x, 2) for x in (5, 10, 15, 27, 32, 37)]); m.put('E', (21, 2))
    # 성문 앞뜰 양옆
    m.put('O', (18, 3), (24, 3)); m.put('h', (2, 3), (3, 3), (4, 3), (38, 3), (39, 3), (40, 3), (2, 4), (40, 4))
    # 북쪽 집 넷
    m.house(1, 6, 8, 7, 'S', (1, 3, 5)); m.house(11, 6, 8, 7, '#', (1, 6), True); m.house(24, 6, 8, 7, 'S', (1, 3, 6)); m.house(34, 6, 8, 7, '#', (2, 5))
    m.put('D', (14, 12), (11, 9)); m.put('B', (13, 7), (14, 7), (15, 7)); m.put('b', (17, 7), (17, 8), (12, 11)); m.put('c', (16, 10))
    m.put('#', (18, 12), (11, 12))
    # 시장
    m.house(1, 15, 8, 7, '#', (1, 4), True); m.put('D', (8, 18)); m.put('b', (2, 16), (3, 16), (2, 17)); m.put('x', (6, 16)); m.put('c', (2, 20)); m.put('i', (5, 18))
    m.house(34, 15, 8, 7, 'S', (1, 3, 6))
    m.rect(19, 17, 5, 3, '~'); m.put('T', (21, 18)); m.put('O', (18, 16), (24, 16), (18, 20), (24, 20))
    m.put('x', (12, 16), (13, 16), (12, 20), (13, 20), (29, 16), (30, 16), (29, 20), (30, 20)); m.put('b', (14, 16), (11, 20), (28, 16), (31, 20))
    # 수로와 다리 셋
    m.rect(1, 25, 41, 2, '~')
    for x, w in ((9, 2), (19, 5), (32, 2)): m.rect(x, 25, w, 2, '_')
    m.put('"', *[(x, y) for x in list(range(1, 9)) + list(range(34, 42)) for y in (24, 27)])
    m.put('h', (3, 24), (7, 24), (36, 24), (40, 24), (2, 27), (38, 27))
    # 남쪽: 정원 · 여관(앞뒤 문) · 집 · 빈집
    m.rect(1, 28, 8, 7, '"'); m.put('h', *[(x, y) for x in range(1, 8) for y in range(29, 34) if (x + y * 2) % 3]); m.put('O', (4, 31)); m.put('i', (2, 31))
    m.house(11, 28, 8, 7, '#', (1, 5), True); m.put('D', (15, 28), (14, 34)); m.put('B', (12, 29), (13, 29)); m.put('b', (17, 33), (17, 32)); m.put('x', (12, 33)); m.put('i', (16, 30))
    m.house(24, 28, 8, 7, 'S', (1, 4, 6)); m.house(34, 28, 8, 7, '#', (3, 5), True); m.put('D', (34, 31)); m.put('B', (38, 29), (39, 29)); m.put('b', (40, 33), (40, 32)); m.put('c', (40, 30))
    # 던전 입구 앞: 무너진 돌담에 싸인 계단
    m.house(1, 37, 11, 9, 'S', (2, 5, 8)); m.house(31, 37, 11, 9, '#', (2, 5, 8))
    m.rect(1, 45, 41, 1, '#')
    m.rect(12, 38, 19, 7, ','); m.put('.', *[(x, y) for x in range(12, 31) for y in range(37, 45) if (x * 5 + y * 11) % 7 < 4])
    for p in ((18, 42), (18, 43), (18, 44), (24, 42), (24, 43), (24, 44)): m.put('#', p)
    m.put('O', (18, 41), (24, 41)); m.put('<', (21, 43)); m.put('b', (13, 38), (29, 44), (13, 44)); m.put('x', (28, 38), (29, 38)); m.put('h', (12, 40), (12, 41), (30, 42), (30, 41))
    # 풀 돋은 자리
    for y in range(3, 45):
        for x in range(1, 42):
            if m.g[y][x] == '.' and (x * 31 + y * 17 + x * y) % 23 == 0: m.g[y][x] = ','
    # 기사단
    m.put('2', (19, 4), (23, 4)); m.put('3', (21, 6)); m.put('1', (20, 10), (16, 14)); m.put('1', (15, 18), (27, 21)); m.put('3', (27, 17)); m.put('2', (21, 25)); m.put('1', (33, 23)); m.put('3', (9, 22)); m.put('1', (17, 36), (27, 35))
    return m.rows()

def square():
    m = M(31, 30, '#')
    m.rect(4, 5, 23, 17, '.')
    m.put('W', *[(x, 4) for x in (6, 9, 21, 24)]); m.put('L', (15, 4))
    for x, y in ((9, 9), (21, 9), (9, 17), (21, 17)): m.put('O', (x, y))
    for x, y in ((4, 5), (25, 5), (4, 20), (25, 20)): m.rect(x, y, 2, 2, '~')
    m.put('h', (6, 5), (24, 5), (6, 21), (24, 21), (4, 7), (26, 7), (4, 19), (26, 19)); m.put('"', (7, 5), (23, 5), (7, 21), (23, 21), (5, 7), (25, 7), (5, 19), (25, 19))
    m.rect(14, 22, 3, 5, '.'); m.put('_', (14, 26), (15, 26), (16, 26))
    m.put('O', (13, 23)); m.put('#', (13, 23))
    for y in range(5, 26):
        for x in range(4, 27):
            if m.g[y][x] == '.' and (x * 13 + y * 29 + x * y) % 19 == 0: m.g[y][x] = ','
    return m.rows()

if __name__ == '__main__':
    P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/CitadelMaps.java')
    j = lambda rows: ',\n'.join('\t\t\t"' + r.replace('"', '\\"') + '"' for r in rows)
    open(P, 'w', encoding='utf-8').write('package com.shatteredpixel.shatteredpixeldungeon.levels;\n\n//tools/art-src/citadel/layout.py 가 만드는 파일. 직접 고치지 말 것 (글자 뜻도 그 파일에)\npublic class CitadelMaps {\n\n\tpublic static final String[] STREET = {\n'
        + j(street()) + '\n\t};\n\n\tpublic static final String[] SQUARE = {\n' + j(square()) + '\n\t};\n}\n')
    print('\n'.join(street())); print(); print('\n'.join(square()))
