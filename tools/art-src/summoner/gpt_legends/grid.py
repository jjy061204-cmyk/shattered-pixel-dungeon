# GPT 그림의 실제 칸 경계 찾기 (12-23): 칸 크기가 조금씩 흔들려도 색이 바뀌는 줄을 따라가며 자름 → 원본 칸 하나가 도트 하나
import numpy as np
from PIL import Image
from collections import Counter
import down

def lines(prof, cell, lo, hi, slack=3, pen=0.05):
    """prof = 줄마다 색이 바뀌는 정도. cell 간격 근처로 놓되 바뀜이 큰 자리를 고르는 줄 차례 (동적 계획)"""
    n = len(prof); c = int(round(cell)); steps = range(c - slack, c + slack + 1)
    p = prof / (np.percentile(prof, 97) + 1e-6); p = np.minimum(p, 1.5)
    best = np.full(n, -1e9); prev = np.full(n, -1)
    for i in range(n):
        if i < lo + c: best[i] = p[i]
        for s in steps:
            j = i - s
            if j >= 0 and best[j] > -1e8:
                v = best[j] + p[i] - pen * (s - cell) ** 2 - 0.18
                if v > best[i] and i >= lo + c: best[i] = v; prev[i] = j
    e = hi - c // 2 + int(np.argmax(best[hi - c // 2: min(n, hi + c // 2 + 1)]))
    out = [e]
    while prev[out[-1]] >= 0: out.append(int(prev[out[-1]]))
    return out[::-1]

def load(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    return a, down.is_bg(a)

def native(path, cell=None):
    a, bg = load(path)
    ys, xs = np.where(~bg)
    x0, x1 = np.percentile(xs, 0.02), np.percentile(xs, 99.98)
    y0, y1 = np.percentile(ys, 0.02), np.percentile(ys, 99.98)
    x0, x1, y0, y1 = int(x0), int(x1) + 1, int(y0), int(y1) + 1
    gx = np.minimum(np.abs(a[:, 1:] - a[:, :-1]).sum(2), 160).astype(float); gx[gx < 14] = 0
    gy = np.minimum(np.abs(a[1:] - a[:-1]).sum(2), 160).astype(float); gy[gy < 14] = 0
    px = np.r_[0, gx[y0:y1].sum(0)]; py = np.r_[0, gy[:, x0:x1].sum(1)]
    # 이웃 줄과 합쳐 살짝 번진 경계도 잡음
    sm = lambda p: p + 0.5 * (np.r_[p[1:], 0] + np.r_[0, p[:-1]])
    px, py = sm(px), sm(py)
    if cell is None:
        def per(p):
            q = p - p.mean(); t = np.arange(len(q))
            return max((abs((q * np.exp(-2j * np.pi * t / c)).sum()), c) for c in np.arange(13, 22, .02))[1]
        cell = (per(px), per(py))
    X = lines(px, cell[0], x0 - 2, x1); Y = lines(py, cell[1], y0 - 2, y1)
    W, H = len(X) - 1, len(Y) - 1
    out = np.zeros((H, W, 4), np.uint8)
    for j in range(H):
        for i in range(W):
            xa, xb, ya, yb = X[i], X[i + 1], Y[j], Y[j + 1]
            mx, my = max(2, int((xb - xa) * .22)), max(2, int((yb - ya) * .22))
            blk = a[ya + my:yb - my, xa + mx:xb - mx].reshape(-1, 3); m = ~bg[ya + my:yb - my, xa + mx:xb - mx].reshape(-1)
            if m.mean() < 0.5: continue
            blk = blk[m]; q = blk // 16
            c = Counter(map(tuple, q)).most_common(1)[0][0]
            out[j, i, :3] = np.median(blk[np.abs(q - c).max(1) <= 1], 0); out[j, i, 3] = 255
    return out, X, Y, cell

if __name__ == '__main__':
    import sys
    ims = []
    for n in sys.argv[2:]:
        o, X, Y, c = native(n + '_src.png')
        print(n, o.shape, [round(float(v), 2) for v in c], 'dx', np.bincount(np.diff(X)).nonzero()[0], 'dy', np.bincount(np.diff(Y)).nonzero()[0])
        ims.append(Image.fromarray(o).resize((o.shape[1] * 12, o.shape[0] * 12), 0))
        s = Image.open(n + '_src.png').convert('RGBA').crop((X[0], Y[0], X[-1], Y[-1])).resize(ims[-1].size); ims.append(s)
    W = max(ims[i].width + ims[i + 1].width for i in range(0, len(ims), 2)) + 30
    H = sum(im.height + 10 for im in ims[::2])
    c = Image.new('RGBA', (W, H), (62, 58, 72, 255)); y = 0
    for i in range(0, len(ims), 2):
        c.alpha_composite(ims[i], (5, y)); c.alpha_composite(ims[i + 1], (ims[i].width + 20, y)); y += ims[i].height + 10
    c.save(sys.argv[1])
