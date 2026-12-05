# 받은 도트 그림(확대 스크린샷, JPEG)에서 원래 도트 칸을 되살림: 칸마다 가운데 부분의 중앙값 색
import numpy as np, cv2
from PIL import Image
im = np.array(Image.open('ref.jpg').convert('RGB')).astype(float)
S = 17.68; OX = 40 + 8.6; OY = 600 + 6.0
BG = np.array([61, 59, 72.0])
nx = int((905 - OX) / S) + 1; ny = int((1680 - OY) / S) + 1
cells = np.zeros((ny, nx, 3)); alpha = np.zeros((ny, nx), bool)
for j in range(ny):
    for i in range(nx):
        x0 = OX + i * S; y0 = OY + j * S
        blk = im[int(y0 + S * 0.28):int(y0 + S * 0.72), int(x0 + S * 0.28):int(x0 + S * 0.72)].reshape(-1, 3)
        if len(blk) == 0: continue
        c = np.median(blk, 0)
        cells[j, i] = c
        alpha[j, i] = np.abs(c - BG).sum() > 28
ys, xs = np.where(alpha)
cells = cells[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; alpha = alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
print('native', cells.shape[1], 'x', cells.shape[0])
np.save('cells.npy', cells); np.save('alpha.npy', alpha)
out = np.zeros(cells.shape[:2] + (4,), np.uint8); out[..., :3] = np.clip(cells, 0, 255); out[..., 3] = alpha * 255
Image.fromarray(out).save('native_raw.png')
bg = Image.new('RGBA', (out.shape[1], out.shape[0]), (61, 59, 72, 255)); bg.alpha_composite(Image.fromarray(out))
bg.resize((out.shape[1] * 10, out.shape[0] * 10), Image.NEAREST).save('native_raw_big.png')
