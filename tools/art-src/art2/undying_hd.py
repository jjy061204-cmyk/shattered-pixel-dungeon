# 불멸의 피: 영웅 그림 전체(머리 포함)를 감싸는 붉은빛 껍데기 (영웅 그림과 같은 64x64 칸·같은 순서)
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
F = 64
HI, MID, LO, FILL = (255, 112, 120), (226, 46, 68), (150, 20, 46), (220, 40, 60)
L = np.array([-0.6, -0.8]); L /= np.linalg.norm(L)
def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + 0.5
def frame(fr):
    a = fr[..., 3] > 0
    out = np.zeros((F, F, 4), np.float32)
    if a.sum() < 30: return out
    d1 = binary_dilation(a, disk(1)); d3 = binary_dilation(a, disk(3))
    rim = d3 & ~d1
    g = gaussian_filter(d3.astype(np.float32), 1.5); gy, gx = np.gradient(g)
    n = np.dstack([-gx, -gy]); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6
    lit = n @ L
    for m, col, al in ((rim & (lit > 0.35), HI, 225), (rim & (lit <= 0.35) & (lit > -0.35), MID, 205), (rim & (lit <= -0.35), LO, 195)):
        out[m, :3] = col; out[m, 3] = al
    body = d1 & (out[..., 3] == 0)
    out[body, :3] = FILL; out[body, 3] = 46
    return out
for name in ('collector', 'vampire'):
    sh = np.array(Image.open(A + name + '_hd.png').convert('RGBA'))
    res = np.zeros_like(sh)
    for k in range(sh.shape[1] // F):
        res[:, k * F:(k + 1) * F] = np.clip(frame(sh[:, k * F:(k + 1) * F]), 0, 255).astype(np.uint8)
    Image.fromarray(res, 'RGBA').save(A + name + '_undying.png')
pv = Image.new('RGBA', (64 * 4, 64), (52, 48, 60, 255))
sh = Image.open(A + 'vampire_hd.png').convert('RGBA'); un = Image.open(A + 'vampire_undying.png').convert('RGBA')
for k, f in enumerate([0, 8, 12, 22]):
    pv.alpha_composite(sh.crop((f * 64, 0, f * 64 + 64, 64)), (k * 64, 0)); pv.alpha_composite(un.crop((f * 64, 0, f * 64 + 64, 64)), (k * 64, 0))
pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save('undying_pv.png')
