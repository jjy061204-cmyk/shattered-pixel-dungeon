# 어나더 마스터의 전직 둘 (12-25): 칩 슈터 · 극한의 승부사 그림 — 모두 1배 손도트(글자 격자)
#  items.png 54줄: 1~6칸 칩 케이스(맨 위 칩 색: 흰·빨강·파랑·초록·검정·금, 15x14) · 7~12칸 날아가는 칩(10x10)
#  buffs.png/large_buffs.png 111~114 (자신에게 쓴 칩: 빨강·파랑·초록·검정) · hero_icons 116·117 (전직) · talent_icons 414~419 (특성)
#  python3 master_subs.py [확인그림.png]  — 바로 게임 파일에 씀 (몇 번 돌려도 같음)
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

# 칩 색: 외곽선, 그늘, 바탕, 빛, 테 무늬, 가운데
CHIP = {
 'white': ('3a3648', 'b4b0c4', 'dcdae6', 'ffffff', '7a88b8', 'e0b040'),
 'red':   ('3c0c14', '9c2028', 'd23a3a', 'f47060', 'fff0dc', 'f4cc60'),
 'blue':  ('0e1a44', '2a4ea8', '3f74dc', '7cb0ff', 'fff0dc', 'f4cc60'),
 'green': ('0c3018', '237a3c', '3aac54', '82dc84', 'fff0dc', 'f4cc60'),
 'black': ('0c0a12', '241f30', '3c344c', '6a5e84', 'e4d8f0', 'c890ff'),
 'gold':  ('4a2408', 'b87420', 'eab43c', 'fff09c', 'fffbe0', 'e04848'),
}
ORDER = ['white', 'red', 'blue', 'green', 'black', 'gold']

FACE = ["...oooo...",
        ".oowaawoo.",
        ".oaaaaaao.",
        "owaabbaawo",
        "oaabccbaao",
        "oaabccbaao",
        "owaabbaawo",
        ".oaaaaaao.",
        ".oowaawoo.",
        "...oooo..."]

def chip(name, face=FACE):
    o, d, m, l, w, c = map(hx, CHIP[name]); n = len(face); im = Image.new('RGBA', (len(face[0]), n))
    for y, row in enumerate(face):
        for x, k in enumerate(row):
            if k == '.': continue
            s = x + y - (n - 1)                                  # 왼쪽 위가 밝음
            body = l if s <= -n * 0.45 else d if s >= n * 0.4 else m
            col = {'o': o, 'a': body, 'w': w if s < n * 0.3 else tuple(int(v * .82) for v in w), 'b': d if s <= 0 else o, 'c': c if s <= 0 else tuple(int(v * .8) for v in c)}[k]
            im.putpixel((x, y), col + (255,))
    return im

BOX = ["ooooooooooooooo",
       "ogggggggggggggo",
       "okllllllllllkdo",
       "okkkkkoGoOkkkdo",
       "okkkkkGcGkkkkdo",
       "odkkkkkGkkkkddo",
       "oddddddddddddDo",
       ".ooooooooooooo."]

def case(name):
    im = Image.new('RGBA', (16, 16)); im.alpha_composite(chip(name), (2, 0)); im.alpha_composite(Image.new('RGBA', (1, 1)), (0, 0))
    P = dict(o='0e0a14', g='c89030', k='2c2434', l='4e4260', d='1c1624', D='1c1624', G='f0c850', O='2c2434')
    for y, row in enumerate(BOX):
        for x, k in enumerate(row):
            if k == '.': continue
            c = hx(CHIP[name][2]) if k == 'c' else hx(P[k])
            if k == 'g' and x < 5: c = hx('f4d070')
            im.putpixel((x, y + 6), c + (255,))
    return im

def grid(rows, pal, bg=None, edge=None):
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            k = rows[y][x] if y < len(rows) and x < len(rows[y]) else '.'
            if k != '.': im.putpixel((x, y), hx(pal[k]) + (255,))
            elif bg: im.putpixel((x, y), hx(edge if x in (0, 15) or y in (0, 15) else bg) + (255,))
    return im

BASE = dict(o='1a1018', W='ffffff', w='d8d0e4', y='ffe890', Y='f0bc40', g='b87420', G='6a3c10', r='d23a3a', R='7c1c24', p='ff9ae0', P='d050b0',
            v='a070e0', V='5c3a9c', b='7cb0ff', B='3f74dc', n='82dc84', N='2f9048', s='8a86a0', S='4c485c', k='2c2434')

LARGE = {  # 가운데 무늬 (칩 위 6x6): 검·방패·더하기·눈
 'red':   ["....W.", "...W..", "Y.W...", ".Y....", "Y.Y...", "......"],
 'blue':  ["WWWWW.", "WbbbW.", "WbbbW.", ".WbW..", "..W...", "......"],
 'green': ["..W...", "..W...", "WWWWW.", "..W...", "..W...", "......"],
 'black': [".WWW..", "W.v.W.", "WvkvW.", "W.v.W.", ".WWW..", "......"],
}
BIG = [".....oooooo.....", "...ooawwwwaoo...", "..oaaawwwwaaao..", ".oaaaaaaaaaaaao.", ".oaaaddddddaaao.", "owwaaddddddaawwo".replace('aawwo', 'aawwo'),
       "owwaddddddddawwo", "owwaddddddddawwo", "owwaddddddddawwo", "owwaddddddddawwo", "owwaaddddddaawwo", ".oaaaddddddaaao.", ".oaaaaaaaaaaaao.", "..oaaawwwwaaao..", "...ooawwwwaoo...", ".....oooooo....."]

def large(name):
    o, d, m, l, w, c = map(hx, CHIP[name]); im = Image.new('RGBA', (16, 16))
    for y, row in enumerate(BIG):
        for x, k in enumerate(row[:16]):
            if k == '.': continue
            s = x + y - 15; body = l if s < -8 else d if s > 7 else m
            im.putpixel((x, y), {'o': o, 'a': body, 'w': w, 'd': tuple(int(v * .62) for v in d)}[k] + (255,))
    for y, row in enumerate(LARGE[name]):
        for x, k in enumerate(row):
            if k != '.': im.putpixel((x + 5, y + 5), hx(BASE[k]) + (255,))
    return im

TINY = [".oaaao.", "oaawaao", "aaoooaa", "awoWowa", "aaoooaa", "oaawaao", ".oaaao."]
def tiny(name):
    o, d, m, l, w, c = map(hx, CHIP[name]); im = Image.new('RGBA', (7, 7))
    for y, row in enumerate(TINY):
        for x, k in enumerate(row):
            if k == '.': continue
            im.putpixel((x, y), {'o': d if name != 'black' else m, 'a': (l if x + y < 6 else m) if name != 'black' else hx('a890c8'), 'w': w, 'W': (255, 255, 255)}[k] + (255,))
    return im

def over(im, sub, at):
    im = im.copy(); im.alpha_composite(sub, at); return im

SUBS = {
 # 칩 슈터: 날아가는 금 칩과 빠르기 줄
 116: over(grid(["", "", "...yyy", "", ".Yyyyy", "", "...Yyy", "", ".gYYyy", "", "...gYY", "", ".gYY", "", "", ""], BASE, '3a1c5c', '180a28'), chip('gold'), (5, 3)),
 # 극한의 승부사: 갈라진 판 — 왼쪽 아래 작은 별(3성), 가운데 위 큰 별(5·6성), 4성 자리는 없음
 117: None,
}
STAR = [".....o.....", "....oyo....", "....oyo....", "ooooyyYoooo", "oyyyyyYYYgo", ".oyyyYYYgo.", "..oyyYYgo..", "..oyYYYgo..", ".oyYYgYYgo.", ".oYggoggGo.", ".ogo...ogo."]
def edge_icon():
    im = grid([], BASE, 'b02a34', '5a141c')
    for y in range(1, 15):                                       # 비스듬히 갈라진 자리: 흰 금 + 그 아래는 어두운 판
        x0 = 17 - y
        for x in range(1, 15):
            if x == x0 or x == x0 - 1 and y % 3 == 0: im.putpixel((x, y), hx('f4e8f4') + (255,))
            elif x > x0: im.putpixel((x, y), hx('2c2434') + (255,))
    for x, y in ((3, 11), (2, 12), (3, 12), (4, 12), (3, 13)): im.putpixel((x, y), hx('7cb0ff') + (255,))
    st = Image.new('RGBA', (11, 11))
    for y, row in enumerate(STAR):
        for x, k in enumerate(row):
            if k != '.': st.putpixel((x, y), hx(BASE[k]) + (255,))
    return over(im, st, (4, 1))
SUBS[117] = edge_icon()

VB, VE = '2c1a4c', '160c28'      # 칩 슈터 특성 바탕 (보랏빛)
WB, WE = '4c1420', '240810'      # 극한의 승부사 특성 바탕 (포도주빛)
TAL = {
 # 거스름돈: 칩과 되돌아오는 초록 화살표
 414: over(grid(["", "", "......nnnnn", "....nnNNNNNnn", "...nN.......Nn", "...n.........n", ".nnnnn.......n", "..nnn........n", "...n.........N", "", "", "", "", "", "", ""], BASE, VB, VE), chip('gold'), (4, 5)),
 # 도탄: 붉은 표적 둘 사이로 꺾이는 칩의 길
 415: over(grid(["", "", ".......rrr", "......rRRRr", "......rRWRr", "......rRRRr", ".......rrr", ".....y....y", "", "...y.......y", "", ".y..........y", "..........rr", "", "", ""], BASE, VB, VE),
           Image.new('RGBA', (1, 1)), (0, 0)),
 # 두둑한 밑천: 높이 쌓은 칩 두 줄
 416: grid(["", "", "..oooooo", ".oyyyyyyo", ".oYWYYWgo", ".oooooooo", ".orrrrrRo", ".oRWRRWRo.....", ".ooooooooooooo", ".obbbbbooyyyyyyo", ".oBWBBWooYWYYWgo", ".ooooooooooooooo", ".onnnnnoorrrrrRo", ".oNWNNWooRWRRWRo", ".oooooooooooooo", ""], BASE, VB, VE),
 # 벼랑 끝 승부: 벼랑 끝에 걸린 별
 417: grid(["", "", "..........y", ".........yyy", ".......yyyyYYY", "........yyYYY", "........yYYYY", "........YYgYY", "........Y...g", ".nnnnnnn", ".sssswss", ".SssSss", ".sSsssS", ".SssS", ".sSS", ""], BASE, WB, WE),
 # 티끌 모아 태산: 씨앗과 룬석이 쌓인 산
 418: grid(["", "", ".......y", ".......Y", "......bbB", "......bBB", ".....nnnyy", ".....nNNyY", "....sswbbnn", "....sSSbBnN", "...yynnnsswbb", "...yYnNNsSSbB", "..nnbbyyynnnss", "..nNbBYYynNNsS", "", ""], BASE, WB, WE),
 # 별의 위광: 검 위에서 빛나는 별
 419: grid(["", ".......y", "...y...y...y", "....y.yyy.y", "......yyY", "..yyyyyyYYYYY", "....yyyYYYY", ".....yYYYg", "....yyYWYYg", "....Yg.W.gY", ".......W", ".......w", ".......w", ".....YYYYY", ".......g", ""], BASE, WB, WE),
}
# 도탄: 표적·점선 위에 작은 칩을 얹음
MINI = ["..oooo..", ".owaawo.", "oaabbaao", "owbccbwo", "owbccbwo", "oaabbaao", ".owaawo.", "..oooo.."]
TAL[415] = grid(["", "", "..........rrrr", ".......Y.rRRRRr", ".........rRWWRr", ".......Y.rRWWRr", ".........rRRRRr", "..........rrrr", ".........y", "........y", "..rrr..y", ".rRRRr", ".rRWRr", ".rRRRr", "..rrr", ""], BASE, VB, VE)
TAL[415] = over(TAL[415], chip('gold', MINI), (1, 1))

def paste(sheet, im, x, y, w=16, h=16):
    sheet.paste((0, 0, 0, 0), (x, y, x + w, y + h)); sheet.alpha_composite(im, (x, y))

def main(pv=None):
    p = A + 'sprites/items.png'; it = Image.open(p).convert('RGBA')
    if it.height < 864: n = Image.new('RGBA', (256, 864)); n.paste(it, (0, 0)); it = n
    for i, c in enumerate(ORDER): paste(it, case(c), i * 16, 53 * 16); paste(it, chip(c), (6 + i) * 16, 53 * 16)
    it.save(p)
    p = A + 'interfaces/buffs.png'; b = Image.open(p).convert('RGBA')
    for i, c in enumerate(ORDER[1:5]): k = 111 + i; paste(b, tiny(c), k % 18 * 7, k // 18 * 7, 7, 7)
    b.save(p)
    p = A + 'interfaces/large_buffs.png'; b = Image.open(p).convert('RGBA')
    for i, c in enumerate(ORDER[1:5]): k = 111 + i; paste(b, large(c), k % 16 * 16, k // 16 * 16)
    b.save(p)
    p = A + 'interfaces/hero_icons.png'; h = Image.open(p).convert('RGBA')
    for k, im in SUBS.items(): paste(h, im, k % 8 * 16, k // 8 * 16)
    h.save(p)
    p = A + 'interfaces/talent_icons.png'; t = Image.open(p).convert('RGBA')
    if t.height < 224: n = Image.new('RGBA', (512, 224)); n.paste(t, (0, 0)); t = n
    for k, im in TAL.items(): paste(t, im, k % 32 * 16, k // 32 * 16)
    t.save(p)
    if pv:
        rows = [[case(c) for c in ORDER] + [chip(c) for c in ORDER], [large(c) for c in ORDER[1:5]] + [tiny(c) for c in ORDER[1:5]], list(SUBS.values()) + list(TAL.values())]
        k = 8; S = Image.new('RGBA', (12 * 18 * k, 3 * 18 * k), (70, 66, 74, 255))
        for y, r in enumerate(rows):
            for x, im in enumerate(r): S.alpha_composite(im.resize((im.width * k, im.height * k), 0), (x * 18 * k + k, y * 18 * k + k))
        S.save(pv)

if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
