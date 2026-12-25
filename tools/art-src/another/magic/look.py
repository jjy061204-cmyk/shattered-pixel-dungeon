# 확인 그림: python3 look.py 출력.png 이름…  (던전 바닥 위에 게임처럼 겹쳐 그림)
import sys, numpy as np, cv2
def bg(h, w):
    y, x = np.mgrid[0:h, 0:w]; o = np.zeros((h, w, 3), np.uint8); o[:] = (58, 56, 60); o[((x // 16 + y // 16) % 2) == 0] = (64, 62, 66); o[(x % 16 == 0) | (y % 16 == 0)] = (50, 48, 52); return o
def comp(b, f, light=1.):
    a = f[..., 3:].astype(float) / 255; o = b * (1 - a) + f[..., :3] * a
    if light: o = o + f[..., :3] * a * light
    return np.clip(o, 0, 255).astype(np.uint8)
LIGHT = 1.
def sheet(items, path, z=4, maxw=1900):
    """items: [(이름, [장…], 빛)]"""
    rows = []
    for n, fr, li in items:
        h, w = fr[0].shape[:2]; k = max(1, min(len(fr), maxw // (w * z + 4))); step = max(1, -(-len(fr) // k)); sel = fr[::step]; row = np.zeros((h * z + 4, maxw, 3), np.uint8)
        for i, f in enumerate(sel):
            im = cv2.resize(comp(bg(h, w), f, li), None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST); row[:h * z, i * (w * z + 4):i * (w * z + 4) + w * z] = im
        rows.append(row)
    cv2.imwrite(path, np.vstack(rows)[..., ::-1])
