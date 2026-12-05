# 흡혈귀 신부 12x16 — 창백한 얼굴, 검은 머리, 해진 신부 면사포와 드레스, 붉은 장미. 발이 땅에 닿지 않고 떠 다님
from mobs_common import *

W, H = 12, 16

HEAD = part([
    "....GDDDG...",
    "...GDHHHDG..",
    "..GDHAAABH..",
    "..DGHuAuBH..",
    "..DGHBAABH..",
    "..GKHIBvCI..",
], w=W)
HEAD_FANG = part([
    "....GDDDG...",
    "...GDHHHDG..",
    "..GDHAAABH..",
    "..DGHEAEBH..",
    "..DGHBAABH..",
    "..GKHIDZDI..",
], w=W)
HEAD_GLOW = part([
    "....GDDDG...",
    "...GDHHHDG..",
    "..GDHAAABH..",
    "..DGHEAEBH..",
    "..DGHBAABH..",
    "..GKHIBvCI..",
], w=W)
BODY = part([
    "..GKHGDDGI..",
    "..KLIDDDGK..",
    "..L.IGDvGKB.",
    "....LGDGGKAB",
], top=6, w=W)
BODY_ARM_UP = part([
    "..GKHGDDGIAB",
    "..KLIDDDGKA.",
    "..L.IGDvGK..",
    "....LGDGGK..",
], top=6, w=W)
BODY_ARM_OUT = part([
    "..GKHGDDGI..",
    "..KLIDDDGBAA",
    "..L.IGDvGK.B",
    "....LGDGGK..",
], top=6, w=W)
BODY_KISS = part([
    "..GKHGDDAB..",
    "..KLIDDDGK..",
    "..L.IGDvGK..",
    "....LGDGGK..",
], top=6, w=W)
SKIRT = [
    part([
        "....KGDDGK..",
        "...KGDDDGK..",
        "..KGDDGDGGK.",
        "..LKGDGGGKL.",
        "...LKG.GKL..",
        "....L...L...",
    ], top=10, w=W),
    part([
        "....KGDDGK..",
        "...KGDDDGK..",
        "..KGDDGDGGK.",
        "..LKGDGGGKL.",
        "..LKG.GGKL..",
        "...L..K..L..",
    ], top=10, w=W),
]
TRAIL = [
    part([
        "....KGDDGK..",
        "...KGDDDGK..",
        "..KGDDGDGK..",
        ".KGDGGGKL...",
        "LKGG.GKL....",
        "L.L..L......",
    ], top=10, w=W),
    part([
        "....KGDDGK..",
        "...KGDDDGK..",
        "..KGDDGDGK..",
        ".LKGDGGGKL..",
        ".LKG.GKL....",
        "L...L.L.....",
    ], top=10, w=W),
]
VEIL_STREAM = [
    part(["", "..G", ".GD", "GDK", ".GK", "..L"], w=W),
    part(["", ".GD", "GDK", ".DK", "GK.", "L.."], w=W),
]

def idle():
    out = []
    for i, dy in enumerate([0, -1, -1, 0]):
        out.append(compose(W, H, (SKIRT[i % 2], 0, dy), (BODY, 0, dy), (HEAD, 0, dy)))
    return out

def run():
    out = []
    for i in range(4):
        dy = -1 if i % 2 else 0
        out.append(compose(W, H, (VEIL_STREAM[i % 2], 0, dy), (TRAIL[i % 2], 0, dy), (BODY, 1, dy), (HEAD, 1, dy)))
    return out

def attack():
    f0 = compose(W, H, (SKIRT[0], 0, 0), (BODY_ARM_UP, -1, 0), (HEAD, -1, 0))
    f1 = compose(W, H, (TRAIL[0], 0, 0), (BODY_ARM_OUT, 0, 0), (HEAD_FANG, 1, 0))
    f2 = compose(W, H, (SKIRT[1], 0, 0), (BODY, 0, 0), (HEAD, 0, 0))
    return [f0, f1, f2]

def charm():
    f0 = compose(W, H, (SKIRT[0], 0, 0), (BODY_KISS, 0, 0), (HEAD, 0, 0))
    f1 = compose(W, H, (SKIRT[1], 0, -1), (BODY_ARM_UP, 0, -1), (HEAD_GLOW, 0, -1))
    return [f0, f1, f1, f0]

# 사라질 때: 드레스 자락부터 작은 박쥐 떼로 흩어짐
def bats(spots):
    rows = [['.'] * W for _ in range(H)]
    for (x, y, big) in spots:
        shape = [(-1, 0), (1, 0), (0, 1)] if not big else [(-2, -1), (-1, 0), (1, 0), (2, -1), (0, 1), (0, 0)]
        for (dx, dy) in shape:
            if 0 <= x + dx < W and 0 <= y + dy < H:
                rows[y + dy][x + dx] = 'H' if (dx, dy) != (0, 1) else 'I'
    return layer(["".join(r) for r in rows], W, H)

def die():
    f0 = compose(W, H, (SKIRT[0], 0, -1), (BODY_ARM_OUT, 0, -1), (HEAD_GLOW, 0, -1))
    half_skirt = part([
        "....KGDDGK..",
        "...K.DD.GK..",
        "..K..G..G...",
    ], top=10, w=W)
    f1 = compose(W, H, (half_skirt, 0, -1), (BODY, 0, -1), (HEAD_GLOW, 0, -1),
                 (bats([(3, 14, False), (8, 15, False), (10, 12, False)]), 0, 0))
    torso_only = part([
        "..G.HGDDG...",
        "...LI.DDGK..",
        "......D.G...",
    ], top=6, w=W)
    f2 = compose(W, H, (torso_only, 0, -1), (HEAD_GLOW, 0, -1),
                 (bats([(2, 12, True), (9, 11, True), (5, 14, False), (10, 15, False), (1, 8, False)]), 0, 0))
    face_only = part([
        "....G..DG...",
        "...G.HHH.G..",
        "....HA.ABH..",
        "....HE.EB...",
    ], w=W)
    f3 = compose(W, H, (face_only, 0, 0),
                 (bats([(2, 7, True), (9, 6, True), (3, 12, True), (9, 13, False), (6, 10, False)]), 0, 0))
    f4 = bats([(1, 3, True), (10, 2, True), (2, 9, False), (10, 10, True), (6, 6, False)])
    return [f0, f1, f2, f3, f4]

def frames():
    return {'idle': idle(), 'run': run(), 'attack': attack(), 'charm': charm(), 'die': die()}

if __name__ == '__main__':
    fr = frames()
    preview(list(fr.items()), '/home/claude/work/vc2/bride_prev.png', W, H, 10)
