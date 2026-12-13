# 게임 속 모습 흉내: 64칸 그림을 화면 배율(0.32 × 카메라 확대 약 2.2 = 0.7배)로 부드럽게 줄였다가 크게 보기
import sys, numpy as np
from PIL import Image
def gv(imgs, path, r=0.7, k=6, bg=(48, 44, 40)):
    n = int(round(64 * r)); out = Image.new('RGBA', (len(imgs) * (n * k + 10), n * k * 2 + 10), bg + (255,))
    for i, im in enumerate(imgs):
        im = Image.fromarray(im) if isinstance(im, np.ndarray) else im
        s = im.resize((n, n), Image.BILINEAR)
        out.alpha_composite(s.resize((n * k, n * k), Image.NEAREST), (i * (n * k + 10), 0))
        out.alpha_composite(im.resize((n * k, n * k), Image.NEAREST), (i * (n * k + 10), n * k + 10))
    out.save(path)
