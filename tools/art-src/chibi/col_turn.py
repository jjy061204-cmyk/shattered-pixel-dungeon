# 유물수집가 걷기도 진행 방향(오른쪽)을 바라보는 3/4 모습으로: 기존 시트의 2~7번 걷기 프레임만 교체
import math, numpy as np, cv2
from PIL import Image
import anim64
from anim64 import warp, V, UPPER

F = 64
base, K = anim64.keypoints('col')

def row_params(y, hcx, f=1.0):
    """줄마다 (왼끝, 가운데, 오른끝, 미는 양): 가운데를 오른쪽으로 밀어 가까운 쪽은 넓히고 먼 쪽은 좁힘"""
    w = 1.0 if y <= 26 else (0.0 if y >= 32 else (32 - y)/6)
    c = hcx*w + 31*(1 - w)
    half = 15*w + 17*(1 - w)
    d = 3.5*w + 2.2*(1 - w)
    if y > 48: d *= max(0.4, 1 - (y - 48)/14)
    return c - half, c, c + half, d*f

def turn(img, cx=None, R=None, f=1.0):
    hcx = K['head'][0]
    xs = np.zeros((F, F), np.float32); ys = np.zeros((F, F), np.float32)
    for y in range(F):
        L, M, Rr, d = row_params(y, hcx, f)
        for x in range(F):
            xo = x + 0.5
            if L <= xo <= M + d: src = L + (xo - L)*(M - L)/(M + d - L)
            elif M + d < xo <= Rr: src = M + (xo - M - d)*(Rr - M)/(Rr - M - d)
            else: src = xo
            xs[y, x] = src - 0.5; ys[y, x] = y
    return cv2.remap(img, xs, ys, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def turn_pt(p, cx=None, R=None, f=1.0):
    L, M, Rr, d = row_params(int(round(np.clip(p[1], 0, F - 1))), K['head'][0], f)
    x = p[0]
    if L <= x <= M: x = L + (x - L)*(M + d - L)/(M - L)
    elif M < x <= Rr: x = M + d + (x - M)*(Rr - M - d)/(Rr - M)
    return (x, p[1])

BT = turn(base)
KT = {k: turn_pt(v) for k, v in K.items()}

frames = []
for k in range(6):
    t = k/6*2*math.pi; sn = math.sin(t)
    o = {n: V(0, 0) for n in UPPER}
    o['fL'] = V(4*sn, -5*max(0, sn)); o['fR'] = V(-4*sn, -5*max(0, -sn))
    o['kL'] = V(2*sn, -3*max(0, sn)); o['kR'] = V(-2*sn, -3*max(0, -sn))
    o['haL'] = V(-4*sn, -1.5*abs(sn)); o['haR'] = V(4*sn, -1.5*abs(sn))
    o['elL'] = o['haL']*0.5; o['elR'] = o['haR']*0.5
    # 외투 자락은 걸음을 한 박자 늦게 따라 뒤로 펄럭임
    o['hemL'] = V(-2.2 + 1.6*math.sin(t - 1.0), -0.8*abs(math.sin(t - 1.0)))
    o['hemR'] = V(-1.6 + 1.6*math.sin(t - 1.3), -0.8*abs(math.sin(t - 1.3)))
    frames.append(warp(BT, KT, o, rot=3 + 1.5*abs(sn), shift=(0, -3*abs(sn))))

# 멈춤: 옆모습에서 정면으로 돌아오며 외투 자락이 앞으로 쏠렸다 가라앉음 (33~35번)
stops = []
for hem in (2.2, 0.9, -0.4):
    o = {'hemL': V(hem, -0.4*abs(hem)), 'hemR': V(hem, -0.4*abs(hem))}
    stops.append(warp(base, K, o))

sheet = np.array(Image.open('collector_hd.png').convert('RGBA'))
if sheet.shape[1] < 36*F:
    ext = np.zeros((F, 36*F, 4), np.uint8); ext[:, :sheet.shape[1]] = sheet; sheet = ext
for i, f in enumerate(stops):
    sheet[:, (33 + i)*F:(34 + i)*F] = f
for i, f in enumerate(frames):
    sheet[:, (2 + i)*F:(3 + i)*F] = f
Image.fromarray(sheet).save('collector_hd.png')
pv = Image.new('RGBA', (F*7, F), (40, 38, 46, 255))
pv.alpha_composite(Image.fromarray(base), (0, 0))
for i, f in enumerate(frames): pv.alpha_composite(Image.fromarray(f), ((i + 1)*F, 0))
pv.resize((pv.width*3, F*3), Image.NEAREST).save('c_walk.png')
ims = []
for f in frames*5:
    im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(f))
    ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
ims[0].save('c_walk.gif', save_all=True, append_images=ims[1:], duration=70, loop=0)
