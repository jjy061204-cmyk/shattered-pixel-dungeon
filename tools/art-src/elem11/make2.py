# 정령사 v11 2판 2단계: down2.py의 세 겹 축소 → 대표색 정리·빈칸·외톨이 점 정리 → 재질별 12단 명암 사다리(heroes3/ramps.py)
# → 뱀파이어처럼 명암을 깊게(어두운 곳은 더 깊게·숲 초록으로, 밝은 곳은 더 밝게, 중간 채도는 조금 올림) → 눈·목 아래 손질
import os
import numpy as np
from collections import Counter
from scipy import ndimage as ndi
from skimage.color import rgb2lab, lab2rgb
import down2 as D
import make as M          # quant / despeckle / build_ramps / tint 은 1판과 같음

HERE = os.path.dirname(os.path.abspath(__file__))
M.D.SRC = D.SRC.astype(float); M.D.FG = D.FG          # 사다리는 같은 원본(뒤집고 선 굵힌 것)에서 뽑음

FACE = np.zeros((64, 64), bool); FACE[21:32, 25:42] = True

def flat(K=40, rounds=2):
    o, layer = D.build()
    o = M.quant(o, K)
    a = o[..., 3] > 0
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        o[holes] = o[iy[holes], ix[holes]]; layer[holes] = layer[iy[holes], ix[holes]]
    lab, n = ndi.label(o[..., 3] > 0)
    for k in range(1, n + 1):
        if (lab == k).sum() <= 4: o[lab == k] = 0; layer[lab == k] = ''
    for _ in range(rounds): o = M.despeckle(o, FACE)
    return o, layer

def paint(base, prot, alpha=0.4, sharpen=0.75):
    a = base[..., 3] > 0
    km, ramps = M.build_ramps()
    ramps = M.tint(ramps, M.PERSONAL, M.TINT)
    SRCF = D.SRC.astype(float)
    Ld = np.zeros((64, 64)); fam = -np.ones((64, 64), int); dark = np.zeros((64, 64), bool)
    for (X, Y), (name, iy, ix) in D.CELLS.items():
        if not a[Y, X] or prot[Y, X] or len(iy) < 3: continue
        cs = SRCF[iy, ix]; cur = base[Y, X, :3].astype(float)
        near = cs[np.argsort(np.abs(cs - cur).sum(1))[:max(3, len(cs) // 2)]]
        S = rgb2lab((near.mean(0) / 255.0)[None, None])[0, 0]
        Lbox = rgb2lab((cs.mean(0) / 255.0)[None, None])[0, 0][0]
        Cl = rgb2lab((cur / 255.0)[None, None])[0, 0]
        if Cl[0] < 12: dark[Y, X] = True; continue
        Ld[Y, X] = 0.5 * S[0] + 0.5 * Cl[0] + alpha * (Lbox - S[0])
        fam[Y, X] = km.predict(np.array([[S[1], S[2], 0.25 * S[0]]]))[0]
    use = fam >= 0
    w = ndi.gaussian_filter(use.astype(float), 1.0)
    Lb = ndi.gaussian_filter(np.where(use, Ld, 0), 1.0) / np.maximum(w, 1e-3)
    Ls = np.where(use, Ld + sharpen * (Ld - Lb), 0)
    out = base.copy()
    for y, x in zip(*np.where(use)):
        r = ramps[fam[y, x]]
        i = int(np.argmin(np.abs(r[:, 0] - Ls[y, x])))
        out[y, x, :3] = np.clip(lab2rgb(r[i][None, None])[0, 0] * 255, 0, 255).astype(np.uint8)
    out[dark, :3] = M.LINE
    return out

def deepen(o, keep, amt=1.0):
    """뱀파이어처럼 명암을 깊게: 어두운 쪽은 더 깊게(숲 초록·적갈색 그늘), 밝은 쪽은 살짝만 밝게(금발이 하얗게 날아가지 않게),
    중간 밝기의 채도를 올림"""
    a = (o[..., 3] > 0) & ~keep
    lab = rgb2lab(o[..., :3] / 255.0)
    L = lab[..., 0] / 100
    t = np.clip((0.62 - L) / 0.62, 0, 1)
    L2 = L * (1 - 0.42 * amt * t ** 1.2)                       # 그늘을 깊게
    h = np.clip((L - 0.62) / 0.38, 0, 1)
    L2 = L2 + 0.05 * amt * h * (1 - h) * 4                     # 밝은 곳은 살짝
    sat = 1 + 0.3 * amt * np.exp(-((L - 0.55) / 0.22) ** 2)
    lab2 = lab.copy(); lab2[..., 0] = np.clip(L2, 0, 0.97) * 100; lab2[..., 1] *= sat; lab2[..., 2] *= sat
    rgb = np.clip(lab2rgb(lab2) * 255, 0, 255).astype(np.uint8)
    out = o.copy(); out[a, :3] = rgb[a]
    return out

# ── 눈: 고개를 10도 바로 세워 오른눈이 한 칸만 낮음 ──
EYES = [(28, 24, -1), (35, 25, 1)]
def eye_pixels():
    out = []
    for x0, y, side in EYES:
        for i in range(3):
            out.append((x0 + i, y, 'L'))
            out.append((x0 + i, y + 1, 'H' if i == 1 else 'D'))
            out.append((x0 + i, y + 2, 'B' if i == 1 else 'M'))
        out.append((x0 - 1 if side < 0 else x0 + 3, y, 'L'))
    return out

# ── 목·가슴 손질 (줄이면 검게 뭉개지는 곳): 목 · 흰 레이스 깃 · 목 리본과 에메랄드 · 드러난 어깨 · 어깨 트인 보디스의 금테 ──
NECK = [  # x 23~43, y 31~36
    "..........uttu........",
    ".......xyzzyzzyx......",
    "....uts.hjigRjih.stu..",
    "..utsss.hiigriih.sssut",
    ".usssss..hh..hh..sssss",
    "Kacacacacag.ygacacacac",
]
MOUTH = [(33, 29, (196, 120, 112))]
def neck(o):
    for j, row in enumerate(NECK):
        for i, ch in enumerate(row):
            if ch in M.NECKPAL: o[31 + j, 23 + i, :3] = M.NECKPAL[ch]; o[31 + j, 23 + i, 3] = 255
    for (x, y, c) in MOUTH: o[y, x, :3] = c
    return o

# ── 다리: 치맛단 아래 흰 스타킹 → 에메랄드 박힌 초록 리본 → 흰 발등 → 짙은 초록 구두(금테) — 걸음 동작에서 두 발이 또렷하게 ──
LEGPAL = {'W': (252, 248, 240), 'w': (226, 218, 208), 'v': (170, 158, 152), 'g': (22, 34, 22), 'h': (44, 66, 38),
          'i': (78, 108, 60), 'j': (120, 152, 84), 'e': (70, 214, 140), 'E': (200, 255, 222), 'a': (150, 100, 42), 'c': (232, 186, 96)}
LEG = [  # 한 발 (6칸), 위에서 아래로 y 54~62
    ".vwWv.",
    ".vwWv.",
    ".vwWw.",
    "hjiEjh",
    "gijeih",
    ".vWwv.",
    "hiijih",
    "gaccag",
    ".gggg.",
]
def legs(o):
    o[54:63, 20:44] = 0
    for x0 in (23, 35):
        for j, row in enumerate(LEG):
            for i, ch in enumerate(row):
                if ch in LEGPAL: o[54 + j, x0 + i, :3] = LEGPAL[ch]; o[54 + j, x0 + i, 3] = 255
    return o

# ── 동작용 값 (anim12.py가 씀) ──
LINE_RING = M.LINE_RING; K2 = M.K2
GRIP = (53, 36)                      # 들어 올린 앞손(흰 장갑) — 지팡이를 쥔 자리
EYEC = M.EYEC
def parts(base, layer):
    A = base[..., 3] > 0
    YY, XX = np.mgrid[0:64, 0:64]
    box = lambda x0, y0, x1, y1: (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
    hl = A & (layer == 'head')
    bowL = hl & box(15, 9, 25, 22)
    bowR = hl & box(38, 5, 51, 19)
    drillL = hl & ~bowL & (XX <= 24) & (YY >= 18)
    drillR = hl & ~bowR & (XX >= 42) & (YY >= 18)
    head = hl & ~bowL & ~bowR & ~drillL & ~drillR
    arm = A & (layer == 'arm')
    legs = A & (YY >= 54)
    backhand = A & (layer == 'body') & box(8, 38, 21, 49) & ~legs
    return dict(head=head, bowL=bowL, bowR=bowR, arm=arm, drillL=drillL, drillR=drillR, backhand=backhand, legs=legs)

if __name__ == '__main__':
    f, layer = flat()
    prot = np.zeros((64, 64), bool)
    for (x, y, k) in eye_pixels(): prot[y, x] = True
    for y in range(31, 37):
        for x in range(23, 45): prot[y, x] = True
    prot[54:63, 20:44] = True
    p = paint(f, prot)
    p = legs(neck(p))
    for (x, y, k) in eye_pixels(): p[y, x, :3] = M.EYEC[k]; p[y, x, 3] = 255
    np.save('/tmp/e12_p.npy', p); np.save('/tmp/e12_layer.npy', layer)
    d = deepen(p, prot, 1.6)
    np.save(os.path.join(HERE, 'base.npy'), d)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **parts(d, layer))
    np.save('/tmp/e12_d.npy', d)
