# GPT 동작 그림을 원본 도트 크기(서 있는 키 49칸)로 줄여 64x64 프레임으로 만듦
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from seg import SRC, keyed, fit

BASE = np.array(Image.open('/home/claude/work/mk/base64.png').convert('RGBA'))
BH = 49      # 원본 서 있는 키
COUNT = {'die': 8, 'read': 5, 'operate': 6}
STAND = {'die': 0, 'read': 0, 'operate': 0}   # 키를 잴 서 있는 프레임


def split(mask, n):
    """세로로 빈 줄을 찾아 n개 프레임으로 나눔 (가까이 붙은 것은 가장 넓은 빈틈에서 자름)"""
    lab, k = ndi.label(mask)
    sizes = ndi.sum(mask, lab, range(1, k + 1))
    big = np.isin(lab, np.where(sizes > 400)[0] + 1)
    cols = big.sum(0) > 0
    xs = np.where(cols)[0]
    # 빈 칸 구간
    gaps = []
    run = None
    for x in range(xs.min(), xs.max() + 1):
        if not cols[x]:
            run = (run[0], x) if run else (x, x)
        else:
            if run:
                gaps.append((run[1] - run[0] + 1, run[0], run[1]))
            run = None
    gaps.sort(reverse=True)
    cuts = sorted([(g[1] + g[2]) // 2 for g in gaps[:n - 1]])
    edges = [xs.min()] + cuts + [xs.max() + 1]
    return [(edges[i], edges[i + 1]) for i in range(n)]


def body_box(m):
    lab, k = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, k + 1))
    keep = np.isin(lab, np.where(sizes > 0.02 * sizes.max())[0] + 1)
    ys, xs = np.where(keep)
    return ys.min(), ys.max(), xs.min(), xs.max(), keep


def downsample(a, m, p):
    """격자 간격 p (원본 한 칸 = p 화소)로 위상을 맞춰 줄임. 칸 안쪽 화소의 중앙값, 절반 넘게 비면 투명"""
    reg = a.astype(float)
    g = reg.copy(); g[~m] = 0
    gx = np.abs(np.diff(g, axis=1)).sum(-1).sum(0)
    gy = np.abs(np.diff(g, axis=0)).sum(-1).sum(1)
    _, _, ox = fit(gx, [p])
    _, _, oy = fit(gy, [p])
    H, W = m.shape
    nx = int((W - ox) / p); ny = int((H - oy) / p)
    out = np.zeros((ny, nx, 4), np.uint8)
    inset = max(1, int(p * 0.2))
    for j in range(ny):
        for i in range(nx):
            x0 = int(round(ox + i * p)); x1 = int(round(ox + (i + 1) * p))
            y0 = int(round(oy + j * p)); y1 = int(round(oy + (j + 1) * p))
            cm = m[y0 + inset:y1 - inset, x0 + inset:x1 - inset]
            if cm.size == 0 or cm.mean() < 0.5:
                continue
            cell = reg[y0 + inset:y1 - inset, x0 + inset:x1 - inset][cm]
            out[j, i, :3] = np.median(cell, axis=0)
            out[j, i, 3] = 255
    return out, (ox, oy)


def run(k):
    a, m = keyed(SRC[k])
    fr = split(m, COUNT[k])
    # 키 재기: 서 있는 프레임의 몸 덩어리 높이 → 한 칸 크기
    s, e = fr[STAND[k]]
    y0, y1, _, _, _ = body_box(m[:, s:e])
    p = (y1 - y0 + 1) / BH
    res = []
    for (s, e) in fr:
        mm = m[:, s:e].copy()
        _, _, _, _, keep = body_box(mm)
        # 작은 반짝이도 남기되 너무 작은 티끌은 뺌
        lab, n = ndi.label(mm)
        sz = ndi.sum(mm, lab, range(1, n + 1))
        mm = np.isin(lab, np.where(sz > p * p * 0.8)[0] + 1)
        o, _ = downsample(a[:, s:e], mm, p)
        res.append(o)
    return res, p


if __name__ == '__main__':
    out = {}
    for k in COUNT:
        res, p = run(k)
        print(k, 'pitch', round(p, 2), [r.shape for r in res])
        import pickle
        pickle.dump(res, open('/home/claude/work/mk/gpt/%s_raw.pkl' % k, 'wb'))
