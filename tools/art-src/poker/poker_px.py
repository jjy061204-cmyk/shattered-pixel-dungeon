# 도박사 갑옷 능력 '쇼다운'·'야바위'(12-29): interfaces/poker.png(카드 앞뒤·문양·숫자), sprites/face_card.png(엎어 둔 카드),
#  기술 아이콘 hero_icons 192·193, 특성 아이콘 talent_icons 487~492.  python3 poker_px.py [write] [확인.png]
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/')
INK, RED = (38, 34, 48), (206, 40, 46)
PAL = {'k': INK, 'r': RED, 'R': (240, 92, 84), 'w': (250, 246, 236), 'c': (226, 216, 198), 'd': (176, 160, 140), 'o': (52, 38, 40),
       'g': (18, 74, 58), 'G': (32, 112, 84), 'h': (58, 152, 112), 'y': (250, 204, 92), 'Y': (255, 238, 172), 'z': (184, 118, 40),
       'b': (74, 134, 214), 'B': (150, 206, 255), 'v': (110, 60, 160), 's': (120, 124, 140), 'S': (190, 196, 208), 'f': (255, 140, 40)}
def grid(rows, w=None, h=None, out=False):
    w = w or max(len(r) for r in rows); h = h or len(rows); im = Image.new('RGBA', (w, h)); p = im.load(); on = set()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in PAL: p[x, y] = PAL[ch] + (255,); on.add((x, y))
    if out:
        for x, y in list(on):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if q not in on and 0 <= q[0] < w and 0 <= q[1] < h: p[q] = (0, 0, 0, 102)
    return im
SUIT = {'S': ['....kk....', '...kkkk...', '..kkkkkk..', '.kkkkkkkk.', 'kkkkkkkkkk', 'kkkkkkkkkk', '.kk.kk.kk.', '....kk....', '...kkkk...', '..........'],
        'H': ['.rr....rr.', 'rRRr..rrrr', 'rRrrrrrrrr', 'rrrrrrrrrr', 'rrrrrrrrrr', '.rrrrrrrr.', '..rrrrrr..', '...rrrr...', '....rr....', '..........'],
        'D': ['....rr....', '...rRrr...', '..rRrrrr..', '.rRrrrrrr.', 'rrrrrrrrrr', '.rrrrrrrr.', '..rrrrrr..', '...rrrr...', '....rr....', '..........'],
        'C': ['...kkkk...', '...kkkk...', '...kkkk...', '.kk.kk.kk.', 'kkkkkkkkkk', 'kkkkkkkkkk', '.kk.kk.kk.', '....kk....', '...kkkk...', '..........']}
SMALL = {'S': ['..k..', '.kkk.', 'kkkkk', 'k.k.k', '.kkk.'], 'H': ['rr.rr', 'rrrrr', 'rrrrr', '.rrr.', '..r..'], 'D': ['..r..', '.rrr.', 'rrrrr', '.rrr.', '..r..'], 'C': ['.kkk.', '.kkk.', 'kkkkk', 'k.k.k', '.kkk.']}
RANK = ['.XX.|X..X|X..X|XXXX|X..X|X..X|X..X', 'XXX.|...X|...X|.XX.|X...|X...|XXXX', 'XXX.|...X|...X|.XX.|...X|...X|XXX.', 'X..X|X..X|X..X|XXXX|...X|...X|...X', 'XXXX|X...|X...|XXX.|...X|...X|XXX.',
        '.XX.|X...|X...|XXX.|X..X|X..X|.XX.', 'XXXX|...X|..X.|..X.|.X..|.X..|.X..', '.XX.|X..X|X..X|.XX.|X..X|X..X|.XX.', '.XX.|X..X|X..X|.XXX|...X|...X|.XX.', 'X.XXX|X.X.X|X.X.X|X.X.X|X.X.X|X.X.X|X.XXX',
        '..XX|...X|...X|...X|X..X|X..X|.XX.', '.XX.|X..X|X..X|X..X|X.XX|X..X|.XXX', 'X..X|X..X|X.X.|XX..|X.X.|X..X|X..X']
W, H = 22, 32
def plate(fill, edge, lite):
    im = Image.new('RGBA', (W, H)); p = im.load()
    for y in range(H):
        for x in range(W):
            cx, cy = min(x, W - 1 - x), min(y, H - 1 - y)
            if cx + cy < 2: continue
            p[x, y] = (edge if cx == 0 or cy == 0 or cx + cy == 2 else lite if (x == 1 or y == 1) else fill) + (255,)
    return im
def back():
    im = plate(PAL['g'], PAL['o'], PAL['y']); p = im.load()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            cx, cy = min(x, W - 1 - x), min(y, H - 1 - y)
            if p[x, y][3] == 0 or p[x, y][:3] == PAL['o']: continue
            if cx == 1 or cy == 1 or cx + cy == 3: p[x, y] = (PAL['y'] if x + y < 27 else PAL['z']) + (255,)
            elif cx == 2 or cy == 2: p[x, y] = PAL['g'] + (255,)
            else:
                a, b = (x - 10.5), (y - 15.5); m = (abs(int(a * 2)) + abs(int(b * 2))) // 2 % 6
                p[x, y] = (PAL['h'] if m == 0 else PAL['G'] if m in (1, 5) else PAL['g']) + (255,)
    for y, r in enumerate(['...yy...', '..yYYy..', '.yYyyzy.', 'yYyyyzzy', 'yyyyyzzz', '.yyyzzz.', '..zzzz..', '...zz...']):
        for x, ch in enumerate(r):
            if ch != '.': p[7 + x, 12 + y] = PAL[ch] + (255,)
    return im
def poker():
    im = Image.new('RGBA', (128, 64)); im.paste(back(), (0, 0)); im.paste(plate(PAL['w'], PAL['d'], (255, 255, 252)), (22, 0))
    fr = Image.new('RGBA', (26, 36)); p = fr.load()                             # 바꿀 카드 테
    for y in range(36):
        for x in range(26):
            cx, cy = min(x, 25 - x), min(y, 35 - y)
            if (cx < 2 or cy < 2 or cx + cy < 5) and cx + cy >= 2: p[x, y] = (PAL['Y'] if (cx == 1 or cy == 1) and cx + cy > 2 else PAL['y']) + (255,)
    im.paste(fr, (46, 0))
    for i, s in enumerate('SHDC'): im.paste(grid(SUIT[s]), (80 + 11 * i, 0)); im.paste(grid(SMALL[s]), (80 + 6 * i, 12))
    for i, r in enumerate(RANK):
        for j, ch in enumerate('kr'): im.paste(grid([q.replace('X', ch) for q in r.split('|')]), (6 * i, 40 + 8 * j))
    return im
# ── 엎어 둔 카드(야바위): 14x16 8장 — 0~3 흔들림, 4~7 뒤집혀 조커가 드러나며 터짐
CARD = ['.oooooooooo.', 'oyyyyyyyyyzo', 'oygGggggGgzo', 'oyGhGggGhGzo', 'oygGgyzgGgzo', 'oyggyYyzggzo', 'oyggyyzzggzo', 'oygGgzzgGgzo', 'oyGhGggGhGzo', 'oygGggggGgzo', 'oyzzzzzzzzzo', '.oooooooooo.']
JOKE = ['.oooooooooo.', 'owwwwwwwwwco', 'owrwwwwwbwco', 'orrrwwwbbbco', 'owyrwwwbywco', 'owwwkwkwwwco', 'owwwwwwwwwco', 'owwrwwwrwwco', 'owwwrrrwwwco', 'owwwwwwwwwco', 'occcccccccco', '.oooooooooo.']
def narrow(rows, k):
    w = len(rows[0]); keep = {0: range(12), 1: (0, 1, 2, 4, 5, 6, 7, 9, 10, 11), 2: (0, 1, 4, 7, 10, 11), 3: (0, 6, 11)}[k]; pad = (12 - len(list(keep))) // 2
    return ['.' * pad + ''.join(r[i] for i in keep) + '.' * (12 - pad - len(list(keep))) for r in rows]
def facecard():
    im = Image.new('RGBA', (14 * 8, 16))
    fr = [(CARD, 0, 2), (CARD, 0, 1), (CARD, 0, 1), (CARD, 0, 2), (CARD, 1, 1), (CARD, 3, 0), (JOKE, 1, 0), (JOKE, 0, 1)]
    for i, (g, k, up) in enumerate(fr): im.alpha_composite(grid([''] * (3 - 0 - up + 0) + [' ' + r for r in narrow(g, k)], 14, 16, True), (14 * i, 0))
    return im
ICONS = {
 # 쇼다운: 부챗살로 편 카드 다섯 / 야바위: 엎은 카드 셋과 물음표
 'h192': ['................', '................', '...ww..ww..ww...', '..wwwwwwwwwwww..', '.wwrrwwkkwwrrww.', '.wwrrwwkkwwrrww.', '.dwwwdwwwwdwwwd.', '..dwwdwrrwdwwd..', '..dwwdrrrrdwwd..', '...dwdrrrrdwd...', '...dwdwrrwdwd...', '....ddwwwwdd....', '.....dwwwwd.....', '......dddd......', '................', '................'],
 'h193': ['................', '......yyy.......', '.....y..zy......', '........zy......', '.......zy.......', '.......z........', '................', '.......z........', '.gggg.gggg.gggg.', '.gyyg.gyyg.gyyg.', '.gyzg.gyzg.gyzg.', '.gyzg.gyzg.gyzg.', '.gzzg.gzzg.gzzg.', '.gggg.gggg.gggg.', '................', '................'],
 # 밑장빼기 / 판 키우기 / 쓸어 담기
 't487': ['................', '................', '...ggggggg......', '...gyyyyyg......', '...gyGhGyg......', '...gyhyhyg......', '...gyGhGyg......', '...gyyyyyg......', '...ggggggg......', '..dddddddddddd..', '..wwwwwwwwwrrww.', '..wwwwwwwwrrrrw.', '..dddddddddddd..', '.....BBB..B.....', '......BBBBB.....', '................'],
 't488': ['................', '.......yy.......', '......yYYy......', '.....yYyyzy.....', '....yyyyyzzz....', '......yyzz......', '......yyzz......', '..rrrryyzzbbbb..', '.rRRRrryybBBBBb.', '.rrrrrrrbbbbbbb.', '.wrwwrwrwbwwbwb.', '.rrrrrrrbbbbbbb.', '.wrwwrwrwbwwbwb.', '.rrrrrrrbbbbbbb.', '..rrrrr..bbbbb..', '................'],
 't489': ['................', '................', '..zz............', '..zyz...........', '...zyz..........', '....zyz.........', '.....zyzzzzzz...', '......zyyyyyyz..', '...............', '...rr..yy..bb...', '..rRrryYyybBbb..', '..rrrryyyybbbb..', '...rr..yy..bb...', '................', '................', '................'],
 # 늘어난 패 / 꽝 / 손은 눈보다 빠르다
 't490': ['................', '..ggggg.........', '..gyyyg.........', '..gyzyggggg.....', '..gyzygyyyg.....', '..gyyygyzyggggg.', '..ggggGyzygyyyg.', '......gyyygyzyg.', '......ggggGyzyg.', '....yy....gyyyg.', '....yy....ggggg.', '..yyyyyy........', '..yyyyyy........', '....yy..........', '....yy..........', '................'],
 't491': ['................', '..f....yy....f..', '...ff.yYYy.ff...', '....fyYYYYyf....', '..yyyYwwwwYyyy..', '...yYwrwwbwYy...', '..yYYwwwwwwYYy..', '.yYYYwkwwkwYYYy.', '..yYYwwwwwwYYy..', '...yYwrwwrwYy...', '..yyyYwrrwYyyy..', '....fyYYYYyf....', '...ff.yYYy.ff...', '..f....yy....f..', '................', '................'],
 't492': ['................', '................', '......wwww......', '....wwwwwwww....', '...wwBbbbbBww...', '..wwwbbkkbbwww..', '..wwwbbkkbbwww..', '...wwBbbbbBww...', '....wwwwwwww....', '......wwww......', '..SS............', '.....SSSSSSSS...', '.SSS............', '....SSSSSS......', '................', '................']}
def main():
    p, f = poker(), facecard(); ic = {k: grid(v, 16, 16, True) for k, v in ICONS.items()}
    if 'write' in sys.argv:
        p.save(A + 'interfaces/poker.png'); f.save(A + 'sprites/face_card.png')
        for fn, pre, cols in (('hero_icons', 'h', 8), ('talent_icons', 't', 32)):
            im = Image.open(A + 'interfaces/%s.png' % fn).convert('RGBA')
            for k, v in ic.items():
                if k[0] == pre: n = int(k[1:]); im.paste(v, (n % cols * 16, n // cols * 16))
            im.save(A + 'interfaces/%s.png' % fn)
        print('write')
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            v = Image.new('RGBA', (900, 760), (86, 82, 78, 255)); v.alpha_composite(p.resize((640, 320), 0), (0, 0)); v.alpha_composite(f.resize((14 * 8 * 6, 96), 0), (0, 330))
            for i, k in enumerate(ic): v.alpha_composite(ic[k].resize((96, 96), 0), (i * 104, 440))
            cards = Image.new('RGBA', (130, 34)); 
            for i, (r, s) in enumerate(((0, 'S'), (9, 'H'), (12, 'D'), (11, 'C'), (6, 'H'))):
                cards.paste(p.crop((22, 0, 44, 32)), (i * 24, 0)); red = s in 'HD'; g = p.crop((6 * r, 48 if red else 40, 6 * r + 6, 55 if red else 47)); cards.alpha_composite(g, (i * 24 + 3, 3)); si = 'SHDC'.index(s)
                cards.alpha_composite(p.crop((80 + 6 * si, 12, 85 + 6 * si, 17)), (i * 24 + 3, 12)); cards.alpha_composite(p.crop((80 + 11 * si, 0, 90 + 11 * si, 10)), (i * 24 + 8, 16))
            v.alpha_composite(cards.resize((780, 204), 0), (0, 550)); v.save(a)
main()
