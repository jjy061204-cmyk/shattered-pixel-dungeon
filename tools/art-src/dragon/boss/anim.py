# 고룡 보스 동작 시트: GPT 디자인 시트의 세 자세(extract.py)를 바탕으로 프레임을 만듦
#  - 서 있는 자세를 부위(날개·꼬리 = 뒤 겹, 나머지 몸 = 앞 겹)로 나눠 돌리고, 머리·다리·가슴은 부드러운 변형으로 움직임
#  - 숨 들이마시기·브레스는 GPT가 따로 그린 두 자세를 그대로 씀 (몸 크기·발 위치를 맞춰 둠)
#  - 칸 크기 FW x FH (게임 안에서는 1/3배), 발바닥 기준선 BY, 몸 가운데 AX — 자바 RedDragonSprite 와 맞출 것
#  출력: dragon_boss.png (8열), 확인용 contact.png
import os, sys, math
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else HERE
OUT = sys.argv[2] if len(sys.argv) > 2 else HERE

FW, FH = 432, 400
AX, BY = 274, 387
COLS = 8

def load(k):
    return np.asarray(Image.open(os.path.join(SRC, 'pose_%s.png' % k)).convert('RGBA')).copy()

STAND = load('stand')
H0, W0 = STAND.shape[:2]
# 자세별 (몸 가운데 x, 발바닥 y)
FEET = {'stand': (247, 326), 'inhale': (270, 324), 'breath': (220, 337)}
PADT = 48
FEET['standp'] = (FEET['stand'][0] + PADT, FEET['stand'][1] + PADT)

YY, XX = np.mgrid[0:H0, 0:W0].astype(np.float32)

def poly_mask(pts, blur=0):
    m = np.zeros((H0, W0), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    m = m.astype(np.float32) / 255
    if blur: m = cv2.GaussianBlur(m, (0, 0), blur)
    return m

def smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

# ── 부위 ──
WING = [(0, 140), (15, 105), (40, 80), (70, 55), (100, 30), (150, 12), (180, 0), (225, 0), (232, 25),
        (226, 60), (226, 110), (234, 140), (232, 158), (215, 166), (195, 168), (170, 163), (150, 170),
        (118, 176), (110, 200), (90, 202), (70, 172), (42, 192), (22, 252), (0, 262)]
WING_PIV = (222, 150)
TAIL = [(14, 240), (22, 212), (45, 194), (80, 188), (112, 192), (138, 204), (162, 210), (186, 216),
        (192, 240), (176, 262), (142, 270), (112, 286), (80, 294), (40, 292), (16, 272)]
TAIL_PIV = (186, 240)

m_wing = poly_mask(WING)
m_tail = poly_mask(TAIL) * (1 - m_wing)
alpha0 = STAND[..., 3] > 0

def layer(mask):
    out = STAND.copy()
    keep = mask > 0.5
    out[~keep] = 0
    return out

L_WING = layer(m_wing)
L_TAIL = layer(m_tail)
L_BASE = STAND.copy()
# 뿌리 둘레는 앞 겹에도 남겨 둠 (날개·꼬리가 움직여도 몸에 구멍이 나지 않게)
_root_t = np.hypot(XX - 186, YY - 240) < 44
_root_w = np.hypot(XX - 222, YY - 150) < 30
L_BASE[((m_wing > 0.5) & ~_root_w) | ((m_tail > 0.5) & ~_root_t)] = 0

# 부드러운 변형 가중치 (앞 겹)
# 머리·목: 위쪽은 통째로, 목 아래로 갈수록 0
w_head = smooth(214, 128, YY) * smooth(232, 246, XX)
# 턱 아래 (입 벌리기): 윗턱 선 (318,117)-(368,126) 아래, 목 앞쪽
JAW_HINGE = (318, 118)
def jaw_mask():
    m = np.zeros((H0, W0), np.float32)
    # 선 아래 & 주둥이 범위
    line_y = 117 + (XX - 318) * (9 / 50)
    m[(XX >= 314) & (XX <= 372) & (YY >= line_y) & (YY <= 146)] = 1
    return cv2.GaussianBlur(m, (0, 0), 1.0)
w_jaw = jaw_mask()
# 다리 (발끝으로 갈수록 크게)
w_front = poly_mask([(244, 236), (330, 236), (330, 330), (240, 330)], 4) * smooth(236, 300, YY)
w_far = poly_mask([(330, 226), (382, 226), (382, 330), (326, 330)], 4) * smooth(226, 290, YY)
w_hind = poly_mask([(110, 262), (206, 250), (206, 330), (110, 330)], 4) * smooth(252, 300, YY)
# 몸통 오르내림: 발끝(아래)은 땅에 붙어 있고 위로 갈수록 몸과 함께 움직임
w_body = smooth(322, 262, YY)
# 가슴 (숨 쉬기)
w_chest = poly_mask([(288, 140), (368, 150), (372, 250), (300, 262), (270, 210)], 10)
CHEST_C = (330, 200)
# 목·가슴 안쪽 불빛
w_glow = poly_mask([(296, 120), (360, 128), (372, 250), (306, 262), (284, 180)], 8)

def remap(img, mx, my):
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_NEAREST,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def rot_src(ang, piv, X, Y, w=1.0):
    a = ang * w
    c, s = np.cos(a), np.sin(a)
    px, py = piv
    return px + c * (X - px) + s * (Y - py), py - s * (X - px) + c * (Y - py)

def bent_layer(img, ang, piv, R, k=1.4, lift=(0, 0)):
    # ang > 0: 화면에서 시계 방향 (날개는 치켜듦, 꼬리는 들어 올림), ang < 0: 내림
    # 뿌리는 그대로, 끝으로 갈수록 더 돌아감 (휘는 날개·꼬리)
    X = XX - lift[0]; Y = YY - lift[1]
    d = np.hypot(X - piv[0], Y - piv[1])
    w = np.clip(d / R, 0, 1) ** k
    sx, sy = rot_src(math.radians(ang), piv, X, Y, w)
    return remap(img, sx, sy)

def base_warp(p):
    sx = XX.copy(); sy = YY.copy()
    bob = p.get('bob', 0)
    if bob: sy -= w_body * bob
    # 머리: 이동 + 목뿌리 기준 회전
    if p.get('head_rot', 0):
        rx, ry = rot_src(math.radians(p['head_rot']), (282, 205), XX, YY, w_head)
        sx += (rx - XX); sy += (ry - YY)
    hx, hy = p.get('head', (0, 0))
    sx -= w_head * hx; sy -= w_head * hy
    # 다리 들기 (발이 위·앞으로)
    for key, w in (('front', w_front), ('far', w_far), ('hind', w_hind)):
        lx, ly = p.get(key, (0, 0))
        sx -= w * lx; sy -= w * ly
    # 가슴 부풀기
    cs = p.get('chest', 0)
    if cs:
        sx -= w_chest * cs * (XX - CHEST_C[0]) * 0.02
        sy -= w_chest * cs * (YY - CHEST_C[1]) * 0.02
    out = remap(L_BASE, sx, sy)
    # 입 벌리기: 턱 부분만 경첩 기준으로 아래로
    jaw = p.get('jaw', 0)
    if jaw:
        # 머리 변형이 끝난 그림에서 턱 자리를 다시 계산
        jx, jy = JAW_HINGE
        jx += hx; jy += hy
        jm = cv2.remap(w_jaw, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR)
        jsx, jsy = rot_src(math.radians(jaw), (jx, jy), XX, YY)
        moved = remap(out, jsx, jsy)
        jm2 = cv2.remap(jm, jsx.astype(np.float32), jsy.astype(np.float32), cv2.INTER_LINEAR)
        # 입 안: 원래 턱 자리 중 턱이 떠난 곳을 어둡게
        mouth = (jm > 0.5) & (jm2 <= 0.5)
        o = out.copy()
        o[jm > 0.5] = 0
        put = jm2 > 0.5
        o[put] = moved[put]
        o[mouth] = (70, 12, 14, 255)
        # 송곳니 몇 개 (입 안 위쪽 가장자리)
        ys, xs = np.nonzero(mouth)
        if len(xs):
            for fx in range(int(xs.min()) + 4, int(xs.max()) - 2, 9):
                col = ys[xs == fx]
                if len(col):
                    top = col.min()
                    for k in range(3):
                        if 0 <= top + k < H0: o[top + k, fx] = (236, 214, 170, 255)
        out = o
    return out

def glow(img, amt, hot=False):
    if amt <= 0: return img
    o = img.astype(np.float32)
    a = img[..., 3] > 0
    g = w_glow * amt
    col = np.array([255, 150, 50] if not hot else [255, 200, 90], np.float32)
    lum = o[..., :3].mean(2, keepdims=True) / 255
    o[..., :3] = o[..., :3] * (1 - g[..., None] * 0.55) + col * g[..., None] * (0.45 + 0.55 * lum)
    o[~a] = img[~a]
    return np.clip(o, 0, 255).astype(np.uint8)

def tint(img, rgb, amt):
    o = img.astype(np.float32)
    a = img[..., 3] > 0
    o[..., :3] = o[..., :3] * (1 - amt) + np.array(rgb, np.float32) * amt * (o[..., :3].mean(2, keepdims=True) / 160)
    o[~a] = img[~a]
    return np.clip(o, 0, 255).astype(np.uint8)

def over(dst, src):
    a = src[..., 3:4].astype(np.float32) / 255
    d = dst.astype(np.float32)
    d[..., :3] = src[..., :3] * a + d[..., :3] * (1 - a)
    d[..., 3:4] = np.maximum(d[..., 3:4], src[..., 3:4])
    return d.astype(np.uint8)

def wing_layer(img, ang, flap, lift=(0, 0)):
    # 뿌리 기준으로 휘며 돌고(ang), 날개막이 접히거나(flap>0) 펼쳐짐(flap<0) — 끝으로 갈수록 크게
    X = XX - lift[0]; Y = YY - lift[1]
    px, py = WING_PIV
    d = np.hypot(X - px, Y - py)
    s = np.clip(d / 150, 0, 1)
    sx, sy = rot_src(math.radians(ang), WING_PIV, X, Y, s ** 1.3)
    if flap:
        sy = py + (sy - py) * (1 + flap * s)
        sx = px + (sx - px) * (1 + 0.5 * flap * s)
    return remap(img, sx, sy)

def wave_layer(img, ang, amp, phase, lift=(0, 0), k=2.6):
    # 꼬리: 뿌리에서 끝으로 물결이 번져 나가며 흔들림 (끝이 늦게 따라옴)
    X = XX - lift[0]; Y = YY - lift[1]
    px, py = TAIL_PIV
    s = np.clip(np.hypot(X - px, Y - py) / 170, 0, 1)
    a = math.radians(ang) * s ** 1.6 + math.radians(amp) * np.sin(phase - k * s) * s ** 1.2
    sx, sy = rot_src(1.0, TAIL_PIV, X, Y, a)
    return remap(img, sx, sy)

FOOT_PIV = (150, 324)

def tilt_img(img, deg, piv=FOOT_PIV):
    # 뒷발을 축으로 몸 전체를 기울임 (앞을 들어 올리면 deg > 0, 화면에서 시계 반대 방향)
    M = cv2.getRotationMatrix2D(piv, deg, 1.0)
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_NEAREST,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def stand_frame(p):
    bob = p.get('bob', 0)
    wl = p.get('wing_lift', (0, 0))
    wing = wing_layer(L_WING, p.get('wing', 0), p.get('flap', 0), (wl[0], wl[1] - bob))
    tail = wave_layer(L_TAIL, p.get('tail', 0), p.get('wave', 0), p.get('wphase', 0), (0, -bob * 0.8))
    base = base_warp(p)
    img = np.zeros_like(STAND)
    img = over(img, wing)
    img = over(img, tail)
    img = over(img, base)
    img = glow(img, p.get('glow', 0))
    # 기울여도 잘리지 않게 둘레에 여백 (발 위치는 FEET['standp'])
    img = np.pad(img, ((PADT, PADT), (PADT, PADT), (0, 0)))
    if p.get('tilt', 0): img = tilt_img(img, p['tilt'], (FOOT_PIV[0] + PADT, FOOT_PIV[1] + PADT))
    return img

def place(img, pose, dx=0, dy=0, squash=1.0):
    fx, fy = FEET[pose]
    if squash != 1.0:
        h, w = img.shape[:2]
        nh = int(round(h * squash))
        img = cv2.resize(img, (w, nh), interpolation=cv2.INTER_NEAREST)
        fy = int(round(fy * squash))
    f = np.zeros((FH, FW, 4), np.uint8)
    ox = AX - fx + dx; oy = BY - fy + dy
    h, w = img.shape[:2]
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(FW, ox + w), min(FH, oy + h)
    f[y0:y1, x0:x1] = img[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    return f

def outline_fix(f):
    # 몸 안에 생긴 작은 구멍(겹 사이 틈)은 둘레 색으로 메움
    a = (f[..., 3] > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - a, connectivity=4)
    hole = np.zeros(a.shape, np.uint8)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < 400 and x > 0 and y > 0 and x + w < a.shape[1] and y + h < a.shape[0]:
            hole[lab == i] = 1
    if hole.any():
        rgb = cv2.inpaint(np.ascontiguousarray(f[..., :3]), hole, 3, cv2.INPAINT_TELEA)
        f[hole > 0, :3] = rgb[hole > 0]
        f[hole > 0, 3] = 255
    # 변형으로 생긴 외톨이 조각 정리 (작은 섬 지우기)
    a = (f[..., 3] > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
    for i in range(1, n):
        if st[i][4] < 40: f[lab == i] = 0
    return f

FRAMES = []
def S(name, **p):
    dx = p.pop('dx', 0); dy = p.pop('dy', 0); sq = p.pop('squash', 1.0)
    FRAMES.append((name, outline_fix(place(stand_frame(p), 'standp', dx, dy, sq))))
def P(name, pose, dx=0, dy=0, g=0.0, hot=False):
    img = load(pose)
    if g: img = glow_pose(img, g, hot)
    FRAMES.append((name, outline_fix(place(img, pose, dx, dy))))

def glow_pose(img, amt, hot):
    # 다른 자세: 주황빛 칸(가슴)만 더 밝게 → 불빛이 오르내림
    o = img.astype(np.float32)
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    warm = (r > 180) & (g > 90) & (b < 120) & (img[..., 3] > 0)
    add = np.array([40, 34, 10] if not hot else [50, 50, 30], np.float32) * amt
    o[warm, :3] += add
    return np.clip(o, 0, 255).astype(np.uint8)

# ── 프레임 표 (자바 RedDragonSprite 와 차례를 맞출 것) ──
TAU = 2 * math.pi
# 0-7 대기: 가슴이 천천히 부풀고, 날개가 한 박자 늦게 들썩, 꼬리는 뿌리에서 끝으로 느린 물결
for i in range(8):
    t = i / 8 * TAU
    S('idle%d' % i, chest=1.8 * math.sin(t), head=(0.6 * math.sin(t - 0.9), -2.4 * math.sin(t - 0.5)),
      bob=1.2 * math.sin(t), wing=2.8 * math.sin(t - 0.8), flap=0.025 * math.sin(t - 0.4),
      wave=5, wphase=t, tail=1.0, glow=0.08 + 0.06 * math.sin(t))
# 8-15 걷기: 가까운 앞발 ↔ 뒷발·먼 앞발이 엇갈려 딛고, 발을 디딜 때마다 몸이 내려앉음.
#        날개는 걸음에 맞춰 가볍게 들썩이고, 꼬리는 걸음 반대쪽으로 물결치며, 머리는 몸보다 한 박자 늦게
def leg(u, lift=13, stride=7):
    return (-stride * math.cos(u), -lift * max(0.0, math.sin(u)))
for i in range(8):
    t = i / 8 * TAU
    S('walk%d' % i, front=leg(t), hind=leg(t + math.pi), far=leg(t + math.pi, 10, 6),
      bob=2.6 * math.cos(2 * t) - 0.6, head=(2.2 * math.sin(t - 0.7), 2.4 * math.cos(2 * t - 0.9)),
      wing=4.0 * math.sin(t - 0.6), flap=0.04 * math.sin(2 * t - 0.5),
      wave=9, wphase=t + math.pi, tail=1.5 * math.sin(t), chest=0.6 * math.sin(2 * t))
# 16-17 물기 준비 / 18-20 물기: 머리를 뒤로 젖혔다가 앞으로 내리꽂으며 턱을 벌려 묾
S('bite0', head=(-8, -6), head_rot=-6, chest=1, glow=0.1, wing=-3, wave=4, wphase=0.5)
S('bite1', head=(-12, -10), head_rot=-10, jaw=10, chest=1.5, glow=0.15, wing=-5, wave=4, wphase=1.2, bob=1)
S('bite2', head=(14, 8), head_rot=8, jaw=22, wing=3, wave=6, wphase=2.2, bob=-1)
S('bite3', head=(20, 14), head_rot=12, jaw=4, wing=4, wave=6, wphase=3.0, bob=-2)
S('bite4', head=(8, 6), head_rot=4, jaw=0, wing=1, wave=4, wphase=3.8)
# 21-22 할퀴기 준비 / 23-24 할퀴기: 앞발을 높이 들었다가 옆으로 쓸어내림 (몸이 뒤로 젖혀졌다 앞으로 쏠림)
S('claw0', front=(-6, -26), head=(-4, -3), wing=4, bob=2, wave=4, wphase=0.6)
S('claw1', front=(4, -40), head=(-6, -5), wing=7, bob=4, tilt=2, wave=5, wphase=1.4)
S('claw2', front=(30, -8), head=(6, 3), wing=-3, bob=-2, tilt=-1, wave=7, wphase=2.4)
S('claw3', front=(22, 0), head=(3, 2), wing=-1, wave=5, wphase=3.2)
# 25-26 날개 젖힘 / 27-28 날개 치기: 날개를 뒤로 크게 젖혔다가 앞으로 후려침 (막이 펴졌다 접힘)
S('wing0', wing=-14, flap=-0.06, head=(-3, -2), bob=1, wave=4, wphase=0.8)
S('wing1', wing=-24, flap=-0.10, head=(-4, -4), bob=3, wave=5, wphase=1.6)
S('wing2', wing=20, flap=0.12, head=(3, 2), bob=-2, wave=6, wphase=2.6)
S('wing3', wing=8, flap=0.05, head=(1, 1), wave=4, wphase=3.4)
# 29-30 꼬리 듦 / 31-32 꼬리 휘두르기: 꼬리를 감아 올렸다가 끝이 채찍처럼 늦게 따라오며 내려침
S('tail0', tail=14, wave=8, wphase=1.0, head=(-2, 0), wing=2)
S('tail1', tail=26, wave=12, wphase=2.0, head=(-3, -2), bob=1, wing=3)
S('tail2', tail=-8, wave=16, wphase=4.0, head=(2, 2), bob=-1, wing=-2)
S('tail3', tail=-3, wave=8, wphase=5.0, head=(1, 0))
# 33-34 숨 들이마시기로 넘어가는 동작 (고개를 들며 목이 달아오름)
S('pre0', head=(-4, -8), head_rot=-8, chest=2.5, glow=0.4, wing=-4, flap=-0.04, bob=1)
S('pre1', head=(-6, -12), head_rot=-12, chest=3.5, glow=0.7, wing=-8, flap=-0.07, bob=2)
# 35-38 숨 들이마시기 (GPT 둘째 자세, 가슴 불빛이 점점 밝아짐)
P('inhale0', 'inhale', g=0.0)
P('inhale1', 'inhale', g=0.5)
P('inhale2', 'inhale', g=1.0)
P('inhale3', 'inhale', g=0.6, hot=True)
# 39-41 브레스 (GPT 셋째 자세, 입가 불길이 일렁임 — 큰 불길은 게임 안 효과)
P('breath0', 'breath', g=0.4)
P('breath1', 'breath', dx=-2, g=0.9, hot=True)
P('breath2', 'breath', dx=-1, g=0.6)
# 42-44 날갯짓 (날아오르기·내려앉기): 막이 크게 펴졌다 접히며, 다리는 웅크리고 꼬리는 늘어짐
S('fly0', wing=26, flap=-0.10, front=(4, -10), far=(4, -10), hind=(4, -10), head=(0, -4), tail=-8, wave=6, wphase=0)
S('fly1', wing=8, flap=0.0, front=(6, -16), far=(6, -16), hind=(6, -16), head=(0, -2), tail=-12, wave=8, wphase=2)
S('fly2', wing=-18, flap=0.12, front=(6, -14), far=(6, -14), hind=(6, -14), head=(0, 0), tail=-6, wave=6, wphase=4)
# 45-46 비틀거림
S('stagger0', head=(4, 10), head_rot=10, wing=-8, flap=0.06, tail=-4, wave=5, wphase=1, bob=-2)
S('stagger1', head=(2, 14), head_rot=14, wing=-12, flap=0.08, tail=-6, wave=5, wphase=2.5, bob=-4)
# 47-51 쓰러짐
S('die0', head=(-6, -8), head_rot=-10, wing=10, jaw=14, glow=0.3)
S('die1', head=(4, 10), head_rot=12, wing=-8, tail=-4, dy=4, squash=0.97)
S('die2', head=(8, 26), head_rot=22, wing=-16, flap=0.06, tail=-6, dy=10, squash=0.93)
S('die3', head=(10, 40), head_rot=30, wing=-22, flap=0.10, tail=-8, dy=18, squash=0.88)
S('die4', head=(10, 48), head_rot=34, wing=-26, flap=0.12, tail=-9, dy=24, squash=0.85)
# 52-53 앞발 내려찍기 준비: 뒷발로 버티고 몸 앞을 치켜듦 (날개를 펴 균형) / 54 내려찍음
S('rear0', tilt=7, front=(4, -12), far=(3, -10), head=(-3, -6), head_rot=-6, wing=-10, flap=-0.06, tail=-4, wave=6, wphase=1)
S('rear1', tilt=13, front=(8, -22), far=(6, -18), head=(-5, -10), head_rot=-10, wing=-18, flap=-0.10, tail=-7, wave=8, wphase=2, glow=0.15)
S('slam', tilt=-2, front=(10, 2), far=(8, 2), head=(10, 10), head_rot=10, jaw=8, wing=16, flap=0.10, tail=4, wave=10, wphase=4, bob=-4, squash=0.97)
# 55 불꽃 혀: 고개를 내밀고 입을 벌려 불을 뿜음 (목이 달아오름)
S('spit', head=(10, 2), head_rot=4, jaw=18, glow=0.6, wing=-4, bob=-1, wave=5, wphase=2)

def main():
    n = len(FRAMES)
    rows = (n + COLS - 1) // COLS
    sheet = np.zeros((rows * FH, COLS * FW, 4), np.uint8)
    for i, (name, f) in enumerate(FRAMES):
        r, c = divmod(i, COLS)
        sheet[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = f
    Image.fromarray(sheet, 'RGBA').save(os.path.join(OUT, 'dragon_boss.png'))
    # 확인용: 게임 안 크기(1/3)를 3배로 키운 모양 + 이름
    small = []
    for name, f in FRAMES:
        bg = np.zeros((FH, FW, 4), np.uint8); bg[...] = (196, 188, 172, 255)
        small.append(over(bg, f))
    cs = np.zeros((rows * FH, COLS * FW, 4), np.uint8)
    for i, f in enumerate(small):
        r, c = divmod(i, COLS)
        cs[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = f
    im = Image.fromarray(cs, 'RGBA').resize((cs.shape[1] // 3, cs.shape[0] // 3), Image.LANCZOS)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for i, (name, _) in enumerate(FRAMES):
        r, c = divmod(i, COLS)
        d.text((c * FW // 3 + 2, r * FH // 3 + 2), '%d %s' % (i, name), fill=(0, 0, 0))
    im.save(os.path.join(OUT, 'contact.png'))
    print(n, 'frames', sheet.shape)

if __name__ == '__main__':
    main()
