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

FW, FH = 432, 368
AX, BY = 274, 355
COLS = 8

def load(k):
    return np.asarray(Image.open(os.path.join(SRC, 'pose_%s.png' % k)).convert('RGBA')).copy()

STAND = load('stand')
H0, W0 = STAND.shape[:2]
# 자세별 (몸 가운데 x, 발바닥 y)
FEET = {'stand': (247, 326), 'inhale': (270, 324), 'breath': (220, 337)}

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
L_BASE[(m_wing > 0.5) | (m_tail > 0.5)] = 0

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

def stand_frame(p):
    wing = bent_layer(L_WING, p.get('wing', 0), WING_PIV, 150, 1.3, p.get('wing_lift', (0, 0)))
    tail = bent_layer(L_TAIL, p.get('tail', 0), TAIL_PIV, 170, 1.6)
    base = base_warp(p)
    img = np.zeros_like(STAND)
    img = over(img, wing)
    img = over(img, tail)
    img = over(img, base)
    img = glow(img, p.get('glow', 0))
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
    # 변형으로 생긴 외톨이 조각 정리 (작은 섬 지우기)
    a = (f[..., 3] > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
    for i in range(1, n):
        if st[i][4] < 60: f[lab == i] = 0
    return f

FRAMES = []
def S(name, **p):
    dx = p.pop('dx', 0); dy = p.pop('dy', 0); sq = p.pop('squash', 1.0)
    FRAMES.append((name, outline_fix(place(stand_frame(p), 'stand', dx, dy, sq))))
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
# 0-5 대기: 숨 쉬기 (가슴이 부풀고 머리가 살짝 오르내림, 날개 끝·꼬리 끝이 천천히 흔들림)
for i in range(6):
    t = math.sin(i / 6 * 2 * math.pi)
    S('idle%d' % i, chest=1.6 * t, head=(0, -2.2 * t), wing=1.6 * t, tail=2.0 * math.sin(i / 6 * 2 * math.pi + 1.2),
      glow=0.08 + 0.06 * t)
# 6-11 걷기: 앞발·뒷발 번갈아 들고 몸이 쿵 내려앉음
WALK = [dict(front=(6, -12), hind=(0, 0), far=(0, 0), dy=-3, head=(3, -2), tail=3),
        dict(front=(10, -5), hind=(0, 0), far=(0, 0), dy=-1, head=(4, 0), tail=1),
        dict(front=(0, 0), hind=(0, 0), far=(0, 0), dy=2, head=(1, 3), tail=-2, squash=0.985),
        dict(front=(0, 0), hind=(6, -12), far=(5, -10), dy=-3, head=(-1, -2), tail=-3),
        dict(front=(0, 0), hind=(10, -4), far=(8, -3), dy=-1, head=(0, 0), tail=-1),
        dict(front=(0, 0), hind=(0, 0), far=(0, 0), dy=2, head=(1, 3), tail=2, squash=0.985)]
for i, w in enumerate(WALK):
    S('walk%d' % i, wing=-2 + i % 3, **w)
# 12-16 물기: 머리를 뒤로 젖혔다가 앞으로 내리꽂으며 턱을 벌려 묾
S('bite0', head=(-8, -6), head_rot=-6, chest=1, glow=0.1)
S('bite1', head=(-12, -10), head_rot=-10, jaw=10, chest=1.5, glow=0.15)
S('bite2', head=(14, 8), head_rot=8, jaw=22, dy=0)
S('bite3', head=(20, 14), head_rot=12, jaw=4)
S('bite4', head=(8, 6), head_rot=4, jaw=0)
# 17-20 할퀴기: 앞발을 높이 들었다가 옆으로 쓸어내림
S('claw0', front=(-6, -26), head=(-4, -3), wing=3)
S('claw1', front=(4, -40), head=(-6, -5), wing=5, dy=-2)
S('claw2', front=(30, -8), head=(6, 3), wing=-2)
S('claw3', front=(22, 0), head=(3, 2))
# 21-24 날개 치기: 날개를 뒤로 젖혔다가 앞으로 크게 후려침
S('wing0', wing=-14, head=(-3, -2))
S('wing1', wing=-24, head=(-4, -4), dy=-2)
S('wing2', wing=20, head=(3, 2), dy=1)
S('wing3', wing=8, head=(1, 1))
# 25-28 꼬리 휘두르기: 꼬리를 들어 올렸다가 크게 휘두름
S('tail0', tail=14, head=(-2, 0))
S('tail1', tail=26, head=(-3, -2), dy=-1)
S('tail2', tail=-8, head=(2, 2), dy=1)
S('tail3', tail=-3, head=(1, 0))
# 29-30 숨 들이마시기로 넘어가는 동작 (서 있는 자세에서 고개를 들며 목이 달아오름)
S('pre0', head=(-4, -8), head_rot=-8, chest=2.5, glow=0.4)
S('pre1', head=(-6, -12), head_rot=-12, chest=3.5, glow=0.7)
# 31-34 숨 들이마시기 (GPT 둘째 자세, 가슴 불빛이 점점 밝아짐)
P('inhale0', 'inhale', g=0.0)
P('inhale1', 'inhale', g=0.5)
P('inhale2', 'inhale', g=1.0)
P('inhale3', 'inhale', g=0.6, hot=True)
# 35-37 브레스 (GPT 셋째 자세, 입가 불길이 일렁임 — 큰 불길은 게임 안 효과)
P('breath0', 'breath', g=0.4)
P('breath1', 'breath', dx=-2, g=0.9, hot=True)
P('breath2', 'breath', dx=-1, g=0.6)
# 38-40 날아오르기: 날개를 크게 쳐 올리고 다리를 웅크림 (높이는 자바에서 올림)
S('fly0', wing=26, front=(4, -10), far=(4, -10), hind=(4, -10), head=(0, -4), tail=-8)
S('fly1', wing=8, front=(6, -16), far=(6, -16), hind=(6, -16), head=(0, -2), tail=-12)
S('fly2', wing=-18, front=(6, -14), far=(6, -14), hind=(6, -14), head=(0, 0), tail=-6)
# 41-42 비틀거림: 고개가 떨어지고 날개가 처짐
S('stagger0', head=(4, 10), head_rot=10, wing=-8, tail=-4, dy=2)
S('stagger1', head=(2, 14), head_rot=14, wing=-12, tail=-6, dy=3, squash=0.98)
# 43-47 쓰러짐: 무릎이 꺾이며 몸이 내려앉고 고개·날개가 바닥으로
S('die0', head=(-6, -8), head_rot=-10, wing=10, jaw=14, glow=0.3)
S('die1', head=(4, 10), head_rot=12, wing=-8, tail=-4, dy=4, squash=0.97)
S('die2', head=(8, 26), head_rot=22, wing=-16, tail=-6, dy=10, squash=0.93)
S('die3', head=(10, 40), head_rot=30, wing=-22, tail=-8, dy=18, squash=0.88)
S('die4', head=(10, 48), head_rot=34, wing=-26, tail=-9, dy=24, squash=0.85)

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
