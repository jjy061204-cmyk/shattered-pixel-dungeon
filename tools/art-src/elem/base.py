# 정령사 64x64 기본 도트: 흰 배경을 지우고, 뱀파이어처럼 꼬마 비율로(목 아래를 줄임) 바꾼 뒤 64칸으로 줄여 색을 정리
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

F = 64
src = np.array(Image.open('src.png').convert('RGB')).astype(np.float32)
# 흰 배경: 가장자리에서 이어진 아주 밝은 칸
light = src.min(2) >= 236
lab, _ = ndi.label(light)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
alpha = (~np.isin(lab, list(border))).astype(np.float32)
# 반쯤 섞인 가장자리 정리
alpha = ndi.binary_opening(alpha > 0, iterations=1).astype(np.float32)

# 꼬마 비율: 머리(턱 아래 y=205까지)는 그대로, 몸통·치마는 0.55배, 다리는 0.42배
def ymap_segments():
    segs = [(0, 205, 1.0), (205, 500, 0.47), (500, 640, 0.36)]
    rows = []
    for a, b, k in segs:
        n = int(round((b - a) * k))
        for i in range(n): rows.append(a + (i + 0.5) / k)
    return np.array(rows, np.float32)

rows = ymap_segments()
mx = np.tile(np.arange(src.shape[1], dtype=np.float32), (len(rows), 1))
my = np.tile(rows[:, None], (1, src.shape[1]))
rgb = cv2.remap(src, mx, my, cv2.INTER_AREA if False else cv2.INTER_LINEAR)
al = cv2.remap(alpha, mx, my, cv2.INTER_LINEAR)
ys = np.where(al.max(1) > 0.5)[0]; xs = np.where(al.max(0) > 0.5)[0]
rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)).save('chibi_src.png')

def shrink(rgb, al, H, colors=40):
    """색을 먼저 줄이고, 줄일 때는 각 칸에서 가장 많이 차지한 색을 고름 → 흐릿하게 섞이지 않고 도트가 또렷함"""
    m0 = al > 0.5
    px = rgb[m0].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    idx = np.full(al.shape, -1, np.int32); idx[m0] = lb.ravel()
    k = rgb.shape[0] / H
    w = int(round(rgb.shape[1] / k))
    out = np.zeros((H, w, 4), np.uint8)
    for y in range(H):
        y0, y1 = int(y * k), max(int(y * k) + 1, int((y + 1) * k))
        for x in range(w):
            x0, x1 = int(x * k), max(int(x * k) + 1, int((x + 1) * k))
            blk = idx[y0:y1, x0:x1].ravel()
            if (blk >= 0).mean() < 0.45: continue
            v = blk[blk >= 0]
            # 가장 많은 색. 다만 아주 어두운 선 색이 1/4 넘게 있으면 선을 살림 (눈·윤곽)
            cnt = np.bincount(v, minlength=colors)
            lum = cen[:, 0] * 0.3 + cen[:, 1] * 0.59 + cen[:, 2] * 0.11
            dark = [c for c in np.nonzero(cnt)[0] if lum[c] < 70 and cnt[c] >= len(v) * 0.25]
            c = dark[0] if dark else cnt.argmax()
            out[y, x, :3] = np.clip(cen[c], 0, 255); out[y, x, 3] = 255
    return out

H = 56
img = shrink(rgb, al, H)
h, w = img.shape[:2]
print('size', w, h)
fr = np.zeros((F, F, 4), np.uint8)
ox, oy = (F - w) // 2, F - 1 - h
fr[oy:oy + h, ox:ox + w] = img
m = fr[..., 3] > 0
ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
fr[ring] = (40, 26, 22, 255)
Image.fromarray(fr).save('elem64_raw.png')
big = Image.new('RGBA', (F, F), (70, 66, 80, 255)); big.alpha_composite(Image.fromarray(fr))
big.resize((F * 8, F * 8), Image.NEAREST).save('elem64_raw_big.png')
print('offset', ox, oy)
