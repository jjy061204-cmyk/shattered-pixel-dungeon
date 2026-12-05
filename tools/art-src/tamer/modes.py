# 칸 평균 대신 '가장 많은 색'을 골라 줄임 (도트 그림의 또렷한 색을 살림)
import numpy as np, cv2
from chibi import SRC, A, H0, W0
op = A > 0.5
px = SRC[..., :3][op].astype(np.float32)
def make_palette(k=40, seed=1):
    cv2.setRNGSeed(seed)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    sub = px[::7]
    _, lb, cen = cv2.kmeans(sub, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    return cen
def index_image(pal):
    idx = np.full((H0, W0), -1, np.int32)
    flat = SRC[..., :3][op].astype(np.float32)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(-1)
    idx[op] = d.argmin(1)
    return idx
def sample_mode(idx, pal, mask, xmap, ymap, W=64, H=64, dark_bias=0.0):
    K = len(pal)
    lum = pal.mean(1)
    out = np.zeros((H, W, 4))
    for oy in range(H):
        yr = ymap(oy)
        if yr is None: continue
        y0 = int(np.clip(round(yr[0]), 0, H0)); y1 = int(np.clip(round(yr[1]), 0, H0))
        if y1 <= y0: y1 = min(H0, y0 + 1)
        for ox in range(W):
            xr = xmap(ox)
            if xr is None: continue
            x0 = int(np.clip(round(xr[0]), 0, W0)); x1 = int(np.clip(round(xr[1]), 0, W0))
            if x1 <= x0: x1 = min(W0, x0 + 1)
            m = mask[y0:y1, x0:x1]; ii = idx[y0:y1, x0:x1]
            tot = m.size
            sel = ii[m & (ii >= 0)]
            if sel.size == 0: continue
            cov = sel.size / tot
            cnt = np.bincount(sel, minlength=K).astype(float)
            if dark_bias: cnt *= 1 + dark_bias * (lum < 60)
            out[oy, ox, :3] = pal[cnt.argmax()]; out[oy, ox, 3] = cov
    return out
