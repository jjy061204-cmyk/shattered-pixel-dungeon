# 정령사 동작 v11 4판: make3.py가 손본 2판 밑그림(base.npy, parts.npz)으로 anim12.py와 같은 동작 80장(꽃 핀 숲의 지팡이 포함, 사뿐한 걸음)
#  + 고유 대기 동작 셋(80~): 네 정령 빛방울 · 꽃 피우기 · '오호호' 웃음.
# elem7/anim7.py·elem8/anim8.py와 같은 동작·같은 차례(80장, HeroSprite의 ELEMENTALIST 표 그대로)를 만듦
#  - 부위를 정수 칸으로만 옮김 (드릴 머리 6마디 물결, 머리·리본 한 박자 늦게, 치마 3단·두 발 따로)
#  - 캐릭터 선택 그림처럼 앞손(화면 오른쪽)에 꽃 달린 긴 숲의 지팡이를 늘 들고 있음: 손을 따라 움직이고 동작마다 기울기가 바뀜.
#    공격 때는 지팡이를 앞으로 기울여 꽃 끝에서 빛을 터뜨림
#  결과: core/src/main/assets/sprites/elementalist_hd.png (64x64 x 80장) + index.json
import math, os, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from make3 import eye_pixels, LINE_RING as LINE, K2, GRIP as BODY_GRIP

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'elementalist_hd.png')
F = 64
RING = LINE
BASE = np.load(os.path.join(HERE, 'base.npy'))
P = dict(np.load(os.path.join(HERE, 'parts.npz')))
A0 = BASE[..., 3] > 0
YY, XX = np.mgrid[0:F, 0:F]

BOWL = P['bowL'] & A0
BOWR = P['bowR'] & A0 & ~BOWL
HEAD = P['head'] & A0 & ~BOWL & ~BOWR
HEAD_ALL = HEAD | BOWL | BOWR
HAND = P['arm'] & A0 & ~HEAD_ALL                         # 지팡이를 쥔 앞팔 (소매·장갑)
DRL = P['drillL'] & A0 & ~HEAD_ALL & ~HAND
DRR = P['drillR'] & A0 & ~HEAD_ALL & ~HAND & ~DRL
HANDL = P['backhand'] & A0 & ~HEAD_ALL & ~DRL & ~DRR
LEGS = P['legs'] & A0 & ~HEAD_ALL & ~DRL & ~DRR
TAILS = (P['tails'] if 'tails' in P else np.zeros((F, F), bool)) & A0 & ~HEAD_ALL & ~HAND & ~DRL & ~DRR & ~HANDL & ~LEGS
_used = HEAD_ALL | HAND | DRL | DRR | HANDL | LEGS | TAILS
TORSO = A0 & ~_used & (YY < 45)          # 6판: 몸판 + 허리 리본까지
SKIRT = A0 & ~_used & ~TORSO
CUTS = [0, 17, 22, 27, 32, 37, 64]           # 드릴 마디 (뿌리 → 끝)
# 치마는 네 띠로: 허리 아래 · 가운데 · 아래 · 밑단 — 아래 띠일수록 크게·늦게 흔들려 자락이 물결침
LAYERS = {'skirt': SKIRT & (YY < 49), 'skirtMid': SKIRT & (YY >= 49) & (YY < 53), 'skirtLow': SKIRT & (YY >= 53) & (YY < 57),
          'skirtHem': SKIRT & (YY >= 57), 'tails': TAILS,
          'legsL': LEGS & (XX <= 31), 'legsR': LEGS & (XX >= 32), 'torso': TORSO, 'handL': HANDL, 'hand': HAND}
for i in range(6):
    LAYERS[f'dl{i}'] = DRL & (YY >= CUTS[i]) & (YY < CUTS[i + 1])
    LAYERS[f'dr{i}'] = DRR & (YY >= CUTS[i]) & (YY < CUTS[i + 1])
LAYERS.update({'head': HEAD, 'bowL': BOWL, 'bowR': BOWR})
ORDER = ['skirt', 'skirtMid', 'skirtLow', 'skirtHem', 'legsL', 'legsR', 'tails', 'torso', 'handL'] + [f'dl{i}' for i in range(6)] + \
        [f'dr{i}' for i in range(6)] + ['hand', 'head', 'bowL', 'bowR']
assert sum(m.sum() for m in LAYERS.values()) == A0.sum(), '부위가 그림을 빠짐없이·겹침없이 나눠야 함'
UPPER = {'torso', 'tails', 'hand', 'handL', 'head', 'bowL', 'bowR'} | {f'd{s}{i}' for s in 'lr' for i in range(6)}
HEADED = {'head', 'bowL', 'bowR', 'dl0', 'dr0'}
GLOVE = HAND & (BASE[..., :3].min(-1) > 150) & (XX >= 43)       # 지팡이를 감싸 쥔 장갑 칸 (지팡이 위에 다시 그림)

# ── 눈: 그림의 칸을 옮겨서만 감음 ──
# 6판(12-21 새벽): 얼굴·몸을 뒤집어 오른쪽을 보게 함 → 4판 좌표로 된 눈·얼굴 칸도 x 32.5 축으로 뒤집음
MIRROR = bool(P['mirror'][0]) if 'mirror' in P else False
MXF = (lambda x: 65 - x) if MIRROR else (lambda x: x)
_ep = [(MXF(x), y, k) for (x, y, k) in eye_pixels()]
EYES = [dict(lash=[(x, y) for (x, y, k) in _ep if k == 'L' and (x < 32) == left],
             iris=[(x, y) for (x, y, k) in _ep if k != 'L' and (x < 32) == left]) for left in (True, False)]
FACE_BOX = (66 - 42, 22, 66 - 26, 31) if MIRROR else (26, 22, 42, 31)      # 4판 [26:42] 열을 뒤집으면 [24:40]
def eye_image(img, state):
    if state is None: return img
    out = img.copy()
    for e in EYES:
        cells = e['lash'] + e['iris']
        lash = {(x, y): tuple(img[y, x]) for (x, y) in e['lash']}
        below = {x: max(c[1] for c in cells if c[0] == x) + 1 for (x, _) in cells}
        if state == 'closed':
            for (x, y) in cells: out[y, x] = img[below[x], x]
            for (x, y), c in lash.items(): out[y + 1, x] = c
        else:
            top = min(c[1] for c in e['iris'])
            for (x, y) in e['iris']:
                if y == top:
                    above = [c for (lx, ly), c in lash.items() if lx == x]
                    if above: out[y, x] = above[0]
    return out

def compose(off, eyes=None):
    """off: {부위: (dx, dy)} + 'all'(전체) 'upper'(윗몸) 'head'(머리·리본·드릴 뿌리)"""
    img_e = eye_image(BASE, eyes)
    off = dict(off)
    if 'skirtLow' not in off and ('skirtHem' in off or 'skirtMid' in off):     # 예전 동작: 아래 띠는 가운데·밑단의 중간
        m_, h_ = off.get('skirtMid', (0, 0)), off.get('skirtHem', (0, 0))
        off['skirtLow'] = (int(round((m_[0] + h_[0]) / 2)), int(round((m_[1] + h_[1]) / 2)))
    out = np.zeros((F, F, 4), np.uint8); cover = np.zeros((F, F), bool)
    ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0)); hd = off.get('head', (0, 0))
    for name in ORDER:
        dx, dy = off.get(name, (0, 0)) if name != 'head' else (0, 0)
        dx += ga[0]; dy += ga[1]
        if name in UPPER: dx += up[0]; dy += up[1]
        if name in HEADED: dx += hd[0]; dy += hd[1]
        if name in ('dl1', 'dr1'): dx += int(round(hd[0]*0.5)); dy += int(round(hd[1]*0.5))
        src = img_e if name == 'head' else BASE
        ys, xs = np.where(LAYERS[name]); ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
        out[ny[ok], nx[ok]] = src[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
    inside = np.zeros_like(cover)
    ys0, xs0 = np.where(A0); ny0, nx0 = ys0 + ga[1], xs0 + ga[0]
    ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
    closed = ndi.binary_closing(cover, np.ones((3, 3)), iterations=2) | ndi.binary_fill_holes(cover)
    gap = closed & ~cover & (inside | ndi.binary_fill_holes(cover))
    if gap.any():
        _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
        out[gap] = out[iy[gap], ix[gap]]
    # 메운 틈 때문에 새로 갇힌 빈칸도 메우고, 떨어져 나간 1~3칸 부스러기(드릴 끝)는 지움
    al = out[..., 3] > 0
    holes = ndi.binary_fill_holes(al) & ~al
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~al, return_indices=True)
        out[holes] = out[iy[holes], ix[holes]]
    lab, n = ndi.label(out[..., 3] > 0, np.ones((3, 3)))
    if n > 1:
        sz = ndi.sum(np.ones((F, F)), lab, range(1, n + 1))
        for k in range(1, n + 1):
            if sz[k - 1] <= 3: out[lab == k] = 0
    return out

def ring1(img):
    a = img[..., 3] > 0
    r = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r] = RING + (255,); return img
def ring(img):
    """뱀파이어처럼 두 겹 테두리: 안쪽 짙은 갈색 + 바깥 검정"""
    a = img[..., 3] > 0
    r1 = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r1] = K2 + (255,)
    r2 = ndi.binary_dilation(a | r1, np.ones((3, 3))) & ~(a | r1)
    img[r2] = RING + (255,); return img

def wave(t, n, amps, lag, phase=0.0, sign=1):
    """드릴 6마디의 가로 흔들림: 아래 마디일수록 크고 늦게 (정수 칸으로 반올림)"""
    return [int(round(sign*amps[k]*math.sin(2*math.pi*t/n + phase - lag*k))) for k in range(6)]
def drills(off, L, R):
    for k in range(6):
        off[f'dl{k}'] = (off.get(f'dl{k}', (0, 0))[0] + L[k], off.get(f'dl{k}', (0, 0))[1])
        off[f'dr{k}'] = (off.get(f'dr{k}', (0, 0))[0] + R[k], off.get(f'dr{k}', (0, 0))[1])
    return off

# ── 소품 (칸 단위로 찍음) ──
WOOD = (138, 92, 52); WOOD_L = (186, 136, 82); WOOD_D = (74, 46, 30); LEAF = (86, 172, 72); LEAF_L = (150, 220, 110)   # 원화처럼 짙은 나뭇가지 빛
GEM = (110, 236, 150); GEM_L = (226, 255, 226)
def put(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F: img[y, x] = tuple(c) + (255,)
def line_pts(x0, y0, x1, y1):
    pts = []; dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1: break
        e2 = 2*err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
    return pts
# ── 숲의 지팡이 (캐릭터 선택 그림처럼 꽃이 핀 긴 나무 지팡이) ──
STAFF_UP, STAFF_DOWN = 26, 27            # 쥔 자리에서 꽃 끝까지 · 바닥 끝까지
STAFF_TILT = 4                            # 평소 기울기(도): 꽃 끝이 살짝 앞(오른쪽)으로
PETAL, PETAL_S, PISTIL = (252, 250, 242), (214, 208, 198), (240, 204, 92)
STEM_GEM, STEM_GOLD = (60, 196, 150), (226, 182, 98)
# 꼭대기: 가지가 두 갈래로 갈라져 흰 꽃 한 송이(노란 꽃술)를 받치고, 갈래 사이에 에메랄드, 양옆에 잎
FLOWER = {(0, -4): PETAL, (-1, -3): PETAL, (0, -3): PISTIL, (1, -3): PETAL, (-1, -2): PETAL_S, (1, -2): PETAL_S, (0, -2): PETAL,
          (-1, -1): WOOD, (1, -1): WOOD_D, (0, -1): STEM_GEM, (0, 0): WOOD,
          (-2, -2): LEAF, (-3, -3): LEAF_L, (-2, -1): LEAF_L, (2, -2): LEAF, (3, -3): LEAF_L, (2, -1): LEAF}
def staff_pts(gx, gy, tilt):
    a = math.radians(tilt); s_, c_ = math.sin(a), math.cos(a)
    top = (int(round(gx + s_ * STAFF_UP)), int(round(gy - c_ * STAFF_UP)))
    bot = (int(round(gx - s_ * STAFF_DOWN)), int(round(gy + c_ * STAFF_DOWN)))
    return top, bot
def staff(img, gx, gy, tilt, glove=None):
    """(gx, gy)를 쥔 지팡이. 몸 위를 지나는 곳은 짙은 테두리로 감싸 드릴 머리·치마 위에서도 보이게, 쥔 장갑은 지팡이 위에 다시 그림.
    돌려줌: 꽃 끝 좌표"""
    top, bot = staff_pts(gx, gy, tilt)
    pts = line_pts(bot[0], bot[1], top[0], top[1] + 1)
    cells = {}
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        bend = 1 if i > n - 6 else 0                    # 꼭대기 다섯 칸은 바깥으로 살짝 휜 가지
        x += bend
        cells[(x, y)] = WOOD_L if i % 7 == 3 else WOOD
        if (x + 1, y) not in cells: cells[(x + 1, y)] = WOOD_D
        if i % 7 == 3 and 4 < i < n - 8: cells[(x - 1, y)] = WOOD_D       # 옹이: 가지가 조금 불룩
    top = (top[0] + 1, top[1])
    gy9 = gy + 9                                     # 손 아래 자루에 박힌 작은 에메랄드와 금테
    for (x, y) in list(cells):
        if y == gy9 and cells[(x, y)] != WOOD_D: cells[(x, y)] = STEM_GEM; cells[(x, y - 1)] = STEM_GOLD; cells[(x, y + 1)] = STEM_GOLD
    for (dx, dy), c in FLOWER.items(): cells[(top[0] + dx, top[1] + dy)] = c
    for (x, y) in list(cells):
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in cells and 0 <= q[0] < F and 0 <= q[1] < F and img[q[1], q[0], 3] > 0:
                put(img, q[0], q[1], RING)
    for (x, y), c in cells.items(): put(img, x, y, c)
    if glove is not None:
        img[glove] = glove_src[glove]
    return top
glove_src = None
def sparkle(img, cx, cy, r, fade=0):
    cols = [(255, 255, 236), (190, 255, 170), (110, 220, 120)]
    if fade < 2: put(img, cx, cy, cols[fade])
    for i in range(1, r + 1):
        c = cols[min(2, i - 1 + fade)]
        for (dx, dy) in ((i, 0), (-i, 0), (0, i), (0, -i)): put(img, cx + dx, cy + dy, c)
        if i >= 2 and i == r:
            for (dx, dy) in ((i - 1, i - 1), (-i + 1, i - 1), (i - 1, -i + 1), (-i + 1, -i + 1)): put(img, cx + dx, cy + dy, cols[2])
def leaf(img, x, y, d):
    """작은 잎 조각 (2칸): d=0 가로, 1 세로"""
    put(img, x, y, LEAF_L); put(img, x + (1 if d == 0 else 0), y + (1 if d == 1 else 0), LEAF)
def sprite(img, grid, pal, cx, cy):
    h = len(grid); w = len(grid[0])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal: put(img, cx - w//2 + x, cy - h//2 + y, pal[ch])
WISP = ["..w..", ".wGw.", "wGWGw", ".wGw.", "..w.."]; WISP_S = [".w.", "wWw", ".w."]
WISPC = {'w': (90, 210, 110), 'G': (170, 255, 170), 'W': (255, 255, 240)}
GRIP = (43, 39)
def scroll(img, x, y):
    """읽기 동작에서 손에 든 두루마리 (chibi/anim64.py와 같은 그림)"""
    x, y = int(round(x)), int(round(y))
    for dy in range(-3, 3):
        for dx in range(-4, 5):
            X, Y = x + dx, y + dy
            if not (0 <= X < F and 0 <= Y < F): continue
            if dx in (-4, 4) and dy in (-3, 2): continue
            edge = abs(dx) == 4 or dy in (-3, 2)
            img[Y, X] = ((120, 84, 50) if edge else ((236, 222, 186) if dy % 2 == 0 else (214, 196, 156))) + (255,)
    for dx in (-2, 0, 2):
        if 0 <= x + dx < F and 0 <= y < F: img[y, x + dx] = (150, 120, 90, 255)

BODY = {}     # 검사용: 소품 없이 몸만 그린 프레임
def hand_off(off):
    ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0)); hd = off.get('hand', (0, 0))
    return ga[0] + up[0] + hd[0], ga[1] + up[1] + hd[1]
def frame(off, eyes=None, tilt=STAFF_TILT, staff_on=True):
    """몸 + 지팡이 + 테두리. 돌려줌: (그림, 꽃 끝 좌표)"""
    global glove_src
    b = compose(off, eyes); BODY[len(BODY)] = (b, eyes, off)
    img = b.copy(); top = None
    if staff_on:
        dx, dy = hand_off(off)
        gl = np.zeros((F, F), bool); ys, xs = np.where(GLOVE)
        ok = (ys + dy >= 0) & (ys + dy < F) & (xs + dx >= 0) & (xs + dx < F)
        gl[ys[ok] + dy, xs[ok] + dx] = True; glove_src = b
        top = staff(img, BODY_GRIP[0] + dx, BODY_GRIP[1] + dy, tilt, gl)
    return ring(img), top

# ───────── 동작 ─────────
def idle_off(t):
    n = 12
    breath = [0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0][t]
    head = [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0][t]            # 숨을 내쉴 때 머리가 한 박자 늦게 올라옴
    bow = [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0][t]             # 리본이 그 뒤에 살짝 톡
    o = {'upper': (0, breath), 'head': (0, head), 'bowL': (0, bow), 'bowR': (0, bow),
         'skirtHem': (int(round(0.8*math.sin(2*math.pi*t/n - 1.6))), 0),
         'tails': (int(round(0.7*math.sin(2*math.pi*t/n - 2.4))), 0)}
    return drills(o, wave(t, n, [0, 0.4, 0.8, 1.1, 1.5, 1.8], 0.55, 0, -1), wave(t, n, [0, 0.4, 0.8, 1.1, 1.5, 1.8], 0.55, 1.2, 1))
def idle(): return [frame(idle_off(t))[0] for t in range(12)]
def blink(): return [frame(idle_off(6), 'half')[0], frame(idle_off(6), 'closed')[0], frame(idle_off(7), 'half')[0]]

def walk():
    """긴 드레스의 영애답게 사뿐사뿐 (오른쪽으로 걸음):
    몸은 한 칸씩만 오르내리고, 앞자락 사이로 두 발이 번갈아 살짝 들리며 나옴.
    치마는 허리 → 가운데 → 아래 → 밑단으로 갈수록 크게·늦게 흔들려 자락이 물결치고(걷는 반대쪽으로 살짝 끌림),
    리본 꼬리는 허리보다 한 박자 늦게 흔들림. 드릴 머리는 위에서 아래로 물결치며 끝이 뒤로 날림, 지팡이는 걸음에 맞춰 짚듯이"""
    n = 8
    bob = [0, -1, -1, 0, 0, -1, -1, 0]
    headlag = [0, 0, 1, 0, 0, 0, 1, 0]
    bow = [0, 0, 0, 1, 0, 0, 0, 1]
    footL = [(0, 0), (0, 0), (-1, 0), (0, 0), (0, 0), (1, -1), (1, -2), (0, -1)]
    footR = [(0, 0), (1, -1), (1, -2), (0, -1), (0, 0), (0, 0), (-1, 0), (0, 0)]
    tilt = [1, 2, 3, 2, 1, 0, -1, 0]          # 12-21: 꽃 끝이 그림 오른쪽 끝에서 잘리지 않게 3도씩 뒤로 (흔들림 폭은 그대로)
    def sway(t, amp, lag, drag):
        return int(round(amp * math.sin(2 * math.pi * t / n - lag))) - drag
    out = []
    for t in range(n):
        o = {'all': (0, bob[t]), 'upper': (1, 0), 'head': (0, headlag[t]), 'bowL': (0, bow[t]), 'bowR': (0, bow[t]),
             'skirtMid': (sway(t, 0.6, 0.6, 0), 0), 'skirtLow': (sway(t, 1.1, 1.2, 0), 0),
             'skirtHem': (sway(t, 1.6, 1.8, 1), 0),
             'tails': (sway(t, 1.2, 2.2, 0), 0),
             'legsL': footL[t], 'legsR': footR[t]}
        trail = [0, 0, -1, -1, -2, -2]
        w = wave(t, 4, [0, 0.3, 0.5, 0.7, 0.9, 1.0], 0.9)
        L = [trail[k] + w[k] for k in range(6)]; R = [trail[k] + w[k] for k in range(6)]
        out.append(frame(drills(o, L, R), tilt=tilt[t])[0])
    return out

def stop():
    seq = [([0, 0, 1, 1, 2, 2], 1, 1, 7), ([0, 0, 0, 1, 1, 1], 0, 0, 5), ([0, 0, 0, 0, -1, -1], -1, 0, 3), ([0, 0, 0, 0, 0, 0], 0, 0, 4)]
    out = []
    for tips, hem, bow, tl in seq:
        o = {'skirtHem': (hem, 0), 'bowL': (0, bow), 'bowR': (0, bow)}
        out.append(frame(drills(o, tips, tips), tilt=tl)[0])
    return out

def attack():
    # 12-21: 휘두를 때 꽃 끝·빛·잎이 64칸 그림 오른쪽 끝에서 잘리던 문제 — 기울기를 조금 줄이고,
    #   휘두르는 동안 몸 전체를 한두 칸 뒤로 물려(지팡이 무게를 받치듯) 꽃 끝이 오른쪽 끝에서 3칸 넘게 떨어지게, 잎은 아래·뒤로 흩날림
    #        윗몸 손(dx,dy) 기울기 빛  드릴끝  치맛단 리본 몸 전체
    specs = [(-1, (0, 1), -6, 0, 1, 0, 0, 0),      # 예비 동작: 몸을 뒤로, 지팡이를 뒤로 눕힘
             (0, (0, -2), 0, 1, 1, 0, 1, 0),       # 곧게 들어 올림
             (0, (0, -3), 2, 2, 0, 0, 0, 0),       # 꽃 끝에 빛을 모음
             (1, (-1, -1), 10, 0, -1, 1, 0, -3),   # 앞으로 휘두름 (몸을 뒤로 물리고 손을 몸쪽으로 당기며 꽃 끝을 앞으로)
             (1, (-2, 0), 14, 3, -2, 1, 1, -3),    # 겨눠 터뜨림
             (1, (-2, 0), 12, 2, -2, 0, 0, -3),    # 빛이 퍼짐 (뒤따름)
             (0, (-1, 0), 7, 0, -1, -1, 0, -2),    # 내림
             (0, (0, 0), 4, 0, 1, 0, 0, 0)]        # 가라앉음
    out = []
    for i, (lean, hand, tl, r, tip, hem, bow, back) in enumerate(specs):
        flare = [0, 0, 0, 1, 2, 2, 1, 0][i]           # 휘두를 때 치맛자락이 뒤따라 펄럭이고 리본 꼬리가 날림
        o = {'all': (back, 0), 'upper': (lean, 0), 'hand': hand, 'skirtHem': (hem + flare - (1 if i == 0 else 0), 0),
             'skirtLow': (int(round((hem + flare) * 0.6)), 0), 'tails': ([-1, 0, 0, 1, 2, 2, 1, 0][i], 0),
             'bowL': (0, bow), 'bowR': (0, bow)}
        ramp = [0, 0, 0, 1, 1, 2]
        o = drills(o, [int(round(tip*ramp[k]/2)) for k in range(6)], [int(round(tip*ramp[k]/2)) for k in range(6)])
        img, top = frame(o, tilt=tl)
        sa, ca = math.sin(math.radians(tl)), -math.cos(math.radians(tl))
        fx, fy = top[0] + int(round(sa * 2)), top[1] - 1 + int(round(ca * 2))
        if i == 2:      # 빛이 모여듦
            for (dx, dy) in ((-4, -1), (3, -3), (4, 2), (-3, 3)): put(img, top[0] + dx, top[1] + dy, (170, 255, 170))
        if r: sparkle(img, fx, fy, r, fade=1 if i == 5 else 0)
        if i in (4, 5, 6):   # 흩날리는 잎: 꽃 끝에서 아래·뒤로 흩어짐 (오른쪽 끝을 넘지 않게)
            d = (i - 3)*2
            for k, (lx, ly) in enumerate(((1, -3), (3, 3), (-2, 4), (2, 0))):
                leaf(img, min(F - 4, top[0] + lx - d // 2), top[1] + ly + d * (1 if k % 2 else -1) + d // 2, k % 2)
        assert not img[:, F - 1, 3].any() and not img[0, :, 3].any(), f'attack frame {i}: 그림 끝에서 잘림'
        out.append(img)
    return out

def shear(img, k):
    out = np.zeros_like(img)
    for y in range(F):
        s = (62 - y)//k if k else 0
        if s > 0: out[y, s:] = img[y, :F - s]
        else: out[y] = img[y]
    return out
def lying(img, lift=0):
    r = np.rot90(img, k=-1); ys, xs = np.where(r[..., 3] > 0)
    h = ys.max() - ys.min() + 1; w = xs.max() - xs.min() + 1
    out = np.zeros_like(r); oy = 62 - h - lift; ox = (F - w)//2
    out[oy:oy + h, ox:ox + w] = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out
def ground_staff(img, x0=4, x1=54, y=61, bounce=0):     # 12-21: 꽃 끝이 오른쪽 끝에서 잘리지 않게 왼쪽으로 4칸
    """쓰러지며 놓친 지팡이가 바닥에 누움 (몸 뒤)"""
    base = np.zeros_like(img)
    for x in range(x0, x1 + 1):
        put(base, x, y - bounce, WOOD_L if x % 6 == 2 else WOOD); put(base, x, y + 1 - bounce, WOOD_D)
    for (dx, dy), c in FLOWER.items(): put(base, x1 + 2 - dy, y - bounce + dx, c)     # 꽃 끝은 오른쪽
    base = ring(base)
    a = img[..., 3] > 0
    base[a] = img[a]
    return base
def die():
    fr = []
    fr.append(frame({'upper': (-1, 0), 'head': (-1, 0)}, 'half', tilt=2)[0])                     # 움찔
    fr.append(frame({'upper': (0, 1), 'head': (0, 1), 'bowL': (0, 1), 'bowR': (0, 1), 'hand': (-3, 0)}, 'closed', tilt=12)[0])   # 무릎이 꺾이고 지팡이가 기욺 (손이 몸쪽으로 처져 꽃 끝이 잘리지 않게)
    b = compose({'upper': (0, 2), 'head': (0, 1)}, 'closed'); BODY[len(BODY)] = (b, 'closed', None)
    fr.append(ground_staff(ring(shear(b, 8)), bounce=2)); fr.append(ground_staff(ring(shear(b, 5)), bounce=1))   # 12-21: 4 → 5 (오른쪽 끝에서 잘리던 것)
    flat = compose(drills({'skirtHem': (0, 0)}, [0, 0, 0, -1, -1, -2], [0, 0, 0, 1, 1, 2]), 'closed')
    BODY[len(BODY)] = (flat, 'closed', None)
    fr.append(ground_staff(ring(lying(flat, 3)))); fr.append(ground_staff(ring(lying(flat, 1))))
    flat2 = compose(drills({}, [0, 0, -1, -1, -2, -2], [0, 0, 1, 1, 2, 2]), 'closed'); BODY[len(BODY)] = (flat2, 'closed', None)
    fr.append(ground_staff(ring(lying(flat2, 0)))); fr.append(ground_staff(ring(lying(flat2, 0))))
    return fr

def operate():
    hand = [(0, 0), (-1, 1), (0, 1), (-1, 0), (0, 1), (-1, 1)]
    out = []
    for t in range(6):
        o = {'upper': (0, 1), 'head': (0, 1 if t else 0), 'hand': hand[t], 'bowL': (0, 1 if t in (1, 4) else 0), 'bowR': (0, 1 if t in (2, 5) else 0)}
        o = drills(o, wave(t, 6, [0, 0, 0.5, 0.8, 1, 1], 0.6), wave(t, 6, [0, 0, 0.5, 0.8, 1, 1], 0.6, 1.5))
        out.append(frame(o, tilt=4 + hand[t][0])[0])
    return out

def fly():
    out = []
    for t in range(4):
        o = {'all': (0, [-1, -2, -3, -2][t]), 'legsL': (0, -1), 'legsR': (0, -1),
             'skirtHem': ([1, 0, -1, 0][t], 0), 'skirtMid': ([0, 1, 0, -1][t], 0), 'bowL': (0, [0, 1, 0, 0][t]), 'bowR': (0, [0, 0, 1, 0][t])}
        L = [-int(round(0.35*k)) + v for k, v in enumerate(wave(t, 4, [0, 0, 0.5, 0.7, 1, 1], 0.8))]
        R = [int(round(0.35*k)) + v for k, v in enumerate(wave(t, 4, [0, 0, 0.5, 0.7, 1, 1], 0.8, 1.5))]
        out.append(frame(drills(o, L, R), tilt=[3, 4, 5, 4][t])[0])
    return out

def read():
    out = []
    specs = [(0, None, 0, 0), (1, None, 1, 0), (1, 'half', 2, 0), (1, 'half', 2, 1), (1, None, 2, 0)]
    for hd, eyes, sc, dxh in specs:
        img, _ = frame({'head': (dxh, hd), 'hand': (0, 1 if sc else 0)}, eyes)
        if sc: scroll(img, 31, 36 + sc)
        out.append(img)
    return out

def spirit():
    """작은 숲의 정령빛이 몸 둘레를 한 바퀴 돌고, 고개로 좇다가 지팡이 끝 꽃에 내려앉아 방긋 → 반짝이며 흩어짐"""
    path = [((10, 47), 0), ((7, 35), 1), ((10, 22), 2), ((18, 8), 2), ((31, 4), 2), ((40, 4), 2),
            ((56, 12), 2), ((58, 24), 2), ((53, 16), 2), (None, 3), (None, 3), (None, 4)]   # 12-21: 위·오른쪽 끝에서 잘리지 않게
    look = [(-1, 0), (-1, 0), (-1, 0), (0, 0), (0, 0), (1, 0), (1, 0), (1, 0), (1, 0), (1, 0), (1, 0), (0, 0)]
    out = []; prev = None
    for i, (wp, sz) in enumerate(path):
        eyes = 'closed' if i in (9, 10) else None
        o = {'head': look[i], 'bowL': (0, 1 if i in (4, 10) else 0), 'bowR': (0, 1 if i in (2, 10) else 0)}
        o = drills(o, wave(i, 12, [0, 0, 0.4, 0.6, 0.8, 1], 0.6), wave(i, 12, [0, 0, 0.4, 0.6, 0.8, 1], 0.6, 1.4))
        img, top = frame(o, eyes)
        wx, wy = wp if wp is not None else (top[0], top[1] - 1)
        if prev is not None and 1 <= i <= 9: put(img, prev[0], prev[1], (120, 220, 130))     # 지나온 자리에 남는 작은 빛
        if sz == 0: put(img, wx, wy, (200, 255, 190))
        elif sz == 1: sprite(img, WISP_S, WISPC, wx, wy)
        elif sz == 2: sprite(img, WISP, WISPC, wx, wy)
        elif sz == 3: sparkle(img, wx, wy, 2 if i == 9 else 1)
        else:
            for (dx, dy) in ((-7, 1), (4, -2), (-5, 5), (4, 5), (1, -4)): sprite(img, WISP_S, WISPC, wx + dx, wy + dy)
        prev = (wx, wy)
        out.append(img)
    return out

def curtsy():
    dip = [0, 1, 2, 3, 3, 3, 2, 1, 0, 0]
    head = [0, 0, 1, 1, 1, 1, 1, 0, 0, 0]
    eyes = [None, None, 'half', 'closed', 'closed', 'closed', 'half', None, None, None]
    tip = [0, 0, 1, 1, 2, 1, 0, -1, 0, 0]
    tl = [4, 4, 2, 0, 0, 0, 2, 4, 5, 4]
    out = []
    for t in range(10):
        o = {'upper': (0, dip[t]), 'head': (0, head[t]), 'skirtHem': (0, -1 if dip[t] >= 3 else 0),
             'bowL': (0, 1 if t in (3, 8) else 0), 'bowR': (0, 1 if t in (3, 8) else 0)}
        ramp = [0, 0, 0, 1, 1, 1]
        o = drills(o, [-tip[t]*ramp[k] for k in range(6)], [tip[t]*ramp[k] for k in range(6)])
        out.append(frame(o, eyes[t], tilt=tl[t])[0])
    return out


# ───────── 4판(12-14 밤)에 더한 고유 대기 동작 ─────────
ORBS = [((70, 150, 240), (190, 232, 255)),     # 물
        ((236, 100, 52), (255, 214, 130)),     # 불
        ((176, 128, 58), (238, 206, 138)),     # 땅
        ((110, 210, 150), (226, 255, 236))]    # 바람
def orb(img, x, y, k, size=2, behind=False):
    """정령 빛방울: size 1 = 한 칸, 2 = 십자 3x3. behind면 몸 뒤라 빈 칸에만"""
    c, cl = ORBS[k]; dk = tuple(int(v * 0.62) for v in c)
    if size == 1: cells = [((0, 0), cl)]
    elif size == 2: cells = [((0, 0), cl), ((1, 0), c), ((-1, 0), c), ((0, 1), c), ((0, -1), c)]
    else:                                             # 마름모 빛방울: 가운데 흰빛, 둘레로 갈수록 짙게
        cells = [((0, 0), (255, 255, 246)), ((-1, 0), cl), ((0, -1), cl), ((1, 0), c), ((0, 1), c),
                 ((-1, -1), c), ((1, -1), c), ((-1, 1), c), ((1, 1), dk), ((-2, 0), c), ((2, 0), dk), ((0, -2), c), ((0, 2), dk)]
    for (dx, dy), col in cells:
        X, Y = int(round(x)) + dx, int(round(y)) + dy
        if 0 <= X < F and 0 <= Y < F and (not behind or img[Y, X, 3] == 0): img[Y, X] = col + (255,)

def elements():
    """네 정령 빛방울(물·불·땅·바람)이 지팡이 꽃에서 하나씩 나와 몸 둘레를 돌고, 고개로 좇다가 꽃으로 모여 반짝 → 방긋"""
    n = 14; cx, cy, rx, ry = 32.5, 38, 27, 11     # 12-21: rx 30 → 27 (오른쪽 끝에서 빛방울이 잘리던 것)
    out = []
    for t in range(n):
        o = {'bowL': (0, 1 if t in (3, 9) else 0), 'bowR': (0, 1 if t in (5, 11) else 0)}
        pos = []
        for k in range(4):
            if t < k: continue
            if t >= 10:                               # 꽃으로 모여듦
                pos.append(('in', k, (t - 9) / 3.0)); continue
            if t == k: pos.append(('flower', k, 0)); continue
            th = -0.6 + 0.85 * (t - k) + k * 0.25     # 꽃(오른쪽 위) 쪽에서 출발해 앞 → 왼쪽 → 뒤로 돎
            pos.append(('orbit', k, th))
        # 고개: 빛방울들이 몰린 쪽을 봄
        xs = [cx + rx * math.cos(p[2]) for p in pos if p[0] == 'orbit']
        mx = np.mean(xs) if xs else 40
        o['head'] = (1 if mx > 38 else (-1 if mx < 26 else 0), 0)
        eyes = 'closed' if t in (12, 13) else None
        o = drills(o, wave(t, n, [0, 0.3, 0.6, 0.8, 1, 1.2], 0.6, 0, -1), wave(t, n, [0, 0.3, 0.6, 0.8, 1, 1.2], 0.6, 1.2, 1))
        img, top = frame(o, eyes, tilt=[4, 3, 2, 2, 2, 3, 3, 3, 4, 4, 3, 2, 4, 4][t])
        fx, fy = top[0], top[1] - 1
        for (kind, k, v) in pos:
            if kind == 'flower': orb(img, fx + (k % 2) * 2 - 1, fy - 3, k, 2)
            elif kind == 'orbit':
                x = cx + rx * math.cos(v); y = cy + ry * math.sin(v)
                orb(img, x, y, k, 3, behind=math.sin(v) < -0.55)
            else:
                th = -0.6 + 0.85 * (9 - k) + k * 0.25
                x0 = cx + rx * math.cos(th); y0 = cy + ry * math.sin(th)
                a = min(1.0, v)
                orb(img, x0 + (fx - x0) * a, y0 + (fy - 2 - y0) * a, k, 3 if a < 0.6 else 2)
        if t == 12: sparkle(img, fx, fy - 2, 3)
        if t == 13:
            sparkle(img, fx, fy - 2, 1, fade=1)
            for k, (dx, dy) in enumerate(((-6, 2), (5, -3), (-3, -6), (6, 4))): put(img, fx + dx, fy + dy, ORBS[k][1])
        out.append(img)
    return out

FLW = [(236, 118, 164), (252, 250, 240), (252, 212, 84), (176, 140, 240)]      # 분홍·흰·노랑·보라 꽃
SPOTS = [(14, 62, 0), (49, 62, 1), (20, 63, 2), (55, 61, 3), (8, 61, 1), (43, 63, 0)]
def flower(img, x, y, stage, k):
    """발치 꽃: 0 새싹 · 1 줄기+잎+봉오리 · 2 활짝(꽃잎 다섯 + 노란 꽃술) · 3 꽃잎이 떨어지며 작아짐"""
    G1, G2 = (70, 150, 62), (150, 220, 110); c = FLW[k]; dk = tuple(int(v * 0.7) for v in c)
    if stage == 0: put(img, x, y, G2); put(img, x - 1, y, G1)
    elif stage == 1:
        put(img, x, y, G1); put(img, x, y - 1, G1); put(img, x - 1, y - 1, G2); put(img, x, y - 2, c); put(img, x, y - 3, dk)
    elif stage == 2:
        put(img, x, y, G1); put(img, x, y - 1, G1); put(img, x - 1, y - 1, G2); put(img, x + 1, y, G2)
        for (dx, dy) in ((0, -5), (-1, -4), (1, -4), (-1, -3), (1, -3)): put(img, x + dx, y + dy, c)
        put(img, x - 2, y - 4, dk); put(img, x + 2, y - 4, dk); put(img, x, y - 2, dk); put(img, x, y - 4, PISTIL); put(img, x, y - 3, (226, 170, 70))
    else:
        put(img, x, y, G1); put(img, x, y - 1, G1); put(img, x, y - 2, dk); put(img, x - 1, y - 3, c)

def bloom():
    """지팡이로 바닥을 톡 치면 발치에 꽃이 차례로 피고, 꽃잎이 바람에 흩날리며 사라짐"""
    n = 12; out = []
    hand = [(0, 0), (0, -2), (0, 1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)]
    dip = [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for t in range(n):
        o = {'hand': hand[t], 'upper': (0, dip[t]), 'bowL': (0, 1 if t in (2, 7) else 0), 'bowR': (0, 1 if t in (2, 7) else 0),
             'head': ((-1 if 3 <= t <= 5 else (1 if 6 <= t <= 8 else 0)), 1 if 3 <= t <= 8 else 0)}   # 발치를 내려다봄
        o = drills(o, wave(t, n, [0, 0.3, 0.5, 0.7, 0.9, 1.1], 0.6, 0, -1), wave(t, n, [0, 0.3, 0.5, 0.7, 0.9, 1.1], 0.6, 1.2, 1))
        eyes = 'closed' if t in (7, 8) else ('half' if t in (3, 4, 5, 6) else None)
        img, top = frame(o, eyes)
        hx, hy = hand_off(o); _, bot = staff_pts(BODY_GRIP[0] + hx, BODY_GRIP[1] + hy, STAFF_TILT)
        if t == 2:                                   # 바닥에 닿은 자리에 퍼지는 빛 고리
            for dx in (-3, -2, 2, 3): put(img, bot[0] + dx, min(63, bot[1]), (170, 255, 170))
            put(img, bot[0] - 1, bot[1] - 1, (226, 255, 226)); put(img, bot[0] + 1, bot[1] - 1, (226, 255, 226))
        if t == 3:
            for dx in (-5, -4, 4, 5): put(img, bot[0] + dx, min(63, bot[1]), (110, 220, 120))
        for i, (x, y, k) in enumerate(SPOTS):
            st = t - 3 - i // 2                      # 둘씩 차례로 핌
            if t >= 10: st = 3 if t == 10 else -1
            elif st > 2: st = 2
            if st >= 0: flower(img, x, y, st, k)
        if t >= 9:                                   # 흩날리는 꽃잎
            d = t - 8
            for i, (x, y, k) in enumerate(SPOTS):
                put(img, x + d + (i % 2), y - 6 - 3 * d - (i % 3), FLW[k]); put(img, x + d + 1 + (i % 2), y - 6 - 3 * d - (i % 3), tuple(int(v * 0.8) for v in FLW[k]))
                if t == 11: put(img, x + d * 2, y - 12 - (i % 2) * 2, FLW[(k + 1) % 4])
        out.append(img)
    return out

def laugh():
    """'오호호': 고개를 살짝 젖히고 눈웃음, 어깨가 통통 들썩이며 드릴 머리가 따라 튀고, 둘레에 작은 반짝임"""
    n = 12; out = []
    bob = [0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0]
    lean = [0, -1, -1, -1, -1, -1, -1, -1, -1, -1, 0, 0]
    for t in range(n):
        o = {'upper': (lean[t], bob[t]), 'head': (-1 if 1 <= t <= 9 else 0, 0),
             'bowL': (0, 1 if bob[t] == 0 and 2 <= t <= 9 else 0), 'bowR': (0, 1 if bob[t] == 0 and 2 <= t <= 9 else 0)}
        tip = 1 if bob[t] else -1
        for k in range(6):                            # 드릴 끝이 위아래로 통통
            if k >= 3 and 2 <= t <= 9:
                o[f'dl{k}'] = (0, -tip if k >= 4 else 0); o[f'dr{k}'] = (0, -tip if k >= 4 else 0)
        o = drills(o, [0, 0, 0, -1 if t in (3, 7) else 0, -1 if t in (3, 7) else 0, -1 if t in (3, 7) else 0],
                   [0, 0, 0, 1 if t in (5, 9) else 0, 1 if t in (5, 9) else 0, 1 if t in (5, 9) else 0])
        eyes = 'closed' if 1 <= t <= 9 else (None if t != 10 else 'half')
        img, top = frame(o, eyes, tilt=[4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4][t])
        hx = lean[t] + o['head'][0]; hy = bob[t]
        if 2 <= t <= 9:                               # 웃는 입
            put(img, MXF(33) + hx, 30 + hy, (196, 92, 98)); put(img, MXF(34) + hx, 30 + hy, (226, 128, 128))
            sp = [((13, 12), 1), ((52, 6), 1), ((9, 20), 0), ((56, 16), 0)][t % 4]
            sparkle(img, sp[0][0], sp[0][1], sp[1] + 2, fade=0 if t % 2 else 1)
        out.append(img)
    return out

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate), ('fly', fly),
          ('read', read), ('spirit', spirit), ('curtsy', curtsy), ('stop', stop), ('blink', blink),
          ('elements', elements), ('bloom', bloom), ('laugh', laugh)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn(); index[name] = list(range(len(allf), len(allf) + len(fr))); allf += fr
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save(OUT)
    json.dump(index, open(os.path.join(HERE, 'index.json'), 'w'))
    print({k: (v[0], v[-1]) for k, v in index.items()}, 'total', len(allf))
    # ───── 검사 ─────
    problems = []
    ref_face = BASE[FACE_BOX[1]:FACE_BOX[3], FACE_BOX[0]:FACE_BOX[2]].astype(int)
    base_h = np.ptp(np.where(A0)[0]) + 1
    for i, (b, eyes, off) in BODY.items():
        al = b[..., 3] > 0
        holes = (ndi.binary_fill_holes(al) & ~al).sum()
        ncomp = ndi.label(al, np.ones((3, 3)))[1]
        h = np.ptp(np.where(al)[0]) + 1
        if holes: problems.append((i, 'holes', holes))
        if ncomp != 1: problems.append((i, 'pieces', ncomp))
        if h > base_h: problems.append((i, 'taller', h - base_h))
        if eyes is None:
            best = min(np.abs(b[FACE_BOX[1]+dy:FACE_BOX[3]+dy, FACE_BOX[0]+dx:FACE_BOX[2]+dx].astype(int) - ref_face).sum()
                       for dy in range(-6, 6) for dx in range(-3, 4))
            if best: problems.append((i, 'face changed', best))
    print('checked', len(BODY), 'body frames; problems:', problems if problems else 'none')
