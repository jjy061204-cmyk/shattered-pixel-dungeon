# 정령사 동작 v5: 받은 그림(0번 프레임)을 그대로 쓰고, 부위별로 '정수 칸' 단위로만 옮겨 움직임을 만듦
#  → 칸을 늘이거나 비틀지 않으므로 도트가 뭉개지지 않고 몸이 길어지지 않음. 얼굴·눈은 그림의 칸을 그대로 씀
import math, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/home/claude/work/chibi'); sys.path.insert(0, '/home/claude/work/hd')
from anim64 import scroll

F = 64
RING = (16, 10, 18)
REF = np.array(Image.open('frame0_mouth.png').convert('RGBA'))
# 바깥 테두리(외곽선 색)를 떼어 내고, 합친 뒤 다시 두름
a = REF[..., 3] > 0
isring = a & (REF[..., 0] == RING[0]) & (REF[..., 1] == RING[1]) & (REF[..., 2] == RING[2])
outer = a & ~ndi.binary_erosion(a, np.ones((3, 3)))
BASE = REF.copy(); BASE[isring & outer] = 0
# 테두리 안쪽에 남은 외곽선 색 점도 바깥과 이어져 있으면 제거 (두 겹 방지)
A0 = BASE[..., 3] > 0

def poly(pts):
    m = np.zeros((F, F), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
YY, XX = np.mgrid[0:F, 0:F]
HEAD = (poly([(24, 2), (44, 2), (46, 10), (44, 19), (41, 24), (28, 24), (25, 19), (23, 10)]) |
        poly([(19, 3), (27, 3), (27, 13), (19, 13)]) | poly([(37, 1), (48, 2), (48, 11), (38, 11)])) & A0
DRL = poly([(6, 7), (24, 5), (25, 14), (25, 24), (24, 32), (24, 43), (13, 44), (6, 37), (5, 20)]) & A0 & ~HEAD
DRR = poly([(41, 4), (49, 5), (54, 12), (57, 22), (58, 30), (57, 41), (50, 43), (45, 41), (45, 28), (43, 20), (42, 12)]) & A0 & ~HEAD
TORSO = (YY >= 22) & (YY < 37) & A0 & ~HEAD & ~DRL & ~DRR
LEGS = (YY >= 56) & (XX >= 26) & (XX <= 42) & A0
SKIRT = A0 & ~HEAD & ~DRL & ~DRR & ~TORSO & ~LEGS
def seg(mask, y0, y1): return mask & (YY >= y0) & (YY < y1)
LAYERS = {
    'skirt': SKIRT & (YY < 42), 'skirtMid': SKIRT & (YY >= 42) & (YY < 48), 'skirtHem': SKIRT & (YY >= 48), 'legsL': LEGS & (XX <= 33), 'legsR': LEGS & (XX >= 34), 'torso': TORSO,
    'dlRoot': seg(DRL, 0, 18), 'dlMid': seg(DRL, 18, 30), 'dlTip': seg(DRL, 30, 64),
    'drRoot': seg(DRR, 0, 18), 'drMid': seg(DRR, 18, 30), 'drTip': seg(DRR, 30, 64),
    'head': HEAD,
}
ORDER = ['skirt', 'skirtMid', 'skirtHem', 'legsL', 'legsR', 'torso', 'dlRoot', 'dlMid', 'dlTip', 'drRoot', 'drMid', 'drTip', 'head']
assert sum(m.sum() for m in LAYERS.values()) == A0.sum(), 'layers must cover the sprite exactly'

# ── 눈: 그림의 칸을 옮겨서만 감음 (새로 찍지 않음) ──
EYES = [dict(lash=[(30, 18), (31, 18), (32, 18), (29, 19)], iris=[(30, 19), (31, 19), (32, 19), (30, 20), (31, 20)]),
        dict(lash=[(36, 17), (37, 17), (38, 17), (39, 18)], iris=[(36, 18), (37, 18), (38, 18), (36, 19), (37, 19)])]
def eye_image(img, state):
    """state None/'half'/'closed'. 눈 둘레 피부색은 바로 아래 칸에서 가져오고, 속눈썹 칸을 한 칸 아래로 내려 감은 눈을 만듦"""
    if state is None: return img
    out = img.copy()
    for e in EYES:
        cells = e['lash'] + e['iris']
        skin_src = {}
        for (x, y) in cells:
            # 같은 열에서 눈 아래로 처음 나오는 피부 칸
            yy = max(c[1] for c in cells if c[0] == x) + 1
            skin_src[(x, y)] = tuple(img[yy, x])
        lash = {(x, y): tuple(img[y, x]) for (x, y) in e['lash']}
        if state == 'closed':
            for (x, y) in cells: out[y, x] = skin_src[(x, y)]
            for (x, y), c in lash.items(): out[y + 1, x] = c
        else:   # half: 속눈썹은 제자리, 눈동자 윗줄을 속눈썹 색으로 덮어 반쯤 감김
            top = min(c[1] for c in e['iris'])
            for (x, y) in e['iris']:
                if y == top:
                    above = [c for (lx, ly), c in lash.items() if lx == x]
                    if above: out[y, x] = above[0]
    return out

def compose(off, eyes=None, base=None):
    """off: {층: (dx, dy)}. 'all'은 모든 층에, 'upper'는 머리·몸통·드릴에 더해짐"""
    base = BASE if base is None else base
    img_head = eye_image(base, eyes)
    out = np.zeros((F, F, 4), np.uint8); cover = np.zeros((F, F), bool)
    ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0))
    for name in ORDER:
        m = LAYERS[name]
        dx, dy = off.get(name, (0, 0))
        dx += ga[0]; dy += ga[1]
        if not (name.startswith('skirt') or name.startswith('legs')): dx += up[0]; dy += up[1]
        if name.startswith('dl') or name.startswith('dr'):
            hd = off.get('head', (0, 0))
            if name.endswith('Root'): dx += hd[0]; dy += hd[1]
        src = img_head if name == 'head' else base
        ys, xs = np.where(m)
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
        out[ny[ok], nx[ok]] = src[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
    # 부위 사이에 생긴 1칸 틈만 가장 가까운 색으로 메움 (실루엣 바깥은 건드리지 않음)
    closed = ndi.binary_closing(cover, np.ones((3, 3)), iterations=2) | ndi.binary_fill_holes(cover)
    inside = np.zeros_like(cover)
    ys0, xs0 = np.where(A0); ny0, nx0 = ys0 + ga[1], xs0 + ga[0]
    ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
    gap = closed & ~cover & (inside | ndi.binary_fill_holes(cover))
    if gap.any():
        _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
        out[gap] = out[iy[gap], ix[gap]]
    return out

def ring(img):
    a = img[..., 3] > 0
    r = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r] = RING + (255,); return img

# ── 소품: 칸 단위로 찍히는 숲의 완드·빛 ──
WOOD = (190, 128, 66); WOOD_L = (226, 172, 104); WOOD_D = (96, 58, 32); LEAF = (86, 172, 72); GEM = (110, 236, 150); GEM_L = (226, 255, 226)
def line_pts(x0, y0, x1, y1):
    pts = []; dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1: break
        e2 = 2*err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
    return pts
def put(img, x, y, c, outline=False):
    if 0 <= x < F and 0 <= y < F: img[y, x] = tuple(c) + (255,)
def wand(img, hx, hy, ang, L=11):
    a = math.radians(ang)
    tx, ty = int(round(hx + math.cos(a)*L)), int(round(hy + math.sin(a)*L))
    bx, by = int(round(hx - math.cos(a)*2)), int(round(hy - math.sin(a)*2))
    pts = line_pts(bx, by, tx, ty)
    n = (-math.sin(a), math.cos(a))
    for i, (x, y) in enumerate(pts):
        put(img, int(round(x + n[0])), int(round(y + n[1])), WOOD_D)
    for i, (x, y) in enumerate(pts):
        put(img, x, y, WOOD_L if i > len(pts)*0.55 else WOOD)
    # 끝의 보석과 잎
    put(img, tx, ty, GEM_L); put(img, tx + (1 if math.cos(a) >= 0 else -1), ty, GEM)
    put(img, tx, ty + (1 if math.sin(a) >= 0 else -1), GEM)
    lx, ly = int(round(tx - math.cos(a)*2 + n[0]*2)), int(round(ty - math.sin(a)*2 + n[1]*2))
    put(img, lx, ly, LEAF); put(img, int(round(tx - math.cos(a)*2 - n[0]*2)), int(round(ty - math.sin(a)*2 - n[1]*2)), LEAF)
    return (tx, ty)
def sparkle(img, cx, cy, r):
    cols = [(255, 255, 236), (190, 255, 170), (110, 220, 120)]
    put(img, cx, cy, cols[0])
    for i in range(1, r + 1):
        c = cols[min(2, i - 1)]
        for (dx, dy) in ((i, 0), (-i, 0), (0, i), (0, -i)): put(img, cx + dx, cy + dy, c)
        if i >= 2:
            for (dx, dy) in ((i - 1, i - 1), (-i + 1, i - 1), (i - 1, -i + 1), (-i + 1, -i + 1)): put(img, cx + dx, cy + dy, cols[2])
WISP = ["..w..", ".wGw.", "wGWGw", ".wGw.", "..w.."]
WISPC = {'w': (90, 210, 110), 'G': (170, 255, 170), 'W': (255, 255, 240)}
def sprite(img, grid, pal, cx, cy):
    h = len(grid); w = len(grid[0])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal: put(img, cx - w//2 + x, cy - h//2 + y, pal[ch])

GRIP = (40, 30)   # 가슴께 오른손

# ───────── 동작 ─────────
def idle_offsets(t):
    up = [0, 0, 0, 1, 1, 1, 1, 0][t]
    return {'upper': (0, up),
            'dlMid': ([0, 0, 0, -1, -1, -1, 0, 0][t], 0), 'dlTip': ([0, 0, -1, -1, -2, -1, -1, 0][t], 0),
            'drMid': ([0, 0, 0, 0, 1, 1, 1, 0][t], 0), 'drTip': ([0, 0, 0, 1, 1, 2, 1, 1][t], 0)}
def idle(): return [ring(compose(idle_offsets(t))) for t in range(8)]
def blink(): return [ring(compose(idle_offsets(5), 'half')), ring(compose(idle_offsets(5), 'closed')), ring(compose(idle_offsets(6), 'half'))]

def walk():
    """오른쪽을 보고 걷기(왼쪽은 게임이 뒤집음): 몸 전체가 2~3칸 통통 튀고, 발을 번갈아 들어 앞으로 내딛으며,
    치맛단이 발을 따라 흔들리고, 드릴 머리 끝은 뒤로 날림. 모두 정수 칸 이동"""
    bob = [0, -2, -3, -1, 0, -2, -3, -1]
    footL = [(0, 0), (1, -2), (2, -3), (1, -1), (0, 0), (-1, 0), (-1, 0), (0, 0)]
    footR = [(0, 0), (-1, 0), (-1, 0), (0, 0), (0, 0), (1, -2), (2, -3), (1, -1)]
    hem = [0, 1, 2, 1, 0, -1, -2, -1]
    mid = [0, 0, 1, 1, 0, 0, -1, -1]
    tip = [-1, -2, -3, -2, -1, -2, -3, -2]
    mdl = [0, -1, -2, -1, 0, -1, -2, -1]
    out = []
    for t in range(8):
        o = {'all': (0, bob[t]), 'upper': (1, 0),
             'skirtHem': (hem[t], 0), 'skirtMid': (mid[t], 0),
             'legsL': footL[t], 'legsR': footR[t],
             'dlMid': (mdl[t], 0), 'dlTip': (tip[t], 0), 'drMid': (mdl[t], 0), 'drTip': (tip[t], 0)}
        out.append(ring(compose(o)))
    return out

def stop():
    """멈추면 몸은 바로 서고, 뒤로 날리던 드릴 머리와 치맛단만 앞으로 쏠렸다가 제자리로"""
    seq = [(1, 1, 1), (2, 1, 1), (1, 0, 0), (0, 0, 0)]
    out = []
    for tp, md, hm in seq:
        out.append(ring(compose({'dlTip': (tp, 0), 'drTip': (tp, 0), 'dlMid': (md, 0), 'drMid': (md, 0), 'skirtHem': (hm, 0)})))
    return out

def attack():
    specs = [(-1, 100, 0), (0, -80, 1), (1, -40, 2), (1, -6, 3), (1, 2, 4), (0, 55, 0)]
    out = []
    for i, (lean, ang, r) in enumerate(specs):
        o = {'upper': (lean, 0), 'dlTip': (-lean, 0), 'drTip': (-lean, 0)}
        img = compose(o)
        tip = wand(img, GRIP[0] + lean, GRIP[1], ang)
        img = ring(img)
        if r: sparkle(img, tip[0] + int(round(math.cos(math.radians(ang))*2)), tip[1] + int(round(math.sin(math.radians(ang))*2)), r)
        out.append(img)
    return out

def shear(img, k):
    """아래(발)를 고정하고 위로 갈수록 오른쪽으로 정수 칸씩 밀어 기울임 (칸을 섞지 않음)"""
    out = np.zeros_like(img)
    for y in range(F):
        s = (62 - y) // k if k else 0
        if s >= 0:
            out[y, s:] = img[y, :F - s] if s else img[y]
    return out
def die():
    frames = []
    frames.append(ring(compose({'upper': (0, 1)}, 'half')))
    frames.append(ring(compose({'upper': (0, 2), 'head': (0, 1)}, 'closed')))
    body = compose({'upper': (0, 2), 'head': (0, 1)}, 'closed')
    frames.append(ring(shear(body, 6)))
    frames.append(ring(shear(body, 3)))
    lying = np.rot90(compose({'dlTip': (-1, 0), 'drTip': (1, 0)}, 'closed'), k=-1)
    ys, xs = np.where(lying[..., 3] > 0)
    lie = np.zeros_like(lying)
    h = ys.max() - ys.min() + 1; w = xs.max() - xs.min() + 1
    oy = 62 - h; ox = (F - w)//2
    lie[oy:oy + h, ox:ox + w] = lying[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    up = np.zeros_like(lie); up[:-2] = lie[2:]
    frames.append(ring(up)); frames.append(ring(lie))
    return frames

def operate():
    out = []
    for t in range(4):
        o = {'upper': (0, 1)}
        img = compose(o)
        # 가슴께 오른손 부분만 한 칸씩 꼼지락
        if t % 2:
            patch = img[27:33, 37:43].copy()
            pa = patch[..., 3] > 0
            region = img[28:34, 36:42]
            region[pa] = patch[pa]
        out.append(ring(img))
    return out

def fly():
    out = []
    for t in range(2):
        lift = [-3, -4][t]
        o = {'all': (0, lift), 'dlTip': (-1, 0), 'drTip': (1, 0), 'legsL': (0, -1), 'legsR': (0, -1)}
        out.append(ring(compose(o)))
    return out

def read():
    out = []
    for t in range(3):
        o = {'head': (0, 1 if t else 0)}
        img = ring(compose(o))
        if t: scroll(img, 36, 35 + (t - 1))
        out.append(img)
    return out

def spirit():
    path = [((52, 36), 0, 0), ((55, 26), 1, 1), ((51, 13), 2, 1), ((40, 3), 2, 0), ((25, 4), 2, -1), ((13, 16), 2, -1),
            ((19, 30), 2, 0), ((34, 33), 2, 0), ((34, 32), 3, 0), ((34, 30), 4, 0)]
    out = []
    for i, ((wx, wy), sz, hd) in enumerate(path):
        eyes = 'closed' if i in (7, 8) else None
        img = ring(compose({'head': (hd, 0), 'dlRoot': (0, 0)}, eyes))
        if sz == 0: put(img, wx, wy, (200, 255, 190))
        elif sz == 1: sprite(img, [".w.", "wWw", ".w."], WISPC, wx, wy)
        elif sz == 2: sprite(img, WISP, WISPC, wx, wy)
        elif sz == 3: sparkle(img, wx, wy, 2)
        else:
            for (dx, dy) in ((-5, -3), (5, -4), (-3, 4), (4, 3), (0, -7)):
                sprite(img, [".w.", "wWw", ".w."], WISPC, wx + dx, wy + dy)
        out.append(img)
    return out

def curtsy():
    seq = [(0, 0, None), (1, 0, None), (2, 1, 'half'), (3, 1, 'closed'), (3, 1, 'closed'), (2, 1, 'half'), (1, 0, None), (0, 0, None)]
    return [ring(compose({'upper': (0, d), 'head': (0, h), 'dlTip': (0, -min(d, 1)), 'drTip': (0, -min(d, 1))}, e)) for d, h, e in seq]

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate),
          ('fly', fly), ('read', read), ('spirit', spirit), ('curtsy', curtsy), ('stop', stop), ('blink', blink)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn(); index[name] = list(range(len(allf), len(allf) + len(fr))); allf += fr
        print(name, index[name])
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save('elementalist_hd.png')
    # 확인 1: 0번 프레임이 받은 그림과 똑같은지
    d = np.abs(allf[0].astype(int) - REF.astype(int)).sum(-1)
    print('frame0 vs ref: differing px =', (d > 0).sum())
