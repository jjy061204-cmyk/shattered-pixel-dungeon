import random
from PIL import Image
from hd import *
import castle_hd as A
def rgbl(*hs): return [A.rgb(h) for h in hs]
PALS = {
 'slate': rgbl('121318','1a1c23','22252e','2a2e39','333844','3c4250','474d5d','535a6b'),
 'mauve': rgbl('151218','1e1921','28212b','322a36','3d3341','493e4d','56495a','645569'),
 'umber': rgbl('15110f','1e1815','28201c','332923','3e332c','4a3c34','58483e','67554a'),
}
WARM = rgbl('171214','211a1c','2b2124','362a2d','423337','4e3d40','5c484b','6b5458')
water = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water_blood.png').convert('RGBA')
water = zoom(water, 2)
cp = A.carpet().img()
out = Image.new('RGBA', (32*15, 32*5), (0,0,0,255))
for k,(name,R) in enumerate(PALS.items()):
    Fs = [A.brick_floor(R, v, warm=WARM).img() for v in range(3)]
    r = random.Random(5)
    for y in range(5):
        for x in range(5):
            v = r.randint(0,99)
            t = Fs[0] if v >= 52 else (Fs[1] if v >= 5 else Fs[2])
            out.alpha_composite(t, (k*160 + x*32, y*32))
    out.alpha_composite(cp, (k*160+32, 64)); out.alpha_composite(cp, (k*160+64, 64))
    out.paste(water.crop((0,0,32,32)), (k*160+96, 96))
zoom(out, 2).save('floortest.png')
