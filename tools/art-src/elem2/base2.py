# 정령사 64x64 기본 도트 v2
#  1) 새 꼬마 도트 그림을 키 60칸으로 줄이되, 색은 원본 팔레트로 정리하고
#  2) 원본의 짙은 선(외곽선·드릴 머리 소용돌이 사이 선·옷 주름)은 칸마다 따로 세어 끊기지 않게 살림
#  3) 눈·입·보석은 원본 모양대로 한 칸씩 다시 찍음
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

F = 64; H = 60
import sys
im = np.array(Image.open(sys.argv[1] if len(sys.argv) > 1 else 'src.png')).astype(np.float32)
rgb, al = im[..., :3], im[..., 3] / 255.0
ys, xs = np.where(al > 0.5)
Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rgb = rgb[Y0:Y1, X0:X1]; al = al[Y0:Y1, X0:X1]
k = rgb.shape[0] / H; W = int(round(rgb.shape[1] / k))
_o = np.array(Image.open('src.png')).astype(np.float32)[Y0:Y1, X0:X1, :3]
lum = _o[..., 0] * 0.3 + _o[..., 1] * 0.59 + _o[..., 2] * 0.11   # 선은 원본에서 찾음
dark = (lum < 78) & (al > 0.5)

pm = cv2.resize(rgb * al[..., None], (W, H), interpolation=cv2.INTER_AREA)
a2 = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)
c = pm / np.maximum(a2[..., None], 1e-3)
# 어두운 선을 뺀 나머지 색의 평균 (선이 섞여 칙칙해지지 않게)
light = (~dark) & (al > 0.5)
pl = cv2.resize(rgb * light[..., None], (W, H), interpolation=cv2.INTER_AREA)
fl = cv2.resize(light.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
cl = np.where(fl[..., None] > 0.05, pl / np.maximum(fl[..., None], 1e-3), c)
fd = cv2.resize(dark.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
pd = cv2.resize(_o * dark[..., None], (W, H), interpolation=cv2.INTER_AREA)
cd = pd / np.maximum(fd[..., None], 1e-3)
m = a2 > 0.42

np.save('cont.npy', cl); np.save('mask.npy', m); np.save('fd.npy', fd); np.save('cd.npy', cd)
base = cl.copy()
blur = cv2.GaussianBlur(base, (0, 0), 0.7); base = np.clip(base + 0.45 * (base - blur), 0, 255)
# 채도 살짝
g = base.mean(-1, keepdims=True); base = np.clip(g + (base - g) * 1.12, 0, 255)

# 원본 팔레트(밝은 색)로 맞춤
src_light = rgb[light][::5].astype(np.float32)
cv2.setRNGSeed(3)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
_, _, PAL = cv2.kmeans(src_light, 30, None, crit, 4, cv2.KMEANS_PP_CENTERS)
g2 = PAL.mean(-1, keepdims=True); PAL = np.clip(g2 + (PAL - g2) * 1.12, 0, 255)
def snap(cols):
    d = ((cols[:, None, :] - PAL[None]) ** 2).sum(-1)
    return PAL[d.argmin(1)]
out = np.zeros((H, W, 3), np.float32)
out[m] = snap(base[m])

# 짙은 선
LINE_T = 0.30
line = m & (fd > LINE_T)
lc = cd.copy()
lc = np.clip(lc * 0.85, 0, 255)
out[line] = lc[line]

# 외톨이 점 정리 (얼굴 둘레는 남김)
def key(v): return tuple(int(x) for x in v)
face = np.zeros((H, W), bool); face[int(H*0.24):int(H*0.40), int(W*0.33):int(W*0.70)] = True
for _ in range(1):
    o2 = out.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not m[y, x] or face[y, x] or line[y, x]: continue
            nb = [key(out[y + dy, x + dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx] and not line[y + dy, x + dx]]
            if len(nb) < 3 or key(out[y, x]) in nb: continue
            vals = {}
            for v in nb: vals[v] = vals.get(v, 0) + 1
            best = max(vals, key=vals.get)
            if vals[best] >= 3: o2[y, x] = best
    out = o2

fr = np.zeros((F, F, 4), np.uint8)
ox, oy = (F - W) // 2, F - 1 - H
fr[oy:oy + H, ox:ox + W, :3] = np.clip(out, 0, 255); fr[oy:oy + H, ox:ox + W, 3] = np.where(m, 255, 0)
np.save('geom.npy', np.array([ox, oy, k, X0, Y0]))
Image.fromarray(fr).save('auto64.png')
print('size', W, H, 'offset', ox, oy, 'k', k)
