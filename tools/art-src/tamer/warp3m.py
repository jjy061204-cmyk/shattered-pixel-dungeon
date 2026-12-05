# warp3 와 같은 좌표로, 재질별 색 단계(원본에서 뽑은 3~4단)로 칠함
import numpy as np
from PIL import Image
import chibi
from chibi import lin, H0, W0
from post import ring
mat = np.load('mat_src.npy'); RAMP = np.load('ramps.npy', allow_pickle=True).item()
MATS = ['line', 'hatcloth', 'hatband', 'brass', 'lens', 'hair', 'skin', 'shirt', 'tie', 'coat', 'leather', 'capsule', 'glow', 'boot', 'sock']
NM = len(MATS)
Lum = chibi.SRC[..., :3] @ np.array([0.3, 0.59, 0.11])
YY, XX = np.mgrid[0:H0, 0:W0]
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
PRIO = {'tie': 0.2, 'glow': 0.12, 'brass': 0.3, 'capsule': 0.25, 'lens': 0.3, 'shirt': 0.3}
CX = 588
def build(hs=0.058, fs=0.094, hx=0.083, bx_top=0.056, bx_bot=0.046, chin=29.0, top=8.0, cap=(44.5, 25.0), sc=0.075, line_th=0.55):
    hair = mat == MATS.index('hair')
    HEAD = (((YY < 392) & ~HAND) | (hair & (YY < 440) & ((XX < 470) | (XX > 690)))) & ~HAND
    BODY = ~HEAD & ~HAND
    hy = lin([(top - 20, 110 - 20 / hs), (top, 110), (top + (255 - 110) * hs, 255), (chin, 392), (chin + 20, 392 + 20 / fs)])
    f = lin([(chin - 1.5, 365), (chin + 1.5, 440), (41, 620), (47, 800), (53, 1000), (64, 1322)])
    def bsx(oy): return float(np.interp(oy, [30, 41, 50, 64], [bx_top, bx_top, bx_bot, bx_bot + 0.004]))
    HX, HY = 770, 400
    maps = [(BODY, lambda ox, oy: (CX + (ox - 32) / bsx(oy), CX + (ox + 1 - 32) / bsx(oy)), lambda oy: None if oy + 1 < chin - 1.5 else (f(oy), f(oy + 1))),
            (HEAD, lambda ox, oy: (CX + (ox - 32) / hx, CX + (ox + 1 - 32) / hx), lambda oy: (hy(oy), hy(oy + 1))),
            (HAND, lambda ox, oy: (HX + (ox - cap[0]) / sc, HX + (ox + 1 - cap[0]) / sc), lambda oy: (HY + (oy - cap[1]) / sc, HY + (oy + 1 - cap[1]) / sc))]
    M = np.full((64, 64), -1, np.int32); T = np.zeros((64, 64))
    for mask, xm, ym in maps:
        for oy in range(64):
            yr = ym(oy)
            if yr is None: continue
            y0 = int(np.clip(round(yr[0]), 0, H0)); y1 = max(y0 + 1, int(np.clip(round(yr[1]), 0, H0)))
            for ox in range(64):
                xr = xm(ox, oy)
                if xr[1] <= 0 or xr[0] >= W0 or yr[1] <= 0 or yr[0] >= H0: continue
                x0 = int(np.clip(round(xr[0]), 0, W0 - 1)); x1 = max(x0 + 1, int(np.clip(round(xr[1]), 0, W0)))
                mm = mask[y0:y1, x0:x1]; mt = mat[y0:y1, x0:x1]; lu = Lum[y0:y1, x0:x1]
                sel = mm & (mt >= 0)
                if sel.sum() < 0.45 * mm.size: continue
                v = mt[sel]; cnt = np.bincount(v, minlength=NM).astype(float); tot = cnt.sum()
                if cnt[0] > line_th * tot: M[oy, ox] = 0; T[oy, ox] = 0; continue
                cnt[0] = 0
                best = cnt.argmax()
                for n, th in PRIO.items():
                    i = MATS.index(n)
                    if cnt[i] >= th * cnt.sum() and cnt[i] > 0 and best != i and PRIO.get(MATS[best], 1) > th: best = i
                vals = lu[sel][v == best]
                if vals.size == 0: continue
                M[oy, ox] = best; T[oy, ox] = vals.mean()
    return M, T
def paint(M, T, con=1.15):
    img = np.zeros((64, 64, 4), np.uint8)
    for i, n in enumerate(MATS):
        sel = M == i
        if not sel.any(): continue
        ramp = RAMP[n]; rl = ramp @ np.array([0.3, 0.59, 0.11])
        t = rl.mean() + (T[sel] - rl.mean()) * con
        k = np.abs(t[:, None] - rl[None, :]).argmin(1)
        img[sel, :3] = ramp[k].clip(0, 255); img[sel, 3] = 255
    return img
if __name__ == '__main__':
    import sys
    th = float(sys.argv[1]) if len(sys.argv) > 1 else 0.55
    M, T = build(line_th=th)
    np.save('M_w3m.npy', M); np.save('T_w3m.npy', T)
    im = ring(paint(M, T))
    Image.fromarray(im).save('base_w3m.png')
