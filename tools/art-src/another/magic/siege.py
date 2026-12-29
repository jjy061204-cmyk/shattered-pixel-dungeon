# 변경 중검술 '파성격' (12-29 밤, 사용자 요청: 더 디테일하게) → effects/sword/h_*
#  이름대로 '성벽을 부수는' 한 방. 무기를 들어 올리는 동안 적의 자세가 벽돌 성벽으로 쌓이고(h_wall), 내리찍는 순간 벽돌 한 장 한 장이 깨져 날아감(h_fallen).
#  이미 자세가 무너진 적(300%)은 반쯤 무너진 성벽(h_ruin → h_ruined)이고, 갈라진 땅에서 달아오른 빛이 새어 나옴(h_ground2)
#  벽돌은 원작 벽 타일처럼 평평한 서너 빛깔, 빛은 왼쪽 위, 둘레는 검정 40% 외곽선 (한 칸 = 도트 하나로 바로 찍음)
from eng import *
from heavy import like, chunk
import eng
TAU = 2 * math.pi; D = math.radians
STONE = [[hx(s) for s in L] for L in (('4a4038', '6c6054', '867868', 'b0a08a', 'd8caae'), ('443a34', '62564c', '7a6c5e', 'a29280', 'cabaa0'), ('4e463e', '766a5e', '928474', 'baac96', 'e2d6bc'))]
MORTAR = hx('352c27'); LIT = [hx('ffe8b0'), hx('ffb848'), hx('e86818')]
W0 = 25                                                        # 성벽 너비 (도트)
def bricks():
    """어긋쌓기한 네 단과 성가퀴: (왼쪽, 위, 너비, 높이, 단) — 밑변 가운데가 (0, 0)"""
    o = []
    for r in range(4):
        x = 0; ws = (8, 8, 8) if r % 2 == 0 else (4, 8, 8, 4)
        for w in ws: o.append((x - 12, -5 * (r + 1) + 1, w - (0 if x + w >= 24 else 1), 4, r)); x += w
    return o + [(x - 12, -24, 5, 4, 4) for x in (0, 9.5, 19)]
WALL = [(math.floor(x), y, w, h, r) for x, y, w, h, r in bricks()]
RUIN = [b for i, b in enumerate(WALL) if b[4] < 2 or i in (7, 10)]
class Dots:
    """칸 하나가 도트 하나인 판 (ox, oy가 원점)"""
    def __init__(s, w, h, ox, oy): s.a = np.zeros((h, w, 4), float); s.ox, s.oy = ox, oy
    def dot(s, x, y, c, a=1.):
        i, j = int(math.floor(x + s.ox)), int(math.floor(y + s.oy))
        if 0 <= i < s.a.shape[1] and 0 <= j < s.a.shape[0] and a > .02: s.a[j, i] = (*c, a)
    def brick(s, cx, cy, w, h, rot, tone, a, cut=0, line=False):
        """돌려진 벽돌 한 장: 화면에서 왼쪽 위에 드러난 모서리는 밝게, 오른쪽 아래는 어둡게. cut: 깨진 귀퉁이"""
        c, d = math.cos(rot), math.sin(rot); L = STONE[tone % 3]; R = int(math.hypot(w, h) / 2 + 2)
        def inn(px, py):
            u, v = px * c + py * d, -px * d + py * c
            return abs(u) <= w / 2 and abs(v) <= h / 2 and not (cut and u + v * (1 if cut % 2 else -1) > (w + h) / 2 - 1.6 - cut % 3 * .5)
        fx, fy = math.floor(cx), math.floor(cy)
        if line:                                               # 겹친 벽돌끼리도 한 장씩 보이게, 뒤의 벽돌 위에만 짙은 줄
            for j in range(-R - 1, R + 2):
                for i in range(-R - 1, R + 2):
                    if any(inn(fx + i + p + .5 - cx, fy + j + q + .5 - cy) for p, q in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
                        x, y = int(math.floor(fx + i + s.ox)), int(math.floor(fy + j + s.oy))
                        if 0 <= x < s.a.shape[1] and 0 <= y < s.a.shape[0] and s.a[y, x, 3] > .1: s.a[y, x, :3] = hx('2a221e')
        for j in range(-R, R + 1):
            for i in range(-R, R + 1):
                px, py = fx + i + .5 - cx, fy + j + .5 - cy
                if not inn(px, py): continue
                t = 2 + (1 if not inn(px - .2, py - 1) else 0) + (1 if not inn(px - 1, py - .2) else 0) - (1 if not inn(px + .2, py + 1) else 0) - (1 if not inn(px + 1, py + .2) else 0)
                if t == 2 and RA(int(i * 7 + j * 13 + tone * 31) % 997, 9) > .84: t = 1
                s.dot(fx + i, fy + j, L[min(4, max(0, t))], a)
    def edge(s, k=.4):
        """둘레에 검정 외곽선 한 겹 (대각선까지)"""
        m = s.a[..., 3]; p = np.pad(m, 1); q = np.max([p[1 + j:p.shape[0] - 1 + j, 1 + i:p.shape[1] - 1 + i] for j in (-1, 0, 1) for i in (-1, 0, 1)], 0); e = (m <= .02) & (q > .02); s.a[e] = 0; s.a[e, 3] = (q * k)[e]; return s
    def out(s): o = s.a.copy(); o[..., 3] = np.clip(o[..., 3], 0, 1) * 255; return np.round(o).astype(np.uint8)
def standing(d, B, p=lambda i, b: 1., ruin=False, a=.92, push=lambda b: (0, 0)):
    """서 있는 성벽 (p: 벽돌마다 얼마나 놓였는지)"""
    for i, b in enumerate(B):
        q = p(i, b)
        if q <= 0: continue
        x, y, w, h, r = b; dy = -7 * (1 - q) ** 1.6; u, v = push(b)
        for j in range(-1, h + 1):
            for k in range(-1, w + 1): (q >= 1 and b[4] < 4) and d.a[int(y + j + v + d.oy), int(x + k + u + d.ox), 3] <= 0 and d.dot(x + k + u, y + j + v, MORTAR, a)
    for i, b in enumerate(B):
        q = p(i, b)
        if q > 0: x, y, w, h, r = b; u, v = push(b); d.brick(x + w / 2 + u, y + h / 2 - 7 * (1 - q) ** 1.6 + v, w, h, 0, i * 5 + 2, a * min(1, q * 1.6), cut=(i % 4 + 1 if ruin and r >= 1 else 0))
HIT = (-1.5, -13.5)                                            # 찍히는 자리
CR = [bolt(HIT, (HIT[0] + 17 * math.cos(a), HIT[1] + 14 * math.sin(a)), 3 + n, .3, 3) for n, a in enumerate((.35, 1.25, 2.2, 3.05, 4.0, 5.3))]
def cracks(d, g, B, lit):
    """성벽에 퍼지는 금 (벽 위에만)"""
    for P in CR:
        L = [(P[k][0] + (P[k + 1][0] - P[k][0]) * u, P[k][1] + (P[k + 1][1] - P[k][1]) * u) for k in range(len(P) - 1) for u in np.linspace(0, 1, 5)]; n = int(len(L) * g)
        for k, (x, y) in enumerate(L[:n]):
            i, j = int(math.floor(x + d.ox)), int(math.floor(y + d.oy))
            if 0 <= i < d.a.shape[1] and 0 <= j < d.a.shape[0] and d.a[j, i, 3] > .5: d.a[j, i, :3] = lit[min(2, int(3 * k / max(1, n)))]
def install(fx):
    def rise(B, ruin):
        def f(c, t, i):
            d = Dots(c.w // 2, c.h // 2, c.w / 4, c.h / 2 - 3); n = len(B); k = lambda j, b: clamp((t * 1.25 - (b[4] + .5 * RA(j, 5)) / 6.4) * 5); standing(d, B, k, ruin, .9); (ruin and t > .5) and cracks(d, clamp((t - .5) * 2), B, LIT); return d.edge().out()
        return f
    fx('h_wall', 64, 76, 11, .034, 'rock', 0, oy=70)(rise(WALL, False)); fx('h_ruin', 64, 76, 11, .034, 'rock', 0, oy=70)(rise(RUIN, True))
    def fall(B, ruin):
        """찍힌 자리에서 금이 퍼지고(두 장) → 벽돌이 한 장씩 밀려 나와 돌며 날아가고 → 바닥에 튀어 흩어짐"""
        P = []
        for i, (x, y, w, h, r) in enumerate(B):
            cx, cy = x + w / 2, y + h / 2; a = math.atan2((cy - HIT[1]) * .8, cx - HIT[0]); far = math.hypot(cx - HIT[0], cy - HIT[1]); parts = [(0, 0, w, h)] if far > 6 else [(-w / 4, 0, w / 2, h), (w / 4, 0, w / 2, h)]
            for m, (u, v, pw, ph) in enumerate(parts):
                n = i * 7 + m; sp = (92 - far * 2.6) * (.6 + .6 * RA(n, 2)); P.append(dict(x=cx + u, y=cy + v, w=max(3, pw), h=max(3, ph), vx=math.cos(a) * sp + (RA(n, 3) - .5) * 26, v0=38 + 46 * RA(n, 4) - 18 * math.sin(a) + (6 if r > 2 else 0), g=2.5 + 13 * RA(n, 5), rot=(4 + 9 * RA(n, 6)) * (1 if math.cos(a) > 0 else -1), late=far * .0035, tone=n, cut=n % 5 if m or far < 9 else 0))
        def f(c, t, i):
            d = Dots(c.w // 2, c.h // 2, c.w / 4, c.h / 2 - 17); 
            if i < 2:
                sh = (1 if i == 0 else 0); standing(d, B, ruin=ruin, a=1., push=lambda b: (sh, 0)); cracks(d, .55 if i == 0 else 1., B, LIT if ruin else [hx('ffffff'), hx('fff2d0'), hx('e8c890')]); d.edge(); c.at(HIT[0] * 2, HIT[1] * 2 + c.h / 2 - 34); c.spark(0, 0, 26 - 8 * i, 1, .3 + i); c.spark(0, 0, 17, .9, 1.08 + i); return over(d.out(), c.out('clod', 1.6))
            u = (i - 1.6) / 18; T = u * .74; G = 430.
            for q in sorted(P, key=lambda q: q['g']):
                z = max(0., T - q['late']); tl = (q['v0'] + math.sqrt(q['v0'] ** 2 + 2 * G * (q['g'] - q['y']))) / G; m = min(z, tl); X = lambda k: q['vx'] * .30 * (1 - math.exp(-k / .30)); x, y, rot = q['x'] + X(m), q['y'] - q['v0'] * m + G * m * m / 2, q['rot'] * m
                if z > tl: b = 34 + 18 * RA(q['tone'], 7); k = min(z - tl, 2 * b / G); y = q['g'] - b * k + G * k * k / 2; x += (X(tl + .1) - X(tl)) * k * 5; rot += q['rot'] * .5 * k; rot = round(rot / math.pi) * math.pi if k >= 2 * b / G else rot     # 한 번 튀고 눕는다
                fade = 1 - clamp((u - .70 - .16 * RA(q['tone'], 8)) / .15)
                if fade > .06: d.brick(x, y, q['w'], q['h'], round(rot / .5236) * .5236, q['tone'], fade, q['cut'], True)
            return d.edge().out()
        return f
    fx('h_fallen', 164, 128, 20, .038, 'rock', 0, oy=94)(fall(WALL, False)); fx('h_ruined', 164, 128, 20, .038, 'rock', 0, oy=94)(fall(RUIN, True))
    # ── 갈라지는 바닥 (3x3): 가운데가 패이고 금이 여덟 칸으로 뻗음. 금의 오른쪽 아래 가장자리는 밝게 들려 깊이가 보임
    R0 = [(a + .34 * (RA(j, 3) - .5), 40 + 13 * RA(j, 4)) for j, a in enumerate(np.linspace(0, TAU, 9)[:-1] + .2)]
    def ground(hot):
        def f(c, t, i):
            g = ease(clamp(t / .15), 1.6); fade = 1 - clamp((t - .6) / .4); m = like(c); m.at(0, 0, 0, 1, .9); core = like(c); core.at(0, 0, 0, 1, .9); pl = [like(c), like(c)]
            for j, (a, r) in enumerate(R0):
                P = bolt(pol(5, a), pol(5 + r * g, a), 11 + j, .13, 3); n = len(P) - 1
                for k in range(n): w = 1.9 * (1 - k / n) + .5; m.line(P[k:k + 2], w * 1.05, 1); (hot and k < n * .75) and core.line(P[k:k + 2], w * .5, 1)
                q = P[int(n * .5)]; b = a + (.8 + .3 * RA(j, 6)) * (1 if j % 2 else -1); (g > .5) and m.line(bolt(q, (q[0] + 13 * g * math.cos(b), q[1] + 13 * g * math.sin(b)), 31 + j, .16, 2), .6, 1)
                # 금 사이의 깨진 판: 안쪽이 꺼지고 바깥쪽이 들림
                e = R0[(j + 1) % 8][0] + (TAU if j == 7 else 0); l = (17 + 9 * RA(j, 9)) * g; h = 6 * g; mid = (a + e) / 2; [m.line([pol(l, a + .05), pol(l * 1.1, mid), pol(l * .96, e - .05)], .6, 1) for _ in (0,)]; pl[j % 2].poly([pol(h, a + .1), pol(l, a + .07), pol(l * 1.1, mid), pol(l * .96, e - .07), pol(h, e - .1)], 1)
            m.poly([pol((5.5 + 4 * RA(j, 7)) * g, j * TAU / 9) for j in range(9)], 1); hot and core.poly([pol((3.5 + 3 * RA(j, 7)) * g, j * TAU / 9 + .2) for j in range(9)], 1)
            M = m.level() > .3; sh = lambda A, x, y: np.roll(np.roll(A, y, 0), x, 1); lip = sh(M, 1, 1) & ~M; o = np.zeros((c.h // 2, c.w // 2, 4), np.uint8)
            for q, col, al in ((pl[0], '0a0706', 62), (pl[1], '0a0706', 104)): o[(q.level() > .4) & ~M] = (*hx(col), int(al * fade))
            o[lip] = (*hx('cdb894'), int(125 * fade)); o[M] = (*hx('120d0b'), int(212 * fade))
            if hot:
                K = (core.level() > .3) & M; v = nz(*(np.stack(np.meshgrid(np.arange(c.w // 2), np.arange(c.h // 2))) / 40. + i * .05)); q = clamp(1.15 - t * 1.2)
                for lo, col in ((-1, 'c83c10'), (.30, 'f87c20'), (.52, 'ffc850')): o[K & (v > lo + .4 * t)] = (*hx(col), int(240 * q ** .5))
            d = Dots(c.w // 2, c.h // 2, c.w / 4, c.h / 4)
            for j in range(9):
                a, r = RA(j, 21) * TAU, 10 + 15 * RA(j, 22) ** .7; p = clamp((t - .02) / .2 - .3 * RA(j, 23)); h = 9 * 4 * p * (1 - p) * (.5 + RA(j, 24)); (p > 0) and d.brick(r * ease(p) * math.cos(a), r * ease(p) * .9 * math.sin(a) - h, 3 + j % 3, 3, round(6 * p * RA(j, 25)) * .7854, j, fade, j % 4)
            return over(o, d.edge(.4).out())
        return f
    fx('h_ground', 116, 108, 24, .05, 'rock', 0)(ground(False)); fx('h_ground2', 116, 108, 24, .05, 'rock', 0)(ground(True))
    # ── 흙먼지: 뭉게뭉게 밀려 나가며 뜯겨 사라지는 덩이들
    @fx('h_dust', 156, 124, 13, .044, 'dust', 0, oy=70, ss=2)
    def _(c, t, i):
        t *= .82; H, W = c.v.shape; Y, X = np.mgrid[0:H, 0:W]; x, y = (X + .5) / c.ss - c.w / 2, (Y + .5) / c.ss - 70; v = np.zeros((H, W)); n1 = nz(x / 90 + .1, y / 90 + t * .2); n2 = nz(x / 44 + .5, y / 44 + t * .3); n3 = nz(x / 70 + .3 - t * .15, y / 70 + .6 + t * .35)
        for y0, x0, r, s in sorted(((27 * math.sin(a) * k, 52 * math.cos(a) * k, r, s) for s, (a, k, r) in enumerate((j * TAU / 10 + .35 * RA(j, 3), (.2 + .8 * ease(t * 1.15, 2.6)) * (.84 + .22 * RA(j, 4)), (9 + 6 * RA(j, 5)) * (.7 + .5 * ease(t * 2)) * (1 - clamp((t - .3 - .2 * RA(j, 7)) / .5) ** 1.3 * .8)) for j in range(10)))):
            y1 = y0 - (5 + 14 * RA(s, 6)) * ease(t, 1.5); d = np.hypot(x - x0, (y - y1) * 1.12) / r + (n3 - .5) * 1.3; m = d < 1; v[m] = np.clip(.60 - .17 * (y - y1)[m] / r - .07 * (x - x0)[m] / r + .5 * (n3 - .5)[m] + .12 * (d[m] < .55), .16, .86)
        c.field(np.where(n2 * .7 + n1 * .4 > 1.0 * clamp((t - .3) / .7), v, 0)); return c.out('dust', .95 * (1 - .5 * t))
    # ── 들어 올린 무게: 발밑에서 돌조각이 떠오르고 바람이 안으로 빨려듦
    @fx('h_heave', 100, 92, 17, .036, 'clod', .15, oy=58, k=1.3)
    def _(c, t, i):
        c.at(0, 12, 0, 1, .5); f = clamp(t * 5) * (1 - clamp((t - .78) / .22))
        for j in range(3): q = (t * 1.7 + j / 3) % 1; c.ring(42 - 28 * q, 1.5 * math.sin(math.pi * q) + .2, .75 * f * math.sin(math.pi * q), j * 2.1, j * 2.1 + TAU * .8)
        for j in range(10): a = j * TAU / 10 + .2; q = (t * 2 + RA(j, 2)) % 1; c.line([pol(46 - 26 * q, a), pol(46 - 26 * q - 9 * math.sin(math.pi * q), a)], 1.1, .9 * f * math.sin(math.pi * q))
        d = Dots(50, 46, 25, 35)
        for j in range(9): a = j * TAU / 9 + .4 * RA(j, 5); r = 8 + 8 * RA(j, 6); q = clamp(t * 1.35 - .3 * RA(j, 7)); h = (8 + 12 * RA(j, 8)) * ease(q, 1.7) + 1.2 * math.sin(i * 1.9 + j * 2); (q > 0) and d.brick(r * math.cos(a), r * .5 * math.sin(a) - h, 2 + j % 3, 2 + (j + 1) % 2, round((i * .3 + j) / .6) * .6 if j % 2 else 0, j, min(1, q * 5) * (1 - clamp((t - .86) / .14)), j % 3)
        return over(c.out('clod', 1.3), d.edge().out())
    # ── 내리찍는 획: 결이 뜯긴 넓은 칼바람과 앞서 가는 쇳빛 날
    @fx('h_siege', 216, 216, 12, .032, 'clod', .8, dirs=9, mirror=True, ss=2, k=1.2)
    def _(c, t, i):
        h = clamp(t / .36) ** 1.25; q = clamp((t - .34) / .66); a0, a1 = D(-138), D(46); s = a0 + (a1 - a0) * h; e = a0 + (a1 - a0) * .82 * q ** 1.2; u, w = c.grid(); r = np.hypot(u, w) + 1e-3; a = np.arctan2(w, u); a = np.where(a < -2.9, a + TAU, a); k = np.clip((a - e) / max(.05, s - e), 0, 1); on = (a > e) & (a < s)
        n = nz(a * .34 + .2, r / 30.); m = nz(a * .9 - t * .3, r / 13. + .4); W = 40 * np.sin(np.pi * np.minimum(1, k ** 1.15 * .9 + .03)) ** .7 * (1 - q) ** .45; R1 = 66 + 5 * n * k; d = (R1 - r) / np.maximum(W, 1)
        body = np.where(on & (d > 0) & (d < 1), (1.02 - .78 * np.maximum(d, 0) ** .75) * (.34 + .66 * k ** .8) * (.62 + .62 * n), 0); tear = m > .28 + .46 * d + .42 * q - .22 * k; c.field(np.where(tear, np.clip(body, 0, 1), 0) * (1 - .35 * q))
        c.moon(67, 4.4 * (1 - q), e + .1, s, (1 - q) ** .4); c.ring(75, 1.2 * (1 - q), .6 * (1 - q), max(e, s - 1.1) + .25 * q, s - .5); c.ring(80, 1.1 * (1 - q), .5 * (1 - q), max(e, s - .55) + .1 * q, s - .08)
        if t < .42: b = like(c); x, y = pol(69, s); b.spark(x, y, 15, 1, s); b.moon(68, 3., max(a0, s - .8), s, 1, tail=.1); return over(c.out('clod', 1.2), b.out('steel', 1.7))
        return c.out('clod', 1.2)
    # ── 찍힌 자국: 두껍게 찢긴 한 획, 옆으로 터지는 균열, 앞으로 튀는 쇳불
    @fx('h_crush', 144, 144, 10, .032, 'clod', 1., dirs=17, k=1.25, ss=3)
    def _(c, t, i):
        f = 1 - clamp((t - .2) / .8); L = 50 * ease(t / .16) * (1 - .25 * (1 - f)); w = 9.5 * f ** 1.4 * (1.25 - .25 * clamp(t * 6)); jag = lambda sg, k: [(L * u, sg * w * k * (1 - abs(u)) ** .62 * (.55 + .75 * RA(int(u * 11) + 13, 5 + sg))) for u in np.linspace(-1, 1, 15)]
        c.poly(jag(1, 1.) + jag(-1, 1.)[::-1], .46 * f ** .3); c.poly(jag(1, .62) + jag(-1, .62)[::-1], .74 * f ** .3); c.poly([(-L, 0), (0, w * .3 + .4), (L, 0), (0, -w * .3 - .4)], f ** .55)
        for x, sg, l in ((-.5, 1, 22), (-.22, -1, 30), (.12, 1, 34), (.36, -1, 24), (.62, 1, 15)): g = ease(t / .3); c.line(bolt((x * L, 0), ((x + .16) * L, sg * l * g), int(40 + 50 * x), .24, 3), 1.8 * f + .2, .8 * f ** .7)
        (t < .3) and (c.spark(0, 0, 32 * (1 - t / .3) + 6, 1, D(45), .13), c.disc(0, 0, 10 * (1 - t / .3), 1)); e = like(c)
        for j in range(12): a = (RA(j, 2) - .5) * 2.6 + (math.pi if j % 4 == 3 else 0) + math.pi / 2 * (1 if j % 2 else -1); q = clamp(t * 1.25 - .15 * RA(j, 3)); r = (18 + 46 * RA(j, 4)) * ease(q, 2.2); (0 < q < 1) and e.line([pol(r, a), pol(r + 11 * (1 - q), a)], 1.3 * (1 - q) + .2, (1 - q) ** .35)
        return over(c.out('clod', 1.25), e.out('amber', 1.7))
    # 곁의 적에게 튀어 박히는 벽돌 한 장 (+x로 날아감, 가운데가 맞는 자리)
    @fx('h_chip', 96, 96, 12, .034, 'clod', .25, dirs=17, k=1.2)
    def _(c, t, i):
        q = clamp(t / .3); f = 1 - clamp((t - .3) / .7)
        if t < .32: c.trail([(-40 + 40 * q - 18 * v * q, 0) for v in np.linspace(0, 1, 7)], 4, .6, .7, .1)
        else: c.spark(0, 0, 21 * f, 1, D(45)); c.ring(5 + 16 * (1 - f), 1.6 * f, .8 * f)
        x, y = c._base(np.array([-40 + 40 * q]), np.array([0.]))[0] / 2 - 24; d = Dots(48, 48, 24, 24)
        if t < .32: d.brick(x, y, 6, 4, i * .8, 3, 1, 2)
        else:
            for j in range(6): a = RA(j, 3) * TAU; p = clamp((t - .3) / .62); r = 13 * (.5 + RA(j, 4)) * ease(p, 1.8); (p < 1) and d.brick(r * math.cos(a), r * .7 * math.sin(a) - 26 * p * (1 - p) * (.6 + RA(j, 5)) + 6 * p, 2 + j % 2, 2, round(p * 5) * .7, j, (1 - p) ** .5, j % 3)
        return over(c.out('clod', 1.2), d.edge().out())
