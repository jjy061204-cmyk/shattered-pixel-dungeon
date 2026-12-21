# 어나더 소환사: 테이머 그림의 주황 톤(주황 머리·베이지 코트·갈색 가죽)을 남색·짙은 푸른색으로 다시 칠함 (12-21)
#  - sprites/tamer_hd.png          → sprites/tamer_summoner_hd.png (게임 안 도트)
#  - splash3/tamer_cut.png         → splash3/summoner_cut.png → splashes/tamer_summoner.png (영웅 선택 그림, 야영지 배경에 합성)
# 살빛(옅고 붉은 살구)·금 장식·눈·붉은 넥타이·흰색·검정은 그대로.
#  머리(진한 주황) → 짙은 푸른색, 코트·가죽(베이지·갈색) → 남색. 밝기 차례는 그대로 두고 조금 어둡게.
import colorsys, os, sys
from PIL import Image

ROOT = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
HERE = os.path.dirname(os.path.abspath(__file__))

def conv(r, g, b, skin_ok=True, red_is_tie=True, skin_s=0.36, legs=False):
    """skin_ok: 이 자리의 살빛 그늘을 살로 볼지, red_is_tie: 붉은 칸을 넥타이·홍조로 볼지 (아니면 머리 그늘)"""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    d = h * 360
    if s < 0.13 or v < 0.06: return None                            # 흰 살·셔츠·검정
    if not (d <= 56 or d >= 340): return None                       # 주황 계열만
    if legs and not (6 <= d <= 24 and s >= 0.5 and v >= 0.55) and (d >= 330 or d <= 20): return None   # 다리의 살 그늘·주름
    if skin_ok and 4 <= d <= 20 and s <= skin_s and v >= 0.55: return None   # 살 그늘
    red = (d >= 345 or d <= 5) and s >= 0.5 and v >= 0.30
    if red and red_is_tie: return None                              # 붉은 넥타이·볼 홍조
    if 36 <= d <= 56 and s >= 0.5 and v >= 0.5: return None         # 금 장식·호박빛 눈
    if red or (6 <= d <= 24 and s >= 0.48 and v >= 0.35):
        # 머리: 짙은 푸른색 (붉은 머리 그늘은 더 깊은 바다색)
        nh = (212 - 8 * (1 - v) + (6 if red else 0)) / 360
        ns = min(1.0, 0.62 + 0.25 * s)
        nv = 0.22 + 0.62 * v
    else:
        # 코트·모자·가죽·가방·외곽선: 남색
        nh = (228 + 6 * (1 - v)) / 360
        ns = min(0.9, 0.42 + 0.45 * s)
        nv = 0.11 + 0.50 * v
    nr, ng, nb = colorsys.hsv_to_rgb(nh, ns, nv)
    return int(nr * 255 + .5), int(ng * 255 + .5), int(nb * 255 + .5)

def recolor_img(im, ctx):
    """ctx(x, y) -> (skin_ok, red_is_tie)"""
    im = im.convert('RGBA'); px = im.load(); cache = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0: continue
            k = (r, g, b) + ctx(x, y)
            if k not in cache: cache[k] = conv(r, g, b, *ctx(x, y))
            c = cache[k]
            if c: px[x, y] = c + (a,)
    return im

# 게임 안 도트(64칸): 머리 둘레(위쪽 31줄)의 붉은 칸은 머리 그늘, 그 아래는 넥타이
def sprite_ctx(x, y):
    return (True, y % 64 >= 31, 0.36)

# 시작 그림: 살은 얼굴·목과 다리에만 있음 (그 밖의 살구빛은 코트)
SKIN_BOXES = [(372, 78, 432, 142), (386, 236, 446, 352)]
TIE_BOX = (400, 128, 430, 180)
def splash_ctx(x, y):
    skin = any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in SKIN_BOXES)
    tie = TIE_BOX[0] <= x <= TIE_BOX[2] and TIE_BOX[1] <= y <= TIE_BOX[3]
    legs = SKIN_BOXES[1][0] <= x <= SKIN_BOXES[1][2] and SKIN_BOXES[1][1] <= y <= SKIN_BOXES[1][3]
    return (skin, tie, 0.5, legs)

def main():
    recolor_img(Image.open(ROOT + 'sprites/tamer_hd.png'), sprite_ctx).save(ROOT + 'sprites/tamer_summoner_hd.png')
    cut = recolor_img(Image.open(os.path.join(HERE, '..', 'splash3', 'tamer_cut.png')), splash_ctx)
    cut.save(os.path.join(HERE, '..', 'splash3', 'summoner_cut.png'))
    print('ok')

if __name__ == '__main__':
    main()
