# 사냥꾼 전직마다 변형된 활 (12-25, 사용자 요청) — 원작 영혼의 활 도트(items.png 10줄 1칸)를 밑바탕으로 같은 굵기·외곽선 그대로
#  items.png 54줄 13~15칸: 저격의 활(잿빛 나무)·생명의 활(덩굴과 자잘한 꽃)·표적의 활(가운데 과녁, 붉은 띠)
#  buffs/large_buffs 115: 표적지 표식.   python3 bows.py [확인그림.png]
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
hx = lambda s, a=255: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
OUT = (0, 0, 0, 102)
SRC = {'ccb572': 'L', '998856': 'D', '886a2e': 'g', '634b1c': 'G', '00ffff': 's', '000000': 'o'}      # 활대 밝음·그늘, 손잡이 밝음·그늘, 시위, 외곽선

def read():
    im = Image.open(A + 'sprites/items.png').convert('RGBA').crop((0, 144, 16, 160)); g = {}
    for y in range(16):
        for x in range(16):
            p = im.getpixel((x, y))
            if p[3]: g[(x, y)] = SRC['%02x%02x%02x' % p[:3]]
    return g

def paint(g, pal, extra=()):
    im = Image.new('RGBA', (16, 16)); solid = set()
    for q, k in g.items():
        im.putpixel(q, pal[k]); solid |= {q} if k != 'o' else set()
    ex = dict(extra)
    for q, c in ex.items():
        if 0 <= q[0] < 16 and 0 <= q[1] < 16: im.putpixel(q, hx(c)); solid.add(q)
    for (x, y) in list(ex):                                          # 덧붙인 칸 둘레에도 원작과 같은 반투명 검은 외곽선
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < 16 and 0 <= q[1] < 16 and im.getpixel(q)[3] == 0: im.putpixel(q, OUT)
    return im

def sniper(g):
    # 잿빛 나무: 밝은 회색 활대에 나뭇결 한두 칸, 짙은 가죽 손잡이, 쇠를 두른 활 끝
    pal = dict(L=hx('b4bac2'), D=hx('7c838e'), g=hx('4a505c'), G=hx('30343e'), s=hx('bfe4ff', 120), o=OUT)
    return paint(g, pal, {(5, 2): '98a0aa', (13, 10): '98a0aa', (1, 1): 'e8eef4', (14, 14): 'e8eef4', (3, 2): 'd0d6dc', (13, 12): 'd0d6dc'}.items())

def warden(g):
    # 살아 있는 나무: 활대를 감는 초록 덩굴, 잎, 자잘한 꽃 셋(분홍·흰·노랑)
    pal = dict(L=hx('c09a62'), D=hx('86602f'), g=hx('8a6430'), G=hx('5a3c1a'), s=hx('9cffb0', 120), o=OUT)
    vine, leaf = '3c9440', '7cd860'
    ex = {(3, 2): vine, (5, 3): vine, (9, 4): vine, (10, 6): vine, (12, 7): vine, (13, 11): vine, (13, 13): vine,
          (3, 1): leaf, (4, 3): leaf, (10, 3): leaf, (9, 6): leaf, (14, 12): leaf, (12, 11): leaf,
          (6, 1): 'ff9cc8', (5, 2): 'ff9cc8', (6, 2): 'ffd84c', (7, 2): 'ff9cc8', (6, 3): 'e070a4',
          (11, 4): 'ffffff', (10, 5): 'ffffff', (11, 5): 'ffd84c', (12, 5): 'ffffff', (11, 6): 'dcd4e4',
          (13, 8): 'c49cff', (12, 9): 'c49cff', (13, 9): 'ffd84c', (14, 9): 'c49cff', (13, 10): '9c74dc'}
    return paint(g, pal, ex.items())

def thrower(g):
    # 가운데에 과녁을 단 활: 붉은 칠 띠, 밧줄 감은 끝
    pal = dict(L=hx('d8a868'), D=hx('9c6a38'), g=hx('9c6a38'), G=hx('6a4422'), s=hx('ffd0a0', 120), o=OUT)
    ex = {(3, 2): 'd83c34', (4, 2): 'f4ece0', (5, 2): 'd83c34', (13, 10): 'd83c34', (13, 11): 'f4ece0', (13, 12): 'd83c34'}
    eye = [".rrrr.", "rwwwwr", "rwRRwr", "rwRRwr", "RwwwwR", ".RRRR."]
    for y, row in enumerate(eye):
        for x, k in enumerate(row):
            if k != '.': ex[(7 + x, 3 + y)] = {'r': 'e84a40', 'w': 'f8f0e4', 'R': 'b02424'}[k]
    return paint(g, pal, ex.items())

BIG = ["................", ".....oooooo.....", "...oorrrrrroo...", "..orrwwwwwwrro..", "..orwwrrrrwwro..", ".orwwrrrrrrwwro.", ".orwrrwwwwrrwro.", ".orwrrwRRwrrwro.",
       ".orwrrwRRwrrwRo.", ".orwrrwwwwrrwRo.", ".orwwrrrrrrwwRo.", "..orwwrrRRwwRo..", "..orrwwwwwwRRo..", "...ooRRRRRRoo...", ".....oooooo.....", "................"]
TINY = ["..rrr..", ".rwwwr.", "rwrrrwr", "rwrwrwR", "rwrrrwR", ".rwwwR.", "..RRR.."]
def mark(rows):
    P = {'o': '2c0c0c', 'r': 'e84a40', 'w': 'f8f0e4', 'R': 'a82424'}; im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != '.': im.putpixel((x, y), hx(P[k]))
    return im

def main(pv=None):
    g = read(); bows = [sniper(g), warden(g), thrower(g)]
    p = A + 'sprites/items.png'; it = Image.open(p).convert('RGBA')
    for i, b in enumerate(bows): x = (12 + i) * 16; it.paste((0, 0, 0, 0), (x, 848, x + 16, 864)); it.alpha_composite(b, (x, 848))
    it.save(p)
    for f, c, n, m in (('buffs', 7, 18, mark(TINY)), ('large_buffs', 16, 16, mark(BIG))):
        p = A + 'interfaces/%s.png' % f; s = Image.open(p).convert('RGBA'); x, y = 115 % n * c, 115 // n * c
        s.paste((0, 0, 0, 0), (x, y, x + c, y + c)); s.alpha_composite(m, (x, y)); s.save(p)
    if pv:
        k = 10; ims = [it.crop((0, 144, 16, 160))] + bows + [mark(BIG), mark(TINY)]; S = Image.new('RGBA', (18 * k * len(ims), 18 * k), (84, 80, 74, 255))
        for i, im in enumerate(ims): S.alpha_composite(im.resize((im.width * k, im.height * k), 0), (i * 18 * k + k, k))
        S.save(pv)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
