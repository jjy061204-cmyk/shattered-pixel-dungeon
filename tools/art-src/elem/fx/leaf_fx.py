# 정령사 공격 이펙트: 대상 칸에서 초록 정령빛이 터지며 잎사귀가 소용돌이치듯 흩어짐 (48x48 x 6장)
import math, numpy as np
from PIL import Image
S = 48; N = 6
LEAF = [(70, 170, 60), (120, 210, 80), (190, 240, 130)]
def leaf(img, cx, cy, ang, size, a):
    d = (math.cos(ang), math.sin(ang)); n = (-d[1], d[0])
    for t in np.linspace(-size, size, int(size*4) + 2):
        w = (1 - (t/size)**2) * size*0.45
        for k in np.linspace(-w, w, max(2, int(w*3))):
            x, y = cx + d[0]*t + n[0]*k, cy + d[1]*t + n[1]*k
            X, Y = int(round(x)), int(round(y))
            if 0 <= X < S and 0 <= Y < S:
                c = LEAF[2] if k < -w*0.3 else (LEAF[0] if k > w*0.4 else LEAF[1])
                if abs(k) < 0.5: c = (40, 120, 50)
                img[Y, X] = c + (int(255*a),)
frames = []
for f in range(N):
    p = f/(N-1)
    img = np.zeros((S, S, 4), np.uint8)
    # 가운데 빛
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.hypot(xx - 24, yy - 24)
    core = np.clip(1 - r/(4 + 10*p), 0, 1)*(1 - p)**0.8
    ring_r = 5 + 17*p
    ring = np.clip(1 - np.abs(r - ring_r)/2.0, 0, 1)*(1 - p)
    a = np.clip(core*1.2 + ring*0.9, 0, 1)
    col = np.zeros((S, S, 3))
    col[:] = (150, 255, 150)
    col = col*(1 - core[..., None]) + np.array([240, 255, 230])*core[..., None]
    img[..., :3] = col.astype(np.uint8); img[..., 3] = (a*235).astype(np.uint8)
    # 소용돌이치며 퍼지는 잎
    for i in range(7):
        ang = i*2*math.pi/7 + p*2.2
        rr = 3 + 18*p**0.8
        leaf(img, 24 + rr*math.cos(ang), 24 + rr*math.sin(ang), ang + 1.2 + p*3, 3.2 - 0.8*p, 1 - p**2)
    # 반짝임
    for i in range(5):
        ang = i*1.7 + p*4; rr = 6 + 14*p
        X, Y = int(24 + rr*math.cos(ang)), int(24 + rr*math.sin(ang))
        if 0 <= X < S and 0 <= Y < S and p < 0.9:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                img[Y+dy, X+dx] = (255, 255, 230, 255 if (dx, dy) == (0, 0) else 160)
    frames.append(img)
row = np.concatenate(frames, 1)
sheet = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/hero_fx.png').convert('RGBA'))
assert sheet.shape == (96, 288, 4)
out = np.concatenate([sheet, row], 0)
Image.fromarray(out).save('/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/hero_fx.png')
pv = Image.new('RGBA', (288, 48), (40, 38, 46, 255)); pv.alpha_composite(Image.fromarray(row)); pv.resize((288*3, 48*3), Image.NEAREST).save('leaf_fx_preview.png')
