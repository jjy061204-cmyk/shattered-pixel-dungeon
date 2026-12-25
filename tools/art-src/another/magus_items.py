# 마도서(펼친 책)·대마법사의 마법서(낡은 책)·완전한 인장 — items.png 57줄 14~16칸 (12-25). python3 magus_items.py [확인.png] [write]
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'items.png')
C = {'.': None, 'k': (26, 26, 34), 'n': (24, 44, 98), 'N': (40, 74, 150), 'b': (74, 122, 206), 's': (190, 204, 226), 'S': (240, 246, 255),
     'p': (206, 192, 160), 'q': (232, 222, 194), 'P': (252, 248, 232), 'c': (70, 170, 240), 'C': (170, 226, 255), 'g': (214, 160, 58), 'G': (255, 224, 130), 'd': (128, 86, 30),
     'v': (62, 26, 58), 'V': (94, 40, 84), 'w': (134, 66, 116), 'l': (74, 50, 34), 'L': (112, 78, 50), 'i': (92, 96, 112), 'I': (150, 156, 174)}
#펼친 마도서: 남빛 표지, 왼쪽 면에 마법진·오른쪽 면에 글줄, 가운데로 빛
TOME = """
......kkk.kkk...
..kkkkPPPkPPPkkk
.kNqPPPPPkPPPPqN
.kNqPcccPkPcCcPq
.kNqcPcPckPPPPPq
.kNqcccccPkccCPq
.kNqcPcPckPPPPPq
.kNqPcccPkPcccPq
.kNqPPPPPkPPPPPq
.kNpqqqPPkPPqqqp
.kNkkkkqqkqqkkkk
.knnnnnkkkkknnnn
..kkkkkkSCSkkkkk
.......kCSCk....
........kkk.....
................
"""
#대마법사의 마법서: 자줏빛 낡은 가죽, 금 간 금빛 서클과 끊어진 쇠사슬
GRIM = """
..kkkkkkkkkkk...
.kwVVVVVVVVVvk..
.kVgVVVVVVVgvkk.
.kVVVgGGgVVVvqk.
.kVVgkVVVgVVvPk.
iIIiGVVcVVkVvqk.
kkkIIkcCcVGVvPk.
.kVVGkIIcVGVvqk.
.kVVgVVkIIiiIIk.
.kVVVgkGgVkkkIIi
.kVVVVVVVVVVvPkk
.kVgVVVVVVVgvqk.
.kvvvvvvvvvvvPk.
.klPqPqPqPqPqqk.
..klllllllllllk.
...kkkkkkkkkkk..
"""
def grid(t):
    im = Image.new('RGBA', (16, 16))
    rows = t.strip('\n').split('\n')
    for y, r in enumerate(rows):
        for x, ch in enumerate(r[:16]):
            if C.get(ch): im.putpixel((x, y), C[ch] + (255,))
    return im
def seal(items):
    """원작 부러진 인장의 도트에서 금을 메우고 가운데 문양을 금빛으로"""
    s = items.crop((32, 48, 48, 64)); o = Image.new('RGBA', (16, 16))
    N = 13; cx = cy = 6.0
    for y in range(16):
        for x in range(16):
            r, g, b, a = s.getpixel((x, y))
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
            if d > 6.7: continue
            edge = d > 5.6
            if edge: c = (42, 42, 48)
            elif d > 4.4: c = (222, 26, 26) if x + y < 11 else (128, 6, 10)      # 둘레 밀랍
            elif d > 3.6: c = (96, 0, 4) if x + y < 12 else (186, 16, 18)       # 눌린 골
            else: c = (158, 8, 12)
            o.putpixel((x, y), c + (255,))
    # 온전한 문양: 금빛 별 방패
    E = ["..G..", ".gGg.", "GGGGd", ".gGd.", "..d.."]
    for y, r in enumerate(E):
        for x, ch in enumerate(r):
            if ch != '.': o.putpixel((4 + x, 4 + y), C[ch] + (255,))
    for x, y, c in ((3, 2, (255, 120, 110)), (4, 1, (255, 120, 110)), (2, 3, (244, 70, 64))): o.putpixel((x, y), c + (255,))
    return o
def main():
    im = Image.open(P).convert('RGBA'); T = [grid(TOME), grid(GRIM), seal(im)]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            pv = Image.new('RGBA', (3 * 170, 164), (74, 74, 84, 255))
            for i, t in enumerate(T): pv.alpha_composite(t.resize((160, 160), 0), (i * 170, 2))
            pv.save(a)
    for t in T: print(t.getbbox())
    if 'write' in sys.argv:
        for i, t in enumerate(T):
            b = t.getbbox(); t2 = t.crop(b); x, y = (13 + i) * 16, 56 * 16
            im.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); im.paste(t2, (x, y))
        im.save(P)
if __name__ == '__main__': main()
