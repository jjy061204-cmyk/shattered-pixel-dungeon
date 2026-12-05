import sys, random
sys.path.insert(0, '/home/claude/work/dimtiles')
import cracks
from PIL import Image
ENV = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
REGIONS = ['sewers', 'prison', 'caves', 'city']
WATER = {'sewers': 'water0.png', 'prison': 'water1.png', 'caves': 'water2.png', 'city': 'water3.png'}

def tint(px, t=0.18):
    r, g, b, a = px
    if a == 0: return px
    l = (r * 0.3 + g * 0.59 + b * 0.11)
    tr, tg, tb = l * 0.80, l * 0.70, min(255, l * 1.15 + 16)
    return (round(r + (tr - r) * t), round(g + (tg - g) * t), round(b + (tb - b) * t), a)

def make_region(name, out_dir):
    src = Image.open(ENV + 'tiles_%s.png' % name).convert('RGBA')
    im = Image.new('RGBA', src.size)
    sp, dp = src.load(), im.load()
    for y in range(src.height):
        for x in range(src.width):
            dp[x, y] = tint(sp[x, y])
    # 바닥 타일에 직접 그린 균열은 같은 모양이 되풀이되어 빼고, 균열은 덧그림(dimension_cracks.png)으로만
    im.save(out_dir + 'tiles_dim_%s.png' % name)
    w = Image.open(ENV + WATER[name]).convert('RGBA')
    wp = w.load()
    for yy in range(w.height):
        for xx in range(w.width):
            wp[xx, yy] = tint(wp[xx, yy], 0.3)
    w.save(out_dir + 'water_dim_%s.png' % name)

def make_overlays(out):
    # 32x32 칸 10개: 0~5 바닥 균열(큰 것·작은 것), 6~9 벽 균열(세로)
    rng = random.Random('dim-overlay-2')
    sheet = Image.new('RGBA', (32 * 10, 32), (0, 0, 0, 0))
    for i in range(10):
        wall = i >= 6
        big = (i % 2 == 0)
        o = cracks.overlay(rng, 32, 32, vertical=True if wall else None,
                           size=(0.95 if big else 0.7) if not wall else 0.85, wide=big)
        sheet.paste(o, (i * 32, 0))
    sheet.save(out)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else './'
    for r in REGIONS: make_region(r, out)
    make_overlays(out + 'dimension_cracks.png')
    print('ok')
