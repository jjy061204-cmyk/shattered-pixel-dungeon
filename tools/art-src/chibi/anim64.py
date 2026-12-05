# 64x64 꼬마 영웅 동작: 녹픽던 영웅처럼 또렷하게 보이도록 크게 움직임
# 관절점 변위(팔다리) + 몸 전체의 기울기·이동·눌림을 한 번에 계산해 그림을 휨
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator
import make

F = 64
FEET = (F/2, F-2)

def keypoints(name):
    """96 프레임에서 잡은 관절점을 64 프레임 좌표로"""
    K96, nat = (make.COL, (54, 92)) if name == 'col' else (make.VAMP, (79, 89))
    base = np.array(Image.open(name + '64_base.png'))
    m = base[..., 3] > 0
    # 외곽선 한 칸을 뺀 본 그림의 크기
    inner = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    ys, xs = np.where(m)
    H = ys.max() - ys.min() - 1
    ox, oy = xs.min() + 1, ys.min() + 1
    nw, nh = nat; k = H / nh
    o96x, o96y = (96 - nw)//2, 95 - nh
    return base, {n: ((x - o96x)*k + ox, (y - o96y)*k + oy) for n, (x, y) in K96.items()}

def warp(img, K, off, rot=0.0, shift=(0, 0), sq=1.0):
    names = list(K)
    P = np.array([K[n] for n in names], float)
    Q = P.copy()
    for i, n in enumerate(names):
        if n in off: Q[i] += off[n]
    e = F - 1; q = F/4
    border = [(x, y) for x in (0, q, 2*q, 3*q, e) for y in (0, e)] + [(x, y) for x in (0, e) for y in (q, 2*q, 3*q)]
    src = np.vstack([P, border]); dst = np.vstack([Q, border])
    rbf = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=0.3)
    yy, xx = np.mgrid[0:F, 0:F]
    pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(float)
    # 몸 전체 변형의 역변환: 이동 → 회전(발밑 기준) → 세로 눌림
    p = pts - np.array(shift, float) - np.array(FEET)
    a = math.radians(rot)
    c, s = math.cos(-a), math.sin(-a)
    p = np.stack([p[:, 0]*c - p[:, 1]*s, p[:, 0]*s + p[:, 1]*c], 1)
    p[:, 1] /= sq
    p = p + np.array(FEET)
    sp = p + rbf(p)
    mx = sp[:, 0].reshape(F, F).astype(np.float32); my = sp[:, 1].reshape(F, F).astype(np.float32)
    return cv2.remap(img, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

UPPER = ('top', 'head', 'neck', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hairL', 'hairR')

def V(x, y): return np.array([x, y], float)

def scroll(img, x, y):
    """읽기 동작에서 손에 든 두루마리"""
    x, y = int(round(x)), int(round(y))
    for dy in range(-3, 3):
        for dx in range(-4, 5):
            X, Y = x+dx, y+dy
            if not (0 <= X < F and 0 <= Y < F): continue
            edge = abs(dx) == 4 or dy in (-3, 2)
            col = (120, 84, 50) if edge else ((236, 222, 186) if (dy % 2 == 0) else (214, 196, 156))
            if dx in (-4, 4) and dy in (-3, 2): continue
            img[Y, X] = col + (255,)
    for dx in (-2, 0, 2):
        X = x + dx
        if 0 <= X < F and 0 <= y < F: img[y, X] = (150, 120, 90, 255)

def frames(name):
    base, K = keypoints(name)
    out = []
    def up(dx, dy):
        return {n: V(dx, dy) for n in UPPER}

    # 0, 1 대기: 숨을 들이쉬며 상체가 2칸 내려앉음
    out.append(base.copy())
    o = up(0, 2); o['hip'] = V(0, 1); o['hemL'] = V(0, 1); o['hemR'] = V(0, 1)
    out.append(warp(base, K, o, sq=0.985))

    # 2~7 걷기: 앞으로 기울고, 위아래로 튀고, 다리를 크게 벌림
    for k in range(6):
        t = k / 6 * 2 * math.pi
        sn = math.sin(t)
        o = up(0, 0)
        o['fL'] = V(4*sn, -5*max(0, sn)); o['fR'] = V(-4*sn, -5*max(0, -sn))
        o['kL'] = V(2*sn, -3*max(0, sn)); o['kR'] = V(-2*sn, -3*max(0, -sn))
        o['haL'] = V(-5*sn, -1.5*abs(sn)); o['haR'] = V(5*sn, -1.5*abs(sn))
        o['elL'] = o['haL']*0.5; o['elR'] = o['haR']*0.5
        o['hemL'] = V(1.5*sn - 1, -1.5*abs(sn)); o['hemR'] = V(-1.5*sn - 1, -1.5*abs(sn))
        o['hairL'] = V(-3 - 2*abs(sn), 1); o['hairR'] = V(-3 - 2*abs(sn), 1)
        out.append(warp(base, K, o, rot=4 + 2*abs(sn), shift=(0, -3*abs(sn))))

    # 8~12 쓰러짐: 무릎이 꺾이며 휘청 → 뒤로 넘어가 바닥에 눕고 한 번 튕김
    o = up(0, 3); o['haL'] = V(-4, -6); o['haR'] = V(4, -6); o['kL'] = V(-2, 2); o['kR'] = V(2, 2); o['hip'] = V(0, 3)
    out.append(warp(base, K, o, rot=-10, sq=0.9))
    for deg in (30, 58, 84, 90):
        out.append(make64_fall(base, deg))

    # 13~15 공격: 뒤로 크게 젖혔다가 앞으로 뛰어들며 내지름
    o = up(-2, 0); o['haR'] = V(-6, -8); o['elR'] = V(-3, -4)
    out.append(warp(base, K, o, rot=-7, shift=(-2, 0)))
    o = up(2, 0); o['haR'] = V(11, -2); o['elR'] = V(6, -1); o['haL'] = V(-4, 2)
    o['fL'] = V(-3, 0); o['fR'] = V(4, 0)
    out.append(warp(base, K, o, rot=9, shift=(2, 0)))
    o = up(1, 0); o['haR'] = V(9, 3); o['elR'] = V(4, 1)
    out.append(warp(base, K, o, rot=5, shift=(3, 0)))

    # 16, 17 조작: 몸을 숙이고 두 손을 번갈아 아래로
    for i in range(2):
        o = up(2, 3); o['hip'] = V(1, 2); o['kL'] = V(1, 2); o['kR'] = V(1, 2)
        o['haR'] = V(6, 9 if i == 0 else 4); o['haL'] = V(4, 4 if i == 0 else 9)
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        out.append(warp(base, K, o, rot=7, sq=0.9))

    # 18 날기: 발을 접어 올리고 팔을 벌린 채 떠 있음
    o = up(0, 0); o['fL'] = V(2, -5); o['fR'] = V(-2, -5); o['kL'] = V(1, -3); o['kR'] = V(-1, -3)
    o['haL'] = V(-5, -5); o['haR'] = V(5, -5); o['elL'] = V(-3, -3); o['elR'] = V(3, -3)
    o['hemL'] = V(-2, -2); o['hemR'] = V(2, -2)
    out.append(warp(base, K, o, rot=3, shift=(0, -5)))

    # 19, 20 읽기: 두 손을 가슴 앞으로 모아 두루마리를 펴고 고개를 숙임
    for i in range(2):
        target = V(*K['neck']) + V(2, 13)
        o = up(0, 0)
        o['haR'] = target + V(4, 0) - V(*K['haR']); o['haL'] = target + V(-4, 0) - V(*K['haL'])
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        o['head'] = V(1, 2 + i); o['top'] = V(1, 2 + i)
        fr = warp(base, K, o, rot=-2)
        scroll(fr, target[0] + 1, target[1] - 1)
        out.append(fr)
    return out

def make64_fall(base, deg):
    import make64
    return make64.fall(base, deg)

if __name__ == '__main__':
    res = {}
    for name, asset in (('col', 'collector_hd.png'), ('vamp', 'vampire_hd.png')):
        fr = frames(name)
        assert len(fr) == 21
        s = np.zeros((F, F*21, 4), np.uint8)
        for i, f in enumerate(fr): s[:, i*F:(i+1)*F] = f
        Image.fromarray(s).save(asset)
        res[name] = fr
    # 동작별 미리보기
    groups = [('대기', [0, 1]), ('걷기', [2, 3, 4, 5, 6, 7]), ('쓰러짐', [8, 9, 10, 11, 12]), ('공격', [13, 14, 15]),
              ('조작', [16, 17]), ('날기', [18]), ('읽기', [19, 20])]
    pv = Image.new('RGBA', (F*21 + 6*6, F*2), (40, 38, 46, 255))
    x = 0
    for g, idxs in groups:
        for i in idxs:
            for r, n in enumerate(('col', 'vamp')):
                pv.alpha_composite(Image.fromarray(res[n][i]), (x, r*F))
            x += F
        x += 6
    pv.resize((pv.width*2, pv.height*2), Image.NEAREST).save('anim_preview.png')
    # 움직이는 GIF
    for n in ('col', 'vamp'):
        seq = [0, 0, 1, 1, 2, 3, 4, 5, 6, 7, 2, 3, 4, 5, 6, 7, 13, 14, 15, 0, 16, 17, 16, 17, 19, 20, 20, 19, 18, 8, 9, 10, 11, 12, 11]
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(res[n][i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(n + '_anim.gif', save_all=True, append_images=ims[1:], duration=110, loop=0)
