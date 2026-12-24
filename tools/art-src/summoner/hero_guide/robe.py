# 소환사 영웅 도트 (12-25, 사용자가 GPT로 뽑아 준 검은 후드 로브 그림 summoner_src.png) → sprites/summoner_robe_hd.png (64x64칸, 32칸씩 석 줄)
#  그림의 칸을 줄이지 않고 하나씩 그대로 도트로 쓰고(grid.py, 31x47칸), 겹(두건·두건 끝·몸통과 치맛자락·두 소매·눈)으로 나눠 움직임. 게임에서 0.375배(HeroClass.hdScale)
#  python3 robe.py [write]   (write 없으면 확인용만: /home/claude/work/sumhero/) — 동작 차례는 HeroSprite.SUMMONER 표와 맞출 것
import os, sys, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'gpt_legends'))
import grid
OUT = os.path.join(HERE, '../../../../core/src/main/assets/sprites/summoner_robe_hd.png'); WORK = '/home/claude/work/sumhero'
N = 64; OX, OY = 16, 17; COLS = 32
P = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in dict(K='110f16', A='221f2a', B='2e2a38', C='494656', D='625f6b', E='7d7b86', F='a5a3ae', G='dedee0',
     n='0e1f8a', b='1848b8', m='2a74e6', l='61ccff', w='e2f6ff', p='c9b48c', q='efe2bf', r='8a7350', y='ffc95a').items()}
E = lambda: np.zeros((N, N, 4), np.uint8)
sn = lambda t: math.sin(2 * math.pi * t)

# ── 칸 읽기: 가까운 빛깔끼리 묶고, 반 칸으로 잘린 브로치 오른쪽 테만 채움
def read():
    o, *_ = grid.native(os.path.join(HERE, 'summoner_src.png')); keys = 'KABCDEFGnbml'; pal = np.array([P[k] for k in keys], float)
    for y, x in zip(*np.where(o[..., 3] > 0)): o[y, x, :3] = pal[((pal - o[y, x, :3]) ** 2 * (.3, .59, .25)).sum(1).argmin()]
    for (x, y), k in {(21, 21): 'F', (21, 22): 'E', (19, 21): 'b', (20, 21): 'm', (19, 22): 'n', (20, 22): 'b'}.items(): o[y, x] = P[k] + (255,)
    for x, y in EYES: o[y, x] = P['K'] + (255,)
    c = E(); c[OY:OY + o.shape[0], OX:OX + o.shape[1]] = o; return c
EYES = [(17, 13), (18, 13), (17, 14), (18, 14), (22, 13), (22, 14)]

def cut(c, fn):
    out = E()
    for y in range(47):
        for x in range(31):
            if c[y + OY, x + OX, 3] and fn(x, y): out[y + OY, x + OX] = c[y + OY, x + OX]
    return out
def put(l, x, y, k, a=255):
    x, y = int(round(x)) + OX, int(round(y)) + OY
    if not (0 <= x < N and 0 <= y < N) or a <= 0: return
    if a >= 255 or not l[y, x, 3]: l[y, x] = P[k] + (int(a),)
    else: q = a / 255; l[y, x, :3] = (np.array(P[k]) * q + l[y, x, :3] * (1 - q)).astype(np.uint8)
def over(a, *ls):
    out = a.copy()
    for b in ls:
        full = b[..., 3] == 255; out[full] = b[full]; m = (b[..., 3] > 0) & ~full; empty = m & (out[..., 3] == 0); out[empty] = b[empty]; m &= ~empty
        q = b[m][:, 3:4] / 255.; out[m, :3] = (b[m][:, :3] * q + out[m][:, :3] * (1 - q)).astype(np.uint8)
    return out
def shift(a, dx, dy):
    dx, dy = int(round(dx)), int(round(dy)); out = E()
    out[max(0, dy):min(N, N + dy), max(0, dx):min(N, N + dx)] = a[max(0, -dy):min(N, N - dy), max(0, -dx):min(N, N - dx)]; return out
def up2(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); key = p.astype(np.uint32); key = (key[..., 0] << 24) | (key[..., 1] << 16) | (key[..., 2] << 8) | key[..., 3]
    c = key[1:-1, 1:-1]; u = key[:-2, 1:-1]; d = key[2:, 1:-1]; l = key[1:-1, :-2]; r = key[1:-1, 2:]; ok = (u != d) & (l != r)
    U, D, L, R = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; h, w = c.shape; o = np.zeros((h * 2, w * 2, 4), np.uint8); f = lambda m, s: np.where((m & ok)[..., None], s, a)
    o[::2, ::2] = f(l == u, L); o[::2, 1::2] = f(u == r, R); o[1::2, ::2] = f(l == d, L); o[1::2, 1::2] = f(d == r, R); return o
_u = {}
def rot(l, px, py, ang):
    """RotSprite식 돌리기 (그림 칸 좌표 px,py 축, 양수 = 시계 방향)"""
    if abs(ang) < .5: return l
    k = l.tobytes()
    if k not in _u: _u[k] = up2(up2(up2(l)))
    b = _u[k]; a = math.radians(-ang); ca, sa = math.cos(a), math.sin(a); yy, xx = np.mgrid[0:N, 0:N].astype(float); px += OX; py += OY; dx, dy = xx - px, yy - py
    sx = np.floor((px + dx * ca - dy * sa + .5) * 8).astype(int); sy = np.floor((py + dx * sa + dy * ca + .5) * 8).astype(int)
    ok = (sx >= 0) & (sx < N * 8) & (sy >= 0) & (sy < N * 8); out = E(); out[ok] = b[sy[ok], sx[ok]]; return out

SRC = read()
is_tail = lambda x, y: x <= 8 and 4 <= y <= 14 and not (x >= 5 and y >= 12)
is_sl = lambda x, y: 24 <= y <= 35 and x <= (11 if y <= 27 else 13)
is_sr = lambda x, y: (25 <= y <= 35 and x >= 24) or (y == 36 and x >= 27)
TAIL = cut(SRC, is_tail); HOOD = cut(SRC, lambda x, y: y <= 19 and not is_tail(x, y)); SL = cut(SRC, is_sl); SR = cut(SRC, is_sr)
BODY = cut(SRC, lambda x, y: y >= 20 and not is_sl(x, y) and not is_sr(x, y))
for x in range(5, 9):                                    # 두건 끝이 들릴 때 드러나는 자리
    for y in (9, 10, 11): put(HOOD, x, y, 'K' if x == 5 or y == 11 else 'A')
for y in range(16, 21):                                  # 두건이 움직일 때 보이는 목
    for x in range(9, 24):
        if not BODY[y + OY, x + OX, 3]: put(BODY, x, y, 'K')
for y in range(24, 37):                                  # 소매 뒤의 몸통
    lx, rx = 8 - (y - 22) * 4 / 15, 24 + (y - 22) * 3 / 15
    for x in range(31):
        if BODY[y + OY, x + OX, 3]: continue
        if lx - .5 <= x < 14: put(BODY, x, y, 'K' if x < lx + 1 else ('B' if (x + y // 5) % 5 < 2 else 'A'))
        elif 24 <= x <= rx + .5: put(BODY, x, y, 'K' if x > rx - .6 else 'A')

# ── 겹 움직임
def tail(t, amp, lift, dx=0):
    out = E()
    for x in range(OX, OX + 9):
        d = (OX + 8 - x) / 8.; out[:, x] = np.roll(TAIL[:, x], int(round(d * (amp * sn(t - .22 * d) - lift))), axis=0)
    return shift(out, dx, 0) if dx else out
def skirt(l, t, amp, trail, flutter=0, flare=0):
    out = E(); top = OY + 29
    for y in range(N):
        d = max(0, y - top) / 17.; out[y] = np.roll(l[y], int(round(trail * d ** 1.4 + amp * d * sn(t - .55 * d))), axis=0)
    if flutter:                                         # 밑단이 물결치며 들림
        q = out.copy()
        for x in range(N):
            k = int(round(flutter * max(0, sn(t * 1 + x / 15.))))
            if k: a = OY + 36; q[a:N - k, x] = out[a + k:N, x]; q[N - k:, x] = 0
        out = q
    return out
def eyes(hx, hy, dx=0, dy=0, st='open'):
    l = E(); x, y = hx + dx, hy + dy
    if st == 'off': return l
    if st == 'open': pts = [(17, 13, 'l'), (18, 13, 'l'), (17, 14, 'l'), (18, 14, 'l'), (22, 13, 'm'), (22, 14, 'm')]
    elif st == 'bright': pts = [(17, 13, 'w'), (18, 13, 'l'), (17, 14, 'l'), (18, 14, 'l'), (22, 13, 'l'), (22, 14, 'm')]
    elif st == 'wide': pts = [(17, 12, 'l'), (18, 12, 'l'), (17, 13, 'w'), (18, 13, 'w'), (17, 14, 'l'), (18, 14, 'l'), (22, 12, 'm'), (22, 13, 'l'), (22, 14, 'm')]
    elif st == 'half': pts = [(17, 14, 'l'), (18, 14, 'l'), (22, 14, 'm')]
    elif st == 'smile': pts = [(16, 14, 'l'), (17, 13, 'l'), (18, 14, 'l'), (21, 14, 'm'), (22, 13, 'm'), (23, 14, 'm')]
    elif st == 'dim': pts = [(17, 14, 'b'), (18, 14, 'b'), (22, 14, 'n')]
    else: pts = [(17, 14, 'n'), (18, 14, 'n'), (22, 14, 'n')]   # closed
    for a, b, k in pts: put(l, a + x, b + y, k)
    return l
def frame(t=0, hx=0, hy=0, ha=0, tamp=1, tlift=0, tdx=0, by=0, bx=0, sl=(0, 0, 0), sr=(0, 0, 0), amp=1, trail=0, flutter=0, ex=0, ey=0, eye='open', back=None, mid=None, front=None, lift=0, rows=None):
    body = shift(skirt(BODY, t, amp, trail, flutter), bx, by)
    a = shift(rot(SL, 9, 24, sl[2]), sl[0] + bx, sl[1] + by); b = shift(rot(SR, 24, 25, sr[2]), sr[0] + bx, sr[1] + by)
    hood = over(tail(t, tamp, tlift, tdx), HOOD, eyes(0, 0, ex, ey, eye)); hood = shift(rot(hood, 16, 18, ha), hx + bx, hy + by)
    l = over(back if back is not None else E(), body, *([mid] if mid is not None else []), a, b, hood); l = shift(l, 0, -lift)
    if lift and back is not None: l = over(back, l)
    return over(l, front) if front is not None else l

# ── 덧그림: 푸른 빛
def orb(l, x, y, r=1, a=1.):
    for dx, dy in ((0, 0),) + (((1, 0), (0, 1), (-1, 0), (0, -1)) if r >= 1 else ()): put(l, x + dx, y + dy, 'w' if (dx, dy) == (0, 0) else 'l', 255 * a)
    if r >= 2:
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1), (2, 0), (-2, 0), (0, 2), (0, -2)): put(l, x + dx, y + dy, 'm', 200 * a)
    if r >= 3:
        for k in range(16): put(l, x + 3.2 * math.cos(k * math.pi / 8), y + 3.2 * math.sin(k * math.pi / 8), 'm', 90 * a)
def ring(l, x, y, rx, ry, ks, a=1., a0=0, a1=360, gap=0):
    n = int(6 * max(rx, ry)) + 8; seen = set()
    for i in range(n):
        d = a0 + (a1 - a0) * i / n
        if gap and int(d / gap) % 3 == 2: continue
        c = (int(round(x + rx * math.cos(math.radians(d)))), int(round(y + ry * math.sin(math.radians(d)))))
        if c not in seen: seen.add(c); put(l, c[0], c[1], ks[int(i * len(ks) / n) % len(ks)], 255 * a)
def spark(l, x, y, r, a=1.):
    for i in range(r + 1):
        k = 'w' if i < r * .5 else ('l' if i < r else 'm')
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)): put(l, x + dx, y + dy, k, 255 * a)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): put(l, x + dx, y + dy, 'l', 220 * a)
def scroll(l, x, y, w):
    for i in range(w):
        for j in range(9):
            k = 'q' if 0 < j < 8 else 'r'
            if i in (0, w - 1): k = 'r'
            elif i in (1, w - 2): k = 'p'
            elif j in (2, 4, 6) and 3 <= i <= w - 4 and (i + j) % 4: k = 'r'
            put(l, x - w // 2 + i, y + j + (1 if i in (0, 1, w - 1, w - 2) else 0), k)

# ── 동작
def build():
    F = []; idx = {}
    def add(name, fs): idx[name] = list(range(len(F), len(F) + len(fs))); F.extend(fs)
    st = lambda i: dict(t=i / 8., hy=(0, 0, 0, 1, 1, 1, 1, 0)[i], sl=(0, (0, 0, 0, 0, 1, 1, 1, 1)[i], 0), sr=(0, (0, 0, 0, 0, 1, 1, 1, 1)[i], 0), tamp=1, amp=1)
    add('idle', [frame(**st(i)) for i in range(8)]); add('blink', [frame(**dict(st(5), eye=e)) for e in ('half', 'closed', 'half')])
    # 걷기: 발소리 없이 미끄러지듯, 앞으로 살짝 기울고 자락과 두건 끝이 뒤로 흐름
    add('walk', [frame(t=i / 8., hx=2, hy=(0, 0, -1, -1, 0, 0, -1, -1)[i], by=(0, -1, -1, 0, 0, -1, -1, 0)[i], tamp=1.4, tlift=3, tdx=0, trail=-3, amp=1.6, flutter=1.6,
        sl=(-1, 0, 8 + 7 * sn(i / 8.)), sr=(0, 0, 10 - 8 * sn(i / 8.)), ex=1) for i in range(8)])
    add('stop', [frame(t=.1, hx=1, hy=0, tamp=0, tlift=1, trail=1, amp=0, sl=(0, 0, -4), sr=(0, 0, -4)), frame(t=.2, hx=1, hy=1, tamp=0, tlift=-2, trail=2, amp=0, sl=(0, 0, -7), sr=(0, 0, -6)),
        frame(t=.3, hy=1, tamp=0, tlift=-1, trail=1, amp=0, sl=(0, 0, -3)), frame(t=0, tamp=0, trail=0, amp=0)])
    # 공격: 앞 소매를 들어 손끝(소매 끝)에서 푸른 빛을 터뜨림
    def at(i):
        A = [dict(hx=-1, hy=1, sr=(0, 0, 16), sl=(0, 0, 6), eye='half', tlift=-1), dict(hx=-1, hy=0, sr=(0, 0, -36), sl=(0, 0, 10), eye='open'), dict(hx=1, hy=0, sr=(0, -1, -78), sl=(0, 0, 14), trail=-1, eye='bright', tlift=1),
             dict(hx=2, hy=0, bx=1, sr=(1, -1, -90), sl=(-1, 0, 18), trail=-2, eye='wide', tlift=2, flutter=1.2), dict(hx=2, hy=0, bx=1, sr=(2, -1, -88), sl=(-1, 0, 18), trail=-2, eye='bright', tlift=3, flutter=1.6),
             dict(hx=1, hy=0, bx=1, sr=(1, -1, -84), sl=(0, 0, 12), trail=-1, eye='open', tlift=2, flutter=1), dict(hx=1, hy=1, sr=(0, 0, -44), sl=(0, 0, 5), tlift=0), dict(hy=1, sr=(0, 0, -10), sl=(0, 0, 0), tlift=-1)][i]
        f = E(); cx, cy = 40, 23
        if i == 2: orb(f, 36, 24, 1)
        if i == 3: spark(f, cx, cy, 5); ring(f, cx, cy, 3, 4, 'll')
        if i == 4: ring(f, cx + 1, cy, 4, 7, 'wlml'); spark(f, cx + 1, cy, 3); [put(f, cx + 5 + k, cy - 5 + 5 * k, 'l') for k in range(3)]
        if i == 5: ring(f, cx + 2, cy, 5, 9, 'lmb', .55, gap=20); [put(f, cx + 7, cy + d, 'm', 170) for d in (-6, 0, 6)]
        return frame(t=i / 8., amp=.6, tamp=.5, front=f, **A)
    add('attack', [at(i) for i in range(8)])
    # 조작: 고개를 숙이고 두 소매를 앞에 모아 빛을 비춤
    def op(i):
        f = E(); r = (0, 0, 1, 2, 1, 2)[i]
        if i >= 1: orb(f, 19, 33 - (i > 1), r, .95)
        k = (.4, .8, 1, 1, 1, 1)[i]; return frame(t=i / 6., hx=k, hy=1 + k, ey=1, sl=(2 * k, 0, -26 * k), sr=(-2 * k, 0, 24 * k), amp=.6, tamp=.6, front=f, eye='open' if i < 3 else 'bright')
    add('operate', [op(i) for i in range(6)])
    add('fly', [frame(t=i / 4., lift=(3, 4, 4, 3)[i], tamp=1.5, tlift=2, amp=2, flutter=2.6, sl=(0, 0, 16), sr=(0, 0, -16)) for i in range(4)])
    # 읽기: 두루마리를 펼쳐 들고 눈이 줄을 따라감
    def rd(i):
        w = (5, 11, 17, 17, 17, 17)[i]; f = E(); scroll(f, 19, 25, w); k = min(1, .4 + i * .3)
        return frame(t=i / 6., hx=0, hy=1, ey=1, ex=(0, 0, -1, 0, 1, 0)[i], amp=.6, tamp=.6, mid=f, sl=(-1 + 1 * k, 0, -16 * k), sr=(1, 0, 8 * k))
    add('read', [rd(i) for i in range(6)])
    # 쓰러짐: 눈빛이 꺼지고 로브가 속이 빈 옷처럼 제자리에 무너져 내림. 푸른 빛 한 줄기만 두건에서 빠져나감
    def die(i):
        if i == 0: return frame(hx=-1, hy=0, eye='wide', sl=(0, -1, 12), sr=(0, -1, -14), tlift=2, amp=0)
        if i == 1: return frame(hx=-1, hy=1, eye='dim', sl=(0, 0, 5), sr=(0, 0, -4), tlift=0, amp=0)
        k = i - 2; keep = (24, 19, 14, 10, 7, 7, 7, 7)[k]; tilt = (0, -4, -8, -14, -20, -22, -22, -22)[k]; hk = (20, 20, 20, 19, 17, 15, 14, 14)[k]; wid = (0, 0, 1, 2, 3, 4, 4, 4)[k]
        base = over(BODY, SL, SR); rows = [y for y in range(20 + OY, 47 + OY)]; pick = [rows[int(round(j * (len(rows) - 1) / (keep - 1)))] for j in range(keep)]
        l = E()
        for j, y in enumerate(pick):
            r = base[y]; yy = 47 + OY - keep + j; w = int(round(wid * (.4 + .6 * j / keep))); xs = np.arange(N); c = 15 + OX; src = np.clip(np.round(c + (xs - c) * (16. / (16 + w))).astype(int), 0, N - 1); l[yy] = r[src]
        h = over(tail(0, 0, (1, 2, 2, 1, -1, -2, -2, -2)[k]), HOOD, eyes(0, 0, 0, 0, 'closed' if k == 0 else 'off')); h = rot(h, 16, 18, tilt)
        ys = np.where(h[..., 3].any(1))[0]; hr = [ys[int(round(j * (len(ys) - 1) / (hk - 1)))] for j in range(hk)]; top = 47 + OY - keep - hk + 2 + min(4, k)
        g = E()
        for j, y in enumerate(hr):
            if 0 <= top + j < N: g[top + j] = np.roll(h[y], -min(2, k // 2), axis=0)
        l = over(l, g); f = E(); wy = top - OY
        if 1 <= k < 7:                                   # 빠져나가는 빛 (마지막 칸은 계속 남아 있으니 빛 없이)
            q = (k - 1) / 6.; x = 20 + 3 * sn(q * 1.2); y = wy + 8 - 26 * q; a = 1 - q * .75
            orb(f, x, max(-14, y), 1 if q < .8 else 0, a); [put(f, x - 1.5 * sn(q + .1 * j), max(-14, y) + 2 + j * 2, 'm', 200 * a * (1 - j * .3)) for j in range(3)]
        return over(l, f)
    add('die', [die(i) for i in range(10)])
    # 고유 대기 1: 소매에서 나온 빛구슬이 두건 둘레를 한 바퀴 돌고 돌아옴, 눈이 좇아감
    def sp1(i):
        n = 16; f, b = E(), E(); d = dict(t=i / 8., hy=0, amp=1, tamp=1); q = (i - 2) / 11.
        if i in (0, 1): orb(f, 27, 35 - i * 2, i); return frame(sr=(0, -1, -14 * (i + 1) / 2), ex=1, ey=1, front=f, **d)
        if i <= 13:
            a = 2 * math.pi * q; x, y = 16 + 19 * math.sin(a + .9), 13 + 9 * math.cos(a + .9) + 6 * (1 - math.sin(math.pi * min(1, max(0, q)))); beh = math.cos(a + .9) < -.15
            for j in range(3): a2 = a - .16 * (j + 1); put(b if beh else f, 16 + 19 * math.sin(a2 + .9), 13 + 9 * math.cos(a2 + .9) + 6 * (1 - math.sin(math.pi * min(1, max(0, q)))), 'lmb'[j], 210 - 50 * j)
            orb(b if beh else f, x, y, 2 if not beh else 1); return frame(sr=(0, -1, -14), ex=max(-2, min(2, round((x - 16) / 8.))), ey=-1 if y < 10 else (1 if y > 20 else 0), eye='bright', back=b, front=f, **d)
        orb(f, 27, 33 + (i - 14) * 2, 1 if i == 14 else 0); return frame(sr=(0, -1 if i == 14 else 0, -10 if i == 14 else -4), ex=1, ey=1, eye='smile', front=f, **d)
    add('orb', [sp1(i) for i in range(16)])
    # 고유 대기 2: 왼쪽 소매 속에서 작은 소환수의 두 눈이 빼꼼 → 내려다보고 → 소매를 흔들어 돌려보냄
    def sp2(i):
        d = dict(t=i / 8., amp=1, tamp=1); peek = [None, None, 'half', 'open', 'open', 'close', 'open', 'left', 'left', 'open', 'close', 'open', None, None][i]
        look = (0, 0, 0, 0, -1, -2, -2, -2, -2, -2, -2, -1, 0, 0)[i]; dy = (0, 0, 0, 0, 0, 0, 0, -1, -2, -2, -1, 0, 1, 0)[i]; a = (0, 0, 0, 0, 0, 0, 0, 5, 9, 9, 5, 0, -5, 0)[i]
        l = frame(hx=-1 if 4 <= i <= 11 else 0, hy=1 if 4 <= i <= 11 else 0, ex=look, ey=1 if 4 <= i <= 11 else 0, eye='half' if i == 4 else ('smile' if i in (8, 9, 12) else 'open'), sl=(0, dy, a), **d)
        if peek:
            f = E(); ox = {'left': 1}.get(peek, 0); y = 33 + dy; x = 5 + ox + (1 if a > 4 else 0)
            for q in (0, 3):
                if peek == 'half': put(f, x + q, y + 1, 'y', 170)
                elif peek == 'close': put(f, x + q, y + 1, 'r')
                else: put(f, x + q, y, 'y'); put(f, x + q, y + 1, 'y', 220)
            l = over(l, f)
        return l
    add('peek', [sp2(i) for i in range(14)])
    # 고유 대기 3: 발밑에 소환진이 번지고 자락과 두건 끝이 떠오름
    def sp3(i):
        n = 16; k = min(1, i / 4.) if i < 11 else max(0, 1 - (i - 10) / 5.); b, f = E(), E(); cx, cy = 15, 43
        if k > 0:
            rx, ry = 4 + 15 * min(1, i / 4.), 1 + 2.6 * min(1, i / 4.); ring(b, cx, cy, rx, ry, 'lmlb', k, 180, 360); ring(f, cx, cy, rx, ry, 'lwlm', k, 0, 180)
            if i >= 3: ring(b, cx, cy, rx * .72, ry * .7, 'mb', k * .8, 180, 360, gap=14)
            for j in range(6):
                x = cx - 15 + ((j * 11) % 31); y = 42 - ((i * 2.2 + j * 5) % 22)
                if 3 <= i <= 13: put(f if j % 2 else b, x, y, 'lwm'[j % 3], 255 * k * (1 - (42 - y) / 30.))
        return frame(t=i / 8., hy=-round(k), amp=1 + k, tamp=1 + k, tlift=3 * k, flutter=2.2 * k, sl=(0, 0, 14 * k), sr=(0, 0, -16 * k), eye='bright' if 3 <= i <= 12 else ('half' if i in (1, 2) else 'open'), back=b, front=f)
    add('circle', [sp3(i) for i in range(16)])
    return F, idx

if __name__ == '__main__':
    F, idx = build(); rows = (len(F) + COLS - 1) // COLS; sh = np.zeros((rows * N, COLS * N, 4), np.uint8)
    for i, f in enumerate(F): sh[i // COLS * N:i // COLS * N + N, i % COLS * N:i % COLS * N + N] = f
    for k, v in idx.items(): print(k, v[0], '-', v[-1])
    print(sh.shape, max(np.where(f[..., 3].any(1))[0].max() for f in F))
    if 'write' in sys.argv: Image.fromarray(sh).save(OUT); print('저장', os.path.normpath(OUT))
    os.makedirs(WORK, exist_ok=True)
    for name, v in idx.items():
        S = 3; c = Image.new('RGBA', (len(v) * N * S, N * S), (74, 70, 66, 255))
        for i, j in enumerate(v): c.alpha_composite(Image.fromarray(F[j]).resize((N * S, N * S), 0), (i * N * S, 0))
        c.convert('RGB').save(f'{WORK}/{name}.png')
