# 테이머 · 마법 기사 · 도박사 동작 (휨 지도 방식, deform.py). 프레임 순서는 HeroSprite 동작표 그대로
#   python3 motion.py tamer|magic_knight|gambler 출력.png
import sys, json
import numpy as np
sys.path.insert(0, '/home/claude/work/heroes3')
from deform import Body, put, spark, F, XX, YY
import make3

HERO = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/{HERO}_motion.png'
LINE = {'tamer': (30, 12, 10), 'magic_knight': (16, 10, 32), 'gambler': (10, 20, 16)}[HERO]
BASE = np.load(f'/home/claude/work/heroes3/base_{HERO}.npy')
A0 = BASE[..., 3] > 0
X, Y = XX.astype(int), YY.astype(int)
MIRROR = HERO == 'magic_knight'

def eyes_fn(name):
    skin = make3.skin_color(BASE[:, ::-1] if MIRROR else BASE, name)
    def f(img, state):
        if MIRROR:   # 눈 칸은 좌우 대칭 자리라 뒤집은 그림에서도 같은 칸
            return make3.draw_eyes(img, name, state, skin)
        return make3.draw_eyes(img, name, state, skin)
    return f

frames_table = {}
def scroll(o, w, P=((150, 120, 80), (214, 196, 160), (240, 228, 200)), glow=None, cx=33, cy=36):
    for y in range(cy, cy + 5):
        for x in range(cx - w, cx + 1 + w): put(o, x, y, P[1] if y in (cy, cy + 4) else (glow or P[2]))
    if w >= 3:
        for y in (cy + 1, cy + 2, cy + 3):
            for x in range(cx - 2, cx + 3, 2): put(o, x, y, P[0])

# ════════════════════ 테이머 ════════════════════
if HERO == 'tamer':
    r_, g_, b_ = [BASE[..., i].astype(int) for i in range(3)]
    CAPS = A0 & (b_ > r_ + 40) & (b_ > 120) & (X >= 38) & (Y >= 33) & (Y <= 41)
    regions = {
        'head': ((Y <= 29) & (X >= 15), 29, 29),
        'hand': ((X >= 38) & (X <= 46) & (Y >= 33) & (Y <= 41), 33, 33),
        'pack': ((X <= 21) & (Y >= 26) & (Y <= 45), 26, 26),
        'lantern': ((X >= 25) & (X <= 31) & (Y >= 43) & (Y <= 48), 43, 48),
        'coatL': ((X <= 22) & (Y >= 44), 44, 58), 'coatR': ((X >= 38) & (Y >= 43) & ~((X <= 46) & (Y <= 41)), 43, 58),
        'legL': ((X >= 22) & (X <= 29) & (Y >= 48), 47, 63), 'legR': ((X >= 30) & (X <= 38) & (Y >= 48), 47, 63),
    }
    B = Body(BASE, regions, eyes=eyes_fn('tamer'), hide=CAPS, line=LINE)
    CAP = [(20, 70, 140), (50, 150, 230), (120, 220, 255), (230, 252, 255)]
    SHELL = (60, 52, 58)
    def capsule(img, cx, cy, glow=1):
        for (dx, dy, c) in ((-1, -1, SHELL), (0, -1, SHELL), (1, -1, SHELL), (2, -1, SHELL),
                            (-1, 0, CAP[1]), (0, 0, CAP[3]), (1, 0, CAP[2]), (2, 0, CAP[1]),
                            (-1, 1, CAP[0]), (0, 1, CAP[1]), (1, 1, CAP[1]), (2, 1, CAP[0])):
            put(img, cx + dx, cy + dy, c)
        if glow >= 2:
            for (dx, dy) in ((-2, 0), (3, 0), (0, -2), (1, 2)): put(img, cx + dx, cy + dy, CAP[2], 150)
    def pulse(o, dx, dy, on):
        if on:
            x, y = B.at(dx, dy, 42, 38); put(o, x, y, CAP[3]); put(o, x - 1, y, CAP[2])
    TR = ('coatL', 'coatR', 'pack')
    IDLE, KW = B.idle(trail=('coatL', 'coatR'), extra=lambda o, dx, dy, t: pulse(o, dx, dy, t in (2, 3)))
    BLINK = B.blink(KW[5])
    RUN = B.walk(trail=('coatL', 'coatR'), swing={'hand': 1.0, 'lantern': -1.0, 'pack': 0.5})
    STOP = B.stop(trail=('coatL', 'coatR', 'lantern'))
    # 공격: 캡슐을 치켜들었다가(몸을 뒤로 젖힘) 앞으로 내리쳐(몸을 숙임) 번쩍
    ATTACK = []
    for (ln, hx, hy, fl) in ((-0.8, 0, -2, 0), (-1.5, -1, -5, 0), (-1.6, 0, -6, 1), (1.8, 3, 0, 2), (2.2, 3, 1, 3), (1.0, 1, 0, 1), (0, 0, 0, 0)):
        def ex(o, dx, dy, fl=fl):
            x, y = B.at(dx, dy, 42, 38)
            if fl == 1: put(o, x, y, CAP[3]); put(o, x + 1, y, CAP[2])
            if fl >= 2:
                spark(o, x + 4, y, 3 if fl == 3 else 2, CAP[2])
                if fl == 3:
                    for (ddx, ddy) in ((6, -2), (6, 2), (2, -3), (2, 3)): put(o, x + ddx, y + ddy, CAP[2], 170)
        ATTACK.append(B.frame(extra=ex, lean=ln, parts={'hand': (hx, hy), 'coatL': (-0.5 * ln, 0), 'coatR': (-0.5 * ln, 0)}))
    # 조작: 웅크려 캡슐을 바닥 쪽으로 내밀고 꼼지락
    OPERATE = []
    for i, (sq, hx, hy) in enumerate(((1.5, 0, 2), (3, 1, 4), (4, 1, 5), (4, 2, 5), (4, 1, 5))):
        def ex(o, dx, dy, i=i):
            pulse(o, dx, dy, i in (2, 4))
            if i in (2, 4):
                x, y = B.at(dx, dy, 44, 40); spark(o, x + 2, y + 1, 1, CAP[2])
        OPERATE.append(B.frame(extra=ex, lean=1.2, squash=sq, parts={'hand': (hx, hy), 'head': (0.5, 0)}))
    FLY = B.fly(trail=('coatL', 'coatR'))
    READ = [B.frame(extra=lambda o, dx, dy: scroll(o, 1), squash=1, parts={'hand': (0, 2)}),
            B.frame(eye='half', extra=lambda o, dx, dy: scroll(o, 3), squash=1.5, parts={'hand': (0, 2), 'head': (0, 0.5)}),
            B.frame(eye='half', extra=lambda o, dx, dy: scroll(o, 3), squash=2, parts={'hand': (0, 2), 'head': (0, 1)}),
            B.frame(extra=lambda o, dx, dy: scroll(o, 1), squash=1, parts={'hand': (0, 2)})]
    ROLL = [None, None, (44, 46), (47, 54), (50, 60), (53, 61), (55, 61), (56, 61)]
    DIE = B.die(trail=TR, extra=lambda o, dx, dy, k: capsule(o, *ROLL[k], glow=1 if k < 6 else 0) if ROLL[k] else None)
    TOSS = []
    ys = [None, 33, 27, 22, 20, 22, 27, 33, None, None]
    for t in range(10):
        def ex(o, dx, dy, t=t):
            if ys[t] is not None: capsule(o, 42, ys[t], glow=2 if t == 4 else 1)
            if t == 4: spark(o, 46, 17, 1, CAP[2])
        h = (0, 1) if t in (0, 8) else ((0, -2) if t in (1, 7) else (0, 0))
        TOSS.append(B.frame(extra=ex, hide=ys[t] is not None, bob=1 if t in (0, 8) else 0,
                            lean=-0.6 if 2 <= t <= 6 else 0, parts={'hand': h, 'head': (0, -0.6 if 2 <= t <= 6 else 0)}))
    PEEK = []
    for (h, e, g, ln) in (((0, -2), None, 0, 0.3), ((-1, -5), None, 0, 0.8), ((-2, -7), None, 1, 1.2), ((-2, -7), 'half', 1, 1.2),
                          ((-2, -7), 'closed', 2, 1.3), ((-2, -7), 'closed', 2, 1.3), ((-1, -4), None, 0, 0.6), ((0, 0), None, 0, 0)):
        def ex(o, dx, dy, g=g):
            pulse(o, dx, dy, g >= 1)
            if g >= 2:
                x, y = B.at(dx, dy, 42, 38); spark(o, x + 3, y - 2, 2, CAP[2])
        PEEK.append(B.frame(eye=e, extra=ex, lean=ln, parts={'hand': h, 'head': (0.6 if e else 0, 0)}))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE, toss=TOSS, peek=PEEK)
    N, COLS = 67, None

# ════════════════════ 도박사 ════════════════════
if HERO == 'gambler':
    CARDM = np.zeros((F, F), bool); make3.gambler_cards(BASE.copy(), CARDM)
    regions = {
        'head': ((Y <= 29) & ~CARDM, 29, 29),
        'hand': (CARDM | ((X >= 13) & (X <= 21) & (Y >= 33) & (Y <= 36)), 30, 30),
        'hairL': ((X <= 21) & (Y >= 24) & (Y <= 52) & ~CARDM, 24, 52),
        'hairR': ((X >= 42) & (Y >= 24) & (Y <= 48), 24, 48),
        'ribbon': ((X <= 24) & (Y <= 22), 4, 22),
        'coatL': ((X <= 22) & (Y >= 45), 45, 60), 'coatR': ((X >= 36) & (Y >= 45), 45, 60),
        'legL': ((X >= 22) & (X <= 28) & (Y >= 50), 48, 63), 'legR': ((X >= 29) & (X <= 35) & (Y >= 50), 48, 63),
    }
    B = Body(BASE, regions, eyes=eyes_fn('gambler'), hide=CARDM, line=LINE)
    CE = (40, 34, 48); CF = (236, 234, 240); CG = (70, 160, 76); GOLD = (232, 196, 110)
    def card(img, cx, cy, flip=0):
        if flip == 1:
            for j in range(5): put(img, cx, cy - 2 + j, CF if j % 2 else CE)
            return
        for j in range(5):
            for i in range(3):
                e = i in (0, 2) or j in (0, 4)
                put(img, cx - 1 + i, cy - 2 + j, (GOLD if flip == 2 else CE) if e else ((40, 96, 58) if flip == 2 else CF))
        put(img, cx, cy, CG if flip != 2 else GOLD)
    TR = ('hairL', 'hairR', 'coatL', 'coatR', 'ribbon')
    IDLE, KW = B.idle(trail=TR)
    BLINK = B.blink(KW[5])
    RUN = B.walk(trail=TR, swing={'hand': 0.6})
    STOP = B.stop(trail=TR)
    ATTACK = []
    for (ln, hx, hy, cd) in ((-0.8, -1, -1, None), (-1.6, -2, -2, None), (1.2, 2, 1, (46, 33, 0)), (1.8, 3, 2, (53, 32, 0)),
                             (1.2, 2, 1, (60, 31, 1)), (0.5, 1, 0, None), (0, 0, 0, None)):
        def ex(o, dx, dy, cd=cd):
            if cd:
                card(o, *cd)
                for d in (3, 5, 7): put(o, cd[0] - d, cd[1], (255, 250, 236), 200 - d * 20)
        ATTACK.append(B.frame(extra=ex, lean=ln, parts={'hand': (hx, hy), **{n: (-0.6 * ln, 0) for n in TR}}))
    OPERATE = []
    for i, (hx, hy) in enumerate(((1, 1), (2, 2), (2, 1), (3, 2), (2, 1))):
        def ex(o, dx, dy, i=i):
            if i in (2, 4):
                x, y = B.at(dx, dy, 17, 29); spark(o, x, y - 1, 1, GOLD)
        OPERATE.append(B.frame(extra=ex, lean=0.8, squash=1.5, parts={'hand': (hx, hy)}))
    FLY = B.fly(trail=TR)
    READ = [B.frame(hide=True, extra=lambda o, dx, dy: scroll(o, 1), squash=1),
            B.frame(hide=True, eye='half', extra=lambda o, dx, dy: scroll(o, 3), squash=1.5, parts={'head': (0, 0.5)}),
            B.frame(hide=True, eye='half', extra=lambda o, dx, dy: scroll(o, 3), squash=2, parts={'head': (0, 1)}),
            B.frame(hide=True, extra=lambda o, dx, dy: scroll(o, 1), squash=1)]
    SCAT = [[], [], [(16, 34, 1), (22, 36, 0)], [(12, 44, 0), (24, 48, 1), (40, 50, 2)], [(10, 54, 2), (25, 58, 0), (44, 57, 1)],
            [(9, 60, 2), (26, 61, 0), (46, 60, 2)], [(9, 60, 2), (26, 61, 0), (46, 60, 2)]]
    DIE = B.die(trail=TR, n=7, extra=lambda o, dx, dy, k: [card(o, *c) for c in SCAT[k]])
    FLIP = []
    ys = [None, 22, 17, 13, 11, 13, 17, 22, None, None]
    fl = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0]
    for t in range(10):
        def ex(o, dx, dy, t=t):
            if ys[t] is not None: card(o, 15, ys[t], fl[t])
            if t == 4: spark(o, 18, 8, 1, GOLD)
        h = (0, 1) if t in (0, 8) else ((0, -2) if t in (1, 7) else (0, 0))
        FLIP.append(B.frame(extra=ex, bob=1 if t in (0, 8) else 0, lean=-0.5 if 2 <= t <= 6 else 0, parts={'hand': h}))
    PEEK = []
    for (h, e, g, ln) in (((1, 0), None, 0, 0.2), ((2, -1), None, 0, 0.5), ((3, -1), 'half', 0, 0.8), ((3, -1), 'closed', 1, 0.9),
                          ((3, -1), 'closed', 2, 0.9), ((3, -1), 'closed', 1, 0.9), ((2, -1), None, 0, 0.5), ((0, 0), None, 0, 0)):
        def ex(o, dx, dy, g=g):
            if g:
                x, y = B.at(dx, dy, 13, 25); spark(o, x, y, g, GOLD)
        PEEK.append(B.frame(eye=e, extra=ex, lean=ln, parts={'hand': h, 'head': (0, 0.6 if e else 0)}))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE, flip=FLIP, peek=PEEK)
    N, COLS = 66, None

# ════════════════════ 마법 기사 (그림이 오른쪽을 보게 뒤집혀 있음) ════════════════════
if HERO == 'magic_knight':
    regions = {
        'head': (Y <= 30, 30, 30),
        'hairL': ((X <= 24) & (Y >= 14) & (Y <= 32), 14, 32), 'hairR': ((X >= 40) & (Y >= 14) & (Y <= 32), 14, 32),
        'coatL': ((X <= 22) & (Y >= 40), 40, 58), 'coatR': ((X >= 39) & (Y >= 40), 40, 58),
        'legL': ((X >= 17) & (X <= 26) & (Y >= 50), 48, 63), 'legR': ((X >= 29) & (X <= 38) & (Y >= 50), 48, 63),
    }
    B = Body(BASE, regions, eyes=eyes_fn('magic_knight'), line=LINE)
    E = [(44, 30, 104), (88, 72, 200), (150, 132, 250), (222, 214, 255)]
    PINK = [(176, 60, 120), (236, 110, 168), (255, 176, 214)]
    def orb(img, cx, cy, t=0, size=2):
        if size <= 0: return
        if size == 1:
            put(img, cx, cy, E[2]); put(img, cx + 1, cy, E[1]); put(img, cx, cy + 1, E[1]); put(img, cx + 1, cy + 1, E[0]); return
        r = size
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = dx * dx + dy * dy
                if d > r * r + 0.5: continue
                c = E[3] if (dx, dy) == (-1, -1) else (E[2] if dx + dy < -1 else (E[1] if d < r * r - 1 else E[0]))
                put(img, cx + dx, cy + dy, c)
        fx = [0, 1, 0, -1][t % 4]
        put(img, cx + fx, cy - r - 1, E[2]); put(img, cx + fx + (1 if t % 2 else -1), cy - r - 2, E[1], 170)
        put(img, cx - fx + 1, cy - r - 1, E[1], 200)
    def motes(img, pts, c=None):
        for (x, y) in pts: put(img, x, y, c or E[3])
    def line(img, x0, y0, x1, y1, c, a=255):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            put(img, x0 + (x1 - x0) * i / max(1, n - 1), y0 + (y1 - y0) * i / max(1, n - 1), c, a)
    def blade(img, x0, y0, x1, y1):
        line(img, x0, y0 + 1, x1, y1 + 1, E[1]); line(img, x0, y0, x1, y1, E[3]); put(img, x1, y1, (255, 255, 255))
    def heart(img, cx, cy, s=1):
        pat = ['.#.#.', '#####', '.###.', '..#..'] if s else ['#.#', '###', '.#.']
        for j, r in enumerate(pat):
            for i, ch in enumerate(r):
                if ch == '#': put(img, cx - len(r) // 2 + i, cy - 1 + j, PINK[2] if (i + j) < 2 else PINK[1])
    def ears(img, dy=0, droop=0, sh=0):
        for (bx, side) in ((26, -1), (37, 1)):
            for j in range(4):
                for i in range(j + 1):
                    x = bx + sh + (i if side > 0 else -i) + (droop * side if j < 2 else 0)
                    put(img, x, 6 + j + dy + (droop if j < 2 else 0), E[2] if i == 0 else E[1])
            put(img, bx + sh + side, 8 + dy, PINK[2])
    def blush(img, level):
        if level <= 0: return
        k = {1: 0.0, 2: 0.25, 3: 0.5}[level]
        for y in range(21, 31):
            for x in range(24, 41):
                if img[y, x, 3] == 0: continue
                c = img[y, x, :3].astype(int)
                if c.mean() > 185 and c[0] > 200 and k > 0:
                    img[y, x, :3] = (c + (np.array((255, 130, 165)) - c) * k).astype(np.uint8)
        for (x, y) in ((26, 27), (27, 27), (37, 27), (38, 27)): put(img, x, y, PINK[1] if level < 3 else PINK[0])
    def sweat(img, x, y):
        put(img, x, y, (180, 220, 255)); put(img, x, y + 1, (120, 180, 240)); put(img, x - 1, y + 1, (200, 236, 255))
    def steam(img, t):
        for (x, y) in ((22, 7), (21, 5), (41, 6), (43, 4), (32, 3))[: 2 + t % 3]:
            put(img, x + (t % 2), y - (t % 2), (236, 236, 244), 190)
    OX, OY = 48, 36
    TR = ('hairL', 'hairR', 'coatL', 'coatR')
    IDLE, KW = B.idle(trail=TR, extra=lambda o, dx, dy, t: orb(o, OX, OY + (1 if t in (2, 3, 4) else 0), t))
    BLINK = B.blink(KW[5], extra=lambda o, dx, dy: orb(o, OX, OY + 1, 1))
    RUN = B.walk(trail=TR, extra=lambda o, dx, dy, t: (orb(o, OX - 1, OY - (t % 2), t), motes(o, [(OX - 5 - (t % 3), OY + 2), (OX - 7, OY - 1 + (t % 2))], E[2])))
    STOP = B.stop(trail=TR, extra=lambda o, dx, dy: orb(o, OX, OY, 0))
    def atk(i):
        def ex(o, dx, dy):
            if i == 0: orb(o, 45, 40, 1, 2); motes(o, [(48, 37), (47, 43)])
            elif i == 1: blade(o, 44, 42, 46, 30); orb(o, 44, 42, 0, 1)
            elif i == 2: blade(o, 43, 40, 49, 22); spark(o, 49, 21, 2, E[2])
            elif i == 3:
                for k, (x, y) in enumerate(((49, 22), (54, 26), (57, 32))): line(o, 43, 40, x, y, E[1], 90 + 40 * k)
                blade(o, 43, 40, 58, 36)
            elif i == 4:
                for k, (x, y) in enumerate(((50, 23), (56, 29), (59, 36), (58, 42))): line(o, 44, 41, x, y, E[2], 70 + 35 * k)
                blade(o, 44, 41, 57, 48)
            elif i == 5: blade(o, 44, 42, 54, 52); spark(o, 55, 53, 3, E[2])
            elif i == 6: motes(o, [(46, 44), (49, 47), (52, 50), (50, 44), (54, 47)], E[2]); motes(o, [(47, 41), (51, 45)])
            elif i == 7: motes(o, [(47, 39), (49, 41), (51, 38)], E[2]); orb(o, OX - 1, OY + 2, 0, 1)
            else: orb(o, OX, OY, 1)
        return ex
    ALN = [0, -0.8, -1.5, 1.2, 2.2, 2.0, 1.0, 0.3, 0]
    ATTACK = [B.frame(extra=atk(i), lean=ALN[i], bob=1 if i in (4, 5) else 0, parts={n: (-0.6 * ALN[i], 0) for n in TR}) for i in range(9)]
    OPERATE = []
    for i, (sq, ox, oy) in enumerate(((1.5, 47, 40), (3, 46, 46), (4.5, 45, 52), (4.5, 45, 54), (3, 46, 48), (0, OX, OY))):
        def ex(o, dx, dy, i=i, ox=ox, oy=oy):
            orb(o, ox, oy, i, 2 if i in (0, 5) else 1)
            if i == 3: spark(o, 46, 57, 2, E[2]); motes(o, [(42, 58), (50, 57)])
        OPERATE.append(B.frame(extra=ex, lean=1.5 if sq > 2 else 0.5, squash=sq))
    FLY = B.fly(trail=TR, extra=lambda o, dx, dy: orb(o, OX, OY - 2, 2))
    P = [(130, 110, 200), (214, 206, 246), (244, 240, 255)]
    READ = [B.frame(extra=lambda o, dx, dy: (orb(o, 38, 38, 0, 2), motes(o, [(42, 36)]))),
            B.frame(extra=lambda o, dx, dy: scroll(o, 1, P), squash=1),
            B.frame(eye='half', extra=lambda o, dx, dy: scroll(o, 3, P), squash=1.5, parts={'head': (0, 0.5)}),
            B.frame(eye='half', extra=lambda o, dx, dy: scroll(o, 3, P), squash=2, parts={'head': (0, 1)}),
            B.frame(extra=lambda o, dx, dy: (scroll(o, 3, P, glow=E[3]), spark(o, 40, 35, 2, E[2])), squash=1),
            B.frame(extra=lambda o, dx, dy: (motes(o, [(36, 38), (40, 37), (44, 36)], E[2]), orb(o, OX, OY, 0, 1)))]
    def die_ex(o, dx, dy, k):
        if k < 3: orb(o, OX + k, OY + 3 * k, k, 2 if k < 2 else 1)
        elif k < 6: motes(o, [(OX + k, OY + 8 + k), (OX + 3, OY + 12 + k), (OX - 2, OY + 10 + k)][: 6 - k], E[2])
    DIE = B.die(trail=TR, extra=die_ex)
    KNEAD = []
    seq = [(OX, OY, 2), (44, 39, 2), (39, 41, 2), (34, 42, 2), (33, 42, 3), (33, 43, 3), (33, 42, 3), (35, 42, 2), (41, 40, 2), (OX, OY, 2)]
    for i, (x, y, s) in enumerate(seq):
        def ex(o, dx, dy, i=i, x=x, y=y, s=s):
            orb(o, x, y, i, s)
            if i == 5:
                for (ddx, ddy) in ((-4, 0), (4, 0), (-3, -2), (3, -2)): put(o, x + ddx, y + ddy, E[1])
            if i == 6: spark(o, x + 3, y - 3, 2, E[2])
        KNEAD.append(B.frame(eye='half' if i == 6 else None, extra=ex, lean=0.6 if 3 <= i <= 7 else 0,
                             squash=1 if 3 <= i <= 7 else 0, parts={'head': (0, 0.6 if 3 <= i <= 7 else 0)}))
    SALUTE = []
    for i in range(10):
        def ex(o, dx, dy, i=i):
            if i == 0: orb(o, OX, OY, 0, 2)
            elif i == 1: orb(o, 40, 38, 1, 2)
            elif i == 2: blade(o, 39, 40, 39, 30); orb(o, 39, 41, 0, 1)
            elif 3 <= i <= 6:
                blade(o, 41, 40, 41, 14)
                if i == 4: spark(o, 41, 13, 3, E[2])
                if i == 5: spark(o, 41, 13, 2, E[2])
            elif i == 7: blade(o, 40, 41, 48, 48)
            elif i == 8: motes(o, [(44, 44), (47, 41), (49, 38)], E[2]); orb(o, OX - 1, OY + 1, 0, 1)
            else: orb(o, OX, OY, 0, 2)
        SALUTE.append(B.frame(eye='half' if i in (4, 5) else None, extra=ex, lean=0.8 if 3 <= i <= 6 else 0,
                              parts={'head': (0.3, 0.8)} if 3 <= i <= 6 else {}))
    CUTE = []
    def cute(eye=None, ex=None, flip=False, **kw):
        CUTE.append(B.frame(eye=eye, extra=(lambda o, dx, dy: ex(o)) if ex else None, flip=flip, **kw))
    cute(ex=lambda o: orb(o, OX, OY, 0, 2))
    cute(flip=True, ex=lambda o: orb(o, OX, OY, 1, 2), lean=0.8)
    cute(flip=True, eye='half', ex=lambda o: orb(o, OX, OY, 2, 2), lean=1.0)
    cute(ex=lambda o: orb(o, 44, 32, 3, 2))
    cute(ex=lambda o: heart(o, 44, 30))
    cute(eye='closed', ex=lambda o: heart(o, 44, 28), shift=(0, -2), squash=-0.5, parts={'coatL': (0, 1), 'coatR': (0, 1)})
    cute(eye='closed', ex=lambda o: heart(o, 44, 30), squash=1.5)
    cute(eye='closed', ex=lambda o: heart(o, 44, 28), shift=(0, -2), squash=-0.5, parts={'coatL': (0, 1), 'coatR': (0, 1)})
    cute(ex=lambda o: (heart(o, 36, 18, 0), heart(o, 30, 18, 0)))
    cute(ex=lambda o: ears(o))
    cute(eye='closed', ex=lambda o: (ears(o, 0, 0, 1), heart(o, 41, 27, 0)), lean=1.5)
    cute(eye='closed', ex=lambda o: (ears(o, -1, 0, -1), heart(o, 41, 27, 0)), lean=-1.5)
    cute(eye='closed', ex=lambda o: (ears(o, 0, 0, 1), heart(o, 41, 27, 0)), lean=1.5)
    cute(ex=lambda o: ears(o))
    cute(ex=lambda o: (ears(o), blush(o, 1)))
    cute(ex=lambda o: (ears(o, 0, 1), blush(o, 2), sweat(o, 41, 18)), squash=1)
    cute(ex=lambda o: (ears(o, 1, 1, 1), blush(o, 3), sweat(o, 42, 19), steam(o, 0)), squash=1, shift=(1, 0))
    cute(ex=lambda o: (ears(o, 1, 1, -1), blush(o, 3), sweat(o, 41, 21), steam(o, 1)), squash=1, shift=(-1, 0))
    cute(eye='closed', ex=lambda o: (ears(o, 1, 1, 1), blush(o, 3), steam(o, 2)), squash=1, shift=(1, 0))
    cute(eye='closed', ex=lambda o: (blush(o, 3), motes(o, [(24, 6), (27, 4), (37, 5), (40, 7), (32, 3)], E[2]), spark(o, 26, 8, 1, E[2]), spark(o, 38, 8, 1, E[2])))
    cute(ex=lambda o: (blush(o, 2), orb(o, OX, OY, 0, 1)), flip=True, lean=1.0)
    cute(ex=lambda o: (blush(o, 1), orb(o, OX, OY, 1, 2)), flip=True, lean=0.5)
    cute(eye='half', ex=lambda o: orb(o, OX, OY, 2, 2))
    cute(ex=lambda o: orb(o, OX, OY, 3, 2))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE,
                 knead=KNEAD, salute=SALUTE, cute=CUTE)
    N, COLS = 98, 32

order = sum(TABLE.values(), [])
assert order == list(range(N)), (len(order), order[:20])
B.sheet(COLS).save(OUT)
print(HERO, len(B.frames))
