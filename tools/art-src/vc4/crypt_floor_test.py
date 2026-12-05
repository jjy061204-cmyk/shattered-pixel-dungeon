import random
from PIL import Image
from hd import *
import castle_hd as CH
from castle_hd import ramp
CFLOOR = ramp('121310','1a1c17','23261f','2c3027','363a2f','414538','4d5242','5a5f4d')
CFLOORW = ramp('15120f','1e1a15','28221c','322b23','3d342b','493e33','56493c','635546')
def basket():
    L = []
    for (sx, sy, hor) in [(0, 0, 1), (16, 16, 1), (16, 0, 0), (0, 16, 0)]:
        for j in range(2):
            if hor: L.append((sx, sy + 8 * j, 16, 8))
            else: L.append((sx + 8 * j, sy, 8, 16))
    return [(x, y, w, h, False) for (x, y, w, h) in L]
def running():
    L = []
    for c in range(3):
        y0 = [0, 11, 22][c]; hh = [11, 11, 10][c]
        off = [0, 9, 4][c]
        xs = [0, 13] if c != 1 else [0, 17]
        ws = [13, 19] if c != 1 else [17, 15]
        for b in range(2):
            L.append(((xs[b] + off) % 32, y0, ws[b], hh))
    return [(x, y, w, h, x + w > 32) for (x, y, w, h) in L]
out = Image.new('RGBA', (32*15, 32*5), (0,0,0,255))
for k, lay in enumerate([basket, running, CH.herring]):
    Fs = [CH.brick_floor(CFLOOR, v, warm=CFLOORW, layout=lay).img() for v in range(3)]
    r = random.Random(5)
    for y in range(5):
        for x in range(5):
            v = r.randint(0,99)
            t = Fs[0] if v >= 52 else (Fs[1] if v >= 5 else Fs[2])
            out.alpha_composite(t, (k*160 + x*32, y*32))
zoom(out, 2).save('crypt_floor_test.png')
