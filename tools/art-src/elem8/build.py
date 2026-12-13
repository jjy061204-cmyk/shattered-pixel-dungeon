# 정령사 새 인게임 도트 2단계: down.py 밑그림 → 다른 HD 영웅(뱀파이어·테이머·도박사)과 같은 손질
#  1) 대표색 정리(튀는 색은 되돌림) · 안쪽 빈칸 메움 · 부스러기·외톨이 점 정리 (얼굴은 그대로)
#     (heroes3/ramps.py의 12단 명암 다시 칠하기도 해 봤지만, 몸이 너무 어두워져서 원본 색을 그대로 씀)
#  2) 눈(속눈썹·초록 홍채 2줄·반짝임·처진 눈꼬리)·입·에메랄드 보석, 흰 스타킹과 리본 달린 초록 구두를 손으로 다시 찍음
#  결과: base.npy (테두리 없음) — anim8.py가 이걸로 동작 시트를 만듦
import os
import numpy as np
from collections import Counter
from scipy import ndimage as ndi
from PIL import Image
from down import build, ring, show, others

HERE = os.path.dirname(os.path.abspath(__file__))

# ── 눈: 속눈썹 4칸 + 바깥 눈꼬리가 한 칸 처짐(차분하고 성숙한 눈매), 홍채 2줄(위 짙게·가운데 반짝임, 아래 밝게) ──
EYEC = dict(L=(30, 20, 16), D=(30, 98, 50), M=(84, 156, 70), B=(160, 210, 108), H=(255, 255, 255))
EYES = [(27, -1), (35, 1)]     # (홍채 왼쪽 칸, 바깥쪽 방향)  down.fwd: 눈 가운데 28.8 / 35.7
EYE_Y = 19                      # 속눈썹 줄 (홍채 20~21)
def eye_pixels():
    out = []
    for x0, side in EYES:
        outer = x0 - 1 if side < 0 else x0 + 3
        for x in range(min(x0, outer), max(x0 + 2, outer) + 1): out.append((x, EYE_Y, 'L'))
        out.append((outer, EYE_Y + 1, 'L'))
        for i in range(3):
            out.append((x0 + i, EYE_Y + 1, 'H' if i == 1 else 'D'))
            out.append((x0 + i, EYE_Y + 2, 'B' if i == 1 else 'M'))
    return out

def put(o, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: o[y, x, :3] = c; o[y, x, 3] = 255

def quant(o, K):
    a = o[..., 3] > 0
    im = Image.fromarray(o[..., :3]).quantize(K, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    q = o.copy(); q[..., :3] = np.array(im); q[~a] = 0
    d = np.abs(q[..., :3].astype(int) - o[..., :3].astype(int)).sum(-1)
    back = a & (d > 70); q[back] = o[back]
    return q

def despeckle(img, keep):
    o = img.copy(); m = img[..., 3] > 0
    for y in range(1, 63):
        for x in range(1, 63):
            if not m[y, x] or keep[y, x]: continue
            c = tuple(img[y, x, :3])
            nb = [tuple(img[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx]]
            if len(nb) < 4 or c in nb: continue
            col, cnt = Counter(nb).most_common(1)[0]
            if cnt >= 3: o[y, x, :3] = col
    return o

FACE = np.zeros((64, 64), bool); FACE[17:26, 25:40] = True

def flat(K=40, rounds=2, dark=0.6):
    o = build(dark=dark)
    o = quant(o, K)
    a = o[..., 3] > 0
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        o[holes] = o[iy[holes], ix[holes]]
    lab, n = ndi.label(o[..., 3] > 0)
    for k in range(1, n + 1):
        if (lab == k).sum() <= 4: o[lab == k] = 0
    for _ in range(rounds): o = despeckle(o, FACE)
    return o

LINE = (14, 20, 14)        # 테두리: 초록빛이 도는 검정

def draw_eyes(o):
    for (x, y, k) in eye_pixels(): put(o, x, y, EYEC[k])
    return o

# ── 손으로 찍는 부분 ──
G0, G1, G2 = (40, 52, 30), (80, 98, 54), (124, 142, 80)          # 올리브 초록 (원본 드레스·구두 색)
GEM, GEM_L, GEM_D, GEM_H = (54, 178, 108), (120, 226, 160), (20, 96, 58), (232, 255, 236)
AU1, AU2 = (176, 120, 52), (238, 194, 108)                          # 금테
W0, W1, W2 = (250, 246, 238), (228, 220, 214), (188, 176, 174)    # 흰 스타킹
MOUTH = (214, 150, 140)

def gem2(o, x, y):
    """리본 가운데의 작은 에메랄드 (2x2, 왼쪽 위 반짝임)"""
    put(o, x, y, GEM_H); put(o, x + 1, y, GEM_L); put(o, x, y + 1, GEM); put(o, x + 1, y + 1, GEM_D)

def legs(o):
    """치맛단 아래: 흰 스타킹 → 에메랄드 박힌 초록 리본 → 흰 발등 → 초록 구두코·금테·밑창 (원본 그림의 메리제인 구두)"""
    o[56:, 26:40] = 0
    rows = {
        56: {28: G1, 29: G2, 30: GEM, 31: G2,      34: G2, 35: GEM, 36: G2, 37: G1},
        57: {28: G0, 29: G1, 30: AU2, 31: G1,      34: G1, 35: AU2, 36: G1, 37: G0},
        58: {29: W1, 30: W0, 31: W2,               34: W2, 35: W0, 36: W1},
        59: {29: G1, 30: W1, 31: G0,               34: G0, 35: W1, 36: G1},
        60: {28: G1, 29: G2, 30: G2, 31: G0,       34: G0, 35: G2, 36: G2, 37: G1},
        61: {28: AU1, 29: AU2, 30: AU2, 31: AU1,   34: AU1, 35: AU2, 36: AU2, 37: AU1},
        62: {28: G0, 29: G0, 30: G0, 31: G0,       34: G0, 35: G0, 36: G0, 37: G0},
    }
    for y, row in rows.items():
        for x, c in row.items(): put(o, x, y, c)
    # 치맛단 바로 아래 스타킹 (55줄에 비는 칸만)
    for x, c in ((29, W2), (30, W0), (31, W1), (34, W1), (35, W0), (36, W2)):
        if o[55, x, 3] == 0: put(o, x, 55, c)
    return o

def touch(o):
    o = draw_eyes(o)
    # 눈 사이 아래 얼굴의 튀는 붉은 칸 → 살색, 작은 입
    put(o, 37, 22, (176, 84, 74)); put(o, 38, 22, tuple(int(v) for v in o[22, 39, :3]))   # 오른쪽 옆머리의 튀는 검붉은 칸
    put(o, 32, 23, MOUTH)
    gem2(o, 21, 10); gem2(o, 40, 10)                  # 머리 양쪽 리본
    put(o, 33, 27, GEM_L); put(o, 33, 28, GEM_D)       # 목 아래 리본
    put(o, 33, 36, GEM_L); put(o, 33, 37, GEM)         # 허리 리본
    legs(o)
    return o

if __name__ == '__main__':
    f = flat()
    o = touch(f.copy())
    np.save(os.path.join(HERE, 'base.npy'), o)
    show(others() + [ring(o, LINE)], '/tmp/elem8_base.png', 5)
