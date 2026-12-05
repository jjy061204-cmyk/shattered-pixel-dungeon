# 영웅 공격 이펙트 v2 (48x48 칸, 6장): 0줄 뱀파이어 은빛 검기, 1줄 유물수집가 연금 폭발
import numpy as np, math, random
from PIL import Image
W = 48; N = 6
yy, xx = np.mgrid[0:W, 0:W] + 0.5

def put(img, mask, rgb, a):
    img[mask] = np.array(list(rgb) + [a], np.uint8)

def slash(f):
    img = np.zeros((W, W, 4), np.uint8)
    # 바깥 원과 안쪽(왼쪽으로 치우친) 원 사이가 초승달. 위에서 아래로 휘둘러 내려가며 드러남
    cx, cy, R = 18, 24, 20
    ox, oy, r = 7, 24, 18
    d1 = np.hypot(xx - cx, yy - cy); d2 = np.hypot(xx - ox, yy - oy)
    cres = (d1 <= R) & (d2 > r) & (xx > cx - 2)
    ang = np.degrees(np.arctan2(yy - cy, xx - cx))          # -90 위 ~ 90 아래
    sweep = [0.35, 0.7, 1.0, 1.0, 1.0, 1.0][f]
    fade = [1.0, 1.0, 1.0, 0.8, 0.55, 0.3][f]
    thin = [0, 0, 0, 1.0, 2.2, 3.6][f]
    lead = -90 + 180*sweep
    vis = cres & (ang <= lead)
    if thin: vis &= d2 > r + thin
    t = np.clip((ang + 90) / 180, 0, 1)                     # 0 시작(위) ~ 1 끝(아래)
    rec = np.clip(1 - (lead - ang) / 120, 0, 1)            # 칼끝에 가까울수록 1
    a = (255*fade*(0.35 + 0.65*rec)).astype(int)
    edge = vis & (d1 > R - 1.6)
    inner = vis & (d2 < r + 2.2 + thin)
    body = vis & ~edge & ~inner
    for m, rgb, k in ((inner, (196, 40, 70), 0.8), (body, (200, 222, 255), 1.0), (edge, (255, 255, 255), 1.0)):
        img[m, :3] = rgb; img[m, 3] = np.clip(a[m]*k, 0, 255)
    # 칼끝 섬광
    if f < 3:
        lx = cx + R*math.cos(math.radians(lead)) - 1; ly = cy + R*math.sin(math.radians(lead))
        g = np.hypot(xx - lx, yy - ly)
        put(img, g < 2.6, (255, 255, 255), 255)
        for k in range(4):
            aa = k*math.pi/2 + 0.4
            px, py = int(lx + 4*math.cos(aa)), int(ly + 4*math.sin(aa))
            if 0 <= px < W and 0 <= py < W: img[py, px] = (230, 240, 255, 220)
    # 대상 위를 가로지르는 가는 베임 선
    if 2 <= f <= 4:
        k = [0, 0, 1.0, 0.7, 0.35][f]
        line = np.abs((yy - 24) - 0.55*(xx - 26)) < 0.8
        line &= (np.abs(xx - 26) < 14 + 3*f)
        put(img, line, (255, 255, 255), int(255*k))
    # 흩어지는 은빛 가루
    rnd = random.Random(7)
    if f >= 2:
        for i in range(10):
            a0 = rnd.uniform(-80, 80); rr = R + 1 + (f - 1)*rnd.uniform(1.0, 2.6)
            px = int(cx + rr*math.cos(math.radians(a0))); py = int(cy + rr*math.sin(math.radians(a0)))
            if 0 <= px < W and 0 <= py < W:
                img[py, px] = (255, 255, 255, int(240*fade)) if i % 3 else (220, 60, 90, int(220*fade))
    return img

def alchemy(f):
    img = np.zeros((W, W, 4), np.uint8)
    rr = np.hypot(xx - 24, yy - 24)
    R = 5 + f*3.4
    fade = [1, 1, 1, 0.85, 0.6, 0.35][f]
    ring = np.abs(rr - R) < max(0.8, 2.2 - f*0.3)
    put(img, ring, (176, 96, 255), int(255*fade))
    core = rr < max(0, 7 - f*2.2)
    put(img, core, (240, 220, 255), int(255*fade))
    ring2 = np.abs(rr - R*0.6) < 0.7
    if f >= 1: put(img, ring2, (210, 160, 255), int(200*fade))
    for k in range(10):
        a = k/10*2*math.pi + f*0.35
        px = int(24 + (R + 3)*math.cos(a)); py = int(24 + (R + 3)*math.sin(a))
        if 0 <= px < W and 0 <= py < W:
            img[py, px] = (200, 240, 255, int(255*fade)) if k % 2 else (255, 230, 120, int(255*fade))
    return img

sheet = np.zeros((W*2, W*N, 4), np.uint8)
for f in range(N):
    sheet[:W, f*W:(f+1)*W] = slash(f)
    sheet[W:, f*W:(f+1)*W] = alchemy(f)
Image.fromarray(sheet).save('hero_fx.png')
bg = Image.new('RGBA', (W*N, W*2), (40, 38, 46, 255)); bg.alpha_composite(Image.fromarray(sheet))
bg.resize((W*N*3, W*2*3), Image.NEAREST).save('fx2_preview.png')
