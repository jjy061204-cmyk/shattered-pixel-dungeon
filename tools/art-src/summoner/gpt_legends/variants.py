# 5성 전설 나머지 다섯 (12-22 밤): 사용자가 준 GPT 그림 둘(아스트레아·엘리시아)의 몸 틀을 빌려
#  부위(머리카락·살·눈·리본·옷 밝은 천·푸른 장식·망토·짙은 남빛·금·신발)를 나누어 새 빛깔 사다리로 다시 칠하고
#  (밝기 차례는 그대로 두어 원래 명암을 살림) 투구·두건·왕관·무기는 새로 손도트로 찍음
#   가론 = 아스트레아 틀: 짙은 적갈색 머리(꼬리를 짧게)·붉은 머리띠·볼 흉터·호박색 눈·강철 갑옷·어깨 갑옷·붉은 망토·대검
#   실피나 = 아스트레아 틀: 청록 머리·초록 깃털·흰 웃옷·초록 망토·가죽 띠·나무 장궁(공격 때 시위를 당겨 쏨)
#   바르칸 = 아스트레아 틀: 면갑 달린 은빛 투구(틈으로 빛나는 눈)·뒤로 흐르는 붉은 깃털 장식·푸른 강철 판금·붉은 망토·탑 방패(공격은 방패 밀치기)
#   카엘 = 아스트레아 틀: 머리카락 자리를 두건으로·복면·보랏빛으로 빛나는 눈·꼬리 자리를 나부끼는 보라 목도리·짙은 옷·쌍단검
#   프레야 = 엘리시아 틀: 후광을 지우고 얼음 왕관·흰 하늘빛 머리·하늘빛 드레스·얼음 결정 지팡이
import colorsys
import numpy as np
import build
import overlay
from build import over, shift, rot, F

def hsv(c):
    return colorsys.rgb_to_hsv(*(np.array(c[:3], float) / 255))

def lum(c): return 0.3 * int(c[0]) + 0.59 * int(c[1]) + 0.11 * int(c[2])

# ---------- 부위 나누기 ----------
SKIN_A = {(252, 214, 181), (242, 220, 205)}

def classes_astrea(o):
    H, W = o.shape[:2]; cl = np.full((H, W), '', object)
    for y in range(H):
        for x in range(W):
            c = o[y, x]
            if not c[3]: continue
            h, s, v = hsv(c); h *= 360
            t = tuple(int(k) for k in c[:3])
            face = 19 <= x <= 29 and 21 <= y <= 29
            if t in SKIN_A: k = 'skin'
            elif 19 <= x <= 24 and 27 <= y <= 28 and h < 26 and v > 0.6: k = 'skin'
            elif face and 10 <= h <= 32 and s < 0.62 and v > 0.75: k = 'skin'
            elif face and 205 <= h <= 235 and s > 0.4 and v > 0.6: k = 'eye'
            elif 14 <= x <= 21 and 12 <= y <= 18 and 195 <= h <= 265: k = 'ribbon'
            elif (x <= 16 or y <= 29) and ((12 <= h <= 55 and s >= 0.45 and v >= 0.55) or (h <= 32 and v < 0.45)):
                k = 'tail' if (x <= 16 and y >= 22) else 'hair'
            elif 25 <= h <= 55 and s >= 0.45: k = 'gold'
            elif y >= 40 and s < 0.2 and 0.5 < v < 0.8: k = 'boot'
            elif (s < 0.36 and v >= 0.6) or s < 0.08: k = 'light'
            elif 205 <= h <= 240 and s >= 0.35 and v >= 0.45: k = 'cape' if (x <= 18 and y >= 33) else 'accent'
            elif v < 0.45: k = 'navy'
            else: k = 'other'
            cl[y, x] = k
    return cl

def classes_elysia(o):
    H, W = o.shape[:2]; cl = np.full((H, W), '', object)
    for y in range(H):
        for x in range(W):
            c = o[y, x]
            if not c[3]: continue
            h, s, v = hsv(c); h *= 360
            face = 19 <= x <= 31 and 18 <= y <= 28
            if y <= 12: k = 'halo'
            elif face and h <= 30 and 0.27 <= s <= 0.66 and v > 0.88: k = 'skin'
            elif not face and h <= 30 and 0.27 <= s <= 0.56 and v > 0.9 and x >= 28: k = 'skin'      # 앞손
            elif 200 <= h <= 235 and s > 0.4: k = 'eye'
            elif v < 0.74: k = 'outline'
            elif s >= 0.45: k = 'gold'
            else: k = 'cream'
            cl[y, x] = k
    return cl

def remap(o, cl, cls, ramp):
    """부위 cls의 칸들을 밝기 차례대로 새 사다리 ramp(어두움→밝음)에 옮김"""
    if isinstance(cls, str): cls = (cls,)
    pts = [(y, x) for y, x in zip(*np.where(np.isin(cl, cls)))]
    if not pts: return
    ls = sorted(set(lum(o[y, x]) for y, x in pts))
    lo, hi = ls[0], ls[-1]
    R = np.array(ramp, float); n = len(R)
    for y, x in pts:
        t = 0 if hi == lo else (lum(o[y, x]) - lo) / (hi - lo)
        f = t * (n - 1); i = int(f); u = f - i
        # 사다리 칸 사이는 가까운 쪽으로 (중간색을 만들지 않음 — 도트답게)
        c = R[min(n - 1, i + (1 if u >= 0.5 else 0))]
        o[y, x, :3] = c.astype(np.uint8)

def grid(o, x0, y0, rows, pal, layer_only=False):
    """글자 격자를 칠함 ('.'은 그대로, ' '도 그대로)"""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in '. ': continue
            x, y = x0 + i, y0 + j
            if 0 <= x < F and 0 <= y < F:
                if ch == '-': o[y, x] = 0
                else: o[y, x, :3] = pal[ch]; o[y, x, 3] = 255

def blank(): return np.zeros((F, F, 4), np.uint8)

# ---------- 무기 손도트 ----------
STEEL = {'o': (26, 26, 40), 'W': (244, 248, 252), 'L': (198, 206, 222), 'M': (142, 152, 174), 'D': (92, 100, 126),
         'G': (238, 194, 86), 'g': (168, 116, 44), 'b': (120, 72, 42), 'B': (72, 42, 26), 'R': (214, 52, 52), 'r': (130, 24, 30)}

def greatsword():
    w = blank()
    rows = ['...oo...',
            '..oWLo..',
            '..oWLDo.',
            '.oWWLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo',
            '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo', '.oWLLMDo']
    grid(w, 29, 8, rows, STEEL)                       # 칼날 y 8~26 (가운데 줄 x 32·33)
    grid(w, 26, 27, ['oooooooooooo', 'oGGGGGGGGGGo', 'oggggRRggggo', '.ooooooooooo'], STEEL)   # 넓은 가드
    grid(w, 31, 31, ['obBo', 'obBo', 'obBo', 'oGgo', '.oo.'], STEEL)                         # 손잡이·자루 끝
    return w

def dagger(x0, y0, flip=False):
    w = blank()
    rows = ['..o..', '.oWo.', '.oWLo', '.oWLo', '.oWLo', '.oWDo', 'oGGGo', '.obo.', '.oGo.', '..o..']
    if flip: rows = rows[::-1]
    grid(w, x0, y0, rows, STEEL)
    return w

SHIELD = {'o': (18, 22, 46), 's': (220, 228, 244), 't': (150, 160, 190), 'F': (70, 110, 210), 'f': (48, 80, 170), 'd': (34, 56, 130),
          'G': (240, 198, 90), 'g': (176, 124, 46), 'W': (250, 252, 255)}

def shield():
    w = blank()
    rows = ['..oooooooo..',
            '.ossssssssto',
            'osWFFGGFFfto',
            'osFFFGGFFfdo',
            'osFFFGGFFfdo',
            'osGGGGGGGGgo',
            'osgggGGgggdo',
            'osFFFGGFffdo',
            'osFFFGGFffdo',
            'osFFFGGFffdo',
            'osFFFGGFffdo',
            'osFFFGGfffdo',
            'osFFFGGfffdo',
            'osFFfGGfffdo',
            'osFffGGffddo',
            '.osffGGffdo.',
            '.osffGGfddo.',
            '..osfGGfdo..',
            '..ostGgtto..',
            '...ostttto..',
            '....oooo....']
    grid(w, 27, 22, rows, SHIELD)
    return w

WOOD = {'o': (40, 22, 14), 'w': (196, 140, 84), 'm': (146, 96, 54), 'd': (98, 60, 32), 's': (236, 236, 214), 'Y': (220, 236, 120),
        'G': (110, 196, 120), 'A': (210, 214, 226), 'a': (120, 126, 146)}

def bow(pull=0, arrow=False):
    """세로 장궁: 손(32,31) 앞으로 둥글게. pull = 시위를 몸 쪽으로 당긴 칸 수"""
    w = blank()
    cx, cy = 32, 31
    pts = []
    for y in range(19, 44):
        t = (y - cy) / 12.0
        x = cx + 2 - int(round(5 * t * t))                  # 가운데가 앞(오른쪽)으로 불룩
        pts.append((x, y))
    for (x, y) in pts:                                       # 활대 두 칸 굵기 + 외곽선
        for dx, ch in ((-1, 'o'), (0, 'w' if y < cy else 'm'), (1, 'd'), (2, 'o')):
            if w[y, x + dx, 3] == 0 or ch != 'o': w[y, x + dx, :3] = WOOD[ch]; w[y, x + dx, 3] = 255
    for y in (19, 43):                                       # 끝 마디
        x = pts[y - 19][0]; w[y, x:x + 2, :3] = WOOD['o']
    top, bot = pts[0], pts[-1]
    mx = min(top[0], bot[0]) - pull
    for (x0, y0), (x1, y1) in ((top, (mx, cy)), ((mx, cy), bot)):   # 시위
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
            if w[y, x, 3] == 0: w[y, x, :3] = WOOD['s']; w[y, x, 3] = 255
    if arrow:                                                # 화살: 시위에서 앞으로
        for x in range(mx, 44):
            w[cy, x, :3] = WOOD['A'] if x > 40 else WOOD['m']; w[cy, x, 3] = 255
        w[cy - 1, 43, :3] = WOOD['a']; w[cy + 1, 43, :3] = WOOD['a']; w[cy - 1, 43, 3] = w[cy + 1, 43, 3] = 255
        w[cy - 1, mx + 1, :3] = WOOD['G']; w[cy + 1, mx + 1, :3] = WOOD['G']; w[cy - 1, mx + 1, 3] = w[cy + 1, mx + 1, 3] = 255
    return w

ICE = {'o': (26, 50, 120), 'W': (246, 254, 255), 'I': (176, 232, 255), 'i': (112, 192, 246), 'j': (64, 134, 222)}

# ---------- 다섯 ----------
def base_astrea():
    body, _ = build.base('astrea')
    return body, classes_astrea(body)

def garon():
    o, cl = base_astrea()
    for y, x in zip(*np.where(cl == 'tail')):
        if y >= 30: o[y, x] = 0; cl[y, x] = ''                 # 꼬리를 짧게 묶은 머리로
    remap(o, cl, ('hair', 'tail'), [(30, 14, 12), (62, 28, 20), (98, 46, 30), (136, 68, 42), (172, 98, 62)])
    remap(o, cl, 'ribbon', [(80, 16, 22), (160, 36, 38), (218, 70, 58)])
    remap(o, cl, 'eye', [(196, 124, 36), (244, 182, 70)])
    remap(o, cl, 'light', [(92, 98, 118), (140, 148, 168), (188, 196, 212), (228, 234, 242)])
    remap(o, cl, 'accent', [(58, 64, 84), (94, 102, 124), (128, 136, 158)])
    remap(o, cl, 'cape', [(72, 16, 24), (122, 26, 32), (172, 42, 40), (212, 72, 60)])
    remap(o, cl, 'navy', [(22, 20, 28), (38, 36, 48)])
    remap(o, cl, 'gold', [(104, 66, 30), (172, 122, 60), (222, 172, 92)])
    remap(o, cl, 'boot', [(52, 36, 30), (86, 60, 46), (122, 92, 68)])
    band = {'R': (196, 44, 44), 'r': (120, 22, 30), 'h': (236, 96, 80)}
    for x in range(17, 30):                                       # 붉은 머리띠
        if cl[17, x] in ('hair', 'ribbon'): o[17, x, :3] = band['h' if x < 21 else 'R']
        if cl[18, x] in ('hair', 'ribbon'): o[18, x, :3] = band['r']
    o[25, 21, :3] = (196, 96, 92); o[26, 22, :3] = (196, 96, 92); o[24, 20, :3] = (216, 132, 120)   # 볼 흉터
    for y, x in zip(*np.where(np.isin(cl, ('hair', 'tail', 'ribbon')))):
        if cl[y, x] == 'tail' or x <= 12 or (x <= 18 and y >= 21): o[y, x] = 0
    M = {'hair': ((22, 8, 8), (62, 26, 18), (96, 42, 28), (140, 70, 44)),
         'hairD': ((22, 8, 8), (0, 0, 0), (52, 20, 14), (0, 0, 0), 'flat'),
         'beard': ((22, 8, 8), (50, 20, 14), (78, 34, 22), (108, 52, 32)),
         'band': ((60, 8, 14), (130, 22, 30), (190, 40, 42), (236, 96, 80)),
         'plate': ((14, 14, 22), (46, 48, 62), (74, 78, 96), (124, 128, 150)),
         'plate2': ((14, 14, 22), (70, 74, 92), (110, 114, 134), (170, 174, 192)),
         'paul': ((14, 14, 22), (58, 60, 78), (96, 100, 122), (176, 180, 200)),
         'bone': ((40, 30, 24), (176, 160, 126), (226, 214, 184), (250, 246, 232)),
         'red': ((0, 0, 0), (0, 0, 0), (200, 40, 40), (0, 0, 0), 'flat'),
         'belt': ((24, 14, 10), (60, 38, 26), (92, 60, 40), (128, 88, 58)),
         'gold': ((60, 36, 10), (170, 120, 50), (226, 176, 80), (250, 222, 140))}
    sh = [('hair', 'poly', [(13, 24), (11, 19), (9, 16), (12, 15), (11, 12), (14, 12), (15, 9), (18, 11), (20, 7), (22, 11), (25, 8), (26, 12),
                            (29, 11), (29, 14), (31, 16), (30, 19), (29, 23), (27, 20), (25, 21.5), (23, 19.5), (21, 21.5), (19, 19.5), (18, 23), (16, 25)]),
          ('hairD', 'line', [(15, 12), (17, 17)], 0.7), ('hairD', 'line', [(20.5, 9), (21, 15)], 0.7), ('hairD', 'line', [(25.5, 10), (25, 15)], 0.7),
          ('band', 'line', [(10.5, 17), (30, 16)], 1.6), ('band', 'line', [(11, 17), (7, 20), (8, 23)], 1.1),
          ('beard', 'poly', [(20, 26.5), (28.5, 26), (28, 28.5), (24.5, 30), (21, 29)]),
          ('plate', 'poly', [(17, 29), (29, 29), (30.5, 33), (28.5, 38), (18, 38), (16, 33)]),
          ('plate2', 'ell', [(19, 27.5), (28, 30.2)]),
          ('red', 'poly', [(23, 31), (24.6, 32.6), (23, 34.4), (21.4, 32.6)]),
          ('belt', 'rect', [(17, 37), (29.5, 39.2)]), ('gold', 'rect', [(22, 36.8), (24.6, 39.4)]),
          ('paul', 'ell', [(11.5, 27), (19, 32.5)]),
          ('paul', 'ell', [(25.5, 26), (34, 32)]), ('bone', 'poly', [(29.5, 26.5), (32.5, 21.5), (32.5, 27)]), ('bone', 'poly', [(13, 27.5), (11, 23.5), (15.5, 27.2)])]
    o = overlay.apply(o, sh, M)
    return o, greatsword()

def silphina():
    o, cl = base_astrea()
    remap(o, cl, ('hair', 'tail'), [(16, 56, 66), (24, 96, 108), (34, 148, 148), (62, 194, 178), (126, 226, 200), (196, 246, 228)])
    remap(o, cl, 'ribbon', [(28, 70, 32), (72, 144, 52), (156, 214, 86)])
    remap(o, cl, 'eye', [(30, 150, 120), (90, 214, 172)])
    remap(o, cl, 'light', [(118, 148, 118), (180, 206, 170), (226, 238, 214), (248, 252, 240)])
    remap(o, cl, 'accent', [(34, 90, 60), (62, 142, 82), (112, 192, 112)])
    remap(o, cl, 'cape', [(18, 54, 40), (32, 90, 58), (52, 128, 76), (82, 162, 96)])
    remap(o, cl, 'navy', [(16, 34, 28), (28, 54, 40)])
    remap(o, cl, 'gold', [(92, 56, 30), (152, 102, 56), (204, 152, 82)])
    remap(o, cl, 'boot', [(70, 46, 30), (110, 76, 48), (152, 112, 72)])
    for y, x in zip(*np.where(cl == 'tail')): o[y, x] = 0
    M = {'hood': ((10, 30, 20), (30, 76, 46), (48, 112, 64), (84, 156, 90)),
         'rim': ((10, 30, 20), (110, 170, 90), (150, 204, 110), (196, 232, 150)),
         'vest': ((30, 18, 10), (96, 62, 34), (138, 94, 54), (182, 134, 84)),
         'lace': ((0, 0, 0), (0, 0, 0), (232, 220, 180), (0, 0, 0), 'flat'),
         'strap': ((26, 14, 8), (70, 42, 24), (104, 66, 38), (140, 96, 60))}
    sh = [('hood', 'poly', [(11, 26), (9, 19), (10, 13), (14, 9), (20, 7.5), (26, 8.5), (30, 11), (32, 16), (32.5, 22), (30.5, 22), (29.5, 17.5),
                            (26, 15.2), (21, 15.2), (18.2, 17), (17.4, 21), (17.4, 27), (14, 29)]),
          ('hood', 'poly', [(14, 28), (9, 40), (13.5, 42.5), (17.5, 31)]),
          ('rim', 'line', [(30.8, 22), (29.8, 17.2), (26, 15), (21, 15), (18, 16.8), (17.2, 21), (17.2, 27)], 0.9),
          ('vest', 'poly', [(18, 29), (28, 29), (29.2, 37), (17, 37)]),
          ('lace', 'line', [(22, 30.2), (24.2, 32.4)], 0.6), ('lace', 'line', [(24.2, 30.2), (22, 32.4)], 0.6),
          ('lace', 'line', [(22, 33.4), (24.2, 35.6)], 0.6), ('lace', 'line', [(24.2, 33.4), (22, 35.6)], 0.6),
          ('strap', 'line', [(17, 29.5), (28.5, 39)], 1.3)]
    o = overlay.apply(o, sh, M)
    feather = {'o': (24, 56, 26), 'G': (110, 186, 70), 'g': (64, 132, 46), 'Y': (214, 236, 124)}
    grid(o, 13, 6, ['....o', '...oYo', '..oYGo', '..oGGo', '.oGGgo', '.oGgo.', 'oGgo..', 'ogo...'], feather)   # 깃털
    return o, bow()

def silphina_attack(_w):
    return [shift(bow(1), 0, -1), bow(4, arrow=True), bow(0)]

def barkan():
    o, cl = base_astrea()
    remap(o, cl, ('hair', 'tail', 'ribbon'), [(60, 10, 18), (112, 22, 30), (172, 38, 42), (216, 66, 58), (242, 112, 92)])
    remap(o, cl, 'light', [(66, 88, 146), (108, 134, 194), (160, 184, 226), (214, 228, 248)])
    remap(o, cl, 'accent', [(34, 50, 118), (54, 80, 170), (86, 116, 208)])
    remap(o, cl, 'cape', [(64, 14, 22), (110, 24, 32), (160, 38, 40), (200, 64, 56)])
    remap(o, cl, 'navy', [(14, 18, 40), (26, 32, 64)])
    remap(o, cl, 'boot', [(40, 46, 70), (70, 78, 108), (112, 120, 152)])
    helm = {'o': (16, 20, 40), 'W': (246, 250, 255), 'L': (196, 206, 226), 'M': (142, 154, 184), 'D': (88, 98, 132),
            'K': (10, 12, 24), 'E': (150, 226, 255), 'G': (240, 198, 90)}
    rows = ['......ooooo......',
            '....oooWWLooo....',
            '...oWWLLLLLMMo...',
            '..oWLLLLGLLLMMDo.',
            '.oWLLLLLGLLLLMMDo',
            '.oLLLLLLGLLLLMMDo',
            'oLLLLLLLGLLLLLMDo',
            'oLLLLLLLGLLLLMMDo',
            'oLLLLLLLLLLLLMMDo',
            'oMLLLLLLLLLLLLMDo',
            'oMMLLoooooooooooo',
            'oMMLLoKKEKKKKEKKo',
            'oMMMLoooooooooooo',
            'oMMMLLMMMMMMMMDDo',
            'oDMMLLMMMoMMoMDDo',
            '.oDMMLMMMoMMoMDo.',
            '..oDDMMMMMMMMDo..',
            '...ooooooooooo...']
    grid(o, 15, 12, rows, helm)
    M = {'plate': ((12, 16, 40), (48, 70, 140), (80, 108, 190), (150, 178, 236)),
         'plate2': ((12, 16, 40), (40, 58, 120), (66, 90, 168), (120, 150, 220)),
         'trim': ((0, 0, 0), (0, 0, 0), (240, 198, 90), (0, 0, 0), 'flat'),
         'seam': ((0, 0, 0), (0, 0, 0), (26, 36, 80), (0, 0, 0), 'flat')}
    sh = [('plate', 'poly', [(17, 29), (29, 29), (30.5, 34), (28.5, 39), (18, 39), (16, 34)]),
          ('trim', 'line', [(23.2, 29.5), (23.2, 38.5)], 0.9), ('trim', 'line', [(17.5, 29.6), (28.5, 29.6)], 0.8),
          ('plate2', 'rect', [(17, 39), (29.4, 41.4)]), ('seam', 'line', [(21.2, 39.2), (21.2, 41.2)], 0.6), ('seam', 'line', [(25.2, 39.2), (25.2, 41.2)], 0.6),
          ('plate', 'ell', [(10.5, 26), (19.5, 32.5)]), ('plate2', 'ell', [(11.5, 30), (19.5, 35.5)]), ('trim', 'line', [(11.5, 29.4), (18.5, 27)], 0.7)]
    o = overlay.apply(o, sh, M)
    return o, shield()

def kael():
    o, cl = base_astrea()
    remap(o, cl, ('hair', 'ribbon'), [(14, 10, 24), (28, 22, 44), (46, 36, 68), (68, 56, 96), (96, 82, 128)])
    remap(o, cl, 'tail', [(36, 18, 84), (78, 40, 158), (126, 76, 196), (172, 122, 228)])
    for y, x in zip(*np.where(cl == 'skin')):                       # 복면: 눈 아래 얼굴
        if 19 <= x <= 29 and y >= 25: cl[y, x] = 'mask'
    remap(o, cl, 'mask', [(30, 24, 46), (46, 38, 68), (62, 52, 90)])
    for y, x in zip(*np.where(cl == 'eye')):                        # 보랏빛으로 빛나는 눈
        o[y, x, :3] = (250, 214, 255) if y == 23 else (214, 110, 255)
    remap(o, cl, 'light', [(52, 46, 70), (74, 68, 96), (102, 96, 126), (130, 124, 156)])
    remap(o, cl, 'accent', [(48, 34, 88), (74, 54, 128), (102, 78, 168)])
    remap(o, cl, 'cape', [(18, 12, 32), (34, 24, 56), (54, 38, 84), (74, 54, 108)])
    remap(o, cl, 'navy', [(12, 10, 20), (22, 18, 34)])
    remap(o, cl, 'gold', [(88, 88, 108), (148, 148, 168), (200, 200, 216)])
    remap(o, cl, 'boot', [(24, 20, 34), (40, 34, 54), (62, 54, 80)])
    M = {'hood': ((10, 8, 20), (30, 24, 48), (48, 38, 74), (74, 60, 108)),
         'strap': ((10, 8, 14), (40, 30, 40), (64, 48, 60), (96, 74, 88)),
         'pouch': ((10, 8, 14), (60, 44, 50), (90, 68, 74), (126, 98, 104)),
         'guard': ((10, 8, 20), (48, 44, 70), (78, 72, 104), (130, 124, 160)),
         'stud': ((0, 0, 0), (0, 0, 0), (190, 186, 210), (0, 0, 0), 'flat')}
    sh = [('hood', 'poly', [(13, 13), (5.5, 21.5), (9, 23.5), (14, 19)]),
          ('strap', 'line', [(18, 29.5), (29, 38)], 1.2), ('strap', 'rect', [(17, 37), (29.5, 38.8)]),
          ('pouch', 'rect', [(18, 37.4), (21.4, 41.2)]), ('pouch', 'rect', [(26, 37.4), (28.8, 40.4)]),
          ('guard', 'ell', [(26, 26.5), (32.5, 31.5)]), ('stud', 'line', [(21.5, 31.5), (21.6, 31.6)], 0.8), ('stud', 'line', [(25.5, 34.5), (25.6, 34.6)], 0.8)]
    o = overlay.apply(o, sh, M)
    w = over(dagger(30, 21), dagger(14, 35, flip=True))
    return o, w

def kael_attack(_w):
    front, back = dagger(30, 21), dagger(14, 35, flip=True)      # 앞손 단검만 휘두름
    return [over(rot(front, (32, 31), a), back) for a in (-40, 70, 20)]

def freya():
    body, weap = build.base('elysia')
    o = body; cl = classes_elysia(o)
    for y, x in zip(*np.where(cl == 'halo')): o[y, x] = 0
    remap(o, cl, 'gold', [(84, 110, 168), (132, 160, 212), (184, 208, 238), (222, 236, 250), (248, 252, 255)])
    remap(o, cl, 'cream', [(38, 76, 168), (60, 116, 210), (96, 158, 236), (146, 198, 246), (198, 228, 252)])
    remap(o, cl, 'outline', [(20, 26, 66), (34, 46, 104), (52, 70, 140)])
    # 얼음 왕관
    grid(o, 17, 8, ['..o.....o.....o..',
                    '.oWo...oWo...oIo.',
                    '.oIo.o.oIo.o.oIo.',
                    'oIIIoWoIIioWoIiio',
                    'oiIIIIiIIIiIIIijo',
                    '.ooooooooooooooo.'], ICE)
    M = {'braid': ((24, 36, 86), (150, 172, 218), (200, 218, 244), (240, 248, 255)),
         'tie': ((20, 40, 100), (70, 150, 230), (130, 210, 250), (210, 244, 255)),
         'fur': ((70, 90, 130), (200, 210, 228), (236, 242, 250), (255, 255, 255)),
         'bod': ((10, 20, 60), (30, 56, 130), (48, 86, 176), (90, 140, 220)),
         'lace': ((0, 0, 0), (0, 0, 0), (214, 236, 255), (0, 0, 0), 'flat')}
    sh = [('erase', 'poly', [(7.5, 27), (15.6, 27), (15, 45), (7.5, 45)])]
    for i in range(7):
        cx = 14.2 - i * 0.45 + (0.6 if i % 2 else 0); cy = 25.6 + i * 2.3
        sh.append(('braid', 'ell', [(cx - 1.7, cy - 1.4), (cx + 1.7, cy + 1.5)]))
    sh += [('tie', 'ell', [(9.6, 41.4), (12.6, 43.8)]),
           ('bod', 'poly', [(20, 30.5), (28.5, 30.5), (27.6, 37), (21, 37)]),
           ('lace', 'line', [(22.6, 31.4), (25.4, 33.6)], 0.6), ('lace', 'line', [(25.4, 31.4), (22.6, 33.6)], 0.6),
           ('lace', 'line', [(22.6, 34), (25.4, 36.2)], 0.6), ('lace', 'line', [(25.4, 34), (22.6, 36.2)], 0.6)]
    for cx in (16.5, 19.3, 22.1, 24.9, 27.7, 30.2):
        sh.append(('fur', 'ell', [(cx - 1.9, 26.8 + (0.6 if cx in (19.3, 24.9) else 0)), (cx + 1.9, 30.4)]))
    o = overlay.apply(o, sh, M)
    # 지팡이: 금 → 얼음, 갈색 → 남빛, 십자 머리 → 얼음 결정
    wc = np.full(weap.shape[:2], '', object)
    for y, x in zip(*np.where(weap[..., 3] > 0)):
        h, s, v = hsv(weap[y, x]); wc[y, x] = 'out' if v < 0.62 else 'ice'
    remap(weap, wc, 'ice', [(70, 150, 230), (130, 210, 250), (200, 240, 255)])
    remap(weap, wc, 'out', [(26, 42, 100), (48, 80, 150)])
    ys, xs = np.where(weap[..., 3] > 0)
    weap[:22] = 0                                                # 십자 머리 지움
    sx = int(round(xs[ys >= 26].mean()))                          # 자루 가운데
    grid(weap, sx - 4, 9, ['....o....',
                           '...oWo...',
                           '..oWIio..',
                           '.oWIIiio.',
                           'oWIIIiijo',
                           '.oWIiijo.',
                           '..oIijo..',
                           '..oIijo..',
                           '...oio...',
                           '...oio...',
                           '....o....',
                           '...oio...',
                           '...oio...'], ICE)
    return o, weap

def hands_astrea(): return [(32, 30), (32, 31), (32, 32)]

VAR = {
    'garon':    dict(make=garon, kind='sword', pivot=(32, 31), neck=28, split=24, angles=(-30, 135, 25), hand=hands_astrea()),
    'silphina': dict(make=silphina, kind='custom', attack=silphina_attack, pivot=(32, 31), neck=28, split=24, hand=hands_astrea()),
    'barkan':   dict(make=barkan, kind='shift', poses=[(-2, 0, 0, 0), (3, 0, 1, 70), (1, 0, 1, 0)], pivot=(32, 31), neck=28, split=24),
    'kael':     dict(make=kael, kind='custom', attack=kael_attack, pivot=(32, 31), neck=28, split=24, hand=hands_astrea()),
    'freya':    dict(make=freya, kind='shift', pivot=(34, 31), neck=29, split=24),
}

def frames(name):
    sp = VAR[name]
    body, weap = sp['make']()
    return build.frames_from(body, weap, sp)
