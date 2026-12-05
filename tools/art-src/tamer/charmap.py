import numpy as np
from PIL import Image
RAMP = np.load('ramps.npy', allow_pickle=True).item()
MATS = ['line', 'hatcloth', 'hatband', 'brass', 'lens', 'hair', 'skin', 'shirt', 'tie', 'coat', 'leather', 'capsule', 'glow', 'boot', 'sock']
CH = {'hatcloth': 'abcd', 'hatband': 'efg', 'brass': 'hij', 'lens': 'kl', 'hair': 'mnop', 'skin': 'qrs', 'shirt': 'tu', 'tie': 'vw',
      'coat': 'ABCD', 'leather': 'EFGH', 'capsule': 'IJK', 'glow': 'LM', 'boot': 'NOPQ', 'sock': 'RS', 'line': 'x'}
COL = {'#': (16, 10, 18)}
for n, cs in CH.items():
    for i, c in enumerate(cs): COL[c] = tuple(int(v) for v in RAMP[n][i])
# 손질용 추가 색 (원본 그림에서 찍어 옴)
COL.update({'Y': (250, 196, 60), 'Z': (184, 110, 40), 'z': (120, 60, 30), 'W': (255, 255, 255), 'V': (198, 120, 92), 'U': (230, 120, 110),
            'T': (50, 28, 36)})
def to_chars(M, T):
    out = []
    for y in range(64):
        row = ''
        for x in range(64):
            m = M[y, x]
            if m < 0: row += '.'; continue
            n = MATS[m]; ramp = RAMP[n]; rl = ramp @ np.array([0.3, 0.59, 0.11])
            t = rl.mean() + (T[y, x] - rl.mean()) * 1.15
            k = int(np.abs(t - rl).argmin())
            row += CH[n][k]
        out.append(row)
    return out
def render(rows, outline=True):
    img = np.zeros((64, 64, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == '.' or c == ' ': continue
            img[y, x, :3] = COL[c]; img[y, x, 3] = 255
    if outline:
        from scipy import ndimage as ndi
        a = img[..., 3] > 0
        rg = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
        img[rg] = (16, 10, 18, 255)
    return img
