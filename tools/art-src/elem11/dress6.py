# 정령사 6판 (12-21): 4판(base_v4.npy · parts_v4.npz) 그대로 — 얼굴·머리·리본·드릴·지팡이 쥔 오른팔·목둘레선(36줄까지) —
# 드레스(37줄 아래 몸통·치마)·왼손·다리만 캐릭터 선택 원화의 구성을 따라 손도트로 섬세하게 다시 찍음.
#
# 4판·5판에서 배운 것
#  - 원화(7등신)를 64칸 꼬마 비율로 자동으로 줄이면(4판, 6판 시험) 몸 아래가 원화 21점 x 40점을 한 칸에 담게 되어
#    금실 잎·레이스·프릴 선이 모두 한 칸보다 작아 초록 위 흰·금 얼룩으로 뭉개짐 → 자동 축소로는 섬세해지지 않음
#  - 5판처럼 단순한 좌우 대칭 손도트는 또렷하지만 원화의 겹겹 프릴·비스듬히 흘러내린 겉치마 느낌이 사라짐
#  → 6판: 원화를 같은 비율로 펼친 안내 그림(guide)을 대고, 원화의 큰 구성만 칸 단위로 다시 그림
#    · 가운데: 허리 리본 아래로 갈라진 앞자락 사이 상아 프릴 네 단(단마다 물결 밑단과 그 아래 그늘, 세로 잔주름)
#    · 왼쪽: 짙은 초록 겉치마가 비스듬히 흘러내려 금테 치맛단과 금실 잎 무늬, 그 밑으로 프릴이 살짝
#    · 오른쪽: 겉치마가 뒤로 부풀어(버슬) 그 아래로 상아 프릴이 겹겹이 보임
#    · 몸통: 짙은 초록 몸판과 가운데 상아 레이스에 금끈 엮음, 허리의 큰 초록 리본(고리 둘·에메랄드 매듭·길게 늘어진 꼬리)
#    · 지팡이를 든 오른팔 아래로 늘어진 상아 종 모양 소맷부리, 치마 옆에 얹은 왼손
#    · 다리: 원화처럼 한 발을 비스듬히 내딛은 걸음 — 흰 스타킹 두 칸쯤만 보이고 발목의 초록 리본·에메랄드, 굽 있는 구두
#    · 빛은 왼쪽 위, 재질마다 4~6단(초록 6 · 상아 5 · 금 4)
# 결과: base.npy · parts.npz → anim3.py (GRIP은 4판 그대로)
import os
import math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = 64
B4 = np.load(os.path.join(HERE, 'base_v4.npy'))
P4 = dict(np.load(os.path.join(HERE, 'parts_v4.npz')))
TOP = 37
TAIL_CELLS = set()

PAL = {
    # 초록 (주름 골 → 빛 받은 결)
    '0': (18, 22, 18), '1': (28, 35, 26), '2': (40, 52, 34), '3': (56, 72, 43), '4': (82, 104, 57), '5': (120, 144, 78),
    # 금
    'o': (112, 74, 36), 'y': (198, 148, 64), 'Y': (240, 204, 118), 'Z': (255, 238, 176),
    # 상아 프릴
    'q': (124, 108, 98), 'c': (172, 156, 138), 'C': (216, 204, 182), 'W': (243, 237, 222), 'V': (255, 252, 244),
    # 장갑·스타킹
    'g': (166, 160, 176), 'G': (224, 220, 232), 'H': (255, 255, 255),
    # 에메랄드
    'e': (24, 106, 76), 'E': (62, 198, 132), 'L': (192, 252, 222),
    # 구두
    'k': (30, 26, 24), 'K': (44, 30, 30), 'b': (70, 58, 46),
}

def inside(poly, x, y):
    """점 (x+0.5, y+0.5)가 다각형 안인지"""
    px, py = x + 0.5, y + 0.5
    n = len(poly); r = False
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xi = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xi: r = not r
    return r

def mask(poly):
    m = np.zeros((F, F), bool)
    for y in range(F):
        for x in range(F):
            if inside(poly, x, y): m[y, x] = True
    return m

class Canvas:
    def __init__(self):
        self.c = {}
    def put(self, x, y, ch):
        if 0 <= x < F and 0 <= y < F and ch != '.': self.c[(x, y)] = ch
    def fill(self, m, fn):
        for y, x in zip(*np.where(m)):
            self.put(x, y, fn(x, y))
    def sprite(self, x0, y0, rows):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ' ': self.put(x0 + i, y0 + j, ch)

# ── 모양 (64칸 좌표) ──
# 7판(12-21 밤): 뱀파이어 SD처럼 겉치마 자락이 바닥까지 흘러내려 드러나게 — 앞이 갈라진 겉치마 양쪽 자락이 61~62줄까지 늘어지고,
#  자락 밑단은 큰 주름마다 물결지게(주름 마루는 아래로, 골은 위로), 가운데 앞자락 사이로만 프릴과 짧은 다리가 보임
RUFFLE = [(28.5, 42.5), (36.5, 42.5), (39, 46), (41, 50), (42.6, 54), (43.4, 58.6), (21.6, 58.6), (22.4, 54), (24, 50), (26, 46)]
# 8판(12-21 저녁): 원화처럼 겉치마가 양옆 끝까지 퍼지고(바깥 가장자리에도 금테), 바깥쪽 치맛단이 살짝 들려
#  그 아래로만 상아 프릴이 겹겹이(가로 물결 단) 비어져 나옴 — 7판은 옆구리를 따라 상아 프릴이 세로 띠로 길게 보여 어색했음
# 10판(12-21 밤): 치맛단 아래 상아 프릴(하얀 벽돌처럼 보였음)을 없애고, 겉치마가 바닥까지 내려와 주름마다 물결진 금테 밑단으로 끝남
LEFT_PANEL = [(26.0, 41.2), (30.0, 42.2), (28.0, 46), (25.8, 50), (23.8, 54), (22.6, 58), (22.2, 61.2),
              (20.4, 62.6), (18.4, 61.8), (16.2, 62.9), (14.0, 61.9), (11.8, 62.5), (10.0, 60.4), (9.6, 56.6), (10.6, 52.6), (13.2, 48.4), (17.4, 45.0), (22.6, 42.6)]
RIGHT_PANEL = [(35.6, 42.2), (39.6, 41.2), (44.0, 43.2), (49.0, 45.6), (52.6, 48.6), (54.8, 52.2), (55.9, 56.2), (55.8, 59.8),
               (54.2, 62.5), (52.2, 61.7), (50.2, 62.9), (48.2, 61.9), (46.2, 62.7), (44.0, 61.4), (43.0, 58), (41.6, 54), (39.8, 50), (37.6, 46)]
BUSTLE = [(44.0, 61.0), (49.0, 60.6), (53.0, 59.0), (55.6, 56.8), (57.8, 57.2), (58.2, 60.2), (57.4, 63.4), (44.0, 63.4)]
UNDER_L = [(22.0, 61.4), (17.6, 61.0), (13.0, 59.6), (10.0, 57.6), (7.8, 57.8), (7.4, 60.6), (8.4, 63.4), (22.0, 63.4)]
BODICE = [(26.5, 37), (40.6, 37), (39.4, 41.6), (36.8, 42.6), (28.2, 42.6), (27.2, 41.6)]

def shade_green(x, y, ridges, left_lit=True, base=2):
    """겉치마 초록: 주름 마루는 밝게(3·4), 골은 짙게(1·0), 왼쪽 위에서 빛"""
    v = base
    for rx, depth in ridges(y):
        d = x - rx
        if abs(d) < 0.6: v = max(v, 4 if depth else 3)
        elif 0.6 <= d < 1.6: v = min(v, 1)
        elif -1.6 < d <= -0.6 and depth: v = max(v, 3)
    return str(v)

def build():
    cv = Canvas()
    m_ruf = mask(RUFFLE); m_lp = mask(LEFT_PANEL); m_rp = mask(RIGHT_PANEL)
    m_bus = mask(BUSTLE); m_ul = mask(UNDER_L); m_bod = mask(BODICE)

    # 1) 뒤에 깔린 프릴: 오른쪽 버슬 · 왼쪽 밑단 아래 프릴 — 겹겹이 물결
    def frill(x, y, x0, light_left=True):
        # 8판: 가로로 겹친 프릴 단(3줄) — 윗줄 밝은 상아(군데군데 흰빛), 가운데 상아, 밑줄은 물결 밑단(두 칸마다 골이 짙음),
        #  바깥 끝 두 칸은 한 단 어둡게 → 단과 단 사이가 또렷해 겹겹 프릴로 읽힘
        band = y % 3
        if band == 0: k = 'V' if x % 4 == 1 else 'W'
        elif band == 1: k = 'W' if (x // 2) % 2 else 'C'
        else: k = 'c' if x % 2 else 'C'
        far = (x < x0 + 2) if light_left else (x > x0 + 11)
        if far: k = {'V': 'W', 'W': 'C', 'C': 'c', 'c': 'q', 'q': 'q'}[k]
        return k
    # 10판: 치맛단 아래 프릴(버슬·왼쪽 밑 프릴)은 그리지 않음

    # 2) 가운데 상아 프릴 네 단: 단마다 위는 밝고, 밑단은 물결(밝음·어둠 번갈아), 그 아래 한 줄 그늘, 세로 잔주름
    # 9판(12-21 밤): 가운데 프릴을 또렷한 가로 단으로 — 단 맨 윗줄은 위 단이 드리운 그늘, 그 아래 밝은 상아(군데군데 흰빛),
    #  세 칸마다 옅은 세로 주름 한 칸, 밑줄은 물결 밑단(밝음·중간 번갈아). 오른쪽(그늘 쪽)으로 갈수록 한 단 어둡게. 회색 칸은 거의 쓰지 않음
    TIERS = [42, 46, 50, 54, 59]
    def ruffle(x, y):
        """10판: 벽돌처럼 보이던 세로 주름 줄을 없앰 — 단마다 윗줄은 위 단이 드리운 옅은 그늘, 몸은 밝은 상아가 왼쪽(빛)에서
        오른쪽(그늘)으로 한 단씩 어두워지고, 밑줄만 둥근 물결(단마다 물결 자리를 한 칸 엇갈림)"""
        t = max(i for i, ty in enumerate(TIERS) if ty <= y) if y >= TIERS[0] else 0
        top, bot = TIERS[t], TIERS[min(t + 1, len(TIERS) - 1)]
        r = y - top
        cx = 32 - (y - 42) * 0.15
        side = x + 0.5 - cx
        k = 'V' if side < -3.5 else 'W' if side < 3.5 else 'C'
        dark = {'V': 'W', 'W': 'C', 'C': 'c', 'c': 'c'}
        if r == 0 and t > 0: k = dark[k]                         # 위 단 밑 그늘
        elif y == bot - 1 and (x + t) % 2: k = dark[k]           # 물결 밑단
        return k
    cv.fill(m_ruf, ruffle)

    # 3) 겉치마 자락: 허리에서 모여 아래로 퍼지는 큰 주름 셋(마루는 빛을 받아 밝고, 마루 오른쪽은 그늘, 골은 가장 짙음),
    #    앞자락 가장자리 금테, 밑단은 금테 두 줄 + 그 위 금실 잎 — 밑단 선이 주름을 따라 물결짐
    def drape(x, y, waist, hems, lit):
        """9판: 큰 주름 셋 — 허리에서 모여 밑단으로 퍼지는 주름 마루마다 밝은 줄(빛 받는 쪽 한 칸 더), 마루 바로 뒤는 그늘 줄.
        칸마다 가장 가까운 마루와의 거리로만 정해 줄이 끊기지 않고 매끈하게 이어짐 (7·8판은 칸마다 들쭉날쭉해 얼룩져 보였음)"""
        t = max(0.0, min(1.0, (y - 42) / 20)) ** 0.85
        d = min((x + 0.5 - (waist + (h - waist) * t) for h in hems), key=abs)
        if lit:
            if -0.5 <= d < 0.5: return '5' if y < 50 else '4'
            if -1.5 <= d < -0.5: return '3'
            if 0.5 <= d < 1.5: return '1'
            return '2'
        if -0.5 <= d < 0.5: return '4' if y < 49 else '3'
        if -1.5 <= d < -0.5: return '3'
        if 0.5 <= d < 1.5: return '1'
        return '2'
    cv.fill(m_lp, lambda x, y: drape(x, y, 27.5, [10.4, 13.8, 17.2, 20.6], True))
    cv.fill(m_rp, lambda x, y: drape(x, y, 38.0, [44.8, 48.4, 52.0, 55.4], False))
    for m, ruf_side, lit in ((m_lp, 1, True), (m_rp, -1, False)):
        ys, xs = np.where(m)
        for y, x in zip(ys, xs):
            # 앞자락 가장자리 금테
            if m_ruf[y, x + ruf_side] and not m[y, x + ruf_side]:
                cv.put(x, y, 'Y' if lit and y % 2 == 0 else 'y')
            # 바깥 가장자리 금테 (원화처럼 치마 둘레 전체)
            out_x = x - ruf_side
            if y >= 44 and 0 <= out_x < F and not m[y, out_x] and not m_bod[y, out_x]:
                cv.put(x, y, ('Y' if y % 3 == 0 else 'y') if lit else 'o')
        # 밑단: 맨 아래 짙은 금, 그 위 밝은 금 두 줄 테, 그 위로 네 칸마다 금실 잎(위 밝은 금·아래 금) — 밑단 물결을 따라감
        for x in range(F):
            col = np.where(m[:, x])[0]
            if not len(col): continue
            yb = col.max()
            if yb < 50: continue
            cv.put(x, yb, 'o')
            if m[yb - 1, x]: cv.put(x, yb - 1, 'Y' if lit and x % 2 else 'y')
            if x % 4 == (2 if lit else 0) and m[yb - 3, x] and m[yb - 4, x] and yb - 3 >= 50:
                cv.put(x, yb - 3, 'y' if lit else 'o'); cv.put(x, yb - 4, 'Y' if lit else 'y')

    # 4) 몸판: 짙은 초록 + 가운데 상아 레이스(금끈 엮음) + 옆구리 그늘
    def bodice(x, y):
        if 31 <= x <= 34:
            k = 'W' if x <= 32 else 'C'
            if (x, y) in ((32, 38), (33, 39), (32, 40), (33, 41)) or (x, y) in ((33, 38), (32, 39), (33, 40), (32, 41)):
                k = 'y' if (x + y) % 2 == 0 else k
            if x == 31: k = 'V' if y < 40 else 'W'
            return k
        if x in (30, 35): return 'y' if x == 30 else 'o'          # 레이스 판 금테
        if x <= 27: return '3'
        if x >= 39: return '1'
        return '4' if x == 28 else '3' if x == 29 else '2'
    cv.fill(m_bod, bodice)

    # 5) 허리 큰 리본 (12-21 새벽 다시 찍음): 리본다운 모양 —
    #    고리 둘은 매듭 쪽이 잘록하게 조여든 물방울 꼴, 바깥 테는 금테, 위쪽은 빛을 받아 밝고,
    #    고리 안쪽으로 접혀 들어간 천의 안쪽(짙은 구멍)이 보여 '고리'로 읽힘. 오른쪽 고리는 그늘 쪽이라 한 단 짙음.
    #    가운데 매듭은 금틀에 박힌 에메랄드, 매듭 위아래로 천이 조여 생긴 잔주름
    BOW = [  # 왼쪽 고리 8칸 · 매듭 4칸 · 오른쪽 고리 8칸 (x = 23 + 칸)
        "yYYy............yyyo",   # 39
        "Y5554y...oo...y3444y",   # 40
        "y55443y.yELy.y23344y",   # 41
        "y2222210yeEo0111111o",   # 42
        "y43332o..oo..o12223o",   # 43
        "o3322o........o1122o",   # 44
        "oooo............oooo",   # 45
    ]
    for j, row in enumerate(BOW):
        for i, ch in enumerate(row):
            if ch != '.': cv.put(23 + i, 39 + j, ch)
    def tail(x0, y0, n, dx, lit):
        before = set(cv.c)
        _tail(x0, y0, n, dx, lit)
        TAIL_CELLS.update(k for k in cv.c if k[1] >= y0)
    def _tail(x0, y0, n, dx, lit):
        """리본 꼬리: 바깥 금테 · 겉면 · 안쪽 그늘 세 칸. 중간에 한 번 비틀려 안감(짙은 면)이 보이고, 끝은 비스듬히 잘린 제비꼬리"""
        for i in range(n):
            cx = int(round(x0 + i * dx)); y = y0 + i
            twist = i in (3, 4)
            if lit:
                if twist: cv.put(cx - 1, y, 'o'); cv.put(cx, y, '2'); cv.put(cx + 1, y, '1')
                else: cv.put(cx - 1, y, 'Y' if i % 2 else 'y'); cv.put(cx, y, '5' if i < 2 else '4'); cv.put(cx + 1, y, '3' if i < 2 else '2')
            else:
                if twist: cv.put(cx - 1, y, '1'); cv.put(cx, y, '1'); cv.put(cx + 1, y, 'o')
                else: cv.put(cx - 1, y, '3'); cv.put(cx, y, '2'); cv.put(cx + 1, y, 'y')
        cx = int(round(x0 + n * dx)); y = y0 + n         # 제비꼬리 끝: 바깥쪽이 한 칸 더 길게
        if lit: cv.put(cx - 1, y, 'y'); cv.put(cx - 1, y + 1, 'o'); cv.put(cx + 1, y, '2')
        else: cv.put(cx - 1, y, '2'); cv.put(cx + 1, y, 'y'); cv.put(cx + 1, y + 1, 'o')
    TAIL_CELLS.clear()
    tc = Canvas(); cvbak = cv.c; cv.c = tc.c         # 꼬리는 따로 모아 '꼬리' 부위로 (걸을 때 한 박자 늦게 흔들림)
    tail(31.6, 46, 8, -0.45, True)
    tail(33.6, 46, 7, 0.5, False)
    tails = dict(cv.c); cv.c = cvbak

    # 6) 왼손: 종 모양 소맷부리가 드릴 끝 아래로 나오고, 흰 장갑 손이 치마 자락에 얹힘
    left_hand = {}
    for (x, y), k in {(18, 44): 'W', (19, 44): 'C', (17, 45): 'W', (18, 45): 'C', (19, 45): 'c', (16, 46): 'W', (17, 46): 'C', (18, 46): 'c', (19, 46): 'q',
                      (15, 47): 'G', (16, 47): 'H', (17, 47): 'G', (15, 48): 'g', (16, 48): 'G', (17, 48): 'g', (16, 49): 'g'}.items():
        left_hand[(x, y)] = k
    # 7) 지팡이 든 오른팔 아래로 늘어진 상아 종 모양 소맷부리 (오른팔과 함께 움직임)
    right_cuff = {}
    for (x, y), k in {(44, 40): 'W', (45, 40): 'W', (43, 41): 'W', (44, 41): 'C', (45, 41): 'C', (46, 41): 'c',
                      (42, 42): 'W', (43, 42): 'C', (44, 42): 'C', (45, 42): 'c', (46, 42): 'q',
                      (42, 43): 'C', (43, 43): 'c', (44, 43): 'C', (45, 43): 'q', (43, 44): 'c', (44, 44): 'q'}.items():
        right_cuff[(x, y)] = k

    # 8) 다리: 왼발(화면 왼쪽)은 곧게 디디고, 오른발은 비스듬히 내딛음 — 스타킹 두 칸, 발목 리본·에메랄드, 굽 있는 구두
    legs = {}
    LEG = [  # x0 = 25, y0 = 58 — 치마 앞자락 사이로 발목과 구두만
        "     GHg  GHg     ",   # 58
        "    34E43 34E43   ",   # 59 발목 리본 (오른발은 한 칸 바깥으로 내딛음)
        "     GHg   GHg    ",   # 60
        "    kKyKk  KyKk   ",   # 61 구두 (금 버클)
        "    k  kk  bKKkk  ",   # 62 굽·밑창
    ]
    for j, row in enumerate(LEG):
        for i, ch in enumerate(row):
            if ch != ' ': legs[(25 + i, 58 + j)] = ch
    return cv.c, left_hand, right_cuff, legs, tails

# 12-21 새벽: 게임은 영웅 그림이 '오른쪽을 본다'고 여기고 왼쪽으로 갈 때 뒤집는데, 4판 얼굴·몸(원화를 뒤집어 만든 것)은
#  왼쪽을 보고 있어 걷거나 칠 때 반대쪽을 보는 것처럼 보였음 → 얼굴·머리·드레스(몸 전체)를 가운데(x 32.5)를 축으로 뒤집어 오른쪽을 보게 하고,
#  지팡이를 든 오른팔·소맷부리, 치마에 얹은 왼손, 내딛는 발은 뒤집지 않음(지팡이·내딛는 발은 앞쪽인 오른쪽에 있어야 하므로).
#  뒤집으면 오른팔에 가려 있던 드릴 아래쪽(4판에 그림이 없음)이 왼쪽에 비어서, 그 자리는 드릴 마디를 새로 찍어 메움
MIRROR = True
HAIR = {'a': (84, 38, 34), 'b': (140, 55, 35), 'e': (168, 82, 50), 'd': (207, 116, 74), 'f': (242, 165, 108), 'h': (251, 187, 142),
        'i': (251, 214, 169), 'j': (254, 239, 201)}

def curl(cells, cx, top, w, h, flip=False):
    """둥근 드릴 마디: 위가 밝은 금발, 아래로 짙어지고, 빛 받는 쪽에 비스듬한 윤기, 아래 가장자리에 짙은 주름선"""
    for y in range(top, top + h):
        t = (y - top) / max(1, h - 1)
        half = w / 2 * (0.8 + 0.2 * (1 - abs(2 * t - 1)))
        x0, x1 = int(round(cx - half)), int(round(cx + half)) - 1
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if flip: u = 1 - u
            v = 0.45 * u + 0.7 * t
            if y == top + h - 1: ch = 'b' if 0 < x - x0 < x1 - x0 else 'a'
            elif abs((x - x0) - (1 + (y - top))) < 0.6 and t < 0.8: ch = 'j'
            elif v < 0.35: ch = 'j'
            elif v < 0.62: ch = 'i'
            elif v < 0.85: ch = 'f'
            else: ch = 'd'
            if x in (x0, x1) and ch in 'ji': ch = 'f'
            cells[(x, y)] = ch


# 8판 드릴 다시 칠하기 (화면 좌표, 뒤집은 뒤) — 2판 그림의 결(밝고 어두운 칸 배치)은 그대로 두고 빛깔만 바로잡음.
#  4판에서 옮겨 온 드릴 아래쪽은 짙은 적갈색 칸이 대부분이라 '덜 칠한' 것처럼 보였음 →
#  드릴을 5줄씩 마디로 나눠 마디마다 칸의 밝기 순서를 매겨, 원화 드릴처럼 복숭앗빛 금발(밝음) ~ 주황 그늘 ~ 주황 갈색 선(가장 짙음)
#  여섯 단계에 차례대로 나눠 줌. 마디마다 밝은 칸이 생겨 롤이 겹친 모양이 살고, 검붉은 얼룩은 주황 갈색 선이 됨
HAIR_RAMP = ['e', 'd', 'f', 'h', 'i', 'j']
HAIR_SHARE = [0.12, 0.30, 0.54, 0.76, 0.91, 1.0]     # 어두운 쪽부터 누적 비율

def paint_drills(out, parts):
    YY = np.mgrid[0:F, 0:F][0]
    for side in ('drillL', 'drillR'):
        m = parts[side] & (YY < 43)
        ys, xs = np.where(m)
        if not len(ys): continue
        y0 = ys.min()
        lum = out[..., :3].astype(float) @ np.array([0.3, 0.55, 0.15])
        for band in range(0, 64, 5):
            sel = m & (YY >= y0 + band) & (YY < y0 + band + 5)
            by, bx = np.where(sel)
            if not len(by): continue
            order = np.argsort(lum[by, bx], kind='stable')
            n = len(order)
            for r, idx in enumerate(order):
                q = (r + 0.5) / n
                k = next(i for i, c in enumerate(HAIR_SHARE) if q <= c)
                out[by[idx], bx[idx], :3] = HAIR[HAIR_RAMP[k]]

def clean_hair_specks(out, parts):
    lum = out[..., :3].astype(float) @ np.array([0.3, 0.55, 0.15])
    hair = parts['head'] & ~parts['bowL'] & ~parts['bowR'] & (out[..., 3] > 0)
    fixes = []
    for y in range(1, 21):
        for x in range(1, F - 1):
            if not hair[y, x]: continue
            nb = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and hair[y + dy, x + dx]]
            if len(nb) < 7: continue                                   # 가장자리·리본 곁은 건드리지 않음
            nl = sorted(lum[p] for p in nb)
            med = nl[len(nl) // 2]
            if lum[y, x] < med - 70 and sum(1 for v in nl if v < lum[y, x] + 40) <= 1:
                bright = sorted(nb, key=lambda p: abs(lum[p] - med))[0]
                fixes.append((y, x, out[bright].copy()))
    for y, x, c in fixes: out[y, x] = c
    return len(fixes)

def compose():
    body, left_hand, right_cuff, legs, tails = build()
    A4 = B4[..., 3] > 0
    YY = np.mgrid[0:F, 0:F][0]
    rgb = B4[..., :3].astype(int)
    hairish = (rgb[..., 0] > rgb[..., 1] + 12) & (rgb[..., 0] > 70)     # 금발·적갈색 머리칼 (4판 드릴 영역에 섞인 몸통 칸은 뺌)
    drills = (P4['drillL'] | P4['drillR']) & A4 & ((YY < TOP) | hairish)
    ARM4 = P4['arm'] & A4
    keep = (((P4['bowL'] | P4['bowR']) & A4) | drills | (A4 & (YY < TOP))) & ~ARM4

    # 1) 뒤집을 바탕: 얼굴·머리·드릴·목 + 드레스 + 리본 꼬리
    bg = np.zeros_like(B4); bg[keep] = B4[keep]
    pb = {k: np.zeros((F, F), bool) for k in ('head', 'bowL', 'bowR', 'drillL', 'drillR', 'tails')}
    for k in ('bowL', 'bowR'): pb[k] = P4[k] & A4 & keep
    for k in ('drillL', 'drillR'): pb[k] = P4[k] & drills & keep
    pb['head'] = P4['head'] & A4 & keep & (YY < TOP)
    def putb(x, y, ch):
        bg[y, x, :3] = PAL[ch]; bg[y, x, 3] = 255
    for (x, y), ch in body.items():
        if not keep[y, x]: putb(x, y, ch)
    for (x, y), ch in tails.items():
        if keep[y, x]: continue
        putb(x, y, ch); pb['tails'][y, x] = True

    # 2) 뒤집기 (왼쪽 ↔ 오른쪽 부위 이름도 바꿈)
    out = np.zeros_like(B4)
    parts = {k: np.zeros((F, F), bool) for k in ('head', 'bowL', 'bowR', 'arm', 'drillL', 'drillR', 'backhand', 'legs', 'tails')}
    swap = {'bowL': 'bowR', 'bowR': 'bowL', 'drillL': 'drillR', 'drillR': 'drillL'}
    for y, x in zip(*np.where(bg[..., 3] > 0)):
        nx = 65 - x if MIRROR else x
        if not 0 <= nx < F: continue
        out[y, nx] = bg[y, x]
        for k, m in pb.items():
            if m[y, x]: parts[swap.get(k, k) if MIRROR else k][y, nx] = True

    # 3) 오른팔에 가려 있던 드릴 아래쪽을 새로 찍어 메움 (뒤집힌 왼쪽)
    if MIRROR:
        gap = np.zeros((F, F), bool)
        for y, x in zip(*np.where(ARM4)):
            if 0 <= 65 - x < F: gap[y, 65 - x] = True
        # 4판 왼쪽 드릴의 아래 마디(34줄 아래, 그림이 온전함)를 뒤집힌 왼쪽 드릴 밑에 옮겨 붙임 (가운데를 맞춰 5칸 왼쪽으로)
        src = P4['drillL'] & A4 & hairish & (YY >= 33)
        for y, x in zip(*np.where(src)):
            nx = x - 5
            if not (0 <= nx < F): continue
            if out[y, nx, 3] == 0 or gap[y, nx] or parts['drillL'][y, nx]:
                out[y, nx] = B4[y, x]
                for k in parts: parts[k][y, nx] = False
                parts['drillL'][y, nx] = True
        # 남은 빈틈(팔 자리였던 칸 가운데 드릴 테두리 안쪽)은 둘레 머리칼 색으로 메움
        from scipy import ndimage as ndi
        hair = parts['drillL'].copy()
        fill = ndi.binary_closing(hair, np.ones((3, 3)), iterations=2) & ~hair & gap & (out[..., 3] == 0)
        if fill.any():
            _, (iy, ix) = ndi.distance_transform_edt(~hair, return_indices=True)
            out[fill] = out[iy[fill], ix[fill]]
            parts['drillL'] |= fill

    # 3-2) 8판(12-21 저녁): 드릴 끝이 덜 칠해 보이던 것 — 모양·결은 그대로, 빛깔만 마디별로 바로잡음 (paint_drills)
    paint_drills(out, parts)
    # 3-3) 10판: 정수리 금발 속에 홀로 박힌 짙은 칸(먼지처럼 보임)만 둘레 머리칼 빛깔로 — 눈썹·눈(21줄 아래)과 리본은 그대로
    clean_hair_specks(out, parts)

    # 4) 뒤집지 않는 것: 지팡이 든 오른팔(4판)과 늘어진 소맷부리, 치마에 얹은 왼손, 내딛는 발
    def put(x, y, ch):
        out[y, x, :3] = PAL[ch]; out[y, x, 3] = 255
    for y, x in zip(*np.where(ARM4)):
        out[y, x] = B4[y, x]
        for k in parts: parts[k][y, x] = False
        parts['arm'][y, x] = True
    for (x, y), ch in right_cuff.items():
        if ARM4[y, x]: continue
        put(x, y, ch)
        for k in parts: parts[k][y, x] = False
        parts['arm'][y, x] = True
    for (x, y), ch in left_hand.items():
        if parts['drillL'][y, x]: continue
        put(x, y, ch)
        for k in parts: parts[k][y, x] = False
        parts['backhand'][y, x] = True
    for (x, y), ch in legs.items():
        put(x, y, ch)
        for k in parts: parts[k][y, x] = False
        parts['legs'][y, x] = True
    # 부위끼리 겹치지 않게
    order = ['arm', 'head', 'bowL', 'bowR', 'drillL', 'drillR', 'backhand', 'tails', 'legs']
    used = np.zeros((F, F), bool)
    for k in order:
        parts[k] &= ~used & (out[..., 3] > 0); used |= parts[k]
    parts['mirror'] = np.array([MIRROR])
    return out, parts

if __name__ == '__main__':
    out, parts = compose()
    np.save(os.path.join(HERE, 'base.npy'), out)
    np.savez(os.path.join(HERE, 'parts.npz'), **parts)
    print('opaque', int((out[..., 3] > 0).sum()), {k: int(v.sum()) for k, v in parts.items()})
