# 도박사: 잘라 낸 GPT 그림(cut.png)을 뱀파이어·테이머와 같은 꼬마 비율 64x64로 옮김
#  - 머리(모자~턱)는 크게, 몸(턱~발)은 작게, 카드 쥔 손은 그 사이 크기로 따로 옮김
#  - 원본 색을 대표색 몇 개로 묶은 뒤 칸마다 가장 많은 대표색을 고름 (평균으로 뭉개지지 않게)
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

K = int(sys.argv[1]) if len(sys.argv) > 1 else 28
cut = Image.open('cut.png').convert('RGBA')
A = np.array(cut)[..., 3] > 128
H0, W0 = A.shape
rgb = Image.new('RGB', cut.size, (0, 0, 0)); rgb.paste(cut, mask=cut.split()[3])
q = rgb.quantize(K, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
IDX = np.array(q).astype(int)
PAL = np.array(q.getpalette()[:3 * K]).reshape(-1, 3)
LUM = PAL @ np.array([0.3, 0.59, 0.11])
LINE = set(np.argsort(LUM)[:2].tolist())           # 가장 어두운 두 색 = 외곽선·그림자
YY, XX = np.mgrid[0:H0, 0:W0]

CHIN = 330                       # 턱 (잘라 낸 그림 좌표)
HEAD_ROW0, CHIN_ROW, FOOT_ROW = 2, 29, 63
sH = (CHIN_ROW - HEAD_ROW0) / CHIN
sB = (FOOT_ROW - CHIN_ROW) / (H0 - CHIN)
CXH, CXB = 492, 470              # 머리·몸 가운데 x
HAND = (XX >= 640) & (XX <= 820) & (YY >= 150) & (YY <= 350)
HEAD = (YY < CHIN) & ~HAND
BODY = ~HEAD & ~HAND
sC = 0.062
HX0, HY0 = 640, 150              # 손 상자 왼쪽 위 → 출력 (44, 15)
HOX, HOY = 43.5, 14.0

def mode(mask, fx, fy):
    out = np.full((64, 64), -1, int)
    for oy in range(64):
        yr = fy(oy)
        if yr is None: continue
        y0 = int(np.clip(round(yr[0]), 0, H0)); y1 = max(y0 + 1, int(np.clip(round(yr[1]), 0, H0)))
        for ox in range(64):
            xr = fx(ox)
            x0 = int(np.clip(round(xr[0]), 0, W0)); x1 = max(x0 + 1, int(np.clip(round(xr[1]), 0, W0)))
            m = mask[y0:y1, x0:x1] & A[y0:y1, x0:x1]
            if m.size == 0 or m.sum() < 0.45 * m.size: continue
            ii = IDX[y0:y1, x0:x1][m]
            cnt = np.bincount(ii, minlength=K).astype(float)
            line = sum(cnt[l] for l in LINE)
            for l in LINE: cnt[l] = 0
            if cnt.sum() < 0.3 * ii.size:
                out[oy, ox] = min(LINE, key=lambda l: LUM[l]) if line > 0 else -1
                continue
            out[oy, ox] = int(cnt.argmax())
    return out

hx = lambda ox: (CXH + (ox - 32) / sH, CXH + (ox + 1 - 32) / sH)
hy = lambda oy: None if oy > CHIN_ROW + 1 else (( oy - HEAD_ROW0) / sH, (oy + 1 - HEAD_ROW0) / sH)
bx = lambda ox: (CXB + (ox - 32) / sB, CXB + (ox + 1 - 32) / sB)
by = lambda oy: None if oy < CHIN_ROW - 1 else (CHIN + (oy - CHIN_ROW) / sB, CHIN + (oy + 1 - CHIN_ROW) / sB)
cx = lambda ox: (HX0 + (ox - HOX) / sC, HX0 + (ox + 1 - HOX) / sC)
cy = lambda oy: (HY0 + (oy - HOY) / sC, HY0 + (oy + 1 - HOY) / sC)
L = np.full((64, 64), -1, int)
for part in (mode(BODY, bx, by), mode(HEAD, hx, hy), mode(HAND, cx, cy)):
    L[part >= 0] = part[part >= 0]
img = np.zeros((64, 64, 4), np.uint8)
m = L >= 0
img[m, :3] = PAL[L[m]]; img[m, 3] = 255
np.save('lab.npy', L); np.save('pal.npy', PAL)
Image.fromarray(img).save('base_raw.png')
b = Image.new('RGBA', (64, 64), (190, 190, 200, 255)); b.alpha_composite(Image.fromarray(img))
b.resize((384, 384), Image.NEAREST).save('base_raw_x6.png')
print('sH', sH, 'sB', sB, 'pixels', m.sum())
