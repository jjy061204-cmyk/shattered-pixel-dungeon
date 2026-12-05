# 일러스트를 128x128 도트 한 장으로 줄이고, 관절점을 움직여 21프레임 동작을 만듦 (변위장 보간 + 최근접 샘플링)
import numpy as np, cv2, math
from PIL import Image
from scipy.interpolate import RBFInterpolator

F = 48
S = F / 128.0   # 128 기준으로 적은 움직임 값을 이 크기에 맞춤

HEADPAL = {'K': (18, 12, 20), 'H': (228, 228, 238), 'h': (176, 176, 198), 'd': (108, 106, 132), 'B': (204, 158, 72),
           'L': (34, 34, 48), 'l': (150, 172, 214), 'S': (240, 214, 200), 's': (200, 162, 152), 'E': (64, 68, 86),
           'W': (234, 230, 226), 'R': (176, 24, 42), 'r': (120, 12, 30), 'e': (226, 30, 52), 'm': (186, 100, 108)}
#작게 줄이면 얼굴이 뭉개지므로 머리는 한 칸씩 직접 찍음
HEADS = {
    'collector': ((19, 0), [
        "..KKhKKhK..",
        "KhBBBhBBBhK",
        "KdBLlBLlBdK",
        "KhHhHHhHHhK",
        "KdhHSSSHhdK",
        "KhSSSSSSShK",
        "KdSESSSESdK",
        "KdsSSSSSsdK",
        ".KKsSmsSKK.",
        "..KWWRWWK..",
    ]),
    'vampire': ((19, 1), [
        "...KKKKKRK.",
        "..KHHHHHRrK",
        ".KHHhHHHrRK",
        ".KHhSSSShHK",
        "KHhSSSSSShK",
        "KHSeSSSeSHK",
        "KHSSSSSSSHK",
        "KHhSSmSShHK",
        "KHhKssssKhH",
        "KHh.KKKK.hH",
    ]),
}

def make_base(src, H=int(118*F/128), colors=56, name=None):
    import variant
    b = variant.base(src, H=H, colors=colors, pre=True, gamma=0.75, sat=1.35, sharp=1.9)
    out = np.zeros((F, F, 4), np.uint8)
    h, w = b.shape[:2]
    ox, oy = (F - w)//2, F - h
    out[oy:oy+h, ox:ox+w] = b
    if name in HEADS and F == 48:
        (hx, hy), grid = HEADS[name]
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch in HEADPAL: out[hy+y, hx+x] = HEADPAL[ch] + (255,)
    return out

def warp(img, src_pts, dst_pts, rot=0.0, pivot=(64, 64), shift=(0, 0)):
    """src_pts의 점이 dst_pts로 가도록 그림을 휘게 함"""
    src = np.array(src_pts, float); dst = np.array(dst_pts, float)
    # 테두리 고정점
    e = F - 1; q = F/4
    border = [(x, y) for x in (0, q, 2*q, 3*q, e) for y in (0, e)] + [(x, y) for x in (0, e) for y in (q, 2*q, 3*q)]
    src = np.vstack([src, border]); dst = np.vstack([dst, border])
    rbf = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=0.5)
    yy, xx = np.mgrid[0:F, 0:F]
    pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(float)
    # 회전·이동(쓰러질 때)은 바깥에서 한 번 더 감음
    if rot or shift != (0, 0):
        c, s = math.cos(-rot), math.sin(-rot)
        p = pts - np.array(shift) - np.array(pivot)
        pts = np.stack([p[:, 0]*c - p[:, 1]*s, p[:, 0]*s + p[:, 1]*c], 1) + np.array(pivot)
    d = rbf(pts)
    sp = pts + d
    mx = sp[:, 0].reshape(F, F).astype(np.float32); my = sp[:, 1].reshape(F, F).astype(np.float32)
    return cv2.remap(img, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def frames(base, K, extra_keys=()):
    """K: 관절 이름 → (x, y). 21프레임을 만들어 돌려줌"""
    names = list(K)
    P = np.array([K[n] for n in names], float) * S
    upper = {'head', 'neck', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hairL', 'hairR', 'top'}

    def pose(off, rot=0.0, shift=(0, 0)):
        Q = P.copy()
        for i, n in enumerate(names):
            if n in off: Q[i] += np.array(off[n]) * S
        return warp(base, P, Q, rot, (F/2, F*0.55), (shift[0]*S, shift[1]*S))

    out = []
    def up(dx, dy):   # 상체 전체를 함께 움직이는 오프셋
        return {n: np.array([dx, dy]) for n in upper | {'hip'}}

    # 0, 1: 대기 (숨쉬기)
    out.append(base.copy())
    o = up(0, 1); o['hip'] = np.array([0, 0.5]); out.append(pose(o))
    # 2~7: 걷기
    for k in range(6):
        t = k / 6 * 2 * math.pi
        o = up(1, -1.5 * abs(math.sin(t)))
        o['fL'] = np.array([4 * math.sin(t), -3 * max(0, math.sin(t))])
        o['fR'] = np.array([-4 * math.sin(t), -3 * max(0, -math.sin(t))])
        o['kL'] = o['fL'] * 0.5 + np.array([0, -1])
        o['kR'] = o['fR'] * 0.5 + np.array([0, -1])
        o['haL'] = np.array([-2.5 * math.sin(t), 0]) + o['head']
        o['haR'] = np.array([2.5 * math.sin(t), -1]) + o['head']
        o['hemL'] = np.array([2 * math.sin(t + 1.2) - 1, 0]); o['hemR'] = np.array([2 * math.sin(t + 1.2) - 1, 0])
        if 'hairL' in K: o['hairL'] = o['head'] + np.array([-1.5 + 1.5 * math.sin(t), 0]); o['hairR'] = o['head'] + np.array([-1.5 + 1.5 * math.sin(t), 0])
        out.append(pose(o))
    # 8~12: 쓰러짐 (뒤로 넘어가 바닥에 누움)
    for k, (a, dy, kneel) in enumerate(((0.25, 1, 3), (0.6, 3, 6), (1.0, 7, 6), (1.35, 11, 4), (1.5714, 13, 0))):
        o = {'kL': np.array([2, kneel]), 'kR': np.array([2, kneel]), 'hip': np.array([0, kneel * 0.6])}
        out.append(pose(o, rot=-a, shift=(min(6, k*2), dy)))
    # 13~15: 공격 (뒤로 젖혔다가 앞으로 내지름)
    for (lean, hand) in ((-2, (-3, 1)), (3, (8, -2)), (1, (4, -1))):
        o = up(lean, 0); o['hip'] = np.array([lean * 0.4, 0])
        o['haR'] = np.array(hand, float) + np.array([lean, 0]); o['elR'] = o['haR'] * 0.5
        out.append(pose(o))
    # 16, 17: 조작 (몸을 숙여 손을 아래로)
    for d in (8, 12):
        o = up(2, 3); o['hip'] = np.array([1, 2]); o['kL'] = np.array([1, 2]); o['kR'] = np.array([1, 2])
        o['haR'] = np.array([6, d]); o['elR'] = np.array([4, d * 0.5])
        out.append(pose(o))
    # 18: 날기 (발을 모아 살짝 뜸)
    o = up(0, -2); o['fL'] = np.array([2, -4]); o['fR'] = np.array([-2, -4]); o['kL'] = np.array([1, -3]); o['kR'] = np.array([-1, -3])
    o['hip'] = np.array([0, -2]); out.append(pose(o))
    # 19, 20: 읽기 (손을 가슴 앞으로 올리고 고개를 숙임)
    for d in (0, 1):
        o = {'head': np.array([0, 1 + d]), 'top': np.array([0, 1 + d])}
        o['haR'] = np.array(K['neck']) + np.array([6, 16]) - np.array(K['haR'])
        o['elR'] = o['haR'] * 0.5
        out.append(pose(o))
    return out

def sheet(fr):
    s = np.zeros((F, F * len(fr), 4), np.uint8)
    for i, f in enumerate(fr): s[:, i*F:(i+1)*F] = f
    return s

COLLECTOR = dict(top=(62, 9), head=(64, 17), neck=(64, 26), shL=(52, 29), shR=(78, 29), elL=(47, 38), elR=(85, 44),
                 haL=(56, 18), haR=(76, 48), hip=(64, 58), kL=(58, 88), kR=(76, 88), fL=(58, 116), fR=(80, 118),
                 hemL=(42, 102), hemR=(88, 108))
VAMPIRE = dict(top=(62, 14), head=(64, 26), neck=(64, 36), shL=(56, 40), shR=(74, 40), elL=(52, 48), elR=(80, 58),
               haL=(58, 36), haR=(82, 70), hip=(64, 72), kL=(60, 92), kR=(68, 92), fL=(60, 120), fR=(68, 120),
               hemL=(36, 104), hemR=(92, 106), hairL=(34, 72), hairR=(90, 74))

if __name__ == '__main__':
    import sys
    for name, src, K in (('collector', '/home/claude/work/splash2/col_src.png', COLLECTOR),
                         ('vampire', '/home/claude/work/splash2/vamp_src.png', VAMPIRE)):
        b = make_base(src, name=name)
        Image.fromarray(b).save(name + '_b.png')
        fr = frames(b, K)
        sh = sheet(fr)
        Image.fromarray(sh).save(name + '_hd.png')
        pv = Image.new('RGBA', (F * 11, F * 2), (60, 58, 66, 255))
        for i, idx in enumerate([0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12]):
            pv.alpha_composite(Image.fromarray(fr[idx]), (i * F, 0))
        for i, idx in enumerate([13, 14, 15, 16, 17, 18, 19, 20]):
            pv.alpha_composite(Image.fromarray(fr[idx]), (i * F, F))
        pv.save(name + '_pv.png')
        print(name, sh.shape)
