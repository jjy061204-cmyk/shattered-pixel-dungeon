# 도박사 동작 4판: base4.py의 128x128 밑그림을 부위별로 옮겨 만듦. 2판(anim2.py)과 같은 동작·프레임 순서이고,
# 움직임 폭은 2판의 두 배 칸(=게임 속 같은 거리). 카드·반짝임·두루마리는 128칸 도트로 새로 찍음
# 시트는 한 줄 16프레임씩 (2048x640) — 텍스처가 너무 길어지지 않게
import math, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import sys
_argv = sys.argv; sys.argv = sys.argv[:1]   # warp.py가 argv[1]을 원본 그림 경로로 읽어서 잠시 비움
from base4 import eyes as eyes4
sys.argv = _argv
F = 128
K = 2       # 2판 좌표(64칸) → 128칸
BASE = np.load('base128.npy')
P0 = np.load('parts128.npy', allow_pickle=True)
A0 = BASE[..., 3] > 0
YY, XX = np.mgrid[0:F, 0:F]
GOLD = [(118, 84, 36), (184, 142, 62), (232, 198, 110), (255, 240, 180)]
GR = [(18, 40, 26), (30, 62, 38), (46, 92, 54), (110, 190, 100)]
PAPER = [(150, 120, 80), (214, 196, 160), (240, 228, 200)]
CARDBOX = (XX >= 72) & (XX <= 98) & (YY >= 84) & (YY <= 104)
PART = np.full((F, F), 'torso', object)
PART[P0 == 'head'] = 'head'
PART[P0 == 'hand'] = 'hand'
body = (PART == 'torso')
PART[body & (YY >= 100) & (XX >= 52) & (XX <= 65)] = 'legL'
PART[body & (YY >= 100) & (XX >= 66) & (XX <= 77)] = 'legR'
PART[body & (YY >= 88) & (XX < 52) & (PART == 'torso')] = 'coatL'
PART[body & (YY >= 88) & (XX >= 78) & (PART == 'torso')] = 'coatR'
PART[body & (YY >= 60) & (YY < 92) & (XX < 38) & (PART == 'torso')] = 'hairb'
ORDER = ['hairb', 'coatL', 'coatR', 'legL', 'legR', 'torso', 'armL', 'head', 'hand']
LAYERS = {n: A0 & (PART == n) for n in ORDER}
assert sum(m.sum() for m in LAYERS.values()) == A0.sum(), '부위가 빠짐'
UPPER = {'torso', 'head', 'hand', 'armL', 'hairb'}
CARDZONE = LAYERS['hand'] & (YY >= 88)
NOZ = np.zeros((F, F), bool)
SKIN = (250, 220, 206)
def eyes(img, state):
    return img if state is None else eyes4(img, state, SKIN)
RING = (16, 10, 18)
def ring(a):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = RING + (255,); return a
def compose(off, eye=None, extra=None, hide_cards=False):
    img0 = eyes(BASE, eye)
    out = np.zeros((F, F, 4), np.uint8); cover = np.zeros((F, F), bool)
    ga = off.get('all', (0, 0)); up = off.get('upper', (0, 0))
    for name in ORDER:
        dx, dy = off.get(name, (0, 0)); dx += ga[0]; dy += ga[1]
        if name in UPPER: dx += up[0]; dy += up[1]
        dx *= K; dy *= K
        m = LAYERS[name] & ~(CARDZONE if hide_cards else NOZ)
        ys, xs = np.where(m); ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
        out[ny[ok], nx[ok]] = img0[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
    inside = np.zeros_like(cover)
    ys0, xs0 = np.where(A0 & ~(CARDZONE if hide_cards else NOZ)); ny0, nx0 = ys0 + K * (ga[1] + up[1]), xs0 + K * (ga[0] + up[0])
    ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
    gap = ndi.binary_closing(cover, np.ones((3, 3)), iterations=2) & ~cover & inside
    if gap.any():
        _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
        out[gap] = out[iy[gap], ix[gap]]
    if extra: extra(out)
    return out
def px(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F: img[y, x, :3] = c; img[y, x, 3] = 255
def put(img, x, y, c):
    """2판 좌표 한 칸 = 128칸 2x2"""
    for dx in range(K):
        for dy in range(K): px(img, x * K + dx, y * K + dy, c)
def card(img, cx, cy, flip=0):
    """날아가는 카드 한 장 (2판 좌표 중심). 앞 5x9 진초록·금테 / 옆 2x9 / 뒷면 금 무늬"""
    X, Y = int(cx * K), int(cy * K)
    if flip == 1:
        for j in range(9): px(img, X, Y - 4 + j, GOLD[2]); px(img, X + 1, Y - 4 + j, GOLD[0])
        return
    for j in range(9):
        for i in range(5):
            e = i in (0, 4) or j in (0, 8)
            if e: c = GOLD[2] if (i == 0 or j == 0) else GOLD[0]
            elif flip == 2: c = GOLD[1] if (i + j) % 2 == 0 else GR[1]
            else: c = GR[2] if j < 4 else GR[1]
            px(img, X - 2 + i, Y - 4 + j, c)
    if flip != 2:
        for (dx, dy, k) in ((0, -1, 3), (-1, 0, 2), (0, 0, 3), (1, 0, 2), (0, 1, 1)): px(img, X + dx, Y + dy, GOLD[k])
def spark(img, cx, cy, r=2, c=None):
    c = c or GOLD[3]
    X, Y = int(cx * K), int(cy * K); R = r * K
    px(img, X, Y, (255, 255, 255))
    for d in range(1, R + 1):
        cc = (255, 255, 255) if d == 1 else c
        for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)): px(img, X + sx * d, Y + sy * d, cc)
    if r >= 2:
        for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)): px(img, X + sx, Y + sy, GOLD[2])
frames = []
def add(img): frames.append(ring(img)); return len(frames) - 1
# ── 대기: 숨쉬기, 머리 반 박자 늦게, 긴 뒷머리·코트 자락이 산들 ──
IDLE, IDLE_OFF = [], []
for t in range(8):
    ph = 2 * math.pi * t / 8
    b = 1 if math.sin(ph) > 0.35 else 0
    hb = 1 if math.sin(ph - 0.9) > 0.35 else 0
    off = {'torso': (0, b), 'armL': (0, b), 'hand': (0, b), 'head': (0, hb), 'hairb': (int(round(0.6 * math.sin(ph - 1.6))), hb),
           'coatL': (int(round(0.6 * math.sin(ph - 1.4))), 0), 'coatR': (int(round(-0.6 * math.sin(ph - 1.4))), 0)}
    IDLE_OFF.append(off); IDLE.append(add(compose(off)))
BLINK = [add(compose(IDLE_OFF[5], eye='half')), add(compose(IDLE_OFF[5], eye='closed')), add(compose(IDLE_OFF[5], eye='half'))]
# ── 걷기: 두 다리 번갈아, 뒷머리·코트 자락은 뒤로 날림 ──
RUN = []
for t in range(8):
    ph = 2 * math.pi * t / 8
    up = 1 if t in (1, 2, 5, 6) else 0
    lx = int(round(1.4 * math.sin(ph))); rx = -lx
    ly = -1 if math.cos(ph) > 0.4 else 0; ry = -1 if math.cos(ph) < -0.4 else 0
    flap = (t % 4) < 2
    RUN.append(add(compose({'upper': (0, up), 'head': (1, 1 if t in (2, 6) else 0), 'hairb': (-1, 0 if flap else 1),
                            'legL': (lx, ly), 'legR': (rx, ry), 'coatL': (-1, up - (1 if flap else 0)), 'coatR': (-1 if flap else 0, up),
                            'hand': (0, 1 if t in (3, 7) else 0)})))
# ── 멈춤: 뒷머리·코트 자락이 앞으로 쏠렸다 가라앉음 ──
STOP = [add(compose({'coatL': (cl, 0), 'coatR': (cr, 0), 'hairb': (hb, 0), 'head': (0, h)}))
        for (cl, cr, hb, h) in ((1, 1, 1, 1), (1, 0, 1, 0), (0, 0, 0, 0), (0, 0, 0, 0))]
# ── 공격: 늘어뜨린 손을 뒤로 젖혔다가 앞으로 휙 올려 던짐 → 카드가 회전하며 날아감 ──
ATTACK = []
aseq = [({'hand': (-1, -1), 'upper': (-1, 0)}, False, None),
        ({'hand': (-3, -1), 'upper': (-1, 0), 'head': (-1, 0)}, False, None),
        ({'hand': (2, -4), 'upper': (1, 0), 'head': (1, 0)}, True, (53, 36, 0)),
        ({'hand': (3, -5), 'upper': (1, 0), 'head': (1, 0), 'coatR': (1, 0)}, True, (58, 33, 1)),
        ({'hand': (2, -3), 'upper': (1, 0)}, True, (63, 31, 2)),
        ({'hand': (1, -1)}, False, None),
        ({'hand': (0, 0)}, False, None)]
for off, hide, cd in aseq:
    def ex(o, cd=cd):
        if cd:
            card(o, cd[0], cd[1], cd[2])
            if cd[2] == 0:
                for (x, y) in ((49, 38), (47, 37), (50, 40)): put(o, x, y, GOLD[2])
    ATTACK.append(add(compose(off, hide_cards=hide, extra=ex)))
# ── 조작: 살짝 숙여 카드 쥔 손을 앞으로 내밀고 꼼지락 ──
OPERATE = []
for i, (hx, hy) in enumerate(((0, -1), (1, -2), (1, -3), (2, -3), (1, -3))):
    def ex(o, i=i):
        if i in (2, 4): spark(o, 47, 41, 1)
    OPERATE.append(add(compose({'upper': (0, 1), 'head': (0, 1), 'hand': (hx, hy)}, extra=ex)))
# ── 날기 ──
FLY = [add(compose({'legL': (0, -1), 'legR': (0, -1), 'coatL': (-1, -1), 'coatR': (1, 0), 'hairb': (-1, 0), 'hand': (0, -1)})),
       add(compose({'legL': (0, -2), 'legR': (0, -1), 'coatL': (-1, 0), 'coatR': (1, -1), 'hairb': (-1, 1), 'hand': (0, -2)}))]
# ── 읽기: 카드를 거두고 손을 가슴 앞으로 올려 두루마리를 펼쳐 내려다봄 ──
def scroll(o, w):
    W2 = 2 * w + 1
    for y in range(70, 80):
        for x in range(66 - W2, 68 + W2):
            edge = y in (70, 79)
            px(o, x, y, PAPER[0] if edge else (PAPER[1] if x in (66 - W2, 67 + W2) else PAPER[2]))
    if w >= 3:
        for y in (72, 74, 76):
            for x in range(61, 73): px(o, x, y, PAPER[0] if (x + y) % 5 else PAPER[1])
READ = [add(compose({'hand': (-4, -4), 'head': (0, 1)}, hide_cards=True, extra=lambda o: scroll(o, 1))),
        add(compose({'hand': (-4, -4), 'head': (0, 1)}, eye='half', hide_cards=True, extra=lambda o: scroll(o, 3))),
        add(compose({'hand': (-4, -4), 'head': (0, 2)}, eye='half', hide_cards=True, extra=lambda o: scroll(o, 3))),
        add(compose({'hand': (-4, -4), 'head': (0, 1)}, hide_cards=True, extra=lambda o: scroll(o, 1)))]
# ── 쓰러짐: 움찔 → 무릎이 꺾여 주저앉고 고개를 떨굼, 손에서 카드가 흩어짐 ──
DIE = []
dseq = [({'all': (-1, 0)}, 0),
        ({'upper': (-1, 2), 'coatL': (0, 1), 'coatR': (0, 1), 'legL': (-1, 0), 'legR': (1, 0), 'hand': (0, 1)}, 0),
        ({'upper': (0, 4), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0), 'hand': (1, 2)}, 1),
        ({'upper': (0, 6), 'coatL': (-2, 4), 'coatR': (2, 4), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (1, 3)}, 2),
        ({'upper': (0, 7), 'head': (1, 1), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (1, 3)}, 3),
        ({'upper': (0, 7), 'head': (2, 2), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (1, 3)}, 4),
        ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (1, 3)}, 4)]
SCAT = [[], [], [(49, 50, 1), (45, 52, 0)], [(53, 54, 0), (44, 56, 1), (38, 52, 2)], [(55, 58, 2), (46, 59, 0), (37, 57, 1)],
        [(56, 60, 2), (47, 61, 0), (36, 60, 2)], [(56, 60, 2), (47, 61, 0), (36, 60, 2)]]
for (off, k) in dseq:
    def ex(o, k=k):
        for (x, y, f) in SCAT[k]: card(o, x, y, f)
    DIE.append(add(compose(off, eye='closed' if k else None, hide_cards=k >= 2, extra=ex)))
# ── 고유 대기 1: 카드 한 장을 위로 튕겨 올려 빙글 돌리다 받음 ──
FLIP = []
ys = [None, 40, 35, 31, 29, 31, 35, 40, None, None]
fl = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0]
for t in range(10):
    def ex(o, t=t):
        if ys[t] is not None: card(o, 48, ys[t], fl[t])
        if t == 4: spark(o, 51, 26, 1)
    h = (0, 1) if t in (0, 8) else ((1, -2) if t in (1, 7) else (0, 0))
    FLIP.append(add(compose({'hand': h, 'upper': (0, 1 if t in (0, 8) else 0)}, extra=ex)))
# ── 고유 대기 2: 카드 쥔 손을 살짝 들어 내려다보고 눈웃음 → 반짝 ──
PEEK = []
for (h, e, g) in (((0, -1), None, 0), ((1, -2), None, 0), ((1, -3), 'half', 0), ((1, -3), 'closed', 1), ((1, -3), 'closed', 2),
                  ((1, -3), 'closed', 1), ((1, -2), None, 0), ((0, 0), None, 0)):
    def ex(o, g=g, h=h):
        if g: spark(o, 46 + h[0], 44 + h[1], g)
    PEEK.append(add(compose({'hand': h, 'head': (0, 1 if e else 0)}, eye=e, extra=ex)))

TABLE = {'idle': IDLE, 'blink': BLINK, 'run': RUN, 'stop': STOP, 'attack': ATTACK, 'operate': OPERATE, 'fly': FLY,
         'read': READ, 'die': DIE, 'flip': FLIP, 'peek': PEEK}
if __name__ == '__main__':
    import sys
    outp = sys.argv[1] if len(sys.argv) > 1 else 'gambler_hd.png'
    COLS = 16; rowsn = (len(frames) + COLS - 1) // COLS
    sheet = np.zeros((F * rowsn, F * COLS, 4), np.uint8)
    for i, f in enumerate(frames): sheet[(i // COLS) * F:(i // COLS + 1) * F, (i % COLS) * F:(i % COLS + 1) * F] = f
    Image.fromarray(sheet).save(outp)
    json.dump(TABLE, open('table4.json', 'w'))
    print(len(frames), TABLE)
    rows = list(TABLE)
    k = 1; W = max(len(TABLE[r]) for r in rows)
    rv = Image.new('RGBA', (W * F * k, len(rows) * F * k), (225, 225, 232, 255))
    for j, r in enumerate(rows):
        for i, fi in enumerate(TABLE[r]):
            rv.alpha_composite(Image.fromarray(frames[fi]).resize((F * k, F * k), Image.NEAREST), (i * F * k, j * F * k))
    rv.save('/tmp/review4.png')
    for n, fps in (('idle', 6), ('run', 10), ('attack', 8), ('die', 6), ('flip', 7), ('peek', 6)):
        ims = []
        for i in TABLE[n]:
            b = Image.new('RGBA', (F * 3, F * 3), (225, 225, 232, 255)); b.alpha_composite(Image.fromarray(frames[i]).resize((F * 3, F * 3), Image.NEAREST))
            ims.append(b.convert('P', palette=Image.ADAPTIVE))
        ims[0].save(f'/tmp/g4_{n}.gif', save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
