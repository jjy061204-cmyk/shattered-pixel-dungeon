# 정령사 인게임 도트 v9 2단계: down.py 밑그림(머리 겹·몸 겹) → 다른 HD 영웅과 같은 손질
#  1) 두 겹 모두 원본 색을 32가지 대표색으로 묶어(Lab k-평균) 칸마다 가장 가까운 대표색으로, 외톨이 칸은 둘레 다수 색으로 → 얼룩을 줄임
#  2) 드릴 머리는 줄이면 고리가 뭉개져서, 원본처럼 고리마다 위는 밝고 아래는 그림자·틈이 지는 나선 고리로 새로 찍음 (살굿빛 금발)
#  3) 리본 두 개(짙은 초록 + 금테 + 상아색 꽃 + 에메랄드), 눈(속눈썹·처진 눈꼬리·올리브 초록 홍채), 입, 목·허리 리본의 에메랄드,
#     흰 장갑, 흰 스타킹과 리본·에메랄드 달린 짙은 초록 굽 구두를 손으로 찍음
#  결과: base.npy (테두리 없음) + parts.npz(동작용 부위 표시) — anim9.py가 동작 시트를 만듦 (지팡이는 anim9.py에서 소품으로 찍음)
import os
import numpy as np, cv2
from collections import Counter
from scipy import ndimage as ndi
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from sklearn.cluster import KMeans
import down, body
from down import ring, show, others

HERE = os.path.dirname(os.path.abspath(__file__))
F = 64
LINE = (22, 18, 14)        # 테두리: 원본 그림의 갈빛 도는 검정
YY, XX = np.mgrid[0:F, 0:F]

def put(o, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < F and 0 <= y < F: o[y, x, :3] = c; o[y, x, 3] = 255

def poly(pts):
    m = np.zeros((F, F), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)

# ── 1) 대표색으로 묶고 외톨이 칸 정리 ──
def palette(K=32):
    px = down.SRC[down.FG][::7] / 255.0
    km = KMeans(K, n_init=3, random_state=0).fit(rgb2lab(px[None])[0])
    C = np.clip(lab2rgb(km.cluster_centers_[None])[0] * 255, 0, 255).round().astype(np.uint8)
    return km, C

def classify(o, km, C, keep=None, need=5, rounds=2):
    a = o[..., 3] > 0
    cls = -np.ones((F, F), int)
    if a.any(): cls[a] = km.predict(rgb2lab(o[..., :3] / 255.0)[a])
    for _ in range(rounds):
        n = cls.copy()
        for y in range(1, F - 1):
            for x in range(1, F - 1):
                if cls[y, x] < 0 or (keep is not None and keep[y, x]): continue
                nb = [cls[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
                if min(nb) < 0: continue
                c, k = Counter(nb).most_common(1)[0]
                if k >= need and c != cls[y, x]: n[y, x] = c
        cls = n
    out = np.zeros_like(o); out[a, :3] = C[cls[a]]; out[a, 3] = 255
    return out

# ── 2) 드릴 머리 ──
HAIR = dict(H=(255, 244, 226), L=(250, 214, 166), M=(236, 176, 128), S=(214, 132, 100), D=(166, 86, 64), O=(108, 50, 40))
def coil(o, x0, y0, w, k, mask=None):
    """한 고리(4줄): 윗면 밝음·반짝임 → 옆면 → 아랫면 그림자, 맨 아랫줄은 좁아져 다음 고리와 사이가 파임"""
    hl = 1 + (k * 2) % max(1, w - 4)
    def p(x, y, c):
        put(o, x, y, c)
        if mask is not None and 0 <= x < F and 0 <= y < F: mask[y, x] = True
    for i in range(w):
        x = x0 + i; t = i / (w - 1)
        if 0 < i < w - 1: p(x, y0, HAIR['H'] if hl <= i <= hl + 1 else HAIR['L'])
        p(x, y0 + 1, HAIR['S'] if i == 0 else HAIR['D'] if i == w - 1 else (HAIR['L'] if abs(i - hl - 0.5) < 2 else HAIR['M']))
        p(x, y0 + 2, HAIR['S'] if i == 0 else HAIR['D'] if i >= w - 2 else (HAIR['M'] if t < 0.55 else HAIR['S']))
        if 1 < i < w - 2: p(x, y0 + 3, HAIR['O'] if i >= w - 4 else HAIR['D'] if t > 0.4 else HAIR['S'])

def drill(o, cx0, cx1, y0, y1, w0, w1, n, mask=None):
    pitch = (y1 - y0) / n
    for k in range(n):
        t = k / max(1, n - 1)
        w = int(round(w0 + (w1 - w0) * t)); cx = cx0 + (cx1 - cx0) * t + (0.5 if k % 2 else -0.5)
        coil(o, int(round(cx - w / 2)), int(round(y0 + k * pitch)), w, k, mask)
    yt = int(round(y0 + n * pitch)); cx = int(round(cx1))
    for (dx, dy, c) in ((-1, 0, 'M'), (0, 0, 'S'), (1, 0, 'D'), (0, 1, 'D'), (-1, 1, 'S')):
        put(o, cx + dx, yt + dy, HAIR[c])
        if mask is not None: mask[yt + dy, cx + dx] = True

LOCK_L = {12: (19, 'MLS'), 13: (17, 'LMLMS'), 14: (16, 'LLMMS'), 15: (15, 'HLMMSD')}   # 왼쪽 리본 밑에서 드릴로 이어지는 머리 다발

DRILLS = [dict(cx0=18.5, cx1=17.5, y0=16, y1=37, w0=9, w1=7, n=5),      # 화면 왼쪽(뒤쪽)
          dict(cx0=48.0, cx1=49.5, y0=17, y1=41, w0=10, w1=7, n=6)]     # 화면 오른쪽(앞쪽)

# ── 3) 리본·눈·소품 ──
K_ = (24, 28, 18)
RG = {'1': (46, 64, 36), '2': (78, 104, 56), '3': (122, 150, 80), 'a': (214, 172, 92), 'F': (250, 238, 214), 'f': (214, 190, 150),
      'E': (52, 176, 140), 'e': (190, 250, 226), 'K': K_}
BOW_TOP = ["KK.....KK",
           "K3aK.Ka3K",
           "K221fF122K",
           ".K2FeF2K.",
           "K221Ff122K",
           "K11K.K11K",
           ".KK...KK."]
BOW_SIDE = [".KK...KK.",
            "K3aK.Ka3K",
            "K22fFf22K",
            ".KKFEFKK.",
            "K22fFf22K",
            "K11K1K11K",
            ".KK.K1K..",
            "....K1aK.",
            "...K1aK..",
            "...K1K...",
            "..K1aK...",
            "..KK.K..."]
def sprite(o, rows, x0, y0, pal, mask=None):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in pal:
                put(o, x0 + i, y0 + j, pal[ch])
                if mask is not None and 0 <= x0 + i < F and 0 <= y0 + j < F: mask[y0 + j, x0 + i] = True

EYEC = dict(L=(34, 22, 18), D=(66, 98, 34), M=(132, 156, 58), B=(196, 210, 112), H=(255, 255, 250))
EYES = [(27, 23, -1), (35, 24, 1)]     # (홍채 왼쪽 칸, 속눈썹 줄, 바깥쪽 방향) — 원본처럼 고개를 살짝 갸웃해 오른눈이 한 칸 낮음
def eye_pixels():
    out = []
    for x0, y0, side in EYES:
        outer = x0 - 1 if side < 0 else x0 + 3
        for x in range(min(x0, outer), max(x0 + 2, outer) + 1): out.append((x, y0, 'L'))
        out.append((outer, y0 + 1, 'L'))
        for i in range(3):
            out.append((x0 + i, y0 + 1, 'H' if i == 1 else 'D'))
            out.append((x0 + i, y0 + 2, 'B' if i == 1 else 'M'))
    return out
def draw_eyes(o):
    for (x, y, k) in eye_pixels(): put(o, x, y, EYEC[k])
    return o

def hair_detail(o, mask, sharpen=0.9):
    """머리 겹에서 머리카락 칸을 드릴과 같은 살굿빛 사다리로 다시 칠함: 원본 영역의 평균 밝기(+이웃과의 차이 강조)로 단을 고름"""
    rgb = o[..., :3].astype(int)
    hair = mask & (rgb[..., 0] > 140) & (rgb[..., 0] - rgb[..., 2] > 55)
    B = down.boxes('head')
    Lm = np.zeros((F, F)); have = np.zeros((F, F), bool)
    lum = down.SRC @ np.array([0.3, 0.59, 0.11])
    for y, x in zip(*np.where(hair)):
        bx = B.get((F - 1 - x, y))
        if bx is None: continue
        x0, y0, x1, y1 = bx
        m = down.HEADM[y0:y1, x0:x1]
        if m.sum() < 3: continue
        Lm[y, x] = lum[y0:y1, x0:x1][m].mean(); have[y, x] = True
    w = ndi.gaussian_filter(have.astype(float), 1.0)
    blur = ndi.gaussian_filter(np.where(have, Lm, 0), 1.0) / np.maximum(w, 1e-3)
    Ls = np.where(have, Lm + sharpen * (Lm - blur), 0)
    v = Ls[have]
    cuts = np.percentile(v, [88, 62, 34, 14, 4])          # H | L | M | S | D | O
    keys = ['H', 'L', 'M', 'S', 'D', 'O']
    for y, x in zip(*np.where(have)):
        i = int(np.sum(Ls[y, x] < cuts))
        o[y, x, :3] = HAIR[keys[i]]
    return o


HEAD_CORE = [(19, 4), (47, 4), (47, 16), (44, 20), (44, 31), (38, 31), (38, 29), (27, 29), (27, 31), (22, 31), (22, 20), (19, 16)]
MOUTH = [(32, 28, (214, 138, 128)), (31, 28, (236, 184, 172))]

def make():
    o, h, b = down.build(layers=True)
    km, C = palette()
    head = classify(h, km, C, keep=poly([(25, 18), (41, 18), (41, 31), (25, 31)]))
    out = np.zeros((F, F, 4), np.uint8)
    parts = body.draw(out, b)
    for k in ('drillL', 'drillR', 'bowL', 'bowR', 'head', 'arm'): parts[k] = np.zeros((F, F), bool)
    # 드릴 머리 (몸 위)
    for d, name in zip(DRILLS, ('drillL', 'drillR')):
        drill(out, d['cx0'], d['cx1'], d['y0'], d['y1'], d['w0'], d['w1'], d['n'], parts[name])
    for y, (x0, st) in LOCK_L.items():
        for i, ch in enumerate(st): put(out, x0 + i, y, HAIR[ch]); parts['drillL'][y, x0 + i] = True
    # 지팡이를 쥔 앞팔은 드릴 위로
    body.front_arm(out, parts['arm'])
    # 머리(정수리·앞머리·얼굴)
    core = poly(HEAD_CORE) & (head[..., 3] > 0)
    out[core] = head[core]; parts['head'] = core
    hair_detail(out, core & ~poly([(25, 19), (41, 19), (41, 31), (25, 31)]))
    # 리본
    sprite(out, BOW_TOP, 20, 6, RG, parts['bowL'])
    sprite(out, BOW_SIDE, 41, 10, RG, parts['bowR'])
    # 턱 줄의 어두운 칸(줄인 그림의 턱 윤곽)이 목 리본과 이어져 벌린 입처럼 보이지 않게 살색으로
    skin = (250, 228, 216)
    for y in (28, 29):
        for x in range(27, 38):
            if out[y, x, 3] and out[y, x, :3].astype(int) @ np.array([0.3, 0.59, 0.11]) < 120: put(out, x, y, skin)
    draw_eyes(out)
    for (x, y, c) in MOUTH: put(out, x, y, c)
    for k in ('torso', 'backhand', 'skirt', 'legs'): parts[k] &= ~(parts['head'] | parts['drillL'] | parts['drillR'] | parts['arm'])
    return out, parts

if __name__ == '__main__':
    o, parts = make()
    np.save(os.path.join(HERE, 'base.npy'), o)
    np.savez(os.path.join(HERE, 'parts.npz'), **parts)
    show(others() + [ring(o, LINE)], '/tmp/elem9_base.png', 5)
