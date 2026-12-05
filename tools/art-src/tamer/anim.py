# 테이머 동작: 부위(머리·캡슐 쥔 손·윗몸·가방·등불·코트 자락 좌우·다리 좌우)를 '정수 칸'으로만 옮겨 만듦 (늘이거나 비틀지 않음)
import math, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import art
F = 64
RING = (16, 10, 18)
C = art.C; COL = art.COL
BASE = np.zeros((F, F, 4), np.uint8)
CH = np.array([[C[y][x] for x in range(F)] for y in range(F)])
for y in range(F):
    for x in range(F):
        if CH[y, x] != '.': BASE[y, x, :3] = COL[CH[y, x]]; BASE[y, x, 3] = 255
A0 = BASE[..., 3] > 0
YY, XX = np.mgrid[0:F, 0:F]
HAIRC = np.isin(CH, list('mnop'))
HAND = A0 & (XX >= 40) & (XX <= 48) & (YY >= 25) & (YY <= 38) & ~HAIRC & ~np.isin(CH, list('BCDA')) & ~((YY <= 27) & (XX <= 42) & HAIRC)
HAND |= A0 & (XX >= 43) & (XX <= 45) & (YY >= 36) & (YY <= 38) & np.isin(CH, list('rq'))
BEDROLL = A0 & (XX >= 14) & (XX <= 23) & (YY >= 31) & (YY <= 36) & ~HAIRC
LANTERN = A0 & (XX >= 13) & (XX <= 20) & (YY >= 40) & (YY <= 47) & np.isin(CH, list('hiLMWj'))
HEAD = A0 & (YY <= 34) & ~HAND & ~BEDROLL & ~(np.isin(CH, list('tuvwq')) & (YY >= 32)) & ~((YY >= 32) & np.isin(CH, list('ABCDEFGHhi')))
PACK = A0 & (XX <= 27) & (YY >= 33) & (YY <= 46) & np.isin(CH, list('EFGx')) & ~HEAD & ~BEDROLL & ~LANTERN & (XX <= 20)
LEGL = A0 & (YY >= 48) & (XX >= 22) & (XX <= 31) & ~np.isin(CH, list('ABCD'))
LEGR = A0 & (YY >= 48) & (XX >= 32) & (XX <= 41) & ~np.isin(CH, list('ABCD')) & ~LEGL
COATL = A0 & (YY >= 46) & (XX <= 27) & ~LEGL & ~LEGR & ~LANTERN & ~PACK
COATR = A0 & (YY >= 46) & (XX >= 37) & ~LEGL & ~LEGR & ~COATL & ~HAND
TORSO = A0 & ~HEAD & ~HAND & ~BEDROLL & ~LANTERN & ~PACK & ~LEGL & ~LEGR & ~COATL & ~COATR
LAYERS = {'coatL': COATL, 'coatR': COATR, 'pack': PACK, 'lantern': LANTERN, 'legL': LEGL, 'legR': LEGR, 'bedroll': BEDROLL,
          'torso': TORSO, 'head': HEAD, 'hand': HAND}
ORDER = ['coatL', 'coatR', 'pack', 'lantern', 'legL', 'legR', 'torso', 'bedroll', 'head', 'hand']
tot = sum(m.sum() for m in LAYERS.values())
assert tot == A0.sum(), ('부위가 겹치거나 빠짐', tot, A0.sum())
UPPER = {'torso', 'head', 'hand', 'bedroll', 'pack', 'lantern'}
# 눈 칸 (깜빡임)
EYE_L = [(28, 26), (29, 26), (30, 26), (28, 27), (29, 27), (30, 27)]
EYE_R = [(34, 26), (35, 26), (36, 26), (34, 27), (35, 27), (36, 27)]
def eyes(img, state):
    if state is None: return img
    o = img.copy()
    skin = np.array(COL['r'] + (255,), np.uint8); lash = np.array(COL['T'] + (255,), np.uint8)
    for cells in (EYE_L, EYE_R):
        if state == 'half':
            for (x, y) in cells:
                o[y, x] = lash if y == 26 else o[y, x]
        else:   # 감음: 속눈썹 줄을 한 칸 내려 둥근 선으로
            for (x, y) in cells: o[y, x] = skin
            for (x, y) in cells:
                if y == 27: o[y, x] = lash
            o[25, cells[0][0]:cells[0][0] + 3] = skin
            o[25, cells[0][0] - (1 if cells is EYE_L else 0)] = skin if cells is EYE_L else o[25, cells[0][0] - 1]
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
    for y in range(25, 33):
        for x in range(40, 49):
            if HAND[y, x] and CH[y, x] in 'IJKWLMTx':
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
            for (x, y) in ((44, 29),): put(o, x, y + b, 'W')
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
            for (x, y) in ((47, 23), (49, 25), (50, 27)): put(o, x, y, 'J')
        elif fx == 'smear2':
            for (x, y) in ((46, 22), (48, 23), (50, 25), (51, 28), (51, 31)): put(o, x, y, 'J')
            for (x, y) in ((49, 24), (50, 26)): put(o, x, y, 'K')
        elif fx == 'flash':
            flash(o, 48, 34, 3); put(o, 48, 34, 'W')
    ATTACK.append(add(compose(off, extra=ex)))
# ── 조작: 살짝 웅크려 캡슐을 바닥 쪽으로 내밀고 꼼지락 ──
OPERATE = []
for (hx, hy, e) in ((-1, 3, None), (-2, 5, None), (-3, 6, None), (-2, 6, None), (-3, 6, None)):
    def ex(o, t=len(OPERATE)):
        if t in (2, 4): put(o, 41, 36, 'W'); put(o, 39, 34, 'M')
    OPERATE.append(add(compose({'upper': (0, 1), 'head': (0, 1), 'hand': (hx, hy), 'coatL': (0, 0)}, extra=ex)))
# ── 날기: 발이 살짝 들리고 코트 자락이 나부낌 ──
FLY = [add(compose({'legL': (0, -1), 'legR': (0, -1), 'coatL': (-1, -1), 'coatR': (1, 0), 'lantern': (0, 1)})),
       add(compose({'legL': (0, -2), 'legR': (0, -1), 'coatL': (-1, 0), 'coatR': (1, -1), 'lantern': (1, 1)}))]
# ── 읽기: 캡슐 손을 내리고 두루마리를 펼쳐 내려다봄 ──
def scroll(o, open_=1.0):
    w = int(round(3 * open_))
    for y in range(37, 42):
        for x in range(33 - w, 34 + w):
            put(o, x, y, 'D' if y in (37, 41) else 'C')
    put(o, 32 - w, 37, 'A'); put(o, 34 + w, 37, 'A'); put(o, 32 - w, 41, 'A'); put(o, 34 + w, 41, 'A')
    if open_ >= 1:
        for y in (38, 39, 40):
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
ys = [None, 24, 19, 16, 15, 16, 19, 24, None, None]
hand_off = [(0, 1), (0, -1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, -1), (0, 1), (0, 0)]
for t in range(10):
    cy = ys[t]
    def ex(o, cy=cy, h=hand_off[t]):
        if cy is not None:
            hide_hand_capsule(o, h[0], h[1])
            capsule_at(o, 44, cy)
    TOSS.append(add(compose({'hand': hand_off[t], 'head': (0, 1 if t in (0, 8) else 0), 'upper': (0, 1 if t in (0, 8) else 0)},
                            eye=None, extra=ex)))
# ── 고유 대기 2: 캡슐을 얼굴 곁으로 가져와 빛을 들여다보고 방긋 (눈웃음) ──
PEEK = []
pseq = [((-1, 0), None, 0), ((-2, -1), None, 0), ((-2, -1), None, 1), ((-2, -1), 'closed', 2), ((-2, -1), 'closed', 1),
        ((-2, -1), 'closed', 2), ((-1, 0), None, 0), ((0, 0), None, 0)]
for (h, e, g) in pseq:
    def ex(o, g=g, h=h):
        if g:
            put(o, 44 + h[0], 29 + h[1], 'W')
            for (x, y) in ((47, 25), (41, 24)) if g == 1 else ((48, 24), (42, 23), (46, 22)):
                put(o, x + h[0], y + h[1], 'M' if g == 1 else 'W')
    PEEK.append(add(compose({'hand': h, 'headx': 1 if e else 0}, eye=e, extra=ex)))

TABLE = {'idle': IDLE, 'blink': BLINK, 'run': RUN, 'stop': STOP, 'attack': ATTACK, 'operate': OPERATE, 'fly': FLY,
         'read': READ, 'die': DIE, 'toss': TOSS, 'peek': PEEK}
if __name__ == '__main__':
    sheet = np.zeros((F, F * len(frames), 4), np.uint8)
    for i, f in enumerate(frames): sheet[:, i * F:(i + 1) * F] = f
    Image.fromarray(sheet).save('tamer_hd.png')
    json.dump(TABLE, open('table.json', 'w'))
    print(len(frames), TABLE)
    def gif(name, idx, fps, k=5):
        ims = []
        for i in idx:
            b = Image.new('RGBA', (F * k, F * k), (225, 225, 232, 255)); b.alpha_composite(Image.fromarray(frames[i]).resize((F * k, F * k), Image.NEAREST))
            ims.append(b.convert('P', palette=Image.ADAPTIVE))
        ims[0].save(f'g_{name}.gif', save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
    for n, fps in (('idle', 6), ('run', 10), ('attack', 8), ('die', 6), ('toss', 7), ('peek', 6), ('operate', 6), ('read', 5), ('stop', 6)):
        gif(n, TABLE[n], fps)
    # 검토용 띠 (동작별 한 줄)
    rows = ['idle', 'blink', 'run', 'stop', 'attack', 'operate', 'fly', 'read', 'die', 'toss', 'peek']
    k = 3; W = max(len(TABLE[r]) for r in rows)
    rv = Image.new('RGBA', (W * F * k, len(rows) * F * k), (225, 225, 232, 255))
    for j, r in enumerate(rows):
        for i, fi in enumerate(TABLE[r]):
            rv.alpha_composite(Image.fromarray(frames[fi]).resize((F * k, F * k), Image.NEAREST), (i * F * k, j * F * k))
    rv.save('review.png')
