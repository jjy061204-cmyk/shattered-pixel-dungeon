# 정령사 64x64 기본 도트 확정: 꼬마 비율 원본(chibi_src.png) → 경계 보존 흐림 → 줄이기 → 색 24개 → 외톨이 점 정리 → 눈·입 다시 찍기
import numpy as np, cv2
from PIL import Image
import shrink_try as T

F = 64
H = 57
base = T.variant(H, 60, 0.8, 24, 2, 1.25)
# 드레스의 올리브빛 초록을 조금 더 맑은 초록으로
_hsv = cv2.cvtColor(base[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32)
_g = (_hsv[..., 0] >= 24) & (_hsv[..., 0] < 80) & (base[..., 3] > 0) & (_hsv[..., 1] > 60) & (_hsv[..., 2] < 215)
_hsv[..., 0][_g] = np.minimum(_hsv[..., 0][_g] + 13, 80); _hsv[..., 1][_g] = np.minimum(_hsv[..., 1][_g]*1.3, 255)
base[..., :3] = cv2.cvtColor(_hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
LASH = (52, 30, 30); IRIS_D = (58, 92, 34); IRIS = (104, 150, 52); IRIS_L = (156, 196, 86); SHINE = (236, 248, 214)
EYES = {
    # 왼쪽 눈(조금 아래)
    (27, 22): LASH, (28, 22): LASH, (29, 22): LASH, (26, 23): LASH,
    (27, 23): IRIS_D, (28, 23): SHINE, (29, 23): IRIS,
    (27, 24): IRIS, (28, 24): IRIS_L, (29, 24): IRIS_D,
    # 오른쪽 눈(조금 위)
    (34, 20): LASH, (35, 20): LASH, (36, 20): LASH, (37, 21): LASH,
    (34, 21): IRIS_D, (35, 21): SHINE, (36, 21): IRIS,
    (34, 22): IRIS, (35, 22): IRIS_L, (36, 22): IRIS_D,
}
MOUTH = {(32, 26): (112, 40, 52), (33, 26): (112, 40, 52), (34, 26): (112, 40, 52), (33, 27): (232, 120, 134)}
if __name__ == '__main__':
    fr = base.copy()
    for (x, y), c in {**EYES, **MOUTH}.items():
        fr[y, x, :3] = c; fr[y, x, 3] = 255
    Image.fromarray(fr).save('elem64_base.png')
    from PIL import ImageDraw
    crop = Image.fromarray(fr).crop((16, 8, 48, 36))
    bg = Image.new('RGBA', crop.size, (70, 66, 80, 255)); bg.alpha_composite(crop)
    Z = 16; big = bg.resize((crop.size[0]*Z, crop.size[1]*Z), Image.NEAREST); d = ImageDraw.Draw(big)
    for i in range(crop.size[0]): d.text((i*Z+3, 2), str(16+i), fill=(255, 255, 0))
    for j in range(crop.size[1]): d.text((2, j*Z+4), str(8+j), fill=(0, 255, 255))
    big.save('face_zoom.png')
    full = Image.new('RGBA', (F, F), (70, 66, 80, 255)); full.alpha_composite(Image.fromarray(fr))
    s = Image.new('RGBA', (F*8 + F*2, F*8), (70, 66, 80, 255))
    s.paste(full.resize((F*8, F*8), Image.NEAREST), (0, 0)); s.paste(full.resize((F*2, F*2), Image.NEAREST), (F*8, 0))
    s.save('elem64_view.png')
