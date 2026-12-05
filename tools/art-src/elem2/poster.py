# 재질별로 나눠 명암 단계를 정리: 머리카락·초록 드레스·흰 프릴·피부·짙은 선
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
F = 64
cont = np.load('cont.npy'); m = np.load('mask.npy'); fd = np.load('fd.npy'); cd = np.load('cd.npy')
ox, oy, k, X0, Y0 = np.load('geom.npy'); ox, oy = int(ox), int(oy)
H, W = m.shape
hsv = cv2.cvtColor(np.clip(cont, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
lum = cont[..., 0]*0.3 + cont[..., 1]*0.59 + cont[..., 2]*0.11
HAIR, GREEN, WHITE, SKIN, DARK = 1, 2, 3, 4, 5
lab = np.zeros((H, W), np.int32)
yy, xx = np.mgrid[0:H, 0:W]
X = xx + ox; Y = yy + oy
r, g, b = cont[..., 0], cont[..., 1], cont[..., 2]
def poly(pts):
    mm = np.zeros((F, F), np.uint8); cv2.fillPoly(mm, [np.array(pts, np.int32)], 1)
    return mm.astype(bool)[oy:oy+H, ox:ox+W]
DRILL = poly([(12, 9), (20, 7), (25, 12), (25, 20), (23, 30), (23, 40), (19, 45), (12, 43), (8, 34), (7, 24), (8, 15)]) | \
        poly([(39, 5), (46, 7), (51, 13), (54, 22), (56, 30), (55, 38), (50, 43), (44, 41), (44, 30), (42, 22), (40, 14)])
HEAD = (Y < 24) & (X >= 22) & (X <= 44)
HAIRZONE = DRILL | HEAD
# 머리 쪽: 주황빛(r-g 큼)은 머리카락, 그보다 덜 붉은 올리브빛은 리본
lab[m & HAIRZONE] = HAIR
lab[m & HAIRZONE & (r - g < 24) & (g - b > 8) & (v < 225)] = GREEN
lab[m & HAIRZONE & (s < 40) & (v > 200)] = WHITE
# 몸 쪽: 초록 드레스 / 흰 프릴 / (아주 붉은 것만) 머리카락
body = m & ~HAIRZONE
lab[body] = WHITE
lab[body & (h >= 16) & (h <= 45) & (s >= 34)] = GREEN
lab[body & (h >= 16) & (h <= 45) & (v < 120)] = GREEN
lab[body & (r - g > 50) & (s > 90)] = HAIR
# 다리·피부: 분홍빛 흰색
lab[body & (Y >= 47) & (Y <= 56) & (X >= 31) & (X <= 38) & ((h < 12) | (h > 165)) & (s > 25) & (v > 170)] = SKIN
lab[m & (fd > np.where(HAIRZONE, 0.30, 0.36))] = DARK
# 다수결로 매끈하게 (짙은 선은 유지)
def mode3(L):
    out = L.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if L[y, x] in (0, DARK): continue
            nb = L[y-1:y+2, x-1:x+2].ravel()
            nb = nb[(nb != 0) & (nb != DARK)]
            vals, cnt = np.unique(nb, return_counts=True)
            best = vals[cnt.argmax()]
            if best != L[y, x] and cnt.max() >= 5: out[y, x] = best
    return out
lab = mode3(lab)
np.save('lab.npy', lab)

RAMP = {
    HAIR:  [(150, 74, 60), (204, 122, 88), (236, 168, 116), (250, 206, 148), (255, 238, 196)],
    GREEN: [(68, 74, 48), (104, 112, 70), (142, 150, 98), (184, 190, 138)],
    WHITE: [(196, 160, 166), (232, 206, 208), (252, 242, 238)],
    SKIN:  [(226, 176, 172), (246, 210, 204), (252, 232, 226)],
}
out = np.zeros((H, W, 4), np.uint8)
for L, ramp in RAMP.items():
    sel = lab == L
    if not sel.any(): continue
    # 원본 밝기와 가장 가까운 단계 (머리카락은 단계를 고르게 쓰도록 순위로)
    rl = np.array([c[0]*0.3 + c[1]*0.59 + c[2]*0.11 for c in ramp])
    if L == HAIR:
        vals = lum[sel]
        lo, hi = np.percentile(vals, 4), np.percentile(vals, 97)
        t = np.clip((lum - lo) / max(1, hi - lo), 0, 0.999)
        idx = (t * len(ramp)).astype(int)
    else:
        idx = np.abs(lum[..., None] - rl[None, None, :]).argmin(-1)
    if L in (GREEN, WHITE):
        # 같은 재질 안에서 명암 단계를 다수결로 한 번 더 고름 (자글자글한 점 줄이기)
        I = np.where(sel, idx, -1)
        I2 = I.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if I[y, x] < 0: continue
                nb = I[y-1:y+2, x-1:x+2].ravel(); nb = nb[nb >= 0]
                vals, cnt = np.unique(nb, return_counts=True)
                if cnt.max() >= 5: I2[y, x] = vals[cnt.argmax()]
        idx = np.where(sel, I2, idx)
    for i, c in enumerate(ramp):
        q = sel & (idx == i)
        out[q, :3] = c
    out[sel, 3] = 255
sel = lab == DARK
dc = np.clip(cd * 0.8, 0, 255)
# 짙은 선은 두 색으로: 아주 어두운 선 / 갈색 선
dl = dc[..., 0]*0.3 + dc[..., 1]*0.59 + dc[..., 2]*0.11
out[sel & (dl < 45), :3] = (40, 18, 28)
out[sel & (dl >= 45), :3] = (88, 48, 46)
out[sel, 3] = 255
fr = np.zeros((F, F, 4), np.uint8); fr[oy:oy+H, ox:ox+W] = out
Image.fromarray(fr).save('poster64.png')
