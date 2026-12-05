# 꼬마 비율 일러스트(원본 도트 격자 그대로)를 96x96 프레임 21장으로 움직임
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
import rig

F = 96
rig.F = F
rig.S = F / 128.0

COL = dict(top=(46, 6), head=(44, 26), neck=(44, 40), shL=(36, 44), shR=(56, 44), elL=(30, 52), elR=(60, 56),
           haL=(26, 45), haR=(62, 62), hip=(46, 64), kL=(42, 78), kR=(54, 78), fL=(40, 90), fR=(56, 90),
           hemL=(28, 82), hemR=(68, 86))
VAMP = dict(top=(50, 8), head=(46, 30), neck=(46, 42), shL=(38, 46), shR=(56, 46), elL=(36, 56), elR=(60, 56),
            haL=(38, 64), haR=(62, 66), hip=(46, 66), kL=(44, 80), kR=(52, 80), fL=(44, 92), fR=(54, 92),
            hemL=(14, 86), hemR=(80, 88), hairL=(12, 66), hairR=(84, 68))

def fall(base, deg):
    """발밑을 축으로 뒤로 넘어간 모습. 프레임 안에 들어오도록 옮김"""
    big = np.zeros((F*3, F*3, 4), np.uint8); big[F:2*F, F:2*F] = base
    M = cv2.getRotationMatrix2D((F + 48, F + 92), deg, 1.0)
    r = cv2.warpAffine(big, M, (F*3, F*3), flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
    ys, xs = np.where(r[..., 3] > 0)
    y1 = ys.max(); x0, x1 = xs.min(), xs.max()
    out = np.zeros((F, F, 4), np.uint8)
    w = x1 - x0 + 1
    ox = max(0, (F - w)//2)
    sy = y1 - (F - 2)               # 바닥에 닿게
    sx = x0 - ox
    for y in range(F):
        yy = y + sy
        if 0 <= yy < F*3:
            seg = r[yy, sx:sx+F]
            out[y, :seg.shape[0]] = seg
    return out

def build(name, K):
    base = np.array(Image.open(name + '_base.png').convert('RGBA'))
    Ks = {k: (v[0] / rig.S, v[1] / rig.S) for k, v in K.items()}
    fr = rig.frames(base, Ks)
    for i, deg in zip(range(8, 13), (14, 34, 57, 77, 90)):
        fr[i] = fall(base, deg)
    s = rig.sheet(fr)
    return fr, s

if __name__ == '__main__':
    out = {}
    for name, K, asset in (('col', COL, 'collector_hd.png'), ('vamp', VAMP, 'vampire_hd.png')):
        fr, s = build(name, K)
        Image.fromarray(s).save(asset)
        out[name] = fr
    labels = [0, 2, 4, 6, 9, 12, 14, 16, 19]
    pv = Image.new('RGBA', (F*len(labels), F*2), (40, 38, 46, 255))
    for r, n in enumerate(('col', 'vamp')):
        for i, idx in enumerate(labels):
            pv.alpha_composite(Image.fromarray(out[n][idx]), (i*F, r*F))
    pv.resize((pv.width*2, pv.height*2), Image.NEAREST).save('preview.png')
