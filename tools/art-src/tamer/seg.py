import numpy as np, cv2
from PIL import Image, ImageDraw
SRC = np.array(Image.open('/mnt/user-data/uploads/c9d51cf9-image.png').convert('RGBA')).astype(np.float32)
op = SRC[..., 3] > 128
px = SRC[..., :3][op]
lab = cv2.cvtColor((SRC[..., :3] / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
lpx = lab[op]
cv2.setRNGSeed(7)
K = 24
_, lb, cen = cv2.kmeans(lpx[::5].copy(), K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.05), 4, cv2.KMEANS_PP_CENTERS)
d = ((lpx[:, None, :] - cen[None]) ** 2).sum(-1); full = d.argmin(1)
L = np.full(op.shape, -1, np.int32); L[op] = full
np.save('srclab.npy', L)
rgbc = np.array([px[full == k].mean(0) for k in range(K)])
np.save('srccen.npy', rgbc)
order = np.argsort(cen[:, 0])
sw = Image.new('RGB', (K * 60, 80), (40, 40, 40)); dd = ImageDraw.Draw(sw)
for i, k in enumerate(order):
    dd.rectangle([i * 60, 0, i * 60 + 55, 55], fill=tuple(int(v) for v in rgbc[k])); dd.text((i * 60 + 4, 60), str(k), fill=(255, 255, 255))
sw.save('sw.png')
# 각 군집을 따로 보여 주는 판
tiles = []
small = cv2.resize(SRC, (281, 351), interpolation=cv2.INTER_AREA)
Ls = cv2.resize(L.astype(np.float32), (281, 351), interpolation=cv2.INTER_NEAREST).astype(int)
sheet = Image.new('RGB', (6 * 285, 4 * 375), (30, 30, 30)); ds = ImageDraw.Draw(sheet)
for i, k in enumerate(order):
    img = np.full((351, 281, 3), 60, np.uint8)
    img[Ls == k] = rgbc[k].astype(np.uint8)
    img[(Ls != k) & (Ls >= 0)] = 110
    sheet.paste(Image.fromarray(img), ((i % 6) * 285, (i // 6) * 375))
    ds.text(((i % 6) * 285 + 4, (i // 6) * 375 + 355), f'{k}: {tuple(int(v) for v in rgbc[k])}', fill=(255, 255, 0))
sheet.save('clusters.png')
