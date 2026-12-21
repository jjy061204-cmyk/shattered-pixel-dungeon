# 어나더 테이머 '소환사' 아이템 그림 (items.png 53줄): 소환 주문서 · 계약 반지
#  원작 주문서(양피지)·자수정 반지 그림을 바탕으로 — 주문서는 룬 대신 보랏빛 소환진, 반지는 은빛 띠에 보랏빛 계약석과 금빛 맹세 무늬
import os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
P = os.path.join(ROOT, 'items.png')
ROW = 52        # 0부터 센 줄 (ItemSpriteSheet xy(1,53))

def main():
    im = Image.open(P).convert('RGBA')
    W, H = im.size
    need = (ROW + 1) * 16
    if H < need:
        big = Image.new('RGBA', (W, need), (0, 0, 0, 0)); big.paste(im, (0, 0)); im = big
    a = np.array(im)
    # ── 소환 주문서: 원작 주문서(카우난)의 양피지에서 룬을 지우고 소환진
    sc = a[19*16:20*16, 0:16].copy()
    paper = (229, 216, 186)
    # 룬(짙은 칸)을 양피지로 메움: 테두리 안쪽의 짙은 칸
    for y in range(16):
        for x in range(16):
            r, g, b, al = sc[y, x]
            if al > 0 and 3 <= x <= 12 and 4 <= y <= 11 and (int(r) + int(g) + int(b)) < 360:
                sc[y, x] = paper + (255,)
    V, VL, T = (122, 60, 168), (186, 128, 236), (88, 220, 210)
    circle = [(6,5),(7,5),(8,5),(9,5),(5,6),(10,6),(5,7),(10,7),(5,8),(10,8),(5,9),(10,9),(6,10),(7,10),(8,10),(9,10)]
    for (x, y) in circle: sc[y, x] = V + (255,)
    for (x, y) in ((6,5),(5,6)): sc[y, x] = VL + (255,)
    for (x, y) in ((7,7),(8,8),(8,7),(7,8)): sc[y, x] = (VL if (x + y) % 2 else V) + (255,)
    for (x, y) in ((7,4),(11,7),(7,11),(4,8)): 
        if sc[y, x, 3] > 0: sc[y, x] = T + (255,)
    a[ROW*16:ROW*16+16, 0:16] = sc
    # ── 계약 반지: 원작 자수정 반지를 은빛 띠로, 보석은 짙은 보랏빛 계약석
    rg = a[14*16:15*16, 8*16:9*16].copy()
    for y in range(16):
        for x in range(16):
            r, g, b, al = rg[y, x]
            if al == 0: continue
            r, g, b = int(r), int(g), int(b)
            if r > g + 40 and r > b + 60:               # 금빛 띠 → 은빛
                l = (r + g + b) / 3
                v = int(min(255, 60 + l * 0.95))
                rg[y, x] = (v - 8, v - 4, v + 10, al)
            elif b > r and b > g:                        # 자수정 → 짙은 보라 계약석
                l = (r + g + b) / 3
                rg[y, x] = (int(70 + l * 0.5), int(20 + l * 0.2), int(110 + l * 0.6), al)
    # 띠 아래쪽 맹세 무늬(금 점 둘)
    ys, xs = np.where(rg[..., 3] > 0)
    yb = ys.max()
    for x in range(16):
        if rg[yb - 1, x, 3] > 0 and x in (xs.min() + 2, xs.max() - 2):
            rg[yb - 1, x] = (240, 200, 90, 255)
    a[ROW*16:ROW*16+16, 16:32] = rg
    Image.fromarray(a).save(P)
    print('saved', P, a.shape)

if __name__ == '__main__':
    main()
