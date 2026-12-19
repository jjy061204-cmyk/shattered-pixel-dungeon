# GPT 그림을 게임 안 1배 도트로 줄이는 공용 도구 (12-20)
#  - 검은 바탕(합 < bg_th)은 투명, 칸마다 덮인 비율이 절반 넘으면 칸을 칠함
#  - 칸 색은 칸 가운데 부분에서 가장 흔한 색(비슷한 색끼리 묶음)의 평균 → 팔레트 n색으로 줄임(디더링 없음)
#  - 실루엣 바깥에 1칸 어두운 외곽선 (원작 녹픽던 도트처럼)
import numpy as np
from PIL import Image
from collections import Counter

def pixelize(img, W, H, colors=32, bg_th=30, outline=(42, 20, 24), keep_alpha=None):
    a = np.array(img.convert('RGB')).astype(int)
    h, w, _ = a.shape
    fg = a.sum(2) > bg_th
    out = np.zeros((H, W, 3), np.uint8)
    al = np.zeros((H, W), np.uint8)
    for j in range(H):
        for i in range(W):
            y0, y1 = int(j * h / H), int((j + 1) * h / H); x0, x1 = int(i * w / W), int((i + 1) * w / W)
            m = fg[y0:y1, x0:x1]
            if m.mean() < 0.5: continue
            dy, dx = (y1 - y0) // 5, (x1 - x0) // 5
            blk = a[y0 + dy:y1 - dy, x0 + dx:x1 - dx].reshape(-1, 3)
            mk = fg[y0 + dy:y1 - dy, x0 + dx:x1 - dx].reshape(-1)
            blk = blk[mk] if mk.any() else a[y0:y1, x0:x1].reshape(-1, 3)
            q = blk // 14
            c = Counter(map(tuple, q)).most_common(1)[0][0]
            sel = np.all(q == c, axis=1)
            out[j, i] = blk[sel].mean(0).astype(np.uint8)
            al[j, i] = 255
    im = Image.fromarray(out)
    qimg = im.quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    res = np.dstack([np.array(qimg), al])
    if outline is not None:
        op = al > 0
        pad = np.pad(op, 1)
        ring = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        ring &= ~op
        res[ring] = (*outline, 255)
    return Image.fromarray(res.astype(np.uint8), 'RGBA')
