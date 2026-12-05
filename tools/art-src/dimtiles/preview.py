import random
from PIL import Image
ENV = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
def tile(im, idx):
    x, y = (idx % 16) * 16, (idx // 16) * 16
    return im.crop((x, y, x + 16, y + 16))
RAISED_WALL = 5 * 16
def room(sheet, overlays=None, seed=1):
    rng = random.Random(seed)
    W, H = 12, 8
    out = Image.new('RGBA', (W * 16, H * 16), (0, 0, 0, 255))
    for y in range(H):
        for x in range(W):
            if y < 2:
                t = tile(sheet, RAISED_WALL + (0 if 0 < x < W - 1 else (2 if x == 0 else 1)))
            else:
                v = rng.random() * 100
                idx = 12 if v < 5 else (6 if v < 52.5 else 0)
                t = tile(sheet, idx)
            out.alpha_composite(t, (x * 16, y * 16))
    if overlays:
        ov = Image.open(overlays).convert('RGBA')
        for (x, y, k) in [(3, 1, 4), (8, 0, 5), (5, 4, 0), (9, 6, 2)]:
            o = ov.crop((k * 16, 0, k * 16 + 16, 16))
            out.alpha_composite(o, (x * 16, y * 16))
    return out
rows = []
for r in ['sewers', 'prison', 'caves', 'city']:
    a = room(Image.open(ENV + 'tiles_%s.png' % r).convert('RGBA'), seed=r)
    b = room(Image.open('tiles_dim_%s.png' % r).convert('RGBA'), 'dimension_cracks.png', seed=r)
    row = Image.new('RGBA', (a.width * 2 + 8, a.height), (20, 20, 20, 255))
    row.paste(a, (0, 0)); row.paste(b, (a.width + 8, 0))
    rows.append(row)
pv = Image.new('RGBA', (rows[0].width, sum(r.height + 6 for r in rows)), (20, 20, 20, 255))
y = 0
for r in rows: pv.paste(r, (0, y)); y += r.height + 6
pv = pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST)
pv.save('preview.png'); print(pv.size)
