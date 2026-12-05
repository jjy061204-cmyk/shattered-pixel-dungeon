# 자동으로 줄인 도트(auto64.png) 위에 얼굴·눈·입·보석을 원본 모양대로 다시 찍음
import numpy as np, cv2
from PIL import Image

F = 64
SKIN = (252, 236, 228); SKIN_S = (240, 206, 198); BLUSH = (244, 176, 178)
LASH = (46, 18, 30); LASH2 = (92, 46, 50)
IRIS_D = (34, 92, 58); IRIS = (70, 150, 90); IRIS_L = (130, 196, 120); SHINE = (240, 255, 236)
MOUTH = (176, 52, 70); MOUTH_L = (236, 120, 136)
GEM_L = (150, 246, 180); GEM = (40, 180, 104); GEM_D = (18, 108, 66); GOLD = (236, 196, 96); GOLD_D = (176, 126, 52)

SKIN_ROWS = {17: (30, 35), 18: (28, 38), 19: (28, 39), 20: (28, 39), 21: (28, 39), 22: (29, 38), 23: (31, 36)}
EYES = {
    # 왼쪽 눈: 위 속눈썹 4칸 + 바깥 꼬리, 3x2 눈동자
    (28, 18): LASH, (29, 18): LASH, (30, 18): LASH, (31, 18): LASH, (28, 19): LASH,
    (29, 19): IRIS_D, (30, 19): SHINE, (31, 19): IRIS,
    (29, 20): IRIS, (30, 20): IRIS_L, (31, 20): IRIS_D,
    # 오른쪽 눈(얼굴이 기울어 한 칸 위)
    (36, 17): LASH, (37, 17): LASH, (38, 17): LASH, (39, 17): LASH, (39, 18): LASH,
    (36, 18): IRIS_D, (37, 18): SHINE, (38, 18): IRIS,
    (36, 19): IRIS, (37, 19): IRIS_L, (38, 19): IRIS_D,
}
FACE_EXTRA = {
    (31, 21): BLUSH, (32, 21): BLUSH, (38, 20): BLUSH, (39, 20): BLUSH,
    (34, 21): MOUTH, (35, 21): MOUTH, (35, 22): MOUTH_L,
    (28, 21): SKIN_S, (29, 22): SKIN_S, (38, 22): SKIN_S, (39, 21): SKIN_S,
}
GEMS = [(23, 8), (40, 8), (35, 25), (36, 32), (23, 41), (44, 40)]

def gem(fr, x, y):
    P = {(x, y): GEM_L, (x + 1, y): GEM, (x, y + 1): GEM, (x + 1, y + 1): GEM_D,
         (x - 1, y): GOLD, (x + 2, y + 1): GOLD_D, (x + 1, y - 1): GOLD, (x, y + 2): GOLD_D}
    for (X, Y), c in P.items():
        if fr[Y, X, 3]: fr[Y, X, :3] = c

def retouch(fr):
    for y, (a, b) in SKIN_ROWS.items():
        for x in range(a, b + 1):
            fr[y, x, :3] = SKIN; fr[y, x, 3] = 255
    for (x, y), c in {**FACE_EXTRA, **EYES}.items():
        fr[y, x, :3] = c; fr[y, x, 3] = 255
    for (x, y) in GEMS: gem(fr, x, y)
    return fr

if __name__ == '__main__':
    fr = np.array(Image.open('auto64.png'))
    fr = retouch(fr)
    Image.fromarray(fr).save('elem64_base.png')
    from PIL import ImageDraw
    a = fr[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    v = fr.copy(); v[ring] = (16, 10, 18, 255)
    bg = Image.new('RGBA', (F, F), (70, 66, 80, 255)); bg.alpha_composite(Image.fromarray(v))
    Z = 10; big = bg.resize((640, 640), Image.NEAREST); d = ImageDraw.Draw(big)
    for i in range(0, 64, 4):
        d.text((i * Z + 2, 1), str(i), fill=(255, 255, 0)); d.text((1, i * Z + 2), str(i), fill=(0, 255, 255))
    s = Image.new('RGBA', (640 + 138, 640), (70, 66, 80, 255)); s.paste(big, (0, 0)); s.paste(bg.resize((128, 128), Image.NEAREST), (650, 0))
    s.paste(bg, (650, 140))
    s.save('base_view.png')
