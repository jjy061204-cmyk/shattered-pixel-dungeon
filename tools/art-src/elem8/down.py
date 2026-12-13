# 정령사 새 인게임 도트 1단계: 사용자가 받아 온 GPT 꼬마 그림(ref_chibi.png, 가짜 도트 1254x1254, 투명 배경)을
# 기존 정령사·뱀파이어·추가 영웅들과 같은 64칸 밑그림으로 줄임 (heroes3/down3.py 방식)
#  - 세로 기준점: 리본 꼭대기 4.5 · 눈 21 · 턱 25 · 발바닥 62.5 (위아래로 튀는 동작·테두리 자리를 남김, 머리는 몸보다 조금 크게)
#  - 가로: 머리 1/14.5, 몸 1/16.5 (턱 아래에서 부드럽게 바뀜)
#  - 칸마다 '가장 많은 대표색'(금테·밝은 강조색은 일정 비율 넘으면 우선, 어두운 선은 비율 넘으면 살림),
#    그 대표색에 속한 원본 점들의 평균색으로 칠함
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
_im = np.array(Image.open(os.path.join(HERE, 'ref_chibi.png')).convert('RGBA'))
SRC = _im[..., :3].astype(float)
FG = _im[..., 3] > 128
_lab, _n = ndi.label(FG)
_sz = ndi.sum(FG, _lab, range(1, _n + 1))
FG = np.isin(_lab, [i + 1 for i, s in enumerate(_sz) if s > 300])
H0, W0 = FG.shape

VY = [(258, 4.5), (500, 21.0), (557, 25.0), (1213, 62.5)]
CXH, CXB = 636, 638
SXH, SXB = 1 / 14.5, 1 / 16.5
CHIN = 557
EYES_SRC = [(590, 500), (690, 500)]

def inv_lin(pts):
    ys = [p[1] for p in pts]; ss = [p[0] for p in pts]
    def f(o):
        return float(np.interp(o, ys, ss, left=ss[0] + (o - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0]),
                               right=ss[-1] + (o - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2])))
    return f

def fwd(x, y):
    oy = float(np.interp(y, [p[0] for p in VY], [p[1] for p in VY]))
    t = np.clip((y - CHIN) / 60.0, 0, 1)
    sx = SXH * (1 - t) + SXB * t; cx = CXH * (1 - t) + CXB * t
    return 32 + (x - cx) * sx, oy

def boxes():
    """64칸 각 칸이 덮는 원본 영역 (x0, y0, x1, y1)"""
    fy = inv_lin(VY); B = {}
    for jy in range(64):
        ya, yb = fy(jy), fy(jy + 1)
        t = np.clip((0.5 * (ya + yb) - CHIN) / 60.0, 0, 1)
        sx = SXH * (1 - t) + SXB * t; cx = CXH * (1 - t) + CXB * t
        y0, y1 = max(0, int(np.floor(ya))), min(H0, int(np.ceil(yb)))
        for jx in range(64):
            xa, xb = cx + (jx - 32) / sx, cx + (jx + 1 - 32) / sx
            B[(jx, jy)] = (max(0, int(np.floor(xa))), y0, min(W0, int(np.ceil(xb))), y1)
    return B

def build(K=44, accent=0.3, dark=0.45, cover=0.5):
    sub = SRC.copy(); sub[~FG] = 0
    q = Image.fromarray(sub.astype(np.uint8)).quantize(K + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * (K + 1)]).reshape(-1, 3)
    LUM = PAL @ np.array([0.3, 0.59, 0.11]); SAT = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 170) | ((SAT > 90) & (LUM > 80))
    DRK = LUM < 45
    out = np.zeros((64, 64, 4), np.uint8)
    for (jx, jy), (x0, y0, x1, y1) in boxes().items():
        if x1 <= x0 or y1 <= y0: continue
        mm = FG[y0:y1, x0:x1]
        if mm.size == 0 or mm.mean() < cover: continue
        ii = IDX[y0:y1, x0:x1][mm]
        cnt = np.bincount(ii, minlength=K + 1).astype(float)
        k = int(cnt.argmax())
        if not ACC[k]:
            ca = np.where(ACC, cnt, 0)
            if ca.max() >= accent * cnt.sum(): k = int(ca.argmax())
        if not DRK[k]:
            cd = np.where(DRK, cnt, 0)
            if cd.sum() >= dark * cnt.sum(): k = int(cd.argmax())
        sel = (IDX[y0:y1, x0:x1] == k) & mm
        out[jy, jx, :3] = SRC[y0:y1, x0:x1][sel].mean(0)
        out[jy, jx, 3] = 255
    return out

RING = (16, 10, 18)
def ring(a, col=RING):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = tuple(col) + (255,); return a

def show(imgs, path, k=6, bg=(110, 106, 118)):
    W = 64 * k
    o = Image.new('RGBA', (W * len(imgs) + 8 * (len(imgs) - 1), W), bg + (255,))
    for i, im in enumerate(imgs):
        o.alpha_composite(Image.fromarray(im).resize((W, W), Image.NEAREST), (i * (W + 8), 0))
    o.save(path)

def others():
    S = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
    res = []
    for n in ('vampire_hd.png', 'elementalist_hd.png', 'tamer_hd.png'):
        a = np.array(Image.open(os.path.join(S, n)).convert('RGBA').crop((0, 0, 64, 64)))
        a[a[..., 3] < 128] = 0; res.append(a)
    return res

if __name__ == '__main__':
    o = build()
    print('eyes ->', [fwd(*e) for e in EYES_SRC])
    show(others() + [ring(o)], '/tmp/elem8_raw.png', 5)
