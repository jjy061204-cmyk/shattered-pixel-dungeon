# 정령사 인게임 도트 v9 1단계: 캐릭터 선택 그림(지팡이를 지운 src.load())을 다른 HD 영웅(뱀파이어·테이머·도박사)과 같은
# 꼬마 비율의 64칸 밑그림으로 줄임 (heroes3/down3.py 방식을 머리·몸 두 겹으로)
#  - 원본은 7등신 어른 그림이라 그대로 줄이면 얼굴이 작고 머리카락만 커짐 → 머리와 몸을 따로 줄여 겹침
#    · 머리 겹(머리카락·얼굴·리본 + 턱 아래로 내려오는 양쪽 드릴 머리): 얼굴 가운데는 크게(1/7.5), 바깥 머리카락은 작게(1/11) 줄이는 볼록 렌즈식,
#      세로는 리본 꼭대기 7 · 머리 꼭대기 9.5 · 눈 25.5 · 턱 29.5, 턱 아래 드릴은 1/9
#    · 몸 겹(어깨부터 발끝): 가로 1/18.5, 세로 턱 29.5 · 허리 리본 38 · 치맛단 55 · 발바닥 62.5, 걸어가는 자세로 기운 몸은 줄마다 가운데를 옮겨 바로 세움
#  - 칸마다 많은 대표색의 원본 평균색, 금테·밝은 강조색과 어두운 선은 비율이 넘으면 살림
#  - 마지막에 좌우를 뒤집음 (게임 속 영웅은 오른쪽을 봄 → 지팡이를 든 손이 앞쪽(오른쪽)으로)
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from src import load

HERE = os.path.dirname(os.path.abspath(__file__))
_im = load()
SRC = _im[..., :3].astype(float)
FG = _im[..., 3] > 128
H0, W0 = FG.shape
YY, XX = np.mgrid[0:H0, 0:W0]

# ── 머리 겹 ──
CHIN = 257
_r, _g, _b = SRC[..., 0], SRC[..., 1], SRC[..., 2]
def _poly(pts):
    import cv2
    m = np.zeros((H0, W0), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
# 턱 아래로 내려오는 양쪽 드릴 머리: 대략 영역 안에서 머리카락 색(살구·주황, 살색·상아색·초록 드레스는 뺌)과 그 둘레 어두운 선
_hair = (_r > 140) & (_r - _b > 65) & (_g < _r)
_zone = (_poly([(425, 250), (548, 250), (540, 300), (532, 345), (522, 400), (440, 400), (420, 330)]) |
         _poly([(688, 250), (805, 250), (810, 300), (795, 352), (740, 352), (700, 300)])) & FG & (YY >= CHIN)
_hd = ndi.binary_closing(_hair & _zone, np.ones((7, 7)))
DRILLS = _zone & (_hd | (ndi.binary_dilation(_hd, iterations=4) & (SRC.sum(-1) < 240)))
HEADM = (FG & (YY < CHIN)) | DRILLS
BODYM = FG & ~HEADM & (YY >= CHIN - 10)

VYH = [(55, 7.0), (72, 9.5), (208, 25.5), (257, 29.5), (437, 49.5)]
CXH = 640
def lens_inv(u):
    """64칸 가로 거리 u → 원본 가로 거리: 가운데 8칸은 1/7.5, 바깥은 1/11"""
    a = abs(u)
    d = 7.5 * a if a <= 8 else 60 + (a - 8) * 11
    return d if u >= 0 else -d
def lens(d):
    a = abs(d)
    u = a / 7.5 if a <= 60 else 8 + (a - 60) / 11
    return u if d >= 0 else -u

# ── 몸 겹 ──
VYB = [(CHIN - 10, 28.8), (490, 38.0), (1020, 55.0), (1250, 62.5)]
CX = [(250, 655), (310, 690), (490, 712), (650, 680), (850, 600), (1000, 600), (1250, 650)]   # 줄마다 몸 가운데 (원본 x)
SXB = 1 / 18.5
EYES_SRC = [(610, 218), (670, 198)]

def cx_at(y): return float(np.interp(y, [p[0] for p in CX], [p[1] for p in CX]))

def inv_y(o, VY):
    ys = [p[1] for p in VY]; ss = [p[0] for p in VY]
    return float(np.interp(o, ys, ss, left=ss[0] + (o - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0]),
                           right=ss[-1] + (o - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2])))

def fwd(x, y, mirror=True):
    """원본 좌표 → 64칸 좌표 (머리 겹, 뒤집은 뒤)"""
    oy = float(np.interp(y, [p[0] for p in VYH], [p[1] for p in VYH]))
    ox = 32 + lens(x - CXH)
    return (64 - ox if mirror else ox), oy
def fwd_body(x, y, mirror=True):
    oy = float(np.interp(y, [p[0] for p in VYB], [p[1] for p in VYB]))
    ox = 32 + (x - cx_at(y)) * SXB
    return (64 - ox if mirror else ox), oy

def boxes(layer):
    B = {}
    for jy in range(64):
        if layer == 'head':
            ya, yb = inv_y(jy, VYH), inv_y(jy + 1, VYH)
        else:
            ya, yb = inv_y(jy, VYB), inv_y(jy + 1, VYB)
        y0, y1 = max(0, int(np.floor(ya))), min(H0, int(np.ceil(yb)))
        if y1 <= y0: continue
        for jx in range(64):
            if layer == 'head':
                xa, xb = CXH + lens_inv(jx - 32), CXH + lens_inv(jx + 1 - 32)
            else:
                cx = cx_at(0.5 * (ya + yb)); xa, xb = cx + (jx - 32) / SXB, cx + (jx + 1 - 32) / SXB
            B[(jx, jy)] = (max(0, int(np.floor(xa))), y0, min(W0, int(np.ceil(xb))), y1)
    return B

def palette(K):
    sub = SRC.copy(); sub[~FG] = 0
    q = Image.fromarray(sub.astype(np.uint8)).quantize(K + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * (K + 1)]).reshape(-1, 3)
    return IDX, PAL

def sample(layer, mask, IDX, PAL, accent, dark, cover):
    K1 = len(PAL)
    LUM = PAL @ np.array([0.3, 0.59, 0.11]); SAT = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 175) | ((SAT > 90) & (LUM > 90))
    DRK = LUM < 48
    out = np.zeros((64, 64, 4), np.uint8)
    for (jx, jy), (x0, y0, x1, y1) in boxes(layer).items():
        if x1 <= x0: continue
        mm = mask[y0:y1, x0:x1]
        if mm.size == 0 or mm.mean() < cover: continue
        ii = IDX[y0:y1, x0:x1][mm]
        cnt = np.bincount(ii, minlength=K1).astype(float)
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

def build(K=48, accent=0.3, dark_head=0.3, dark_body=0.4, cover=0.5, layers=False):
    IDX, PAL = palette(K)
    head = sample('head', HEADM, IDX, PAL, accent, dark_head, cover)
    body = sample('body', BODYM, IDX, PAL, accent, dark_body, cover)
    out = body.copy(); h = head[..., 3] > 0; out[h] = head[h]
    if layers: return out[:, ::-1].copy(), head[:, ::-1].copy(), body[:, ::-1].copy()
    return out[:, ::-1].copy()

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
    for n in ('vampire_hd.png', 'tamer_hd.png', 'gambler_hd.png'):
        a = np.array(Image.open(os.path.join(S, n)).convert('RGBA').crop((0, 0, 64, 64)))
        a[a[..., 3] < 128] = 0; res.append(a)
    return res

if __name__ == '__main__':
    o = build()
    print('eyes ->', [fwd(*e) for e in EYES_SRC])
    show(others() + [ring(o)], '/tmp/elem9_raw.png', 5)
