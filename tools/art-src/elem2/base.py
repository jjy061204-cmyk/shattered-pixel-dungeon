# 정령사 64x64 기본 도트 v2: 새 꼬마 도트 그림(투명 배경)을 64칸 높이에 맞춰 다시 찍음
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

F = 64
im = np.array(Image.open('src.png')).astype(np.float32)
rgb, al = im[..., :3], im[..., 3] / 255.0
ys, xs = np.where(al > 0.5)
rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def kq(c, m, colors, seed=0):
    px = c[m].astype(np.float32)
    cv2.setRNGSeed(seed)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 80, 0.1)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 6, cv2.KMEANS_PP_CENTERS)
    idx = np.full(m.shape, -1, np.int32); idx[m] = lb.ravel()
    return idx, cen

def clean(idx, protect=None, it=1):
    H, w = idx.shape
    for _ in range(it):
        nidx = idx.copy()
        for y in range(1, H - 1):
            for x in range(1, w - 1):
                if idx[y, x] < 0 or (protect is not None and protect[y, x]): continue
                nb = [idx[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if -1 in nb or idx[y, x] in nb: continue
                vals, cnts = np.unique(nb, return_counts=True)
                if cnts.max() >= 3: nidx[y, x] = vals[cnts.argmax()]
        idx = nidx
    return idx

def make(H, method='area', colors=40, sharpen=0.6, pre=0, cl=1, athr=0.5):
    r = rgb.copy()
    if pre: r = cv2.bilateralFilter(r, 9, 30, pre)
    k = r.shape[0] / H; w = int(round(r.shape[1] / k))
    if method == 'area':
        pm = cv2.resize(r * al[..., None], (w, H), interpolation=cv2.INTER_AREA)
        a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
        c = pm / np.maximum(a2[..., None], 1e-3)
        if sharpen:
            blur = cv2.GaussianBlur(c, (0, 0), 0.7); c = np.clip(c + sharpen * (c - blur), 0, 255)
        m = a2 > athr
        idx, cen = kq(c, m, colors)
    else:   # 칸마다 가장 많은 색 (먼저 원본 색을 줄여 둠)
        m0 = al > 0.5
        idx0, cen = kq(r, m0, colors)
        idx = np.full((H, w), -1, np.int32); m = np.zeros((H, w), bool)
        for y in range(H):
            y0, y1 = int(y * k), int((y + 1) * k)
            for x in range(w):
                x0, x1 = int(x * k), int((x + 1) * k)
                blk = idx0[y0 + 1:y1 - 1, x0 + 1:x1 - 1].ravel()
                if (blk >= 0).mean() < athr: continue
                v = blk[blk >= 0]
                idx[y, x] = np.bincount(v).argmax(); m[y, x] = True
    if cl:
        prot = np.zeros_like(m); prot[int(H * 0.22):int(H * 0.42), int(w * 0.3):int(w * 0.75)] = True
        idx = clean(idx, prot, cl)
    out = np.zeros((H, w, 4), np.uint8); out[m, :3] = np.clip(cen[idx[m]], 0, 255); out[m, 3] = 255
    fr = np.zeros((F, F, 4), np.uint8); ox, oy = (F - w) // 2, F - 1 - H
    fr[oy:oy + H, ox:ox + w] = out
    return fr, (ox, oy, k)

if __name__ == '__main__':
    vs = [make(58, 'area', 40, 0.6), make(58, 'area', 32, 0.9, cl=1), make(58, 'mode', 40), make(60, 'area', 40, 0.8, athr=0.45)]
    Z = 6
    sheet = Image.new('RGBA', (F * Z * 4, F * Z), (70, 66, 80, 255))
    for i, (v, info) in enumerate(vs):
        Image.fromarray(v).save(f'try{i}.png'); print(i, info)
        sheet.alpha_composite(Image.fromarray(v).resize((F * Z, F * Z), Image.NEAREST), (i * F * Z, 0))
    sheet.save('try_sheet.png')
