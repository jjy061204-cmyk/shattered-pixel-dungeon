# 마법 기사 걷기 v3 (8장, 한 걸음에 4장씩)
# - 몸·얼굴 그림은 원본 그대로. 다리(치마 아래 부츠)만 한 덩어리씩 1~2칸 들고 앞으로 1칸 내딛음
#   (드는 다리는 치맛자락 뒤로 숨고, 디딘 발은 바닥에 그대로 붙어 있음)
# - 윗몸은 디딜 때 1칸 내려앉고(무게) 다리가 지나갈 때 1칸 올라감, 늘 앞으로 1칸 기울어 걸음
# - 옆머리·망토·치맛단은 뒤로 날리며 걸음에 맞춰 나풀거림
# - 디딜 때 발뒤꿈치에 작은 먼지, 뒤로는 에테르 빛가루가 흩날리며 사라짐
import math, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/home/claude/work/mk')
import anim2 as A
from anim2 import F, full, put, star, XX, YY, A0, ENERGY
from anim3 import lean

LEG = A0 & ~ENERGY & (YY >= 58)
LEG_L = LEG & (XX <= 31)
LEG_R = LEG & (XX >= 32)
JOIN = ndi.binary_dilation(A0 & (YY >= 55) & (YY <= 59) & (XX >= 20) & (XX <= 42), np.ones((3, 3)))


def move(img, mask, dx, dy):
    out = np.zeros_like(img)
    ys, xs = np.where(mask & (img[..., 3] > 0))
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
    out[ny[ok], nx[ok]] = img[ys[ok], xs[ok]]
    return out


def over(dst, src):
    m = src[..., 3] > 0
    dst[m] = src[m]
    return dst


def dust(img, x, y, k):
    """발뒤꿈치 먼지: k=0 피어오름, 1 퍼지며 옅어짐"""
    cols = [(196, 186, 176), (160, 150, 142)]
    if k == 0:
        pts = [(x, y, 0), (x - 1, y, 1), (x - 2, y, 0), (x - 2, y - 1, 0), (x - 3, y - 1, 1), (x + 1, y, 1), (x + 2, y, 0), (x - 1, y - 1, 1)]
        a = 200
    else:
        pts = [(x - 3, y - 1, 1), (x - 4, y - 1, 0), (x - 4, y - 2, 1), (x - 5, y - 2, 0), (x - 2, y - 2, 0),
               (x + 2, y - 1, 1), (x + 3, y - 1, 0), (x + 3, y - 2, 1)]
        a = 130
    for (px, py, c) in pts:
        if 0 <= px < F and 0 <= py < F and img[py, px, 3] == 0:
            img[py, px] = cols[c] + (a,)


# 뒤로 흩날리는 에테르 빛가루: (처음 x, y, 나타나는 장, 색)
MOTES = [(15, 40, 0, 0), (13, 47, 2, 3), (16, 33, 4, 2), (12, 44, 6, 4), (14, 51, 1, 1), (15, 37, 5, 0)]


def motes(img, t):
    for (x0, y0, born, c) in MOTES:
        age = (t - born) % 8
        if age > 3:
            continue
        x = x0 - age * 3.0
        y = y0 + math.sin(age * 1.3 + born) * 1.0 - age * 0.6
        a = int(230 * (1 - age / 4.0))
        col = A.ETH[c % len(A.ETH)]
        put(img, x, y, col, a)
        if age <= 1:
            put(img, x + 1, y, col, int(a * 0.7)); put(img, x, y - 1, (255, 255, 255), int(a * 0.8))


# 걸음 표 (게임에서는 그림이 0.32배로 작아지므로 움직임을 크게):
# (왼다리 dx,dy), (오른다리 dx,dy), 윗몸 눌림(아래로), 그림 전체 들림(위로 -), 기울기, 흔들림(옆머리L·R·망토·치맛단), 먼지
STEPS = [
    ((-2, 0), (2, 0), 2, 0, 2, (-2, -2, -2, 1), ('R', 0)),     # 0 오른발 디딤: 무게가 실려 윗몸이 2칸 눌림
    ((-1, -2), (1, 0), 1, -1, 2, (-2, -1, -2, 0), ('R', 1)),   # 1 왼발이 떨어지며 몸이 튀어 오르기 시작
    ((1, -4), (0, 0), 0, -3, 3, (-1, -2, -1, -2), None),       # 2 왼발이 높이 지나감, 몸이 가장 높이 뜸
    ((2, -2), (-1, 0), 0, -2, 3, (-2, -2, -2, -2), None),      # 3 왼발을 앞으로 뻗으며 내려옴
    ((2, 0), (-2, 0), 2, 0, 2, (-2, -2, -2, -1), ('L', 0)),    # 4 왼발 디딤
    ((1, 0), (-1, -2), 1, -1, 2, (-2, -1, -2, 0), ('L', 1)),   # 5 오른발이 떨어짐
    ((0, 0), (1, -4), 0, -3, 3, (-1, -2, -1, 2), None),        # 6 오른발이 높이 지나감
    ((-1, 0), (2, -2), 0, -2, 3, (-2, -2, -2, 2), None),       # 7 오른발을 앞으로 뻗음
]


def walk():
    out = []
    for t, (ll, rr, squash, hop, tilt, sw, du) in enumerate(STEPS):
        img = full(t, 8, sw, None, 0.15)
        legs_l = move(img, LEG_L, *ll)
        legs_r = move(img, LEG_R, *rr)
        upper = img.copy()
        upper[LEG] = 0
        upper = move(upper, upper[..., 3] > 0, 0, squash)
        fr = np.zeros_like(img)
        over(fr, legs_l)          # 뒷다리(왼쪽)가 가장 아래
        over(fr, legs_r)
        over(fr, upper)           # 치맛자락이 다리 위를 덮음
        if du:
            side, k = du
            if side == 'R':
                dust(fr, 34 + rr[0], 62, k)
            else:
                dust(fr, 24 + ll[0], 62, k)
        motes(fr, t)
        fr = lean(fr, tilt)
        if hop:
            fr = A.shift(fr, 0, hop)
        out.append(fr)
    return out


if __name__ == '__main__':
    fr = walk()
    S = 5
    pv = Image.new('RGBA', (8 * 64 * S, 64 * S), (54, 50, 48, 255))
    for i, f in enumerate(fr):
        pv.alpha_composite(Image.fromarray(f).resize((64 * S, 64 * S), Image.NEAREST), (i * 64 * S, 0))
    pv.save('walk3_frames.png')
    g = []
    for k in range(16):
        f = fr[k % 8]
        b = Image.new('RGBA', (320, 320), (54, 50, 48, 255)); b.alpha_composite(Image.fromarray(f).resize((320, 320), Image.NEAREST)); g.append(b.convert('RGB'))
    g[0].save('walk3_big.gif', save_all=True, append_images=g[1:], duration=85, loop=0)
