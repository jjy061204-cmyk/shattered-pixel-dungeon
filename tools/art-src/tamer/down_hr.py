import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
from post import ring, big
def lum(c): return c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
def down(hr, S=4, mode='medoid', dark_th=55, dark_frac=0.25, cov=0.5):
    N = hr.shape[0] // S
    out = np.zeros((N, N, 4), np.uint8)
    for y in range(N):
        for x in range(N):
            blk = hr[y * S:(y + 1) * S, x * S:(x + 1) * S].reshape(-1, 4)
            on = blk[:, 3] > 0.5
            if on.mean() < cov: continue
            px = blk[on, :3]
            if mode == 'mean':
                c = px.mean(0)
            else:
                d = ((px[:, None, :] - px[None, :, :]) ** 2).sum(-1) ** 0.5
                c = px[d.sum(1).argmin()]
                if mode == 'medoid_dark':
                    L = lum(px)
                    dk = L < dark_th
                    if dk.mean() >= dark_frac and lum(c) >= dark_th:
                        c = px[dk][np.argmin(lum(px[dk]))] * 0.5 + px[dk].mean(0) * 0.5
            out[y, x, :3] = np.clip(c, 0, 255); out[y, x, 3] = 255
    return out
def quant(img, K=48, seed=2):
    m = img[..., 3] > 0
    px = img[m][:, :3].astype(np.float32)
    cv2.setRNGSeed(seed)
    _, lb, cen = cv2.kmeans(px, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 80, 0.1), 5, cv2.KMEANS_PP_CENTERS)
    o = img.copy(); o[m, :3] = cen[lb.ravel()].clip(0, 255); return o
if __name__ == '__main__':
    hr = np.load('hr4.npy')
    v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
    outs = [v]
    for mode in ('mean', 'medoid', 'medoid_dark'):
        o = down(hr, 4, mode)
        np.save(f'd_{mode}.npy', o)
        outs.append(ring(o))
    W = Image.new('RGBA', (len(outs) * 404, 404), (226, 226, 232, 255))
    for i, f in enumerate(outs): W.alpha_composite(big(f), (i * 404, 0))
    W.save('cmp_down.png')
