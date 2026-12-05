# 24x24 칸용 도트 도구: 돌덩이마다 모서리 밝기·그늘, 부드러운 얼룩(타일 이음매 없이 되풀이), 낟알·흠집
from PIL import Image
import random, math

T = 24

def vnoise(seed, period=None, cell=8):
    period = period or T
    """주기 period로 이어지는 부드러운 값 잡음 [-1, 1]"""
    r = random.Random(seed)
    n = max(1, period // cell)
    g = [[r.random() * 2 - 1 for _ in range(n)] for _ in range(n)]
    out = [[0.0] * period for _ in range(period)]
    for y in range(period):
        for x in range(period):
            gx, gy = x / cell, y / cell
            x0, y0 = int(gx) % n, int(gy) % n
            x1, y1 = (x0 + 1) % n, (y0 + 1) % n
            fx, fy = gx - int(gx), gy - int(gy)
            sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
            a = g[y0][x0] * (1 - sx) + g[y0][x1] * sx
            b = g[y1][x0] * (1 - sx) + g[y1][x1] * sx
            out[y][x] = a * (1 - sy) + b * sy
    return out

def mix_noise(seed, period=None):
    period = period or T
    a = vnoise(seed, period, 8); b = vnoise(seed + 101, period, 4)
    return [[a[y][x] * 0.65 + b[y][x] * 0.45 for x in range(period)] for y in range(period)]

def h2(*k):
    """정해진 값으로 섞는 해시 (0~1)"""
    v = 2166136261
    for n in k:
        v = ((v ^ (n & 0xffffffff)) * 16777619) & 0xffffffff
    return (v % 10007) / 10007.0

class Canvas:
    def __init__(s, w=T, h=T):
        s.w, s.h = w, h
        s.px = [[None] * w for _ in range(h)]
    def put(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h:
            s.px[y][x] = c
    def get(s, x, y):
        return s.px[y][x] if 0 <= x < s.w and 0 <= y < s.h else None
    def img(s):
        im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0))
        p = im.load()
        for y in range(s.h):
            for x in range(s.w):
                c = s.px[y][x]
                if c is not None:
                    p[x, y] = tuple(c[:3]) + ((c[3],) if len(c) > 3 else (255,))
        return im
    @staticmethod
    def of(im):
        c = Canvas(im.width, im.height)
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if p[x, y][3]:
                    c.px[y][x] = p[x, y]
        return c
    def stamp(s, rows, pal, ox=0, oy=0):
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch in '. ':
                    continue
                s.put(ox + dx, oy + dy, pal[ch])

def clamp(i, R):
    return max(0, min(len(R) - 1, i))

def block(cv, x0, y0, w, h, R, base, noise=None, seed=0, period=None, top=2, left=1, bottom=1, right=1,
          grain=0.05, chips=(), crack=None):
    """사각 돌덩이 하나. period가 있으면 가로로 감겨 이어짐(타일 이음매 없는 벽돌)"""
    rnd = random.Random(seed)
    for dy in range(h):
        for dx in range(w):
            x = x0 + dx
            y = y0 + dy
            if period:
                x %= period
                y %= period
            t = base
            if dy == 0: t += top
            elif dy == 1 and top >= 2: t += 1
            if dx == 0 and dy > 0: t += left
            if dy == h - 1: t -= bottom
            if dx == w - 1 and dy > 0: t -= right
            if 0 < dy < h - 1 and 0 < dx < w - 1:
                if noise is not None:
                    t += int(round(noise[y % len(noise)][x % len(noise[0])] * 0.95))
                q = h2(seed, x, y)
                if q < grain: t -= 1
                elif q > 1 - grain * 0.6: t += 1
            cv.put(x, y, R[clamp(t, R)])
    for (cx, cy, kind) in chips:
        # 모서리가 떨어져 나감: 줄눈 색으로 비우고 깨진 면에 밝은/어두운 테
        pts = {'tl': [(0, 0), (1, 0), (0, 1)], 'tr': [(w - 1, 0), (w - 2, 0), (w - 1, 1)],
               'bl': [(0, h - 1), (1, h - 1), (0, h - 2)], 'br': [(w - 1, h - 1), (w - 2, h - 1), (w - 1, h - 2)]}[kind]
        for (dx, dy) in pts:
            x = (x0 + dx) % period if period else x0 + dx
            y = (y0 + dy) % period if period else y0 + dy
            cv.put(x, y, R[0])
    if crack:
        x, y = crack
        for i in range(rnd.randint(3, 5)):
            if 0 < x - x0 < w - 1 and 0 < y - y0 < h - 1:
                xx = x % period if period else x
                yy = y % period if period else y
                cv.put(xx, yy, R[clamp(base - 2, R)])
                cv.put((xx + 1) % period if period else xx + 1, yy, R[clamp(base + 1, R)])
            x += rnd.choice((-1, 0, 1)); y += 1

def bevel(mask, R, base, noise=None, grain=0.0, seed=0, light=(-1, -1)):
    """임의 모양 마스크 음영: 빛 쪽 가장자리 밝게(2칸), 반대쪽 어둡게"""
    out = {}
    for (x, y) in mask:
        up = (x, y - 1) not in mask; up2 = (x, y - 2) not in mask
        lf = (x - 1, y) not in mask
        dn = (x, y + 1) not in mask; rt = (x + 1, y) not in mask
        t = base
        if up: t += 2
        elif up2: t += 1
        if lf: t += 1
        if dn: t -= 1
        if rt: t -= 1
        if noise is not None and not (up or dn or lf or rt):
            t += int(round(noise[y % len(noise)][x % len(noise[0])] * 0.9))
        if grain:
            q = h2(seed, x, y)
            if q < grain: t -= 1
            elif q > 1 - grain: t += 1
        out[(x, y)] = R[clamp(t, R)]
    return out

def paint(cv, d):
    for (x, y), c in d.items():
        cv.put(x, y, c)

def outline(im, col=(10, 9, 13, 255), alpha_min=200):
    """바깥 윤곽선 1칸"""
    w, h = im.size
    p = im.load()
    o = im.copy(); q = o.load()
    for y in range(h):
        for x in range(w):
            if p[x, y][3] >= alpha_min:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < w and 0 <= Y < h and p[X, Y][3] >= alpha_min:
                    q[x, y] = col
                    break
    return o

# 모양 마스크
def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)}

def ell(cx, cy, rx, ry):
    s = set()
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + 0.5 - cx) / max(rx, .01)) ** 2 + ((y + 0.5 - cy) / max(ry, .01)) ** 2 <= 1.0:
                s.add((x, y))
    return s

def poly(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; s = set()
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            px, py = x + 0.5, y + 0.5; inside = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
                    inside = not inside
                j = i
            if inside:
                s.add((x, y))
    return s

def line(x0, y0, x1, y1):
    s = set(); n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        s.add((int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))))
    return s

def zoom(im, s):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)

# ───────────── 물건 그리기 도구 ─────────────
import math as _m

def cyl(mask, R, base, light_left=True):
    """세로 원기둥 음영: 왼쪽 1/4에 밝은 띠, 오른쪽으로 갈수록 어둡게"""
    rows = {}
    for (x, y) in mask:
        rows.setdefault(y, []).append(x)
    out = {}
    for y, xs in rows.items():
        x0, x1 = min(xs), max(xs); w = x1 - x0 + 1
        for x in xs:
            u = (x - x0 + 0.5) / w
            if not light_left: u = 1 - u
            if w <= 2:
                d = 1 if x == x0 else -1
            elif u < 0.12: d = 1
            elif u < 0.34: d = 2
            elif u < 0.52: d = 1
            elif u < 0.74: d = 0
            elif u < 0.9: d = -1
            else: d = -2
            out[(x, y)] = R[clamp(base + d, R)]
    return out

def hcyl(mask, R, base):
    """가로 원통(띠) 음영: 위쪽이 밝음"""
    cols = {}
    for (x, y) in mask:
        cols.setdefault(x, []).append(y)
    out = {}
    for x, ys in cols.items():
        y0, y1 = min(ys), max(ys); h = y1 - y0 + 1
        for y in ys:
            u = (y - y0 + 0.5) / h
            if h <= 2: d = 1 if y == y0 else -1
            elif u < 0.2: d = 1
            elif u < 0.42: d = 2
            elif u < 0.6: d = 0
            elif u < 0.82: d = -1
            else: d = -2
            out[(x, y)] = R[clamp(base + d, R)]
    return out

def sphere(mask, R, base, cx, cy, rx, ry, L=(-0.5, -0.62, 0.6), k=3.0, bias=0.45):
    lx, ly, lz = L; n = _m.sqrt(lx * lx + ly * ly + lz * lz); lx, ly, lz = lx / n, ly / n, lz / n
    out = {}
    for (x, y) in mask:
        nx = (x + 0.5 - cx) / max(rx, 0.5); ny = (y + 0.5 - cy) / max(ry, 0.5)
        r2 = nx * nx + ny * ny
        if r2 > 1: s = 1 / _m.sqrt(r2); nx *= s; ny *= s; r2 = 1
        nz = _m.sqrt(max(0.0, 1 - r2))
        i = nx * lx + ny * ly + nz * lz
        d = int(round((i - bias) * k))
        out[(x, y)] = R[clamp(base + d, R)]
    return out

def flat(mask, c):
    return {p: c for p in mask}

class Obj:
    """물건 그림판: 부분을 차례로 덧그리고 마지막에 윤곽선"""
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.cv = Canvas(w, h)
        s.body = set()          # 윤곽선을 두를 칸
        s.shadow_px = {}
    def paint(s, d, body=True):
        for (x, y), c in d.items():
            if 0 <= x < s.w and 0 <= y < s.h:
                s.cv.put(x, y, c)
                if body: s.body.add((x, y))
                else: s.body.discard((x, y))
    def px(s, x, y, c, body=True):
        s.paint({(x, y): c}, body)
    def stamp(s, rows, pal, ox, oy, body=True):
        d = {}
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch not in '. ':
                    d[(ox + dx, oy + dy)] = pal[ch]
        s.paint(d, body)
    def get(s, x, y):
        return s.cv.get(x, y)
    def shadow(s, cx, cy, rx, ry, a=110):
        for (x, y) in ell(cx, cy, rx, ry):
            if 0 <= x < s.w and 0 <= y < s.h:
                s.shadow_px[(x, y)] = a
    def outline(s, col=(12, 10, 16, 255), skip=None):
        add = {}
        for (x, y) in s.body:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if (X, Y) in s.body or not (0 <= X < s.w and 0 <= Y < s.h):
                    continue
                if skip and skip(X, Y):
                    continue
                add[(X, Y)] = col
        for p, c in add.items():
            s.cv.put(p[0], p[1], c)
        s.body |= set(add)
    def img(s):
        im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0))
        p = im.load()
        for (x, y), a in s.shadow_px.items():
            p[x, y] = (0, 0, 0, a)
        for y in range(s.h):
            for x in range(s.w):
                c = s.cv.px[y][x]
                if c is not None:
                    p[x, y] = tuple(c[:3]) + ((c[3],) if len(c) > 3 else (255,))
        return im
