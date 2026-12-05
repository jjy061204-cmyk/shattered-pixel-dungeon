# 뱀파이어 64x64 동작 전체 (2차 움직임 포함)
# 몸(1차)은 관절점 + 몸 전체 기울기·이동·눌림으로, 머리카락·드레스 자락·리본(2차)은 스프링으로 뒤따라오게 계산
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator
import make64
from extra import draw, sprite_at, sword, GLASS, GLASS_EMPTY, ZZ
from anim64 import scroll

F = 64
SMOOTH = 3.0
FEET = (32.0, 62.0)
BASE = np.array(Image.open('vamp64_base.png').convert('RGBA'))

# ── 관절점 (64 프레임 좌표) ──
REST = {
    'top': (30, 10), 'head': (30, 22), 'face': (30, 27), 'neck': (30, 32), 'rose': (41, 13),
    'shL': (25, 35), 'shR': (37, 35), 'elL': (22, 41), 'elR': (40, 41), 'haL': (22, 47), 'haR': (41, 47),
    'chest': (31, 40), 'hip': (31, 47),
    'kL': (29, 55), 'kR': (35, 55), 'fL': (29, 62), 'fR': (36, 62),
    # 2차: 머리카락 (위→아래), 드레스 자락, 리본
    'hL1': (19, 27), 'hL2': (14, 38), 'hL3': (11, 47), 'hL4': (12, 55),
    'hR1': (43, 28), 'hR2': (50, 37), 'hR3': (54, 46), 'hR4': (52, 53),
    'dL2': (13, 57), 'dL1': (20, 60), 'dR1': (44, 60), 'dR2': (52, 57),
    'rib': (45, 22),
}
HEAD = ('top', 'head', 'face', 'rose')
UPPER = HEAD + ('neck', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'chest')
# 2차 점: (부모, 단단함, 바람을 받는 정도)
SEC = {
    'hL1': ('head', 0.50, 0.3), 'hL2': ('hL1', 0.34, 0.6), 'hL3': ('hL2', 0.24, 0.85), 'hL4': ('hL3', 0.18, 1.0),
    'hR1': ('head', 0.50, 0.3), 'hR2': ('hR1', 0.34, 0.6), 'hR3': ('hR2', 0.24, 0.85), 'hR4': ('hR3', 0.18, 1.0),
    'dL2': ('hip', 0.26, 0.35), 'dL1': ('hip', 0.32, 0.2), 'dR1': ('hip', 0.32, 0.2), 'dR2': ('hip', 0.26, 0.35),
    'rib': ('rose', 0.30, 0.8),
}
ORDER = ['hL1', 'hL2', 'hL3', 'hL4', 'hR1', 'hR2', 'hR3', 'hR4', 'dL2', 'dL1', 'dR1', 'dR2', 'rib']
NAMES = list(REST)
P0 = np.array([REST[n] for n in NAMES], float)

def V(x, y): return np.array([x, y], float)

# ── 몸 전체 변형 ──
def fwd(p, g):
    rot, sh, sq = g
    x, y = p[0] - FEET[0], (p[1] - FEET[1]) * sq
    a = math.radians(rot)
    return V(x*math.cos(a) - y*math.sin(a) + FEET[0] + sh[0], x*math.sin(a) + y*math.cos(a) + FEET[1] + sh[1])

def inv(q, g):
    rot, sh, sq = g
    x, y = q[0] - sh[0] - FEET[0], q[1] - sh[1] - FEET[1]
    a = math.radians(-rot)
    x, y = x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a)
    return V(x + FEET[0], y/sq + FEET[1])

def warp(off, g):
    rot, sh, sq = g
    Q = P0.copy()
    for i, n in enumerate(NAMES):
        if n in off: Q[i] = Q[i] + off[n]
    # 고정점은 프레임 바깥 멀리 둠 (프레임 끝에 붙어 있으면 발 근처가 찢어지듯 늘어남)
    lo, hi = -24, F + 24
    border = [(x, y) for x in np.linspace(lo, hi, 6) for y in (lo, hi)] + [(x, y) for x in (lo, hi) for y in np.linspace(lo, hi, 6)[1:-1]]
    src = np.vstack([P0, border]); dst = np.vstack([Q, border])
    rbf = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=SMOOTH)
    yy, xx = np.mgrid[0:F, 0:F]
    pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(float)
    p = pts - np.array(sh, float) - np.array(FEET)
    a = math.radians(rot); c, s = math.cos(-a), math.sin(-a)
    p = np.stack([p[:, 0]*c - p[:, 1]*s, p[:, 0]*s + p[:, 1]*c], 1)
    p[:, 1] /= sq
    p = p + np.array(FEET)
    sp = p + rbf(p)
    mx = sp[:, 0].reshape(F, F).astype(np.float32); my = sp[:, 1].reshape(F, F).astype(np.float32)
    return cv2.remap(BASE, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

# ── 2차 움직임: 스프링 시뮬레이션 ──
def simulate(poses, loop=True, wind=None, gravity=0.0, sub=4):
    """poses: [(1차 오프셋 dict, 몸 변형 g)] → 같은 길이의 2차 오프셋 dict 목록"""
    n = len(poses)
    pos = {}; vel = {}
    def target(k, prim, g, cur):
        par, stiff, wk = SEC[k]
        if par in SEC: ppos = cur[par]
        else: ppos = fwd(V(*REST[par]) + prim.get(par, V(0, 0)), g)
        rel = V(*REST[k]) - V(*REST[par])
        a = math.radians(g[0])
        rel = V(rel[0]*math.cos(a) - rel[1]*math.sin(a)*g[2], rel[0]*math.sin(a) + rel[1]*math.cos(a)*g[2])
        t = ppos + rel
        if wind is not None: t = t + wind[i_frame[0]] * wk
        if gravity: t = t + V(0, gravity*wk)
        return t
    i_frame = [0]
    # 처음엔 제자리에 매달린 상태로
    prim0, g0 = poses[0]
    for k in ORDER:
        pos[k] = target(k, prim0, g0, pos) if False else None
    for k in ORDER:
        pos[k] = target(k, prim0, g0, pos); vel[k] = V(0, 0)
    cycles = 4 if loop else 1
    out = [None]*n
    for c in range(cycles):
        for i in range(n):
            i_frame[0] = i
            prim, g = poses[i]
            for _ in range(sub):
                for k in ORDER:
                    t = target(k, prim, g, pos)
                    stiff = SEC[k][1]
                    vel[k] = (vel[k] + (t - pos[k]) * stiff) * 0.62
                    pos[k] = pos[k] + vel[k] / sub * 2.2
                    # 너무 멀리 늘어나지 않게
                    d = pos[k] - t
                    L = np.hypot(*d)
                    lim = 2.6 if k[0] == 'd' else 4.2
                    if L > lim: pos[k] = t + d * (lim / L)
            if c == cycles - 1:
                out[i] = {k: inv(pos[k], g) - V(*REST[k]) for k in ORDER}
    return out

# ── 눈: 깜빡임 ──
EYE_COLS = {c for (_, _, c) in make64.EYES['vamp']}
ys, xs = np.where(BASE[..., 3] > 0)
EYES = [(x, y) for x, y in zip(xs, ys) if tuple(BASE[y, x, :3]) in EYE_COLS]
SKIN = (246, 226, 222); LASH = (70, 30, 44)

def close_eyes(fr, prim, g, half=False):
    if not EYES: return
    hoff = prim.get('face', V(0, 0))
    rows = sorted({y for _, y in EYES}); bottom = rows[-1]
    for (x, y) in EYES:
        q = fwd(V(x, y) + hoff, g); X, Y = int(round(q[0])), int(round(q[1]))
        if not (0 <= X < F and 0 <= Y < F): continue
        if half and y == bottom: continue
        fr[Y, X] = SKIN + (255,)
    for (x, y) in EYES:
        if y == bottom:
            q = fwd(V(x, (bottom - 1) if half else bottom) + hoff, g); X, Y = int(round(q[0])), int(round(q[1]))
            if 0 <= X < F and 0 <= Y < F: fr[Y, X] = LASH + (255,)

def render(prim, sec, g, blink=False, half=False):
    off = dict(prim); off.update(sec)
    fr = warp(off, g)
    if blink or half: close_eyes(fr, prim, g, half=half)
    return fr

def hand_at(prim, g, h='haR'):
    return fwd(V(*REST[h]) + prim.get(h, V(0, 0)), g)

def upper(dx, dy, head=None):
    o = {n: V(dx, dy) for n in UPPER}
    if head is not None:
        for n in HEAD: o[n] = V(dx, dy) + head
    return o

G0 = (0.0, (0.0, 0.0), 1.0)

# ───────── 동작 ─────────
def idle():
    """0~7: 숨쉬기 + 머리카락·드레스가 산들바람에 흔들림, 6번째 프레임에 눈 깜빡임"""
    poses = []; wind = []
    for k in range(8):
        t = k/8*2*math.pi
        b = (1 - math.cos(t))/2              # 0 → 1 → 0 들숨 날숨
        o = upper(0, 1.4*b, head=V(0.6*math.sin(t), 0.4*b))
        o['shL'] = V(0, 1.8*b); o['shR'] = V(0, 1.8*b); o['hip'] = V(0, 0.6*b)
        o['haL'] = V(0, 1.2*b); o['haR'] = V(0, 1.2*b)
        poses.append((o, (0.0, (0.0, 0.0), 1.0 - 0.012*b)))
        wind.append(V(2.2*math.sin(t + 0.6), 0.5*math.cos(t)))
    sec = simulate(poses, wind=wind)
    return [render(p, s, g, blink=(i == 6)) for i, ((p, g), s) in enumerate(zip(poses, sec))]

def walk():
    """8~15: 앞으로 기울어 튀듯 걸음. 머리카락은 뒤로 날리고 걸음마다 출렁, 드레스 자락은 다리를 따라 펄럭임"""
    poses = []; wind = []
    for k in range(8):
        t = k/8*2*math.pi; sn = math.sin(t); cs = math.cos(t)
        bob = abs(sn)
        o = upper(0.6*cs, 0, head=V(0.4, -0.6*bob))
        o['fL'] = V(4.5*sn, -5*max(0, sn)); o['fR'] = V(-4.5*sn, -5*max(0, -sn))
        o['kL'] = V(2.5*sn, -3*max(0, sn)); o['kR'] = V(-2.5*sn, -3*max(0, -sn))
        o['hip'] = V(0.8*sn, 0)
        # 어깨는 다리와 반대로 살짝 비틀림, 팔은 크게 흔듦
        o['shL'] = o['shL'] + V(0, 0.8*sn); o['shR'] = o['shR'] + V(0, -0.8*sn)
        o['haL'] = o['haL'] + V(-4*sn, -1.5*bob); o['haR'] = o['haR'] + V(4*sn, -1.5*bob)
        o['elL'] = o['elL'] + V(-2*sn, -0.8*bob); o['elR'] = o['elR'] + V(2*sn, -0.8*bob)
        g = (3.0 + 1.5*bob, (0.0, -3.2*bob), 1.0 - 0.03*(1 - bob))
        poses.append((o, g))
        # 앞으로 나아가며 받는 바람 (뒤쪽 = 왼쪽) + 다리가 차올리는 자락
        wind.append(V(-1.8 - 0.5*bob, -0.4*bob))
    sec = simulate(poses, wind=wind)
    out = []
    for i, ((p, g), s) in enumerate(zip(poses, sec)):
        t = i/8*2*math.pi; sn = math.sin(t)
        s = dict(s)
        s['dL1'] = s['dL1'] + V(1.0*sn, -1.4*max(0, sn)); s['dR1'] = s['dR1'] + V(1.0*sn, -1.4*max(0, -sn))
        out.append(render(p, s, g))
    return out

def die():
    """16~21: 무릎이 꺾이며 휘청 → 뒤로 넘어가며 머리카락이 흩날림 → 바닥에 눕고 한 번 튕긴 뒤 머리카락이 펼쳐짐"""
    import make64 as M
    frames = []
    # 휘청: 머리카락·자락이 위로 들림
    o = upper(0, 3); o['haL'] = V(-4, -6); o['haR'] = V(4, -6); o['kL'] = V(-2, 2); o['kR'] = V(2, 2); o['hip'] = V(0, 3)
    s = {'hL3': V(-2, -3), 'hL4': V(-3, -4), 'hR3': V(2, -3), 'hR4': V(3, -4), 'hL2': V(-1, -1), 'hR2': V(1, -1),
         'dL2': V(-1, -2), 'dR2': V(1, -2), 'rib': V(1, -2)}
    frames.append(render(o, s, (-10.0, (0.0, 0.0), 0.9), half=True))
    # 넘어가는 중: 머리카락이 발 쪽(뒤)으로 끌려옴
    for deg, k in ((30, 1.0), (58, 1.3), (84, 1.0)):
        s = {'hL3': V(2*k, 3*k), 'hL4': V(3*k, 4*k), 'hR3': V(1*k, 3*k), 'hR4': V(2*k, 4*k), 'hL2': V(1, 2*k), 'hR2': V(1, 2*k),
             'dL2': V(1, -1*k), 'dR2': V(1, -1*k), 'rib': V(2, 2*k)}
        img = render({'haL': V(-3, -4), 'haR': V(3, -4)}, s, G0, blink=True)
        frames.append(M.fall(img, deg))
    # 바닥에 닿아 튕김
    s = {'hL3': V(-2, -1), 'hL4': V(-3, -2), 'hR3': V(2, -1), 'hR4': V(3, -2), 'dL2': V(-1, -2), 'dR2': V(1, -2)}
    img = render({}, s, G0, blink=True)
    f = M.fall(img, 90); f = np.roll(f, -2, axis=0); f[-2:] = 0
    frames.append(f)
    # 가라앉음: 머리카락이 바닥에 펼쳐짐
    s = {'hL3': V(-3, 1), 'hL4': V(-4, 2), 'hR3': V(3, 1), 'hR4': V(4, 2), 'dL2': V(-2, 1), 'dR2': V(2, 1)}
    img = render({}, s, G0, blink=True)
    frames.append(M.fall(img, 90))
    return frames

def attack():
    """22~25: 장검을 치켜들었다가 → 돌진하며 베고 → 내려 벤 뒤 → 자세를 되찾음. 머리카락·드레스가 휘둘림을 따라 휘날림"""
    specs = [  # (몸 오프셋, 손 오프셋, 회전, 이동, 칼 각도, 칼 길이)
        (V(-2, 0), V(-4, -10), -8, (-2, 0), -125, 12),
        (V(2, 0), V(11, -2), 10, (2, 0), 30, 13),
        (V(1, 0), V(8, 3), 6, (1, 0), 74, 12),
        (V(0, 0), V(3, 1), 2, (0, 0), 100, 11),
    ]
    poses = []
    for body, hoff, rot, sh, _, _ in specs:
        o = upper(body[0], body[1])
        o['haR'] = hoff + body; o['elR'] = (hoff + body)*0.5
        o['hip'] = body*0.5
        poses.append((o, (float(rot), sh, 1.0)))
    # 시작 전 정지 자세 두 칸을 앞에 붙여 출발을 자연스럽게
    lead = [({}, G0)]*2
    sec = simulate(lead + poses, loop=False, wind=[V(0, 0)]*2 + [V(2, 0), V(-4, -1), V(-3, 0), V(-1, 0)])[2:]
    out = []
    for (p, g), s, spec in zip(poses, sec, specs):
        fr = render(p, s, g)
        h = hand_at(p, g)
        draw(fr, sword(h[0], h[1], spec[4], L=spec[5]))
        out.append(fr)
    return out

def operate():
    """26~29: 몸을 숙여 두 손을 번갈아 아래로. 숙이면 머리카락이 앞으로 쏟아짐"""
    poses = []
    for i in range(4):
        dn = (1 - math.cos(i/4*2*math.pi))/2
        o = upper(2, 3); o['hip'] = V(1, 2); o['kL'] = V(1, 2); o['kR'] = V(1, 2)
        o['haR'] = V(6, 9 if i % 2 == 0 else 4); o['haL'] = V(4, 4 if i % 2 == 0 else 9)
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        poses.append((o, (7.0, (0, 0), 0.9)))
    sec = simulate(poses, wind=[V(1.5, 1.0)]*4)
    return [render(p, s, g) for (p, g), s in zip(poses, sec)]

def fly():
    """30, 31: 떠오른 채 둥실, 머리카락과 드레스가 위로 부풀어 오름"""
    poses = []; wind = []
    for i in range(2):
        o = upper(0, 0); o['fL'] = V(2, -5); o['fR'] = V(-2, -5); o['kL'] = V(1, -3); o['kR'] = V(-1, -3)
        o['haL'] = V(-5, -5 - i); o['haR'] = V(5, -5 - i); o['elL'] = V(-3, -3); o['elR'] = V(3, -3)
        poses.append((o, (3.0, (0, -5 - i), 1.0)))
        wind.append(V(0, -2.5 - i))
    sec = simulate(poses, wind=wind)
    out = []
    for (p, g), s in zip(poses, sec):
        s = dict(s)
        for k, v in (('hL3', V(-1.5, 0)), ('hL4', V(-2.5, -1)), ('hR3', V(1.5, 0)), ('hR4', V(2.5, -1)),
                     ('dL2', V(-2, -2)), ('dR2', V(2, -2)), ('dL1', V(-1, -2)), ('dR1', V(1, -2))):
            s[k] = s[k] + v
        out.append(render(p, s, g))
    return out

def read():
    """32~34: 두 손을 가슴 앞에 모아 두루마리를 펴고 고개를 숙여 읽음"""
    out = []
    poses = []
    for i in range(3):
        target = V(*REST['neck']) + V(2, 13)
        o = upper(0, 0, head=V(1, 1 + min(i, 2)))
        k = 0.5 if i == 0 else 1.0
        o['haR'] = (target + V(4, 0) - V(*REST['haR']))*k; o['haL'] = (target + V(-4, 0) - V(*REST['haL']))*k
        o['elR'] = o['haR']*0.5; o['elL'] = o['haL']*0.5
        poses.append((o, (-2.0, (0, 0), 1.0)))
    sec = simulate(poses, loop=False, wind=[V(0.5, 0.5)]*3)
    for i, ((p, g), s) in enumerate(zip(poses, sec)):
        fr = render(p, s, g)
        if i > 0:
            t = fwd(V(*REST['neck']) + V(2, 13), g)
            scroll(fr, t[0] + 1, t[1] - 1 + (i - 1))
        out.append(fr)
    return out

def wine():
    """35~42: 와인잔을 가슴 앞 → 입가로 → 마시고 → 눈 감고 음미 → 잔을 돌림. 머리를 젖힐 때 머리카락이 따라 흔들림"""
    neck = V(*REST['neck']); headp = V(*REST['head'])
    chest = neck + V(6, 9); mouth = headp + V(5, 6)
    steps = [  # (손 목표, 머리 오프셋, 눈, 빈 잔, 잔 기울기, 잔 돌림)
        (None, V(0, 0), False, False, 0, 0),
        (chest + V(0, 3), V(0, 0), False, False, 0, 0),
        (chest, V(0, 0), False, False, 0, 0),
        (mouth, V(0, -1), False, False, -1, 0),
        (mouth, V(-0.5, -1.5), 'closed', True, -1, 0),
        (chest, V(0, 0.5), 'closed', True, 0, 0),
        (chest, V(0, 0), 'half', True, 0, 1),
        (chest, V(0, 0), False, True, 0, -1),
    ]
    poses = []
    for tgt, hd, *_ in steps:
        o = upper(0, 0, head=hd)
        if tgt is not None:
            o['haR'] = tgt - V(*REST['haR']); o['elR'] = o['haR']*0.5
        poses.append((o, G0))
    sec = simulate(poses, loop=False, wind=[V(0.6*math.sin(i), 0) for i in range(8)])
    out = []
    for (p, g), s, (tgt, hd, eye, empty, tilt, swirl) in zip(poses, sec, steps):
        fr = render(p, s, g, blink=(eye == 'closed'), half=(eye == 'half'))
        h = hand_at(p, g)
        gl = GLASS_EMPTY if empty else GLASS
        grid = gl[0]
        if swirl: grid = [grid[0], ("WRRrW" if swirl > 0 else "WrRRW")] + grid[2:]
        draw(fr, sprite_at(grid, gl[1], h[0] + tilt, h[1] - 4))
        out.append(fr)
    return out

def doze():
    """43~51: 눈이 감기며 고개가 꾸벅 떨어지고, 머리카락이 앞으로 쏠리며 z가 떠오르다 → 화들짝 깨며 머리카락이 튀어오름"""
    headp = V(*REST['head'])
    steps = [  # (머리 오프셋, 눈, Z, 깸)
        (V(0, 0), 'half', None, False),
        (V(0, 1), 'closed', None, False),
        (V(0.5, 2), 'closed', [('z', 11, -8)], False),
        (V(1, 3.5), 'closed', [('z', 12, -10)], False),
        (V(1, 4.5), 'closed', [('z', 12, -11), ('Z', 15, -15)], False),
        (V(1, 3.5), 'closed', [('Z', 14, -13)], False),
        (V(1, 5), 'closed', [('Z', 15, -16)], False),
        (V(0, -1.5), None, None, True),
        (V(0, 0), None, None, False),
    ]
    poses = []
    for hd, *_ in steps:
        o = {n: hd for n in HEAD}; o['neck'] = hd*0.3
        o['shL'] = V(0, hd[1]*0.25); o['shR'] = V(0, hd[1]*0.25)
        poses.append((o, (0.0, (0.0, -1.0) if _[2] else (0.0, 0.0), 1.0)))
    sec = simulate(poses, loop=False, wind=[V(0, 0)]*9, gravity=0.0)
    out = []
    for (p, g), s, (hd, eye, z, jolt) in zip(poses, sec, steps):
        fr = render(p, s, g, blink=(eye == 'closed'), half=(eye == 'half'))
        if z:
            for (ch, zx, zy) in z:
                draw(fr, sprite_at(ZZ[ch][0], ZZ[ch][1], headp[0] + zx, headp[1] + zy))
        if jolt:
            draw(fr, sprite_at(["W", "W", "W", ".", "W"], {'W': (255, 255, 255)}, headp[0] + 12, headp[1] - 9))
        out.append(fr)
    return out

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate),
          ('fly', fly), ('read', read), ('wine', wine), ('doze', doze)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn()
        index[name] = list(range(len(allf), len(allf) + len(fr)))
        allf += fr
        print(name, index[name])
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save('vampire_hd.png')
    # 동작별 GIF
    def gif(fn, seq, dur):
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(allf[i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(fn, save_all=True, append_images=ims[1:], duration=dur, loop=0)
    gif('v_idle.gif', index['idle']*3, 165)
    gif('v_walk.gif', index['run']*5, 70)
    gif('v_attack.gif', [0, 0, 0] + index['attack'] + [0, 0, 0, 0], 90)
    gif('v_die.gif', [0, 0] + index['die'] + [index['die'][-1]]*6, 90)
    w, d = index['wine'], index['doze']
    gif('v_special.gif', [w[0], w[1], w[2], w[3], w[4], w[4], w[4], w[5], w[5], w[6], w[7], w[6], w[7], w[2], w[1], w[0],
                          0, 0, d[0], d[1], d[2], d[3], d[4], d[5], d[4], d[5], d[6], d[6], d[7], d[8], d[8]], 160)
    gif('v_misc.gif', index['operate']*2 + index['fly']*3 + index['read'] + [index['read'][-1]]*4, 130)
    strip = Image.new('RGBA', (F*len(allf), F), (40, 38, 46, 255))
    strip.alpha_composite(Image.fromarray(s))
    strip.save('v_strip.png')
