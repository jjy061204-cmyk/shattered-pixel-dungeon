# 고룡 보스: GPT 디자인 시트(gpt_src.png)에서 세 자세를 오려 정밀 도트 크기로 줄임
#  - 배경(옅은 회색)은 테두리에서 번지는 칸만 지움 → 몸 안의 밝은 칸은 그대로
#  - 원본 도트 한 칸이 약 5px → S(0.4)배로 줄이면 원본 한 칸이 2칸 (게임 안에서는 1/3배로 그림)
#  - 색은 몸만 평균내고(회색 번짐 없음), 마지막에 팔레트로 묶어 도트 느낌을 살림
import os, sys
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
S = 0.4
BG = np.array([200, 201, 203])

def load():
    return np.asarray(Image.open(os.path.join(HERE, 'gpt_src.png')).convert('RGB')).astype(np.int16)

def fg_mask(a):
    d = np.abs(a - BG).sum(2)
    bgish = (d <= 26).astype(np.uint8)
    # 테두리와 이어진 배경만 배경
    n, lab = cv2.connectedComponents(bgish, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    bg = np.isin(lab, list(border)) & (bgish > 0)
    # 몸에 둘러싸인 배경 구멍(날개 밑·다리 사이)도 지움: 배경색에 아주 가깝고 어느 정도 큰 덩어리
    strict = (d <= 14).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(strict, connectivity=4)
    holes = np.zeros(n2, bool)
    for i in range(1, n2):
        if st2[i][4] >= 60: holes[i] = True
    hole = holes[lab2]
    # 구멍 둘레의 섞인 칸까지
    hole = cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (bgish > 0)
    bg |= hole
    return (~bg).astype(np.uint8)

# 자세별 잘라낼 곳 (원본 좌표) — 주인공(작은 사람)은 빼고
POSES = {
    'stand':  (12, 120, 962, 940),
    'inhale': (970, 45, 1520, 490),
    'breath': (980, 530, 1460, 970),   # 오른쪽 큰 불덩이는 빼고 (불길은 게임 안 효과로)
}
# 작은 두 자세는 시트에서 더 작게 그려져 있어서 크게 뽑아 서 있는 자세와 몸 크기를 맞춤
SCALE = {'stand': 1.0, 'inhale': 1.85, 'breath': 1.95}
HERO_BOX = (515, 850, 570, 915)

def cut(a, m, box, k=1.0):
    x0, y0, x1, y1 = box
    S_ = S * k
    c = a[y0:y1, x0:x1].astype(np.float32)
    mm = m[y0:y1, x0:x1].astype(np.float32)
    w = int(round((x1 - x0) * S_)); h = int(round((y1 - y0) * S_))
    num = cv2.resize(c * mm[..., None], (w, h), interpolation=cv2.INTER_AREA)
    den = cv2.resize(mm, (w, h), interpolation=cv2.INTER_AREA)
    rgb = num / np.maximum(den[..., None], 1e-4)
    alpha = den >= 0.5
    return np.clip(rgb, 0, 255).astype(np.uint8), alpha

def quantize(imgs, K=64):
    px = np.concatenate([im[al] for im, al in imgs]).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    cv2.setRNGSeed(7)
    _, lab, cen = cv2.kmeans(px, K, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cen = cen.astype(np.float32)
    out = []
    for im, al in imgs:
        f = im.reshape(-1, 3).astype(np.float32)
        d = ((f[:, None, :] - cen[None]) ** 2).sum(2)
        q = cen[d.argmin(1)].reshape(im.shape).astype(np.uint8)
        out.append((q, al))
    return out, cen.astype(np.uint8)

def dehalo(im, al):
    # 바깥 테두리 칸 가운데 회색빛으로 밝은 칸(배경이 섞인 칸)은 어두운 외곽선 빛깔로
    im = im.copy()
    a = al.astype(np.uint8)
    edge = (a > 0) & (cv2.erode(a, np.ones((3, 3), np.uint8)) == 0)
    f = im.astype(int)
    lum = f.mean(2); sat = f.max(2) - f.min(2)
    bad = edge & (lum > 105) & (sat < 60)
    im[bad] = (46, 16, 16)
    return im, al

def main():
    a = load()
    m = fg_mask(a)
    x0, y0, x1, y1 = HERO_BOX
    m[y0:y1, x0:x1] = 0
    # 큰 덩어리만 (자세마다 작은 불꽃 조각은 남김)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        if st[i][4] >= 40: keep[i] = True
    m = keep[lab].astype(np.uint8)
    imgs = [cut(a, m, POSES[k], SCALE[k]) for k in POSES]
    q, pal = quantize(imgs)
    q = [dehalo(im, al) for im, al in q]
    for k, (im, al) in zip(POSES, q):
        rgba = np.dstack([im, (al * 255).astype(np.uint8)])
        Image.fromarray(rgba, 'RGBA').save(os.path.join(sys.argv[1] if len(sys.argv) > 1 else HERE, 'pose_%s.png' % k))
    np.save(os.path.join(sys.argv[1] if len(sys.argv) > 1 else HERE, 'palette.npy'), pal)
    print('palette', len(pal), [im.shape for im, _ in q])

if __name__ == '__main__':
    main()
