import numpy as np, cv2
from PIL import Image
import colorsys
F=64
im = np.array(Image.open('chibi_src.png')).astype(np.float32)
rgb, al = im[..., :3], im[..., 3] / 255

def boost(c, sat=1.18, con=1.12):
    hsv = cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8)[None], cv2.COLOR_RGB2HSV).astype(np.float32)[0] if c.ndim == 2 else None
    out = c.copy()
    # 채도
    g = c.mean(-1, keepdims=True)
    out = g + (c - g) * sat
    out = 128 + (out - 128) * con
    return np.clip(out, 0, 255)

def kq(c, m, colors):
    px = c[m].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    idx = np.full(m.shape, -1, np.int32); idx[m] = lb.ravel()
    return idx, cen

def clean(idx, protect=None, it=2):
    H, w = idx.shape
    for _ in range(it):
        nidx = idx.copy()
        for y in range(1, H - 1):
            for x in range(1, w - 1):
                if idx[y, x] < 0 or (protect is not None and protect[y, x]): continue
                nb = [idx[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if -1 in nb: continue
                if idx[y, x] not in nb:
                    vals, cnts = np.unique(nb, return_counts=True)
                    if cnts.max() >= 3: nidx[y, x] = vals[cnts.argmax()]
        idx = nidx
    return idx

def variant(H, pre_sigma, sharpen, colors, cl, sat):
    r = rgb.copy()
    if pre_sigma:
        r = cv2.bilateralFilter(r.astype(np.float32), 9, 40, pre_sigma)
    k = r.shape[0] / H; w = int(round(r.shape[1] / k))
    pm = cv2.resize(r * al[..., None], (w, H), interpolation=cv2.INTER_AREA)
    a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    c = pm / np.maximum(a2[..., None], 1e-3)
    if sharpen:
        blur = cv2.GaussianBlur(c, (0, 0), 0.8); c = np.clip(c + sharpen * (c - blur), 0, 255)
    c = boost(c, sat)
    m = a2 > 0.5
    idx, cen = kq(c, m, colors)
    if cl:
        prot = np.zeros_like(m); prot[int(H*0.28):int(H*0.5), int(w*0.38):int(w*0.66)] = True
        idx = clean(idx, prot, cl)
    out = np.zeros((H, w, 4), np.uint8); out[m, :3] = np.clip(cen[idx[m]], 0, 255); out[m, 3] = 255
    fr = np.zeros((F, F, 4), np.uint8); ox, oy = (F - w)//2, F - 1 - H
    fr[oy:oy+H, ox:ox+w] = out
    mm = fr[..., 3] > 0
    ring = cv2.dilate(mm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~mm
    fr[ring] = (40, 24, 20, 255)
    return fr

vs = [variant(57, 0, 0.5, 36, 1, 1.0), variant(57, 0, 0.3, 28, 2, 1.2), variant(57, 30, 0.6, 28, 1, 1.2), variant(57, 60, 0.8, 24, 2, 1.25)]
sheet = Image.new('RGBA', (F*4*6, F*6), (70, 66, 80, 255))
for i, v in enumerate(vs):
    Image.fromarray(v).save(f'try{i}.png')
    sheet.alpha_composite(Image.fromarray(v).resize((F*6, F*6), Image.NEAREST), (i*F*6, 0))
sheet.save('try_sheet.png')
