import random
from PIL import Image
from hd import *
import castle_hd as A
F = [A.floor(0).img(), A.floor(1).img(), A.floor(2).img()]
cp = A.carpet().img(); cw = A.carpet(True).img()
w = A.wall().img(); wa = A.wall(True).img()
out = Image.new('RGBA', (32*8, 32*6), (0,0,0,255))
r = random.Random(2)
for y in range(6):
    for x in range(8):
        v = r.randint(0,99)
        t = F[0] if v >= 52 else (F[1] if v >= 5 else F[2])
        out.alpha_composite(t, (x*32, y*32))
for y in range(3,5):
    for x in range(2,5):
        out.alpha_composite(cw if (x+y)%3==0 else cp, (x*32, y*32))
for x in range(8):
    out.alpha_composite(wa if x%3==1 else w, (x*32, 0))
zoom(out, 3).save('prev_mat.png')
