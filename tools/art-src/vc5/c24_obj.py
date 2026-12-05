# 흡혈귀의 성 물건 24칸 폭. 빛은 왼쪽 위, 바깥은 어두운 윤곽선 (원작처럼)
import math, random
from hd import *
from c24 import *

def plinth(o, x0, x1, y0, y1, R=STONE, top=7):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y < y0 + 2:
                t = top + (1 if y == y0 else 0) - (2 if x == x1 else 0)
            else:
                t = top - 2
                if y == y0 + 2: t = top - 1
                if y == y1: t = top - 4
                if x == x0: t += 1
                if x == x1: t -= 1
            o.px(x, y, R[clamp(t, R)])

# ───────────────────────── 갑옷 석상 ─────────────────────────

def armor():
    o = Obj(24, 36)
    o.shadow(14, 34.8, 10, 1.8)
    plinth(o, 4, 19, 31, 35)
    for x in range(10, 14):
        o.px(x, 34, GOLD[3] if x < 13 else GOLD[2])
    for y in range(5, 32):
        o.px(18, y, WOOD[5] if y % 7 else WOOD[4])
    for (y, a, b) in ((0, 18, 18), (1, 17, 18), (2, 17, 19), (3, 17, 19), (4, 18, 18)):
        for x in range(a, b + 1):
            o.px(x, y, IRON[8] if x == a else (IRON[6] if x == 18 else IRON[4]))
    for x in range(16, 21):
        o.px(x, 5, IRON[6] if x < 18 else IRON[4])
    for (x, y, t) in ((19, 7, 5), (20, 7, 5), (21, 7, 4), (19, 8, 4), (20, 8, 3), (19, 9, 3), (21, 8, 2)):
        o.px(x, y, CRIM[t])
    for x in range(19, 22):
        o.px(x, 6, GOLD[3])
    # 다리
    for (lx, rx) in ((8, 10), (13, 15)):
        o.paint(cyl(rect(lx, 22, rx, 24), IRON, 5))
        o.paint(cyl(rect(lx, 26, rx, 29), IRON, 5))
        cx = (lx + rx + 1) / 2.0
        o.paint(sphere(ell(cx, 25.5, 2.0, 1.4), IRON, 6, cx, 25.5, 2.0, 1.4))
    o.paint(cyl(poly([(7, 31), (8, 29.5), (11, 29.5), (11, 31)]), IRON, 4))
    o.paint(cyl(poly([(13, 31), (13, 29.5), (16, 29.5), (17, 31)]), IRON, 4))
    # 허리 비늘판 둘
    for (y0, w0) in ((18, 0), (20, 1)):
        for x in range(8 - w0, 16 + w0):
            u = (x - (8 - w0) + 0.5) / (8 + 2 * w0)
            t = 6 if u < 0.4 else (5 if u < 0.7 else 4)
            o.px(x, y0, IRON[t + 1]); o.px(x, y0 + 1, IRON[t - 1])
    # 왼팔
    o.paint(cyl(rect(5, 13, 6, 17), IRON, 5))
    o.paint(sphere(ell(6, 18.3, 1.8, 1.3), IRON, 6, 6, 18.3, 1.8, 1.3))
    o.paint(cyl(rect(5, 19, 6, 22), IRON, 5))
    o.paint(sphere(ell(6, 23.6, 1.8, 1.5), IRON, 5, 5.6, 23.2, 1.8, 1.5))
    # 가슴판
    chest = poly([(8, 10), (16, 10), (16, 14), (14.8, 18.2), (9.2, 18.2), (8, 14)])
    o.paint(sphere(chest, IRON, 5, 10.8, 12.8, 5.0, 5.6))
    for y in range(11, 18):
        o.px(12, y, IRON[7] if y < 15 else IRON[6]); o.px(13, y, IRON[4])
    for x in range(9, 16):
        o.px(x, 10, GOLD[4] if x < 13 else GOLD[3])
    for x in range(9, 15):
        o.px(x, 18, GOLD[3] if x < 12 else GOLD[2])
    # 오른팔: 창대를 쥠
    o.paint(cyl(rect(16, 13, 17, 16), IRON, 5))
    o.paint(sphere(ell(17, 17.2, 1.6, 1.2), IRON, 6, 17, 17.2, 1.6, 1.2))
    o.paint(cyl(rect(17, 18, 18, 19), IRON, 4))
    o.paint(sphere(ell(18.5, 20.6, 1.9, 1.6), IRON, 5, 18, 20.1, 1.9, 1.6))
    o.px(17, 20, IRON[7]); o.px(19, 21, IRON[3])
    # 어깨받이
    for cx in (6.8, 16.8):
        m = ell(cx, 12.2, 2.8, 2.4)
        o.paint(sphere(m, IRON, 5, cx - 0.5, 11.6, 2.8, 2.4))
        for x in range(int(cx - 2), int(cx + 3)):
            if (x, 14) in m: o.px(x, 14, GOLD[3] if x < cx else GOLD[2])
    # 투구 + 깃털
    o.paint(hcyl(rect(10, 9, 13, 10), IRON, 4))
    helm = ell(11.6, 6.6, 3.5, 3.2) | rect(9, 7, 14, 9)
    o.paint(sphere(helm, IRON, 5, 10.8, 5.8, 3.6, 3.4))
    for x in range(9, 15):
        o.px(x, 7, IRON[0])
    for x in range(10, 14):
        o.px(x, 6, IRON[7] if x < 12 else IRON[5])
    o.px(10, 9, IRON[1]); o.px(12, 9, IRON[1])
    for y in range(4, 7):
        o.px(11, y, IRON[8])
    plume = poly([(10, 4.5), (11, 1.5), (14, 1), (16.5, 2.6), (17.2, 5.2), (16, 6.2), (15, 4.4), (13, 3.6), (12, 5)])
    pd = {}
    for (x, y) in plume:
        t = 4
        if (x, y - 1) not in plume: t = 6
        elif (x + 1, y) not in plume or (x, y + 1) not in plume: t = 2
        elif (x + y) % 3 == 0: t = 3
        pd[(x, y)] = CRIM[t]
    o.paint(pd)
    o.outline(OUT)
    return o.img()

# ───────────────────────── 흡혈 군주의 석상 ─────────────────────────

def lord_statue():
    M = MARBLE
    o = Obj(24, 38)
    o.shadow(14, 36.8, 10, 1.8)
    plinth(o, 4, 19, 33, 37, M)
    def half(y):
        return 4.0 + (y - 11) / 22.0 * 5.2 + (0.8 if y > 29 else 0)
    cape = set()
    for y in range(11, 33):
        hw = half(y)
        for x in range(int(11.5 - hw), int(11.5 + hw) + 1):
            cape.add((x, y))
    cd = {}
    for (x, y) in cape:
        f = (x + 0.5 - 12) / half(y)
        ridge = math.cos(f * math.pi * 2.0 + 0.4)
        t = 5 + (1 if ridge > 0.55 else (-1 if ridge < -0.55 else 0))
        t += 1 if f < -0.55 else (-1 if f > 0.45 else 0)
        cd[(x, y)] = M[clamp(t, M)]
    o.paint(cd)
    for x in range(3, 21):
        o.px(x, 32, M[4] if (x // 2) % 2 else M[5])
    body = poly([(9.5, 12), (14.5, 12), (15.5, 32), (8.5, 32)])
    o.paint(cyl(body, M, 3))
    for x in range(9, 16):
        o.px(x, 25, M[2])
    o.px(11, 25, GOLD[3]); o.px(12, 25, GOLD[2])
    for y in range(12, 33):
        o.px(9, y, M[7]); o.px(15, y, M[3])
    for y in range(20, 33):
        o.px(11, y, M[8]); o.px(12, y, M[5])
    for x in range(8, 16):
        o.px(x, 19, M[7] if x < 12 else M[5])
    o.paint(sphere(ell(12, 17.4, 2.6, 1.9), M, 6, 11.3, 16.8, 2.6, 1.9))
    o.px(11, 18, M[4]); o.px(13, 18, M[4])
    o.paint(sphere(ell(12, 15.0, 1.2, 1.0), M, 7, 11.6, 14.6, 1.2, 1.0))
    for (pts, lit) in (([(10, 13), (8.5, 11), (5, 7), (4.5, 2), (7.5, 5), (10, 7.5)], True),
                       ([(14, 13), (15.5, 11), (19, 7), (19.5, 2), (16.5, 5), (14, 7.5)], False)):
        m = poly(pts)
        d = {}
        for (x, y) in m:
            t = 7 if lit else 4
            if (x - 1, y) not in m and lit: t += 1
            if (x + 1, y) not in m and not lit: t -= 1
            if (x, y - 1) not in m: t += 1
            d[(x, y)] = M[clamp(t, M)]
        o.paint(d)
    o.paint(cyl(rect(11, 10, 12, 12), M, 4))
    head = poly([(9.5, 4.5), (10.5, 2.8), (13.5, 2.8), (14.5, 4.5), (14.5, 7.5), (13.4, 9.4), (12, 10.2), (10.6, 9.4), (9.5, 7.5)])
    o.paint(sphere(head, M, 6, 11.0, 5.0, 2.8, 3.8))
    hair = {(x, y) for (x, y) in head if y <= 3 or (y == 4 and x in (9, 10, 13, 14)) or (y == 5 and x in (9, 14))}
    o.paint({p: (M[4] if p[1] >= 4 else M[5]) for p in hair})
    o.px(11, 4, M[4]); o.px(12, 4, M[5])
    EYE = (205, 24, 40, 255)
    o.px(10, 5, M[3]); o.px(13, 5, M[3])
    o.px(10, 6, EYE); o.px(13, 6, EYE)
    o.px(12, 7, M[4]); o.px(11, 8, M[4]); o.px(12, 8, M[3])
    o.px(11, 12, GOLD[4]); o.px(12, 12, CRIM[5])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 핏물 성수반 ─────────────────────────

def blood_font():
    o = Obj(24, 28)
    o.shadow(13.5, 26.8, 8.5, 1.6)
    for (x0, x1, y0, y1, t) in ((6, 17, 25, 27, 6), (8, 15, 23, 24, 6)):
        o.paint(cyl(rect(x0, y0, x1, y1), STONE, t - 1))
        for x in range(x0, x1 + 1):
            o.px(x, y0, STONE[t + 1] if x < x1 - 1 else STONE[t - 1])
    col = set()
    for y in range(13, 23):
        k = abs(y - 18.5) / 5.0
        hw = 1.6 + (1.3 * (1 - k * k) if 15 <= y <= 21 else 0)
        col |= {(x, y) for x in range(int(12 - hw + 0.5), int(12 + hw + 0.5))}
    o.paint(cyl(col, STONE, 5))
    for x in range(9, 15):
        o.px(x, 15, STONE[3])
    bowl = poly([(3, 8), (21, 8), (19.5, 11), (16, 13.5), (8, 13.5), (4.5, 11)])
    o.paint(cyl(bowl, STONE, 6))
    for x in range(6, 18):
        o.px(x, 11, STONE[4] if x > 13 else STONE[6])
    rim = ell(12, 7.8, 8.6, 2.8)
    o.paint({p: STONE[8] for p in rim})
    o.paint({p: STONE[6] for p in rim if p[1] >= 8 and p[0] > 14})
    blood = ell(12, 7.9, 7.0, 1.9)
    o.paint({p: BLOOD[3] if p[1] >= 8 else BLOOD[2] for p in blood})
    for (x, y, c) in ((8, 7, BLOOD[5]), (9, 7, BLOOD[5]), (10, 7, BLOOD[4]), (15, 8, BLOOD[4]), (16, 8, BLOOD[5])):
        o.px(x, y, c)
    for (x, y) in ((17, 9), (17, 10), (18, 11), (18, 12)):
        o.px(x, y, BLOOD[3] if y < 11 else BLOOD[2])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 부러진 기둥 ─────────────────────────

def broken_column():
    o = Obj(24, 34)
    o.shadow(13.5, 33, 9, 1.6)
    plinth(o, 5, 18, 29, 33, top=6)
    o.paint(hcyl(rect(6, 27, 17, 28), STONE, 6))
    top_y = lambda x: 7 + int((x - 7) * 0.5) + (1 if x in (10, 11) else 0) - (2 if x in (13, 14) else 0)
    sd = {}
    for x in range(7, 17):
        for y in range(top_y(x), 27):
            u = (x - 7 + 0.5) / 10
            t = 6 if u < 0.15 else (7 if u < 0.35 else (6 if u < 0.55 else (5 if u < 0.78 else 4)))
            if (x - 7) % 3 == 2: t -= 2
            sd[(x, y)] = STONE[clamp(t, STONE)]
    o.paint(sd)
    for x in range(7, 17):
        y = top_y(x)
        o.px(x, y, STONE[8]); o.px(x, y + 1, STONE[7] if (x + y) % 2 else STONE[6])
    for (x, y) in ((13, 15), (12, 16), (12, 17), (13, 18), (13, 19)):
        o.px(x, y, STONE[2])
    for (cx, cy, rx, ry, t) in ((21.5, 32.6, 1.8, 1.2, 6), (2.4, 33.0, 1.3, 0.9, 5)):
        o.paint(sphere(ell(cx, cy, rx, ry), STONE, t, cx - 0.4, cy - 0.4, rx, ry))
    o.outline(OUT)
    return o.img()

# ───────────────────────── 쇠솥 ─────────────────────────

def cauldron():
    o = Obj(24, 24)
    o.shadow(13, 23, 9, 1.5)
    for (x, h) in ((6, 2), (11, 3), (17, 2)):
        for y in range(19, 20 + h):
            o.px(x, y, IRON[4]); o.px(x + 1, y, IRON[2])
    pot = {p for p in ell(11.8, 13.8, 8.6, 6.4) if p[1] >= 10}
    o.paint(sphere(pot, IRON, 4, 9.5, 11.5, 8.6, 6.4, k=3.4))
    for (x, y) in ((2, 11), (2, 12), (3, 13), (21, 11), (21, 12), (20, 13)):
        o.px(x, y, IRON[5] if x < 10 else IRON[3])
    rim = ell(11.8, 9.4, 9.0, 2.4)
    o.paint({p: IRON[6] for p in rim})
    o.paint({p: IRON[4] for p in rim if p[1] >= 10 and p[0] > 13})
    o.paint({p: IRON[7] for p in rim if p[1] <= 8 and p[0] < 10})
    brew = ell(11.8, 9.5, 7.4, 1.6)
    o.paint({p: GLASSV[2] if p[1] >= 9 else GLASSV[1] for p in brew})
    for (x, y, c) in ((8, 9, GLASSV[4]), (9, 9, GLASSV[3]), (14, 10, GLASSV[3]), (12, 8, GLASSV[3]), (16, 9, GLASSV[4])):
        o.px(x, y, c)
    for (x, y, a) in ((11, 6, 140), (11, 5, 90), (14, 6, 110), (14, 5, 70)):
        c = GLASSV[3]
        o.px(x, y, (c[0], c[1], c[2], a), body=False)
    o.outline(OUT, skip=lambda x, y: y < 8 and 9 <= x <= 15)
    return o.img()

# ───────────────────────── 바리케이드 ─────────────────────────

def barricade():
    o = Obj(24, 27)
    o.shadow(12.5, 26, 11, 1.5)
    for (xa, xb) in ((3, 7), (16, 20)):
        for i in range(9):
            t = i / 8.0
            o.px(int(round(xa + (xb - xa) * t)), 17 + i, WOOD[3])
            o.px(int(round(xb - (xb - xa) * t)), 17 + i, WOOD[4])
    for (y, base, seed) in ((11, 5, 3), (15, 4, 4), (19, 5, 5)):
        for x in range(1, 23):
            for yy in range(y, y + 3):
                t = base + (1 if yy == y else (-2 if yy == y + 2 else 0))
                if h2(seed, x // 3, yy) < 0.18 and yy == y + 1: t -= 1
                if x in (1, 22): t -= 1
                o.px(x, yy, WOOD[clamp(t, WOOD)])
        for x in (4, 19):
            o.px(x, y + 1, IRON[6])
    for (x0, top) in ((6, 5), (15, 6)):
        for y in range(top, 25):
            for x in range(x0, x0 + 3):
                if y == top and x != x0 + 1: continue
                if y == top + 1 and x == x0 + 2: continue
                o.px(x, y, WOOD[{0: 5, 1: 4, 2: 2}[x - x0]])
        o.px(x0 + 1, top, WOOD[6])
        for y in (12, 16, 20):
            o.px(x0 + 1, y, IRON[6])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 가시 장미 덤불 ─────────────────────────

THORN = (86, 46, 34, 255)

def leaf(o, cx, cy, ang, L=4.2, W=2.6, base=4):
    ca, sa = math.cos(ang), math.sin(ang)
    d = {}
    r = int(L) + 1
    for y in range(int(cy) - r, int(cy) + r + 1):
        for x in range(int(cx) - r, int(cx) + r + 1):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ca + dy * sa; v = -dx * sa + dy * ca
            lim = (W / 2.0) * max(0.0, 1 - (2 * u / L) ** 2) ** 0.75
            if abs(u) <= L / 2.0 and abs(v) <= lim:
                side = 1 if v > 0 else -1
                lit = -((-sa * side) * 0.6 + (ca * side) * 0.8)
                t = base + (1 if lit > 0.25 else (-1 if lit < -0.25 else 0))
                d[(x, y)] = LEAF[clamp(t, LEAF)]
    o.paint(d)

def bez(p0, p1, p2, n=6):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / float(n) for i in range(n + 1)]]

def cane(o, pts, col, seed=0):
    rnd = random.Random(seed)
    path = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n):
            t = k / float(n)
            path.append((int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))))
    path.append((int(round(pts[-1][0])), int(round(pts[-1][1]))))
    for i, (x, y) in enumerate(path):
        o.px(x, y, col)
        if i % 4 == 3: o.px(x + rnd.choice((-1, 1)), y, THORN)
    return path

ROSE = [".34.", "3653", "4524", ".22."]
BUD = [".4.", "352", ".1."]

def rose(o, x, y, small=False):
    for dy, r in enumerate(BUD if small else ROSE):
        for dx, ch in enumerate(r):
            if ch != '.':
                o.px(x + dx, y + dy, CRIM[int(ch)])

def rose_bush(v):
    o = Obj(24, 32)
    o.shadow(12.5, 30.5, 10.5, 1.8)
    rnd = random.Random(9 + v)
    base = (12, 30)
    if v == 0:
        back = [((2, 16), (4, 24)), ((22, 15), (19, 23)), ((11, 3), (9, 15)), ((6, 7), (6, 18)), ((19, 6), (16, 16))]
        front = [((4, 22), (7, 27)), ((20, 22), (16, 26)), ((8, 11), (10, 20)), ((16, 10), (14, 19)), ((12, 19), (12, 25))]
        roses = [(6, 8, 0), (14, 6, 0), (1, 17, 1), (17, 15, 0), (9, 19, 1), (19, 23, 1), (12, 22, 0)]
    else:
        back = [((3, 13), (5, 22)), ((21, 17), (19, 25)), ((13, 3), (11, 15)), ((7, 6), (7, 16)), ((19, 8), (16, 18))]
        front = [((5, 20), (8, 26)), ((19, 23), (16, 27)), ((10, 10), (10, 19)), ((16, 13), (14, 20)), ((11, 20), (11, 26))]
        roses = [(11, 3, 0), (4, 11, 1), (8, 16, 0), (17, 12, 0), (3, 21, 1), (15, 22, 1), (19, 18, 0)]
    for layer, canes in ((0, back), (1, front)):
        for ci, (tip, ctrl) in enumerate(canes):
            path = cane(o, bez(base, ctrl, tip, 8), LEAF[1] if layer == 0 else LEAF[2], ci + 10 * layer + 50 * v)
            for k in range(3, len(path), 3):
                (x, y) = path[k]; (px_, py_) = path[k - 2]
                ang = math.atan2(y - py_, x - px_)
                side = 1 if (k // 3) % 2 else -1
                a = ang + side * 0.95 + rnd.uniform(-0.2, 0.2)
                L = 4.0 if layer == 0 else 4.4
                leaf(o, x + 0.5 + math.cos(a) * L * 0.45, y + 0.5 + math.sin(a) * L * 0.45, a, L, 2.4 if layer == 0 else 2.6,
                     base=(2 if layer == 0 else 4) + (1 if y < 16 else 0) - (1 if y > 25 else 0))
            (x, y) = path[-1]; (px_, py_) = path[-3]
            leaf(o, x + 0.5, y + 0.5, math.atan2(y - py_, x - px_), 4.2, 2.4, base=3 if layer == 0 else 5)
    for (x, y, s) in roses:
        rose(o, x, y, bool(s))
    o.outline((9, 15, 11, 255))
    return o.img()

def trampled(v):
    o = Obj(24, 24)
    rnd = random.Random(30 + v)
    lines = [((2, 18), (10, 20), (21, 16)), ((4, 11), (9, 14), (15, 13)), ((13, 22), (18, 20), (22, 22))] if v == 0 else \
            [((3, 15), (10, 17), (20, 13)), ((6, 21), (13, 22), (20, 19)), ((10, 10), (14, 12), (19, 10))]
    for li, (a, c, b) in enumerate(lines):
        path = cane(o, bez(a, c, b, 8), LEAF[2], li + 7 * v)
        for k in range(2, len(path) - 1, 4):
            (x, y) = path[k]; (px_, py_) = path[k - 2]
            ang = math.atan2(y - py_, x - px_) + (0.9 if k % 8 else -0.9)
            leaf(o, x + 0.5 + math.cos(ang) * 1.6, y + 0.5 + math.sin(ang) * 1.6, ang, 3.8, 2.3, base=3)
    rose(o, 7 + 7 * v, 15 - v)
    for (x, y) in ((16, 17), (4, 22), (19, 9), (11, 19)):
        o.px(x, y, CRIM[5]); o.px(x + 1, y, CRIM[3])
    o.outline((9, 15, 11, 210))
    return o.img()
