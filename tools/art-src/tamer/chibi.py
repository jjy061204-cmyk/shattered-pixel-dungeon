# 테이머 GPT 그림 → 64x64 꼬마 비율 도트 (뱀파이어 기준: 키 57칸, 머리 끝 y=7, 발 y=63, 폭 52칸 이하)
# 원본 그림의 칸을 부위별로 줄여 다시 맞춤: 머리(모자·머리카락·얼굴)는 크게, 몸은 작게, 다리는 짧게
import numpy as np, cv2, sys
from PIL import Image
SRC = np.array(Image.open('/mnt/user-data/uploads/c9d51cf9-image.png').convert('RGBA')).astype(np.float64)
A = (SRC[..., 3] / 253.0).clip(0, 1)
PM = SRC[..., :3] * A[..., None]
H0, W0 = A.shape
def sat(x):
    s = np.zeros((x.shape[0] + 1, x.shape[1] + 1) + x.shape[2:]); s[1:, 1:] = x.cumsum(0).cumsum(1); return s
S_PM = sat(PM); S_A = sat(A)
def box(s, x0, y0, x1, y1):
    x0 = int(np.clip(round(x0), 0, W0)); x1 = int(np.clip(round(x1), 0, W0)); y0 = int(np.clip(round(y0), 0, H0)); y1 = int(np.clip(round(y1), 0, H0))
    if x1 <= x0 or y1 <= y0: return None, 0
    return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0], (x1 - x0) * (y1 - y0)

def sample(mask, xmap, ymap, W=64, H=64):
    """xmap(ox)->(sx0,sx1), ymap(oy)->(sy0,sy1) 출력 칸이 덮는 원본 범위. mask: 원본에서 쓸 부위"""
    Mk = mask.astype(np.float64)
    S_M = sat(Mk * A); S_MP = sat(PM * Mk[..., None])
    out = np.zeros((H, W, 4))
    for oy in range(H):
        yr = ymap(oy)
        if yr is None: continue
        for ox in range(W):
            xr = xmap(ox)
            if xr is None: continue
            c, n = box(S_MP, xr[0], yr[0], xr[1], yr[1])
            if c is None: continue
            a, _ = box(S_M, xr[0], yr[0], xr[1], yr[1])
            cov = a / n
            if cov <= 0: continue
            out[oy, ox, :3] = c / a; out[oy, ox, 3] = cov
    return out

def lin(points):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    return lambda v: float(np.interp(v, xs, ys))
