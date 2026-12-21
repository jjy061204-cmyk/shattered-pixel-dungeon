# 줄인 도트를 녹픽던식으로 다듬기: 색 수 줄이기, 외톨이 칸 정리, 바깥 외곽선(맞닿은 색의 짙은 단계)
import numpy as np
from PIL import Image
from collections import Counter

def quant(o, tol=22):
    """비슷한 색끼리(거리 tol 안) 많이 쓰인 색으로 묶음 — 색 수는 줄이되 눈·반짝임 같은 다른 색은 남김"""
    al = o[..., 3] > 0
    cnt = Counter(tuple(int(v) for v in o[y, x, :3]) for y, x in zip(*np.where(al)))
    pal = []
    for c, _ in cnt.most_common():
        if not any(sum(abs(c[i] - p[i]) for i in range(3)) < tol for p in pal): pal.append(c)
    P = np.array(pal, int)
    out = o.copy()
    for y, x in zip(*np.where(al)):
        d = np.abs(P - o[y, x, :3].astype(int)).sum(1)
        out[y, x, :3] = P[d.argmin()]
    return out

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def despeckle(o, passes=2, thr=60):
    """둘레 8칸 어디와도 비슷하지 않은 외톨이 칸을 둘레에서 가장 흔한 색으로 (눈처럼 둘레 2칸 이상 같은 색이 있으면 둠)"""
    H, W = o.shape[:2]
    for _ in range(passes):
        n = o.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if o[y, x, 3] == 0: continue
                c = o[y, x, :3].astype(int)
                nb = [tuple(o[y + dy, x + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)]
                if sum(1 for p in nb if p[3] == 0) >= 3: continue          # 가장자리는 그대로
                ds = [np.abs(np.array(p[:3], int) - c).sum() for p in nb if p[3]]
                if min(ds) > 0 and min(ds) < 110 and sum(1 for d in ds if d < thr) == 0:
                    cnt = Counter(p for p in nb if p[3])
                    n[y, x] = cnt.most_common(1)[0][0]
        o = n
    return o

def outline(o, dark=0.38, th=70):
    """바깥 테두리 칸이 밝으면 그 바깥에 짙은 외곽선 한 칸"""
    H, W = o.shape[:2]; al = o[..., 3] > 0; n = o.copy()
    for y in range(H):
        for x in range(W):
            if al[y, x]: continue
            best = None
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and al[yy, xx]:
                    c = o[yy, xx, :3]
                    if lum(c) > th and (best is None or lum(c) > lum(best)): best = c
            if best is not None:
                import colorsys
                h, sat, v = colorsys.rgb_to_hsv(*(np.array(best, float) / 255))
                r, g, b = colorsys.hsv_to_rgb(h, max(sat, 0.65) if sat > 0.08 else sat, v * dark)
                d = np.array((r, g, b)) * 255   # 같은 빛깔의 짙은 단계 (밝은 노랑·흰색도 잿빛이 아니라 짙은 갈색·남빛으로)
                n[y, x, :3] = d.astype(np.uint8); n[y, x, 3] = 255
    return n

def tidy(o, tol=22):
    o = quant(o, tol)
    o = despeckle(o)
    o = outline(o)
    return o
