# 얼굴만 원본 그림에서 다시 뽑아 옴: 칸마다 원본 픽셀을 (속눈썹·눈동자·입·피부·머리카락)으로 나눠,
# 작은 생김새(눈동자·속눈썹·입)에 무게를 더 줘 그 칸의 색을 고름. 색은 그 칸 안 원본 픽셀의 평균 → 손으로 찍는 칸 없음
import numpy as np, cv2
from PIL import Image
o = np.array(Image.open('/home/claude/work/elem2/src.png')).astype(np.float32)
rgb = o[..., :3]; al = o[..., 3] / 255.0
X0, Y0, k, OX, OY = 225, 377, 14.1833, 8, 3
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
lum = r*0.3 + g*0.59 + b*0.11
hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
LASH, IRIS, MOUTH, SKIN, HAIR, SHINE = range(6)
cls = np.full(lum.shape, SKIN, np.int32)
h, sat = hsv[..., 0], hsv[..., 1]
cls[(sat > 70) & (h >= 8) & (h < 30)] = HAIR
cls[(lum > 238) & (sat < 25)] = SHINE
cls[(g > r + 6) & (lum < 200)] = IRIS
cls[((h < 7) | (h > 170)) & (sat > 95) & (lum > 80) & (lum < 200)] = MOUTH
cls[lum < 80] = LASH
WEIGHT = {LASH: 1.8, IRIS: 3.5, MOUTH: 3.0, SKIN: 1.0, HAIR: 1.0, SHINE: 0.9}
def cell_color(gx, gy):
    x0 = int(round(X0 + (gx - OX)*k)); x1 = int(round(X0 + (gx + 1 - OX)*k))
    y0 = int(round(Y0 + (gy - OY)*k)); y1 = int(round(Y0 + (gy + 1 - OY)*k))
    c = cls[y0:y1, x0:x1].ravel(); col = rgb[y0:y1, x0:x1].reshape(-1, 3); a = al[y0:y1, x0:x1].ravel() > 0.5
    c = c[a]; col = col[a]
    if len(c) == 0: return None, None
    score = {kk: (c == kk).sum()*w for kk, w in WEIGHT.items()}
    best = max(score, key=score.get)
    return col[c == best].mean(0), best
def patch(fr, box):
    fr = fr.copy(); info = {}
    for gy in range(box[1], box[3] + 1):
        for gx in range(box[0], box[2] + 1):
            if fr[gy, gx, 3] == 0: continue
            col, c = cell_color(gx, gy)
            if col is None: continue
            fr[gy, gx, :3] = np.clip(col, 0, 255); info[(gx, gy)] = c
    return fr, info
if __name__ == '__main__':
    v3 = np.array(Image.open('/home/claude/work/elem3/elementalist_hd.png'))[:, :64]
    box = (29, 17, 39, 22)
    p, info = patch(v3, box)
    Image.fromarray(p).save('patched.png')
    names = 'LIMSH*'
    for gy in range(box[1], box[3] + 1):
        print(gy, ' '.join(names[info[(gx, gy)]] if (gx, gy) in info else '.' for gx in range(box[0], box[2] + 1)))
