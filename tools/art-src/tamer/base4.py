# 테이머 꼬마 도트 v4: GPT 그림을 뱀파이어 비율로 휘어 줄인 그림(warp3)에 얼굴·눈·캡슐·셔츠·넥타이만 또렷하게 손질
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from post import ring, quantize, despeckle, enhance, big
import art
COL = art.COL
raw = np.load('raw_w3.npy')
img = despeckle(quantize(enhance(raw, 0.6, 1.12, 1.08), 30))
M = np.load('M_w3m.npy'); T = np.load('T_w3m.npy')
RAMP = np.load('ramps.npy', allow_pickle=True).item()
MATS = ['line', 'hatcloth', 'hatband', 'brass', 'lens', 'hair', 'skin', 'shirt', 'tie', 'coat', 'leather', 'capsule', 'glow', 'boot', 'sock']
def put(x, y, ch):
    img[y, x, :3] = COL[ch] if isinstance(ch, str) else ch; img[y, x, 3] = 255
def P(y, x, s):
    for i, ch in enumerate(s):
        if ch != ' ': put(x + i, y, ch)
# 셔츠·넥타이를 재질 색으로 또렷하게 (원본 자리 그대로)
for y in range(29, 42):
    for x in range(26, 40):
        m = M[y, x]
        if m < 0 or img[y, x, 3] == 0: continue
        n = MATS[m]
        if n in ('shirt', 'tie'):
            ramp = RAMP[n]; rl = ramp @ np.array([0.3, 0.59, 0.11])
            k = int(np.abs(T[y, x] - rl).argmin())
            img[y, x, :3] = ramp[k]
# 얼굴: 머리카락 색이 아닌 칸은 깨끗한 살빛으로, 눈·볼·입을 다시 찍음
def is_hair(c):
    r, g, b = int(c[0]), int(c[1]), int(c[2])
    return r > 120 and r - b > 70 and g < 150
FACE = {21: (29, 35), 22: (28, 36), 23: (28, 36), 24: (28, 37), 25: (28, 37), 26: (28, 36), 27: (29, 36), 28: (30, 35)}
for y, (x0, x1) in FACE.items():
    for x in range(x0, x1 + 1):
        if img[y, x, 3] and is_hair(img[y, x]) and y <= 22: continue
        put(x, y, 's' if 30 <= x <= 35 and y >= 23 else 'r')
    put(x1, y, 'q' if y >= 24 else 'r')
# 앞머리 끝 (눈썹 위로 뾰족하게)
P(21, 29, 'n'); P(21, 32, 'o'); P(21, 35, 'n'); P(22, 28, 'n')
for y in range(23, 28): put(27, y, 'n')
put(28, 28, 'n'); put(36, 28, 'n')
# 눈 (호박색, 위 속눈썹, 반짝임)
P(22, 28, 'TTTT'); P(22, 33, 'TTTT')
P(23, 29, '565'); P(23, 34, '565')
P(24, 29, '474'); P(24, 34, '474')
put(29, 23, 'W'); put(34, 23, 'W')
P(25, 28, 'U'); P(25, 37, 'U')
put(32, 27, 'Y')
P(28, 31, 'qqq')
# 캡슐 (흰 은빛, 가운데 띠와 푸른 핵) + 감싼 장갑
P(20, 44, 'JKK'); P(21, 43, 'JKKWJ'); P(22, 42, 'IJKKKJI'); P(23, 42, 'xxLMLxx'); P(24, 42, 'IJJMJJI'); P(25, 43, 'IIJII')
P(25, 42, 'F'); P(25, 48, 'F'); P(26, 42, 'FFFFFFE'); P(27, 43, 'GFFFE')
img = ring(img)
Image.fromarray(img).save('base64_v4.png')
v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
W = Image.new('RGBA', (3 * 404, 404), (226, 226, 232, 255))
src = Image.open('/mnt/user-data/uploads/c9d51cf9-image.png').convert('RGBA')
a = np.array(src); yy, xx = np.where(a[..., 3] > 40); src = src.crop((xx.min(), yy.min(), xx.max() + 1, yy.max() + 1))
g = src.resize((int(src.width * 342 / src.height), 342), Image.LANCZOS)
W.alpha_composite(g, (20 + (384 - g.width) // 2, 42)); W.alpha_composite(big(v), (404, 0)); W.alpha_composite(big(img), (808, 0))
W.save('cmp_v4.png')
big(img, 10).save('v4_big.png')
