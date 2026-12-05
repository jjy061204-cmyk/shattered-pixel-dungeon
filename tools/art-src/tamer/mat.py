# 재질(모자 천·모자 띠·놋쇠·렌즈·머리카락·피부·셔츠·넥타이·코트·가죽·캡슐·빛·장화·양말)별로 원본을 나눠 줄이고,
# 재질마다 원본에서 뽑은 3~4단 색으로 다시 칠함 (색이 섞여 흙빛 얼룩이 되는 것을 막음)
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
import chibi
from chibi import lin, H0, W0
SRC0 = chibi.SRC
op = chibi.A > 0.5
YY, XX = np.mgrid[0:H0, 0:W0]
rgb = SRC0[..., :3].copy()
_, (iy, ix) = ndi.distance_transform_edt(~op, return_indices=True)
med = cv2.medianBlur(np.ascontiguousarray(rgb[iy, ix].astype(np.uint8)), 5).astype(np.float64)
R, G, B = med[..., 0], med[..., 1], med[..., 2]
hsv = cv2.cvtColor((med / 255).astype(np.float32), cv2.COLOR_RGB2HSV)
Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
Lum = 0.3 * R + 0.59 * G + 0.11 * B
MATS = ['line', 'hatcloth', 'hatband', 'brass', 'lens', 'hair', 'skin', 'shirt', 'tie', 'coat', 'leather', 'capsule', 'glow', 'boot', 'sock']
M = {n: i for i, n in enumerate(MATS)}
mat = np.full((H0, W0), -1, np.int32)
HAND = (XX >= 700) & (XX <= 850) & (YY >= 325) & (YY <= 490)
orange = ((R > 170) & (G > 60) & (G < 175) & (B < 130) & (R - B > 85)) | ((R > 110) & (R - G > 55) & (R - B > 60) & (G < 110))
hairzone = (YY < 450) & ~HAND & ~((YY > 395) & (XX > 540) & (XX < 680))
dark = Lum < 42
brass = (Hh > 18) & (Hh < 48) & (Ss > 0.38) & (Vv > 0.45) & ~orange
blue = (B > R + 25) & (B > 120)
light = Lum > 150
def setm(cond, name):
    sel = cond & op & (mat < 0); mat[sel] = M[name]
setm(dark & ~((YY < 255) & (XX > 600) & (XX < 760) & (YY > 120)), 'line')
setm(blue, 'glow')
setm(HAND & (Lum > 130) & (Ss < 0.25), 'capsule')
setm(orange & (YY < 235) & (XX > 600) & (XX < 780), 'brass')
setm(orange & (YY < 205), 'brass')
setm(orange & hairzone, 'hair')
# 모자 (y<255): 렌즈·놋쇠·띠·천
hat = (YY < 262) & ~orange
setm(hat & (Lum < 50), 'lens')
setm(hat & brass, 'brass')
setm(hat & (Lum < 110), 'hatband')
setm(hat, 'hatcloth')
# 얼굴·허벅지·손 살갗
face = (YY >= 240) & (YY < 400) & (XX > 470) & (XX < 720)
thigh = (YY >= 760) & (YY < 1010) & (XX > 520) & (XX < 700)
skinc = (R > 200) & (G > 150) & (B > 140) & (R - B < 80) & (R - G < 70) & (R - G > 8)
setm(face & (Lum > 120), 'skin')
setm(thigh & skinc, 'skin')
setm(((XX > 690) & (XX < 760) & (YY > 500) & (YY < 600)) & skinc, 'skin')
setm((XX > 560) & (XX < 650) & (YY > 395) & (YY < 545) & (R > 110) & (R - G > 50) & (R - B > 40) & (G < 90), 'tie')
setm((XX > 540) & (XX < 710) & (YY > 385) & (YY < 615) & light & (Ss < 0.22), 'shirt')
setm(brass, 'brass')
boots = (YY >= 1040)
setm(boots & (Lum < 60), 'line')
setm(boots & (Ss < 0.3) & (Lum < 95) & (YY < 1110), 'sock')
setm(boots, 'boot')
setm((YY >= 990) & (YY < 1110) & (Lum < 90), 'sock')
setm((Lum > 96) & (Ss < 0.55), 'coat')
setm(op, 'leather')
np.save('mat_src.npy', mat)
# 재질별 원본 색 단계 (밝기순)
RAMP = {}
NT = {'line': 1, 'hatcloth': 4, 'hatband': 3, 'brass': 3, 'lens': 2, 'hair': 4, 'skin': 3, 'shirt': 2, 'tie': 2, 'coat': 5, 'leather': 4, 'capsule': 3, 'glow': 2, 'boot': 4, 'sock': 2}
for n in MATS:
    px = SRC0[..., :3][(mat == M[n])].astype(np.float32)
    k = NT[n]
    if len(px) < k * 5: RAMP[n] = np.array([[20, 12, 20]] * k, float); continue
    cv2.setRNGSeed(11)
    _, lb, cen = cv2.kmeans(px[::3].copy(), k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 80, 0.1), 4, cv2.KMEANS_PP_CENTERS)
    l = cen @ np.array([0.3, 0.59, 0.11])
    RAMP[n] = cen[np.argsort(l)]
np.save('ramps.npy', RAMP, allow_pickle=True)
# 원본 재질 지도 미리보기
prev = np.zeros((H0, W0, 3), np.uint8)
colors = [(15, 8, 12), (230, 210, 180), (90, 60, 50), (230, 170, 40), (40, 40, 60), (250, 120, 50), (255, 200, 190), (250, 250, 250), (200, 30, 40), (200, 170, 130), (110, 70, 55), (200, 200, 220), (60, 160, 255), (150, 95, 60), (70, 60, 80)]
for i, c in enumerate(colors): prev[mat == i] = c
Image.fromarray(prev).resize((W0 // 2, H0 // 2), Image.NEAREST).save('mat_src2.png')
for n in MATS: print(n, (mat == M[n]).sum(), [tuple(int(v) for v in c) for c in RAMP[n]])
