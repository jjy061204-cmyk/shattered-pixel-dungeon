#!/usr/bin/env python3
# Ether effect sheets (48x48 frames, 6 per row, facing +x = toward the target)
#   form_fx.png : 형상 기사 무기별 기본 공격 (10줄)
#   art_fx.png  : 에테르 기사 기술 (0 탄 착탄, 1 섬광 교차 참격, 2 폭발 고리, 3 탄 본체)
import sys, math
import numpy as np
from PIL import Image

S = 48; F = 6
YY, XX = np.mgrid[0:S, 0:S].astype(float)
X = XX + 0.5 - S/2; Y = YY + 0.5 - S/2

PINK = np.array([255,150,225.]); VIOL = np.array([176,130,255.]); BLUE = np.array([110,156,255.])
CYAN = np.array([140,232,255.]); WHITE = np.array([255,255,255.]); GOLD = np.array([255,230,150.])
MAG = np.array([210,90,230.]); DEEP = np.array([110,70,200.])

def grad(t):
    """ether gradient along t in 0..1: pink -> violet -> blue -> cyan"""
    t = np.clip(t, 0, 1)[..., None]
    a = PINK + (VIOL-PINK)*np.clip(t/0.34,0,1)
    b = VIOL + (BLUE-VIOL)*np.clip((t-0.34)/0.33,0,1)
    c = BLUE + (CYAN-BLUE)*np.clip((t-0.67)/0.33,0,1)
    return np.where(t<0.34, a, np.where(t<0.67, b, c))

class Frame:
    def __init__(self):
        self.rgb = np.zeros((S,S,3)); self.a = np.zeros((S,S))
    def add(self, col, alpha):
        alpha = np.clip(alpha, 0, 1)
        if col.ndim == 1: col = np.broadcast_to(col, (S,S,3))
        na = alpha + self.a*(1-alpha)
        safe = np.where(na>0, na, 1)
        self.rgb = (col*alpha[...,None] + self.rgb*(self.a*(1-alpha))[...,None]) / safe[...,None]
        self.a = na
    def img(self):
        out = np.zeros((S,S,4),np.uint8)
        out[...,:3] = np.clip(self.rgb,0,255); out[...,3] = np.clip(self.a*255,0,255)
        return out

def soft(d, w):
    """1 inside, fades over w pixels"""
    return np.clip(1 - d/w, 0, 1)

def disk(f, cx, cy, r, col, alpha=1, feather=1.2):
    d = np.hypot(X-cx, Y-cy) - r
    f.add(col, alpha*soft(np.maximum(d,0), feather)*(d<feather))

def ring(f, cx, cy, r, w, col, alpha=1):
    d = np.abs(np.hypot(X-cx, Y-cy) - r) - w/2
    f.add(col, alpha*soft(np.maximum(d,0), 1.2))

def seg_dist(x0,y0,x1,y1):
    dx,dy = x1-x0, y1-y0; L2 = dx*dx+dy*dy or 1
    t = np.clip(((X-x0)*dx+(Y-y0)*dy)/L2, 0, 1)
    return np.hypot(X-(x0+t*dx), Y-(y0+t*dy)), t

def line(f, x0,y0,x1,y1, w, col, alpha=1, taper=True):
    d,t = seg_dist(x0,y0,x1,y1)
    ww = w*(np.sin(np.pi*t)*0.8+0.2) if taper else w
    f.add(col, alpha*soft(np.maximum(d-ww/2,0), 1.0))

def sparkle(f, cx, cy, r, col=WHITE, alpha=1):
    for ang in (0, 90):
        a = math.radians(ang)
        line(f, cx-r*math.cos(a), cy-r*math.sin(a), cx+r*math.cos(a), cy+r*math.sin(a), 2.0, col, alpha)
    disk(f, cx, cy, 1.1, col, alpha)

def crescent(f, cx, cy, R, thick, a0, a1, reveal=1.0, alpha=1, cols=None, rim=True):
    """arc band centred at (cx,cy) radius R, from angle a0 to a1 (deg), thickest in middle.
       reveal: fraction of arc drawn from a0 side."""
    r = np.hypot(X-cx, Y-cy); ang = np.degrees(np.arctan2(Y-cy, X-cx))
    span = a1 - a0
    t = (ang - a0)/span
    t_lim = reveal
    inside_t = (t>=0)&(t<=t_lim)
    prof = np.sin(np.pi*np.clip(t,0,1))
    th = thick*prof
    u = (r - (R - th))/np.maximum(th, 0.01)
    band = inside_t & (u>=0) & (u<=1.05)
    al = np.where(band, np.clip(u,0,1)**1.3, 0)
    col = grad(t) if cols is None else cols(t)
    f.add(col, alpha*al)
    if rim:
        e = np.abs(r - R) < 0.9
        f.add(WHITE, alpha*0.9*(e & inside_t & (prof>0.15)))

def rot(px, py, deg):
    a = math.radians(deg); return px*math.cos(a)-py*math.sin(a), px*math.sin(a)+py*math.cos(a)

def sheet(rows):
    out = np.zeros((S*len(rows), S*F, 4), np.uint8)
    for j, frames in enumerate(rows):
        for i, fr in enumerate(frames):
            out[j*S:(j+1)*S, i*S:(i+1)*S] = fr.img()
    return out

def anim(fn):
    fs = []
    for i in range(F):
        f = Frame(); fn(f, (i+0.6)/F, i); fs.append(f)
    return fs

# ---------------- form knight basic attacks ----------------
def blade(f, p, i):      # clean ether crescent swept top -> bottom
    rev = min(1, 0.35 + p*1.6); al = 1 if p < 0.6 else (1-p)/0.4
    crescent(f, -10, 0, 21, 11, -62, 62, rev, al)
    if 0.2 < p < 0.9: sparkle(f, 9, -14 + 28*p, 3.5, WHITE, al)

def dagger(f, p, i):     # two quick thin thrusts
    for k, (yo, t0) in enumerate(((-5, 0.0), (5, 0.3))):
        q = (p - t0)/0.55
        if 0 <= q <= 1:
            x1 = -12 + 30*min(1, q*1.6); al = 1 - max(0, q-0.4)/0.6
            line(f, x1-22, yo, x1, yo, 4.2, grad(np.array(0.3 + 0.5*k)), al)
            line(f, x1-12, yo, x1, yo, 2.0, WHITE, al)
            if q > 0.4: sparkle(f, x1, yo, 4, WHITE, al)

def axe(f, p, i):        # heavy wide crescent, deeper colours
    rev = min(1, 0.3 + p*1.5); al = 1 if p < 0.55 else (1-p)/0.45
    cols = lambda t: (MAG + (DEEP-MAG)*np.clip(t,0,1)[...,None])
    crescent(f, -14, -2, 25, 15, -70, 70, rev, al, cols)
    if p > 0.3:
        for k in range(4):
            a = math.radians(-40 + 25*k); r = 10 + 14*p
            disk(f, 8 + r*math.cos(a)*0.5, r*math.sin(a), 1.6, VIOL, al)

def blunt(f, p, i):      # impact star + shock ring
    al = 1 - p
    ring(f, 0, 0, 4 + 16*p, 3.5*(1-p)+1.6, grad(np.array(0.6)), al)
    if p < 0.6:
        n = 8
        for k in range(n):
            a = 2*math.pi*k/n + 0.3
            r0, r1 = 2 + 6*p, 6 + 14*p
            line(f, r0*math.cos(a), r0*math.sin(a), r1*math.cos(a), r1*math.sin(a), 3.2, grad(np.array(k/n)), al)
        disk(f, 0, 0, 4*(1-p)+1, WHITE, al)

def pole(f, p, i):       # long piercing thrust through the target
    q = min(1, p*1.7); al = 1 if p < 0.6 else (1-p)/0.4
    xt = -22 + 42*q
    line(f, -22, 0, xt, 0, 4.0, grad(np.array(0.75)), al, taper=False)
    line(f, max(-22, xt-16), 0, xt, 0, 2.0, WHITE, al, taper=False)
    # diamond tip
    d = np.abs(X-xt)/5 + np.abs(Y)/3
    f.add(WHITE, al*soft(np.maximum(d-1,0), 0.4))
    if p > 0.35: ring(f, 4, 0, 3 + 10*(p-0.35), 2.0, CYAN, al*0.8)

def whip(f, p, i):       # travelling S-curve lash and a crack
    q = min(1, p*1.6); al = 1 if p < 0.6 else (1-p)/0.4
    pts = []
    for k in range(40):
        t = k/39
        if t > q: break
        x = -22 + 40*t; y = 7*math.sin(t*2*math.pi*1.2 + 0.5)*(1-t*0.5)
        pts.append((x, y))
    for k in range(len(pts)-1):
        c = grad(np.array(k/39))
        line(f, *pts[k], *pts[k+1], 3.2, c, al, taper=False)
    if q >= 1 and p < 0.9:
        sparkle(f, pts[-1][0], pts[-1][1], 6, WHITE, al)

def shield(f, p, i):     # flat bash wall with push lines
    al = 1 if p < 0.5 else (1-p)/0.5
    xo = -6 + 8*min(1, p*2)
    crescent(f, xo-30, 0, 32, 8, -38, 38, 1, al, lambda t: (BLUE + (CYAN-BLUE)*np.clip(t,0,1)[...,None]))
    for yo in (-10, 0, 10):
        line(f, xo-14, yo, xo-4, yo, 2.2, CYAN, al*0.85)
    if p < 0.5: disk(f, xo+2, 0, 2.5*(1-p*2)+0.5, WHITE, al)

def fist(f, p, i):       # three quick jabs
    for k, (cx, cy, t0) in enumerate(((-4, -5, 0.0), (2, 4, 0.22), (6, -1, 0.44))):
        q = (p - t0)/0.45
        if 0 <= q <= 1:
            al = 1 - q
            disk(f, cx, cy, 3 + 4*q, grad(np.array(0.1 + 0.3*k)), al*0.9)
            disk(f, cx, cy, 1.6*(1-q)+0.6, WHITE, al)
            ring(f, cx, cy, 4 + 6*q, 1.8, WHITE, al)
            line(f, cx-12, cy, cx-5, cy, 2.0, WHITE, al*0.7)

def crossbow(f, p, i):   # bolt streak then impact spark
    q = min(1, p*2.2)
    if q < 1:
        xt = -24 + 26*q
        line(f, xt-18, 0, xt, 0, 3.0, BLUE, 0.9, taper=False)
        line(f, xt-7, 0, xt, 0, 2.0, WHITE, 1, taper=False)
    else:
        r = (p - 0.45)/0.55; al = 1 - r
        sparkle(f, 2, 0, 5 + 6*r, WHITE, al)
        ring(f, 2, 0, 3 + 9*r, 2.2, CYAN, al)

def raw(f, p, i):        # little ether splash
    al = 1 - p
    disk(f, 0, 0, 4*(1-p)+1.5, grad(np.array(0.4)), al)
    for k in range(6):
        a = 2*math.pi*k/6 + 0.4; r = 3 + 12*p
        disk(f, r*math.cos(a), r*math.sin(a)*0.8, 2.2*(1-p)+0.8, grad(np.array(k/6)), al)

FORM_ROWS = [blade, dagger, axe, blunt, pole, whip, shield, fist, crossbow, raw]

# ---------------- ether knight arts ----------------
def spark_hit(f, p, i):  # prismatic starburst
    al = 1 - p
    for k in range(8):
        a = 2*math.pi*k/8; L = (5 + 13*p)*(1.0 if k % 2 == 0 else 0.6)
        line(f, 0, 0, L*math.cos(a), L*math.sin(a), 3.4, grad(np.array(k/8)), al)
    ring(f, 0, 0, 3 + 12*p, 2.0, WHITE, al*0.8)
    disk(f, 0, 0, 3*(1-p)+0.5, WHITE, al)

def flash_hit(f, p, i):  # X cross slash with a forward flash line
    al = 1 if p < 0.5 else (1-p)/0.5
    q = min(1, p*2.5)
    for (sx, sy) in ((1, 1), (1, -1)):
        x0, y0 = -14*sx, -14*sy*1.0
        line(f, -15, -15*sy, -15 + 30*q, (-15 + 30*q)*sy, 4.4, CYAN, al)
        line(f, -15, -15*sy, -15 + 30*q, (-15 + 30*q)*sy, 2.0, WHITE, al)
    if p > 0.2: line(f, -23, 0, 23, 0, 2.2, WHITE, al*0.7)
    if p > 0.3: sparkle(f, 0, 0, 5*(1-p)+2, WHITE, al)

def nova_ring(f, p, i):  # big ring with radial spikes (radial, drawn scaled up)
    al = 1 - p**1.5
    R = 5 + 17*p
    ring(f, 0, 0, R, 4.2*(1-p)+1.6, grad(np.array(0.15 + 0.7*p)), al)
    ring(f, 0, 0, R*0.72, 1.6, WHITE, al*0.6)
    for k in range(12):
        a = 2*math.pi*k/12 + p
        line(f, (R-3)*math.cos(a), (R-3)*math.sin(a), (R+5)*math.cos(a), (R+5)*math.sin(a), 2.4, grad(np.array(k/12)), al*0.9)

def bolt_body(f, p, i):  # spinning prismatic star orb (projectile)
    disk(f, 0, 0, 4.2, grad(np.array(0.5)), 0.9)
    disk(f, 0, 0, 2.4, WHITE, 1)
    a0 = i*15
    for k in range(4):
        a = math.radians(a0 + 90*k); L = 8 if k % 2 == 0 else 6
        line(f, 0, 0, L*math.cos(a), L*math.sin(a), 2.4, grad(np.array(k/4)), 1)

ART_ROWS = [spark_hit, flash_hit, nova_ring, bolt_body]

if __name__ == '__main__':
    root = sys.argv[1]
    Image.fromarray(sheet([anim(fn) for fn in FORM_ROWS]), 'RGBA').save(root + '/effects/form_fx.png')
    Image.fromarray(sheet([anim(fn) for fn in ART_ROWS]), 'RGBA').save(root + '/effects/art_fx.png')
    # previews on dark bg
    for name in ('form_fx', 'art_fx'):
        im = Image.open(root + '/effects/%s.png' % name)
        bg = Image.new('RGBA', im.size, (40, 40, 52, 255)); bg.alpha_composite(im)
        bg.resize((im.width*2, im.height*2), Image.NEAREST).save('/home/claude/work/mkfx/%s_view.png' % name)
    print('ok')
