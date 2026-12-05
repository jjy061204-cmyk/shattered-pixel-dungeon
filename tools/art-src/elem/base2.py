# 정령사 64x64 기본 도트 (꼬마 비율): 머리·양갈래 드릴 머리는 1.3배로 키우고, 몸은 세로로 줄임
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

F = 64
src = np.array(Image.open('src.png').convert('RGB')).astype(np.float32)
light = src.min(2) >= 236
lab, _ = ndi.label(light)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
alpha = (~np.isin(lab, list(border))).astype(np.float32)
alpha = ndi.binary_opening(alpha > 0, iterations=1).astype(np.float32)
Hs, Ws = alpha.shape
CX, CHIN = 262.0, 205.0
yy, xx = np.mgrid[0:Hs, 0:Ws]
r, g, b = src[..., 0], src[..., 1], src[..., 2]
hairc = (r > 150) & (r - b > 60) & (r >= g) & (g - b > 25)
hairc |= (r > 90) & (r - b > 45) & (r > g + 10)      # 그늘진 머리칼
side = (xx < 205) | (xx > 330)
hm = hairc & side & (yy < 330)
hm = ndi.binary_closing(hm, iterations=3)
lab2, _ = ndi.label(hm)
sz = ndi.sum(hm, lab2, range(1, lab2.max() + 1))
keep = [i + 1 for i, v in enumerate(sz) if v > 800]
hm = np.isin(lab2, keep)
hm = ndi.binary_dilation(hm, iterations=2) & (alpha > 0)
headm = (yy < CHIN) | hm

KH = 1.3
def seg_body(y):   # 원래 y → 새 y (몸)
    if y < CHIN: return y
    if y < 500: return CHIN + (y - CHIN) * 0.62
    return CHIN + (500 - CHIN) * 0.62 + (y - 500) * 0.45
OUT_H = int(seg_body(640)) + 10
OUT_W = int(Ws * KH) + 20
OX = (OUT_W - Ws) / 2.0
canvas = np.zeros((OUT_H + 200, OUT_W, 4), np.float32)
TOP = 200 - int((CHIN) * (KH - 1))   # 머리가 위로 커지는 만큼 여유
# 몸: 새 좌표 → 원래 좌표 역대응
inv = np.zeros(OUT_H + 200, np.float32)
for Y in range(OUT_H + 200):
    yb = Y - 200 + 0.0
    # seg_body 역함수
    if yb < CHIN: y = yb
    elif yb < CHIN + 295 * 0.62: y = CHIN + (yb - CHIN) / 0.62
    else: y = 500 + (yb - CHIN - 295 * 0.62) / 0.45
    inv[Y] = y
bodyA = alpha * (yy >= CHIN - 1)
# 몸 층에도 드릴 머리를 (어둡게) 깔아 둠 → 키운 머리 층이 덮지 못한 자리에 빈칸 대신 뒷머리가 보임
src_b = src.copy(); src_b[headm & (yy >= CHIN)] *= 0.8
mx = np.tile(np.arange(OUT_W, dtype=np.float32) - OX, (OUT_H + 200, 1))
my = np.tile(inv[:, None], (1, OUT_W))
rgbB = cv2.remap(src_b, mx, my, cv2.INTER_LINEAR, borderValue=0)
aB = cv2.remap(bodyA, mx, my, cv2.INTER_LINEAR, borderValue=0)
# 머리: 턱 가운데를 기준으로 KH배
headA = alpha * headm
mxh = (np.tile(np.arange(OUT_W, dtype=np.float32), (OUT_H + 200, 1)) - OX - CX) / KH + CX
myh = (np.tile(np.arange(OUT_H + 200, dtype=np.float32)[:, None], (1, OUT_W)) - 200 - CHIN) / KH + CHIN
rgbH = cv2.remap(src, mxh, myh, cv2.INTER_LINEAR, borderValue=0)
aH = cv2.remap(headA, mxh, myh, cv2.INTER_LINEAR, borderValue=0)
rgb = rgbB * (1 - aH[..., None]) + rgbH * aH[..., None]
al = np.clip(aB + aH, 0, 1)
ys = np.where(al.max(1) > 0.5)[0]; xs = np.where(al.max(0) > 0.5)[0]
rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)).save('chibi_src.png')
print('chibi src', rgb.shape)

def shrink(rgb, al, H, colors=36):
    k = rgb.shape[0] / H
    w = int(round(rgb.shape[1] / k))
    pm = cv2.resize(rgb * al[..., None], (w, H), interpolation=cv2.INTER_AREA)
    a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    c = pm / np.maximum(a2[..., None], 1e-3)
    blur = cv2.GaussianBlur(c, (0, 0), 0.8)
    c = np.clip(c + 0.5 * (c - blur), 0, 255)
    m = a2 > 0.5
    px = c[m].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    idx = np.full((H, w), -1, np.int32); idx[m] = lb.ravel()
    # 외톨이 점 정리 (얼굴 둘레는 남김)
    for _ in range(1):
        nidx = idx.copy()
        for y in range(1, H - 1):
            for x in range(1, w - 1):
                if idx[y, x] < 0: continue
                nb = [idx[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if idx[y + dy, x + dx] >= 0]
                if len(nb) == 4 and idx[y, x] not in nb:
                    vals, cnts = np.unique(nb, return_counts=True)
                    if cnts.max() >= 3: nidx[y, x] = vals[cnts.argmax()]
        idx = nidx
    out = np.zeros((H, w, 4), np.uint8)
    out[m, :3] = np.clip(cen[idx[m]], 0, 255); out[m, 3] = 255
    return out

H = 57
img = shrink(rgb, al, H)
h, w = img.shape[:2]
print('size', w, h)
fr = np.zeros((F, F, 4), np.uint8)
ox, oy = (F - w) // 2, F - 1 - h
fr[oy:oy + h, ox:ox + w] = img
Image.fromarray(fr).save('elem64_noline.png')
m = fr[..., 3] > 0
ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
fr[ring] = (40, 24, 20, 255)
Image.fromarray(fr).save('elem64_raw.png')
big = Image.new('RGBA', (F, F), (70, 66, 80, 255)); big.alpha_composite(Image.fromarray(fr))
big = big.resize((F * 8, F * 8), Image.NEAREST)
from PIL import ImageDraw
d = ImageDraw.Draw(big)
for i in range(0, F, 4):
    d.text((i * 8 + 1, 0), str(i), fill=(255, 255, 0)); d.text((0, i * 8 + 1), str(i), fill=(255, 255, 0))
big.save('elem64_raw_big.png')
print('offset', ox, oy)
