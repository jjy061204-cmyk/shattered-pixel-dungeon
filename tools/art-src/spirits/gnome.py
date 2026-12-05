import math
import numpy as np
from pix import Canvas, Mat, hexc, melt

S = 48
PAL = {
    'O': '#1e140c',
    'K': '#3e2a1a', 'k': '#5e4026', 'q': '#86603a', 'Q': '#ae8450',
    'g': '#3e6a24', 'G': '#6e9e34', 'v': '#9ccc4a',
    'S': '#8c5634', 's': '#c08050', 'w': '#e2a872',
    'B': '#6e6a60', 'b': '#a8a294', 'W': '#dcd6c6', 'X': '#f4f0e4',
    'e': '#ffb42a', 'E': '#fff0a0',
    'R': '#2e2016', 'r': '#4e3828', 'T': '#6e5038',
    'c': '#ff9a1a', 'C': '#ffe28a', 'Y': '#d8b040', 'L': '#241810',
    'n': '#b0703e', 'N': '#e8a070',
}

# hood + face + beard + body (facing right). Feet are drawn separately.
BODY = [
    "........OO............",
    ".......OCcO...........",
    ".......OcCO...........",
    "......OOkqOO..........",
    ".....OkqQQqkO.........",
    "....OkkqQQqqkO........",
    "...OKkkqqqqqkkO.......",
    "..OKKkkkqqqqkkkO......",
    "..OKKkkkkkkkkkkO......",
    ".OKKkkOOOOOOOkkkO.....",
    ".OKKkOSSsswwwOkkO.....",
    ".OKkkOSSseEswwOkO.....",
    ".OKkkOSSssssNnwO......",
    ".OKkOSSbbWWsNNwO......",
    ".OKkObbWWXWWbswO......",
    ".OKkObWWXXWWWbO.......",
    "OgGgObWWWWWWWbO.......",
    "OgvGOBbWWWWWbBOO......",
    "OkgGkOBbbWWbbBOqkO....",
    "OkkqqkOBbbbbBOqqkkO...",
    "OKkkqqkOBBBBOqQqqkO...",
    "OKkkkqqkOOOOkqqqkkO...",
    ".OLLLLLLLYYLLLLLLO....",
    ".OKkkkqqqkkkqqkkkO....",
    ".OKKkkkqqkkkqqkkKO....",
    "..OGgGgvGgGgvGgGO.....",
    "...OOOOOOOOOOOOO......",
]
BLINK = {11: ".OKkkOSSsssswwOkO....."}

def stamp(cv, rows, ox, oy, override=None):
    for j, r in enumerate(rows):
        if override and j in override: r = override[j]
        for i, ch in enumerate(r):
            if ch in PAL: cv.px(ox+i, oy+j, PAL[ch])

def feet(cv, ox, oy, ph):
    # two stubby boots, lifting alternately
    for side, (fx, base) in enumerate([(3, 0), (10, 0)]):
        lift = max(0, ph if side == 0 else -ph)*2
        x = ox + fx + (ph if side == 0 else -ph)*1.2
        y = oy - lift
        rows = ["OOOOOO.", "OrrrrO.", "ORrrTrOO", "ORRRrrrO", ".OOOOOOO"]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in PAL: cv.px(x+i, y+j, PAL[ch])

def pick(cv, hx, hy, ang):
    """small pickaxe held in the near hand, rotated by ang (deg)"""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    # haft
    for i in range(10):
        x, y = hx + dx*i, hy + dy*i
        cv.px(x, y, '#6e4a2c' if i % 3 else '#4e3420')
        cv.px(x - dy*0.9, y + dx*0.9, '#2a1a10')
    # head (perpendicular at the end)
    ex, ey = hx + dx*9.5, hy + dy*9.5
    px_, py_ = -dy, dx
    for j in range(-4, 5):
        x, y = ex + px_*j, ey + py_*j
        cv.px(x, y, '#c8d0d8' if j < 0 else '#8a96a4')
        cv.px(x + dx*0.9, y + dy*0.9, '#4a5260')
    cv.px(ex + px_*-4, ey + py_*-4, '#ffffff')

def frame(mode, k):
    cv = Canvas(S, S)
    t = k/6; tw = 2*math.pi*t
    ox, oy = 12, 15
    bob = 0; ph = 0; ang = -60; blink = False
    if mode == 'idle':
        bob = 1 if k in (2, 3) else 0
        ang = -62 + (2 if k in (2, 3) else 0)
        blink = (k == 5)
    elif mode == 'run':
        ph = math.sin(tw); bob = -1 if k in (1, 4) else 0
        ang = -50 + 8*math.sin(tw)
    elif mode == 'attack':
        ang = [-70, -110, -150, 10, 25, -20][k]
        bob = [0, -1, -1, 1, 1, 0][k]
    if mode == 'die':
        return die(k)
    feet(cv, ox+2, oy+27, ph)
    # pickaxe behind the arm when raised
    hx, hy = ox+17, oy+20+bob
    if mode == 'attack' and k in (1, 2):
        pick(cv, hx, hy, ang)
    stamp(cv, BODY, ox, oy+bob, BLINK if blink else None)
    # near arm (sleeve) and fist holding the haft
    cv.px(hx-1, hy-1, '#86603a'); cv.px(hx, hy-1, '#86603a'); cv.px(hx-1, hy, '#5e4026')
    if not (mode == 'attack' and k in (1, 2)):
        pick(cv, hx, hy, ang)
    cv.pxs([(hx, hy), (hx+1, hy), (hx, hy+1), (hx+1, hy+1)], '#c08050'); cv.px(hx+1, hy, '#e2a872')
    if mode == 'attack' and k in (3, 4):
        # rocks burst where the pick lands
        a = math.radians(ang); ex, ey = hx + math.cos(a)*10, hy + math.sin(a)*10
        rng = np.random.default_rng(k)
        for _ in range(7):
            cv.px(ex + rng.uniform(-3, 4), ey + rng.uniform(-4, 2), '#a8a294' if rng.random() < 0.5 else '#6e5038')
    # floating motes of earth
    rng = np.random.default_rng(11)
    for i in range(3):
        x = rng.uniform(10, 38); y0 = rng.uniform(20, 44)
        y = 44 - ((44 - y0) + t*8) % 24
        cv.px(x, y, '#ae8450')
    return cv.render()

def die(k):
    cv = Canvas(S, S)
    feet(cv, 14, 42, 0)
    stamp(cv, BODY, 12, 15)
    pick(cv, 29, 35, -60)
    img = cv.render()
    p = (k+1)/6
    out = melt(img, p, 24, spread=0.5)
    # crumble to soil: darken and drop pixels
    rng = np.random.default_rng(5)
    noise = rng.random((S, S))
    m = out[..., 3] > 0
    out[m & (noise < p*0.7), 3] = 0
    col = out[..., :3].astype(float)
    out[..., :3] = np.clip(col*(1 - p*0.4) + np.array([90, 60, 36])*p*0.4, 0, 255)
    # little mound of earth
    mound = Canvas(S, S)
    for x in range(16, 34):
        h = int((1 - ((x-25)/9)**2)*3*p) + 1
        for y in range(46-h, 47):
            mound.px(x, y, '#6e5038' if (x+y) % 3 else '#86603a')
    mi = mound.render(outline=False)
    mm = mi[..., 3] > 0
    out[mm] = mi[mm]
    return out

def row():
    return [frame(mode, k) for mode in ('idle', 'run', 'attack', 'die') for k in range(6)]
