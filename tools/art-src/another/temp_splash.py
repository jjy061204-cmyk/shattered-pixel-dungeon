# 임시 시작 화면 (12-25): 마도사의 GPT 그림이 오기 전까지 — 원작 마법사 그림의 빛깔만 바꿈 → splashes/magus.jpg (기사단장은 knight_splash.py)
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes')
S = 800
def mask(polys, blur=3):
    m = Image.new('L', (800, 450), 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon(p, fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(float) / 255
def sat(a):
    mx, mn = a.max(-1), a.min(-1); return (mx - mn) / np.maximum(mx, 1), mx / 255
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)

def magus():
    a = np.asarray(Image.open(os.path.join(D, 'mage.jpg')).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # 주황 불길 → 푸른 마력, 붉은 로브 → 감청: 빨강과 파랑을 맞바꾸고 초록을 조금 올림
    sw = np.stack([b * .92 + g * .06, g * .78 + r * .20, r * .96 + g * .06], -1)
    s, v = sat(a)
    body = mask([[(268, 360), (330, 120), (368, 60), (372, 18), (416, 18), (420, 66), (470, 110), (512, 96), (516, 440), (326, 440)]], 2)
    skin = mask([[(368, 16), (420, 16), (420, 78), (398, 92), (372, 78)], [(274, 140), (316, 140), (316, 182), (274, 182)], [(482, 104), (512, 104), (512, 144), (482, 144)]], 3)
    leather = mask([[(326, 392), (486, 392), (486, 436), (326, 436)], [(412, 188), (464, 188), (464, 242), (412, 242)]], 3)
    w = (1 - body) + body * step(s, .42, .66)
    w = w * (1 - skin * (1 - step(s, .74, .86))) * (1 - leather * (1 - step(s, .62, .78)))
    o = a * (1 - w[..., None]) + sw * w[..., None]
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(os.path.join(D, 'magus.jpg'), quality=90)

magus()
