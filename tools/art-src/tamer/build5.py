# 원본 색을 몇 개의 대표색으로 묶고, 외곽선(가장 어두운 색)은 빼고 칸마다 가장 많은 대표색을 고름
import numpy as np, sys, cv2
from PIL import Image
from scipy import ndimage as ndi
import chibi
from chibi import lin, H0, W0
from post import ring, big
SRC0 = chibi.SRC
YY, XX = np.mgrid[0:H0, 0:W0]
Rr, Gg, Bb = SRC0[..., 0], SRC0[..., 1], SRC0[..., 2]
orange = (Rr > 170) & (Gg > 70) & (Gg < 170) & (Bb < 120) & (Rr - Bb > 90)
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
sH, sB, sC, K, med, tag = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
op = chibi.A > 0.5
rgb8 = np.ascontiguousarray(SRC0[..., :3].astype(np.uint8))
if med > 1:
    _, (iy, ix) = ndi.distance_transform_edt(~op, return_indices=True)
    rgb8 = cv2.medianBlur(np.ascontiguousarray(rgb8[iy, ix]), med)
lab = cv2.cvtColor(rgb8, cv2.COLOR_RGB2LAB).astype(np.float32)
cv2.setRNGSeed(5)
_, _, cen = cv2.kmeans(lab[op][::4].copy(), K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.05), 4, cv2.KMEANS_PP_CENTERS)
d = ((lab[op][:, None, :] - cen[None]) ** 2).sum(-1); lb = d.argmin(1)
IDX = np.full((H0, W0), -1, np.int32); IDX[op] = lb
PAL = np.array([rgb8[op][lb == k].mean(0) for k in range(K)])
LUM = cen[:, 0] * 100 / 255
LINE = np.argsort(LUM)[:1]          # 가장 어두운 대표색 = 외곽선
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
def mode(mask, xm, ym):
    lab_out = np.full((64, 64), -1, np.int32)
    for oy in range(64):
        yr = ym(oy)
        if yr is None: continue
        y0 = int(np.clip(round(yr[0]), 0, H0)); y1 = max(y0 + 1, int(np.clip(round(yr[1]), 0, H0)))
        for ox in range(64):
            xr = xm(ox)
            x0 = int(np.clip(round(xr[0]), 0, W0)); x1 = max(x0 + 1, int(np.clip(round(xr[1]), 0, W0)))
            m = mask[y0:y1, x0:x1] & op[y0:y1, x0:x1]
            if m.sum() < 0.45 * m.size: continue
            ii = IDX[y0:y1, x0:x1][m]
            cnt = np.bincount(ii, minlength=K).astype(float)
            line = cnt[LINE].sum(); cnt[LINE] = 0
            if cnt.sum() < 0.25 * ii.size: lab_out[oy, ox] = LINE[0]; continue
            lab_out[oy, ox] = cnt.argmax()
    return lab_out
Ls = [mode(BODY, body_x, body_y), mode(HEAD, head_x, head_y), mode(HAND, hand_x, hand_y)]
lab_out = np.full((64, 64), -1, np.int32)
for L in Ls: lab_out[L >= 0] = L[L >= 0]
np.save(f'lab_{tag}.npy', lab_out); np.save(f'pal_{tag}.npy', PAL)
img = np.zeros((64, 64, 4), np.uint8)
m = lab_out >= 0
img[m, :3] = PAL[lab_out[m]].clip(0, 255); img[m, 3] = 255
img = ring(img)
Image.fromarray(img).save(f'base_{tag}.png')
