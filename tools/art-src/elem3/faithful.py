# 정령사 64x64 도트 v3: 뱀파이어 때처럼 원본 그림을 그대로 줄여 원본 느낌을 살림 (영역을 다시 칠하지 않음)
import numpy as np, cv2, sys
from PIL import Image
F = 64
im = np.array(Image.open('src.png')).astype(np.float32)
rgb, al = im[..., :3], im[..., 3] / 255.0
ys, xs = np.where(al > 0.5)
rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
lum0 = rgb[..., 0]*0.3 + rgb[..., 1]*0.59 + rgb[..., 2]*0.11

def make(H, colors=48, sharpen=0.0, line=None, athr=0.45, seed=0):
    k = rgb.shape[0] / H; w = int(round(rgb.shape[1] / k))
    pm = cv2.resize(rgb * al[..., None], (w, H), interpolation=cv2.INTER_AREA)
    a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    c = pm / np.maximum(a2[..., None], 1e-3)
    if sharpen:
        blur = cv2.GaussianBlur(c, (0, 0), 0.8); c = np.clip(c + sharpen*(c - blur), 0, 255)
    m = a2 > athr
    if line is not None:
        dark = ((lum0 < 70) & (al > 0.5)).astype(np.float32)
        fd = cv2.resize(dark, (w, H), interpolation=cv2.INTER_AREA)
        pd = cv2.resize(rgb * dark[..., None], (w, H), interpolation=cv2.INTER_AREA) / np.maximum(fd[..., None], 1e-3)
        q = m & (fd > line)
        c[q] = c[q]*0.35 + pd[q]*0.65
    px = c[m].astype(np.float32)
    cv2.setRNGSeed(seed)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.3)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    q = np.zeros_like(c); q[m] = cen[lb.ravel()]
    out = np.zeros((F, F, 4), np.uint8)
    ox, oy = (F - w)//2, F - 1 - H
    out[oy:oy+H, ox:ox+w, :3] = np.clip(q, 0, 255); out[oy:oy+H, ox:ox+w, 3] = np.where(m, 255, 0)
    return out, (ox, oy, k)

if __name__ == '__main__':
    vs = [make(58), make(58, sharpen=0.4), make(58, line=0.4), make(58, sharpen=0.3, line=0.45)]
    Z = 6
    sh = Image.new('RGBA', (F*Z*4, F*Z + F*2 + 10), (70, 66, 80, 255))
    for i, (v, info) in enumerate(vs):
        Image.fromarray(v).save(f'v{i}.png'); print(i, info)
        sh.alpha_composite(Image.fromarray(v).resize((F*Z, F*Z), Image.NEAREST), (i*F*Z, 0))
        sh.alpha_composite(Image.fromarray(v).resize((F*2, F*2), Image.NEAREST), (i*F*Z, F*Z + 5))
        sh.alpha_composite(Image.fromarray(v), (i*F*Z + F*2 + 10, F*Z + 5))
    sh.save('v_sheet.png')
