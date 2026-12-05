import numpy as np, sys
from PIL import Image
from chibi import *
from modes import *
YY, XX = np.mgrid[0:H0, 0:W0]
R, G, B = SRC[..., 0], SRC[..., 1], SRC[..., 2]
orange = (R > 170) & (G > 70) & (G < 170) & (B < 120) & (R - B > 90)
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
CX = 590
sH = float(sys.argv[1]); sB = float(sys.argv[2]); sC = float(sys.argv[3]); tag = sys.argv[4]
HEAD = (((YY < 392) & ~HAND) | (orange & (YY < 440) & ((XX < 470) | (XX > 690)) & ~HAND))
BODY = ~HEAD & ~HAND
HEAD_TOP = 110
def head_x(ox): return (CX + (ox - 32) / sH, CX + (ox + 1 - 32) / sH)
def head_y(oy): return (HEAD_TOP + (oy - 7) / sH, HEAD_TOP + (oy + 1 - 7) / sH)
chin_out = 7 + (392 - HEAD_TOP) * sH
rest = 64 - chin_out
f = lin([(chin_out - 1.0, 370), (chin_out + 0.07*rest, 440), (chin_out + 0.33*rest, 620), (chin_out + 0.54*rest, 800), (chin_out + 0.69*rest, 1000), (64, 1322)])
def body_x(ox): return (CX + (ox - 32) / sB, CX + (ox + 1 - 32) / sB)
def body_y(oy):
    if oy + 1 < chin_out - 1: return None
    return (f(oy), f(oy + 1))
HX, HY = 772, 402; hox, hoy = 32 + (HX - CX) * sB + 1.5, chin_out + 0.3
def hand_x(ox): return (HX + (ox - hox) / sC, HX + (ox + 1 - hox) / sC)
def hand_y(oy): return (HY + (oy - hoy) / sC, HY + (oy + 1 - hoy) / sC)
pal = make_palette(48); idx = index_image(pal)
np.save('pal.npy', pal); np.save('idx.npy', idx)
layers = [sample_mode(idx, pal, BODY, body_x, body_y), sample_mode(idx, pal, HEAD, head_x, head_y), sample_mode(idx, pal, HAND, hand_x, hand_y)]
out = np.zeros((64, 64, 4))
for L in layers:
    a = (L[..., 3] > 0.42)
    out[a, :3] = L[a, :3]; out[a, 3] = 1
img = np.zeros((64, 64, 4), np.uint8); img[..., :3] = out[..., :3].clip(0, 255); img[..., 3] = (out[..., 3] > 0) * 255
Image.fromarray(img).save(f'raw_{tag}.png')
ys, xs = np.where(img[..., 3] > 0); print(tag, 'bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'w', xs.max() - xs.min() + 1, 'h', ys.max() - ys.min() + 1, 'chin', round(chin_out, 1))
