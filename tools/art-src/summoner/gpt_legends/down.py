# GPT 그림(마젠타 바탕) → 칸 단위 도트로 줄이기 (칸 가운데에서 가장 흔한 색)
import numpy as np
from PIL import Image
from collections import Counter

def is_bg(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 170) & (g < 110) & (b > 170) & (np.abs(r - b) < 70)

def down(path, cell, ox, oy, W, H):
    """(ox,oy) = 출력 (0,0) 칸의 원본 왼쪽 위, cell = 원본 한 칸 크기"""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    bg = is_bg(a)
    out = np.zeros((H, W, 4), np.uint8)
    for j in range(H):
        for i in range(W):
            x0, y0 = ox + i * cell, oy + j * cell
            xa, xb = int(round(x0 + cell * 0.2)), int(round(x0 + cell * 0.8))
            ya, yb = int(round(y0 + cell * 0.2)), int(round(y0 + cell * 0.8))
            if xa < 0 or ya < 0 or xb > a.shape[1] or yb > a.shape[0]: continue
            blk = a[ya:yb, xa:xb].reshape(-1, 3); m = ~bg[ya:yb, xa:xb].reshape(-1)
            if m.mean() < 0.5: continue
            blk = blk[m]
            q = blk // 12
            c = Counter(map(tuple, q)).most_common(1)[0][0]
            out[j, i, :3] = blk[np.all(q == c, axis=1)].mean(0)
            out[j, i, 3] = 255
    return out
