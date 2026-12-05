# 도박사 인게임 도트 2판 밑그림: warp2.build_mode(칸마다 많은 대표색) → 손질 (눈·볼·카드 쥔 손·잡티)
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import warp2 as w
from warp import EYES, GOLD_D, GOLD, GOLD_L, FACE, FACE_L, SUIT, despeckle, ring

GLOVE = [(18, 14, 22), (34, 28, 40)]
# 늘어뜨린 손 아래로 부채꼴로 쥔 카드 세 장 (아래쪽으로 벌어짐)
import math
def _card_poly(px, py, ang, w=4.2, h=6.4, off=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(-w / 2, off), (w / 2, off), (w / 2, off + h), (-w / 2, off + h)]
    return [(px + x * ca - y * sa, py + x * sa + y * ca) for (x, y) in pts]
PIV = (42.0, 41.5)
CARDS2 = [[(39, 43), (42, 43), (41, 49), (38, 49)], [(43, 43), (46, 43), (47, 49), (44, 49)], [(41, 44), (44, 44), (44, 50), (41, 50)]]
HANDBOX2 = (37, 39, 48, 52)

def retouch2(o, parts):
    o = o.copy()
    reg = np.zeros((64, 64), bool); reg[28:, :] = True
    o = despeckle(o, reg, rounds=2)
    # 손 상자 안의 옮겨 온 손·카드는 지우고 새로 찍음 (소매 끝 아래)
    x0, y0, x1, y1 = HANDBOX2
    hm = (parts == 'hand')
    o[hm] = 0
    # 몸 안쪽에 뚫린 빈칸은 가까운 색으로 메움
    a = o[..., 3] > 0
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        o[holes] = o[iy[holes], ix[holes]]
    drawn = np.zeros((64, 64), bool)
    for (x, y, c) in EYES:
        o[y, x, :3] = c; o[y, x, 3] = 255
    for ci, poly in enumerate(CARDS2):
        mm = Image.new('L', (64, 64), 0); ImageDraw.Draw(mm).polygon(poly, fill=1, outline=1); mm = np.array(mm) > 0
        ed = mm & ~ndi.binary_erosion(mm, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        ys, xs = np.where(mm)
        for y, x in zip(ys, xs):
            if ed[y, x]: c = GOLD_L if (y == ys.max() or x == xs.min()) else (GOLD if ci == 2 else GOLD_D)
            else: c = FACE_L if ci == 2 else FACE
            o[y, x, :3] = c; o[y, x, 3] = 255; drawn[y, x] = True
        iy, ix = np.where(mm & ~ed)
        cy, cx = int(round(iy.mean())), int(round(ix.mean()))
        for (dx, dy) in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)) if ci == 2 else ((0, 0), (0, 1)):
            o[cy + dy, cx + dx, :3] = SUIT
    # 장갑 (소매 끝에서 카드 위쪽을 감싸 쥠)
    for (x, y, k) in ((40, 41, 0), (41, 41, 1), (42, 41, 1), (43, 41, 0), (40, 42, 0), (41, 42, 1), (42, 42, 1), (43, 42, 1), (44, 42, 0),
                      (41, 43, 0), (42, 43, 1), (43, 43, 0), (39, 43, 0), (45, 43, 0)):
        o[y, x, :3] = GLOVE[k]; o[y, x, 3] = 255; drawn[y, x] = True
    np_parts = parts.copy()
    np_parts[(o[..., 3] > 0) & (np_parts == '')] = 'body'
    np_parts[np_parts == 'hand'] = 'body'
    np_parts[drawn] = 'hand'
    np_parts[o[..., 3] == 0] = ''
    return o, np_parts

if __name__ == '__main__':
    o, p = w.build_mode(40, 0.3)
    e, p2 = retouch2(o, p)
    np.save('base64b.npy', e); np.save('parts64b.npy', p2.astype(str))
    bg = Image.new('RGBA', (64, 64), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(e)))
    bg.resize((512, 512), Image.NEAREST).save('/tmp/base2_x8.png')
    print('ok')
