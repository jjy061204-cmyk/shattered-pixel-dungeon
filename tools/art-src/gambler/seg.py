# 도박사 GPT 그림에서 배경(순수 검정)·떠다니는 카드·초록 기운을 걷어 내고 인물만 남김
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = sys.argv[1] if len(sys.argv) > 1 else 'gambler_gpt.png'
im = np.array(Image.open(SRC).convert('RGB')).astype(int)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
mx = im.max(-1)
# 배경: 거의 순수한 검정. 모서리에서 이어진 것만
dark = mx <= 14
lab, n = ndi.label(dark)
bg_ids = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(bg_ids))
fg = ~bg
fg = ndi.binary_opening(fg, np.ones((3, 3)))
# 가장 큰 덩어리(인물)만 남김 (떠다니는 카드·기운 조각 빼기)
lab2, n2 = ndi.label(fg)
sizes = ndi.sum(fg, lab2, range(1, n2 + 1))
keep = 1 + int(np.argmax(sizes))
body = lab2 == keep
body = ndi.binary_fill_holes(body)
# 인물에 붙은 초록 기운 꼬리(밝은 초록, 옷보다 채도 높음)는 뺌
glow = (G > 120) & (G - R > 60) & (G - B > 60)
body &= ~glow
lab3, n3 = ndi.label(body)
sizes = ndi.sum(body, lab3, range(1, n3 + 1))
body = lab3 == (1 + int(np.argmax(sizes)))
ys, xs = np.where(body)
print('bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'px', body.sum())
out = np.zeros((H, W, 4), np.uint8)
out[..., :3] = im
out[..., 3] = body * 255
Image.fromarray(out).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save('cut.png')
