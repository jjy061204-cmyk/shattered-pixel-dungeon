# 원본을 그대로 줄인 도트(f60) 위에 눈·입만 원본 모양대로 살짝 손질하고, 바깥 테두리를 한 칸으로 정리
import numpy as np, cv2
from PIL import Image
fr = np.array(Image.open('f60.png'))
LASH = (44, 18, 28); IRIS_D = (44, 96, 60); IRIS = (82, 146, 92); IRIS_L = (156, 212, 150)
MOUTH = (192, 76, 94); MOUTH_L = (234, 150, 160)
P = {
    (30, 18): LASH, (31, 18): LASH, (32, 18): LASH,
    (29, 19): LASH, (30, 19): IRIS_L, (31, 19): IRIS, (32, 19): IRIS_D,
    (30, 20): IRIS, (31, 20): IRIS_D,
    (36, 17): LASH, (37, 17): LASH, (38, 17): LASH,
    (36, 18): IRIS_L, (37, 18): IRIS, (38, 18): IRIS_D, (39, 18): LASH,
    (36, 19): IRIS, (37, 19): IRIS_D,
    (35, 22): MOUTH, (36, 22): MOUTH_L,
}
for (x, y), c in P.items():
    fr[y, x, :3] = c; fr[y, x, 3] = 255
print('skin', fr[20, 34, :3], fr[21, 33, :3], fr[20, 33, :3])
a = fr[..., 3] > 0
lum = fr[..., 0]*0.3 + fr[..., 1]*0.59 + fr[..., 2]*0.11
edge = a & (cv2.erode(a.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) == 0)
fr[edge & (lum < 62)] = 0
Image.fromarray(fr).save('elem64_base.png')
a = fr[..., 3] > 0
ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
v = fr.copy(); v[ring] = (16, 10, 18, 255)
bg = Image.new('RGBA', (64, 64), (70, 66, 80, 255)); bg.alpha_composite(Image.fromarray(v))
s = Image.new('RGBA', (640 + 138, 640), (70, 66, 80, 255)); s.paste(bg.resize((640, 640), Image.NEAREST), (0, 0))
s.paste(bg.resize((128, 128), Image.NEAREST), (650, 0)); s.paste(bg, (650, 140)); s.save('base_view.png')
