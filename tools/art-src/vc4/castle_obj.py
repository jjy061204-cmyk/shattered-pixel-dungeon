# 흡혈귀의 성 물건 (32칸 폭, 키는 제각각). 빛은 왼쪽 위에서, 바깥은 어두운 윤곽선
import math
from hd import *
from castle_hd import *

OUT = (12, 10, 16, 255)

def plinth(o, x0, x1, y0, y1, R=STONE, top=7, plaque=False):
    """돌 받침: 윗면 2줄(밝게) + 앞면(테 돌림) + 바닥 그늘"""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y < y0 + 2:
                t = top + (1 if y == y0 else 0)
                if x == x0: t += 0
                if x == x1: t -= 2
            else:
                t = top - 2
                if y == y0 + 2: t = top - 1          # 앞 모서리
                if y == y1: t = top - 4
                if y == y0 + 3: t = top - 3          # 테 밑 그늘
                if x == x0: t += 1
                if x == x1: t -= 1
            o.px(x, y, R[clamp(t, R)])
    if plaque:
        cx = (x0 + x1) // 2
        for x in range(cx - 3, cx + 3):
            o.px(x, y0 + 4, GOLD[4] if x < cx + 2 else GOLD[2])
            o.px(x, y0 + 5, GOLD[2] if x < cx + 2 else GOLD[1])
        o.px(cx - 3, y0 + 4, GOLD[5])

# ───────────────────────── 갑옷 석상 ─────────────────────────

def armor():
    o = Obj(32, 48)
    o.shadow(18, 46.5, 13, 2.4)
    plinth(o, 5, 26, 41, 46, plaque=True)
    # 창대 (오른쪽, 받침에 꽂음)
    for y in range(7, 43):
        o.px(24, y, WOOD[5] if y % 9 else WOOD[4]); o.px(25, y, WOOD[3])
    # 창날 (나뭇잎꼴) + 가로날 + 술
    blade = {0: (24, 24), 1: (24, 25), 2: (23, 25), 3: (23, 26), 4: (23, 26), 5: (23, 26), 6: (24, 25)}
    for y, (a, b) in blade.items():
        for x in range(a, b + 1):
            c = IRON[8] if x == a else (IRON[6] if x == 24 else IRON[4])
            if y == 0: c = IRON[8]
            o.px(x, y, c)
    for x in range(22, 28):
        o.px(x, 7, IRON[6] if x < 25 else IRON[4])
    o.px(24, 8, IRON[3]); o.px(25, 8, IRON[2])
    pen = [(26, 9, 4), (27, 9, 5), (28, 9, 5), (29, 9, 4), (26, 10, 3), (27, 10, 4), (28, 10, 4), (29, 10, 3),
           (26, 11, 3), (27, 11, 3), (28, 11, 2), (26, 12, 2), (29, 11, 2)]
    for (x, y, t) in pen:
        o.px(x, y, CRIM[t])
    for x in range(26, 30):
        o.px(x, 8, GOLD[3])
    # 다리: 넓적다리 → 무릎 → 정강이 → 발
    for (lx, rx) in ((11, 14), (16, 19)):
        o.paint(cyl(rect(lx, 29, rx, 33), IRON, 5))
        o.paint(cyl(rect(lx, 35, rx, 39), IRON, 5))
        o.paint(sphere(ell((lx + rx + 1) / 2.0, 34.5, 2.6, 1.9), IRON, 6, (lx + rx + 1) / 2.0, 34.5, 2.6, 1.9))
        o.px((lx + rx) // 2, 34, IRON[8])
    o.paint(cyl(poly([(9, 41), (10, 39), (14, 39), (15, 41)]), IRON, 4))
    o.paint(cyl(poly([(16, 41), (16, 39), (20, 39), (22, 41)]), IRON, 4))
    # 허리 아래 비늘판(겹친 판 세 장)
    for k, (y0, w0) in enumerate(((25, 0), (27, 1), (29, 1))):
        for x in range(11 - w0, 21 + w0):
            u = (x - (11 - w0) + 0.5) / (10 + 2 * w0)
            t = 6 if u < 0.4 else (5 if u < 0.7 else 4)
            o.px(x, y0, IRON[t + 1]); o.px(x, y0 + 1, IRON[t - 1])
        o.px(11 - w0, y0, IRON[5]); o.px(20 + w0, y0 + 1, IRON[2])
    # 왼팔 (늘어뜨림)
    o.paint(cyl(rect(7, 18, 9, 23), IRON, 5))
    o.paint(sphere(ell(8.5, 24, 2.4, 1.8), IRON, 6, 8.5, 24, 2.4, 1.8))
    o.paint(cyl(rect(7, 25, 9, 29), IRON, 5))
    o.paint(sphere(ell(8.5, 31, 2.4, 2.0), IRON, 5, 8.5, 31, 2.4, 2.0))
    o.px(7, 30, IRON[7]); o.px(8, 32, IRON[3])
    # 가슴판: 가운데 등줄 + 금테
    chest = poly([(11, 14), (21, 14), (21, 19), (19.5, 25), (12.5, 25), (11, 19)])
    o.paint(sphere(chest, IRON, 5, 14.5, 17.5, 6.5, 7.5))
    for y in range(15, 24):
        o.px(16, y, IRON[7] if y < 20 else IRON[6]); o.px(17, y, IRON[4])
    for x in range(12, 21):
        o.px(x, 14, GOLD[4] if x < 17 else GOLD[3])
    for x in range(12, 20):
        o.px(x, 24, GOLD[3] if x < 16 else GOLD[2])
    o.px(15, 24, GOLD[5]); o.px(16, 24, GOLD[4])
    # 오른팔: 창대를 쥠
    o.paint(cyl(rect(21, 18, 23, 22), IRON, 5))
    o.paint(sphere(ell(22.5, 23, 2.2, 1.7), IRON, 6, 22.5, 23, 2.2, 1.7))
    o.paint(cyl(rect(22, 24, 24, 26), IRON, 4))
    fist = ell(24.5, 27.5, 2.6, 2.2)
    o.paint(sphere(fist, IRON, 5, 24.5, 27.5, 2.6, 2.2))
    o.px(23, 27, IRON[7]); o.px(26, 28, IRON[3]); o.px(24, 29, IRON[3])
    # 어깨받이
    for (cx, flip) in ((9.0, False), (22.0, True)):
        m = ell(cx, 16.3, 3.6, 3.1)
        o.paint(sphere(m, IRON, 5, cx - 0.6, 15.6, 3.6, 3.1))
        for x in range(int(cx - 3), int(cx + 4)):
            if (x, 19) in m: o.px(x, 19, GOLD[3] if x < cx else GOLD[2])
    # 목가리개 + 투구
    o.paint(hcyl(rect(13, 12, 18, 13), IRON, 4))
    helm = ell(15.5, 9.6, 4.6, 4.2) | rect(12, 9, 19, 12)
    o.paint(sphere(helm, IRON, 5, 14.6, 8.6, 4.8, 4.6))
    for x in range(12, 20):
        o.px(x, 10, IRON[0])
    o.px(12, 10, IRON[2]); o.px(19, 10, IRON[2])
    for x in range(13, 19):
        o.px(x, 9, IRON[7] if x < 16 else IRON[5])
    for x in (14, 16, 18):
        o.px(x, 12, IRON[1])
    for y in range(6, 10):
        o.px(15, y, IRON[8] if y < 8 else IRON[7])
    # 투구 깃털 (뒤로 휘어 흐르는 진홍 깃)
    plume = poly([(14, 6), (15, 2.5), (18, 1.5), (21, 3), (22.5, 6.5), (21.5, 8.5), (20, 6), (17.5, 5), (16, 7)])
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

MARBLE = ramp('100e14', '1e1b24', '2e2a35', '403b49', '545060', '6a6577', '817c8e', '9994a6', 'b3aebe', 'cdc9d6')

def lord_statue():
    """망토를 두르고 장검 자루에 두 손을 얹은 흡혈 군주. 대리석, 눈만 붉게"""
    M = MARBLE
    o = Obj(32, 50)
    o.shadow(18, 48.5, 13, 2.4)
    plinth(o, 5, 26, 43, 48, M, top=7)
    # 망토 뒷자락: 어깨에서 바닥까지 넓게 퍼지며 큰 주름 넷
    def half(y):
        a = (y - 15) / 28.0
        return 5.5 + a * 6.8 + (1.2 if y > 38 else 0)
    cape = set()
    for y in range(15, 43):
        hw = half(y)
        for x in range(int(15.5 - hw), int(15.5 + hw) + 1):
            cape.add((x, y))
    cd = {}
    for (x, y) in cape:
        hw = half(y)
        f = (x + 0.5 - 15.5) / hw                     # -1 ~ 1
        ridge = math.cos(f * math.pi * 2.0 + 0.4)       # 주름 마루/골
        t = 5 + (1 if ridge > 0.55 else (-1 if ridge < -0.55 else 0))
        t += 1 if f < -0.55 else (-1 if f > 0.45 else 0)
        if f > 0.8: t -= 1
        cd[(x, y)] = M[clamp(t, M)]
    o.paint(cd)
    # 밑단: 받침 위로 접혀 쌓인 자락
    for x in range(4, 28):
        if (x, 42) in cape or 4 <= x <= 27:
            o.px(x, 42, M[4] if (x // 3) % 2 else M[5])
    # 망토 앞이 트인 사이로 보이는 몸 (그늘진 웃옷 + 허리띠)
    body = poly([(12.5, 16), (19.5, 16), (20.5, 42), (11, 42)])
    o.paint(cyl(body, M, 3))
    for x in range(12, 21):
        o.px(x, 33, M[2]); o.px(x, 34, M[4] if x < 16 else M[3])
    o.px(15, 33, GOLD[3]); o.px(16, 33, GOLD[2])
    # 망토 앞자락 테 (빛 받는 왼쪽 자락, 그늘진 오른쪽 자락)
    for y in range(16, 43):
        xl = int(12 + (y - 16) * -0.04); xr = int(20 + (y - 16) * 0.02)
        o.px(xl, y, M[7]); o.px(xl - 1, y, M[6])
        o.px(xr, y, M[3])
    # 장검: 바닥에 꽂힌 칼날, 가로막이, 손잡이에 얹은 두 손
    for y in range(27, 43):
        o.px(15, y, M[8]); o.px(16, y, M[5])
    o.px(15, 42, M[6]); o.px(16, 42, M[4])
    for x in range(11, 21):
        o.px(x, 26, M[7] if x < 16 else M[5]); o.px(x, 27, M[4] if x not in (15, 16) else M[5])
    o.px(11, 26, M[6]); o.px(20, 26, M[4])
    hands = ell(15.8, 23.2, 3.4, 2.6)
    o.paint(sphere(hands, M, 6, 14.8, 22.4, 3.4, 2.6))
    for (x, y) in ((14, 23), (16, 23), (18, 23)):
        o.px(x, y, M[4])
    pommel = ell(15.8, 20.0, 1.6, 1.3)
    o.paint(sphere(pommel, M, 7, 15.2, 19.5, 1.6, 1.3))
    # 높이 솟은 깃: 머리 뒤로 부채꼴, 안쪽 면이 보임
    for (pts, lit) in (([(13, 17), (11.5, 15), (6.5, 9.5), (6, 3), (10, 6.5), (13.5, 10)], True),
                       ([(18.5, 17), (20, 15), (25, 9.5), (25.5, 3), (21.5, 6.5), (18, 10)], False)):
        m = poly(pts)
        d = {}
        for (x, y) in m:
            t = 7 if lit else 4
            if (x - 1, y) not in m and lit: t += 1
            if (x + 1, y) not in m and not lit: t -= 1
            if (x, y - 1) not in m: t += 1
            # 깃 안쪽의 세로 골
            if (x + y) % 4 == 0 and (x, y - 1) in m: t -= 1
            d[(x, y)] = M[clamp(t, M)]
        o.paint(d)
    # 목
    o.paint(cyl(rect(14, 13, 17, 16), M, 4))
    # 머리: 뒤로 넘긴 머리칼, 이마 가운데 뾰족한 선, 갸름한 턱, 붉은 눈
    head = poly([(13, 6), (14.5, 4.2), (17, 4.2), (18.6, 6), (18.6, 10), (17.4, 12.6), (16, 13.6), (14.2, 12.6), (13, 10)])
    o.paint(sphere(head, M, 6, 14.6, 7.4, 3.4, 4.6))
    hair = {(x, y) for (x, y) in head if y <= 5 or (y == 6 and x in (13, 14, 17, 18)) or (y == 7 and x in (13, 18))}
    o.paint({p: (M[4] if p[1] >= 6 else M[5]) for p in hair})
    o.px(15, 6, M[4]); o.px(16, 6, M[5])
    EYE = (205, 24, 40, 255)
    o.px(14, 8, M[3]); o.px(17, 8, M[3])
    o.px(14, 9, EYE); o.px(17, 9, EYE)
    o.px(16, 10, M[4]); o.px(16, 11, M[5])
    o.px(15, 12, M[4]); o.px(16, 12, M[3])
    o.px(18, 9, M[4]); o.px(18, 10, M[4])
    # 깃 앞 브로치
    o.px(15, 16, GOLD[4]); o.px(16, 16, GOLD[3]); o.px(15, 17, CRIM[5]); o.px(16, 17, CRIM[3])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 핏물 성수반 ─────────────────────────

def blood_font():
    o = Obj(32, 38)
    o.shadow(17.5, 36.5, 11, 2.2)
    # 받침 (두 단)
    for (x0, x1, y0, y1, t) in ((8, 23, 33, 36, 6), (10, 21, 31, 32, 6)):
        m = rect(x0, y0, x1, y1)
        o.paint(cyl(m, STONE, t - 1))
        for x in range(x0, x1 + 1):
            o.px(x, y0, STONE[t + 1] if x < x1 - 1 else STONE[t - 1])
    # 기둥 (항아리 모양 난간동자)
    col = set()
    for y in range(18, 31):
        k = abs(y - 25) / 7.0
        hw = 2.2 + (1.6 * (1 - k * k) if 21 <= y <= 29 else 0)
        col |= {(x, y) for x in range(int(15.5 - hw + 0.5), int(15.5 + hw + 0.5) + 1)}
    o.paint(cyl(col, STONE, 5))
    for x in range(12, 20):
        o.px(x, 21, STONE[3]); o.px(x, 29, STONE[7] if x < 17 else STONE[5])
    # 대야: 넓은 그릇 (위가 타원)
    bowl = poly([(5, 11), (26, 11), (24, 15), (20, 18.5), (11, 18.5), (7, 15)])
    o.paint(cyl(bowl, STONE, 6))
    for x in range(8, 24):
        o.px(x, 15, STONE[4] if x > 17 else STONE[6])
    rim = ell(15.5, 10.5, 11.0, 3.6)
    o.paint({p: STONE[8] for p in rim})
    o.paint({p: STONE[6] for p in rim if p[1] >= 11 and p[0] > 18})
    inner = ell(15.5, 10.6, 9.2, 2.6)
    o.paint({p: BLOOD[3] for p in inner})
    o.paint({p: BLOOD[2] for p in inner if p[1] <= 9})
    o.paint({p: BLOOD[1] for p in inner if p[1] <= 8})
    for (x, y) in ((11, 10), (12, 10), (13, 10), (19, 11)):
        o.px(x, y, BLOOD[5])
    o.px(20, 11, BLOOD[4])
    # 넘쳐 흐른 핏자국
    for (x, y) in ((22, 12), (22, 13), (23, 14), (23, 15), (23, 16)):
        o.px(x, y, BLOOD[3] if y < 15 else BLOOD[2])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 부러진 기둥 ─────────────────────────

def broken_column():
    o = Obj(32, 46)
    o.shadow(18, 44.5, 12, 2.2)
    # 받침돌
    plinth(o, 7, 24, 39, 44, top=6)
    # 둥근 테(받침 위)
    torus = rect(8, 36, 23, 38)
    o.paint(hcyl(torus, STONE, 6))
    # 홈 새긴 기둥몸: 위가 비스듬히 부러짐
    top_y = lambda x: 9 + int((x - 10) * 0.55) + (1 if x in (14, 15) else 0) - (2 if x in (18, 19) else 0)
    shaft = {(x, y) for x in range(10, 22) for y in range(top_y(x), 36)}
    sd = {}
    for (x, y) in shaft:
        u = (x - 10 + 0.5) / 12
        t = 6 if u < 0.15 else (7 if u < 0.35 else (6 if u < 0.55 else (5 if u < 0.78 else 4)))
        if (x - 10) % 3 == 2: t -= 2          # 홈
        elif (x - 10) % 3 == 0: t += 0
        sd[(x, y)] = STONE[clamp(t, STONE)]
    o.paint(sd)
    # 부러진 윗면: 밝은 단면 + 깨진 모서리
    for x in range(10, 22):
        y = top_y(x)
        o.px(x, y, STONE[8]); o.px(x, y + 1, STONE[7] if (x + y) % 2 else STONE[6])
    for (x, y) in ((12, 15), (12, 16), (13, 17)):
        o.px(x, y, STONE[3])
    # 금
    for (x, y) in ((17, 20), (16, 21), (16, 22), (17, 23), (17, 24), (18, 25)):
        o.px(x, y, STONE[2])
    # 떨어진 조각들
    for (cx, cy, rx, ry, t) in ((28.5, 44.0, 2.4, 1.6, 6), (3.2, 44.5, 1.6, 1.2, 5)):
        m = ell(cx, cy, rx, ry)
        o.paint(sphere(m, STONE, t, cx - 0.5, cy - 0.5, rx, ry))
    o.outline(OUT)
    return o.img()

# ───────────────────────── 쇠솥 (연금 솥) ─────────────────────────

def cauldron():
    o = Obj(32, 32)
    o.shadow(17.5, 30.5, 12, 2.0)
    # 다리 셋
    for (x, h) in ((8, 3), (15, 4), (23, 3)):
        for y in range(25, 25 + h + 1):
            o.px(x, y, IRON[4]); o.px(x + 1, y, IRON[2])
    # 솥 몸통
    pot = ell(15.5, 18.5, 11.5, 8.5)
    pot = {p for p in pot if p[1] >= 13}
    o.paint(sphere(pot, IRON, 4, 12.5, 15.5, 11.5, 8.5, k=3.4))
    for x in range(6, 26):
        y = 22
        if (x, y) in pot: o.px(x, y, IRON[2] if x > 12 else IRON[3])
    # 손잡이 고리
    for (x, y) in ((3, 14), (3, 15), (4, 16), (27, 14), (27, 15), (26, 16)):
        o.px(x, y, IRON[5] if x < 10 else IRON[3])
    # 아가리 테
    rim = ell(15.5, 12.5, 12.0, 3.2)
    o.paint({p: IRON[6] for p in rim})
    o.paint({p: IRON[4] for p in rim if p[1] >= 13 and p[0] > 17})
    o.paint({p: IRON[7] for p in rim if p[1] <= 10 and p[0] < 14})
    brew = ell(15.5, 12.6, 10.0, 2.2)
    o.paint({p: GLASSV[2] for p in brew})
    o.paint({p: GLASSV[1] for p in brew if p[1] <= 11})
    for (x, y, c) in ((11, 12, GLASSV[4]), (12, 12, GLASSV[3]), (18, 13, GLASSV[3]), (19, 13, GLASSV[4]),
                      (15, 11, GLASSV[3]), (21, 12, GLASSV[3])):
        o.px(x, y, c)
    # 김: 솥 위로 피어오르는 보랏빛
    for (x, y, a) in ((14, 9, 150), (15, 8, 120), (14, 7, 90), (18, 8, 120), (19, 7, 90), (18, 6, 60)):
        c = GLASSV[3]
        o.px(x, y, (c[0], c[1], c[2], a), body=False)
    o.outline(OUT, skip=lambda x, y: y < 10 and 12 <= x <= 20)
    return o.img()

# ───────────────────────── 바리케이드 ─────────────────────────

def plank(o, x0, y0, x1, y1, w, base, seed):
    """두께 w의 판자 (x0,y0)→(x1,y1). 위 모서리 밝게, 나뭇결"""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    pts = {}
    for i in range(n + 1):
        t = i / max(n, 1)
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for k in range(w):
            pts[(int(round(cx)), int(round(cy)) + k)] = k
    d = {}
    for (x, y), k in pts.items():
        tt = base + (1 if k == 0 else (-1 if k == w - 1 else 0))
        if h2(seed, x // 3, y) < 0.15 and 0 < k < w - 1: tt -= 1
        d[(x, y)] = WOOD[clamp(tt, WOOD)]
    o.paint(d)
    return pts

def barricade():
    o = Obj(32, 36)
    o.shadow(17, 34.5, 14, 2.0)
    # 받침 다리 (X자 버팀목) 둘
    for (xa, xb) in ((4, 10), (22, 28)):
        plank(o, xa, 22, xb, 33, 2, 3, 1)
        plank(o, xb, 22, xa, 33, 2, 4, 2)
    # 가로 판자 셋 (못 박힘)
    for (y, base, seed) in ((14, 5, 3), (20, 4, 4), (26, 5, 5)):
        m = rect(2, y, 29, y + 4)
        d = {}
        for (x, yy) in m:
            t = base
            if yy == y: t += 1
            if yy == y + 4: t -= 2
            elif yy == y + 3: t -= 1
            if h2(seed, x // 4, yy) < 0.2 and y < yy < y + 3: t -= 1
            if x in (2, 29): t -= 1
            d[(x, yy)] = WOOD[clamp(t, WOOD)]
        o.paint(d)
        for x in (5, 26):
            o.px(x, y + 2, IRON[6]); o.px(x + 1, y + 2, IRON[3])
    # 끝이 뾰족한 세로 말뚝 둘
    for (x0, top) in ((8, 6), (20, 8)):
        for y in range(top, 33):
            for x in range(x0, x0 + 4):
                t = 5 if x == x0 else (4 if x < x0 + 3 else 2)
                if y < top + 3 and (x == x0 + (top + 3 - y) - 1 or x == x0 + 3 - (top + 3 - y) + 1):
                    pass
                o.px(x, y, WOOD[t])
        for (dx, dy) in ((0, 0), (3, 0), (0, 1), (3, 1), (0, 2)):
            o.cv.put(x0 + dx, top + dy, None); o.body.discard((x0 + dx, top + dy))
        o.px(x0 + 1, top, WOOD[6]); o.px(x0 + 2, top, WOOD[4])
        for y in (16, 22, 28):
            o.px(x0 + 1, y, IRON[6]); o.px(x0 + 2, y, IRON[3])
    o.outline(OUT)
    return o.img()

# ───────────────────────── 가시 장미 덤불 ─────────────────────────

THORN = (86, 46, 34, 255)

def leaf(o, cx, cy, ang, L=5.0, W=3.0, base=4, R=LEAF, rib=True):
    """끝이 뾰족한 잎 하나 (회전한 렌즈꼴). 빛을 향한 쪽 반을 밝게, 가운데 잎맥"""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = {}
    r = int(L) + 1
    for y in range(int(cy) - r, int(cy) + r + 1):
        for x in range(int(cx) - r, int(cx) + r + 1):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            lim = (W / 2.0) * max(0.0, 1 - (2 * u / L) ** 2) ** 0.75
            if abs(u) <= L / 2.0 and abs(v) <= lim:
                pts[(x, y)] = (u, v)
    d = {}
    for (x, y), (u, v) in pts.items():
        side = 1 if v > 0 else -1
        nx, ny = -sa * side, ca * side            # 잎 반쪽이 바라보는 쪽
        lit = -(nx * 0.6 + ny * 0.8)
        t = base + (1 if lit > 0.25 else (-1 if lit < -0.25 else 0))
        if u > L * 0.28: t += 1 if lit > 0 else 0   # 잎 끝은 얇아 빛이 비침
        if rib and abs(v) < 0.45 and abs(u) < L * 0.38: t = base - 1
        d[(x, y)] = R[clamp(t, R)]
    o.paint(d)

def cane(o, pts, col=LEAF[1], thorn=True, seed=0):
    """가시 줄기: 꺾은선 + 가끔 가시"""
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
        if thorn and i % 5 == 3:
            o.px(x + rnd.choice((-1, 1)), y, THORN)
    return path

def bez(p0, p1, p2, n=6):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out

ROSE = [  # 활짝 핀 장미 6x6: 바깥 꽃잎은 밝게, 안쪽 소용돌이는 어둡게
    "..34..",
    ".3653.",
    "352463",
    "462542",
    ".3443.",
    "..22..",
]
ROSE_S = [  # 봉오리
    ".34.",
    "3652",
    "2442",
    ".22.",
]

def rose(o, x, y, small=False):
    rows = ROSE_S if small else ROSE
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != '.':
                o.px(x + dx, y + dy, CRIM[int(ch)])

def bush_canes(v):
    base = (16, 40)
    if v == 0:
        back = [((3, 22), (5, 32)), ((29, 20), (26, 31)), ((15, 5), (12, 20)), ((8, 9), (8, 24)), ((25, 8), (22, 22))]
        front = [((5, 30), (9, 36)), ((27, 29), (22, 35)), ((11, 15), (13, 26)), ((21, 13), (19, 25)), ((16, 25), (16, 33))]
    else:
        back = [((4, 18), (7, 30)), ((28, 23), (25, 33)), ((18, 4), (15, 20)), ((9, 8), (10, 22)), ((26, 11), (22, 24))]
        front = [((6, 27), (10, 35)), ((26, 31), (21, 36)), ((13, 13), (14, 25)), ((22, 17), (19, 27)), ((15, 26), (15, 34))]
    return base, back, front

def rose_bush(v):
    o = Obj(32, 42)
    o.shadow(16.5, 40.2, 14, 2.4)
    rnd = random.Random(9 + v)
    base, back, front = bush_canes(v)
    for layer, canes in ((0, back), (1, front)):
        for ci, (tip, ctrl) in enumerate(canes):
            pts = bez(base, ctrl, tip, 8)
            path = cane(o, pts, LEAF[1] if layer == 0 else LEAF[2], seed=ci + 10 * layer + 50 * v)
            # 줄기를 따라 잎을 번갈아
            for k in range(3, len(path), 3):
                (x, y) = path[k]
                (px_, py_) = path[k - 2]
                ang = math.atan2(y - py_, x - px_)
                side = 1 if (k // 3) % 2 else -1
                a = ang + side * 0.95 + rnd.uniform(-0.2, 0.2)
                L = 5.0 if layer == 0 else 5.6
                ox, oy = math.cos(a) * L * 0.45, math.sin(a) * L * 0.45
                leaf(o, x + 0.5 + ox, y + 0.5 + oy, a, L, 3.0 if layer == 0 else 3.2,
                     base=(2 if layer == 0 else 4) + (1 if y < 22 else 0) - (1 if y > 34 else 0))
            # 줄기 끝 잎
            (x, y) = path[-1]; (px_, py_) = path[-3]
            leaf(o, x + 0.5, y + 0.5, math.atan2(y - py_, x - px_), 5.2, 3.0, base=3 if layer == 0 else 5)
    if v == 0:
        roses = [(9, 12, 0), (19, 10, 0), (3, 23, 1), (24, 22, 0), (12, 25, 1), (25, 31, 1), (16, 30, 0)]
    else:
        roses = [(16, 5, 0), (6, 15, 1), (11, 21, 0), (22, 16, 0), (4, 29, 1), (20, 29, 1), (25, 25, 0)]
    for (x, y, s) in roses:
        rose(o, x, y, bool(s))
    o.outline((9, 15, 11, 255))
    return o.img()

def trampled(v):
    o = Obj(32, 32)
    rnd = random.Random(30 + v)
    # 꺾여 바닥에 누운 줄기들 + 남은 잎 + 짓눌린 꽃
    lines = [((3, 24), (14, 27), (28, 21)), ((5, 15), (12, 19), (20, 17)), ((17, 29), (24, 27), (29, 30))] if v == 0 else \
            [((4, 20), (13, 23), (26, 18)), ((8, 28), (17, 30), (27, 26)), ((14, 13), (19, 16), (25, 14))]
    for li, (a, c, b) in enumerate(lines):
        path = cane(o, bez(a, c, b, 8), LEAF[2], seed=li + 7 * v)
        for k in range(2, len(path) - 1, 4):
            (x, y) = path[k]; (px_, py_) = path[k - 2]
            ang = math.atan2(y - py_, x - px_) + (0.9 if k % 8 else -0.9)
            leaf(o, x + 0.5 + math.cos(ang) * 2, y + 0.5 + math.sin(ang) * 2, ang, 4.6, 2.8, base=3)
    rose(o, 9 + 10 * v, 20 - 2 * v)
    for (x, y) in ((22, 23), (6, 29), (26, 13), (15, 25)):
        o.px(x, y, CRIM[5]); o.px(x + 1, y, CRIM[3]); o.px(x, y + 1, CRIM[2])
    o.outline((9, 15, 11, 210))
    return o.img()

def preview_all(path, scale=6):
    from PIL import Image
    items = [armor(), lord_statue(), blood_font(), broken_column(), cauldron(), barricade(), rose_bush(0), rose_bush(1),
             trampled(0), trampled(1)]
    W = sum(i.width + 4 for i in items); H = max(i.height for i in items)
    fl = floor(0).img()
    out = Image.new('RGBA', (W, H + 4), (40, 40, 40, 255))
    x = 0
    for it in items:
        bg = Image.new('RGBA', (it.width, H + 4), (0, 0, 0, 0))
        for yy in range(0, H + 4, 32):
            bg.alpha_composite(fl, (0, yy))
        bg.alpha_composite(it, (0, H + 4 - it.height - 2))
        out.alpha_composite(bg, (x, 0))
        x += it.width + 4
    zoom(out, scale).save(path)

if __name__ == '__main__':
    preview_all('obj_prev.png', 4)
