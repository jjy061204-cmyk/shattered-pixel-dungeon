# 정령사 인게임 도트 v11 2판 1단계 — 세 겹(머리·앞팔·몸)으로 나눠 따로 휘어 줄임 (앞 판 down.py의 한 겹 방식은
# 턱 아래 드릴 머리가 윗몸 비율로 납작해져 옆으로 뻗은 덩어리가 되고, 몸이 기울어 자세가 어색했음)
#  - 머리 겹(얼굴·앞머리·리본·드릴 머리 전체): 가로세로 같은 배율 0.115로, 기운 고개를 10도 바로 세움 → 드릴이 어깨 아래로 길게 늘어짐
#  - 몸 겹: 턱 31 · 허리 리본 39 · 치맛단 53 · 발바닥 62.5, 줄마다 실루엣 가운데에 맞춰 바로 세움, 다리가 보이게 치맛단을 올림
#  - 앞팔 겹(지팡이를 쥔 들어 올린 팔·소맷자락·장갑): 몸과 같은 휨, 드릴 머리 앞에 놓임
#  칸마다 10x10 점을 원본에서 뽑아, 가장 많은 대표색(금테·밝은 색·어두운 선은 비율이 넘으면 살림)의 평균색
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'elem9'))
import src as SRC9

_o = np.ascontiguousarray(SRC9.load()[:, ::-1])        # 지팡이·빛방울 지운 선택 그림, 좌우 뒤집음
FG = _o[..., 3] > 128
H0, W0 = FG.shape
YYs, XXs = np.mgrid[0:H0, 0:W0]

def thicken_lines(rgb, fg, radii=((1, 0, 258), (3, 258, 1010), (1, 1010, 9999))):
    """가는 선을 64칸 한 칸 크기에 맞춰 굵힘 (줄여도 부위마다 짙은 선이 남게)"""
    L = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(float)
    bl = cv2.GaussianBlur(L, (0, 0), 4)
    line = ((L < bl - 22) & (L < 115) & fg).astype(np.uint8)
    out = rgb.copy()
    for r, y0, y1 in radii:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        m = cv2.dilate(line, k).astype(bool) & fg & (YYs >= y0) & (YYs < y1)
        out[m] = cv2.erode(rgb, k)[m]
    return out

SRC = thicken_lines(np.ascontiguousarray(_o[..., :3]), FG)

# ── 겹 나누기 (원본 좌표) ──
_lab = rgb2lab(_o[..., :3] / 255.0)
_hairish = ((_lab[..., 1] > 1) & (_lab[..., 2] > 9)) | (_lab[..., 0] < 32)
def _poly(pts):
    m = np.zeros((H0, W0), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
DRILLS = (_poly([(395, 230), (520, 230), (520, 300), (505, 400), (400, 400)]) |
          _poly([(650, 200), (800, 200), (800, 410), (690, 410), (660, 330)]))
ARMBOX = _poly([(705, 335), (915, 335), (915, 565), (705, 565)])
HEADL = FG & ((YYs < 258) | (DRILLS & _hairish))
ARML = FG & ARMBOX & ~(DRILLS & _hairish & (YYs < 395))
HEADL &= ~ARML
BODYL = FG & ~HEADL & ~ARML

# ── 겹마다 휨 (64칸 좌표 → 원본 좌표) ──
HC = (570.0, 208.0); HO = (32.5, 25.5); HS = 0.115; HROT = np.radians(10)
def map_head(X, Y):
    u, v = (X - HO[0]) / HS, (Y - HO[1]) / HS
    c, s = np.cos(HROT), np.sin(HROT)
    return HC[0] + c * u - s * v, HC[1] + s * u + c * v

VYB = [(258, 31.0), (490, 39.0), (1015, 53.0), (1268, 62.5)]
SXB = [(258, 0.080), (490, 0.080), (650, 0.058), (1000, 0.058), (1060, 0.066), (1268, 0.066)]
CXB = [(258, 565), (330, 550), (490, 515), (650, 600), (1000, 612), (1080, 565), (1268, 555)]
def _interp(y, pts):
    return np.interp(y, [p[0] for p in pts], [p[1] for p in pts])
def map_body(X, Y):
    ys = np.array([p[1] for p in VYB]); ss = np.array([p[0] for p in VYB])
    sy = np.interp(Y, ys, ss, left=np.nan)
    lo = Y < ys[0]
    sy = np.where(lo, ss[0] + (Y - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0]), sy)
    hi = Y > ys[-1]
    sy = np.where(hi, ss[-1] + (Y - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2]), sy)
    return _interp(sy, CXB) + (X - 32) / _interp(sy, SXB), sy

LAYERS = [('arm', ARML, map_body), ('head', HEADL, map_head), ('body', BODYL, map_body)]
N = 10

def samples():
    """칸마다 (겹 이름, 뽑은 원본 점들의 [y, x]) — 위 겹부터 덮개가 절반 넘으면 그 겹"""
    sub = (np.arange(N) + 0.5) / N
    out = {}
    for Y in range(64):
        for X in range(64):
            gx, gy = np.meshgrid(X + sub, Y + sub)
            for name, mask, fn in LAYERS:
                sx, sy = fn(gx.ravel(), gy.ravel())
                ix = np.clip(np.rint(sx).astype(int), 0, W0 - 1); iy = np.clip(np.rint(sy).astype(int), 0, H0 - 1)
                ok = (sx >= 0) & (sx < W0) & (sy >= 0) & (sy < H0)
                ins = ok & mask[iy, ix]
                if ins.mean() >= 0.5:
                    out[(X, Y)] = (name, iy[ins], ix[ins]); break
    return out

CELLS = samples()

def build(K=44, accent=0.3, dark=0.4, dark_body=0.55):
    sub = SRC.copy(); sub[~FG] = 0
    q = Image.fromarray(sub).quantize(K + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * (K + 1)]).reshape(-1, 3)
    LUM = PAL @ np.array([0.3, 0.59, 0.11]); SAT = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 150) | ((SAT > 90) & (LUM > 70))
    DRK = LUM < 40
    out = np.zeros((64, 64, 4), np.uint8); layer = np.zeros((64, 64), '<U4')
    for (X, Y), (name, iy, ix) in CELLS.items():
        ii = IDX[iy, ix]
        cnt = np.bincount(ii, minlength=K + 1).astype(float)
        k = int(cnt.argmax())
        if not ACC[k]:
            ca = np.where(ACC, cnt, 0)
            if ca.max() >= accent * cnt.sum(): k = int(ca.argmax())
        dk = dark if name == 'head' else (0.75 if Y >= 54 else dark_body)   # 다리(흰 스타킹)는 선에 묻히지 않게
        if not DRK[k]:
            cd = np.where(DRK, cnt, 0)
            if cd.sum() >= dk * cnt.sum(): k = int(cd.argmax())
        sel = ii == k
        out[Y, X, :3] = SRC[iy[sel], ix[sel]].mean(0); out[Y, X, 3] = 255; layer[Y, X] = name
    return out, layer

def fwd_head(x, y):
    u, v = x - HC[0], y - HC[1]
    c, s = np.cos(-HROT), np.sin(-HROT)
    return HO[0] + (c * u - s * v) * HS, HO[1] + (s * u + c * v) * HS

RING = (16, 10, 18)
def ring(a, col=RING):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = tuple(col) + (255,); return a

if __name__ == '__main__':
    o, layer = build()
    np.save('/tmp/e12_raw.npy', ring(ring(o, (40, 26, 30))))
    print('eyes', [tuple(round(float(v), 1) for v in fwd_head(*e)) for e in [(542, 198), (598, 218)]])
    print('glove', [round(float(v), 1) for v in (_interp(415, CXB) + 0, 0)])
