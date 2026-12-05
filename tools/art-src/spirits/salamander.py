import math
import numpy as np
from pix import Canvas, Mat, flame

S = 48
SKIN  = Mat(['#3a0c0e', '#6c1514', '#a0241a', '#d2422a', '#f2733a'], outline='#1c0405')
SKIN2 = Mat(['#2a080a', '#4e0f10', '#741a16', '#9a2a1e'], outline='#1c0405')     # far side
BELLY = Mat(['#8a3814', '#c8742a', '#eeac48', '#ffdc88'], outline='#2a0c06')
HORN  = Mat(['#4a2e22', '#7a5a44', '#a8866a', '#d8c0a0'], outline='#1c0e08')
FL_O  = Mat(['#f2501a', '#ff7a22'], edge=False, outline='#8a1a06')
FL_M  = Mat(['#ffb02a', '#ffd246'], edge=False)
FL_C  = Mat(['#fff2b8', '#ffffff'], edge=False)
FLAMES = (FL_O, FL_M, FL_C)
LAVA = '#ffb43a'; LAVA2 = '#ffe8a0'

def pose(mode, k):
    t = k/6; tw = 2*math.pi*t
    P = dict(bob=0.0, lean=0.0, head_dx=0.0, jaw=0.0, tail=0.0, legs=[0, 0, 0, 0], t=t)
    if mode == 'idle':
        P['bob'] = 0.5*math.sin(tw); P['tail'] = 2.0*math.sin(tw)
    elif mode == 'run':
        P['bob'] = -abs(math.sin(tw))*1.2; P['tail'] = 3.0*math.sin(tw + 1); P['lean'] = -4
        P['legs'] = [math.sin(tw), math.sin(tw+math.pi), math.sin(tw+math.pi), math.sin(tw)]
    else:
        a = [0, 0.4, 1.0, 1.0, 0.7, 0.2][k]
        P['head_dx'] = 2.5*a; P['jaw'] = a; P['bob'] = -0.6*a; P['tail'] = 1.5 - 3*a; P['lean'] = 2*a
    return P

def draw(cv, P):
    by = 37 + P['bob']; hd = P['head_dx']; t = P['t']

    # tail: long, curling up behind, big flame at the tip
    tw = P['tail']
    tx = [15, 10, 6.2, 3.8, 3.4, 5.0, 8.0]
    ty = [by-0.5, by+1.2, by+0.6, by-2.8, by-6.8, by-10.2, by-12.0]
    for i in range(2, 7):
        tx[i] += tw*(i-1)/5; ty[i] += abs(tw)*0.12*(i-1)
    cv.stroke(list(zip(tx, ty)), [4.3, 3.7, 3.1, 2.5, 1.9, 1.4, 1.0], SKIN)

    def leg(x, y, ph, mat):
        lift = max(0, ph)*2.6
        sx = ph*2.4
        ex, ey = x + 2.2 + sx*0.5, y + 3.6 - lift*0.3        # elbow juts forward/out
        fx, fy = x + 1.0 + sx, 45.0 - lift
        cv.capsule(x, y, ex, ey, 2.5, 1.9, mat)
        cv.capsule(ex, ey, fx, fy, 1.9, 1.4, mat)
        cv.ellipse(fx+1.3, fy+0.6, 2.4, 1.1, mat)
        for c in (0.2, 1.7, 3.1):
            cv.px(fx+1.2+c, fy+1.5, '#1c0405')

    leg(17, by+1.6, P['legs'][0], SKIN2)
    leg(29.5, by+0.6, P['legs'][2], SKIN2)

    # body: long and low, belly underneath
    cv.ellipse(23, by, 11.2, 4.8, SKIN)
    cv.ellipse(31.6+hd*0.3, by-1.6, 5.0, 4.3, SKIN)
    cv.ellipse(23.5, by+2.9, 9.6, 1.9, BELLY, flat=0.3)

    # head
    hx = 38.4 + hd; hy = by - 5.0
    cv.ellipse(hx, hy, 5.4, 3.8, SKIN)
    cv.ellipse(hx+4.8, hy+0.9, 4.4, 2.4, SKIN)
    cv.ellipse(hx+3.6, hy+3.0 + P['jaw']*1.8, 5.0, 1.4, BELLY, flat=0.3)
    jy = hy + 2.0 + P['jaw']*0.9
    for x in range(int(hx+0), int(hx+9)):
        cv.px(x, jy, '#2a0608')
    if P['jaw'] > 0.3:
        cv.ellipse(hx+5.6, jy+0.8, 2.4, 0.9, FL_C, edge=False)
        cv.px(hx+7.6, jy-0.2, '#fff0d0'); cv.px(hx+5.0, jy-0.2, '#fff0d0')
    # eye: big gold eye with a slit pupil, white glint and a dark socket/brow
    ex, ey = int(hx+0.2), int(hy-1.8)
    for (x, y) in [(ex-1, ey-1), (ex, ey-1), (ex+1, ey-1), (ex+2, ey-1), (ex+3, ey-1), (ex-1, ey), (ex-1, ey+1), (ex+3, ey), (ex+3, ey+1), (ex, ey+2), (ex+1, ey+2), (ex+2, ey+2)]:
        cv.px(x, y, '#2a0608')
    cv.pxs([(ex, ey), (ex+1, ey), (ex+2, ey), (ex, ey+1), (ex+1, ey+1), (ex+2, ey+1)], '#ffcc2a')
    cv.px(ex, ey, '#fffbe0'); cv.px(ex+2, ey+1, '#ff9a1a')
    cv.px(ex+1, ey, '#1a0404'); cv.px(ex+1, ey+1, '#1a0404')
    cv.px(hx+8.6, hy-0.2, '#1c0405')
    cv.px(hx+4.5, hy-1.6, '#f2733a'); cv.px(hx+5.5, hy-1.3, '#f2733a'); cv.px(hx+6.5, hy-1.0, '#f2733a')
    cv.stroke([(hx-1.8, hy-2.8), (hx-4.6, hy-4.6), (hx-7.4, hy-5.0)], [1.3, 0.9, 0.5], HORN)
    cv.stroke([(hx+0.4, hy-3.2), (hx-1.8, hy-5.6), (hx-4.2, hy-6.8)], [1.2, 0.8, 0.45], HORN)

    leg(20.2, by+2.3, P['legs'][1], SKIN)
    leg(32.6+hd*0.3, by+1.4, P['legs'][3], SKIN)

    seams = [[(13, by-0.5), (14, by), (15, by+0.3)], [(19, by-1.5), (20, by-1), (21, by-1), (22, by-0.5)],
             [(26, by-1), (27, by-0.4), (28, by-0.4)], [(31, by-2.6), (32, by-2)], [(7, by+1.2), (8, by+1.6)],
             [(4.4, by-3.5), (4.2, by-4.6)]]
    for sm in seams:
        for j, (x, y) in enumerate(sm):
            cv.px(x, y, LAVA2 if j == len(sm)//2 else LAVA)

    lean = P['lean'] - 1.5
    crest = [(14.5, by-3.6, 7.5, 2.4), (19.5, by-4.4, 12.5, 3.3), (25.0, by-4.5, 13.5, 3.5),
             (30.2+hd*0.3, by-5.3, 10.5, 3.0), (34.0+hd*0.3, by-6.0, 5.5, 2.0)]
    for i, (x, y, h, w) in enumerate(crest):
        flame(cv, x, y+1.6, h, w, t + i*0.21, 21+i, FLAMES, lean=lean)
    flame(cv, tx[-1]+0.4, ty[-1]+1.6, 13, 3.6, t+0.45, 99, FLAMES, lean=lean*0.7)

    rng = np.random.default_rng(int(t*60) + 5)
    for _ in range(4):
        x = rng.uniform(8, 36); y = by - 13 - rng.uniform(0, 8)
        cv.px(x, y, '#ffd060')

def frame(mode, k):
    cv = Canvas(S, S)
    if mode == 'die':
        draw(cv, pose('idle', k))
        img = cv.render()
        p = (k+1)/6
        rng = np.random.default_rng(7)
        noise = rng.random((S, S))
        a = img[..., 3] > 0
        keep = noise > p*0.95
        col = img[..., :3].astype(float)
        dark = np.array([50, 16, 10.])
        img[..., :3] = np.clip(col*(1-p*0.8) + dark*p*0.8, 0, 255)
        img[a & ~keep, 3] = 0
        ys, xs = np.where(a & ~keep)
        for y, x in zip(ys[::9], xs[::9]):
            yy = int(y - p*10)
            if 0 <= yy < S: img[yy, x] = (255, 150 + int(80*rng.random()), 40, 255)
        sink = int(p*3)
        if sink: img = np.roll(img, sink, axis=0); img[:sink] = 0
        return img
    P = pose(mode, k)
    draw(cv, P)
    img = cv.render()
    if mode == 'attack' and 2 <= k <= 4:
        cv2 = Canvas(S, S)
        L = [0, 0, 1.0, 1.4, 1.1, 0][k]
        hx = 38.4 + P['head_dx'] + 8.5
        hy = 37 + P['bob'] - 5.0 + 2.6
        for j in range(6):
            r = 1.4 + j*0.55*L
            cv2.ellipse(min(47.5 - r*0.3, hx + j*1.4*L), hy - j*0.25, r, r*0.8, FL_O, edge=False)
        for j in range(4):
            cv2.ellipse(min(47, hx + j*1.2*L), hy - j*0.2, 0.9 + j*0.4*L, 0.7 + j*0.3*L, FL_M, edge=False)
        cv2.ellipse(hx+0.5, hy, 1.4, 1.0, FL_C, edge=False)
        b = cv2.render(outline=False)
        m = b[..., 3] > 0
        img[m] = b[m]
    return img

def row():
    return [frame(mode, k) for mode in ('idle', 'run', 'attack', 'die') for k in range(6)]
