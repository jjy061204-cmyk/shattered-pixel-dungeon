#!/usr/bin/env python3
# Classic 12x15 collector sheet (256x192, 12 armor rows) built on the original hero body frames:
# silver messy hair with spikes and bangs, brass goggles on the forehead,
# and (cloth tier) his black long coat with white trim and a crimson tie/lining.
import sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
a = np.array(Image.open(SRC).convert('RGBA')).astype(np.int16)
out = a.copy()

def C(*v): return np.array(list(v) + [255], np.int16)

# original hair colours -> silver (slightly cool)
HAIR = {
    (133, 73, 12): C(104, 102, 120),   # outline
    (171, 94, 16): C(168, 168, 186),
    (98, 55, 9):   C(66, 64, 82),      # darkest outline
    (184, 136, 55): C(204, 204, 218),
    (209, 155, 63): C(236, 236, 246),
}
H_OUT, H_MID, H_LIGHT = HAIR[(133, 73, 12)], HAIR[(171, 94, 16)], HAIR[(184, 136, 55)]
G_DARK, G_BRASS, G_LENS = C(110, 74, 32), C(204, 152, 64), C(62, 118, 128)

# cloth tier -> collector coat
COAT = {
    (251, 242, 231): C(62, 58, 74),
    (247, 230, 209): C(70, 64, 82),
    (201, 193, 185): C(46, 42, 56),
    (165, 159, 152): C(36, 33, 45),
    (158, 146, 134): C(30, 28, 38),
    (107, 99, 91):   C(18, 16, 24),
    (125, 163, 198): C(232, 228, 218),   # trim
    (175, 194, 211): C(206, 200, 188),
    (0, 84, 166):    C(186, 36, 46),     # tie / lining
    (0, 70, 140):    C(128, 26, 36),
    (61, 104, 154):  C(150, 30, 40),
    (0, 19, 77):     C(16, 14, 22),
}

FW, FH = 12, 15
FRONT = {16, 17, 19}
MIRROR = {1}
SKIP = set(range(8, 13))     # death frames show remains only

def key(p): return (int(p[0]), int(p[1]), int(p[2]))

def is_hair(p): return p[3] > 0 and key(p) in HAIR

def put(f, x, y, col):
    if 0 <= x < FW and 0 <= y < FH: f[y, x] = col

def goggles(f, x0, x1, y, l1, l2):
    for x in range(x0, x1 + 1):
        put(f, x, y, G_BRASS)
    put(f, x0, y, G_DARK); put(f, x1, y, G_DARK)
    put(f, l1, y, G_LENS); put(f, l2, y, G_LENS)

def edit_side(f, ax, ay, read=False):
    # goggles pushed up on top of the head, a messy cowlick behind them
    if read:
        goggles(f, ax, ax + 4, ay, ax + 1, ax + 3)
    else:
        goggles(f, ax, ax + 5, ay, ax + 1, ax + 4)
    # bangs hanging over the forehead
    put(f, ax + (0 if read else 1), ay + 2, H_LIGHT)
    if not read: put(f, ax + 2, ay + 2, H_MID)

def edit_front(f, bx, by):
    goggles(f, bx, bx + 4, by, bx + 1, bx + 3)
    put(f, bx, by + 3, H_LIGHT); put(f, bx + 1, by + 3, H_MID)

rows = a.shape[0] // FH
for r in range(rows):
    for i in range(21):
        if i in SKIP: continue
        f = out[r*FH:(r+1)*FH, i*FW:(i+1)*FW].copy()
        if i in MIRROR: f = f[:, ::-1].copy()
        # top hair row and its left end (before recolouring)
        ay = ax = None
        for y in range(FH):
            xs = [x for x in range(FW) if is_hair(f[y, x])]
            if xs:
                ay, ax = y, xs[0]
                break
        if ay is None:
            continue
        # recolour hair only around the head (rows above the eyes)
        for y in range(0, min(FH, ay + 4)):
            for x in range(FW):
                if is_hair(f[y, x]): f[y, x] = HAIR[key(f[y, x])]
        if i in FRONT:
            edit_front(f, ax, ay)
        else:
            edit_side(f, ax, ay, read=(i == 20))
        if r == 1:
            for y in range(FH):
                for x in range(FW):
                    if f[y, x, 3] and key(f[y, x]) in COAT: f[y, x] = COAT[key(f[y, x])]
        if i in MIRROR: f = f[:, ::-1].copy()
        out[r*FH:(r+1)*FH, i*FW:(i+1)*FW] = f

# class armour: the same coat as a master collector's - gold trim, violet lining
GOLD = {(232, 228, 218): C(236, 196, 92), (206, 200, 188): C(196, 150, 56),
        (186, 36, 46): C(150, 70, 196), (128, 26, 36): C(98, 40, 140), (150, 30, 40): C(120, 52, 168)}
row6 = out[FH:2*FH].copy()
for y in range(FH):
    for x in range(row6.shape[1]):
        k = key(row6[y, x])
        if row6[y, x, 3] and k in GOLD: row6[y, x] = GOLD[k]
for i in SKIP:   # keep the class armour row's own death frames
    row6[:, i*FW:(i+1)*FW] = out[6*FH:7*FH, i*FW:(i+1)*FW]
out[6*FH:7*FH] = row6

Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(OUT)
print('ok', out.shape)
