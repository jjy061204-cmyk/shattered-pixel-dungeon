# 유물수집가: 모든 동작을 진행 방향을 바라보는 3/4 모습으로 다시 만듦 (프레임 번호는 그대로 36장)
import math, numpy as np, cv2
from PIL import Image
import anim64, extra
from anim64 import warp, V, UPPER
F = 64
base, K = anim64.keypoints('col')

def row_params(y, hcx):
    w = 1.0 if y <= 26 else (0.0 if y >= 32 else (32 - y)/6)
    c = hcx*w + 31*(1 - w); half = 15*w + 17*(1 - w); d = 3.5*w + 2.2*(1 - w)
    if y > 48: d *= max(0.4, 1 - (y - 48)/14)
    return c - half, c, c + half, d

def turn(img):
    hcx = K['head'][0]
    xs = np.zeros((F, F), np.float32); ys = np.zeros((F, F), np.float32)
    for y in range(F):
        L, M, Rr, d = row_params(y, hcx)
        for x in range(F):
            xo = x + 0.5
            if L <= xo <= M + d: src = L + (xo - L)*(M - L)/(M + d - L)
            elif M + d < xo <= Rr: src = M + (xo - M - d)*(Rr - M)/(Rr - M - d)
            else: src = xo
            xs[y, x] = src - 0.5; ys[y, x] = y
    return cv2.remap(img, xs, ys, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def turn_pt(p):
    L, M, Rr, d = row_params(int(round(np.clip(p[1], 0, F - 1))), K['head'][0])
    x = p[0]
    if L <= x <= M: x = L + (x - L)*(M + d - L)/(M - L)
    elif M < x <= Rr: x = M + d + (x - M)*(Rr - M - d)/(Rr - M)
    return (x, p[1])

BT = turn(base); KT = {k: turn_pt(v) for k, v in K.items()}
anim64.keypoints = lambda name: (BT.copy(), dict(KT))

fr = anim64.frames('col')
fr[13:16] = extra.attack_frames('col', BT, KT)
fr += extra.idle_frames('col', BT, KT)
# 걷기 (2~7): 외투 자락이 한 박자 늦게 뒤로 펄럭임
for k in range(6):
    t = k/6*2*math.pi; sn = math.sin(t)
    o = {n: V(0, 0) for n in UPPER}
    o['fL'] = V(4*sn, -5*max(0, sn)); o['fR'] = V(-4*sn, -5*max(0, -sn))
    o['kL'] = V(2*sn, -3*max(0, sn)); o['kR'] = V(-2*sn, -3*max(0, -sn))
    o['haL'] = V(-4*sn, -1.5*abs(sn)); o['haR'] = V(4*sn, -1.5*abs(sn))
    o['elL'] = o['haL']*0.5; o['elR'] = o['haR']*0.5
    o['hemL'] = V(-2.2 + 1.6*math.sin(t - 1.0), -0.8*abs(math.sin(t - 1.0)))
    o['hemR'] = V(-1.6 + 1.6*math.sin(t - 1.3), -0.8*abs(math.sin(t - 1.3)))
    fr[2 + k] = warp(BT, KT, o, rot=3 + 1.5*abs(sn), shift=(0, -3*abs(sn)))
# 멈춤 (33~35): 몸은 바로 서고 외투 자락만 쏠렸다 가라앉음
for hem in (2.2, 0.9, -0.4):
    fr.append(warp(BT, KT, {'hemL': V(hem, -0.4*abs(hem)), 'hemR': V(hem, -0.4*abs(hem))}))
assert len(fr) == 36, len(fr)
s = np.zeros((F, F*len(fr), 4), np.uint8)
for i, f in enumerate(fr): s[:, i*F:(i+1)*F] = f
Image.fromarray(s).save('collector_hd.png')
pv = Image.new('RGBA', (F*9, F), (40, 38, 46, 255))
for j, i in enumerate([0, 1, 3, 33, 13, 14, 16, 23, 30]): pv.alpha_composite(Image.fromarray(fr[i]), (j*F, 0))
pv.resize((pv.width*3, F*3), Image.NEAREST).save('c_all.png')
seq = [2, 3, 4, 5, 6, 7]*2 + [33, 34, 35] + [0, 0, 0, 1, 0, 0, 1, 1]
ims = []
for i in seq:
    im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(fr[i]))
    ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
ims[0].save('c_stop.gif', save_all=True, append_images=ims[1:], duration=[50]*12 + [100]*3 + [400]*8, loop=0)
