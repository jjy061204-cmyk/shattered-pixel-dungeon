import numpy as np, cv2, sys
from PIL import Image
F = 64; H = 60
def make(path, colors=40, sharpen=0.35, line=0.45, seed=0):
    im = np.array(Image.open(path)).astype(np.float32)
    o = np.array(Image.open('/home/claude/work/elem2/src.png')).astype(np.float32)
    al = o[..., 3] / 255.0
    ys, xs = np.where(al > 0.5); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb = im[Y0:Y1, X0:X1, :3]; org = o[Y0:Y1, X0:X1, :3]; al = al[Y0:Y1, X0:X1]
    k = rgb.shape[0] / H; w = int(round(rgb.shape[1] / k))
    pm = cv2.resize(rgb * al[..., None], (w, H), interpolation=cv2.INTER_AREA)
    a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    c = pm / np.maximum(a2[..., None], 1e-3)
    if sharpen:
        blur = cv2.GaussianBlur(c, (0, 0), 0.8); c = np.clip(c + sharpen*(c - blur), 0, 255)
    m = a2 > 0.45
    lum0 = org[..., 0]*0.3 + org[..., 1]*0.59 + org[..., 2]*0.11
    dark = ((lum0 < 70) & (al > 0.5)).astype(np.float32)
    fd = cv2.resize(dark, (w, H), interpolation=cv2.INTER_AREA)
    pd = cv2.resize(org * dark[..., None], (w, H), interpolation=cv2.INTER_AREA) / np.maximum(fd[..., None], 1e-3)
    q = m & (fd > line)
    c[q] = c[q]*0.3 + pd[q]*0.7
    px = c[m].astype(np.float32)
    cv2.setRNGSeed(seed)
    _, lb, cen = cv2.kmeans(px, colors, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.3), 4, cv2.KMEANS_PP_CENTERS)
    qq = np.zeros_like(c); qq[m] = cen[lb.ravel()]
    out = np.zeros((F, F, 4), np.uint8); ox, oy = (F - w)//2, F - 1 - H
    out[oy:oy+H, ox:ox+w, :3] = np.clip(qq, 0, 255); out[oy:oy+H, ox:ox+w, 3] = np.where(m, 255, 0)
    return out
if __name__ == '__main__':
    vs = [np.array(Image.open('/home/claude/work/elem3/f60.png')), make('ms1.png'), make('ms2.png'), make('ms2.png', sharpen=0.6, line=0.38)]
    Z = 6
    sh = Image.new('RGBA', (F*Z*4, F*Z + F*2 + 10), (61, 59, 72, 255))
    for i, v in enumerate(vs):
        Image.fromarray(v).save(f'm{i}.png')
        sh.alpha_composite(Image.fromarray(v).resize((F*Z, F*Z), Image.NEAREST), (i*F*Z, 0))
        sh.alpha_composite(Image.fromarray(v).resize((F*2, F*2), Image.NEAREST), (i*F*Z, F*Z + 5))
    sh.save('m_sheet.png')
