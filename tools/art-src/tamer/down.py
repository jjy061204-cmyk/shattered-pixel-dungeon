import numpy as np, sys, cv2
from PIL import Image
from scipy import ndimage as ndi
import chibi
from chibi import lin, H0, W0
from post import ring, big
mat = np.load('mat_src.npy'); RAMP = np.load('ramps.npy', allow_pickle=True).item()
MATS = ['line', 'hatcloth', 'hatband', 'brass', 'lens', 'hair', 'skin', 'shirt', 'tie', 'coat', 'leather', 'capsule', 'glow', 'boot', 'sock']
NM = len(MATS)
SRC0 = chibi.SRC; Lum = SRC0[..., :3] @ np.array([0.3, 0.59, 0.11])
YY, XX = np.mgrid[0:H0, 0:W0]
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
PRIO = {'tie': 0.18, 'glow': 0.12, 'brass': 0.22, 'capsule': 0.2, 'lens': 0.3, 'shirt': 0.3, 'skin': 0.35}
def build(sH, sB, sC, headsplit=None, legs=None):
    CX = 590
    hair = mat == MATS.index('hair')
    HEAD = (((YY < 392) & ~HAND) | (hair & (YY < 450) & ((XX < 470) | (XX > 690)))) & ~HAND
    BODY = ~HEAD & ~HAND
    HEAD_TOP = 110
    if headsplit:   # 모자는 조금 작게, 얼굴은 조금 크게
        hs, fs = headsplit
        chin_out = 7 + (255 - HEAD_TOP) * hs + (392 - 255) * fs
        hy = lin([(-10, HEAD_TOP - 17 / hs), (7, HEAD_TOP), (7 + (255 - HEAD_TOP) * hs, 255), (chin_out, 392), (70, 392 + (70 - chin_out) / fs)])
    else:
        hy = lambda o: HEAD_TOP + (o - 7) / sH
        chin_out = 7 + (392 - HEAD_TOP) * sH
    def head_x(ox): return (CX + (ox - 32) / sH, CX + (ox + 1 - 32) / sH)
    def head_y(oy): return (hy(oy), hy(oy + 1))
    rest = 64 - chin_out
    lg = legs or (0.07, 0.33, 0.54, 0.69)
    f = lin([(chin_out - 1.0, 370), (chin_out + lg[0]*rest, 440), (chin_out + lg[1]*rest, 620), (chin_out + lg[2]*rest, 800), (chin_out + lg[3]*rest, 1000), (64, 1322)])
    def body_x(ox): return (CX + (ox - 32) / sB, CX + (ox + 1 - 32) / sB)
    def body_y(oy):
        if oy + 1 < chin_out - 1: return None
        return (f(oy), f(oy + 1))
    HX, HY = 772, 402; hox, hoy = 32 + (HX - CX) * sB + 1.5, chin_out + 0.3
    def hand_x(ox): return (HX + (ox - hox) / sC, HX + (ox + 1 - hox) / sC)
    def hand_y(oy): return (HY + (oy - hoy) / sC, HY + (oy + 1 - hoy) / sC)
    M = np.full((64, 64), -1, np.int32); T = np.zeros((64, 64), np.float64)
    for mask, xm, ym in ((BODY, body_x, body_y), (HEAD, head_x, head_y), (HAND, hand_x, hand_y)):
        for oy in range(64):
            yr = ym(oy)
            if yr is None: continue
            y0 = int(np.clip(round(yr[0]), 0, H0)); y1 = max(y0 + 1, int(np.clip(round(yr[1]), 0, H0)))
            for ox in range(64):
                xr = xm(ox)
                x0 = int(np.clip(round(xr[0]), 0, W0)); x1 = max(x0 + 1, int(np.clip(round(xr[1]), 0, W0)))
                mm = mask[y0:y1, x0:x1]; mt = mat[y0:y1, x0:x1]; lu = Lum[y0:y1, x0:x1]
                sel = mm & (mt >= 0)
                if sel.sum() < 0.45 * mm.size: continue
                v = mt[sel]; cnt = np.bincount(v, minlength=NM).astype(float); tot = cnt.sum()
                if cnt[0] > 0.75 * tot: M[oy, ox] = 0; T[oy, ox] = 0; continue
                cnt[0] = 0
                best = cnt.argmax()
                for n, th in PRIO.items():
                    i = MATS.index(n)
                    if cnt[i] >= th * cnt.sum() and cnt[i] > 0 and (best != i):
                        if PRIO.get(MATS[best], 1) > th: best = i
                M[oy, ox] = best
                T[oy, ox] = lu[sel][v == best].mean()
    return M, T
def smooth(M, T, keep=('tie', 'glow', 'brass', 'capsule', 'lens', 'skin', 'shirt', 'line'), rounds=2):
    M = M.copy(); T = T.copy()
    kp = [MATS.index(n) for n in keep]
    for _ in range(rounds):
        M2 = M.copy()
        for y in range(1, 63):
            for x in range(1, 63):
                if M[y, x] < 0 or M[y, x] in kp: continue
                nb = [M[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))]
                nb = [v for v in nb if v >= 0]
                same = sum(1 for v in nb if v == M[y, x])
                if same <= 1 and len(nb) >= 6:
                    vals, cts = np.unique(nb, return_counts=True)
                    j = vals[cts.argmax()]
                    if cts.max() >= 4:
                        M2[y, x] = j
                        ts = [T[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)) if M[y + dy, x + dx] == j]
                        T[y, x] = np.median(ts)
        M = M2
    # 같은 재질 안의 명암도 이웃과 맞춤 (튀는 점 줄이기)
    T2 = T.copy()
    for y in range(1, 63):
        for x in range(1, 63):
            if M[y, x] < 0: continue
            ts = [T[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if M[y + dy, x + dx] == M[y, x]]
            if len(ts) >= 5: T2[y, x] = 0.5 * T[y, x] + 0.5 * np.median(ts)
    return M, T2
def paint(M, T, contrast=1.0):
    img = np.zeros((64, 64, 4), np.uint8)
    for i, n in enumerate(MATS):
        sel = M == i
        if not sel.any(): continue
        ramp = RAMP[n]; rl = ramp @ np.array([0.3, 0.59, 0.11])
        t = T[sel]
        if contrast != 1.0: t = rl.mean() + (t - rl.mean()) * contrast
        k = np.abs(t[:, None] - rl[None, :]).argmin(1)
        img[sel, :3] = ramp[k].clip(0, 255); img[sel, 3] = 255
    return img
if __name__ == '__main__':
    tag = sys.argv[1]
    M, T = build(0.088, 0.062, 0.08, headsplit=(0.075, 0.103))
    np.save(f'M_{tag}.npy', M); np.save(f'T_{tag}.npy', T)
    M, T = smooth(M, T)
    np.save(f'Ms_{tag}.npy', M); np.save(f'Ts_{tag}.npy', T)
    img = ring(paint(M, T, 1.15))
    Image.fromarray(img).save(f'base_{tag}.png')
    ys, xs = np.where(img[..., 3] > 0); print(xs.min(), xs.max(), ys.min(), ys.max())
