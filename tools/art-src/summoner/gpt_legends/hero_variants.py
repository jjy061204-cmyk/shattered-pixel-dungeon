# 5성 전설 다섯 (12-22 밤 2판): 원작 녹픽던 영웅 도트(갑옷 6단계 줄)를 바탕으로 여러 가지를 덧붙임
#  - 영웅 한 장(12x15)을 부위별 빛깔 사다리로 다시 칠함(밝기 차례 그대로) → Scale2x로 두 배(대각선이 매끈) → 바깥 외곽선을 한 칸으로 얇게
#    → 48칸 판에 (12,15)로 (발바닥 44줄, GPT 셋과 같은 키). 동작은 원작 영웅의 장 그대로(대기·걷기 6장·공격 3장), 쓰러짐은 흐려지며 가라앉음
#  - 덧붙임은 1칸(정밀) 손도트: 망토·목도리·땋은 머리·화살통(몸 뒤), 머리띠·두건·투구·왕관·흉터·어깨 갑옷·빛나는 눈(앞), 무기(손에 맞춰 장마다 옮기고 돌림)
#   가론 = 전사: 짙은 적갈색 머리·수염, 붉은 머리띠, 눈가 흉터, 검은 강철 판금·붉은 금 건틀릿, 용뼈 어깨 갑옷, 찢긴 붉은 망토, 톱니 날 용아 대검
#   카엘 = 도적: 뾰족 두건, 보라 복면, 빛나는 보랏빛 눈, 길게 나부끼는 보라 목도리, 짙은 남보라 옷, 역수로 쥔 물결 날 단검
#   실피나 = 사냥꾼: 은빛 민트 머리와 금 이마띠·초록 보석, 깃털 장식, 숲빛 옷·가죽, 등의 화살통, 휘어진 복합궁(공격 때 시위를 당겨 쏨)
#   프레야 = 성직자: 은백 머리와 등 뒤로 늘어진 땋은 머리, 얼음 결정 왕관, 얼음빛 로브·은 갑옷, 하늘빛 보석, 눈꽃 결정 지팡이
#   바르칸 = 결투가: 십자 면갑의 평평한 큰 투구와 금테·붉은 깃털, 푸른 판금, 진홍 망토, 해 문장의 큰 사각 방패(공격은 방패 밀치기)
import os
import numpy as np
from PIL import Image
import build
from build import over, shift, rot, F
import variants
from variants import grid, lum

SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
ROW = 6
OX, OY = 12, 15
SKIN = {'855938', 'be7f59', 'b89778', 'dcb497', 'ffba8f', 'ffdabf', '2c1b13', '351c15', '4e2e23', '5f3a34', '6c4540', '734e4d'}

def hx(p): return '%02x%02x%02x' % tuple(int(v) for v in p[:3])

def hero_frames(hero):
    sh = np.asarray(Image.open(os.path.join(SP, hero + '.png')).convert('RGBA'))
    return [sh[ROW * 15:ROW * 15 + 15, f * 12:f * 12 + 12].copy() for f in range(16)]

def recolor(fr, groups):
    """groups: [(조건(x,y,hex), 사다리)] — 조건에 드는 칸을 밝기 차례대로 사다리에 옮김"""
    out = fr.copy()
    for cond, ramp in groups:
        pts = [(y, x) for y in range(fr.shape[0]) for x in range(fr.shape[1]) if fr[y, x, 3] and cond(x, y, hx(fr[y, x]))]
        if not pts: continue
        ls = sorted(set(lum(fr[y, x]) for y, x in pts)); lo, hi = ls[0], ls[-1]
        R = np.array(ramp); n = len(R)
        for y, x in pts:
            t = 0 if hi == lo else (lum(fr[y, x]) - lo) / (hi - lo)
            out[y, x, :3] = R[int(round(t * (n - 1)))]
    return out

def scale2x(a):
    H, W = a.shape[:2]; o = np.zeros((H * 2, W * 2, 4), np.uint8)
    def P(y, x):
        return a[min(max(y, 0), H - 1), min(max(x, 0), W - 1)]
    eq = lambda p, q: np.array_equal(p, q)
    for y in range(H):
        for x in range(W):
            p = a[y, x]; A_, B_, C_, D_ = P(y - 1, x), P(y, x + 1), P(y, x - 1), P(y + 1, x)
            e = [p, p, p, p]
            if not eq(A_, D_) and not eq(C_, B_):
                if eq(C_, A_): e[0] = C_
                if eq(A_, B_): e[1] = B_
                if eq(D_, C_): e[2] = C_
                if eq(B_, D_): e[3] = B_
            o[2 * y, 2 * x], o[2 * y, 2 * x + 1], o[2 * y + 1, 2 * x], o[2 * y + 1, 2 * x + 1] = e
    return o

def thin(a, th=48):
    """두 배로 키워 두 칸이 된 바깥 외곽선을 한 칸으로"""
    H, W = a.shape[:2]; o = a.copy()
    for y in range(H):
        for x in range(W):
            if not a[y, x, 3] or lum(a[y, x]) > th: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                out = not (0 <= xx < W and 0 <= yy < H) or a[yy, xx, 3] == 0
                ix, iy = x - dx, y - dy
                if out and 0 <= ix < W and 0 <= iy < H and a[iy, ix, 3] and lum(a[iy, ix]) <= th:
                    o[y, x] = 0; break
    return o

def place(a2):
    o = np.zeros((F, F, 4), np.uint8); h, w = a2.shape[:2]
    o[OY:OY + h, OX:OX + w] = a2
    return o

def hd(x, y): return OX + 2 * x, OY + 2 * y

def under(o, layer):
    """몸 뒤에 깔기: 빈 칸에만"""
    m = (layer[..., 3] > 0) & (o[..., 3] == 0); o[m] = layer[m]; return o

def find_hand(fr, handset):
    best = None
    for y in range(7, 12):
        for x in range(12):
            if fr[y, x, 3] and hx(fr[y, x]) in handset and (best is None or x > best[0]): best = (x, y)
    if best is None:
        for y in (9, 10):
            for x in range(12):
                if fr[y, x, 3] and (best is None or x > best[0]): best = (x, y)
    x, y = hd(*best)
    return x + 1, y + 1

def head_box(fr, hairset, ymax=7):
    pts = [(x, y) for y in range(ymax + 1) for x in range(12) if fr[y, x, 3] and (hx(fr[y, x]) in hairset or hx(fr[y, x]) in SKIN)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = hd(min(xs), min(ys)); x1, y1 = hd(max(xs), max(ys))
    return x0, y0, x1 + 1, y1 + 1

def outline_layer(l, col=(20, 16, 28)):
    m = l[..., 3] > 0; o = l.copy()
    for y in range(F):
        for x in range(F):
            if m[y, x]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < F and 0 <= yy < F and m[yy, xx]: o[y, x] = (*col, 255); break
    return o

def cape(body, ramp, sway, top, bot, edge=(20, 10, 16), torn=False):
    """몸 왼쪽(등) 가장자리를 따라 아래로 넓어지는 망토. sway: 아래쪽이 뒤로 휘는 칸 수"""
    l = np.zeros_like(body)
    for y in range(top, bot + 1):
        xs = np.where(body[y, :, 3] > 0)[0]
        if not len(xs): continue
        x0 = xs.min(); t = (y - top) / max(1, bot - top)
        w = 1 + int(round(t * 5)); s = int(round(t * t * sway))
        if torn and y == bot and (y % 2): continue
        for x in range(x0 - w - s, x0 + 2):
            if 0 <= x < F:
                d = (x0 + 1 - x)
                c = ramp[2] if d <= 2 else ramp[1] if (x + y // 3) % 4 else ramp[0]
                if d == 1: c = ramp[3]
                l[y, x, :3] = c; l[y, x, 3] = 255
    if torn:
        for x in range(F):
            if l[bot, x, 3] and x % 3 == 0: l[bot, x] = 0
    return outline_layer(l, edge)

# ---------------- 무기 (손잡이 (24,24) 기준, 날은 위로) ----------------
G0 = (24, 24)
BONE = {'o': (34, 22, 20), 'W': (250, 250, 244), 'L': (210, 214, 226), 'M': (150, 158, 178), 'D': (96, 102, 128),
        'B': (236, 226, 196), 'b': (184, 168, 132), 'g': (110, 64, 40), 'G': (70, 40, 26), 'R': (230, 70, 50), 'r': (150, 30, 30)}

def fang_sword():
    w = variants.blank()
    rows = ['...o',
            '..oWo',
            '..oWLo',
            '.oWLLMo',
            '.oWLLMDo',
            '.oWLLMDoo',
            '.oWLLMDo',
            '.oWLLMDoo',
            '.oWLLMDo',
            '.oWLLMDoo',
            '.oWLLMDo',
            '.oWLLMDoo',
            '.oWLLMDo',
            '.oWLRMDoo',
            '.oWLrMDo',
            '.oWLLMDo']
    grid(w, 20, 3, rows, BONE)                        # 톱니 날 (y 3~18), 가운데 붉은 용의 눈
    grid(w, 17, 19, ['.oo.......oo.', 'oBBooooooobBo', '.obBBBBBBbbo.', '..ooooooooo..'], BONE)   # 용뼈 가드 (양끝 뿔)
    grid(w, 22, 23, ['ogGo', 'ogGo', 'ogGo', 'ogGo', 'oBbo', '.oo.'], BONE)
    return w

KRIS = {'o': (16, 12, 26), 'W': (246, 244, 255), 'L': (190, 184, 220), 'M': (130, 120, 170), 'G': (176, 150, 230), 'g': (100, 70, 160), 'b': (60, 40, 70)}

def kris():
    w = variants.blank()
    grid(w, 22, 14, ['..o', '.oWo', '.oLo', 'oWo', 'oWLo', '.oLo', 'oWo', 'oWLo', '.oMo', 'oGGGo', '.obo', '.obo', '.oGo', '..o'], KRIS)
    return w

ICEC = {'o': (26, 46, 110), 'W': (248, 254, 255), 'I': (176, 232, 255), 'i': (112, 192, 246), 'j': (64, 134, 222), 's': (210, 220, 240), 'S': (150, 166, 200)}

def ice_staff():
    w = variants.blank()
    grid(w, 19, 0, ['.....o',
                    '..o.oWo.o',
                    '.oWooIooWo',
                    '..oIWIiIo',
                    '.ooWIIiijoo',
                    'oWIIIIiijjo',
                    '.ooIIiijjoo',
                    '..oIiijjo',
                    '.oWooijoojo',
                    '..o.oio.o',
                    '.....o'], ICEC)
    for y in range(11, 41):
        for x, c in ((23, 'o'), (24, 'S' if y % 6 else 'I'), (25, 's'), (26, 'o')):
            w[y, x, :3] = ICEC[c]; w[y, x, 3] = 255
    return w

SUN = {'o': (14, 16, 36), 's': (226, 232, 246), 't': (150, 160, 190), 'F': (52, 80, 168), 'f': (36, 58, 130), 'd': (24, 40, 96),
       'G': (246, 204, 92), 'g': (186, 132, 48), 'W': (255, 248, 210)}

def tower_shield():
    w = variants.blank()
    rows = ['oooooooooooooo',
            'ossssssssssst o'.replace(' ', ''),
            'osFFFFFFFFFFto',
            'osFFFFgGgFFfto',
            'osFFFgGWGgFfto',
            'osFFgGWWWGgfdo',
            'osFFFgGWGgffdo',
            'osFFFFgGgfffdo',
            'osFFFFFffffffdo'.replace('ffff', 'fff'),
            'osGGGGGGGGGGgo',
            'osFFFFfffffddo',
            'osFFFFfffffddo',
            'osFFFfffffdddo',
            'osFFFfffffdddo',
            'osFFffffffdddo',
            'osFFfffffddddo',
            'osttttttttttto',
            'oooooooooooooo']
    rows = [r[:14].ljust(14, 'o') if len(r) != 14 else r for r in rows]
    grid(w, 18, 15, rows, SUN)                        # 손(24,24)이 방패 가운데쯤
    return w

def recurve(pull=0, arrow=False):
    w = variants.blank(); WD = variants.WOOD
    cx, cy = 24, 24
    pts = []
    for y in range(12, 37):
        t = (y - cy) / 12.0
        x = cx + 2 - int(round(4 * t * t))
        if abs(y - cy) >= 11: x += 1                   # 끝이 앞으로 휘는 복합궁
        pts.append((x, y))
    for (x, y) in pts:
        for dx, ch in ((-1, 'o'), (0, 'w' if y < cy else 'm'), (1, 'd'), (2, 'o')):
            if w[y, x + dx, 3] == 0 or ch != 'o': w[y, x + dx, :3] = WD[ch]; w[y, x + dx, 3] = 255
    for y in (cy - 1, cy, cy + 1):                     # 손잡이 감은 가죽
        x = pts[y - 12][0]; w[y, x, :3] = (70, 40, 24); w[y, x + 1, :3] = (110, 70, 40)
    top, bot = pts[0], pts[-1]
    mx = min(top[0], bot[0]) - pull
    for (x0, y0), (x1, y1) in ((top, (mx, cy)), ((mx, cy), bot)):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
            if w[y, x, 3] == 0: w[y, x, :3] = WD['s']; w[y, x, 3] = 255
    if arrow:
        for x in range(mx, cx + 12):
            w[cy, x, :3] = WD['A'] if x > cx + 8 else WD['m']; w[cy, x, 3] = 255
        for dy in (-1, 1):
            w[cy + dy, cx + 11, :3] = WD['a']; w[cy + dy, cx + 11, 3] = 255
            w[cy + dy, mx + 1, :3] = WD['G']; w[cy + dy, mx + 1, 3] = 255
    return w

def at_hand(layer, hand, ang=0):
    l = rot(layer, G0, ang) if ang else layer
    return shift(l, hand[0] - G0[0], hand[1] - G0[1])

# ---------------- 다섯 ----------------
H_WAR = {'be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'}
GAUNT = {'ff5c0b', 'ffa640', 'ffce80', 'ff9934', 'ffe79d', 'ffd161'}
STEEL_L = {'e8ffff', 'd3ffff', '89abb9', '546781', '4a7386'}
STEEL_D = {'424866', '2a2840', '1c2a41', '111429', '070610'}

def setc(s): return lambda x, y, h: h in s

def garon(f, fr):
    fr = recolor(fr, [(setc(H_WAR), [(34, 12, 12), (60, 20, 18), (88, 30, 24), (116, 44, 30), (142, 60, 38), (170, 82, 50)]),
                      (setc(GAUNT), [(110, 24, 24), (170, 40, 34), (214, 74, 50), (236, 120, 70), (246, 180, 110), (252, 220, 160)]),
                      (setc(STEEL_L), [(56, 58, 72), (84, 86, 104), (118, 120, 140), (156, 158, 176), (198, 200, 214)]),
                      (setc(STEEL_D), [(10, 8, 14), (22, 18, 28), (36, 32, 44), (50, 44, 60), (64, 58, 76)])])
    return fr

def garon_add(f, raw, o):
    hb = head_box(raw, H_WAR)
    body = o.copy()
    o = under(o, cape(body, [(70, 12, 22), (120, 24, 32), (170, 40, 40), (208, 70, 58)], 4 if f in (2, 3, 6, 7) else 2, hb[3] - 2, 43, torn=True))
    band = (hb[1] + 4, hb[1] + 5)                                     # 붉은 머리띠
    for y in band:
        for x in range(hb[0], hb[2] + 1):
            if o[y, x, 3] and lum(o[y, x]) < 150 and o[y, x, 0] > o[y, x, 2]: o[y, x, :3] = (196, 40, 40) if y == band[0] else (130, 22, 30)
    for i, (dx, dy) in enumerate(((0, 0), (-1, 1), (-2, 1), (-3, 2), (-1, 2), (-2, 3), (-4, 3), (-3, 4))):   # 뒤로 늘어진 띠 끝
        xs = np.where(o[band[0], :, 3] > 0)[0]
        x, y = xs.min() + dx, band[0] + dy
        if 0 <= x < F and o[y, x, 3] == 0: o[y, x, :3] = (176, 34, 36) if i % 2 == 0 else (120, 20, 28); o[y, x, 3] = 255
    ex, ey = hd(5, 4)                                                 # 눈가 흉터
    for x, y in ((ex - 1, ey - 2), (ex, ey - 1), (ex + 2, ey + 2), (ex + 3, ey + 3)):
        if o[y, x, 3]: o[y, x, :3] = (176, 70, 70)
    sx, sy = hd(9, 8)                                                 # 용뼈 어깨 갑옷
    grid(o, sx - 3, sy - 3, ['...o', '..oBo..', '.oBBBoo', 'oBBbBBbo', 'obbbbbbo', '.oooooo'], BONE)
    return o

H_ROG = {'ab5e10', '85490c', 'd19b3f', 'b88837', '623709'}
MASK = {'b30068', '7e002a', '730b48', '99085c', '340014'}
CLOAK = {'1c1c1c', '686868', '7c7c7c', '555555', '2a2a2a', 'd6d6d6', '3c3c3c'}

def kael(f, fr):
    return recolor(fr, [(setc(H_ROG), [(18, 14, 30), (32, 24, 52), (50, 38, 78), (72, 56, 106), (98, 80, 138)]),
                        (setc(MASK), [(18, 12, 34), (34, 22, 60), (54, 36, 90), (78, 54, 122), (108, 78, 158)]),
                        (setc(CLOAK), [(12, 10, 20), (24, 20, 38), (40, 34, 60), (58, 50, 84), (80, 72, 110), (176, 166, 206)])])

def kael_add(f, raw, o):
    hb = head_box(raw, H_ROG, ymax=4)
    sway = (0, 1, 2, 3, 2, 1, 2, 3, 0, 0, 0, 0, 0, 3, 4, 2)[f]
    sc = np.zeros_like(o)                                              # 나부끼는 목도리 (목에서 뒤로)
    ny = hb[3] + 2
    for i in range(16):
        x = hb[0] + 2 - i; y = ny + i // 3 + int(round(np.sin((i + sway) * 0.7) * 1.2))
        for dy in (0, 1, 2):
            if 0 <= x < F and 0 <= y + dy < F:
                c = (172, 120, 228) if dy == 0 else (126, 76, 196) if dy == 1 else (80, 40, 150)
                if i > 12 and dy == 2: continue
                sc[y + dy, x, :3] = c; sc[y + dy, x, 3] = 255
    o = under(o, outline_layer(sc, (20, 10, 40)))
    hood = np.zeros_like(o)                                            # 뾰족 두건 (머리 둘레 한 칸 + 뒤로 뾰족)
    for y in range(hb[1] - 2, hb[3] - 4):
        for x in range(hb[0] - 2, hb[2] + 2):
            if o[y, x, 3] == 0:
                near = any(0 <= y + dy < F and 0 <= x + dx < F and o[y + dy, x + dx, 3] for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if near: hood[y, x, :3] = (50, 38, 78); hood[y, x, 3] = 255
    o = under(o, outline_layer(hood, (12, 8, 22)))
    for y in range(F):                                                 # 빛나는 눈 (원래 검은 눈)
        for x in range(F):
            if o[y, x, 3] and hb[1] <= y <= hb[3] and tuple(o[y, x, :3]) == (0, 0, 0):
                o[y, x, :3] = (250, 220, 255) if (o[y - 1, x, 3] and tuple(o[y - 1, x, :3]) != (0, 0, 0)) and (x % 2 == 0) else (214, 110, 255)
    return o

TEAL = {'014966', '1288a1', '106f93', '011e3d', '013055', '0e577d', '1388a1'}
HYEL = {'e2da5f', 'f4ff80', 'c8ba23'}
HGRN = {'82ca9c', '6bb38f', '2d7e50', '584478'}

def silphina(f, fr):
    return recolor(fr, [(lambda x, y, h: h in TEAL and y <= 7, [(36, 84, 74), (66, 132, 112), (112, 182, 152), (164, 222, 190), (214, 246, 226)]),
                        (setc(HYEL), [(196, 236, 206), (236, 252, 238)]),
                        (lambda x, y, h: h in TEAL and y > 7, [(16, 34, 24), (28, 58, 36), (44, 90, 52), (70, 124, 70), (104, 158, 90)]),
                        (setc(HGRN), [(110, 74, 40), (156, 110, 60), (204, 158, 92)])])

def silphina_add(f, raw, o):
    hb = head_box(raw, TEAL, ymax=3)
    q = np.zeros_like(o)                                               # 등의 화살통 (왼쪽 어깨 너머로 비스듬히)
    bx, by = hb[0] + 1, hb[3] + 2
    for i in range(11):
        for d in range(3):
            x, y = bx - 2 + d - i // 3, by + i
            if 0 <= x < F and y < F: q[y, x, :3] = ((92, 58, 32), (140, 96, 54), (176, 128, 76))[d]; q[y, x, 3] = 255
    for i, c in enumerate(((230, 230, 216), (120, 196, 120), (230, 230, 216))):   # 깃 세 개
        x, y = bx - 1 + i, by - 2 - (i % 2)
        q[y, x, :3] = c; q[y, x, 3] = 255; q[y + 1, x, :3] = (200, 200, 180); q[y + 1, x, 3] = 255
    o = under(o, outline_layer(q, (30, 20, 14)))
    gy = hb[1] + 5                                                     # 금 이마띠와 초록 보석
    for x in range(hb[0] + 2, hb[2]):
        if o[gy, x, 3]: o[gy, x, :3] = (238, 200, 92) if x % 2 else (196, 150, 60)
    gx = (hb[0] + hb[2]) // 2 + 2
    o[gy, gx, :3] = (90, 230, 150); o[gy - 1, gx, :3] = (180, 255, 210)
    grid(o, hb[0] - 3, hb[1] - 4, ['...oo', '..oYo', '.oGGo', '.oGgo', 'oGgo.', 'ogo..'], {'o': (24, 56, 26), 'G': (110, 186, 70), 'g': (64, 132, 46), 'Y': (214, 236, 124)})
    return o

H_CLE = {'753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f', '4d2a13', '735538'}
ROBE = {'fbf2e7', 'c9c1b9', 'a59f98', '9e9286', '6b635b', 'f7e6d1'}
CSTEEL = {'8fa7b4', 'adc2cd', 'cde3e8', '546781', '89abb9', '4a7386', 'e8ffff'}

def freya(f, fr):
    return recolor(fr, [(setc(H_CLE), [(96, 116, 176), (146, 170, 218), (194, 214, 242), (228, 240, 252), (250, 252, 255)]),
                        (setc(ROBE), [(40, 80, 170), (70, 124, 214), (110, 170, 240), (160, 210, 250), (210, 236, 255), (236, 248, 255)]),
                        (setc(CSTEEL), [(120, 150, 190), (170, 200, 230), (214, 236, 250), (240, 250, 255)]),
                        (setc(STEEL_D), [(10, 14, 40), (20, 28, 64), (34, 46, 96), (50, 66, 130)]),
                        (setc({'ff4100'}), [(120, 230, 255)]), (setc({'ffc61c'}), [(230, 250, 255)])])

def freya_add(f, raw, o):
    hb = head_box(raw, H_CLE, ymax=6)
    br = np.zeros_like(o)                                              # 등 뒤로 늘어진 땋은 머리
    x0, y0 = hb[0] + 1, hb[3] - 4
    sway = (0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0)[f]
    for i in range(16):
        x = x0 - 1 - (i // 6) - (sway if i > 9 else 0); y = y0 + i
        for d in (0, 1):
            br[y, x + d, :3] = (230, 240, 252) if (i + d) % 3 else (150, 172, 218); br[y, x + d, 3] = 255
    for d, c in ((0, (120, 230, 255)), (1, (60, 160, 230))):
        br[y0 + 16, x0 - 3 + d - sway, :3] = c; br[y0 + 16, x0 - 3 + d - sway, 3] = 255
    o = under(o, outline_layer(br, (24, 34, 80)))
    cx = (hb[0] + hb[2]) // 2
    grid(o, cx - 7, hb[1] - 5, ['...o...o...o', '..oWo.oWo.oIo', '..oIooIiooIio', '.oIIiIIiiIiijo', '.oooooooooooo'], variants.ICE)
    return o

H_DUE = {'271a23', '1f131a', '190e14', '0f070b'}
COAT = {'705437', '856442', '5c442d', '3e220f', '2a160a', '573015', '8c6845', '3d0c66'}
DCAPE = {'450d73', '6d2e8d', '592574', '8137a6', '360a59', '753297'}

def barkan(f, fr):
    return recolor(fr, [(setc(COAT), [(20, 28, 70), (34, 48, 110), (52, 74, 160), (78, 108, 200), (120, 150, 226), (170, 196, 244)]),
                        (setc(DCAPE), [(70, 12, 22), (120, 24, 32), (170, 40, 40), (212, 72, 60), (236, 110, 90)]),
                        (setc({'546781', 'e8ffff', '89abb9'}), [(150, 160, 184), (204, 212, 228), (244, 248, 255)]),
                        (setc({'424866', '2a2840', '1c2a41'}), [(12, 14, 30), (24, 28, 52), (40, 46, 76)])])

HELM = {'o': (14, 16, 32), 'W': (250, 252, 255), 'L': (206, 214, 232), 'M': (150, 160, 190), 'D': (96, 106, 140),
        'K': (8, 8, 18), 'E': (150, 230, 255), 'G': (246, 204, 92), 'g': (180, 128, 46), 'R': (214, 52, 52), 'r': (140, 26, 34), 'h': (240, 110, 90)}

def barkan_add(f, raw, o):
    hb = head_box(raw, H_DUE, ymax=5)
    body = o.copy()
    o = under(o, cape(body, [(64, 10, 20), (112, 22, 30), (162, 38, 40), (204, 66, 56)], 3 if f in (2, 3, 6, 7) else 1, hb[3], 43))
    x0, y0, x1, y1 = hb
    for y in range(y0 - 1, y1 + 1):                                    # 머리를 지우고 평평한 큰 투구
        for x in range(x0 - 1, x1 + 2):
            if 0 <= y < F: o[y, x] = 0
    w = x1 - x0 + 3; hgt = y1 - y0 + 3
    rows = []
    for j in range(hgt):
        r = ''
        for i in range(w):
            if (j == 0 and (i <= 1 or i >= w - 2)) or (j == 1 and i in (0, w - 1)): r += '-'; continue
            edge = i in (0, w - 1) or j in (0, hgt - 1) or (j == 1 and i in (1, w - 2)) or (j == 0)
            if edge: r += 'o'; continue
            if j == 1: r += 'G' if i < w - 2 else 'g'
            elif j == int(hgt * 0.45): r += 'K' if i > 2 else 'L'
            elif i == int(w * 0.62) and j > hgt * 0.45: r += 'K'
            elif j == hgt - 2: r += 'g' if i % 2 else 'G'
            else: r += 'W' if (i <= 2 and j <= 3) else 'L' if i < w * 0.45 else 'M' if i < w - 2 else 'D'
        rows.append(r)
    ey = int(hgt * 0.45)
    rows[ey] = rows[ey][:w - 5] + 'E' + rows[ey][w - 4:] if w > 6 else rows[ey]
    grid(o, x0 - 1, y0 - 1, rows, HELM)
    for i, c in enumerate('hRRRrr'):                                   # 붉은 깃털 장식 (위에서 뒤로)
        x, y = x0 + w // 2 - i, y0 - 3 + i // 2
        for d in (0, 1):
            if 0 <= y - d: o[y - d, x, :3] = HELM[c]; o[y - d, x, 3] = 255
    return o

def hand_sets():
    return {'warrior': GAUNT, 'rogue': SKIN, 'huntress': SKIN, 'cleric': CSTEEL, 'duelist': SKIN | DCAPE}

CH = {
    'garon':    dict(hero='warrior', rec=garon, add=garon_add, weapon=fang_sword, rest=62, atk=(-50, 115, 40), motion='swing'),
    'kael':     dict(hero='rogue', rec=kael, add=kael_add, weapon=kris, rest=160, atk=(210, 70, 120), motion='swing'),
    'silphina': dict(hero='huntress', rec=silphina, add=silphina_add, weapon=recurve, motion='bow'),
    'freya':    dict(hero='cleric', rec=freya, add=freya_add, weapon=ice_staff, motion='thrust', poses=((0, -3, 0), (2, -1, 90), (1, 0, 40))),
    'barkan':   dict(hero='duelist', rec=barkan, add=barkan_add, weapon=tower_shield, motion='thrust', poses=((-2, 0, 0), (3, 0, 70), (1, 0, 0))),
}

def frames(name):
    c = CH[name]
    raws = hero_frames(c['hero'])
    hs = hand_sets()[c['hero']]
    wpn = c['weapon']()
    out = [None] * 16
    for f in list(range(8)) + [13, 14, 15]:
        raw = raws[f]
        o = place(thin(scale2x(c['rec'](f, raw))))
        o = c['add'](f, raw, o)
        hand = find_hand(raw, hs)
        handpix = o.copy(); m = np.zeros(o.shape[:2], bool)
        m[hand[1] - 1:hand[1] + 1, hand[0] - 1:hand[0] + 1] = True; handpix[~m] = 0
        k = (f - 13) if f >= 13 else None
        if c['motion'] == 'swing':
            ang = c['atk'][k] if k is not None else c['rest']
            w = at_hand(wpn, hand, ang)
        elif c['motion'] == 'bow':
            w = at_hand(recurve(*((1, False), (4, True), (0, False))[k]) if k is not None else wpn, hand)
        else:
            w = at_hand(wpn, hand)
            if k is not None:
                dx, dy, g = c['poses'][k]; w = shift(w, dx, dy)
                if g: w = build.glow(w, g)
        o = over(over(o, w), handpix)
        out[f] = o
    for i, kk in enumerate((0.92, 0.8, 0.66, 0.52, 0.4)):              # 쓰러짐
        im = Image.fromarray(out[0])
        h = max(1, int(round(F * kk))); wd = int(round(F * (1 + 0.2 * (1 - kk))))
        sq = im.resize((wd, h), Image.NEAREST)
        cv = Image.new('RGBA', (F, F)); cv.alpha_composite(sq, ((F - wd) // 2, F - h - 3 + int(round(3 * (1 - kk)))))
        a = np.asarray(cv).copy(); a[..., 3] = (a[..., 3].astype(float) * (1.45 * kk - 0.43)).clip(0, 255).astype(np.uint8)
        out[8 + i] = a
    sheet = Image.new('RGBA', (F * 16, F))
    for i, a in enumerate(out): sheet.alpha_composite(Image.fromarray(a.astype(np.uint8)), (i * F, 0))
    return sheet
