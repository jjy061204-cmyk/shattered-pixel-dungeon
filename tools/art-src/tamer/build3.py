import numpy as np, sys, cv2
from PIL import Image
from scipy import ndimage as ndi
import chibi
from chibi import lin, H0, W0
SRC0 = chibi.SRC.copy()
YY, XX = np.mgrid[0:H0, 0:W0]
R, G, B = SRC0[..., 0], SRC0[..., 1], SRC0[..., 2]
orange = (R > 170) & (G > 70) & (G < 170) & (B < 120) & (R - B > 90)
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
sH, sB, sC, sp, sr, K, tag = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
# 원본을 먼저 덩어리 색으로 정리 (잔무늬 제거, 큰 색면 유지)
rgb8 = SRC0[..., :3].astype(np.uint8)
if sp > 0:
    sm = cv2.pyrMeanShiftFiltering(np.ascontiguousarray(rgb8[..., ::-1]), sp, sr)[..., ::-1].astype(np.float64)
else:
    sm = rgb8.astype(np.float64)
chibi.PM = sm * chibi.A[..., None]
CX = 590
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
layers = [chibi.sample(BODY, body_x, body_y), chibi.sample(HEAD, head_x, head_y), chibi.sample(HAND, hand_x, hand_y)]
out = np.zeros((64, 64, 4))
for L in layers:
    a = (L[..., 3] > 0.45)
    out[a, :3] = L[a, :3]; out[a, 3] = 1
m = out[..., 3] > 0
px = out[m][:, :3].astype(np.float32)
cv2.setRNGSeed(3)
_, lb, cen = cv2.kmeans(px, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 80, 0.1), 6, cv2.KMEANS_PP_CENTERS)
q = np.zeros((64, 64, 3)); q[m] = cen[lb.ravel()]
img = np.zeros((64, 64, 4), np.uint8); img[..., :3] = q.clip(0, 255); img[..., 3] = m * 255
Image.fromarray(img).save(f'raw_{tag}.png')
np.save(f'raw_{tag}.npy', out)
print(tag, 'done')
