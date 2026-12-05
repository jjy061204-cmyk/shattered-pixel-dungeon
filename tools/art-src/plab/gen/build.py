#!/usr/bin/env python3
# Builds elementalist_hd.png (80 frames, 64x64) from the PixelLab output anim16.png.
# Faces are never hand-drawn: open/closed eyes come from the generated frames 1 and 2.
import sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
im = np.array(Image.open(SRC).convert('RGBA')).astype(np.int16)
def F(i): return im[(i//4)*64:(i//4)*64+64, (i%4)*64:(i%4)*64+64].copy()

EMPTY = np.zeros((64, 64, 4), np.int16)
EYE = (slice(16, 23), slice(28, 42))      # eye rect (rows 16-22, cols 28-41)

def with_eyes(base, donor, rows=None):
    out = base.copy()
    r0 = 16 if rows is None else rows[0]
    r1 = 23 if rows is None else rows[1]
    out[r0:r1, 28:42] = donor[r0:r1, 28:42]
    return out

# ---- sources (frames 0-3 share the same head position) ----
S0, S1, S2, S3 = F(0), F(1), F(2), F(3)
OPEN = S1
CLOSED = with_eyes(S1, S2)
HALF = with_eyes(S1, S2, (16, 20))
NOWAND = with_eyes(S2, S1)                 # hand at side, eyes open
NOWAND_HALF = with_eyes(NOWAND, S2, (16, 20))
S0_HALF = with_eyes(S0, S2, (16, 20))
S0_CLOSED = with_eyes(S0, S2)
S3_CLOSED = with_eyes(S3, S2)

# ---- pixel operations ----
def shift(a, dx, dy):
    out = EMPTY.copy()
    h, w = 64, 64
    ys = slice(max(0, dy), min(h, h+dy)); ys2 = slice(max(0, -dy), min(h, h-dy))
    xs = slice(max(0, dx), min(w, w+dx)); xs2 = slice(max(0, -dx), min(w, w-dx))
    out[ys, xs] = a[ys2, xs2]
    return out

def sink(a, r, n=1):
    """rows above r move down n (row r..r+n-1 removed)"""
    out = a.copy()
    if n > 0:
        out[n:r+n] = a[0:r]
        out[0:n] = 0
    elif n < 0:
        n = -n
        out[0:r-n+1] = a[n:r+1]
    return out

def band(a, r0, r1, dx):
    out = a.copy()
    seg = a[r0:r1+1]
    out[r0:r1+1] = 0
    if dx >= 0:
        out[r0:r1+1, dx:] = seg[:, :64-dx]
    else:
        out[r0:r1+1, :64+dx] = seg[:, -dx:]
    return out

def lift_leg(a, x0, x1, n):
    if n <= 0: return a
    out = a.copy()
    out[55:63-n, x0:x1] = a[55+n:63, x0:x1]
    out[63-n:64, x0:x1] = 0
    return out

def put(a, pts, col):
    for x, y in pts:
        if 0 <= x < 64 and 0 <= y < 64:
            a[y, x] = col
    return a

G_WHITE = (238, 255, 214, 255)
G_LIGHT = (176, 236, 120, 255)
G_MID = (104, 186, 70, 255)
G_DARK = (52, 110, 44, 255)

def orb(a, x, y, size):
    a = a.copy()
    if size == 1:
        put(a, [(x, y)], G_LIGHT)
    elif size == 2:
        put(a, [(x-1, y), (x+1, y), (x, y-1), (x, y+1)], G_MID)
        put(a, [(x, y)], G_WHITE)
    else:
        put(a, [(x-2, y), (x+2, y), (x, y-2), (x, y+2)], G_MID)
        put(a, [(x-1, y-1), (x+1, y-1), (x-1, y+1), (x+1, y+1)], G_LIGHT)
        put(a, [(x-1, y), (x+1, y), (x, y-1), (x, y+1)], G_LIGHT)
        put(a, [(x, y)], G_WHITE)
    return a

def sparks(a, cx, cy, r, n, seed):
    a = a.copy()
    rng = np.random.default_rng(seed)
    for k in range(n):
        ang = 2*np.pi*k/n + rng.uniform(-0.3, 0.3)
        rr = r * rng.uniform(0.7, 1.1)
        x, y = int(round(cx + rr*np.cos(ang))), int(round(cy + rr*np.sin(ang)))
        put(a, [(x, y)], G_WHITE if k % 3 == 0 else G_LIGHT)
        if r < 6 and k % 2 == 0:
            put(a, [(x+1, y)], G_MID)
    return a

def leaf(a, x, y, flip=False):
    a = a.copy()
    put(a, [(x, y), (x+(-1 if flip else 1), y-1)], G_MID)
    put(a, [(x+(-1 if flip else 1), y)], G_DARK)
    return a

def scroll(a, stage, glow=False):
    a = a.copy()
    P = (246, 236, 206, 255); P2 = (222, 204, 166, 255); E = (120, 84, 52, 255); O = (40, 26, 20, 255)
    if stage == 0:      # rolled
        for y in range(34, 42):
            put(a, [(31, y), (34, y)], O)
            put(a, [(32, y)], P); put(a, [(33, y)], P2)
        put(a, [(32, 33), (33, 33), (32, 42), (33, 42)], O)
    else:
        w = 6 if stage == 1 else 12
        x0 = 33 - w//2; x1 = x0 + w
        for y in range(34, 41):
            for x in range(x0, x1):
                a[y, x] = P if (y - 34) % 2 == 0 or x in (x0, x1-1) else P2
        for x in range(x0, x1):
            put(a, [(x, 33), (x, 41)], O)
        for y in range(33, 42):
            put(a, [(x0-1, y), (x1, y)], E)
        if stage == 2:
            for y in (35, 37, 39):
                put(a, [(x, y) for x in range(x0+2, x1-2)], (150, 130, 110, 255))
        if glow:
            put(a, [(x0-2, 36), (x1+1, 37), (x0+2, 32), (x1-3, 42)], G_LIGHT)
            put(a, [(x0-2, 38), (x1+1, 35)], G_WHITE)
    return a

def rotate(a, angle):
    """rotate CCW about the feet, settle on the ground"""
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    big = Image.new('RGBA', (192, 192)); big.paste(img, (64, 64))
    if angle == 90:
        r = big.transpose(Image.ROTATE_90)
    else:
        r = big.rotate(angle, resample=Image.NEAREST, center=(64+32, 64+62))
    bb = r.getbbox()
    crop = r.crop(bb)
    out = Image.new('RGBA', (64, 64))
    w, h = crop.size
    out.paste(crop, ((64 - w)//2 - (6 if angle >= 45 else 0), 63 - h))
    return np.array(out).astype(np.int16)

frames = [None]*80

# ---- idle 0-11: breathing, head lags a beat, hem sways ----
B = [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0]
H = [0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0]
HEM = [0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0]
def idle(src, t):
    a = sink(src, 52, B[t])
    rel = H[t] - B[t]
    if rel: a = sink(a, 31 + B[t], rel)
    if HEM[t]: a = band(a, 53, 56, HEM[t])
    return a
for t in range(12):
    frames[t] = idle(OPEN, t)
frames[77] = idle(HALF, 6)
frames[78] = idle(CLOSED, 6)
frames[79] = idle(HALF, 6)

# ---- run 12-19: whole body bobs as one piece, feet alternate under the skirt, hem swings with the steps ----
UP = [0, 1, 1, 0, 0, 1, 1, 0]
LL = [0, 1, 2, 1, 0, 0, 0, 0]
RL = [0, 0, 0, 0, 0, 1, 2, 1]
HEMX = [0, 0, 1, 1, 0, 0, -1, -1]
for k in range(8):
    a = OPEN
    if HEMX[k]: a = band(a, 50, 54, HEMX[k])
    if UP[k]: a = sink(a, 54, -1)
    a = lift_leg(a, 25, 32, LL[k])
    a = lift_leg(a, 32, 40, RL[k])
    if LL[k] == 2: a = band(a, 55, 62, 0)
    frames[12 + k] = a

# ---- die 20-27 ----
frames[20] = band(shift(CLOSED, -1, 0), 0, 30, -1)
k1 = sink(CLOSED, 52, 2)
frames[21] = k1
k2 = sink(CLOSED, 52, 4)
frames[22] = rotate(k2, 15)
frames[23] = rotate(k2, 40)
frames[24] = rotate(k2, 70)
lying = rotate(k2, 90)
frames[25] = shift(lying, 0, -2)
frames[26] = lying
frames[27] = lying

# ---- attack 28-35 (wand from generated frames 0,1,3) ----
TIP1 = (58, 19); TIP3 = (60, 33)
frames[28] = S0
frames[29] = sink(S0, 52, 1)
a = sink(S1, 54, -1); frames[30] = orb(a, TIP1[0], TIP1[1]-1, 2)
frames[31] = orb(S1, TIP1[0], TIP1[1], 3)
frames[32] = orb(S3, TIP3[0]-1, TIP3[1], 3)
a = sparks(S3, TIP3[0]-2, TIP3[1], 4, 8, 1)
frames[33] = leaf(leaf(a, 56, 28), 55, 40, True)
a = sparks(S3, TIP3[0]-2, TIP3[1], 7, 6, 2)
frames[34] = leaf(leaf(a, 58, 25), 53, 44, True)
frames[35] = S1

# ---- operate 36-41: bow a little, fiddle hands at the waist ----
ob = sink(S0_HALF, 31, 1)
frames[36] = ob
frames[37] = band(ob, 39, 43, 1)
frames[38] = ob
frames[39] = band(ob, 39, 43, -1)
frames[40] = sink(ob, 52, 1)
frames[41] = band(sink(ob, 52, 1), 39, 43, 1)

# ---- fly 42-45 ----
for k, (up, hem) in enumerate([(2, 0), (3, 1), (3, 0), (2, -1)]):
    a = shift(OPEN, 0, -up)
    a = band(a, 50 - up, 56 - up, hem)
    frames[42 + k] = a

# ---- read 46-50 ----
frames[46] = scroll(NOWAND, 0)
frames[47] = scroll(NOWAND, 1)
frames[48] = scroll(NOWAND_HALF, 2)
frames[49] = scroll(sink(NOWAND_HALF, 31, 1), 2)
frames[50] = scroll(NOWAND_HALF, 2, glow=True)

# ---- spirit light 51-62: a light drifts to the wand tip, she smiles, it scatters ----
path = [(48, 3, 1), (51, 6, 2), (53, 10, 2), (55, 13, 2), (57, 16, 3)]
for k, (x, y, s) in enumerate(path):
    frames[51 + k] = orb(idle(OPEN, k*2 % 12), x, y, s)
frames[56] = orb(CLOSED, TIP1[0], TIP1[1], 3)
frames[57] = sparks(orb(sink(CLOSED, 54, -1), TIP1[0], TIP1[1]-1, 3), TIP1[0], TIP1[1]-1, 4, 4, 3)
frames[58] = orb(CLOSED, TIP1[0], TIP1[1], 3)
frames[59] = sparks(orb(OPEN, TIP1[0], TIP1[1], 2), TIP1[0], TIP1[1], 4, 8, 4)
frames[60] = sparks(OPEN, TIP1[0]-1, TIP1[1], 7, 8, 5)
frames[61] = sparks(OPEN, TIP1[0]-2, TIP1[1]-1, 10, 5, 6)
frames[62] = OPEN

# ---- curtsy 63-72 ----
KNEE = [0, 1, 2, 3, 3, 3, 3, 2, 1, 0]
HEAD = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0]
for k in range(10):
    src = CLOSED if 3 <= k <= 6 else OPEN
    a = sink(src, 52, KNEE[k])
    if HEAD[k]: a = sink(a, 31 + KNEE[k], 1)
    if 2 <= k <= 6: a = band(a, 47, 53, 0)
    frames[63 + k] = a

# ---- stop 73-76 ----
frames[73] = band(OPEN, 40, 58, 1)
frames[74] = band(sink(OPEN, 52, 1), 44, 58, 1)
frames[75] = band(OPEN, 48, 58, -1)
frames[76] = OPEN

# ---- settle every frame on the ground (generated frames end at row 62) ----
sheet = Image.new('RGBA', (64*80, 64))
for i, f in enumerate(frames):
    assert f is not None, i
    f = shift(f, 0, 1)
    sheet.paste(Image.fromarray(f.clip(0, 255).astype(np.uint8), 'RGBA'), (i*64, 0))
sheet.save(OUT)
print('ok')
