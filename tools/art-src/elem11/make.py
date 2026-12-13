# 정령사 v11 2단계 (heroes3/make3.py + ramps.py 방식): 대표색 정리 → 빈칸 메움·부스러기·외톨이 점 정리 → 재질마다 12단 명암 사다리로
# 다시 칠하고 퍼스널 컬러(숲 초록)로 그림자를 물들임 → 눈을 손으로 다시 찍음
import os
import numpy as np
from collections import Counter
from scipy import ndimage as ndi
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from sklearn.cluster import KMeans
import down as D

HERE = os.path.dirname(os.path.abspath(__file__))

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

FACE = np.zeros((64, 64), bool); FACE[20:31, 25:41] = True

def flat(dark=0.4, dark_body=0.55, K=40, rounds=2):
    o = D.build(dark=dark, dark_body=dark_body)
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

# ── 재질 사다리 (ramps.py) ──
STEPS = 12
PERSONAL = (40, 140, 70); TINT = 0.25
LINE = (16, 22, 14)

def build_ramps(M=8):
    px = D.SRC[D.FG] / 255.0
    lab = rgb2lab(px[None])[0]
    keep = lab[:, 0] > 10
    feat = np.c_[lab[keep][:, 1], lab[keep][:, 2], 0.25 * lab[keep][:, 0]]
    km = KMeans(M, n_init=4, random_state=1).fit(feat[::7])
    lbl = km.predict(feat); L = lab[keep]; ramps = []
    for f in range(M):
        P = L[lbl == f]
        lo, hi = np.percentile(P[:, 0], 2), np.percentile(P[:, 0], 99)
        lo = min(lo, 14); steps = []
        for t in np.linspace(lo, hi, STEPS):
            sel = np.abs(P[:, 0] - t) < max(3.0, (hi - lo) / STEPS)
            c = P[sel].mean(0) if sel.sum() >= 5 else P[np.argsort(np.abs(P[:, 0] - t))[:20]].mean(0)
            c = c.copy(); c[0] = t; steps.append(c)
        steps = np.array(steps)
        steps[:, 1] = ndi.uniform_filter1d(steps[:, 1], 3, mode='nearest')
        steps[:, 2] = ndi.uniform_filter1d(steps[:, 2], 3, mode='nearest')
        ramps.append(steps)
    return km, ramps

def tint(ramps, rgb, strength):
    P = rgb2lab((np.array(rgb, float) / 255.0)[None, None])[0, 0]
    pc = np.hypot(P[1], P[2]); pa, pb = P[1] / pc, P[2] / pc
    out = []
    for r in ramps:
        chroma = np.median(np.hypot(r[:, 1], r[:, 2]))
        f = float(np.clip(1 - (chroma - 12) / 30, 0.1, 1.0)); r = r.copy()
        for i, c in enumerate(r):
            L = c[0]
            w = strength * f * float(np.interp(L, [0, 12, 25, 50, 70, 90, 100], [0.1, 0.35, 0.95, 0.9, 0.55, 0.25, 0.15]))
            depth = float(np.interp(L, [0, 30, 60, 100], [0.55, 0.95, 0.7, 0.35]))
            r[i, 1] = c[1] * (1 - w) + pa * pc * depth * w; r[i, 2] = c[2] * (1 - w) + pb * pc * depth * w
        out.append(r)
    return out

def paint(base, prot, alpha=0.4, sharpen=0.7):
    a = base[..., 3] > 0
    rgb = base[..., :3].astype(int)
    skinish = (rgb.mean(-1) > 175) & (rgb[..., 0] >= rgb[..., 2]) & (rgb[..., 0] > 200)
    prot = prot | (FACE & skinish)
    km, ramps = build_ramps()
    ramps = tint(ramps, PERSONAL, TINT)
    B = D.boxes()
    Ld = np.zeros((64, 64)); fam = -np.ones((64, 64), int); dark = np.zeros((64, 64), bool)
    for y in range(64):
        for x in range(64):
            if not a[y, x] or prot[y, x]: continue
            x0, y0, x1, y1 = B[(x, y)]
            if x1 <= x0 or y1 <= y0: continue
            m = D.FG[y0:y1, x0:x1]
            if m.sum() < 3: continue
            cs = D.SRC[y0:y1, x0:x1][m]; cur = base[y, x, :3].astype(float)
            near = cs[np.argsort(np.abs(cs - cur).sum(1))[:max(3, len(cs) // 2)]]
            S = rgb2lab((near.mean(0) / 255.0)[None, None])[0, 0]
            Lbox = rgb2lab((cs.mean(0) / 255.0)[None, None])[0, 0][0]
            Cl = rgb2lab((cur / 255.0)[None, None])[0, 0]
            if Cl[0] < 12: dark[y, x] = True; continue
            Ld[y, x] = 0.5 * S[0] + 0.5 * Cl[0] + alpha * (Lbox - S[0])
            fam[y, x] = km.predict(np.array([[S[1], S[2], 0.25 * S[0]]]))[0]
    use = fam >= 0
    w = ndi.gaussian_filter(use.astype(float), 1.0)
    Lb = ndi.gaussian_filter(np.where(use, Ld, 0), 1.0) / np.maximum(w, 1e-3)
    Ls = np.where(use, Ld + sharpen * (Ld - Lb), 0)
    out = base.copy()
    for y, x in zip(*np.where(use)):
        r = ramps[fam[y, x]]
        i = int(np.argmin(np.abs(r[:, 0] - Ls[y, x])))
        out[y, x, :3] = np.clip(lab2rgb(r[i][None, None])[0, 0] * 255, 0, 255).astype(np.uint8)
    out[dark, :3] = LINE
    return out

def ring2(a):
    """테이머·뱀파이어처럼 굵은 테두리 두 겹"""
    return D.ring(D.ring(a, (40, 26, 30)), D.RING)

# ── 눈 (heroes3/make3.py와 같은 꼴): 속눈썹 한 줄 + 홍채 2줄(위 짙게·가운데 반짝임, 아래 밝게) 3칸 + 바깥 눈꼬리.
# 선택 그림처럼 고개를 살짝 갸웃해서 오른눈(화면 오른쪽)이 두 칸 낮음
EYEC = dict(L=(36, 20, 18), D=(56, 92, 36), M=(122, 156, 58), B=(186, 208, 104), H=(255, 255, 248))
EYES = [(27, 23, -1), (34, 25, 1)]       # (홍채 왼쪽 칸, 속눈썹 줄, 바깥쪽)
def eye_pixels():
    out = []
    for x0, y, side in EYES:
        for i in range(3):
            out.append((x0 + i, y, 'L'))
            out.append((x0 + i, y + 1, 'H' if i == 1 else 'D'))
            out.append((x0 + i, y + 2, 'B' if i == 1 else 'M'))
        out.append((x0 - 1 if side < 0 else x0 + 3, y, 'L'))
    return out
def draw_eyes(o):
    for (x, y, k) in eye_pixels(): o[y, x, :3] = EYEC[k]; o[y, x, 3] = 255
    return o

# ── 목·가슴 손질: 줄인 그림에서 목 아래(흰 레이스 깃·목 리본·드러난 어깨)가 검게 뭉개져 얼굴 아래가 가면처럼 보여서 다시 찍음 ──
NECKPAL = {'s': (252, 226, 208), 't': (232, 186, 166), 'u': (196, 142, 126), 'z': (252, 248, 238), 'y': (226, 216, 200),
           'x': (176, 162, 150), 'g': (22, 32, 20), 'h': (44, 62, 36), 'i': (74, 100, 54), 'j': (112, 140, 78),
           'r': (54, 180, 120), 'R': (190, 250, 214), 'a': (150, 104, 44), 'c': (226, 180, 90), 'K': (24, 18, 18)}
NECK = [  # x 21~43, y 29~35
    "..........uttu.........",
    ".......xyzyzyzyzx......",
    "....uts.hjigRjih.stu...",
    "..utsss.hiigriih.sssut.",
    ".usssss..hh..hh..ssssst",
    "Kacacacacag.ygacacacacK",
    ".KhhhhhhhKg.zgKhhhhhhK.",
]
def neck(o):
    for j, row in enumerate(NECK):
        for i, ch in enumerate(row):
            if ch in NECKPAL: o[29 + j, 21 + i, :3] = NECKPAL[ch]; o[29 + j, 21 + i, 3] = 255
    return o

# ── 동작용 값 (anim11.py가 씀) ──
LINE_RING = (16, 10, 18); K2 = (40, 26, 30)
GRIP = (51, 34)                               # 들어 올린 앞손(흰 장갑) — 지팡이를 쥔 자리
def parts(base):
    """동작용 부위: 칸 좌표로 나눔 (리본·머리·드릴 좌우·앞팔·뒷손·다리, 나머지는 윗몸/치마)"""
    from scipy import ndimage as ndi
    A = base[..., 3] > 0
    YY, XX = np.mgrid[0:64, 0:64]
    box = lambda x0, y0, x1, y1: (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
    bowL = A & box(16, 8, 25, 19)
    bowR = A & box(42, 7, 51, 18)
    head = A & ~bowL & ~bowR & (((XX >= 24) & (XX <= 43) & (YY <= 30)) | (YY <= 10))
    arm = A & box(41, 31, 57, 42)
    drillL = A & ~head & ~bowL & (XX < 32) & (YY <= 36) & (XX <= 23)
    drillR = A & ~head & ~bowR & ~arm & (XX >= 32) & (YY <= 31) & (XX >= 44)
    backhand = A & box(11, 37, 22, 46) & ~drillL
    legs = A & (YY >= 56) & (XX >= 22) & (XX <= 42)
    return dict(head=head, bowL=bowL, bowR=bowR, arm=arm, drillL=drillL, drillR=drillR, backhand=backhand, legs=legs)

if __name__ == '__main__':
    f = flat()
    np.save('/tmp/e11_flat.npy', ring2(f))
    prot = np.zeros((64, 64), bool)
    for (x, y, k) in eye_pixels(): prot[y, x] = True
    for y in range(29, 36):
        for x in range(21, 44): prot[y, x] = True
    p = neck(draw_eyes(paint(f, prot)))
    np.save('/tmp/e11_paint.npy', ring2(p))
    np.save(os.path.join(HERE, 'base.npy'), p)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **parts(p))
