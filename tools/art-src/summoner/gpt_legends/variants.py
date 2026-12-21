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
    """용사냥꾼: 짧고 거친 머리(꼬리·뒷머리 없앰)·턱수염·검은 강철 흉갑·짙은 털 망토깃·가죽 바지·찢긴 붉은 망토, 땅에 꽂은 대검"""
    o, cl = base_astrea()
    for y, x in zip(*np.where(np.isin(cl, ('hair', 'tail', 'ribbon')))):
        if cl[y, x] == 'tail' or x <= 12 or (x <= 17 and y >= 22): o[y, x] = 0; cl[y, x] = ''
    remap(o, cl, ('hair', 'tail'), [(26, 10, 10), (52, 22, 16), (84, 36, 24), (118, 56, 34), (150, 80, 48)])
    remap(o, cl, 'ribbon', [(80, 16, 22), (160, 36, 38), (218, 70, 58)])
    remap(o, cl, 'eye', [(196, 124, 36), (244, 182, 70)])
    remap(o, cl, 'light', [(70, 74, 92), (108, 112, 132), (150, 154, 174), (196, 200, 214)])
    remap(o, cl, 'accent', [(52, 56, 74), (84, 90, 110), (118, 124, 146)])
    remap(o, cl, 'cape', [(72, 16, 24), (122, 26, 32), (172, 42, 40), (212, 72, 60)])
    remap(o, cl, 'navy', [(20, 18, 26), (34, 32, 44)])
    remap(o, cl, 'gold', [(104, 66, 30), (172, 122, 60), (222, 172, 92)])
    remap(o, cl, 'boot', [(52, 36, 30), (86, 60, 46), (122, 92, 68)])
    band = {'R': (196, 44, 44), 'r': (120, 22, 30), 'h': (236, 96, 80)}
    for x in range(17, 30):                                       # 붉은 머리띠
        if cl[17, x] in ('hair', 'ribbon'): o[17, x, :3] = band['h' if x < 21 else 'R']
        if cl[18, x] in ('hair', 'ribbon'): o[18, x, :3] = band['r']
    o[25, 21, :3] = (196, 96, 92); o[26, 22, :3] = (196, 96, 92); o[24, 20, :3] = (216, 132, 120)   # 볼 흉터
    HAIR = ((22, 8, 8), (58, 24, 16), (92, 40, 26), (132, 64, 38), 'tint', {'pat': overlay.strands(-60, 3.4, 0.56, 0.12)})
    M = {'hair': HAIR,
         'band': ((60, 8, 14), (130, 22, 30), (190, 40, 42), (236, 96, 80), 'tint', {'pat': overlay.smooth(0.6), 'repaint': True}),
         'beard': ((26, 10, 10), (48, 20, 14), (70, 32, 20), (96, 46, 30), 'tint'),
         'fur': ((30, 18, 12), (92, 66, 46), (134, 102, 72), (180, 148, 112), 'tint', {'pat': overlay.strands(80, 2.6, 0.55, 0.14), 'repaint': True}),
         'pants': ((16, 10, 8), (52, 36, 28), (78, 56, 42), (110, 82, 60), 'tint'),
         'red': ((0, 0, 0), (0, 0, 0), (200, 40, 40), (0, 0, 0), 'flat'),
         'knot': ((60, 8, 14), (130, 22, 30), (190, 40, 42), (236, 96, 80), 'tint', {'pat': overlay.folds(2.0)})}
    sh = [('hair', 'poly', [(17.5, 25.5), (13, 24.6), (10.4, 21), (9.4, 17), (10.6, 13.8), (13.6, 12.4), (17, 13.5), (18, 20)]),
          ('hair', 'poly', [(13, 16.5), (12.6, 11), (17.4, 15.5)]), ('hair', 'poly', [(16.6, 15), (18.6, 9.6), (21.4, 15)]),
          ('hair', 'poly', [(20.8, 15), (23.2, 10), (25.2, 15)]), ('hair', 'poly', [(24.6, 15.5), (28, 11.4), (28.6, 16)]),
          ('hair', 'poly', [(11.2, 21.5), (7.6, 19.4), (10.4, 18)]), ('hair', 'poly', [(11.4, 17.6), (7.8, 14.6), (11.8, 14.6)]),
          ('band', 'line', [(10, 17.6), (29.6, 16.8)], 1.5),
          ('knot', 'poly', [(10.6, 17), (6.6, 20.6), (7.6, 22.8), (11, 19)]),
          ('beard', 'poly', [(20.6, 26.4), (28.4, 26), (28, 28.8), (24.6, 30.2), (21.2, 29.2)]),
          ('fur', 'poly', [(13.4, 29.6), (14.4, 26.6), (17.6, 26.8), (20.6, 28.2), (19.4, 30.6), (15.4, 31.4)]),
          ('fur', 'poly', [(26, 27.6), (29.4, 26.2), (32.2, 27.2), (31.8, 29.6), (28.4, 30.6), (26.4, 30)]),
          ('pants', 'poly', [(17, 37.6), (29.8, 37.6), (30, 41), (17, 41)]),
          ('red', 'poly', [(23, 31.2), (24.4, 32.6), (23, 34), (21.6, 32.6)])]
    o = overlay.apply(o, sh, M)
    return o, greatsword()

def garon_special(w):
    """땅에 꽂은 대검을 뽑아 한 바퀴 돌려 보고 다시 꽂음"""
    return [planted(w)] + [rot(w, (32, 31), a) for a in (120, 60, 0, -40, 0, 60)] + [planted(w)]

def kael_special(_w):
    front, back = dagger(30, 21), dagger(14, 35, flip=True)
    return [over(rot(front, (32, 31), a), back) for a in (0, 90, 180, 270, 0, 90, 180, 0)]

def silphina_special(_w):
    return [bow(p) for p in (0, 1, 2, 3, 3, 2, 1, 0)]

def planted(w):
    """대검을 거꾸로 땅에 꽂고 손잡이를 쥔 자세 (발바닥 아래는 잘라 땅에 박힌 듯)"""
    r = rot(w, (32, 31), 180)
    r[45:] = 0
    return r

def silphina():
    """숲의 궁수: 짧은 단발(꼬리·긴 뒷머리 없앰)·내려 쓴 초록 두건 주름·등의 화살통·가죽 조끼·짧은 초록 튜닉과 가죽 바지, 긴 망토 대신 어깨 망토"""
    o, cl = base_astrea()
    for y, x in zip(*np.where(np.isin(cl, ('hair', 'tail')))):
        if cl[y, x] == 'tail' or (x <= 16 and y >= 25) or x <= 10: o[y, x] = 0; cl[y, x] = ''
    for y in range(36, F):                                         # 긴 망토 자락(외곽선까지) 없앰
        for x in range(0, 17):
            o[y, x] = 0; cl[y, x] = ''
    remap(o, cl, 'hair', [(12, 48, 58), (20, 84, 96), (32, 128, 128), (58, 170, 156), (110, 208, 184), (164, 232, 208)])
    remap(o, cl, 'ribbon', [(28, 70, 32), (72, 144, 52), (156, 214, 86)])
    remap(o, cl, 'eye', [(20, 110, 70), (70, 190, 110)])
    remap(o, cl, 'light', [(118, 148, 118), (180, 206, 170), (226, 238, 214), (248, 252, 240)])
    remap(o, cl, 'accent', [(34, 90, 60), (62, 142, 82), (112, 192, 112)])
    remap(o, cl, 'cape', [(18, 54, 40), (32, 90, 58), (52, 128, 76), (82, 162, 96)])
    remap(o, cl, 'navy', [(16, 34, 28), (28, 54, 40)])
    remap(o, cl, 'gold', [(92, 56, 30), (152, 102, 56), (204, 152, 82)])
    remap(o, cl, 'boot', [(70, 46, 30), (110, 76, 48), (152, 112, 72)])
    M = {'hair': ((10, 40, 48), (24, 92, 100), (40, 140, 136), (96, 200, 176), 'tint', {'pat': overlay.strands(-75, 4.0, 0.5, 0.07), 'repaint': True}),
         'quiver': ((26, 14, 8), (96, 60, 34), (138, 94, 54), (182, 134, 84), 'tint', {'pat': overlay.smooth(0.5, 0.03), 'under': True}),
         'rim': ((0, 0, 0), (0, 0, 0), (214, 170, 92), (0, 0, 0), 'flat', {'under': True}),
         'ear': ((60, 30, 24), (226, 168, 136), (250, 212, 184), (255, 232, 214), 'tint', {'pat': overlay.smooth(0.6, 0.02), 'repaint': True}),
         'fletch': ((0, 0, 0), (0, 0, 0), (236, 232, 214), (0, 0, 0), 'flat', {'under': True}),
         'fletch2': ((0, 0, 0), (0, 0, 0), (120, 196, 110), (0, 0, 0), 'flat', {'under': True}),
         'hood': ((10, 30, 20), (38, 92, 54), (58, 130, 74), (98, 172, 100), 'tint', {'pat': overlay.folds(2.4, 0.56, 0.18), 'repaint': True}),
         'vest': ((40, 24, 12), (96, 62, 34), (138, 94, 54), (182, 134, 84), 'tint'),
         'tunic': ((10, 30, 20), (34, 84, 50), (54, 120, 70), (90, 164, 98), 'tint'),
         'pants': ((26, 14, 8), (80, 52, 32), (116, 80, 50), (154, 114, 74), 'tint'),
         'strap': ((0, 0, 0), (0, 0, 0), (84, 52, 30), (0, 0, 0), 'flat'),
         'lace': ((0, 0, 0), (0, 0, 0), (236, 226, 190), (0, 0, 0), 'flat'),
         'circ': ((0, 0, 0), (0, 0, 0), (238, 200, 92), (0, 0, 0), 'flat'),
         'gem': ((0, 0, 0), (0, 0, 0), (90, 236, 150), (0, 0, 0), 'flat')}
    sh = [('hair', 'poly', [(18, 27), (13.4, 26.4), (11, 22.4), (10.6, 17.4), (12, 13.8), (15, 12.4), (17.6, 14), (18.6, 21)]),
          ('quiver', 'poly', [(9.2, 22.4), (11.6, 21.6), (16.6, 33.6), (14.2, 34.6)]),
          ('rim', 'line', [(9, 22.6), (11.8, 21.6)], 0.7),
          ('fletch', 'line', [(9.6, 21.4), (8.6, 18.4)], 0.8), ('fletch2', 'line', [(10.6, 21), (10.6, 17.6)], 0.8), ('fletch', 'line', [(11.6, 20.8), (12.4, 18)], 0.8),
          ('ear', 'poly', [(19.6, 23.6), (16.4, 19.6), (20.4, 21.6)]),
          ('hood', 'poly', [(11.6, 26.2), (19.6, 27), (19.6, 30.6), (15, 32.4), (11.2, 30.6)]),
          ('vest', 'poly', [(18.5, 29), (28, 29), (29, 35.4), (17.8, 35.4)]),
          ('tunic', 'poly', [(17, 35.4), (29.6, 35.4), (30.4, 38.6), (16.4, 38.6)]),
          ('pants', 'poly', [(17, 38.6), (29.8, 38.6), (29.8, 42), (17, 42)]),
          ('lace', 'line', [(23.2, 30), (23.2, 30.1)], 0.6), ('lace', 'line', [(23.2, 32.2), (23.2, 32.3)], 0.6), ('lace', 'line', [(23.2, 34.2), (23.2, 34.3)], 0.6),
          ('strap', 'line', [(19, 28.6), (28.6, 37.6)], 0.9),
          ('circ', 'line', [(19.5, 18.6), (28.5, 18.4)], 0.7), ('gem', 'line', [(24.5, 18.5), (24.6, 18.6)], 0.7)]
    o = overlay.apply(o, sh, M)
    feather = {'o': (24, 56, 26), 'G': (110, 186, 70), 'g': (64, 132, 46), 'Y': (214, 236, 124)}
    grid(o, 13, 6, ['....o', '...oYo', '..oYGo', '..oGGo', '.oGGgo', '.oGgo.', 'oGgo..', 'ogo...'], feather)   # 깃털
    return o, bow()

def silphina_attack(_w):
    return [shift(bow(1), 0, -1), bow(4, arrow=True), bow(0)]

def barkan():
    """방패 기사: 투구 위 앞에서 뒤로 흐르는 붉은 볏 장식(꼬리 모양 없앰)·땅까지 끌리는 넓은 진홍 망토·겹 판금 허리 판과 정강이받이"""
    o, cl = base_astrea()
    for y, x in zip(*np.where(np.isin(cl, ('hair', 'tail', 'ribbon')))):
        o[y, x] = 0; cl[y, x] = ''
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
    # 씌울 그림: 볏 장식·넓은 망토(몸 뒤), 허리 판·정강이받이(밑그림 명암 그대로), 뒤 어깨받이·금 줄
    PL = ((12, 16, 40), (52, 76, 150), (86, 116, 196), (156, 184, 238), 'tint')
    M = {'crest': ((50, 8, 14), (130, 24, 32), (190, 44, 44), (240, 110, 90), 'tint', {'pat': overlay.strands(-20, 2.0, 0.52, 0.26)}),
         'cape': ((40, 6, 12), (104, 20, 30), (150, 34, 38), (196, 62, 54), 'tint', {'pat': overlay.folds(2.8, 0.5, 0.24), 'under': True}),
         'paul': PL, 'tasset': PL, 'greave': ((12, 16, 40), (60, 84, 150), (100, 128, 200), (170, 196, 240), 'tint'),
         'trim': ((0, 0, 0), (0, 0, 0), (240, 198, 90), (0, 0, 0), 'flat'),
         'seam': ((0, 0, 0), (0, 0, 0), (20, 30, 70), (0, 0, 0), 'flat')}
    sh = [('crest', 'poly', [(27.6, 12.6), (27, 9), (23.4, 7.2), (18.4, 8), (13.4, 11), (9.6, 15.6), (8.2, 21.2), (10.8, 20), (13, 15.8), (17, 12.8), (21.4, 12.2)]),
          ('cape', 'poly', [(18, 28.6), (12.4, 29.6), (8.6, 37), (7, 44.4), (18.4, 44.4), (18.4, 34)]),
          ('tasset', 'poly', [(16.6, 36.6), (30, 36.6), (30.6, 40.6), (16.4, 40.6)]),
          ('greave', 'poly', [(17.2, 40.8), (29.6, 40.8), (29.6, 43.4), (17.2, 43.4)]),
          ('seam', 'line', [(16.8, 38.6), (30.2, 38.6)], 0.5), ('seam', 'line', [(21.3, 36.8), (21.3, 40.4)], 0.5), ('seam', 'line', [(25.3, 36.8), (25.3, 40.4)], 0.5),
          ('paul', 'ell', [(12.2, 27), (19, 32.4)]), ('trim', 'line', [(12.8, 29.6), (18.2, 27.8)], 0.6),
          ('trim', 'line', [(23.3, 29.6), (23.3, 36.2)], 0.7)]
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
         'fur': ((120, 140, 190), (186, 200, 228), (226, 234, 248), (252, 254, 255), 'tint'),
         'furgap': ((0, 0, 0), (0, 0, 0), (70, 96, 150), (0, 0, 0), 'flat'),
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
    for i, cx in enumerate((17.6, 20.4, 23.2, 26, 28.8)):          # 털 망토깃: 작은 털 뭉치를 물결처럼 (밑그림 명암으로 tint)
        sh.append(('fur', 'ell', [(cx - 1.5, 27.4 + (0.5 if i % 2 else 0)), (cx + 1.5, 30 + (0.5 if i % 2 else 0))]))
    for cx in (19, 21.8, 24.6, 27.4):
        sh.append(('furgap', 'line', [(cx, 29.6), (cx + 0.1, 29.7)], 0.6))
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
    'garon':    dict(make=garon, kind='sword', pivot=(32, 31), neck=28, split=24, angles=(-30, 135, 25), hand=hands_astrea(), rest_weapon=planted, special=garon_special),
    'silphina': dict(make=silphina, kind='custom', attack=silphina_attack, special=silphina_special, pivot=(32, 31), neck=28, split=24, hand=hands_astrea()),
    'barkan':   dict(make=barkan, kind='shift', sparkle=False, poses=[(-2, 0, 0, 0), (3, 0, 1, 70), (1, 0, 1, 0)], pivot=(32, 31), neck=28, split=24),
    'kael':     dict(make=kael, kind='custom', attack=kael_attack, special=kael_special, pivot=(32, 31), neck=28, split=24, hand=hands_astrea()),
    'freya':    dict(make=freya, kind='shift', pivot=(34, 31), neck=29, split=24),
}

def frames(name):
    sp = VAR[name]
    body, weap = sp['make']()
    return build.frames_from(body, weap, sp)
