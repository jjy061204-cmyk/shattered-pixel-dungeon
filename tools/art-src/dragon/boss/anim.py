# 고룡 보스 동작 시트 (다시 찍은 도트 판)
#  바탕 그림: rd_stand / rd_inhale / rd_breath — GPT 디자인 시트를 부위별로 녹픽던식으로 다시 찍은 세 자세
#   (한 칸 = GPT 도트 한 칸, 예전 extract.py 판의 절반 크기. 게임 안에서는 2/3배로 그림)
#  서 있는 자세를 겹 여섯 장으로 나눔 (뒤에서부터): 날개 · 먼 앞다리 · 꼬리 · 몸(머리·목 포함) · 뒷다리 · 앞다리
#   - 앞 겹에 가려진 곳은 뒤 겹을 이어 칠해 둠 (다리가 움직여도 꼬리·몸에 틈이 나지 않게)
#   - 다리: 엉덩이·어깨는 몸을 따라가고 발끝으로 갈수록 크게 움직임 (칸 단위로 반올림, 늘이지 않음)
#   - 꼬리: 세로줄마다 통째로 오르내리는 물결 (가시가 끊기지 않음)
#   - 날개·몸 기울이기: 8배로 키워(EPX) 돌린 뒤 다시 줄임 (RotSprite 방식, 계단이 덜 튐)
#  칸 크기 FW x FH, 발바닥 줄 BY, 몸 가운데 AX — 자바 RedDragonSprite 와 맞출 것
#  출력: dragon_boss.png (8열), 확인용 contact.png
import os, sys, math
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE

FW, FH = 232, 208
AX, BY = 145, 193
COLS = 8

def load(k):
    return np.ascontiguousarray(np.asarray(Image.open(os.path.join(HERE, 'rd_%s.png' % k)).convert('RGBA')))

PAD = 24          # 머리를 내밀거나 몸을 기울여도 잘리지 않게 둘레 여백을 두고 작업
STAND = np.pad(load('stand'), ((PAD, PAD), (PAD, PAD), (0, 0)))
H0, W0 = STAND.shape[:2]
# 자세별 (몸 가운데 x, 발바닥 줄 y) — rd_* 그림 좌표
FEET = {'stand': (124, 164), 'inhale': (136, 163), 'breath': (111, 169)}
FEET['standp'] = (FEET['stand'][0] + PAD, FEET['stand'][1] + PAD)

YY, XX = np.mgrid[0:H0, 0:W0].astype(np.float32)
OPAQ = STAND[..., 3] > 0

def poly(pts):
    # 좌표는 rd_stand 기준 (여백만큼 밀어서 칠함)
    m = np.zeros((H0, W0), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32) + PAD], 1)
    return m > 0

def soft(pts, blur):
    m = poly(pts).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m

def smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

# ── 부위 (rd_stand 좌표) ──
WING = [(-3, 71), (8, 53), (21, 41), (36, 28), (51, 16), (76, 7), (91, -3), (118, -3), (128, 8), (126, 18), (117, 21), (114, 31),
        (114, 56), (118, 71), (117, 80), (108, 84), (98, 85), (86, 82), (76, 86), (60, 89), (56, 100),
        (46, 100), (36, 87), (22, 97), (12, 101), (9, 112), (8, 130), (-3, 136)]
TAIL = [(9, 101), (12, 96), (47, 96), (50, 101), (56, 101), (60, 95), (70, 91), (80, 91), (79, 105), (79, 126), (72, 129), (68, 136),
        (64, 141), (56, 143), (8, 148)]
HIND = [(79, 93), (86, 90), (98, 89), (105, 93), (109, 100), (110, 113), (108, 127), (103, 133), (95, 136),
        (93, 142), (97, 147), (99, 160), (93, 166), (55, 166), (54, 150), (61, 143), (68, 140), (69, 131),
        (75, 128), (79, 124), (79, 105)]
FRONT = [(112, 100), (148, 97), (153, 112), (152, 124), (150, 135), (152, 146), (162, 151), (164, 166),
         (121, 166), (117, 158), (109, 140), (107, 131), (110, 125)]
FAR = [(152, 124), (160, 119), (176, 118), (186, 126), (190, 140), (192, 162), (156, 162), (155, 148), (152, 135)]

M = {}
M['wing'] = poly(WING) & OPAQ
M['tail'] = poly(TAIL) & OPAQ & ~M['wing']
M['hind'] = poly(HIND) & OPAQ & ~M['wing'] & ~M['tail']
M['front'] = poly(FRONT) & OPAQ & ~M['hind']
M['far'] = poly(FAR) & OPAQ & ~M['front']
M['body'] = OPAQ & ~(M['wing'] | M['tail'] | M['hind'] | M['front'] | M['far'])

def cut(m):
    o = STAND.copy()
    o[~m] = 0
    return o

def key(img):
    return np.ascontiguousarray(img).view(np.uint32)[..., 0]

def grow(img, allowed, iters):
    # 가려진 곳을 둘레 색으로 이어 칠함: 이웃 8칸에서 가장 많은 색 (검은 외곽선 색은 되도록 피함)
    img = img.copy()
    k = key(img)
    lum = img[..., :3].astype(np.int32).sum(2)
    for _ in range(iters):
        a = img[..., 3] > 0
        fr = allowed & ~a & (cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        ys, xs = np.nonzero(fr)
        if not len(ys): break
        new = []
        for y, x in zip(ys, xs):
            cnt = {}
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (dy or dx) and 0 <= yy < H0 and 0 <= xx < W0 and a[yy, xx]:
                        c = int(k[yy, xx]); w = 1 if lum[yy, xx] > 105 else 0.3
                        cnt[c] = cnt.get(c, 0) + w
            if cnt: new.append((y, x, max(cnt, key=cnt.get)))
        for y, x, c in new:
            k[y, x] = c
        img = k.view(np.uint8).reshape(H0, W0, 4)
        lum = img[..., :3].astype(np.int32).sum(2)
    return img.copy()

L = {n: cut(M[n]) for n in M}
# 앞 겹에 가려진 곳 이어 칠하기
#  몸: 넓적다리·어깨 자리 (배 선 위쪽)
L['body'] = grow(L['body'], (M['hind'] & (YY - PAD < 127)) | (M['front'] & (YY - PAD < 127)), 30)
#  꼬리: 정강이 뒤로 이어지는 꼬리 아랫배
L['tail'] = grow(L['tail'], M['hind'] & (YY - PAD > 96) & (YY - PAD < 141) & (XX - PAD < 92), 14)
#  날개: 어깨 뒤로 들어간 뿌리
L['wing'] = grow(L['wing'], (np.hypot(XX - PAD - 112, YY - PAD - 78) < 13) & ~L['wing'][..., 3].astype(bool), 8)
#  먼 앞다리: 가슴 밑으로 조금 더
L['far'] = grow(L['far'], poly([(154, 110), (180, 110), (184, 126), (152, 126)]) & M['body'], 6)

# ── 움직임 가중치 ──
P_ = lambda x, y: (x + PAD, y + PAD)
WING_PIV = P_(112, 77)
TAIL_RX, TAIL_LEN = 90 + PAD, 82
FOOT_PIV = P_(76, 163)
JAW_HINGE = P_(160, 60)
CHEST_C = P_(166, 101)
NECK_PIV = P_(141, 103)
Yr = YY - PAD          # rd_stand 기준 y
w_body = smooth(162, 132, Yr)                      # 발끝은 땅에, 위로 갈수록 몸과 함께
# 머리·목: 몸 겹에서 x 115 오른쪽만 (날개는 따로 움직이므로 경계에 남는 칸이 없게), 목 아래로 갈수록 0
w_head = cv2.GaussianBlur(poly([(114, -PAD), (192 + PAD, -PAD), (192 + PAD, 120), (114, 120)]).astype(np.float32), (0, 0), 1.5) \
    * smooth(104, 66, Yr)
w_leg = {'hind': smooth(98, 146, Yr), 'front': smooth(108, 150, Yr), 'far': smooth(122, 152, Yr)}
w_chest = soft([(145, 71), (185, 76), (187, 126), (151, 132), (136, 106)], 5)
w_glow = soft([(149, 61), (181, 65), (187, 126), (154, 132), (143, 91)], 4)

def jaw_mask():
    m = np.zeros((H0, W0), np.float32)
    X = XX - PAD; Y = YY - PAD
    line_y = 59.5 + (X - 160) * (9 / 50)
    m[(X >= 158) & (X <= 187) & (Y >= line_y) & (Y <= 74)] = 1
    return m

w_jaw = jaw_mask()

def gather(img, sx, sy):
    # 칸 단위 (반올림) 옮기기
    ix = np.rint(sx).astype(np.int32); iy = np.rint(sy).astype(np.int32)
    ok = (ix >= 0) & (ix < img.shape[1]) & (iy >= 0) & (iy < img.shape[0])
    out = np.zeros(ix.shape + (4,), np.uint8)
    out[ok] = img[iy[ok], ix[ok]]
    return out

# RotSprite: EPX 로 8배 키워 두고, 돌린 자리에서 칸을 집어 옴
def scale2x(img):
    k = key(img)
    H, W = k.shape
    P = np.pad(k, 1, mode='edge')
    B = P[0:H, 1:W + 1]; D = P[1:H + 1, 0:W]; F = P[1:H + 1, 2:W + 2]; Hh = P[2:H + 2, 1:W + 1]; E = k
    out = np.empty((2 * H, 2 * W), np.uint32)
    out[0::2, 0::2] = np.where((D == B) & (B != F) & (D != Hh), D, E)
    out[0::2, 1::2] = np.where((B == F) & (B != D) & (F != Hh), F, E)
    out[1::2, 0::2] = np.where((D == Hh) & (D != B) & (Hh != F), D, E)
    out[1::2, 1::2] = np.where((Hh == F) & (D != Hh) & (B != F), F, E)
    return out.view(np.uint8).reshape(2 * H, 2 * W, 4)

_UP = {}
def up8(name, img):
    if name not in _UP:
        u = img
        for _ in range(3): u = scale2x(u)
        _UP[name] = u
    return _UP[name]

def rs_sample(up, sx, sy):
    mx = ((sx + 0.5) * 8 - 0.5).astype(np.float32); my = ((sy + 0.5) * 8 - 0.5).astype(np.float32)
    return cv2.remap(up, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def rot_src(ang, piv, X, Y, w=1.0):
    a = ang * w
    c, s = np.cos(a), np.sin(a)
    px, py = piv
    return px + c * (X - px) + s * (Y - py), py - s * (X - px) + c * (Y - py)

def over(dst, src):
    a = src[..., 3] > 0
    dst = dst.copy()
    dst[a] = src[a]
    return dst

# ── 겹마다 움직이기 ──
def wing_layer(p, bob):
    # 뿌리 기준으로 휘며 돌고(wing, 시계 방향 +), 막이 접히거나(flap>0) 펼쳐짐(flap<0)
    lx, ly = p.get('wing_lift', (0, 0))
    X = XX - lx; Y = YY - ly + np.rint(bob)
    px, py = WING_PIV
    s = np.clip(np.hypot(X - px, Y - py) / 75, 0, 1)
    sx, sy = rot_src(math.radians(p.get('wing', 0)), WING_PIV, X, Y, s ** 1.3)
    flap = p.get('flap', 0)
    if flap:
        sy = py + (sy - py) * (1 + flap * s)
        sx = px + (sx - px) * (1 + 0.5 * flap * s)
    return rs_sample(up8('wing', L['wing']), sx, sy)

def tail_layer(p, bob):
    # 세로줄마다 통째로 오르내림: 뿌리는 몸을 따라가고, 끝으로 갈수록 물결이 늦게 번짐
    d = np.clip(TAIL_RX - XX, 0, None)
    s = np.clip(d / TAIL_LEN, 0, 1)
    a = math.radians(p.get('tail', 0)) * s ** 1.6 + math.radians(p.get('wave', 0)) * np.sin(p.get('wphase', 0) - 2.6 * s) * s ** 1.2
    dy = -d * np.sin(a) - bob * np.maximum(w_body, 0.6)
    return gather(L['tail'], XX, YY - dy)

def leg_layer(name, p, bob):
    lx, ly = p.get(name, (0, 0))
    w = w_leg[name]
    return gather(L[name], XX - w * lx, YY - w * ly + bob * w_body)

# 잠든 눈: 눈 두 칸을 눈꺼풀 빛으로
EYE = [(166, 52), (167, 52)]
L_BODY_SHUT = L['body'].copy()
for (ex, ey) in EYE:
    L_BODY_SHUT[ey + PAD, ex + PAD] = (88, 22, 30, 255)

def body_layer(p, bob):
    src = L_BODY_SHUT if p.get('eye') == 'shut' else L['body']
    sx = XX.copy(); sy = YY + bob * w_body
    if p.get('head_rot', 0):
        rx, ry = rot_src(math.radians(p['head_rot']), NECK_PIV, XX, YY, w_head)
        sx += (rx - XX); sy += (ry - YY)
    hx, hy = p.get('head', (0, 0))
    sx -= w_head * hx; sy -= w_head * hy
    cs = p.get('chest', 0)
    if cs:
        sx -= w_chest * cs * (XX - CHEST_C[0]) * 0.02
        sy -= w_chest * cs * (YY - CHEST_C[1]) * 0.02
    out = gather(src, sx, sy)
    if p.get('head_rot', 0):
        rs = rs_sample(up8('body' + str(p.get('eye')), src), sx, sy)
        hm = w_head > 0.02
        out[hm] = rs[hm]
    jaw = p.get('jaw', 0)
    if jaw:
        jm = (gather(np.dstack([w_jaw * 255] * 4).astype(np.uint8), sx, sy)[..., 0] > 127) & (out[..., 3] > 0)
        # 머리를 옮기고 돌린 뒤의 턱 경첩 자리 (원래 경첩을 집어 오는 칸)
        k = np.argmin((sx - JAW_HINGE[0]) ** 2 + (sy - JAW_HINGE[1]) ** 2)
        hinge = (float(XX.flat[k]), float(YY.flat[k]))
        jsx, jsy = rot_src(math.radians(jaw + p.get('head_rot', 0) * 0), hinge, XX, YY)
        moved = gather(out, jsx, jsy)
        jm2 = gather(np.dstack([jm * 255] * 4).astype(np.uint8), jsx, jsy)[..., 0] > 127
        mouth = jm & ~jm2
        o = out.copy()
        o[jm] = 0
        o[jm2] = moved[jm2]
        mc = p.get('mouth', (70, 12, 14))
        o[mouth] = tuple(mc) + (255,)
        if p.get('mouth'):
            # 목구멍 불빛: 입 안 가운데 줄은 한 단 더 밝게
            ys_, xs_ = np.nonzero(mouth)
            if len(xs_):
                mid = {}
                for yy_, xx_ in zip(ys_, xs_): mid.setdefault(xx_, []).append(yy_)
                for xx_, col in mid.items():
                    if len(col) >= 3: o[sorted(col)[len(col) // 2], xx_] = (255, 196, 90, 255)
        ys, xs = np.nonzero(mouth)
        if len(xs):
            for fx in range(int(xs.min()) + 2, int(xs.max()) - 1, 4):
                col = ys[xs == fx]
                if len(col): o[col.min(), fx] = (236, 214, 170, 255)
        out = o
    return out

# 불빛은 그림에 있는 색(+ 금빛 단계) 안에서만 밝아짐 → 도트 느낌 유지
GOLD = [(90, 36, 20), (142, 64, 26), (192, 98, 36), (226, 132, 48), (244, 166, 68), (252, 200, 104), (255, 228, 156)]
def _palette():
    cs = [load(k).reshape(-1, 4) for k in ('stand', 'inhale', 'breath')]
    c = np.concatenate(cs); c = c[c[:, 3] > 0][:, :3]
    return np.unique(np.concatenate([c, np.array(GOLD, np.uint8)]), axis=0).astype(np.float32)
PALETTE = _palette()

def snap(rgb):
    # 밝기 차이를 더 무겁게 보고 가장 가까운 색
    wts = np.array([1.3, 1.6, 0.8], np.float32)
    d = (((rgb[:, None, :] - PALETTE[None]) * wts) ** 2).sum(2)
    return PALETTE[d.argmin(1)].astype(np.uint8)

def glow(img, amt, hot=False, mask=None):
    if amt <= 0: return img
    # 금빛 비늘(가슴판)은 한두 단계 밝게, 둘레 붉은 비늘은 살짝 주황으로 — 4단계로 끊어서
    o = img.astype(np.float32)
    a = img[..., 3] > 0
    g = np.round((w_glow if mask is None else mask) * amt * 4) / 4
    sel = a & (g > 0)
    if not sel.any(): return img
    c = o[sel, :3]; gg = g[sel][:, None]
    warm = ((c[:, 0] > 170) & (c[:, 1] > 85) & (c[:, 2] < 130))[:, None]
    add = np.array([60, 55, 20] if not hot else [70, 70, 40], np.float32)
    tint = np.array([255, 120, 40], np.float32)
    c = np.where(warm, c + add * gg, c * (1 - 0.3 * gg) + tint * 0.3 * gg * (c.mean(1, keepdims=True) / 150))
    out = img.copy()
    out[sel, :3] = snap(np.clip(c, 0, 255))
    return out

def tilt_img(img, deg, piv):
    # 뒷발을 축으로 몸 전체를 기울임 (앞을 들어 올리면 deg > 0) — RotSprite
    H, W = img.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    sx, sy = rot_src(-math.radians(deg), piv, X, Y)
    up = img
    for _ in range(3): up = scale2x(up)
    return rs_sample(up, sx, sy)

def stand_frame(p):
    bob = p.get('bob', 0)
    img = np.zeros_like(STAND)
    img = over(img, wing_layer(p, bob))
    img = over(img, leg_layer('far', p, bob))
    img = over(img, tail_layer(p, bob))
    img = over(img, body_layer(p, bob))
    img = over(img, leg_layer('hind', p, bob))
    img = over(img, leg_layer('front', p, bob))
    img = glow(img, p.get('glow', 0))
    if p.get('tilt', 0): img = tilt_img(img, p['tilt'], FOOT_PIV)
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

def tidy(f):
    # 변형으로 생긴 1~2칸짜리 외톨이 조각만 지움
    a = (f[..., 3] > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
    for i in range(1, n):
        if st[i][4] <= 2: f[lab == i] = 0
    return f

FRAMES = []
def S(name, **p):
    dx = p.pop('dx', 0); dy = p.pop('dy', 0); sq = p.pop('squash', 1.0)
    FRAMES.append((name, tidy(place(stand_frame(p), 'standp', dx, dy, sq))))
def P(name, pose, dx=0, dy=0, g=0.0, hot=False):
    img = load(pose)
    if g: img = glow_pose(img, g, hot)
    FRAMES.append((name, place(img, pose, dx, dy)))

def glow_pose(img, amt, hot):
    # 다른 자세: 주황빛 칸(가슴)만 더 밝게 → 불빛이 오르내림 (그림에 있는 색 안에서)
    o = img.astype(np.float32)
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    warm = (r > 180) & (g > 90) & (b < 120) & (img[..., 3] > 0)
    add = np.array([40, 34, 10] if not hot else [50, 50, 30], np.float32) * amt
    out = img.copy()
    if warm.any(): out[warm, :3] = snap(np.clip(o[warm, :3] + add, 0, 255))
    return out

# ── 프레임 표 (자바 RedDragonSprite 와 차례를 맞출 것). 길이 단위는 이 그림의 칸 ──
TAU = 2 * math.pi
# 0-7 대기: 숨을 크게 쉬며 가슴이 부풀고 몸이 오르내림, 날개가 한 박자 늦게 들썩, 꼬리는 뿌리에서 끝으로 느린 물결,
#        고개는 숨에 맞춰 살짝 들렸다 내려옴 (게임 안 2/3배에서도 보이게 2칸 안팎으로)
for i in range(8):
    t = i / 8 * TAU
    S('idle%d' % i, chest=3.0 * math.sin(t), head=(0.8 * math.sin(t - 0.9), -2.2 * math.sin(t - 0.5)),
      head_rot=-2.0 * math.sin(t - 0.6), bob=1.6 * math.sin(t), wing=5.0 * math.sin(t - 0.8), flap=0.04 * math.sin(t - 0.4),
      wave=8, wphase=t, tail=2.0 * math.sin(t - 1.2), glow=0.08 + 0.08 * math.sin(t))
# 8-15 걷기: 가까운 앞발·먼 뒷발 ↔ 뒷발·먼 앞발이 엇갈려 딛고, 디딜 때마다 몸이 내려앉음.
#        날개는 걸음에 맞춰 가볍게 들썩이고, 꼬리는 걸음 반대쪽으로 물결치며, 머리는 몸보다 한 박자 늦게
def leg(u, lift=6, stride=4):
    return (-stride * math.cos(u), -lift * max(0.0, math.sin(u)))
for i in range(8):
    t = i / 8 * TAU
    S('walk%d' % i, front=leg(t), hind=leg(t + math.pi), far=leg(t + math.pi, 5, 3),
      bob=1.4 * math.cos(2 * t) - 0.3, head=(1.1 * math.sin(t - 0.7), 1.2 * math.cos(2 * t - 0.9)),
      wing=4.0 * math.sin(t - 0.6), flap=0.04 * math.sin(2 * t - 0.5),
      wave=9, wphase=t + math.pi, tail=1.5 * math.sin(t), chest=0.6 * math.sin(2 * t))
# 16-17 물기 준비 / 18-20 물기: 머리를 뒤로 젖혔다가 앞으로 내리꽂으며 턱을 벌려 묾
S('bite0', head=(-4, -3), head_rot=-6, chest=1, glow=0.1, wing=-3, wave=4, wphase=0.5)
S('bite1', head=(-6, -5), head_rot=-10, jaw=10, chest=1.5, glow=0.15, wing=-5, wave=4, wphase=1.2, bob=1)
S('bite2', head=(7, 4), head_rot=8, jaw=22, wing=3, wave=6, wphase=2.2, bob=-1)
S('bite3', head=(10, 7), head_rot=12, jaw=4, wing=4, wave=6, wphase=3.0, bob=-1)
S('bite4', head=(4, 3), head_rot=4, jaw=0, wing=1, wave=4, wphase=3.8)
# 21-22 할퀴기 준비 / 23-24 할퀴기: 앞발을 높이 들었다가 옆으로 쓸어내림 (몸이 뒤로 젖혀졌다 앞으로 쏠림)
S('claw0', front=(-3, -13), head=(-2, -1), wing=4, bob=1, wave=4, wphase=0.6)
S('claw1', front=(2, -20), head=(-3, -2), wing=7, bob=2, tilt=2, wave=5, wphase=1.4)
S('claw2', front=(15, -4), head=(3, 1), wing=-3, bob=-1, tilt=-1, wave=7, wphase=2.4)
S('claw3', front=(11, 0), head=(1, 1), wing=-1, wave=5, wphase=3.2)
# 25-26 날개 젖힘 / 27-28 날개 치기: 날개를 뒤로 크게 젖혔다가 앞으로 후려침 (막이 펴졌다 접힘)
S('wing0', wing=-14, flap=-0.06, head=(-1, -1), bob=1, wave=4, wphase=0.8)
S('wing1', wing=-24, flap=-0.10, head=(-2, -2), bob=1, wave=5, wphase=1.6)
S('wing2', wing=20, flap=0.12, head=(1, 1), bob=-1, wave=6, wphase=2.6)
S('wing3', wing=8, flap=0.05, head=(1, 0), wave=4, wphase=3.4)
# 29-30 꼬리 듦 / 31-32 꼬리 휘두르기: 꼬리를 감아 올렸다가 끝이 채찍처럼 늦게 따라오며 내려침
S('tail0', tail=14, wave=8, wphase=1.0, head=(-1, 0), wing=2)
S('tail1', tail=26, wave=12, wphase=2.0, head=(-2, -1), bob=1, wing=3)
S('tail2', tail=-8, wave=16, wphase=4.0, head=(1, 1), bob=-1, wing=-2)
S('tail3', tail=-3, wave=8, wphase=5.0, head=(1, 0))
# 33-34 숨 들이마시기로 넘어가는 동작 (고개를 들며 목이 달아오름)
S('pre0', head=(-2, -4), head_rot=-8, chest=2.5, glow=0.4, wing=-4, flap=-0.04, bob=1)
S('pre1', head=(-3, -6), head_rot=-12, chest=3.5, glow=0.7, wing=-8, flap=-0.07, bob=1)
# 35-38 숨 들이마시기 (다시 찍은 둘째 자세, 가슴 불빛이 점점 밝아짐)
P('inhale0', 'inhale', g=0.0)
P('inhale1', 'inhale', g=0.5)
P('inhale2', 'inhale', g=1.0)
P('inhale3', 'inhale', g=0.6, hot=True)
# 39-41 브레스 (다시 찍은 셋째 자세, 입가 불길이 일렁임 — 큰 불길은 게임 안 효과)
P('breath0', 'breath', g=0.4)
P('breath1', 'breath', dx=-1, g=0.9, hot=True)
P('breath2', 'breath', dx=-1, g=0.6)
# 42-44 날갯짓 (날아오르기·내려앉기): 막이 크게 펴졌다 접히며, 다리는 웅크리고 꼬리는 늘어짐
S('fly0', wing=26, flap=-0.10, front=(2, -5), far=(2, -5), hind=(2, -5), head=(0, -2), tail=-8, wave=6, wphase=0)
S('fly1', wing=8, flap=0.0, front=(3, -8), far=(3, -8), hind=(3, -8), head=(0, -1), tail=-12, wave=8, wphase=2)
S('fly2', wing=-18, flap=0.12, front=(3, -7), far=(3, -7), hind=(3, -7), head=(0, 0), tail=-6, wave=6, wphase=4)
# 45-46 비틀거림
S('stagger0', head=(2, 5), head_rot=10, wing=-8, flap=0.06, tail=-4, wave=5, wphase=1, bob=-1)
S('stagger1', head=(1, 7), head_rot=14, wing=-12, flap=0.08, tail=-6, wave=5, wphase=2.5, bob=-2)
# 47-51 쓰러짐
S('die0', head=(-3, -4), head_rot=-10, wing=10, jaw=14, glow=0.3)
S('die1', head=(2, 5), head_rot=12, wing=-8, tail=-4, dy=2, squash=0.97)
S('die2', head=(4, 13), head_rot=22, wing=-16, flap=0.06, tail=-6, dy=5, squash=0.93)
S('die3', head=(5, 20), head_rot=30, wing=-22, flap=0.10, tail=-8, dy=9, squash=0.88)
S('die4', head=(5, 24), head_rot=34, wing=-26, flap=0.12, tail=-9, dy=12, squash=0.85)
# 52-53 앞발 내려찍기 준비: 뒷발로 버티고 몸 앞을 치켜듦 (날개를 위로 펴 균형) / 54 내려찍음
S('rear0', tilt=7, front=(2, -6), far=(1, -5), head=(-1, -3), head_rot=-6, wing=4, flap=-0.06, tail=3, wave=6, wphase=1)
S('rear1', tilt=13, front=(4, -11), far=(3, -9), head=(-2, -5), head_rot=-10, wing=12, flap=-0.06, wing_lift=(6, -2), tail=8, wave=8, wphase=2, glow=0.15)
S('slam', tilt=-2, front=(5, 1), far=(4, 1), head=(5, 5), head_rot=10, jaw=8, wing=16, flap=0.10, tail=4, wave=10, wphase=4, bob=-2, squash=0.97)
# 55 불꽃 혀: 고개를 내밀고 입을 벌려 불을 뿜음 (목이 달아오름)
S('spit', mouth=(232, 120, 48), head=(5, 1), head_rot=4, jaw=18, glow=0.6, wing=-4, bob=-1, wave=5, wphase=2)

# ── 12-15 덧붙인 프레임 (56~) ──
# 56-67 무거운 걸음 (한 칸에 12장): 발을 높이 들어 내딛고, 디딜 때마다 몸이 쿵 내려앉아 눌렸다가(가슴·머리가 한 박자 늦게 출렁)
#        다음 발을 들며 다시 솟음. 가까운 앞발·먼 뒷발 ↔ 뒷발·먼 앞발. 디디는 장은 0(앞발)·6(뒷발) — 자바에서 흔들림·먼지·소리
def hleg(u, lift=10, stride=6):
    # 들 때는 천천히 높이, 내릴 때는 빠르게 쿵
    s_ = math.sin(u)
    return (-stride * math.cos(u), -lift * (max(0.0, s_) ** 0.7))
for i in range(12):
    t = i / 12 * TAU
    impact = math.cos(2 * t)                      # 1 = 디딤
    S('hwalk%d' % i, front=hleg(t), hind=hleg(t + math.pi), far=hleg(t + math.pi, 8, 5),
      bob=2.2 * (1 - impact) / 2 * 1.6 - 1.6 * max(0.0, impact) ** 3,
      head=(1.6 * math.sin(t - 0.6), 2.6 * math.cos(2 * t - 0.8)), head_rot=2.0 * math.cos(2 * t - 0.9),
      wing=5.0 * math.cos(2 * t - 0.5), flap=0.05 * math.cos(2 * t - 0.4),
      wave=12, wphase=t + math.pi, tail=3.0 * math.sin(t), chest=1.2 * impact,
      squash=1.0 - 0.02 * max(0.0, impact) ** 4)
# 68-71 잠: 고개를 앞발 곁에 떨구고 날개를 접은 채 웅크려 잠듦, 느린 숨 (눈 감음)
for i in range(4):
    t = i / 4 * TAU
    S('sleep%d' % i, eye='shut', head=(4, 17 + 0.8 * math.sin(t)), head_rot=22, chest=1.6 * math.sin(t),
      bob=-3 + 0.8 * math.sin(t), wing=-6 + 1.5 * math.sin(t - 0.5), flap=0.14, tail=-5, wave=3, wphase=t,
      front=(0, -1), squash=0.97)
# 72-75 깨어남: 눈을 뜨고 고개를 들며 몸을 일으켜 날개를 폄
S('wake0', head=(4, 15), head_rot=20, bob=-3, wing=-5, flap=0.13, tail=-5, wave=3, wphase=1, squash=0.97, glow=0.1)
S('wake1', head=(2, 8), head_rot=10, bob=-1, wing=-2, flap=0.08, tail=-3, wave=5, wphase=2, chest=1, glow=0.2)
S('wake2', head=(0, 1), head_rot=2, bob=1, wing=3, flap=0.02, tail=0, wave=6, wphase=3, chest=2, glow=0.25)
S('wake3', head=(-1, -2), head_rot=-3, bob=1, wing=6, flap=-0.04, tail=2, wave=6, wphase=4, chest=2.5, glow=0.3)
# 76-81 포효(등장): 고개를 치켜들고 날개를 활짝 펴며 턱을 크게 벌림 → 78·79를 번갈아 떨며 버팀 → 가라앉음
S('roar0', mouth=(214, 84, 36), head=(-3, -7), head_rot=-12, chest=3.0, glow=0.35, wing=-2, flap=-0.10, wing_lift=(0, -2), bob=1, tail=4, wave=6, wphase=1, jaw=6)
S('roar1', mouth=(214, 84, 36), head=(-4, -9), head_rot=-16, chest=3.6, glow=0.5, wing=-4, flap=-0.14, wing_lift=(0, -3), bob=2, tail=6, wave=8, wphase=2, jaw=16)
S('roar2', mouth=(214, 84, 36), head=(-4, -10), head_rot=-18, chest=4.0, glow=0.7, wing=-5, flap=-0.17, wing_lift=(0, -4), bob=2, tail=7, wave=10, wphase=3, jaw=26)
S('roar3', mouth=(214, 84, 36), head=(-3, -10), head_rot=-17, chest=4.0, glow=0.8, wing=-4, flap=-0.16, wing_lift=(0, -4), bob=2, tail=7, wave=10, wphase=3.6, jaw=24, dx=1)
S('roar4', mouth=(214, 84, 36), head=(-2, -6), head_rot=-10, chest=2.5, glow=0.4, wing=-2, flap=-0.09, wing_lift=(0, -2), bob=1, tail=4, wave=8, wphase=4.5, jaw=10)
S('roar5', head=(-1, -2), head_rot=-3, chest=1.0, glow=0.15, wing=0, flap=-0.02, bob=0, tail=1, wave=6, wphase=5.5, jaw=2)
# 82-89 특별 대기 1 — 둘러보고 콧김: 고개를 들어 둘러보다가 앞으로 숙이며 콧김을 내뿜음 (자바에서 연기)
for name, kw in (('look0', dict(head=(-1, -2), head_rot=-4)), ('look1', dict(head=(-2, -4), head_rot=-8, chest=1)),
                 ('look2', dict(head=(-2, -5), head_rot=-9, chest=1.5)), ('look3', dict(head=(-1, -4), head_rot=-7, chest=2)),
                 ('look4', dict(head=(2, 1), head_rot=3, chest=2.5, glow=0.15)), ('look5', dict(head=(3, 3), head_rot=6, jaw=7, chest=-1, glow=0.3)),
                 ('look6', dict(head=(2, 2), head_rot=4, jaw=3, glow=0.15)), ('look7', dict(head=(1, 0), head_rot=1))):
    S(name, wave=5, wphase=len(FRAMES) * 0.7, wing=1, **kw)
# 90-95 특별 대기 2 — 꼬리 휘두름: 꼬리를 감아 들었다가 바닥을 쓸 듯 크게 휘두름
for k, (tl, wv, ph) in enumerate(((8, 8, 1.0), (16, 10, 1.8), (12, 14, 3.0), (-4, 16, 4.2), (-6, 12, 5.0), (-2, 8, 5.8))):
    S('swish%d' % k, tail=tl, wave=wv, wphase=ph, head=(-1 if k < 2 else 0, 0), wing=1 + (k % 2))
# 96-101 특별 대기 3 — 날개 펴기: 날개를 위로 쭉 펴 막을 늘였다가 접음
for k, (wg, fl, hb) in enumerate(((0, -0.05, 0), (-2, -0.11, 1), (-3, -0.16, 1), (-3, -0.15, 1), (-1, -0.06, 0), (1, 0.02, 0))):
    S('stretch%d' % k, wing=wg, flap=fl, bob=hb, wing_lift=(0, -2 * hb), head=(-1 if 1 <= k <= 3 else 0, -1 if 1 <= k <= 3 else 0), wave=5, wphase=k, chest=1.5 if 1 <= k <= 3 else 0)

# ── 12-15 둘째 덧붙임 (102~) ──
# 102-115 브레스 쓸기: 브레스 자세(rd_breath)에서 머리(입가 불길 포함)만 목 뿌리를 축으로 들었다 숙임.
#         고개 각도 일곱 단계(-15 … +15도, 음수가 위) x 불빛 두 장(일렁임). 자바 RedDragonSprite.sweep 이 단계를 고름
PB = PAD
BRE = np.pad(load('breath'), ((PB, PB), (PB, PB), (0, 0)))
HB, WB = BRE.shape[:2]
YB, XB = np.mgrid[0:HB, 0:WB].astype(np.float32)
FEET['breathp'] = (FEET['breath'][0] + PB, FEET['breath'][1] + PB)
HEAD_B = [(110, 40), (121, 30), (128, 14), (160, 8), (192, 24), (196, 60), (196, 141), (172, 141), (160, 128), (156, 113),
          (152, 100), (146, 94), (132, 91), (116, 87), (104, 70), (106, 50)]
def _polyb(pts):
    m = np.zeros((HB, WB), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32) + PB], 1)
    return m > 0
_HM = _polyb(HEAD_B) & (BRE[..., 3] > 0)
_BH = BRE.copy(); _BH[~_HM] = 0
_BB = BRE.copy(); _BB[_HM] = 0

def _grow_b(img, allowed, iters):
    img = img.copy(); k = key(img)
    for _ in range(iters):
        a = img[..., 3] > 0
        fr = allowed & ~a & (cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        ys, xs = np.nonzero(fr)
        if not len(ys): break
        new = []
        for y, x in zip(ys, xs):
            cnt = {}
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (dy or dx) and 0 <= yy < HB and 0 <= xx < WB and a[yy, xx]:
                        c = int(k[yy, xx]); w = 1 if int(img[yy, xx, :3].astype(np.int32).sum()) > 105 else 0.3
                        cnt[c] = cnt.get(c, 0) + w
            if cnt: new.append((y, x, max(cnt, key=cnt.get)))
        for y, x, c in new: k[y, x] = c
        img = k.view(np.uint8).reshape(HB, WB, 4)
    return img.copy()
# 고개를 들면 드러나는 목·가슴 윗부분을 이어 칠함
_BB = _grow_b(_BB, _HM & (YB - PB > 52) & (XB - PB < 150), 14)
_PIV_B = (118 + PB, 86 + PB)
_WR_B = smooth(108, 132, XB - PB)          # 목이 x 108~132 사이에서 휘어짐
_UP_B = _BH
for _ in range(3): _UP_B = scale2x(_UP_B)
_OLC = (40, 10, 14, 255)

def breath_head(deg, lift):
    sx, sy = rot_src(math.radians(deg), _PIV_B, XB, YB, _WR_B)
    hr = rs_sample(_UP_B, sx, sy + lift * _WR_B)
    out = over(_BB, hr)
    # 머리가 비켜나며 드러난 몸 가장자리에 외곽선
    a = out[..., 3] > 0
    near = cv2.dilate(_HM.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    from_body = a & (hr[..., 3] == 0)
    empty = ~a
    nb = np.zeros_like(a)
    nb[1:] |= empty[:-1]; nb[:-1] |= empty[1:]; nb[:, 1:] |= empty[:, :-1]; nb[:, :-1] |= empty[:, 1:]
    edge = from_body & nb & near
    out[edge] = _OLC
    return out

for k, (deg, lift) in enumerate(((-15, 2), (-10, 1), (-5, 1), (0, 0), (5, -1), (10, -1), (15, -2))):
    img = breath_head(deg, lift)
    FRAMES.append(('sweep%da' % k, tidy(place(glow_pose(img, 0.5, False), 'breathp'))))
    FRAMES.append(('sweep%db' % k, tidy(place(glow_pose(img, 0.9, True), 'breathp', dx=-1))))
# 116-119 숨 고르기 (연타 뒤 쉬는 틈): 고개를 떨군 채 입을 벌리고 가슴이 크게 오르내림 (자바에서 콧김 연기)
for i in range(4):
    t = i / 4 * TAU
    S('pant%d' % i, head=(3, 5 + 1.4 * math.sin(t)), head_rot=7 + 2.0 * math.sin(t), jaw=7 + 4 * max(0.0, math.sin(t)),
      chest=3.4 * math.sin(t), bob=-1 + 1.3 * math.sin(t), wing=-3 + 2.0 * math.sin(t - 0.6), flap=0.05,
      tail=-3, wave=4, wphase=t)

def sheet_of(frames):
    n = len(frames)
    rows = (n + COLS - 1) // COLS
    sheet = np.zeros((rows * FH, COLS * FW, 4), np.uint8)
    for i, (name, f) in enumerate(frames):
        r, c = divmod(i, COLS)
        sheet[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = f
    return sheet

def main():
    sheet = sheet_of(FRAMES)
    Image.fromarray(sheet, 'RGBA').save(os.path.join(OUT, 'dragon_boss.png'))
    # 확인용 (배경 깔고 번호·이름)
    bg = np.zeros_like(sheet); bg[...] = (196, 188, 172, 255)
    a = sheet[..., 3:4] > 0
    cs = np.where(a, sheet, bg)
    im = Image.fromarray(cs, 'RGBA')
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for i, (name, _) in enumerate(FRAMES):
        r, c = divmod(i, COLS)
        d.text((c * FW + 2, r * FH + 2), '%d %s' % (i, name), fill=(0, 0, 0))
    im.save(os.path.join(OUT, 'contact.png'))
    # 겹 나눈 모양 (확인용)
    cols = {'wing': (0, 220, 255), 'far': (255, 0, 255), 'tail': (255, 230, 0), 'body': (160, 160, 160),
            'hind': (0, 230, 0), 'front': (0, 120, 255)}
    lab = np.zeros((H0, W0, 4), np.uint8)
    for n, c in cols.items():
        lab[M[n]] = c + (255,)
    Image.fromarray(np.concatenate([STAND, lab], 1)[PAD:-PAD], 'RGBA').save(os.path.join(OUT, 'layers.png'))
    print(len(FRAMES), 'frames', sheet.shape)

if __name__ == '__main__':
    main()
