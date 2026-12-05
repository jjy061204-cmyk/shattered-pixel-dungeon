# 테이머 동작 v2: GPT 그림을 뱀파이어 비율로 줄인 밑그림(base64_v6)을 부위별로 '정수 칸'만 옮겨 만듦 (늘이거나 비틀지 않음)
import math, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import art
F = 64
RING = (16, 10, 18)
COL = art.COL
BASE = np.array(Image.open('base64_v8_noring.png').convert('RGBA'))
A0 = BASE[..., 3] > 0
YY, XX = np.mgrid[0:F, 0:F]
R_, G_, B_ = BASE[..., 0].astype(int), BASE[..., 1].astype(int), BASE[..., 2].astype(int)
HAIRC = A0 & (R_ > 110) & (R_ - B_ > 60) & (G_ < 160)
CAPC = np.zeros((F, F), bool)
for ch in 'IJKWLMx':
    c = COL[ch]
    CAPC |= A0 & (R_ == c[0]) & (G_ == c[1]) & (B_ == c[2])
CAPSULE = CAPC & (YY >= 19) & (YY <= 26) & (XX >= 41) & (XX <= 49)
HAND = A0 & (XX >= 39) & (XX <= 49) & (YY >= 18) & (YY <= 33) & ~(HAIRC & (XX <= 43)) & ~((XX <= 39) & (YY <= 28))
HEAD = A0 & (YY <= 28) & ~HAND
HEAD |= A0 & (YY == 29) & HAIRC & ~HAND
LANTERN = A0 & (XX >= 15) & (XX <= 21) & (YY >= 40) & (YY <= 46)
PACK = A0 & (XX <= 21) & (YY >= 29) & (YY <= 45) & ~HEAD & ~LANTERN
COATL = A0 & (YY >= 46) & (XX <= 26) & ~LANTERN
LEGL = A0 & (((YY >= 46) & (XX >= 27) & (XX <= 30)) | ((YY >= 53) & (XX <= 31))) & ~COATL
LEGR = A0 & (((YY >= 46) & (XX >= 31) & (XX <= 34)) | ((YY >= 53) & (XX >= 32) & (XX <= 41))) & ~LEGL & ~COATL
COATR = A0 & (YY >= 45) & (XX >= 35) & ~LEGR & ~HAND
TORSO = A0 & ~HEAD & ~HAND & ~LANTERN & ~PACK & ~LEGL & ~LEGR & ~COATL & ~COATR
BEDROLL = np.zeros_like(A0)
LAYERS = {'coatL': COATL, 'coatR': COATR, 'pack': PACK, 'lantern': LANTERN, 'legL': LEGL, 'legR': LEGR, 'bedroll': BEDROLL,
          'torso': TORSO, 'head': HEAD, 'hand': HAND}
ORDER = ['coatL', 'coatR', 'pack', 'lantern', 'legL', 'legR', 'torso', 'bedroll', 'head', 'hand']
tot = sum(m.sum() for m in LAYERS.values())
assert tot == A0.sum(), ('부위가 겹치거나 빠짐', tot, A0.sum())
UPPER = {'torso', 'head', 'hand', 'bedroll', 'pack', 'lantern'}
EYE_L = [(28, 24), (29, 24), (30, 24), (28, 25), (29, 25), (30, 25)]
EYE_R = [(33, 24), (34, 24), (35, 24), (33, 25), (34, 25), (35, 25)]
CAPX, CAPY = 44, 24
def eyes(img, state):
    if state is None: return img
    o = img.copy()
    skin = np.array(COL['r'] + (255,), np.uint8); lash = np.array(COL['T'] + (255,), np.uint8)
    for cells in (EYE_L, EYE_R):
        if state == 'half':
            for (x, y) in cells:
                o[y, x] = lash if y == 24 else o[y, x]
        else:   # 감음: 속눈썹 줄을 내려 둥근 선으로
            for (x, y) in cells: o[y, x] = skin
            for (x, y) in cells:
                if y == 25: o[y, x] = lash
            x0 = cells[0][0]
            o[23, x0 - (1 if cells is EYE_L else 0):x0 + 3 + (0 if cells is EYE_L else 1)] = skin
    return o
def compose(off, eye=None, extra=None, src=None):
    """off: {부위: (dx, dy)} + 'all' + 'upper'"""
    img0 = eyes(BASE, eye) if src is None else src
    out = np.zeros((F, F, 4), np.uint8); cover = np.zeros((F, F), bool)
    ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0))
    for name in ORDER:
        dx, dy = off.get(name, (0, 0))
        dx += ga[0]; dy += ga[1]
        if name in UPPER: dx += up[0]; dy += up[1]
        if name == 'head': dx += off.get('headx', 0)
        ys, xs = np.where(LAYERS[name]); ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
        out[ny[ok], nx[ok]] = img0[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
    # 부위 사이 틈 메우기 (원래 그림 안쪽만)
    inside = np.zeros_like(cover)
    ys0, xs0 = np.where(A0); ny0, nx0 = ys0 + ga[1] + up[1], xs0 + ga[0] + up[0]
    ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
    closed = ndi.binary_closing(cover, np.ones((3, 3)), iterations=1)
    gap = closed & ~cover & inside
    if gap.any():
        _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
        out[gap] = out[iy[gap], ix[gap]]
    if extra: extra(out)
    return out
def ring(img):
    a = img[..., 3] > 0
    r = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r] = RING + (255,); return img
def put(img, x, y, ch):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F: img[y, x, :3] = COL[ch] if isinstance(ch, str) else ch; img[y, x, 3] = 255
def capsule_at(img, cx, cy, glow=1.0):
    """작은 캡슐 구슬 (5x5) - 던지기·던져 올리기용"""
    pat = ['.JKK.', 'JKKWJ', 'xLMLx', 'IJMJI', '.III.']
    for j, row in enumerate(pat):
        for i, ch in enumerate(row):
            if ch != '.': put(img, cx - 2 + i, cy - 2 + j, ch)
def hide_hand_capsule(img, dx=0, dy=0):
    """손에 든 캡슐을 지움 (던진 뒤): 캡슐 칸을 장갑색으로"""
    ys, xs = np.where(CAPSULE)
    for y, x in zip(ys, xs):
        X, Y = x + dx, y + dy
        if 0 <= X < F and 0 <= Y < F:
            img[Y, X] = 0
frames = []
def add(img): frames.append(ring(img)); return len(frames) - 1
# ── 대기: 숨쉬기(윗몸이 내려갔다 올라옴, 머리는 반 박자 늦게), 코트 자락·등불이 흔들, 캡슐 빛이 맥동 ──
IDLE = []
IDLE_OFF = []
for t in range(8):
    ph = 2 * math.pi * t / 8
    b = 1 if math.sin(ph) > 0.35 else 0
    hb = 1 if math.sin(ph - 0.9) > 0.35 else 0
    off = {'torso': (0, b), 'bedroll': (0, b), 'pack': (0, b), 'hand': (0, b), 'head': (0, hb),
           'lantern': (int(round(0.6 * math.sin(ph + 1))), b),
           'coatL': (int(round(0.6 * math.sin(ph - 1.4))), 0), 'coatR': (int(round(-0.6 * math.sin(ph - 1.4))), 0)}
    def ex(o, t=t, b=b):
        if t in (2, 3, 4):    # 캡슐 핵이 밝아짐
            put(o, CAPX, CAPY + b, 'W')
    IDLE_OFF.append(off)
    IDLE.append(add(compose(off, extra=ex)))
BLINK = [add(compose(IDLE_OFF[5], eye='half')), add(compose(IDLE_OFF[5], eye='closed')), add(compose(IDLE_OFF[5], eye='half'))]

# ── 걷기: 진행 방향(오른쪽)으로 머리를 1칸 숙이고, 두 다리를 번갈아 내딛음. 코트 자락·등불은 뒤로 날림 ──
RUN = []
for t in range(8):
    ph = 2 * math.pi * t / 8
    up = 1 if t in (1, 2, 5, 6) else 0
    lx = int(round(1.4 * math.sin(ph))); rx = -lx
    ly = -1 if math.cos(ph) > 0.4 else 0; ry = -1 if math.cos(ph) < -0.4 else 0
    flap = (t % 4) < 2
    off = {'upper': (0, up), 'headx': 1, 'head': (0, 1 if t in (2, 6) else 0),
           'legL': (lx, ly), 'legR': (rx, ry),
           'coatL': (-1, up - (1 if flap else 0)), 'coatR': (-1 if flap else 0, up),
           'lantern': (-1, 0), 'hand': (0, 1 if t in (3, 7) else 0)}
    RUN.append(add(compose(off)))
# ── 멈춤: 몸은 바로 서고 코트 자락·등불만 앞으로 쏠렸다 가라앉음 ──
STOP = []
for (cl, cr, la, hb) in ((1, 1, 1, 1), (1, 0, 1, 0), (0, 0, 0, 0), (0, -0, 0, 0)):
    STOP.append(add(compose({'coatL': (cl, 0), 'coatR': (cr, 0), 'lantern': (la, 0), 'head': (0, hb)})))
# ── 공격: 캡슐을 쥔 손을 치켜들었다가 앞으로 내리쳐 번쩍 ──
def flash(o, cx, cy, r=3):
    for k in range(8):
        a = k * math.pi / 4
        put(o, cx + round(r * math.cos(a)), cy + round(r * math.sin(a)), 'W' if k % 2 == 0 else 'M')
ATTACK = []
seq = [({'hand': (-1, -2), 'upper': (-1, 0)}, None),
       ({'hand': (-2, -3), 'upper': (-1, 0), 'headx': -1}, None),
       ({'hand': (2, 1), 'upper': (1, 0), 'headx': 1}, 'smear1'),
       ({'hand': (4, 4), 'upper': (1, 1), 'headx': 1, 'coatR': (1, 0)}, 'smear2'),
       ({'hand': (4, 5), 'upper': (1, 1), 'headx': 1, 'coatR': (1, 0)}, 'flash'),
       ({'hand': (2, 2), 'upper': (1, 0)}, None),
       ({'hand': (0, 1)}, None)]
for off, fx in seq:
    def ex(o, fx=fx):
        if fx == 'smear1':
            for (x, y) in ((47, 18), (49, 20), (50, 22)): put(o, x, y, 'J')
        elif fx == 'smear2':
            for (x, y) in ((46, 17), (48, 18), (50, 20), (51, 23), (51, 26)): put(o, x, y, 'J')
            for (x, y) in ((49, 19), (50, 21)): put(o, x, y, 'K')
        elif fx == 'flash':
            flash(o, 49, 29, 3); put(o, 49, 29, 'W')
    ATTACK.append(add(compose(off, extra=ex)))
# ── 조작: 살짝 웅크려 캡슐을 바닥 쪽으로 내밀고 꼼지락 ──
OPERATE = []
for (hx, hy, e) in ((-1, 3, None), (-2, 5, None), (-3, 6, None), (-2, 6, None), (-3, 6, None)):
    def ex(o, t=len(OPERATE)):
        if t in (2, 4): put(o, 42, 30, 'W'); put(o, 40, 28, 'M')
    OPERATE.append(add(compose({'upper': (0, 1), 'head': (0, 1), 'hand': (hx, hy), 'coatL': (0, 0)}, extra=ex)))
# ── 날기: 발이 살짝 들리고 코트 자락이 나부낌 ──
FLY = [add(compose({'legL': (0, -1), 'legR': (0, -1), 'coatL': (-1, -1), 'coatR': (1, 0), 'lantern': (0, 1)})),
       add(compose({'legL': (0, -2), 'legR': (0, -1), 'coatL': (-1, 0), 'coatR': (1, -1), 'lantern': (1, 1)}))]
# ── 읽기: 캡슐 손을 내리고 두루마리를 펼쳐 내려다봄 ──
def scroll(o, open_=1.0):
    w = int(round(3 * open_))
    for y in range(35, 40):
        for x in range(33 - w, 34 + w):
            put(o, x, y, 'D' if y in (35, 39) else 'C')
    put(o, 32 - w, 35, 'A'); put(o, 34 + w, 35, 'A'); put(o, 32 - w, 39, 'A'); put(o, 34 + w, 39, 'A')
    if open_ >= 1:
        for y in (36, 37, 38):
            for x in range(31, 36, 2): put(o, x, y, 'A')
READ = [add(compose({'hand': (-3, 6), 'head': (0, 1)}, extra=lambda o: scroll(o, 0.4))),
        add(compose({'hand': (-3, 6), 'head': (0, 1)}, eye='half', extra=lambda o: scroll(o, 1))),
        add(compose({'hand': (-3, 6), 'head': (0, 2)}, eye='half', extra=lambda o: scroll(o, 1))),
        add(compose({'hand': (-3, 6), 'head': (0, 1)}, extra=lambda o: scroll(o, 0.4)))]
# ── 쓰러짐: 움찔 → 무릎이 꺾임 → 주저앉음 → 앞으로 고개를 떨굼, 캡슐이 굴러감 ──
DIE = []
dseq = [({'all': (-1, 0)}, 'closed', None),
        ({'upper': (-1, 2), 'coatL': (0, 1), 'coatR': (0, 1), 'legL': (-1, 0), 'legR': (1, 0)}, 'closed', None),
        ({'upper': (0, 4), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0), 'hand': (-1, 2)}, 'closed', None),
        ({'upper': (0, 6), 'coatL': (-2, 4), 'coatR': (2, 4), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-2, 6)}, 'closed', (49, 58)),
        ({'upper': (0, 7), 'head': (1, 1), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 'closed', (52, 60)),
        ({'upper': (0, 7), 'head': (2, 2), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 'closed', (55, 60)),
        ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 'closed', (57, 60)),
        ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 'closed', (57, 60))]
for off, e, cap in dseq:
    def ex(o, cap=cap, off=off):
        if cap:
            h = off.get('hand', (0, 0)); u = off.get('upper', (0, 0))
            hide_hand_capsule(o, h[0] + u[0], h[1] + u[1])
            capsule_at(o, cap[0], cap[1])
    DIE.append(add(compose(off, eye=e, extra=ex)))
# ── 고유 대기 1: 캡슐을 위로 톡 던졌다가 받음 ──
TOSS = []
ys = [None, 19, 14, 11, 10, 11, 14, 19, None, None]
hand_off = [(0, 1), (0, -1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, -1), (0, 1), (0, 0)]
for t in range(10):
    cy = ys[t]
    def ex(o, cy=cy, h=hand_off[t]):
        if cy is not None:
            hide_hand_capsule(o, h[0], h[1])
            capsule_at(o, CAPX, cy)
    TOSS.append(add(compose({'hand': hand_off[t], 'head': (0, 1 if t in (0, 8) else 0), 'upper': (0, 1 if t in (0, 8) else 0)},
                            eye=None, extra=ex)))
# ── 고유 대기 2: 캡슐을 얼굴 곁으로 가져와 빛을 들여다보고 방긋 (눈웃음) ──
PEEK = []
pseq = [((-1, 0), None, 0), ((-2, -1), None, 0), ((-2, -1), None, 1), ((-2, -1), 'closed', 2), ((-2, -1), 'closed', 1),
        ((-2, -1), 'closed', 2), ((-1, 0), None, 0), ((0, 0), None, 0)]
for (h, e, g) in pseq:
    def ex(o, g=g, h=h):
        if g:
            put(o, CAPX + h[0], CAPY + h[1], 'W')
            for (x, y) in ((47, 20), (41, 19)) if g == 1 else ((48, 19), (42, 18), (46, 17)):
                put(o, x + h[0], y + h[1], 'M' if g == 1 else 'W')
    PEEK.append(add(compose({'hand': h, 'headx': 1 if e else 0}, eye=e, extra=ex)))

TABLE = {'idle': IDLE, 'blink': BLINK, 'run': RUN, 'stop': STOP, 'attack': ATTACK, 'operate': OPERATE, 'fly': FLY,
         'read': READ, 'die': DIE, 'toss': TOSS, 'peek': PEEK}
if __name__ == '__main__':
    import os
    sheet = np.zeros((F, F * len(frames), 4), np.uint8)
    for i, f in enumerate(frames): sheet[:, i * F:(i + 1) * F] = f
    Image.fromarray(sheet).save('tamer_hd2.png')
    json.dump(TABLE, open('table2.json', 'w'))
    print(len(frames), TABLE)
    def gif(name, idx, fps, k=5):
        ims = []
        for i in idx:
            b = Image.new('RGBA', (F * k, F * k), (225, 225, 232, 255)); b.alpha_composite(Image.fromarray(frames[i]).resize((F * k, F * k), Image.NEAREST))
            ims.append(b.convert('P', palette=Image.ADAPTIVE))
        ims[0].save(f'g2_{name}.gif', save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
    for n, fps in (('idle', 6), ('run', 10), ('attack', 8), ('die', 6), ('toss', 7), ('peek', 6), ('operate', 6), ('read', 5), ('stop', 6)):
        gif(n, TABLE[n], fps)
    # 검토용 띠 (동작별 한 줄)
    rows = ['idle', 'blink', 'run', 'stop', 'attack', 'operate', 'fly', 'read', 'die', 'toss', 'peek']
    k = 3; W = max(len(TABLE[r]) for r in rows)
    rv = Image.new('RGBA', (W * F * k, len(rows) * F * k), (225, 225, 232, 255))
    for j, r in enumerate(rows):
        for i, fi in enumerate(TABLE[r]):
            rv.alpha_composite(Image.fromarray(frames[fi]).resize((F * k, F * k), Image.NEAREST), (i * F * k, j * F * k))
    rv.save('review2.png')
