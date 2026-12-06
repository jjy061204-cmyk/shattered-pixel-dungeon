import numpy as np
from PIL import Image
from scipy import ndimage as ndi
a = np.array(Image.open('src.png').convert('RGB')).astype(int)
lum = a.mean(-1); sat = a.max(-1) - a.min(-1)
bgc = (lum > 205) & (sat < 22)
lab, n = ndi.label(bgc)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
# 체크무늬 칸 사이 경계 같은 잔여물: 배경으로 둘러싸인 작은 덩어리 제거
fg = ~bg
fg = ndi.binary_opening(fg, np.ones((3, 3)))
lab2, n2 = ndi.label(fg)
sizes = ndi.sum(fg, lab2, range(1, n2 + 1))
keep = np.zeros(n2 + 1, bool); keep[1:] = sizes > 2000
fg = keep[lab2]
fg = ndi.binary_fill_holes(fg) & ~(bg & ~ndi.binary_fill_holes(fg)) if False else fg
np.save('fg.npy', fg)
out = np.zeros(a.shape[:2] + (4,), np.uint8); out[..., :3] = a; out[..., 3] = fg * 255
Image.fromarray(out).save('cut.png')
lab3, n3 = ndi.label(fg)
for k in range(1, n3 + 1):
    ys, xs = np.where(lab3 == k); print(k, xs.min(), xs.max(), ys.min(), ys.max(), len(xs))
