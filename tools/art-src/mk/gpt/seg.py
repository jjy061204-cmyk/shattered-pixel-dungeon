# GPT로 받은 동작 띠 그림: 자홍 배경을 빼고 프레임을 나눈 뒤, 도트 격자(한 칸 크기)를 찾음
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = {'die': '/mnt/user-data/uploads/d0064308-image.png',
       'read': '/mnt/user-data/uploads/93afbb18-image.png',
       'operate': '/mnt/user-data/uploads/789bc8e7-image.png'}


def keyed(path):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = (r > 170) & (b > 170) & (g < 110) & (np.abs(r - b) < 90)
    return a, ~bg


def frames(mask, gap=12, min_w=40):
    cols = mask.sum(0) > 0
    runs = []
    x = 0
    W = len(cols)
    while x < W:
        if cols[x]:
            s = x
            while x < W and cols[x:x + gap].any():
                x += 1
            runs.append((s, x))
        x += 1
    return [(s, e) for s, e in runs if e - s >= min_w]


def fit(g, prange):
    best = None
    for p in prange:
        for o in np.arange(0, p, 0.25):
            pos = np.round(o + np.arange(0, len(g) / p) * p).astype(int) - 1
            pos = pos[(pos >= 0) & (pos < len(g))]
            m = np.zeros(len(g), bool); m[pos] = True; m2 = m | np.roll(m, 1)
            sc = g[m2].mean() / max(1e-6, g[~m2].mean())
            if best is None or sc > best[0]:
                best = (sc, p, o)
    return best


if __name__ == '__main__':
    info = {}
    for k, p in SRC.items():
        a, m = keyed(p)
        fr = frames(m)
        ys = np.where(m.any(1))[0]
        print(k, a.shape, 'frames', len(fr), fr, 'y', ys.min(), ys.max())
        # 격자 크기: 첫 프레임에서
        s, e = fr[0]
        reg = a[:, s:e]
        mm = m[:, s:e]
        yy = np.where(mm.any(1))[0]
        reg = reg[yy.min():yy.max() + 1].astype(float)
        gx = np.abs(np.diff(reg, axis=1)).sum(-1).sum(0)
        gy = np.abs(np.diff(reg, axis=0)).sum(-1).sum(1)
        bx = fit(gx, np.arange(3.0, 12.0, 0.05))
        by = fit(gy, np.arange(3.0, 12.0, 0.05))
        print('  grid', bx, by, 'frame h', yy.max() - yy.min() + 1, 'w', e - s)
        info[k] = dict(frames=fr, gx=bx[1], gy=by[1])
    json.dump(info, open('/home/claude/work/mk/gpt/info.json', 'w'))
