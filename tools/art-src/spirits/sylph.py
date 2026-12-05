import math
import numpy as np
from pix import Canvas, Mat, hexc, over

S = 48
SKIN  = Mat(['#c48a74', '#e8b89a', '#f8d8c0', '#fff0e4'], outline='#3a2224')
HAIR  = Mat(['#14523c', '#1e6a4e', '#2e9a66', '#5cc888', '#a0eab0'], outline='#0a2a20')
DRESS = Mat(['#1e6a5a', '#3a9a8a', '#6ad0b0', '#b0f0d8'], outline='#0e3a32')
WING  = Mat(['#22b0b4', '#46d0cc', '#84ece0', '#ccfff4'], alpha=0.78, outline='#1a8a9c')
WING2 = Mat(['#1a8aa4', '#36b0c4', '#6cd8dc'], alpha=0.62, outline='#166a80')
GUST  = Mat(['#9ce8d4', '#dcfff4', '#ffffff'], alpha=0.8, edge=False)

PAL = {
    'O': '#0e2a26', 'H': '#1e6a4e', 'h': '#2e9a66', 'j': '#5cc888', 'J': '#a0eab0',
    'S': '#e8b89a', 's': '#f8d8c0', 'w': '#fff0e4', 'R': '#c48a74',
    'l': '#123a30', 'e': '#2aa070', 'E': '#7ae8b8', '*': '#ffffff', 'm': '#d07a70', 'k': '#f0a0a0',
    'D': '#1e6a5a', 'd': '#3a9a8a', 'c': '#6ad0b0', 'C': '#b0f0d8',
    'f': '#ffe070', 'F': '#ffffff', 'p': '#ff9ad0',
}

HEAD = [
    "...OOOOOO.....",
    "..OhjjJjhO....",
    ".OhjJJjjjhO...",
    "OhjjhhhhhhhO..",
    "OhhhhhhjhhhhO.",
    "OHhhhhhhjhhhhO",
    "OHhhhhHhsjshhO",
    "OHhhHsswwswwsO",
    "OHhHSsllwwllwO",
    "OHhHSse*wwe*sO",
    "OHHSSskEwwsEkO",
    ".OHHSssswwmsO.",
    "..OHOSssssO...",
    "...O.OSSSO....",
]
BLINK = {8: "OHhHSswwwwwwwO", 9: "OHhHSsllwwllsO", 10: "OHHSSskswwsskO"}
# flower in the hair
FLOWER = [(5, 1, 'p'), (6, 0, 'p'), (7, 1, 'p'), (6, 2, 'p'), (6, 1, 'f')]
# pointed ear poking out of the hair toward the back
EAR = [(4, 8, 'S'), (3, 7, 's'), (2, 6, 's'), (1, 5, 'R')]

TORSO = [
    "....OssO.....",
    "...OSswO.....",
    "..OSswwsO....",
    "..OSdcCdO....",
    "...OdccdO....",
    "...ODdcO.....",
    "..ODddcdO....",
    ".ODDddccdO...",
    "ODDdddcCcdO..",
    "ODdDddDccdcO.",
    ".O.OD.OdO.OO.",
]

def stamp(cv, rows, ox, oy, override=None):
    for j, r in enumerate(rows):
        if override and j in override: r = override[j]
        for i, ch in enumerate(r):
            if ch in PAL: cv.px(ox+i, oy+j, PAL[ch])

def wing(cv, rx, ry, ang, length, width, mat, droop=0.0):
    """leaf/dragonfly-shaped wing rooted at (rx,ry) pointing at angle ang (deg)"""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    pts = []
    for i in range(9):
        f = i/8
        w = math.sin(f*math.pi)**0.8*width*(1 - 0.25*f)
        pts.append((rx + dx*length*f + nx*w, ry + dy*length*f + ny*w + droop*f*f))
    for i in range(8, -1, -1):
        f = i/8
        w = math.sin(f*math.pi)**0.8*width*0.55
        pts.append((rx + dx*length*f - nx*w, ry + dy*length*f - ny*w + droop*f*f))
    cv.poly(pts, mat)
    # veins
    for i in range(2, 8):
        f = i/8
        cv.px(rx + dx*length*f + nx*0.3, ry + dy*length*f + ny*0.3 + droop*f*f, '#ffffff', 150)
    cv.px(rx + dx*length*0.8 + nx*width*0.4, ry + dy*length*0.8 + ny*width*0.4 + droop*0.64, '#ffffff', 200)

def pose(mode, k):
    t = k/6; tw = 2*math.pi*t
    P = dict(t=t, bob=0.0, lean=0.0, arm=0.0, flap=math.sin(tw), blink=False, leg=0.0, mode=mode, k=k)
    if mode == 'idle':
        P['bob'] = 1.4*math.sin(tw); P['blink'] = (k == 3)
        P['leg'] = 0.5*math.sin(tw + 1)
    elif mode == 'run':
        P['bob'] = 0.8*math.sin(2*tw); P['lean'] = 2.0; P['flap'] = math.sin(2*tw); P['leg'] = 1.6
    elif mode == 'attack':
        P['arm'] = [-0.4, -0.8, 1.0, 1.0, 0.6, 0.2][k]; P['lean'] = max(0, P['arm'])*1.0
        P['bob'] = [0, -1, 0, 0, 0, 0][k]; P['flap'] = [0.5, 1, -1, -0.5, 0, 0.5][k]
    return P

def draw(cv, P, ov=None):
    ov = ov if ov is not None else cv
    t = P['t']; tw = 2*math.pi*t; b = round(P['bob']); ln = round(P['lean'])
    hx0, hy0 = 19 + ln, 4 + b
    tx0, ty0 = hx0 + 2, hy0 + 13


    # wings (behind everything): far pair darker, near pair brighter; flap rotates them
    fl = P['flap']
    rx, ry = tx0 + 2.5, ty0 + 3.5
    wing(cv, rx - 0.5, ry - 0.5, -150 + fl*16, 15, 4.6, WING2)
    wing(cv, rx - 0.5, ry + 1.0, 160 + fl*10, 10, 3.2, WING2, droop=1.5)
    wing(cv, rx, ry, -138 + fl*22, 17, 5.2, WING)
    wing(cv, rx, ry + 1.5, 172 + fl*14, 11, 3.6, WING, droop=2.0)

    # ponytail streaming back in the wind
    pts = []
    for i in range(7):
        f = i/6
        pts.append((hx0 + 3 - f*12 - (P['lean'] > 0)*f*2,
                    hy0 + 3 + f*4 + math.sin(tw*1.0 + f*4.0)*1.6*f))
    cv.stroke(pts, [1.7, 1.9, 1.7, 1.4, 1.1, 0.8, 0.4], HAIR)
    for (x, y) in pts[1:5]: cv.px(x, y - 0.6, '#5cc888')

    # legs: slender, pointed toes, dangling
    lg = P['leg']
    hipx, hipy = tx0 + 5, ty0 + 9.5
    for side, (off, ph) in enumerate([(-1.0, 0.0), (1.2, math.pi)]):
        sw = math.sin(tw + ph)*0.8 if P['mode'] != 'run' else 0
        kx = hipx + off + 0.8 - lg*1.5 + sw*0.5
        ky = hipy + 5.5 - lg*0.6
        fx = kx - 0.5 - lg*2.4 - (side*1.2) + sw
        fy = ky + 5.5 - lg*0.8 - side*0.8
        cv.capsule(hipx + off, hipy, kx, ky, 1.2, 0.95, SKIN)
        cv.capsule(kx, ky, fx, fy, 0.95, 0.6, SKIN)
        cv.px(fx - 0.6, fy + 0.6, '#3a9a8a'); cv.px(fx - 1.2, fy + 1.1, '#1e6a5a')

    # far arm
    cv.stroke([(tx0 + 2.5, ty0 + 3), (tx0 + 1.6, ty0 + 6.5), (tx0 + 2.2, ty0 + 9)], [0.9, 0.8, 0.7], SKIN)

    stamp(cv, TORSO, tx0, ty0)
    stamp(cv, HEAD, hx0, hy0, BLINK if P['blink'] else None)
    for (x, y, c) in EAR: cv.px(hx0 + x, hy0 + y, PAL[c])
    for (x, y, c) in FLOWER: cv.px(hx0 + x, hy0 + y, PAL[c])

    # near arm: graceful, palm forward on attack
    a = P['arm']
    sx, sy = tx0 + 6.5, ty0 + 2.8
    if a < 0:   # wind-up: arm drawn back and up
        elx, ely = sx - 1.0 + a*1.5, sy + 3.0 + a*2.5
        hdx, hdy = elx - 0.5 + a*1.0, ely - 3.0
    else:
        elx, ely = sx + 1.4 + a*2.4, sy + 3.6 - a*2.4
        hdx, hdy = elx + 1.6 + a*3.2, ely + 1.2 - a*2.0
    cv.capsule(sx, sy, elx, ely, 0.95, 0.8, SKIN)
    cv.capsule(elx, ely, hdx, hdy, 0.8, 0.65, SKIN)
    cv.px(hdx + 0.6, hdy, '#fff0e4')

    # drifting leaves
    rng = np.random.default_rng(7)
    for i in range(3):
        ox, oy, sp = rng.uniform(8, 40), rng.uniform(8, 40), rng.uniform(0.6, 1.0)
        x = (ox - t*14*sp) % 40 + 4
        y = oy + math.sin(tw*2 + i)*2
        ov.px(x, y, '#6ad0b0'); ov.px(x + 1, y, '#2e9a66')
    return (hdx, hdy)

def gust(cv, x, y, r, a=1.0):
    """crescent-shaped wind slash"""
    for i in range(-6, 7):
        th = i*0.22
        px_, py_ = x + math.cos(th)*r, y + math.sin(th)*r*1.3
        w = 1.0 - abs(i)/7
        cv.px(px_, py_, '#ffffff', int(255*a*w + 30))
        cv.px(px_ - 1, py_, '#9ce8d4', int(200*a*w))

def swirl(t, alpha=1.0):
    cv = Canvas(S, S); tw = 2*math.pi*t
    for i in range(16):
        a = tw + i*0.4
        r = 5.5 - i*0.12
        cv.px(26 + math.cos(a)*r, 44.6 + math.sin(a)*1.1, '#9ce8d4', int((50 + i*11)*alpha))
    for i in range(12):
        a = -tw*1.3 + i*0.55
        cv.px(26 + math.cos(a)*3.2, 42.9 + math.sin(a)*0.7, '#e8fff8', int((60 + i*12)*alpha))
    return cv.render(outline=False)

def frame(mode, k):
    return over(swirl(k/6, 0.0 if mode == 'die' else 1.0), _frame(mode, k))

def _frame(mode, k):
    cv = Canvas(S, S)
    if mode == 'die':
        draw(cv, pose('idle', 0))
        img = cv.render()
        p = (k + 1)/6
        out = np.zeros_like(img)
        rng = np.random.default_rng(13)
        drift = rng.random(img.shape[:2])
        for y in range(S):
            for x in range(S):
                if img[y, x, 3] == 0: continue
                d = drift[y, x]
                if d < p*1.1 - 0.1:   # this pixel has blown away as a leaf
                    continue
                out[y, x] = img[y, x]
        out[..., 3] = (out[..., 3].astype(float)*(1 - p*0.6)).astype(np.uint8)
        # blown leaves
        lc = Canvas(S, S)
        for i in range(14):
            sx_, sy_ = rng.uniform(14, 34), rng.uniform(6, 40)
            x = sx_ + p*rng.uniform(8, 18); y = sy_ - p*rng.uniform(4, 12)
            if 0 <= x < S - 1 and 0 <= y < S:
                lc.px(x, y, '#6ad0b0' if i % 2 else '#a0eab0', int(255*(1 - p*0.7)))
                lc.px(x + 1, y, '#2e9a66', int(255*(1 - p*0.7)))
        li = lc.render(outline=False)
        m = li[..., 3] > 0
        out[m] = li[m]
        return out
    P = pose(mode, k)
    fx = Canvas(S, S)
    hx, hy = draw(cv, P, fx)
    cv_main = cv; cv = fx
    if mode == 'attack':
        if k == 1:
            for i in range(8):
                a = i*0.8
                cv.px(hx + math.cos(a)*2.4, hy + math.sin(a)*2.4, '#dcfff4', 200)
        if k >= 2:
            d = [0, 0, 2, 7, 12, 17][k]
            gust(cv, hx + 2 + d, hy, 3.0 + k*0.5, 1.0 if k < 5 else 0.5)
            if k >= 3:
                gust(cv, hx + d - 3, hy, 2.4 + k*0.3, 0.6)
    return over(cv_main.render(), fx.render(outline=False))

def row():
    return [frame(mode, k) for mode in ('idle', 'run', 'attack', 'die') for k in range(6)]
