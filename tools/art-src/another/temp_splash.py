# 임시 시작 화면 (12-25): 기사단장·마도사의 GPT 그림이 오기 전까지 — 원작 전사·마법사 그림의 빛깔만 바꿈 → splashes/knight_commander.jpg · magus.jpg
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

def knight():
    a = np.asarray(Image.open(os.path.join(D, 'warrior.jpg')).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; s, v = sat(a); lum = a @ np.array([.3, .59, .11])
    body = mask([[(316, 160), (326, 70), (372, 60), (374, 14), (424, 14), (426, 66), (478, 84), (496, 180), (484, 420), (338, 446), (316, 330)]], 2)
    face = mask([[(376, 34), (424, 34), (424, 92), (376, 92)], [(362, 120), (426, 120), (426, 176), (362, 176)], [(468, 118), (486, 118), (486, 164), (468, 164)]], 3)
    o = a.copy()
    def put(col, w): 
        nonlocal o; o = o * (1 - w[..., None]) + col * w[..., None]
    # 풀빛 털·치마 → 청록
    flask = mask([[(314, 190), (396, 190), (396, 258), (314, 258)]], 3)
    green = body * (1 - face) * (1 - flask) * step(g - b, 4, 16) * step(g - r, -14, -2)
    put(np.stack([lum * .46, lum * .92 + 2, lum * .92 + 6], -1), green * .8)
    # 붉은 띠와 가슴의 인장 → 금빛 (수염은 뺌)
    red = body * (1 - face) * step(r - g, 40, 80) * step(r - b, 40, 80) * np.where(np.arange(450)[:, None] > 96, 1, 0)
    put(np.stack([lum * 2.5 + 20, lum * 1.9 + 8, lum * .7], -1), red)
    # 머리와 수염은 짙게
    hair = mask([[(372, 12), (428, 12), (428, 92), (372, 92)]], 2) * step(r - b, 60, 110) * step(s, .55, .72)
    put(a * np.array([.70, .60, .58]), hair)
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(os.path.join(D, 'knight_commander.jpg'), quality=90)
magus(); knight()
