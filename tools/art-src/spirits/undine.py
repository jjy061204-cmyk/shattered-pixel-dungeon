import math
import numpy as np
from pix import Canvas, Mat, hexc, melt

S = 48
BODY  = Mat(['#235fb4', '#3f8ae0', '#6cb4f6', '#a2d8ff', '#dcf2ff'], alpha=0.92, outline='#0b2a62')
HAIRB = Mat(['#061640', '#0b2862', '#123e88', '#1a58aa', '#2a74c8'], outline='#041030')
VEIL  = Mat(['#1c5cb0', '#3a8ade', '#6ab6f6', '#b2e2ff'], alpha=0.85, outline='#0b2a62')
FOAM  = Mat(['#8ccaf8', '#d0f0ff', '#ffffff'], alpha=0.95, edge=False, outline='#235fb4')
SHEEN = '#e8f8ff'

PAL = {
    'O': '#041030', 'H': '#0f3578', 'h': '#174ea0', 'j': '#2470c8', 'J': '#4c9ae6',
    'S': '#6aa8e2', 's': '#a2d4f8', 'w': '#d2eeff', 'W': '#f4fbff',
    'l': '#061a48', 'e': '#1a4fb0', 'E': '#46a0f0', '*': '#ffffff', 'm': '#4a74c4',
    'Q': '#0b2a62', 'B': '#235fb4', 'b': '#3f8ae0', 'c': '#6cb4f6', 'C': '#a2d8ff', 'D': '#dcf2ff',
    'p': '#c8d4ee', 'P': '#ffffff',
}
ALPHA = {'B': 235, 'b': 235, 'c': 235, 'C': 235, 'D': 240, 'Q': 240}

HEAD = [
    "....OOOOO.....",
    "..OOhjjjhOO...",
    ".OhjJJjjjhhO..",
    "OhjjjhhhhhhhO.",
    "OhhjhhhhjhhhhO",
    "OhhhhhhjhhhhhO",
    "OhhhhHhsHwswhO",
    "OHhhHswwwwwwsO",
    "OHhhHsllwwllwO",
    "OHhhHse*wwe*sO",
    "OHHhHSsEwwsEsO",
    "OHHhHSssswswO.",
    ".OHHhSsssmsO..",
    ".OHHHOSsssO...",
    "..OHHHOSSO....",
    "...OOO.OO.....",
]
HEAD_BLINK = {8: "OHhhHswwwwwwwO", 9: "OHhhHsllwwllsO", 10: "OHHhHSswwwsssO"}
# pearl hair ornament drawn over the head
PEARL = [(3, 1, 'p'), (4, 1, 'P'), (3, 2, 'p')]

TORSO = [
    ".....OssO....",
    "....OSswO....",
    "..QQbcCcbQQ..",
    ".QbcCDCcccbQ.",
    ".QbcCCcccCcbQ",
    ".QbbcccbcCCbQ",
    "..QbbccbbccbQ",
    "..QBbcccbbbQ.",
    "...QBbccbbQ..",
    "...QBbccbbQ..",
    "..QBbbcccbbQ.",
    ".QBbbccccbbbQ",
]

def stamp(cv, rows, ox, oy, override=None):
    for j, r in enumerate(rows):
        if override and j in override: r = override[j]
        for i, ch in enumerate(r):
            if ch in PAL:
                cv.px(ox+i, oy+j, PAL[ch], ALPHA.get(ch, 255))

def pose(mode, k):
    t = k/6; tw = 2*math.pi*t
    P = dict(t=t, bob=0.0, lean=0.0, arm=0.0, flow=1.0, blink=False)
    if mode == 'idle':
        P['bob'] = 0.8*math.sin(tw); P['blink'] = (k == 4)
    elif mode == 'run':
        P['bob'] = 0.5*math.sin(2*tw); P['lean'] = 2.0; P['flow'] = 1.6
    elif mode == 'attack':
        P['arm'] = [0.2, 0.6, 1.0, 1.0, 0.7, 0.3][k]; P['lean'] = 0.8*P['arm']
    return P

def draw(cv, P):
    t = P['t']; tw = 2*math.pi*t; b = round(P['bob']); ln = round(P['lean']); fl = P['flow']
    hx0, hy0 = 21 + ln, 3 + b                 # head grid origin
    tx0, ty0 = hx0 + 1, hy0 + 14              # torso grid origin

    # ---- long hair behind: broad flowing mass sweeping back and down with lighter strand bands ----
    sway = math.sin(tw)*1.4
    def hair_curve(off, spread, length, ph):
        pts = []
        for i in range(10):
            f = i/9
            x = hx0 + 4 - off - f*spread*fl - math.sin(f*3.4 + tw + ph)*1.5*f - sway*f
            y = hy0 + 4 + f*length - (fl - 1)*f*7
            pts.append((x, y))
        return pts
    outer = hair_curve(2, 11, 30, 0.0)
    inner = hair_curve(-2, 4.5, 24, 0.6)
    cv.poly([(hx0+5, hy0+1)] + outer + inner[::-1], HAIRB, shade=0.5)
    # strand bands
    for k_, (off, spread, length, ph) in enumerate([(1, 9, 28, 0.3), (0, 7, 26, 0.45)]):
        pts = hair_curve(off, spread, length, ph)
        for i in range(2, len(pts)-2):
            (x0, y0), (x1, y1) = pts[i], pts[i+1]
            for q in range(4):
                cv.px(x0 + (x1-x0)*q/4, y0 + (y1-y0)*q/4, '#1a58aa' if k_ == 0 else '#2a74c8')
    # wavy curled ends
    ex_, ey_ = outer[-1]
    cv.stroke([(ex_+1.5, ey_-3), (ex_-0.5, ey_), (ex_+1.0, ey_+2.2)], [1.8, 1.2, 0.6], HAIRB)
    cv.px(ex_+2.2, ey_+4, '#4c9ae6'); cv.px(ex_+2.2, ey_+5, '#a2d8ff')

    # ---- water column from the hips down into a pool ----
    cv.ellipse(26 + ln*0.3, 45.3, 10.5, 2.0, VEIL, flat=0.3)
    col = []
    for i in range(8):
        f = i/7
        x = tx0 + 6.5 - f*3.0 + math.sin(tw + f*5.5)*1.4*f
        y = ty0 + 11 + f*(44 - ty0 - 11)
        col.append((x, y))
    cv.stroke(col, [6.0, 5.6, 4.8, 3.8, 3.0, 2.6, 3.0, 4.4], BODY)
    for i in range(4):
        f = ((i/4) + t*0.5) % 1.0
        x = tx0 + 6.5 - f*3.0 + math.sin(tw + f*5.5)*1.4*f
        y = ty0 + 11 + f*(44 - ty0 - 11)
        w = 5.0 - f*2.0
        for dx in range(-int(w)+1, int(w)):
            cv.px(x + dx, y - dx*0.45, SHEEN if dx > 0 else '#a2d8ff')
    rr = (t*4) % 4
    for a_ in range(0, 360, 30):
        ra = math.radians(a_)
        cv.px(26 + ln*0.3 + math.cos(ra)*(4 + rr*1.6), 45.4 + math.sin(ra)*(0.8 + rr*0.25), '#d0f0ff', 200)

    # flowing veil skirt with a wavy hem
    hem = []
    for i in range(9):
        f = i/8
        hem.append((tx0 - 1.5 + f*16, ty0 + 17 + math.sin(f*9 + tw*1.5)*1.3 + (1 - abs(f - 0.5)*2)*1.5))
    cv.poly([(tx0+2, ty0+9), (tx0+11, ty0+9), (tx0+14.5, ty0+14)] + hem[::-1] + [(tx0-2.5, ty0+14)], VEIL)
    for i in range(len(hem)-1):
        cv.px(hem[i][0], hem[i][1]-1, '#b2e2ff')

    # far arm along the side
    cv.stroke([(tx0+1.5, ty0+3), (tx0+0.2, ty0+7), (tx0+0.8, ty0+11)], [1.0, 0.9, 0.8], BODY)

    # torso and head (hand-drawn)
    stamp(cv, TORSO, tx0, ty0)
    stamp(cv, HEAD, hx0, hy0, HEAD_BLINK if P['blink'] else None)
    for (x, y, c) in PEARL: cv.px(hx0+x, hy0+y, PAL[c])
    # front lock over the near shoulder
    lk = math.sin(tw)*0.6
    cv.stroke([(hx0+12.5, hy0+11), (hx0+13.4, hy0+15), (hx0+12.8+lk, hy0+19), (hx0+13.4+lk, hy0+22)],
              [1.2, 1.1, 0.9, 0.5], HAIRB)

    # near arm: shoulder -> elbow -> hand (reaches forward on attack)
    a = P['arm']
    sx, sy = tx0 + 10.5, ty0 + 3
    elx, ely = sx + 1.2 + a*2.4, sy + 4 - a*3.0
    hdx, hdy = elx + 1.8 + a*3.4, ely - 2.0 - a*0.4
    cv.capsule(sx, sy, elx, ely, 1.1, 0.95, BODY)
    cv.capsule(elx, ely, hdx, hdy, 0.95, 0.8, BODY)
    cv.px(hdx+1, hdy, '#d2eeff'); cv.px(hdx, hdy, '#a2d4f8')

    # drifting droplets
    rng = np.random.default_rng(3)
    for i in range(5):
        ox, oy, sp = rng.uniform(12, 42), rng.uniform(10, 42), rng.uniform(0.5, 1.0)
        yy = (oy - t*12*sp) % 34 + 8
        cv.px(ox, yy, '#dcf2ff', 220); cv.px(ox, yy+1, '#4a9ce6', 180)
    return (hdx, hdy)

def frame(mode, k):
    cv = Canvas(S, S)
    if mode == 'die':
        draw(cv, pose('idle', 0))
        img = cv.render()
        p = (k+1)/6
        out = melt(img, p, 26)
        out[..., 3] = (out[..., 3].astype(float)*(1 - p*0.85)).astype(np.uint8)
        rng = np.random.default_rng(k)
        for _ in range(int(16*(1-p)) + 4):
            x = int(rng.uniform(12, 40)); y = int(46 - rng.uniform(0, 16)*(1 - p*0.7))
            out[y, x] = (210, 240, 255, 230)
        return out
    P = pose(mode, k)
    hand = draw(cv, P)
    if mode == 'attack' and k >= 1:
        hx, hy = hand
        if k <= 2:
            r = [0, 1.4, 2.4][k]
            cv.ellipse(hx+2.0, hy-0.5, r, r, FOAM, edge=False)
            cv.px(hx+1.5, hy-1.5, '#ffffff')
        else:
            L = [0, 0, 0, 10, 12, 7][k]
            for i in range(int(L)):
                x = hx + 2 + i
                cv.ellipse(x, hy - 0.5 + math.sin(i*0.9)*0.4, 0.9, 1.4 if i < L - 3 else 0.9, FOAM, edge=False)
            cv.ellipse(min(46, hx + 2 + L), hy - 0.5, 2.0, 2.0, FOAM, edge=False)
    return cv.render()

def row():
    return [frame(mode, k) for mode in ('idle', 'run', 'attack', 'die') for k in range(6)]
