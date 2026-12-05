# 테이머 꼬마 도트 v7: GPT 그림을 뱀파이어 비율로 4배 크기에서 휘어 옮긴 뒤, 4x4 칸마다 '가장 대표적인 원본 색'을 골라 줄이고
# 명암 곡선으로 밝고 어두운 차이를 키움 (뱀파이어처럼 촘촘한 디테일 + 또렷한 명암). 눈·캡슐만 손질
import numpy as np
from PIL import Image
from post import ring, big
import art
COL = art.COL
img = np.load('t7.npy').copy()
def put(x, y, ch):
    img[y, x, :3] = COL[ch] if isinstance(ch, str) else ch; img[y, x, 3] = 255
def P(y, x, s):
    for i, ch in enumerate(s):
        if ch != ' ': put(x + i, y, ch)
def is_hair(c):
    r, g, b = int(c[0]), int(c[1]), int(c[2])
    return r > 150 and r - b > 90 and g < 170
# 얼굴 살빛 정리 (머리카락 칸은 그대로)
FACE = {23: (28, 35), 24: (28, 35), 25: (28, 35), 26: (28, 35), 27: (29, 35), 28: (30, 34)}
for y, (x0, x1) in FACE.items():
    for x in range(x0, x1 + 1):
        if img[y, x, 3] and is_hair(img[y, x]) and (x <= 28 or x >= 35): continue
        put(x, y, 's' if 29 <= x <= 33 else 'r')
# 눈: 위 속눈썹(눈꼬리 바깥으로 한 칸) + 3x2 호박색 홍채 + 반짝임
P(23, 27, 'TTTT'); P(23, 33, 'TTTT')
P(24, 28, '565'); P(24, 33, '565')
P(25, 28, '474'); P(25, 33, '474')
put(28, 24, 'W'); put(33, 24, 'W')
put(27, 26, 'U'); put(36, 26, 'U')
put(31, 27, 'U')
# 고글 두 알과 왼쪽 마름모 장식을 또렷하게 (GPT 그림 자리 그대로)
def lens(cx, cy):
    P(cy - 2, cx - 1, '232')
    P(cy - 1, cx - 2, '2kl82')
    P(cy, cx - 2, '3kkk2')
    P(cy + 1, cx - 2, '2kkl1')
    P(cy + 2, cx - 1, '121')
lens(32, 12); lens(37, 10)
P(11, 23, '2'); P(12, 22, '232'); P(13, 23, '2')
# 캡슐 (흰 은빛, 가운데 띠와 푸른 핵) + 감싼 장갑
P(21, 43, 'JKK'); P(22, 42, 'JKKWJ'); P(23, 41, 'IJKKKJI'); P(24, 41, 'xxLMLxx'); P(25, 41, 'IJJMJJI'); P(26, 42, 'IIJII')
P(26, 41, 'F'); P(26, 47, 'F'); P(27, 41, 'FFFFFFE')
Image.fromarray(img).save('base64_v8_noring.png')
out = ring(img)
Image.fromarray(out).save('base64_v8.png')
v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
W = Image.new('RGBA', (2 * 404, 404), (226, 226, 232, 255))
W.alpha_composite(big(v), (0, 0)); W.alpha_composite(big(out), (404, 0)); W.save('cmp_v8.png')
big(out, 10).save('v8_big.png')
