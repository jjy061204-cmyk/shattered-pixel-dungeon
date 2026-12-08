# 어나더 마스터: 도박사 그림의 초록 부분을 금색으로 다시 칠함 (12-08)
#  - sprites/gambler_hd.png → sprites/gambler_master_hd.png (게임 안 도트)
#  - splashes/gambler.png   → splashes/gambler_master.png (영웅 선택 그림)
# 초록(색상 70~175도, 채도 0.15 이상)만 금빛 색상으로 옮기고, 금은 초록보다 어두워 보이므로 밝기를 조금 올림.
# 검정·흰색·살색·원래 금테는 그대로.
import colorsys
from PIL import Image

ROOT = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'

def gold(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    deg = h * 360
    if not (70 <= deg <= 175) or s < 0.15:
        return None
    # 초록의 밝은 정도에 따라 진한 호박빛(어두운 곳) → 밝은 금(밝은 곳)
    t = min(1.0, v / 0.75)
    nh = (30 + 12 * t) / 360
    ns = min(1.0, 0.30 + s * 0.85 - 0.12 * t)
    nv = min(1.0, v * 1.28 + 0.03)
    nr, ng, nb = colorsys.hsv_to_rgb(nh, ns, nv)
    return int(nr * 255 + .5), int(ng * 255 + .5), int(nb * 255 + .5)

def recolor(src, dst):
    im = Image.open(ROOT + src)
    mode = im.mode
    im = im.convert('RGBA'); px = im.load()
    cache = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0: continue
            k = (r, g, b)
            if k not in cache: cache[k] = gold(r, g, b)
            c = cache[k]
            if c: px[x, y] = c + (a,)
    if mode == 'RGB': im = im.convert('RGB')
    im.save(ROOT + dst)
    print('wrote', dst)

if __name__ == '__main__':
    recolor('sprites/gambler_hd.png', 'sprites/gambler_master_hd.png')
    recolor('splashes/gambler.png', 'splashes/gambler_master.png')
