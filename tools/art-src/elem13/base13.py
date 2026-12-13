# 정령사 v13 밑그림: 1판 자리(눈 22~25 · 턱 31 · 허리 리본 41 · 치맛단 56 · 발 61)에 뱀파이어 꼬마 비율.
# 머리는 1판보다 좁게(드릴을 옆으로 뻗지 않고 어깨 옆으로 늘어뜨림), 몸은 재질별 사다리로만 칠해 얼룩이 없게.
# 부위가 겹치는 곳은 뒤 부위를 짙게 칠해(occlude) 뱀파이어처럼 덩어리마다 경계가 또렷함.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *

HK = {str(i): ('hair', i) for i in range(7)}
CURL = {7: [".32123.", "3101234", "4212345", ".45556."],
        6: [".3212.", "310124", "421235", ".4556."],
        5: [".321.", "31024", "42135", ".456."],
        4: [".32.", "3104", "4236", ".56."]}
def drill(cv, segs, part):
    """드릴 머리: 위에서 아래로 고리 마디 [(왼쪽 x, 위 y, 폭)…] — 마디마다 왼쪽 위 반짝임, 아래는 짙은 그늘 줄"""
    for (x0, y0, w) in segs:
        cv.stamp(CURL[w], HK, x0, y0, part)

GK = {'y': ('gold', 1), 'Y': ('gold', 2), 'h': ('green', 1), 'g': ('green', 2), 'G': ('green', 3), 'D': ('green', 4), 'K': ('green', 5),
      'W': ('cream', 0), 'V': ('cream', 1), 'U': ('cream', 2), 'T': ('cream', 3), 'S': ('cream', 4), 'j': ('gem', 1), 'J': ('gem', 2),
      'o': ('gold', 0)}
BOW = [".yy...yY.",
       "yhgy.ygDY",
       "ygGGWGGDY",
       ".gGWoWGD.",
       ".DGGWGGK.",
       "..D.D.K..",
       "....D...."]

def body(cv):
    # ───── 뒤 머리 (드릴 사이를 메우는 그늘진 머리) ─────
    back = ell(33, 21, 14, 12)
    for (x, y) in back: cv.put(x, y, 'hair', 4 if y < 28 else 5, 'head')
    cv.layer()
    # ───── 치마 (뒤→앞) ─────
    pet = poly([(23, 43), (43, 43), (48, 50), (50, 55), (45, 57.5), (21, 57.5), (16, 55), (18, 50)])
    pet -= {(x, 57) for x in range(10, 56) if x % 3 == 0}
    shade(cv, pet, 'cream', 2.0, 'skirt', grad=1.2, rim=1, hi=0, outline=False)
    for (x, y) in pet:                                        # 세로 주름
        if (x - 1) % 3 == 0 and cv.lv[y, x] < 3: cv.put(x, y, 'cream', cv.lv[y, x] + 1, 'skirt')
    for yb in (48, 52, 56):                                   # 프릴 단 끝: 물결 그늘
        for x in range(12, 56):
            if (x, yb) in pet:
                cv.put(x, yb, 'cream', 3 if x % 3 else 4, 'skirt')
    # 겉치마: 짙은 초록, 앞이 갈라져 속치마가 보임, 금테 단 한 줄
    overL = poly([(26, 41), (31, 41), (29, 46), (27, 51), (25, 54), (21, 56), (16, 56), (14, 53), (17, 47)])
    overR = poly([(35, 41), (40, 41), (48, 47), (52, 53), (50, 56), (45, 56), (41, 54), (39, 51), (37, 46)])
    shade(cv, overL, 'green', 2.4, 'skirt', grad=1.4, rim=1, hi=1)
    shade(cv, overR, 'green', 3.0, 'skirt', grad=1.2, rim=1, hi=1)
    both = overL | overR
    for (x, y) in both:
        if (x, y + 1) not in both: cv.put(x, y, 'gold', 1 if x < 33 else 2, 'skirt')
    for y in range(42, 55):
        xl = max([x for (x, yy) in overL if yy == y], default=None)
        xr = min([x for (x, yy) in overR if yy == y], default=None)
        if xl is not None: cv.put(xl, y, 'gold', 1, 'skirt')
        if xr is not None: cv.put(xr, y, 'gold', 2, 'skirt')
    for (x, y) in [(17, 53), (21, 53), (19, 50), (45, 53), (49, 53), (47, 50), (23, 48), (43, 48)]:   # 금빛 잎 무늬
        cv.put(x, y, 'gold', 2, 'skirt'); cv.put(x, y - 1, 'gold', 3, 'skirt')
    # ───── 다리 (흰 스타킹 · 발목 리본 · 금테 구두) ─────
    LEG = ["VVU.",
           "VVU.",
           "gjGD",
           "VUT.",
           "hgGD",
           "KDKK"]
    cv.stamp(LEG, GK, 28, 56, 'legsL'); cv.stamp(LEG, GK, 35, 56, 'legsR')
    cv.put(29, 60, 'gold', 1, 'legsL'); cv.put(36, 60, 'gold', 1, 'legsR')
    # ───── 뒷팔(화면 왼쪽): 초록 소매 + 흰 소맷부리 + 장갑 ─────
    sl = poly([(21, 36), (25, 37), (24, 42), (20, 43), (19, 39)])
    shade(cv, sl, 'green', 2.6, 'handL', grad=1.0, rim=1, hi=1)
    CUFF = ["...UTS.",
            "..UTTS.",
            ".UTTSS.",
            ".TUTSS.",
            "UTSTS..",
            ".S.S...",
            "..UT...",
            "..TS..."]
    cv.stamp(CUFF, GK, 16, 42, 'handL')
    # ───── 윗몸 ─────
    sk = poly([(24, 31), (42, 31), (43, 35), (23, 35)])
    shade(cv, sk, 'skin', 1.3, 'torso', grad=0.8, rim=1, hi=0, outline=False)
    for x in range(26, 41): cv.put(x, 31, 'skin', 3, 'torso')      # 턱이 드리운 그늘
    bod = poly([(25, 35), (41, 35), (40, 42), (26, 42)])
    shade(cv, bod, 'green', 3.0, 'torso', grad=1.0, rim=1, hi=1)
    BOD = ["VWWWVVU",
           "yVWVVUY",
           "yVVUVUY",
           ".yVUUY.",
           ".yUUTY.",
           "..yTY.."]
    cv.stamp(BOD, GK, 30, 36, 'torso')
    band = poly([(21, 34), (45, 34), (45, 36), (21, 36)])
    shade(cv, band, 'green', 2.3, 'torso', grad=1.0, rim=1, hi=0, outline=False)
    for x in range(21, 46): cv.put(x, 34, 'gold', 1 if x % 3 else 2, 'torso')
    for x in range(30, 37): cv.put(x, 34, 'cream', 0, 'torso'); cv.put(x, 35, 'cream', 1, 'torso'); cv.put(x, 36, 'cream', 1, 'torso')
    COL = [".WVWVWVWV.",
           "..gGWjWGg.",
           "...DGJGD..",
           "....D.D..."]
    cv.stamp(COL, GK, 28, 31, 'torso')
    # 허리 큰 리본 + 에메랄드 브로치
    WB = [".yy.......yy.",
          "yhgGy...yGGDY",
          "yggGGyoyGGGDY",
          ".gGGDyjyDGGD.",
          ".DGGDYJYDGGK.",
          "..DDK.D.KDK..",
          ".....GDG.....",
          "....GD.DG....",
          "....D...D...."]
    cv.stamp(WB, GK, 27, 39, 'skirt')

def head(cv):
    # ───── 드릴 머리 (어깨 옆으로 늘어짐, 아래로 갈수록 가늘게) ─────
    drill(cv, [(16, 14, 6), (15, 18, 6), (15, 22, 6), (15, 26, 6), (16, 30, 5), (16, 34, 5), (17, 37, 4)], 'drillL')
    drill(cv, [(45, 13, 6), (46, 17, 6), (46, 21, 6), (46, 25, 6), (46, 29, 5), (46, 33, 5), (46, 36, 4)], 'drillR')
    cv.layer()
    # ───── 머리 덩어리 ─────
    hair = ell(33, 16, 12, 9.5) | ell(33, 10, 8, 4)
    for (x, y) in hair:
        u = (x - 33) / 12; v = (y - 16) / 9.5
        cv.put(x, y, 'hair', round(2.2 + 1.3 * u + 0.9 * v), 'head')
    for (x, y) in inner_edge(hair):
        cv.put(x, y, 'hair', 5 if (x > 34 or y > 16) else 4, 'head')
    for pts in [[(31, 7), (28, 10), (25, 14), (23, 19)], [(36, 7), (39, 10), (42, 14), (43, 18)], [(34, 7), (33, 10)],
                [(37, 13), (38, 16)], [(29, 14), (27, 17)]]:
        for (a, b) in zip(pts, pts[1:]):
            for (x, y) in line(*a, *b): cv.put(x, y, 'hair', 3 if x < 33 else 4, 'head')
    # 천사의 고리: 끊김 없는 반짝임 띠 + 아래 한 단 밝은 줄
    ring_ = [(24, 14), (25, 13), (26, 13), (27, 12), (28, 12), (29, 11), (30, 11), (31, 11), (32, 11), (34, 11), (35, 11),
             (36, 11), (37, 12), (38, 12), (39, 13)]
    for (x, y) in ring_:
        cv.put(x, y, 'hair', 0 if x < 36 else 1, 'head'); cv.put(x, y + 1, 'hair', 1 if x < 34 else 2, 'head')
    cv.put(33, 11, 'hair', 2, 'head')
    # ───── 얼굴 ─────
    cv.layer()
    face = ell(33, 24, 8, 6) | rect(29, 29, 37, 30)
    face -= {(25, 29), (25, 30), (41, 29), (41, 30), (26, 30), (40, 30), (29, 30), (37, 30)}
    for (x, y) in face: cv.put(x, y, 'skin', 2 if (x >= 39 or y >= 30) else 1, 'head')
    # 앞머리 (옆으로 넘긴, 끝이 뾰족)
    edge = {24: 26, 25: 23, 26: 21, 27: 20, 28: 21, 29: 22, 30: 20, 31: 19, 32: 20, 33: 21, 34: 19, 35: 18, 36: 19, 37: 20,
            38: 21, 39: 20, 40: 22, 41: 24, 42: 27}
    for x, e in edge.items():
        for y in range(14, e + 1):
            u = (x - 33) / 8
            lv = 2 + (1 if y >= e - 1 else 0) + (1 if u > .45 else 0) - (1 if (y < 17 and u < .2) else 0)
            cv.put(x, y, 'hair', lv, 'head')
        cv.put(x, e, 'hair', 4 if x < 40 else 5, 'head')
        if e + 1 <= 29 and 25 <= x <= 41: cv.put(x, e + 1, 'skin', 2, 'head')
    # 옆머리 가닥
    for y in range(20, 32):
        if y < 31: cv.put(24, y, 'hair', 3 if y < 26 else 4, 'head')
        if y < 29: cv.put(25, y, 'hair', 2 if y < 25 else 3, 'head')
        if y < 30: cv.put(42, y, 'hair', 4, 'head'); cv.put(41, y, 'hair', 3 if y < 24 else 4, 'head')
        if y < 28: cv.put(43, y, 'hair', 5, 'head')
    cv.put(23, 31, 'hair', 5, 'head'); cv.put(24, 31, 'hair', 5, 'head'); cv.put(42, 30, 'hair', 5, 'head')
    # 눈: 속눈썹 · 올리브 초록 홍채 · 반짝임 (오른눈은 3/4 시점이라 한 칸 좁음)
    E = []
    for x in range(27, 31): E.append((x, 22, 'L'))
    E.append((26, 23, 'L'))
    for x in range(36, 39): E.append((x, 22, 'L'))
    E.append((39, 23, 'L'))
    for x in range(27, 31): E += [(x, 23, 'I'), (x, 24, 'I')]
    for x in range(36, 39): E += [(x, 23, 'I'), (x, 24, 'I')]
    for (x, y, k) in E:
        if k == 'L': cv.put(x, y, 'line', 0, 'head')
    for (x, y, l) in [(27, 23, 4), (28, 23, 3), (29, 23, 0), (30, 23, 3), (27, 24, 3), (28, 24, 2), (29, 24, 1), (30, 24, 2),
                      (36, 23, 3), (37, 23, 0), (38, 23, 4), (36, 24, 2), (37, 24, 1), (38, 24, 3)]:
        cv.put(x, y, 'eye', l, 'head')
    for (x, y, m, l) in [(28, 25, 'eye', 1), (29, 25, 'eye', 1), (37, 25, 'eye', 1), (27, 25, 'skin', 1), (30, 25, 'skin', 1),
                         (36, 25, 'skin', 1), (38, 25, 'skin', 2), (27, 26, 'blush', 0), (28, 26, 'blush', 0),
                         (38, 26, 'blush', 0), (39, 26, 'blush', 0), (34, 28, 'mouth', 0), (35, 28, 'skin', 2)]:
        cv.put(x, y, m, l, 'head')
    # ───── 머리 리본 ─────
    cv.stamp(BOW, GK, 15, 10, 'bowL'); cv.stamp(BOW, GK, 43, 9, 'bowR')
    return E

GRIP = (51, 37)
def front_arm(cv):
    """앞팔(화면 오른쪽): 어깨에서 팔꿈치로 내려갔다가 가슴 높이로 올라와 흰 장갑으로 지팡이를 쥠. 흰 소맷부리가 아래로 늘어짐."""
    ARM = ["gg.......",
           "hgGy.....",
           "ggGGy..VW",
           ".gGGGyVWV",
           ".GGGGgVVU",
           "..GGGgDUT",
           "..VUVUTD.",
           "..UVUTS..",
           "..UUTTS..",
           "..VUTSS..",
           "..UTSTS..",
           "...S.S...",]
    cv.stamp(ARM, GK, 43, 35, 'arm')

def make():
    cv = Canvas()
    body(cv)
    E = head(cv)
    front_arm(cv)
    cv.occlude({'head': 'H', 'bowL': 'H', 'bowR': 'H', 'legsL': 'L', 'legsR': 'L'})
    return cv, E

LINE_RING = (16, 10, 18); K2 = (40, 26, 30)
_cache = {}
def eye_pixels():
    if 'E' not in _cache: _cache['cv'], _cache['E'] = make()
    return [(x, y, 'L' if k == 'L' else 'I') for (x, y, k) in _cache['E']]

def parts(cv, img):
    A = img[..., 3] > 0
    P = cv.part
    m = lambda *names: A & np.isin(P, list(names))
    return dict(head=m('head'), bowL=m('bowL'), bowR=m('bowR'), arm=m('arm'), drillL=m('drillL'), drillR=m('drillR'),
                backhand=m('handL'), legs=m('legsL', 'legsR'))

if __name__ == '__main__':
    cv, E = make()
    img = cv.img()
    np.save(os.path.join(HERE, 'base.npy'), img)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **parts(cv, img))
    gridview(img, '/tmp/e13/b13g.png')
    print('ok', (img[..., 3] > 0).sum())
