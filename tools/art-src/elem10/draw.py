# 정령사 인게임 도트 v10: 캐릭터 선택 그림을 꼬마 비율로 휜 큰 그림(warp.py)을 보면서, 64칸을 칸 단위로 새로 찍음
#  (뱀파이어처럼 또렷한 어두운 외곽선 + 재질마다 5~6단 명암 사다리. 자동으로 줄인 그림은 얼룩져서 밑그림으로만 씀)
import os
import numpy as np
from paint import Canvas, ell, poly, rect, YY, XX, seams

K = (24, 14, 14)                       # 외곽선 (갈빛 검정, 뱀파이어처럼 두 겹)
K2 = (58, 34, 30)
HAIR = [(124, 62, 42), (190, 116, 70), (232, 164, 100), (246, 200, 132), (252, 228, 170), (255, 247, 218)]
SKIN = {'s': (255, 238, 226), 't': (248, 212, 196), 'u': (226, 168, 152), 'p': (246, 180, 168)}
EYE = {'L': (46, 26, 24), 'E': (60, 96, 40), 'e': (126, 162, 62), 'f': (190, 214, 108), 'W': (255, 255, 255), 'm': (204, 112, 104)}
GREEN = [(22, 30, 20), (40, 56, 34), (62, 84, 48), (92, 118, 66), (132, 156, 92), (172, 190, 124)]
GOLD = [(112, 68, 30), (176, 122, 50), (226, 178, 90), (254, 226, 150)]
IVORY = [(118, 100, 96), (166, 146, 138), (208, 192, 178), (236, 226, 210), (252, 248, 238)]
GEM = [(18, 92, 62), (48, 164, 108), (140, 236, 186), (236, 255, 244)]

PAL = {str(i + 1): c for i, c in enumerate(HAIR)}
PAL.update(SKIN); PAL.update(EYE); PAL['K'] = K
PAL.update({'g': GREEN[0], 'h': GREEN[1], 'i': GREEN[2], 'j': GREEN[3], 'k': GREEN[4], 'l': GREEN[5]})
PAL.update({'a': GOLD[0], 'b': GOLD[1], 'c': GOLD[2], 'd': GOLD[3]})
PAL.update({'v': IVORY[0], 'w': IVORY[1], 'x': IVORY[2], 'y': IVORY[3], 'z': IVORY[4]})
PAL.update({'q': GEM[0], 'r': GEM[1], 'o': GEM[2], 'O': GEM[3]})

def coil_drill(cv, cxs, y0, ws, tag, inner, step=5, tilt=14):
    """나선 드릴 머리: 가로로 누운 둥근 고리를 아래 고리부터 그려, 위 고리의 외곽선이 아래 고리 윗단에 겹쳐 고리 사이 주름선이 됨.
    고리 안은 위가 밝고(짧은 반짝임) 아래로 어두워짐, 얼굴 쪽(inner: +1 오른쪽 / -1 왼쪽) 끝은 말려 들어간 그늘"""
    import cv2
    for n in range(len(cxs) - 1, -1, -1):
        cx, w = cxs[n], ws[n]
        cy = y0 + n * step + 3
        a = np.radians(tilt * inner)
        dx, dy = XX + 0.5 - cx, YY + 0.5 - cy
        m = ((dx * np.cos(a) + dy * np.sin(a)) / (w / 2)) ** 2 + ((-dx * np.sin(a) + dy * np.cos(a)) / 3.4) ** 2 <= 1
        ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
        for y, x in zip(*np.where(ring)): cv.put(x, y, HAIR[0] if y < cy else K, tag)
        ys, xs = np.where(m)
        top, bot = ys.min(), ys.max()
        for y, x in zip(ys, xs):
            t = np.clip(((-(x + 0.5 - cx) * np.sin(a) + (y + 0.5 - cy) * np.cos(a)) / 3.4 + 1) / 2, 0, 1)
            u = (x + 0.5 - (cx - w / 2)) / w
            lv = 4.6 - 4.0 * t
            if t < 0.35 and 0.22 < u < 0.55: lv += 1.0
            side = u if inner > 0 else 1 - u
            if side > 0.78: lv -= 1.4
            elif side < 0.15: lv -= 0.6
            cv.put(x, y, HAIR[int(np.clip(round(lv), 0, 5))], tag)

def head(cv):
    # 뒷머리 덩어리 (얼굴·앞머리 뒤)
    m = ell(32.5, 17, 13, 12.5) | poly([(21, 18), (25, 18), (25, 31), (21, 31)]) | poly([(40, 18), (45, 18), (45, 31), (40, 31)])
    cv.paint(m, HAIR, 'head', base=0.5, grad=0.5)
    # 정수리 머리결: 가르마(33,5)에서 앞머리로 흘러내리는 굵은 결 네 줄 + 윗머리 반짝이는 고리(띄엄띄엄)
    from paint import line_pts
    for (x1, y1) in ((24, 15), (28, 16), (38, 16), (42, 14)):
        for (x, y) in line_pts(33, 6, x1, y1)[2:]:
            if m[y, x]: cv.put(x, y, HAIR[1] if y > 9 else HAIR[2], 'head')
    for (x0, x1, y) in ((26, 29, 9), (30, 32, 8), (35, 37, 8), (38, 40, 9)):
        for x in range(x0, x1 + 1): cv.put(x, y, HAIR[5], 'head'); cv.put(x, y + 1, HAIR[4], 'head')
    FACE = [
        "455356356535635543",
        "345355245534525432",
        "234s443s443s43s432",
        "233ss3sss43ssss332",
        "23sssssss3ssssss32",
        "23LLLLssssssssss32",
        "23LEWEsssssLLLLs32",
        "23sefesssssEWELs32",
        "23sppssssssefeps32",
        "23ssssssssssppss32",
        "23ssssstmtsssssu32",
        "123tssssssssssstu21",
        "..1.uttssssttu.1..",
        "......uttttu......",
    ]
    cv.stamp(24, 16, FACE, PAL, 'head')


def scallop(cv, x0, x1, y, col_line, col_hi, tag, period=3, phase=0):
    """프릴 단의 물결 밑단: 짧은 그늘 호 + 그 위 밝은 칸"""
    for x in range(x0, x1 + 1):
        k = (x - x0 + phase) % period
        if not cv.a[y, x]: continue
        if k == 0: cv.put(x, y, col_line, tag)
        elif k == 1: cv.put(x, y, col_line, tag); cv.put(x, y - 1, col_hi, tag)
        else: cv.put(x, y - 1, col_hi, tag)

def skirt(cv):
    """던전 안 작은 크기에서도 또렷하게: 큰 덩어리(짙은 초록 겉치마 / 상아색 프릴)와 굵은 선만. 한 칸짜리 무늬는 넣지 않음"""
    back = poly([(25, 39), (40, 39), (50, 45), (57, 53), (55, 56), (44, 56), (20, 57), (9, 56), (10, 52), (17, 45)])
    cv.paint(back, GREEN, 'skirt', base=0.32, grad=0.25)
    # 앞트임 상아색 프릴 세 단: 단 사이는 굵은 그늘 줄, 밑단만 굵은 물결
    tiers = [(50, 57, 16, 45, 15, 46), (45, 51, 19, 43, 17, 45), (40, 46, 25, 38, 20, 42)]
    for n, (y0, y1, a0, a1, b0, b1) in enumerate(tiers):
        m = poly([(a0, y0), (a1 + 1, y0), (b1 + 1, y1), (b0, y1)])
        cv.paint(m, IVORY, 'skirt', base=0.66, grad=0.45, bevel=0.9)
        ys = np.where(m.any(1))[0]; yb = ys.max()
        for x in range(b0, b1 + 1):
            if m[yb, x]: cv.put(x, yb, IVORY[1] if (x // 3) % 2 == 0 else IVORY[0], 'skirt')
    # 오른쪽 큰 겉치마 + 금테 밑단(두 칸 굵기) + 큰 금실 잎 두 개
    over = poly([(36, 39), (42, 39), (49, 44), (57, 52), (55, 55), (47, 56), (41, 50), (37, 44)])
    cv.paint(over, GREEN, 'skirt', base=0.42, grad=0.3)
    edge = over & ~np.roll(over, -1, 0) | over & ~np.roll(over, -1, 1) & (YY > 47)
    for y, x in zip(*np.where(edge & (YY > 46))):
        cv.put(x, y, GOLD[2], 'skirt')
        if y - 1 >= 0 and over[y - 1, x]: cv.put(x, y - 1, GOLD[1], 'skirt')
    for (x, y, c) in [(48, 50, 3), (49, 51, 2), (47, 51, 2), (48, 52, 1), (52, 49, 3), (53, 50, 2), (51, 50, 2)]:
        cv.put(x, y, GOLD[c], 'skirt')
    # 왼쪽 뒷자락 금테
    lb = back & (XX < 20) & ~np.roll(back, -1, 0)
    for y, x in zip(*np.where(lb)): cv.put(x, y, GOLD[2], 'skirt'); cv.put(x, y - 1, GOLD[1], 'skirt')

def legs(cv):
    W0, W1, W2 = IVORY[4], IVORY[3], IVORY[2]
    rows = {57: {28: W2, 29: W0, 30: W1, 35: W1, 36: W0, 37: W2},
            58: {27: GREEN[2], 28: GREEN[3], 29: GEM[2], 30: GREEN[3], 31: GREEN[2], 34: GREEN[2], 35: GREEN[3], 36: GEM[2], 37: GREEN[3], 38: GREEN[2]},
            59: {27: GREEN[1], 28: GREEN[2], 29: GOLD[2], 30: GREEN[2], 31: GREEN[1], 34: GREEN[1], 35: GREEN[2], 36: GOLD[2], 37: GREEN[2], 38: GREEN[1]},
            60: {28: W1, 29: W0, 30: W2, 35: W2, 36: W0, 37: W1},
            61: {27: GREEN[2], 28: GREEN[3], 29: GREEN[3], 30: GREEN[2], 31: GREEN[1], 34: GREEN[1], 35: GREEN[2], 36: GREEN[3], 37: GREEN[3], 38: GREEN[2]},
            62: {27: GOLD[1], 28: GOLD[2], 29: GOLD[2], 30: GOLD[1], 31: K, 34: K, 35: GOLD[1], 36: GOLD[2], 37: GOLD[2], 38: GOLD[1]}}
    for y, r in rows.items():
        for x, c in r.items(): cv.put(x, y, c, 'legs')

def torso(cv):
    # 드러난 어깨와 목
    sh = ell(32.5, 33, 8.5, 3.6) | rect(30, 29, 35, 31)
    cv.paint(sh, [SKIN['u'], SKIN['t'], SKIN['s'], SKIN['s']], 'torso', base=0.75, grad=0.3, bevel=0.6)
    # 어깨 트인 짙은 초록 보디스 (위에 굵은 금테)
    bod = poly([(23, 33), (42, 33), (39, 36), (38, 40), (27, 40), (26, 36)])
    cv.paint(bod, GREEN, 'torso', base=0.3, grad=0.3)
    for x in range(23, 43):
        if bod[33, x]: cv.put(x, 33, GOLD[2], 'torso')
    # 상아색 블라우스 앞판 (가운데 금빛 줄 하나)
    for y in range(34, 38):
        for x in range(30, 36):
            cv.put(x, y, IVORY[4] if x in (31, 32) else IVORY[3] if x in (30, 33) else IVORY[2], 'torso')
        cv.put(33, y, GOLD[2], 'torso')
    # 흰 레이스 깃 + 목 리본(초록·에메랄드)
    for x in range(28, 38): cv.put(x, 30, IVORY[4], 'torso')
    for x in range(29, 37): cv.put(x, 31, IVORY[3], 'torso')
    cv.stamp(29, 29, ["hjk.kjh", "hijOjih", "hh.r.hh"], PAL, 'torso')
    # 허리 큰 리본 + 에메랄드(금테)
    cv.stamp(23, 37, ["..hhhh.......hhhh..",
                      ".hjkkjih.aa.hijkkjh",
                      "hijkkjihaOraijkkjih",
                      "hiijjiihbrqbhijjiih",
                      ".hhhhh.ghaah.hhhhh.",
                      "......hi....ih.....",
                      ".....hih....hih....",
                      ".....hh......hh...."], PAL, 'torso')

def arms(cv):
    # 뒤팔(화면 왼쪽): 초록 소매 → 상아색 종 모양 소맷자락 → 흰 장갑
    cv.paint(poly([(23, 33), (26, 34), (24, 38), (21, 38)]), GREEN, 'backhand', base=0.4)
    cuff = poly([(20, 37), (25, 38), (24, 43), (15, 43), (17, 40)])
    cv.paint(cuff, IVORY, 'backhand', base=0.7, grad=0.2, bevel=0.7)
    for x in range(15, 25, 2):
        if cuff[42, x]: cv.put(x, 42, IVORY[1], 'backhand')
    cv.stamp(15, 43, [".zy.", "zyyx", ".xw."], PAL, 'backhand')
    # 앞팔(화면 오른쪽, 지팡이를 쥠): 소매가 옆으로 → 소맷자락이 아래로 늘어짐 → 장갑은 위로
    cv.paint(poly([(40, 33), (47, 34), (48, 37), (41, 37)]), GREEN, 'arm', base=0.45)
    cuff = poly([(44, 35), (52, 34), (54, 40), (49, 43), (44, 41)])
    cv.paint(cuff, IVORY, 'arm', base=0.7, grad=0.2, bevel=0.7)
    for (x, y) in [(45, 41), (47, 42), (49, 42), (51, 41), (53, 40)]: cv.put(x, y, IVORY[1], 'arm')
    cv.stamp(49, 30, [".zz.", "zzyx", "zyyx", ".xx."], PAL, 'arm')

BOW = ["hh.....hh",
       "hjh...hjh",
       "hkjhzhjkh",
       "hjjzrzjjh",
       "hiihzhiih",
       "hh.hih.hh",
       "...h.h...",
       "..h...h.."]
def bows(cv):
    cv.stamp(19, 4, BOW, PAL, 'bowL')
    # 오른쪽 리본: 머리 옆, 긴 리본 끈 두 가닥이 드릴 위로 늘어짐 (가장자리 어둡게·가운데 밝게)
    TAILS = [".hjh..hjh",
             ".hjh..hjh",
             ".hkh...hkh",
             "..hjh..hjh",
             "..hjh...hjh",
             "..hh....hh."]
    cv.stamp(41, 13, TAILS, PAL, 'bowR')
    cv.stamp(41, 6, BOW, PAL, 'bowR')

def draw():
    cv = Canvas()
    coil_drill(cv, [19.5, 18.5, 18.5, 19, 20], 13, [12, 12, 12, 11, 8], 'drillL', +1)
    coil_drill(cv, [46.5, 47.5, 47.5, 47, 46.5], 14, [12, 12, 12, 11, 8], 'drillR', -1)
    skirt(cv); legs(cv); torso(cv); arms(cv)
    head(cv); bows(cv)
    # 글자 그림의 빈칸 때문에 생긴 안쪽 구멍·한 칸 홈은 가장 가까운 칸 색으로 메움
    from scipy import ndimage as ndi
    for _ in range(2):
        a = cv.a
        n = sum(np.roll(np.roll(a, dy, 0), dx, 1) for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        fill = (ndi.binary_fill_holes(a) & ~a) | (~a & (n >= 3))
        if fill.any():
            _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
            cv.rgb[fill] = cv.rgb[iy[fill], ix[fill]]; cv.tag[fill] = cv.tag[iy[fill], ix[fill]]; cv.a |= fill
    seams(cv, ['skirt', 'legs', 'drillL', 'drillR', 'backhand', 'torso', 'arm', 'head', 'bowL', 'bowR'])
    return cv

# 동작에서 쓰는 값
LINE = K
GRIP = (50, 31)                     # 지팡이를 쥔 자리 (앞손 장갑 가운데)
SHIFT = -1                          # 테두리 두 겹이 틀 안에 들도록 그림 전체를 한 칸 위로
def eye_pixels():
    """눈 칸 [(x, y, 'L' 속눈썹 / 그 밖 홍채)] — 얼굴 글자 그림(FACE, (24,16)에 찍음)과 같은 자리"""
    out = []
    for x in range(26, 30): out.append((x, 21, 'L'))
    out.append((26, 22, 'L'))
    for x, k in zip(range(27, 30), 'EWE'): out.append((x, 22, k))
    for x, k in zip(range(27, 30), 'efe'): out.append((x, 23, k))
    for x in range(35, 39): out.append((x, 22, 'L'))
    out.append((38, 23, 'L'))
    for x, k in zip(range(35, 38), 'EWE'): out.append((x, 23, k))
    for x, k in zip(range(35, 38), 'efe'): out.append((x, 24, k))
    return [(x, y + SHIFT, k) for (x, y, k) in out]

if __name__ == '__main__':
    HERE = os.path.dirname(os.path.abspath(__file__))
    cv = draw()
    img = np.roll(cv.img(), SHIFT, 0); tag = np.roll(cv.tag, SHIFT, 0)
    np.save(os.path.join(HERE, 'base.npy'), img)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **{t: tag == t for t in
                        ('head', 'bowL', 'bowR', 'drillL', 'drillR', 'torso', 'arm', 'backhand', 'skirt', 'legs')})
    cv.ring(K2); cv.ring(K)
    np.save('/tmp/elem10_draw.npy', cv.img())
