# 받은 도트 그림(확대 스크린샷)에서 원래 도트 칸을 그대로 되살림 (줄이거나 늘이지 않음)
import numpy as np
from PIL import Image
im = np.array(Image.open('ref.jpg').convert('RGB')).astype(float)
S = 17.68; OX = 40 + 9.5; OY = 600 + 7.0
BG = np.array([61, 59, 72.0])
nx = int((920 - OX) / S) + 2; ny = int((1700 - OY) / S) + 2
OX -= S; OY -= S   # 한 칸 여유
cells = np.zeros((ny, nx, 3)); alpha = np.zeros((ny, nx), bool)
for j in range(ny):
    for i in range(nx):
        x0 = OX + i*S; y0 = OY + j*S
        blk = im[int(y0 + S*0.3):int(y0 + S*0.7), int(x0 + S*0.3):int(x0 + S*0.7)].reshape(-1, 3)
        if len(blk) == 0: continue
        c = np.median(blk, 0); cells[j, i] = c
        alpha[j, i] = np.abs(c - BG).sum() > 30
ys, xs = np.where(alpha)
cells = cells[ys.min():ys.max()+1, xs.min():xs.max()+1]; alpha = alpha[ys.min():ys.max()+1, xs.min():xs.max()+1]
np.save('cells.npy', cells); np.save('alpha.npy', alpha)
print('native', cells.shape[1], 'x', cells.shape[0], 'origin cell', xs.min(), ys.min())
np.save('grid.npy', np.array([S, OX + xs.min()*S, OY + ys.min()*S]))
