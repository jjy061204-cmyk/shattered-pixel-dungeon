"""테이머 진화형 도트 공용 — 원래 몬스터 시트의 장마다 몸·동작을 그대로 쓰고(1배), 빛깔과 덧붙임만 얹음"""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')

def h(s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + ((int(s[6:8], 16),) if len(s) == 8 else (255,))
def hx(p): return '%02x%02x%02x' % p[:3]
def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)

def load(name, w, hh, idx):
    im = Image.open(os.path.join(SPR, name)).convert('RGBA'); c = im.width // w; out = []
    for f in idx:
        g = {}
        for y in range(hh):
            for x in range(w):
                p = im.getpixel((f % c * w + x, f // c * hh + y))
                if p[3]: g[x, y] = p
        out.append(g)
    return out

def recolor(g, m, keep=None):
    """m: {'원래색': '새색'} — 없는 색은 그대로. keep(x, y, 색) 이 참이면 그대로"""
    o = {}
    for (x, y), p in g.items():
        k = hx(p)
        o[x, y] = h(m[k])[:3] + (p[3],) if k in m and not (keep and keep(x, y, k)) else p
    return o

def ramp(g, cols, only=None):
    """밝기 차례대로 cols 단에 옮겨 칠함. only(x, y, 색) 인 칸만"""
    L = lambda p: p[0] * .3 + p[1] * .59 + p[2] * .11
    ks = sorted({p for (x, y), p in g.items() if not only or only(x, y, hx(p))}, key=L)
    if not ks: return dict(g)
    lo, hi = L(ks[0]), max(L(ks[-1]), L(ks[0]) + 1); o = dict(g)
    for (x, y), p in g.items():
        if only and not only(x, y, hx(p)): continue
        t = (L(p) - lo) / (hi - lo) * (len(cols) - 1); o[x, y] = h(cols[min(len(cols) - 1, int(t + .5))])[:3] + (p[3],)
    return o

def track(frames, box, rx=7, ry=(-5, 12), flips=True):
    """0번 장의 box(x0, y0, x1, y1) 안 칸이 장마다 어디로 갔는지: [(dx, dy, 뒤집힘)]. 뒤집히면 x' = dx - x"""
    x0, y0, x1, y1 = box
    T = {(x, y): p for (x, y), p in frames[0].items() if x0 <= x <= x1 and y0 <= y <= y1}; out = []
    for g in frames:
        best = (-999, (0, 0, False))
        for f in ((False, True) if flips else (False,)):
            for dx in (range(-rx, rx + 1) if not f else range(x0 + x1 - rx, x0 + x1 + rx + 1)):
                for dy in range(ry[0], ry[1] + 1):
                    s = 0
                    for (x, y), p in T.items():
                        q = g.get(((dx - x) if f else (dx + x), y + dy))
                        s += 1 if q == p else (0 if q is None else .15)
                    s -= (abs(dx - (x0 + x1 if f else 0)) + abs(dy)) * .01 + (.4 if f else 0)
                    if s > best[0]: best = (s, (dx, dy, f))
        out.append(best[1])
    return out

def at(t, x, y): return (t[0] - x if t[2] else t[0] + x, y + t[1])

def stamp(g, rows, x0, y0, pal, t=(0, 0, False), under=False, clip=None):
    """글자 격자를 (x0, y0)에. t = track 결과(그 부위와 함께 움직임), under = 빈 칸에만"""
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in '. ': continue
            q = at(t, x0 + x, y0 + y)
            if clip and not clip(*q): continue
            if under and q in g: continue
            if c == '~': g.pop(q, None)
            else: g[q] = h(pal[c])
    return g

def rot(rows, k=1):
    """격자를 오른쪽으로 90도씩 k번"""
    W = max(map(len, rows)); rows = [r.ljust(W, '.') for r in rows]
    for _ in range(k % 4): rows = [''.join(rows[len(rows) - 1 - y][x] for y in range(len(rows))) for x in range(len(rows[0]))]
    return rows
def flip(rows):
    W = max(map(len, rows)); return [r.ljust(W, '.')[::-1] for r in rows]

def remap(g, cols, rows):
    """줄·칸 되풀이로 키움: cols[i] = 새 칸 i 에 올 원래 칸"""
    return {(i, j): g[c, r] for i, c in enumerate(cols) for j, r in enumerate(rows) if (c, r) in g}

def sheet(frames, w, hh, ox, oy):
    """원래 좌표 (0,0)이 새 칸의 (ox, oy)에 오게"""
    im = Image.new('RGBA', (w * len(frames), hh), (0, 0, 0, 0)); lost = 0
    for i, g in enumerate(frames):
        for (x, y), p in g.items():
            X, Y = x + ox, y + oy
            if 0 <= X < w and 0 <= Y < hh: im.putpixel((i * w + X, Y), tuple(p))
            else: lost += 1
    return im, lost
