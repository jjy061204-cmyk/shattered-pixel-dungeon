# 도적의 세 번째 전직 '자객' 그림 (12-25) — 모두 1배 글자 격자 손도트.  python3 art.py [확인그림.png]
#  items.png 56줄: 12 기름 추출 세트(나사 압착기) 13 짐승 기름 14 식물 기름 · hero_icons 120(전직) · talent_icons 423~425 · buffs/large_buffs 116(기름 방울, 게임에서 기름 빛깔로 물듦)
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
sys.path.insert(0, os.path.join(HERE, '..', 'eastern'))
from icons import OUT
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = dict(S='dfe3ea', s='a8b0c0', d='6c7486', L='c89858', W='9c6a34', D='6a431c', C='f4e6c0', c='d8c090', b='a88c5c', Y='ffd860', y='e0a028', o='a86a14', G='c87850', g='965034', e='683420',
         K='c09058', k='8a5c30', V='e4f4e8', v='a8ccb4', w='6c9880', T='fff4dc', t='ecd8b0', u='c8ac7c')
PRESS = ["................",
         "...SSSssssdd....",
         ".......Sd.......",
         "..LLLWWWWWWDD...",
         "..LD...Sd..LD...",
         "..LD...Sd..LD...",
         "..LD.SSssd.LD...",
         "..LD.CCccb.LD...",
         "..LD.Cccbb.LD...",
         "..LWWWWWWWWDD...",
         "..LD...Y...LD...",
         "..LD...y...LD...",
         ".LWD.GYYyg.LWD..",
         ".....Gyyog......",
         "......gge.......",
         "................"]
ANIMAL = ["................",
          "................",
          "......TT........",
          "....TTTttu......",
          "...TTtttttu.....",
          "..GGGGGgggge....",
          "..GGgggggge.....",
          "...eeeeeee......",
          "...GGggggge.....",
          "..GGgggggggge...".replace('ge...', 'e....'),
          "..Gggggggggee...".replace('ee...', 'e....'),
          "..Gggggggggge...".replace('ge...', 'e....'),
          "...gggggggee....",
          "....eeeeee......",
          "................",
          "................"]
PLANT = ["................",
         "......Kk........",
         "......Kk........",
         ".....Vvvw.......",
         "......Vw........",
         "......Vw........",
         ".....Vvvw.......",
         "....VYYYyw......",
         "...VYYYyyow.....",
         "...VYTYyyow.....",
         "...VYYyyyow.....",
         "...vYyyyoow.....",
         "....wyyoow......",
         ".....wwww.......",
         "................",
         "................"]

def item(rows, src=P):
    im = Image.new('RGBA', (16, 16)); on = {(x, y): src[k] for y, r in enumerate(rows) for x, k in enumerate(r) if k != '.'}
    for (x, y) in on:
        for i in range(-1, 2):
            for j in range(-1, 2):
                q = (x + i, y + j)
                if q not in on and 0 <= q[0] < 16 and 0 <= q[1] < 16: im.putpixel(q, OUT)
    for q, c in on.items(): im.putpixel(q, hx(c))
    return im

# 전직·특성 아이콘: 원작 도적 아이콘 문법 — 검은 바탕, 두세 빛깔의 큼직한 모양. 비스듬한 단검에서 초록 기름이 흘러 떨어짐
Q = dict(W='e8e8f0', w='a0a0b0', g='38d04c', G='1c8a30', b='8a5a2a', y='ffe040', r='ff1a38', R='9c1020', k='000000', c='f0f0f0')
KNIFE = ["................",
         "............WW..",
         "...........WWw..",
         "..........gWw...",
         ".........ggw....",
         "........Wgg.....",
         ".......WWgG.....",
         "......WWwg......",
         "..ww.WWw.g......",
         "...wWWw..G......",
         "....ww..........",
         "...bbww..g......",
         "..bb..w.........",
         ".bb......G......",
         "................",
         "................"]
MARK = {423: ["..yy..", ".yyyy.", "yyyyyy", "..yy..", "..yy..", "..yy.."],        # 더 오래 (원작식 위 화살표)
        424: [".g....", "ggG...", "ggG.g.", ".G.ggG", "...ggG", "....G."],        # 방울 둘
        425: [".cccc.", "cccccc", "ckcckc", "cccccc", ".cccc.", ".c..c."]}        # 해골 (해로운 효과)
def icon(mark=None):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 255))
    for y, r in enumerate(KNIFE):
        for x, k in enumerate(r):
            if k != '.' and not (mark and x >= 8 and y >= 8): im.putpixel((x, y), hx(Q[k]))
    if mark:
        for y, r in enumerate(MARK[mark]):
            for x, k in enumerate(r):
                if k != '.': im.putpixel((x + 9, y + 9), hx(Q[k]))
    for q in ((0, 0), (15, 0), (0, 15), (15, 15)): im.putpixel(q, (0, 0, 0, 0))
    return im

DROP7 = ["...W...", "...W...", "..WWw..", ".WWwww.", ".WWwwg.", ".wwwgg.", "..ggg.."]
DROP16 = ["................", ".......kk.......", "......kWWk......", "......kWWk......", ".....kWWwwk.....", ".....kWWwwk.....", "....kWWWwwwk....", "...kWWWwwwwwk...",
          "...kWWwwwwwwk...", "..kWWWwwwwwwgk..", "..kWcWwwwwwggk..", "..kWcwwwwwgggk..", "...kWcwwwgggk...", "...kkwwggggkk...", ".....kkkkkk.....", "................"]
B = dict(W='ffffff', w='d0d0d0', g='989898', k='181818', c='ffffff')
def drop(rows):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != '.': im.putpixel((x, y), hx(B[k]))
    return im

def main(pv=None):
    out = [('sprites/items.png', 55 * 16 + 11, 16, item(PRESS)), ('sprites/items.png', 0, 16, item(ANIMAL)), ('sprites/items.png', 0, 16, item(PLANT))]
    put = [('sprites/items.png', (11 * 16, 55 * 16), item(PRESS)), ('sprites/items.png', (12 * 16, 55 * 16), item(ANIMAL)), ('sprites/items.png', (13 * 16, 55 * 16), item(PLANT)),
           ('interfaces/hero_icons.png', (120 % 8 * 16, 120 // 8 * 16), icon())] + [('interfaces/talent_icons.png', (k % 32 * 16, k // 32 * 16), icon(k)) for k in MARK] + \
          [('interfaces/buffs.png', (116 % 18 * 7, 116 // 18 * 7), drop(DROP7)), ('interfaces/large_buffs.png', (116 % 16 * 16, 116 // 16 * 16), drop(DROP16))]
    sh = {}
    for f, at, im in put:
        s = sh.setdefault(f, Image.open(A + f).convert('RGBA')); s.paste((0, 0, 0, 0), (at[0], at[1], at[0] + im.width, at[1] + im.height)); s.alpha_composite(im, at)
        if 'items' in f: print(at, im.getbbox())
    for f, s in sh.items(): s.save(A + f)
    if pv:
        S = Image.new('RGBA', (len(put) * 136 + 8, 144), (90, 86, 80, 255))
        for i, (_, _, im) in enumerate(put): z = 128 // im.width; S.alpha_composite(im.resize((im.width * z, im.height * z), 0), (8 + i * 136, 8))
        S.save(pv)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
