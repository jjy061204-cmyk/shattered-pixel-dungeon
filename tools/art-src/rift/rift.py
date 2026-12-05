from PIL import Image
import math, random
rnd = random.Random(7)
W, H = 16, 32
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
# 균열 폭(반폭)과 중심선: 위아래 뾰족, 가운데 넓게, 지그재그
cx = []; hw = []
for y in range(H):
    t = (y - 3) / 26
    if t < 0 or t > 1: cx.append(None); hw.append(0); continue
    w = math.sin(math.pi * t) ** 0.7 * 4.6
    c = 7.5 + math.sin(y * 0.9) * 1.1 + (0.6 if y % 5 == 0 else 0)
    cx.append(c); hw.append(w)
def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        q = p[x, y]
        a = col[3] / 255
        if q[3] == 0: p[x, y] = col
        else:
            p[x, y] = tuple(int(q[i] * (1 - a) + col[i] * a) for i in range(3)) + (max(q[3], col[3]),)
# 바깥 은은한 빛
for y in range(H):
    if cx[y] is None: continue
    for x in range(W):
        d = abs(x - cx[y]) - hw[y]
        if 0 < d <= 2.6: put(x, y, (150, 70, 240, int(120 * (1 - d / 2.8))))
for y in range(2, H - 1):
    if cx[y] is None: continue
    for x in range(W):
        d = abs(x - cx[y]) - hw[y]
        if d <= 0:
            inner = -d / max(hw[y], 0.01)
            if d > -1.0: col = (214, 132, 255, 255) if (x * 3 + y) % 4 else (140, 236, 255, 255)   # 빛나는 가장자리
            elif inner < 0.5: col = (110, 40, 190, 255)
            else: col = (34, 10, 60, 255)                                                    # 깊은 속
            put(x, y, col)
# 속의 소용돌이 점 (별빛)
for _ in range(9):
    y = rnd.randrange(7, 27); x = int(round(cx[y] + rnd.uniform(-hw[y] + 1.2, hw[y] - 1.2)))
    if p[x, y][:3] == (34, 10, 60): p[x, y] = rnd.choice([(255, 255, 255, 255), (150, 240, 255, 255), (255, 170, 240, 255)])
# 바깥으로 튀는 불꽃
for (x, y) in ((3, 6), (12, 11), (2, 19), (13, 24), (4, 28), (11, 4)):
    put(x, y, (220, 180, 255, 230))
im.save('rift.png')
im.resize((W * 8, H * 8), Image.NEAREST).save('rift8x.png')
