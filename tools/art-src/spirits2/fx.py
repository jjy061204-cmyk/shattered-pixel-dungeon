import math
import sys; sys.path.insert(0, "/home/claude/work/spirits")
import numpy as np
from pix import Canvas, Mat, flame
from proc import over, finish

FL_O = Mat(['#e8401a', '#ff7022'], edge=False, outline='#7a1606')
FL_M = Mat(['#ffa82a', '#ffcc46'], edge=False)
FL_C = Mat(['#fff0b0', '#ffffff'], edge=False)
FLAMES = (FL_O, FL_M, FL_C)
WATER = Mat(['#2f7fd8', '#5ab0f4', '#9cdcff', '#e4f8ff'], alpha=0.9, edge=False, outline='#123c7a')
FOAM = Mat(['#9cdcff', '#ffffff'], alpha=0.95, edge=False, outline='#2a6ab8')
ROCK = Mat(['#4a3a2c', '#7a6048', '#a88866', '#d0b48c'], outline='#20160e')
WIND = Mat(['#7ad8c0', '#c4fff0', '#ffffff'], alpha=0.85, edge=False)

def bbox(img):
    ys, xs = np.where(img[..., 3] > 0)
    return xs.min(), ys.min(), xs.max(), ys.max()

def front(img, frac):
    """right-most opaque x at height fraction frac (0 top .. 1 bottom) of the figure"""
    x0, y0, x1, y1 = bbox(img)
    y = int(y0 + (y1 - y0)*frac)
    xs = np.where(img[y, :, 3] > 0)[0]
    return (xs.max() if len(xs) else x1), y

def anchor(img, frac, push=6):
    """a point just in front of the body's centre line, leaving room for an effect to the right"""
    x0, y0, x1, y1 = bbox(img)
    S = img.shape[0]
    x = min((x0 + x1)/2 + push*S/64, S - 22*S/64)
    return x, y0 + (y1 - y0)*frac

def layer(img, cv, outline=False):
    return over(img, cv.render(outline=outline))

# ---------- ambient ----------
def bubbles(img, t, seed=1, n=5, col1='#e4f8ff', col2='#5ab0f4'):
    S = img.shape[0]; cv = Canvas(S, S)
    x0, y0, x1, y1 = bbox(img)
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(x0 - 3, x1 + 3); ph = rng.uniform(0, 1); sp = rng.uniform(0.7, 1.2)
        f = (ph + t*sp) % 1.0
        y = y1 - f*(y1 - y0 + 4)
        a = int(255*min(1, (1 - f)*2))
        cv.px(x + math.sin(f*6 + i)*1.2, y, col1, a); cv.px(x + math.sin(f*6 + i)*1.2, y + 1, col2, int(a*0.7))
    return layer(img, cv)

def motes(img, t, cols, seed=2, n=4, rise=True):
    S = img.shape[0]; cv = Canvas(S, S)
    x0, y0, x1, y1 = bbox(img)
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(x0 - 4, x1 + 4); ph = rng.uniform(0, 1)
        f = (ph + t) % 1.0
        y = y1 - f*(y1 - y0)*0.9 if rise else y0 + f*(y1 - y0)
        cv.px(x + math.sin(f*7 + i)*1.5, y, cols[i % len(cols)], int(255*min(1, (1 - f)*2.2)))
    return layer(img, cv)

def leaves(img, t, seed=3, n=4):
    S = img.shape[0]; cv = Canvas(S, S)
    x0, y0, x1, y1 = bbox(img)
    rng = np.random.default_rng(seed)
    for i in range(n):
        y = rng.uniform(y0, y1); ph = rng.uniform(0, 1)
        f = (ph + t) % 1.0
        x = x1 + 4 - f*(x1 - x0 + 10)
        yy = y + math.sin(f*9 + i)*2
        a = int(255*min(1, f*3, (1 - f)*3))
        cv.px(x, yy, '#8ce0a0', a); cv.px(x + 1, yy, '#3a9a5a', a)
    return layer(img, cv)

def flames_at(img, pts, t, scale=1.0, seed=0):
    """pts: list of (x, y, h, w, lean)"""
    S = img.shape[0]; cv = Canvas(S, S)
    for i, (x, y, h, w, lean) in enumerate(pts):
        flame(cv, x, y, h*scale, w*scale, t + i*0.17, seed + i, FLAMES, lean=lean)
    return over(img, cv.render(outline=False))

# ---------- attacks ----------
def water_attack(img, k, hand):
    S = img.shape[0]; cv = Canvas(S, S); hx, hy = hand
    if k <= 1:
        r = [1.5, 2.6][k]
        cv.ellipse(hx + 2, hy, r, r, WATER)
        for a in range(0, 360, 60):
            q = math.radians(a + k*30); cv.px(hx + 2 + math.cos(q)*(r + 2.5), hy + math.sin(q)*(r + 2.5), '#e4f8ff', 200)
    elif k <= 4:
        L = [0, 0, 9, 16, 20][k]
        for i in range(int(L)):
            w = 1.6 + 0.6*math.sin(i*0.8 + k)
            cv.ellipse(hx + 2 + i, hy + math.sin(i*0.7)*0.5, 1.0, w, WATER)
        cv.ellipse(min(S - 3, hx + 2 + L), hy, 3.0, 3.0, FOAM)
        cv.px(min(S - 3, hx + 1 + L), hy - 1, '#ffffff')
    else:
        rng = np.random.default_rng(9)
        for _ in range(8):
            cv.px(hx + 14 + rng.uniform(-5, 6), hy + rng.uniform(-5, 4), '#9cdcff', 220)
    return layer(img, cv)

def fire_breath(img, k, mouth):
    S = img.shape[0]; cv = Canvas(S, S); mx, my = mouth
    if k == 1:
        flame(cv, mx + 2, my + 1, 3, 1.5, 0.3, 5, FLAMES, lean=2)
    if 2 <= k <= 4:
        L = [0, 0, 10, 16, 18][k]
        for i in range(0, int(L), 2):
            f = i/max(1, L)
            cv.ellipse(mx + 2 + i, my + math.sin(i*0.9 + k)*0.6, 1.2 + f*2.5, 1.0 + f*2.2, [FL_C, FL_M, FL_O][min(2, int(f*3))])
    if k == 5:
        rng = np.random.default_rng(4)
        for _ in range(7): cv.px(mx + 10 + rng.uniform(-6, 8), my + rng.uniform(-5, 3), '#ffb040', 220)
    return layer(img, cv)

def rock_burst(img, k, at):
    S = img.shape[0]; cv = Canvas(S, S); x, y = at
    if k in (3, 4):
        rng = np.random.default_rng(k)
        for _ in range(6 if k == 3 else 4):
            dx, dy = rng.uniform(0, 7), rng.uniform(-7, 0)*(1 if k == 3 else 1.4)
            cv.ellipse(x + dx, y + dy, 1.2, 1.0, ROCK)
        for i in range(-3, 4):
            cv.px(x + 3 + i*1.5, y + 1, '#c8b08c', 200)
    return layer(img, cv, outline=True)

def wind_slash(img, k, at, big=1.0):
    S = img.shape[0]; cv = Canvas(S, S); x, y = at
    def crescent(cx, cy, r, a):
        for i in range(-7, 8):
            th = i*0.2
            w = 1 - abs(i)/8
            cv.px(cx + math.cos(th)*r, cy + math.sin(th)*r*1.4, '#ffffff', int(255*a*w + 20))
            cv.px(cx + math.cos(th)*r - 1, cy + math.sin(th)*r*1.4, '#8ce8d0', int(220*a*w))
    if k >= 2:
        d = [0, 0, 2, 7, 13, 18][k]*big
        crescent(x + 2 + d, y, (3 + k*0.6)*big, 1.0 if k < 5 else 0.5)
        if k >= 3: crescent(x + d - 3*big, y, (2.4 + k*0.4)*big, 0.6)
    elif k == 1:
        for i in range(8):
            q = i*0.8; cv.px(x + math.cos(q)*3, y + math.sin(q)*3, '#c4fff0', 200)
    return layer(img, cv)

# ---------- deaths ----------
def die_melt(base, pal, ol, k, col=(90, 170, 240)):
    from anim import body, tint
    p = (k + 1)/6
    img = body(base, pal, ol, sy=max(0.08, 1 - 0.9*p*p), sx=1 + 0.35*p)
    img = tint(img, col, 0.4*p)
    img[..., 3] = (img[..., 3]*(1 - 0.8*p)).astype(np.uint8)
    S = base.S; cv = Canvas(S, S)
    cv.ellipse(S/2, S - 3, 4 + 10*p, 1.2 + 0.6*p, WATER)
    return over(cv.render(outline=False), img)

def die_embers(base, pal, ol, k):
    from anim import body, tint
    p = (k + 1)/6
    img = body(base, pal, ol, sy=1 - 0.15*p)
    img = tint(img, (60, 10, 10), 0.6*p)
    rng = np.random.default_rng(5); noise = rng.random(img.shape[:2])
    m = img[..., 3] > 0
    img[m & (noise < p*0.95), 3] = 0
    S = base.S; cv = Canvas(S, S)
    x0, y0, x1, y1 = bbox(body(base, pal, ol))
    for i in range(int(22*(1 - p*0.5))):
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1) - p*rng.uniform(4, 14)
        cv.px(x, y, '#ffb040' if i % 3 else '#ff6020', int(255*(1 - p*0.6)))
    return over(img, cv.render(outline=False))

def die_crumble(base, pal, ol, k):
    from anim import body, tint
    p = (k + 1)/6
    img = body(base, pal, ol, sy=max(0.1, 1 - 0.85*p*p), sx=1 + 0.4*p)
    img = tint(img, (110, 80, 50), 0.5*p)
    rng = np.random.default_rng(6); noise = rng.random(img.shape[:2])
    m = img[..., 3] > 0
    img[m & (noise < p*0.6), 3] = 0
    S = base.S; cv = Canvas(S, S)
    for x in range(int(S/2 - 12), int(S/2 + 12)):
        h = int((1 - ((x - S/2)/12)**2)*4*p) + 1
        for y in range(S - 2 - h, S - 1):
            cv.px(x, y, '#6e5038' if (x + y) % 3 else '#8a6a48')
    return over(cv.render(outline=False), img)

def die_scatter(base, pal, ol, k):
    from anim import body
    p = (k + 1)/6
    img = body(base, pal, ol, dy=-p*3)
    rng = np.random.default_rng(13); noise = rng.random(img.shape[:2])
    m = img[..., 3] > 0
    img[m & (noise < p*1.05 - 0.05), 3] = 0
    S = base.S; cv = Canvas(S, S)
    x0, y0, x1, y1 = bbox(body(base, pal, ol))
    for i in range(18):
        sx, sy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        x = sx + p*rng.uniform(8, 20); y = sy - p*rng.uniform(4, 14)
        a = int(255*(1 - p*0.7))
        cv.px(x, y, '#8ce0a0' if i % 2 else '#c4fff0', a); cv.px(x + 1, y, '#3a9a5a', a)
    return over(img, cv.render(outline=False))
