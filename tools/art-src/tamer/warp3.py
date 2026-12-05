# GPT 그림을 뱀파이어 비율로 '휘어 줄이기': 출력 칸마다 원본 범위를 정해 평균(잔무늬는 미리 중앙값으로 지움)
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
import chibi
from chibi import lin, H0, W0
from post import ring, big, quantize, despeckle, enhance
SRC0 = chibi.SRC
op = chibi.A > 0.5
YY, XX = np.mgrid[0:H0, 0:W0]
rgb8 = np.ascontiguousarray(SRC0[..., :3].astype(np.uint8))
_, (iy, ix) = ndi.distance_transform_edt(~op, return_indices=True)
filled = np.ascontiguousarray(rgb8[iy, ix])
def prep(k):
    return cv2.medianBlur(filled, k) if k > 1 else filled
R, G, B = SRC0[..., 0], SRC0[..., 1], SRC0[..., 2]
orange = ((R > 170) & (G > 60) & (G < 175) & (B < 130) & (R - B > 85))
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
CX = 588
def build(kh=7, kb=15, hs=0.058, fs=0.094, hx=0.083, bx_top=0.056, bx_bot=0.046, chin=29.0, top=8.0, cap=(44.5, 25.0), sc=0.075):
    HEAD = (((YY < 392) & ~HAND) | (orange & (YY < 440) & ((XX < 470) | (XX > 690)) & ~HAND))
    BODY = ~HEAD & ~HAND
    hy = lin([(top - 20, 110 - 20 / hs), (top, 110), (top + (255 - 110) * hs, 255), (chin, 392), (chin + 20, 392 + 20 / fs)])
    def head_x(ox, oy): return (CX + (ox - 32) / hx, CX + (ox + 1 - 32) / hx)
    # 몸: 세로는 부위별로 줄이고 (윗몸은 덜, 다리는 많이), 가로는 아래로 갈수록 조금 더 좁힘 (코트 자락이 옆으로 펼쳐지지 않게)
    f = lin([(chin - 1.5, 365), (chin + 1.5, 440), (41, 620), (47, 800), (53, 1000), (64, 1322)])
    def body_scale_x(oy): return float(np.interp(oy, [30, 41, 50, 64], [bx_top, bx_top, bx_bot, bx_bot + 0.004]))
    def body_x(ox, oy):
        s = body_scale_x(oy); return (CX + (ox - 32) / s, CX + (ox + 1 - 32) / s)
    HX, HY = 770, 400
    def hand_x(ox, oy): return (HX + (ox - cap[0]) / sc, HX + (ox + 1 - cap[0]) / sc)
    def hand_y(oy): return (HY + (oy - cap[1]) / sc, HY + (oy + 1 - cap[1]) / sc)
    layers = []
    for img, mask, xm, ym in ((prep(kb), BODY, body_x, lambda oy: None if oy + 1 < chin - 1.5 else (f(oy), f(oy + 1))),
                              (prep(kh), HEAD, head_x, lambda oy: (hy(oy), hy(oy + 1))),
                              (prep(3), HAND, hand_x, hand_y)):
        PM = img.astype(np.float64) * chibi.A[..., None] * mask[..., None]
        S_PM = chibi.sat(PM); S_M = chibi.sat(mask.astype(np.float64) * chibi.A)
        out = np.zeros((64, 64, 4))
        for oy in range(64):
            yr = ym(oy)
            if yr is None: continue
            for ox in range(64):
                xr = xm(ox, oy)
                c, n = chibi.box(S_PM, xr[0], yr[0], xr[1], yr[1])
                if c is None: continue
                a, _ = chibi.box(S_M, xr[0], yr[0], xr[1], yr[1])
                if a <= 0: continue
                out[oy, ox, :3] = c / a; out[oy, ox, 3] = a / n
        layers.append(out)
    res = np.zeros((64, 64, 4))
    for L in layers:
        m = L[..., 3] > 0.45
        res[m, :3] = L[m, :3]; res[m, 3] = 1
    return res
if __name__ == '__main__':
    raw = build()
    np.save('raw_w3.npy', raw)
    im = ring(despeckle(quantize(enhance(raw, 0.6, 1.12, 1.08), 30)))
    Image.fromarray(im).save('base_w3.png')
    ys, xs = np.where(im[..., 3] > 0); print(xs.min(), xs.max(), ys.min(), ys.max())
