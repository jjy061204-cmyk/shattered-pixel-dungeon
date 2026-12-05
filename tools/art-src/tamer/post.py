import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
from collections import Counter
RING = (16, 10, 18)
def enhance(out, amt=0.8, sat=1.15, con=1.08):
    m = out[..., 3] > 0
    rgb = out[..., :3].copy()
    # 실루엣 밖은 가장 가까운 안쪽 색으로 채운 뒤 흐림 (테두리 번짐 방지)
    _, (iy, ix) = ndi.distance_transform_edt(~m, return_indices=True)
    fill = rgb[iy, ix]
    bl = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 0.8)
    sh = fill + amt * (fill - bl)
    hsv = cv2.cvtColor((sh.clip(0, 255) / 255).astype(np.float32), cv2.COLOR_RGB2HSV)
    hsv[..., 1] = (hsv[..., 1] * sat).clip(0, 1)
    sh = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB) * 255
    sh = (sh - 128) * con + 128
    o = out.copy(); o[..., :3] = np.where(m[..., None], sh.clip(0, 255), 0)
    return o
def quantize(out, K, seed=3):
    m = out[..., 3] > 0
    px = out[m][:, :3].astype(np.float32)
    cv2.setRNGSeed(seed)
    _, lb, cen = cv2.kmeans(px, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 80, 0.1), 6, cv2.KMEANS_PP_CENTERS)
    img = np.zeros((64, 64, 4), np.uint8); img[m, :3] = cen[lb.ravel()].clip(0, 255); img[m, 3] = 255
    return img
def despeckle(img, protect=None, rounds=1):
    for _ in range(rounds):
        o = img.copy(); m = img[..., 3] > 0
        for y in range(1, 63):
            for x in range(1, 63):
                if not m[y, x] or (protect is not None and protect[y, x]): continue
                c = tuple(img[y, x, :3])
                nb = [tuple(img[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx]]
                if len(nb) < 4 or c in nb: continue
                col, cnt = Counter(nb).most_common(1)[0]
                if cnt >= 3: o[y, x, :3] = col
        img = o
    return img
def ring(img):
    a = img[..., 3] > 0
    r = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r] = RING + (255,); return img
def big(img, k=6, bg=(225, 225, 232, 255)):
    b = Image.new('RGBA', (64 * k, 64 * k), bg); b.alpha_composite(Image.fromarray(img).resize((64 * k, 64 * k), Image.NEAREST)); return b
