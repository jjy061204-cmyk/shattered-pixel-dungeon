# 거대한 도서관의 덧그림(12-29): environment/custom_tiles/library_props.png 144x16
#  0 푸른 마력등 1 '관내 화기엄금' 놋쇠 팻말 2 사다리 3~6 번져 나온 잠식(검보라 실핏줄) 7 책 더미 8 책장 밑으로 삐져나온 발 (숨어 있는 거니는 서가)
#  effects/library_shelf.png 16x24 — 레일을 타고 미끄러지는 책장 한 칸 (타일 시트의 책장 앞면 + 윗면)
# python3 props.py [확인.png]
import os, sys, random
from PIL import Image
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/')
P = {'z': (112, 72, 28), 'y': (190, 134, 48), 'Y': (248, 208, 104), 'm': (58, 120, 214), 'M': (130, 208, 255), 'N': (236, 250, 255), 'k': (30, 22, 24),
     'R': (214, 48, 40), 'r': (150, 28, 34), 'F': (255, 176, 60), 'o': (92, 52, 38), 'O': (128, 78, 52), 'h': (170, 112, 74), 'v': (40, 20, 54), 'V': (84, 40, 116), 'u': (142, 74, 186),
     'C': (122, 52, 48), 'g': (38, 80, 78), 'I': (40, 54, 108), 'Q': (238, 224, 190), 'q': (196, 170, 130)}
G = [
 ['................', '................', '......zYz.......', '.....zYYYz......', '......kyk.......', '.....kMMMk......', '....kMNNMmk.....', '....kMNNMmk.....', '....kmMMmmk.....', '.....kmmmk......', '......yYy.......', '.......y........'],
 ['................', '................', '.zyyyyyyyyyyyyz.', '.yYYYYYYYYYYYYy.', '.yYkkYYFYYkkYYy.', '.yYYYYFRRYYYYYy.', '.yYkYRFFrRYkkYy.', '.yYYYRrFRRrYYYy.', '.yYkYYRrRrYYkYy.', '.yYYYYrYYYrYYYy.', '.yYkkkYkkYkkkYy.', '.yYYYYYYYYYYYYy.', '.zyyyyyyyyyyyyz.', '..k..........k..'],
 ['...h.....h......', '...hoooooh......', '...h.....h......', '...h.....h......', '...hoooooh......', '...h.....h......', '...h.....h......', '...hoooooh......', '...h.....h......', '...h.....h......', '...hoooooh......', '...h.....h......', '...h.....h......', '...hoooooh......', '...h.....h......', '...o.....o......'],
]
def tendril(seed):
    rnd = random.Random(seed); im = Image.new('RGBA', (16, 16)); p = im.load()
    for k in range(3 + seed % 2):
        x, y = rnd.uniform(3, 12), rnd.uniform(3, 12); a = rnd.uniform(0, 6.28)
        import math
        for s in range(rnd.randrange(7, 12)):
            xi, yi = int(x), int(y)
            if 0 <= xi < 16 and 0 <= yi < 16: p[xi, yi] = (P['u'] if s < 1 else P['V'] if s < 4 else P['v']) + (255 if s < 5 else 190,)
            a += rnd.uniform(-.7, .7); x += math.cos(a); y += math.sin(a) * .8
    return im
PILE = ['................'] * 8 + ['.....CCCCCC.....', '.....QqQqQQ.....', '....gggggggg....', '....qQQqQQqQ....', '...IIIIIIIII....', '...QqQQqQQqQ....', '..CCCCCCCCCCC...', '..QQqQQqQQqQQ...']
def cell(rows):
    im = Image.new('RGBA', (16, 16)); p = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in P: p[x, y] = P[ch] + (255,)
    return im
LURK = ['................'] * 13 + ['...OO......OO...', '..oOoO....OoOo..', '..h.h......h.h..']
s = Image.new('RGBA', (144, 16))
for i, g in enumerate(G): s.paste(cell(g), (16 * i, 0))
for i in range(4): s.paste(tendril(11 + i), (16 * (3 + i), 0))
s.paste(cell(PILE), (112, 0)); s.paste(cell(LURK), (128, 0)); s.save(E + 'environment/custom_tiles/library_props.png')
t = Image.open(E + 'environment/tiles_library.png').convert('RGBA'); shelf = Image.new('RGBA', (16, 24))
top = t.crop((13 * 16, 5 * 16, 14 * 16, 5 * 16 + 4)).resize((16, 10), 0); shelf.paste(top, (0, 0)); shelf.paste(t.crop((13 * 16, 5 * 16, 14 * 16, 6 * 16)), (0, 8)); shelf.save(E + 'effects/library_shelf.png')
for a in sys.argv[1:]:
    if a.endswith('.png'):
        o = Image.new('RGBA', (1280, 460), (92, 100, 122, 255)); o.alpha_composite(s.crop((0, 0, 128, 16)).resize((1280, 160), 0), (0, 0)); o.alpha_composite(shelf.resize((160, 240), 0), (10, 190)); o.save(a)
