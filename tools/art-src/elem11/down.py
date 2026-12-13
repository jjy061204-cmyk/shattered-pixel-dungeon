# 정령사 인게임 도트 v11 1단계 — 테이머·마법 기사·도박사와 같은 방법(heroes3/down3.py)으로 처음부터:
#  캐릭터 선택 그림(사용자가 준 GPT 전신 그림 = splash3/elem_gpt_src.png, 지팡이·정령 빛방울은 elem9/src.py로 지운 것)을
#  뱀파이어 비율의 꼬마 그림으로 휘어 64칸으로 줄임. 칸마다 '가장 많은 대표색'(금테·밝은 강조색·어두운 선은 비율이 넘으면 살림)의
#  원본 평균색. 게임 속 영웅은 오른쪽을 보므로 좌우를 뒤집음
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'elem9'))
import src as SRC9

_o = np.ascontiguousarray(SRC9.load()[:, ::-1])
FG = _o[..., 3] > 128
H0, W0 = FG.shape

BODY_R = 3
def thicken_lines(rgb, fg):
    """원본의 가는 외곽선·주름선을 64칸 한 칸 크기에 맞춰 굵게 (줄여도 선이 칸의 절반쯤을 차지해 살아남게).
    머리는 칸이 작아 아주 조금(반지름 1), 몸은 칸이 커서 더(반지름 3), 다리 3"""
    import cv2
    L = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(float)
    bl = cv2.GaussianBlur(L, (0, 0), 4)
    line = ((L < bl - 22) & (L < 115) & fg).astype(np.uint8)
    out = rgb.copy()
    yy = np.arange(rgb.shape[0])[:, None]
    for r, band in ((1, yy < 250), (BODY_R, (yy >= 250) & (yy < 1030)), (3, yy >= 1030)):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        m = cv2.dilate(line, k).astype(bool) & fg & np.broadcast_to(band, fg.shape)
        mn = cv2.erode(rgb, k)
        out[m] = mn[m]
    return out

SRC = thicken_lines(np.ascontiguousarray(_o[..., :3]), FG).astype(float)

# 세로 기준점 (원본 y → 64칸 y): 리본 꼭대기 · 눈 · 턱(뱀파이어 비율 25.5·29.5) · 허리 리본 · 치맛단 · 발바닥
VY = [(58, 6.5), (208, 25.5), (258, 29.5), (490, 37.0), (1015, 55.0), (1268, 62.5)]
# 가로 (원본 y, 배율, 가운데 x): 머리는 크게, 윗몸·치마·다리는 줄마다 따로 (기운 몸을 바로 세움)
HX = [(258, 0.120, 570), (330, 0.076, 560), (490, 0.076, 525), (700, 0.056, 600), (1000, 0.056, 605), (1080, 0.064, 560), (1268, 0.064, 555)]
EYES_SRC = [(542, 198), (598, 218)]

def sx_cx(y):
    ys = [h[0] for h in HX]
    return float(np.interp(y, ys, [h[1] for h in HX])), float(np.interp(y, ys, [h[2] for h in HX]))

def fy(o):
    ys = [p[1] for p in VY]; ss = [p[0] for p in VY]
    if o <= ys[0]: return ss[0] + (o - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0])
    if o >= ys[-1]: return ss[-1] + (o - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2])
    return float(np.interp(o, ys, ss))

def fwd(x, y):
    oy = float(np.interp(y, [p[0] for p in VY], [p[1] for p in VY]))
    sx, cx = sx_cx(y)
    return 32 + (x - cx) * sx, oy

def boxes():
    B = {}
    for jy in range(64):
        ya, yb = fy(jy), fy(jy + 1)
        sx, cx = sx_cx(0.5 * (ya + yb))
        y0, y1 = max(0, int(np.floor(ya))), min(H0, int(np.ceil(yb)))
        for jx in range(64):
            xa, xb = cx + (jx - 32) / sx, cx + (jx + 1 - 32) / sx
            B[(jx, jy)] = (max(0, int(np.floor(xa))), y0, min(W0, int(np.ceil(xb))), y1)
    return B

def build(K=44, accent=0.3, dark=0.5, dark_body=None):
    sub = SRC.copy(); sub[~FG] = 0
    q = Image.fromarray(sub.astype(np.uint8)).quantize(K + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * (K + 1)]).reshape(-1, 3)
    LUM = PAL @ np.array([0.3, 0.59, 0.11]); SAT = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 150) | ((SAT > 90) & (LUM > 70))
    DRK = LUM < 40
    out = np.zeros((64, 64, 4), np.uint8)
    for (jx, jy), (x0, y0, x1, y1) in boxes().items():
        if x1 <= x0 or y1 <= y0: continue
        mm = FG[y0:y1, x0:x1]
        if mm.size == 0 or mm.mean() < 0.5: continue
        ii = IDX[y0:y1, x0:x1][mm]
        cnt = np.bincount(ii, minlength=K + 1).astype(float)
        k = int(cnt.argmax())
        if not ACC[k]:
            ca = np.where(ACC, cnt, 0)
            if ca.max() >= accent * cnt.sum(): k = int(ca.argmax())
        dk = dark if (dark_body is None or jy < 30) else dark_body
        if dk > 0 and not DRK[k]:
            cd = np.where(DRK, cnt, 0)
            if cd.sum() >= dk * cnt.sum(): k = int(cd.argmax())
        sel = (IDX[y0:y1, x0:x1] == k) & mm
        out[jy, jx, :3] = SRC[y0:y1, x0:x1][sel].mean(0); out[jy, jx, 3] = 255
    return out

RING = (16, 10, 18)
def ring(a, col=RING):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = tuple(col) + (255,); return a

if __name__ == '__main__':
    o = build(); np.save('/tmp/e11_raw.npy', ring(o))
    print('eyes', [fwd(*e) for e in EYES_SRC])
