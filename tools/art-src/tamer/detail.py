import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
from warp3m import build, paint, MATS
from post import big
RING = (16, 10, 18)
def smooth(M, T):
    M2 = M.copy(); T2 = T.copy()
    keep = {MATS.index(n) for n in ('tie', 'glow', 'capsule', 'lens', 'brass', 'line')}
    for _ in range(2):
        Mn = M2.copy()
        for y in range(1, 63):
            for x in range(1, 63):
                if M2[y, x] < 0 or M2[y, x] in keep: continue
                nb = [M2[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)]
                nb = [v for v in nb if v >= 0]
                if sum(1 for v in nb if v == M2[y, x]) <= 1 and len(nb) >= 6:
                    vals, cts = np.unique(nb, return_counts=True)
                    if cts.max() >= 5:
                        j = vals[cts.argmax()]; Mn[y, x] = j
                        ts = [T2[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if M2[y + dy, x + dx] == j]
                        T2[y, x] = np.median(ts)
        M2 = Mn
    # 외톨이 선 점은 지움 (이웃에 선이 하나도 없으면)
    L = M2 == 0
    for y in range(1, 63):
        for x in range(1, 63):
            if L[y, x] and not any(L[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)):
                nb = [M2[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and M2[y + dy, x + dx] > 0]
                if nb:
                    vals, cts = np.unique(nb, return_counts=True); j = vals[cts.argmax()]
                    M2[y, x] = j
                    T2[y, x] = np.median([T2[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if M2[y + dy, x + dx] == j])
    return M2, T2
def outline2(img):
    a = img[..., 3] > 0
    ring = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    edge = a & ~ndi.binary_erosion(a, np.ones((3, 3)))
    o = img.copy()
    o[ring] = RING + (255,)
    o[edge, :3] = RING
    return o
if __name__ == '__main__':
    outs = []
    for th, con in ((0.3, 1.3), (0.35, 1.3), (0.25, 1.35)):
        M, T = build(line_th=th, bx_bot=0.052)
        M, T = smooth(M, T)
        np.save(f'Md_{th}.npy', M); np.save(f'Td_{th}.npy', T)
        img = paint(M, T, con)
        # 선 재질은 아주 어두운 색으로
        img[M == 0, :3] = (28, 16, 24)
        outs.append(outline2(img))
    v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
    W = Image.new('RGBA', (4 * 404, 404), (226, 226, 232, 255))
    for i, f in enumerate([v] + outs): W.alpha_composite(big(f), (i * 404, 0))
    W.save('cmp_detail.png')
