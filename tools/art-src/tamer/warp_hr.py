# GPT 그림을 뱀파이어 비율로 휘어 '고해상도'(64칸의 S배)로 먼저 옮김 → 나중에 64칸으로 디테일을 살려 줄임
import numpy as np, sys
from PIL import Image
import chibi
from chibi import lin, H0, W0
SRC0 = chibi.SRC
A = chibi.A
YY, XX = np.mgrid[0:H0, 0:W0]
R, G, B = SRC0[..., 0], SRC0[..., 1], SRC0[..., 2]
orange = ((R > 170) & (G > 60) & (G < 175) & (B < 130) & (R - B > 85))
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
CX = 588
def build(S=4, hs=0.058, fs=0.094, hx=0.083, bx_top=0.056, bx_bot=0.052, chin=29.0, top=8.0, cap=(43.0, 26.0), sc=0.07):
    HEAD = (((YY < 392) & ~HAND) | (orange & (YY < 440) & ((XX < 470) | (XX > 690)) & ~HAND))
    BODY = ~HEAD & ~HAND
    hy = lin([(top - 20, 110 - 20 / hs), (top, 110), (top + (255 - 110) * hs, 255), (chin, 392), (chin + 20, 392 + 20 / fs)])
    f = lin([(chin - 1.5, 365), (chin + 1.5, 440), (41, 620), (47, 800), (53, 1000), (64, 1322)])
    def bsx(oy): return float(np.interp(oy, [30, 41, 50, 64], [bx_top, bx_top, bx_bot, bx_bot + 0.004]))
    HX, HY = 770, 400
    N = 64 * S
    out = np.zeros((N, N, 4))
    rgb = SRC0[..., :3]
    for mask, xm, ym in (
            (BODY, lambda ox, oy: (CX + (ox - 32) / bsx(oy), CX + (ox + 1 / S - 32) / bsx(oy)), lambda oy: None if oy + 1 / S < chin - 1.5 else (f(oy), f(oy + 1 / S))),
            (HEAD, lambda ox, oy: (CX + (ox - 32) / hx, CX + (ox + 1 / S - 32) / hx), lambda oy: (hy(oy), hy(oy + 1 / S))),
            (HAND, lambda ox, oy: (HX + (ox - cap[0]) / sc, HX + (ox + 1 / S - cap[0]) / sc), lambda oy: (HY + (oy - cap[1]) / sc, HY + (oy + 1 / S - cap[1]) / sc))):
        Mk = (mask & (A > 0)).astype(np.float64)
        S_PM = chibi.sat(rgb * (A * Mk)[..., None]); S_M = chibi.sat(A * Mk)
        L = np.zeros((N, N, 4))
        for j in range(N):
            oy = j / S
            yr = ym(oy)
            if yr is None: continue
            for i in range(N):
                ox = i / S
                xr = xm(ox, oy)
                if xr[1] <= 0 or xr[0] >= W0 or yr[1] <= 0 or yr[0] >= H0: continue
                c, n = chibi.box(S_PM, xr[0], yr[0], max(xr[1], xr[0] + 1), max(yr[1], yr[0] + 1))
                if c is None: continue
                a, _ = chibi.box(S_M, xr[0], yr[0], max(xr[1], xr[0] + 1), max(yr[1], yr[0] + 1))
                if a <= 0: continue
                L[j, i, :3] = c / a; L[j, i, 3] = a / n
        m = L[..., 3] > 0.5
        out[m, :3] = L[m, :3]; out[m, 3] = 1
    return out
if __name__ == '__main__':
    S = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    hr = build(S)
    np.save(f'hr{S}.npy', hr)
    im = np.zeros(hr.shape, np.uint8); im[..., :3] = hr[..., :3].clip(0, 255); im[..., 3] = hr[..., 3] * 255
    Image.fromarray(im).save(f'hr{S}.png')
