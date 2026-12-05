# 도박사 동작: warp.py가 GPT 그림에서 만든 64x64 밑그림(base64.npy)을 부위별로 '정수 칸'만 옮겨 만듦 (테이머 anim2.py 방식)
import math, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
F = 64
BASE = np.load('base64.npy')
P0 = np.load('parts64.npy', allow_pickle=True)
A0 = BASE[..., 3] > 0
YY, XX = np.mgrid[0:F, 0:F]
PALS = {
    'gold': [(150, 110, 46), (214, 172, 82), (250, 226, 150), (255, 244, 200)],
    'green': [(20, 56, 32), (38, 98, 48), (84, 170, 80), (150, 220, 110)],
    'card': [(150, 110, 46), (54, 86, 54), (214, 172, 82), (250, 226, 150)],
}
CARDBOX = (XX >= 40) & (XX <= 52) & (YY >= 9) & (YY <= 22)
PART = np.full((F, F), 'torso', object)
PART[P0 == 'head'] = 'head'
PART[(P0 == 'hand') | (CARDBOX & A0)] = 'hand'
body = (PART == 'torso')
PART[body & (YY >= 50) & (XX >= 26) & (XX <= 32)] = 'legL'
PART[body & (YY >= 50) & (XX >= 33) & (XX <= 38)] = 'legR'
PART[body & (YY >= 44) & (XX < 26) & (PART == 'torso')] = 'coatL'
PART[body & (YY >= 44) & (XX >= 39) & (PART == 'torso')] = 'coatR'
PART[body & (YY >= 30) & (YY < 44) & (XX < 17) & (PART == 'torso')] = 'hairb'
ORDER = ['hairb', 'coatL', 'coatR', 'legL', 'legR', 'torso', 'armL', 'head', 'hand']
LAYERS = {n: A0 & (PART == n) for n in ORDER}
assert sum(m.sum() for m in LAYERS.values()) == A0.sum(), '부위가 빠짐'
UPPER = {'torso', 'head', 'hand', 'armL', 'hairb'}
CARDZONE = LAYERS['hand'] & CARDBOX
NOZ = np.zeros((F, F), bool)
SKIN = tuple(int(v) for v in BASE[25, 33, :3]); LASH = (20, 14, 24)
def eyes(img, state):
    if state is None: return img
    o = img.copy()
    for x0 in (29, 35):
        for x in range(x0, x0 + 3):
            for y in (22, 23): o[y, x, :3] = SKIN
        if state == 'half':
            for x in range(x0, x0 + 3): o[22, x, :3] = LASH; o[23, x, :3] = (30, 112, 60)
        else:
            for x in range(x0, x0 + 3): o[23, x, :3] = LASH
    return o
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
        m = LAYERS[name] & ~(CARDZONE if hide_cards else NOZ)
        ys, xs = np.where(m); ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < F) & (nx >= 0) & (nx < F)
        out[ny[ok], nx[ok]] = img0[ys[ok], xs[ok]]; cover[ny[ok], nx[ok]] = True
    inside = np.zeros_like(cover)
    ys0, xs0 = np.where(A0 & ~(CARDZONE if hide_cards else NOZ)); ny0, nx0 = ys0 + ga[1] + up[1], xs0 + ga[0] + up[0]
    ok0 = (ny0 >= 0) & (ny0 < F) & (nx0 >= 0) & (nx0 < F); inside[ny0[ok0], nx0[ok0]] = True
    gap = ndi.binary_closing(cover, np.ones((3, 3))) & ~cover & inside
    if gap.any():
        _, (iy, ix) = ndi.distance_transform_edt(~cover, return_indices=True)
        out[gap] = out[iy[gap], ix[gap]]
    if extra: extra(out)
    return out
def put(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F: img[y, x, :3] = c; img[y, x, 3] = 255
CARD = PALS['card']; GR = PALS['green']; GOLD = PALS['gold']
def card(img, cx, cy, flip=0):
    """작은 카드 한 장 (앞 3x5 / 옆 1x5 / 뒷면 초록)"""
    if flip == 1:
        for j in range(5): put(img, cx, cy - 2 + j, CARD[0])
        return
    for j in range(5):
        for i in range(3):
            edge = i in (0, 2) or j in (0, 4)
            put(img, cx - 1 + i, cy - 2 + j, CARD[0] if edge else (GR[1] if flip == 2 else CARD[2]))
    put(img, cx, cy, GR[2] if flip != 2 else GOLD[2])
def spark(img, cx, cy, r=2, c=None):
    c = c or GOLD[3]
    put(img, cx, cy, (255, 255, 255))
    for (dx, dy) in ((r, 0), (-r, 0), (0, r), (0, -r)): put(img, cx + dx, cy + dy, c)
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
# ── 공격: 카드를 쥔 손을 뒤로 당겼다가 앞으로 휙 던짐 → 카드가 회전하며 날아감 ──
ATTACK = []
aseq = [({'hand': (-2, 1), 'upper': (-1, 0)}, False, None),
        ({'hand': (-4, 2), 'upper': (-1, 0), 'head': (-1, 0)}, False, None),
        ({'hand': (2, 3), 'upper': (1, 0), 'head': (1, 0)}, True, (54, 26, 0)),
        ({'hand': (3, 4), 'upper': (1, 0), 'head': (1, 0), 'coatR': (1, 0)}, True, (59, 28, 1)),
        ({'hand': (2, 3), 'upper': (1, 0)}, True, (63, 29, 2)),
        ({'hand': (1, 1)}, False, None),
        ({'hand': (0, 0)}, False, None)]
for off, hide, cd in aseq:
    def ex(o, cd=cd):
        if cd:
            card(o, cd[0], cd[1], cd[2])
            if cd[2] == 0:
                for (x, y) in ((50, 24), (48, 23), (51, 26)): put(o, x, y, GOLD[2])
    ATTACK.append(add(compose(off, hide_cards=hide, extra=ex)))
# ── 조작: 살짝 숙여 카드를 앞쪽 아래로 내밀고 꼼지락 ──
OPERATE = []
for i, (hx, hy) in enumerate(((-1, 3), (-2, 5), (-3, 6), (-2, 6), (-3, 6))):
    def ex(o, i=i):
        if i in (2, 4): spark(o, 42, 30, 1)
    OPERATE.append(add(compose({'upper': (0, 1), 'head': (0, 1), 'hand': (hx, hy)}, extra=ex)))
# ── 날기 ──
FLY = [add(compose({'legL': (0, -1), 'legR': (0, -1), 'coatL': (-1, -1), 'coatR': (1, 0), 'hairb': (-1, 0)})),
       add(compose({'legL': (0, -2), 'legR': (0, -1), 'coatL': (-1, 0), 'coatR': (1, -1), 'hairb': (-1, 1)}))]
# ── 읽기: 카드 손을 내리고 두루마리를 펼쳐 내려다봄 ──
def scroll(o, w):
    for y in range(35, 40):
        for x in range(33 - w, 34 + w): put(o, x, y, CARD[1] if y in (35, 39) else CARD[2])
    if w >= 3:
        for y in (36, 37, 38):
            for x in range(31, 36, 2): put(o, x, y, CARD[0])
READ = [add(compose({'hand': (-3, 7), 'head': (0, 1)}, extra=lambda o: scroll(o, 1))),
        add(compose({'hand': (-3, 7), 'head': (0, 1)}, eye='half', extra=lambda o: scroll(o, 3))),
        add(compose({'hand': (-3, 7), 'head': (0, 2)}, eye='half', extra=lambda o: scroll(o, 3))),
        add(compose({'hand': (-3, 7), 'head': (0, 1)}, extra=lambda o: scroll(o, 1)))]
# ── 쓰러짐: 움찔 → 무릎이 꺾여 주저앉고 고개를 떨굼, 카드가 흩어짐 ──
DIE = []
dseq = [({'all': (-1, 0)}, 0),
        ({'upper': (-1, 2), 'coatL': (0, 1), 'coatR': (0, 1), 'legL': (-1, 0), 'legR': (1, 0)}, 0),
        ({'upper': (0, 4), 'coatL': (-1, 3), 'coatR': (1, 3), 'legL': (-2, 0), 'legR': (2, 0), 'hand': (-1, 3)}, 1),
        ({'upper': (0, 6), 'coatL': (-2, 4), 'coatR': (2, 4), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-2, 7)}, 2),
        ({'upper': (0, 7), 'head': (1, 1), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 3),
        ({'upper': (0, 7), 'head': (2, 2), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 4),
        ({'upper': (0, 7), 'head': (2, 3), 'coatL': (-2, 5), 'coatR': (2, 5), 'legL': (-3, 0), 'legR': (3, 0), 'hand': (-3, 9)}, 4)]
SCAT = [[], [], [(50, 30, 1), (46, 28, 0)], [(53, 40, 0), (44, 38, 1), (39, 34, 2)], [(55, 52, 2), (45, 50, 0), (37, 44, 1)],
        [(56, 59, 2), (46, 58, 0), (38, 55, 2)], [(56, 59, 2), (46, 58, 0), (38, 55, 2)]]
for (off, k) in dseq:
    def ex(o, k=k):
        for (x, y, f) in SCAT[k]: card(o, x, y, f)
    DIE.append(add(compose(off, eye='closed' if k else None, hide_cards=k >= 2, extra=ex)))
# ── 고유 대기 1: 카드 한 장을 위로 튕겨 올려 빙글 돌리다 받음 ──
FLIP = []
ys = [None, 14, 9, 5, 3, 5, 9, 14, None, None]
fl = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0]
for t in range(10):
    def ex(o, t=t):
        if ys[t] is not None: card(o, 47, ys[t], fl[t])
        if t == 4: spark(o, 50, 2, 1)
    h = (0, 1) if t in (0, 8) else ((0, -1) if t in (1, 7) else (0, 0))
    FLIP.append(add(compose({'hand': h, 'upper': (0, 1 if t in (0, 8) else 0)}, extra=ex)))
# ── 고유 대기 2: 카드 부채를 얼굴 곁으로 가져와 슬쩍 보고 눈웃음 → 반짝 ──
PEEK = []
for (h, e, g) in (((-1, 0), None, 0), ((-2, 1), None, 0), ((-3, 2), 'half', 0), ((-3, 2), 'closed', 1), ((-3, 2), 'closed', 2),
                  ((-3, 2), 'closed', 1), ((-2, 1), None, 0), ((0, 0), None, 0)):
    def ex(o, g=g, h=h):
        if g: spark(o, 48 + h[0], 11 + h[1], g)
    PEEK.append(add(compose({'hand': h}, eye=e, extra=ex)))

TABLE = {'idle': IDLE, 'blink': BLINK, 'run': RUN, 'stop': STOP, 'attack': ATTACK, 'operate': OPERATE, 'fly': FLY,
         'read': READ, 'die': DIE, 'flip': FLIP, 'peek': PEEK}
if __name__ == '__main__':
    import sys
    outp = sys.argv[1] if len(sys.argv) > 1 else 'gambler_hd.png'
    sheet = np.zeros((F, F * len(frames), 4), np.uint8)
    for i, f in enumerate(frames): sheet[:, i * F:(i + 1) * F] = f
    Image.fromarray(sheet).save(outp)
    json.dump(TABLE, open('table.json', 'w'))
    print(len(frames), TABLE)
    rows = list(TABLE)
    k = 3; W = max(len(TABLE[r]) for r in rows)
    rv = Image.new('RGBA', (W * F * k, len(rows) * F * k), (225, 225, 232, 255))
    for j, r in enumerate(rows):
        for i, fi in enumerate(TABLE[r]):
            rv.alpha_composite(Image.fromarray(frames[fi]).resize((F * k, F * k), Image.NEAREST), (i * F * k, j * F * k))
    rv.save('review.png')
    for n, fps in (('idle', 6), ('run', 10), ('attack', 8), ('die', 6), ('flip', 7), ('peek', 6)):
        ims = []
        for i in TABLE[n]:
            b = Image.new('RGBA', (F * 5, F * 5), (225, 225, 232, 255)); b.alpha_composite(Image.fromarray(frames[i]).resize((F * 5, F * 5), Image.NEAREST))
            ims.append(b.convert('P', palette=Image.ADAPTIVE))
        ims[0].save(f'g_{n}.gif', save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
