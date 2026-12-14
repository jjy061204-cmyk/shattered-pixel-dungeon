# 정령사 v11 3판 (12-14 저녁): 2판(down2 세 겹 축소 + make2 칠하기) 그림을 그대로 두고, 뭉개져 보이게 하는 칸만 골라 고침.
#  다시 칠하면 2판 느낌이 사라져서, make2가 만든 2판 밑그림 위에서 칸 단위로만 손봄:
#   ① 튀는 칸 정리: 둘레 8칸 가운데 자기와 비슷한 색(Lab 거리 < 13)이 하나 이하인 칸(치마의 흰 점, 금발 속 검은·분홍 점)은
#      둘레 칸들의 가운데 색으로. 선은 이어진 칸이 둘 이상이라 남음. 두 번 되풀이
#   ② 거의 검정인 초록(치마·소매 그늘)을 숲 초록 짙은 단까지만 올려, 흰 레이스가 검은 바탕에 튀지 않고 주름이 보이게
#   ③ 드릴·리본과 그 뒤 덩어리(얼굴·머리·몸) 사이 경계 칸을 짙게 해 같은 색끼리 붙어 하나로 뭉치지 않게
#  눈·입·목 아래·다리(손으로 찍은 곳)는 건드리지 않음.
import os
import numpy as np
from scipy import ndimage as ndi
from skimage.color import rgb2lab, lab2rgb
import make as M
from make2 import flat, paint, deepen, neck, legs, parts, LINE_RING, K2, GRIP, EYEC
from make2 import eye_pixels as _eye2

HERE = os.path.dirname(os.path.abspath(__file__))
N8 = [(dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]

# 4판 손질(12-14 밤): 꼬마 느낌을 살리려 눈 아래에 홍채 한 줄을 더해 눈을 한 칸 키움 (깜빡일 때 함께 감김)
EYE_ROW = {'left': [(28, 27, 'M'), (29, 27, 'B'), (30, 27, 'M')], 'right': [(35, 28, 'M'), (36, 28, 'B'), (37, 28, 'M')]}
def eye_pixels():
    out = list(_eye2())
    # 원래 둘째 줄(M B M)은 한 단 짙게(D M D)로 바꿔 위에서 아래로 짙음 → 밝음이 되게 (k는 색 이름)
    out = [(x, y, {'M': 'D', 'B': 'M'}.get(k, k) if (x, y) in ((28, 26), (29, 26), (30, 26), (35, 27), (36, 27), (37, 27)) else k) for (x, y, k) in out]
    return out + EYE_ROW['left'] + EYE_ROW['right']

def polish(o, prot):
    """조금만 손보는 꼬마 느낌: 얼굴 흰빛을 따뜻한 살빛으로, 볼에 홍조, 목·어깨의 새까만 칸을 짙은 갈색으로"""
    out = o.copy()
    lab = rgb2lab(o[..., :3] / 255.0)
    x0, y0, x1, y1 = 25, 21, 38, 32                                   # 얼굴 (머리카락 칸은 색이 진해 해당 없음)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not o[y, x, 3] or prot[y, x]: continue
            L, a, b = lab[y, x]
            if L > 62 and abs(a) < 8 and abs(b) < 12:                  # 흰빛·회빛 살 → 살구빛 살
                t = min(1.0, max(0.0, (L - 62) / 36))
                lo, hi = np.array([214, 168, 152]), np.array([255, 240, 228])
                out[y, x, :3] = (lo + (hi - lo) * t).astype(np.uint8)
    for (x, y) in ((27, 28), (28, 28), (29, 28), (35, 29), (36, 29)):     # 볼 홍조
        if o[y, x, 3]: out[y, x, :3] = (250, 178, 166) if (x, y) not in ((27, 28), (36, 29)) else (246, 196, 182)
    dark = (o[..., 3] > 0) & (o[..., :3].max(-1) < 24)
    YY, XX = np.mgrid[0:64, 0:64]
    dark &= (YY >= 29) & (YY <= 36) & (XX >= 26) & (XX <= 46)
    out[dark, :3] = (70, 32, 28)
    for (x, y, k) in eye_pixels(): out[y, x, :3] = M.EYEC[k]; out[y, x, 3] = 255
    return out

def make2_base():
    """make2.py의 __main__과 똑같이 2판 밑그림과 겹 지도를 만듦"""
    f, layer = flat()
    prot = np.zeros((64, 64), bool)
    for (x, y, k) in eye_pixels(): prot[y, x] = True
    for y in range(31, 37):
        for x in range(23, 45): prot[y, x] = True
    prot[54:63, 20:44] = True
    p = paint(f, prot)
    p = legs(neck(p))
    for (x, y, k) in eye_pixels(): p[y, x, :3] = M.EYEC[k]; p[y, x, 3] = 255
    return deepen(p, prot, 1.6), layer, prot

def despeckle(o, prot, thr=11.0, far=28.0, rounds=1):
    out = o.copy()
    for _ in range(rounds):
        A = out[..., 3] > 0
        lab = rgb2lab(out[..., :3] / 255.0)
        new = out.copy(); n_fix = 0
        for y in range(64):
            for x in range(64):
                if not A[y, x] or prot[y, x]: continue
                nb = [(x + dx, y + dy) for dx, dy in N8 if 0 <= x + dx < 64 and 0 <= y + dy < 64 and A[y + dy, x + dx]]
                if len(nb) < 5: continue                                   # 바깥 가장자리 칸은 그대로
                d = [np.linalg.norm(lab[Y, X] - lab[y, x]) for X, Y in nb]
                if sum(1 for v in d if v < thr) == 0:
                    L = np.array([lab[Y, X] for X, Y in nb])
                    med = L[np.argmin([np.abs(L - l).sum() for l in L])]   # 둘레 가운데 색(메도이드)
                    if np.linalg.norm(med - lab[y, x]) < far: continue    # 둘레와 크게 다르지 않으면 결(texture)로 보고 둠
                    new[y, x, :3] = np.clip(lab2rgb(med[None, None])[0, 0] * 255, 0, 255).astype(np.uint8); n_fix += 1
        out = new
        print('despeckle fixed', n_fix)
    return out

def lift_green(o, prot, floor):
    """거의 검정인 초록 칸의 밝기를 floor(칸마다 Lab L)까지 올림 (색조는 그대로, 원래 어두운 차이는 조금 남김)"""
    lab = rgb2lab(o[..., :3] / 255.0)
    A = (o[..., 3] > 0) & ~prot
    greenish = lab[..., 1] < -2                                              # 초록 쪽 (a < 0)
    sel = A & greenish & (lab[..., 0] < floor)
    lab[sel, 0] = floor[sel] - (floor[sel] - lab[sel, 0]) * 0.35
    out = o.copy()
    out[sel, :3] = np.clip(lab2rgb(lab)[sel] * 255, 0, 255).astype(np.uint8)
    return out

def hair_shadow(o, prot, P):
    """머리·드릴 윗부분(리본 밖)의 거의 검은 칸은 금발 그늘(적갈색)로 — 금발 속 검은 얼룩을 없앰"""
    lab = rgb2lab(o[..., :3] / 255.0)
    YY = np.mgrid[0:64, 0:64][0]
    H = (P['head'] | P['drillL'] | P['drillR']) & ~prot
    sel = H & (lab[..., 0] < 20) & (YY < 40)
    out = o.copy()
    for y, x in zip(*np.nonzero(sel)):
        L = lab[y, x, 0]
        out[y, x, :3] = (84, 38, 34) if L < 24 else ((122, 62, 50) if L < 40 else (166, 96, 72))
    print('hair shadow', int(sel.sum()))
    return out

def separate(o, P, k=0.75):
    lab = rgb2lab(o[..., :3] / 255.0)
    out = o.copy(); A = o[..., 3] > 0
    for front in ('drillL', 'drillR', 'bowL', 'bowR'):
        F = P[front]
        edge = F & ndi.binary_dilation(A & ~F & ~P['drillL'] & ~P['drillR'] & ~P['bowL'] & ~P['bowR'], np.ones((3, 3)))
        edge &= ~ndi.binary_dilation(~A, np.ones((3, 3)))
        for y, x in zip(*np.nonzero(edge)):
            l = lab[y, x].copy(); l[0] *= k
            out[y, x, :3] = np.clip(lab2rgb(l[None, None])[0, 0] * 255, 0, 255).astype(np.uint8)
    return out

if __name__ == '__main__':
    d, layer, prot = make2_base()
    np.save('/tmp/e15_v2base.npy', d)
    d = despeckle(d, prot)
    P = parts(d, layer)
    d = hair_shadow(d, prot, P)
    floor = np.full((64, 64), 22.0)                       # 몸(치마·소매) 그늘
    floor[P['bowL'] | P['bowR']] = 36.0                  # 리본은 숲 초록이 보이게
    floor[P['head'] | P['drillL'] | P['drillR']] = 28.0
    d = lift_green(d, prot, floor)
    d = separate(d, P)
    d = polish(d, prot)
    np.save(os.path.join(HERE, 'base.npy'), d)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **P)
