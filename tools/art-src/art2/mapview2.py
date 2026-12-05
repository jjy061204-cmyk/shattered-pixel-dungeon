import re, random
from PIL import Image
exec(open('mapview.py').read().split("img.save(")[0].replace("P = Image.open(A + 'environment/custom_tiles/modern_props.png')","P = Image.open(A + 'environment/custom_tiles/modern_props.png')"))
FL = Image.open(A + 'environment/custom_tiles/modern_floors.png').convert('RGBA')
PK = Image.open(A + 'environment/custom_tiles/modern_parking.png').convert('RGBA')
# 다시 그리기: 가게 바닥 → 집기 → 점원
TYPES2 = TYPES
for s, ((lx, ty), lay) in enumerate(zip(POS, layouts)):
    o = TYPES2[s]
    for yy in range(len(lay)):
        for xx in range(10):
            v = 1 if (xx * 7 + yy * 13) % 5 == 0 else 0
            if o == 4: v = 1 if yy == 5 else 0
            if o in (0, 2): v = 0
            t = FL.crop(((o * 2 + v) * 16, 0, (o * 2 + v) * 16 + 16, 16))
            img.paste(t, ((lx + xx) * 16, (ty + yy) * 16 + 16))
    my = ty + len(lay) - 1 if ty < H // 2 else ty
    img.paste(FL.crop((o * 16, 16, o * 16 + 16, 32)), ((lx + 4) * 16, my * 16 + 16))
    for yy, row in enumerate(lay):
        for xx, c in enumerate(row):
            if c in PROP:
                pi = prop(PROP[c]); img.alpha_composite(pi, ((lx + xx) * 16, (ty + yy) * 16 + 16))
img.alpha_composite(PK.crop((0, 0, 288, 240)), (19 * 16, 32 * 16 + 16))
rnd = random.Random(5)
def pp(x, y, i): img.alpha_composite(prop(i), (x * 16, y * 16 + 16))
for bx, d in ((1, 1), (6, -1), (8, 1), (13, -1)):
    for r in range(1, 14):
        if rnd.random() < 0.4: continue
        i = 128 + rnd.randrange(4) * 4 + (2 if d > 0 else 0)
        pp(19 + bx, 32 + r, i); pp(20 + bx, 32 + r, i + 1)
pp(35, 33, 114); pp(35, 45, 101); pp(36, 39, 101)
VEN = Image.open(A + 'sprites/clerks.png').convert('RGBA')
for i, (x, y) in enumerate(((39, 35), (43, 35), (47, 35), (51, 35))):
    pp(x, y, 144 + i * 2); pp(x + 1, y, 145 + i * 2)
    v = VEN.crop((14, (7 + i) * 14, 28, (8 + i) * 14)); img.alpha_composite(v, (x * 16 + 1, (y - 1) * 16 + 17))
for y in range(32, 38):
    for x in range(11, 18):
        pp(x, y, 160 if (y in (32, 37) or x in (11, 17)) else 167)
pp(14, 37, 167); pp(13, 37, 161); pp(15, 37, 162); pp(12, 33, 168); pp(13, 33, 169); pp(16, 33, 163); pp(16, 35, 164); pp(12, 35, 165); pp(16, 36, 166); pp(14, 35, 101)
for X, Y, t in over: img.alpha_composite(t, (X, Y))
for X, Y, r in clerks:
    c = CL.crop((14, r * 14, 28, r * 14 + 14)); img.alpha_composite(c, (X, Y))
img.save('map_full.png'); img.resize((img.width * 2, img.height * 2), Image.NEAREST).save('map_full2x.png')
img.crop((0, 0, 896, 432)).save('map_top.png'); img.crop((0, 400, 896, img.height)).resize((1792, (img.height - 400) * 2), Image.NEAREST).save('map_bottom2x.png')
print(img.size)
