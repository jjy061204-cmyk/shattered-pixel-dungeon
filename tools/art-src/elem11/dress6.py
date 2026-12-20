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
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = 64
B4 = np.load(os.path.join(HERE, 'base_v4.npy'))
P4 = dict(np.load(os.path.join(HERE, 'parts_v4.npz')))
TOP = 37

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
RUFFLE = [(28.5, 42.5), (36.5, 42.5), (39, 46), (41.5, 50), (43.5, 54), (44, 57.6), (19.5, 57.6), (20.5, 54), (22.5, 50), (25, 46)]
LEFT_PANEL = [(26.0, 41.0), (30.5, 41.5), (28.6, 45), (26.0, 49), (23.4, 53), (22.4, 55.2), (20, 56.4), (16, 56.0), (12.4, 54.6),
              (11.6, 53), (14, 50), (18, 46.5), (22, 43.5)]
RIGHT_PANEL = [(34.0, 41.5), (39.5, 41.0), (43.5, 43.5), (48.5, 46.0), (53, 48.6), (55.6, 51.6), (54.6, 53.6), (50, 54.6), (45.5, 55.6),
               (42.6, 56.2), (41.6, 53.5), (39.6, 49.5), (37.4, 45.5), (35.0, 42.5)]
BUSTLE = [(44, 45), (51, 46.4), (55.5, 49.2), (58.2, 52.6), (57.6, 55.4), (53, 57.2), (46, 57.6), (43.5, 55)]
UNDER_L = [(11.2, 52.6), (17, 55.2), (22.6, 55.4), (22.6, 58.2), (16, 58.0), (11.6, 56.6), (10.6, 54.4)]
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
        band = (y + (1 if (x // 2) % 2 else 0)) % 3       # 비스듬한 겹 물결
        k = ['W', 'C', 'c'][band]
        if (x * 7 + y * 3) % 11 == 0 and k == 'C': k = 'W'
        if not light_left and k == 'W' and x > x0 + 6: k = 'C'
        return k
    cv.fill(m_bus, lambda x, y: frill(x, y, 44, False))
    cv.fill(m_ul, lambda x, y: frill(x, y, 11))
    # 버슬 아래 가장자리 물결 그늘
    for y, x in zip(*np.where(m_bus)):
        if not m_bus[min(F - 1, y + 1), x]: cv.put(x, y, 'c' if x % 2 else 'q')
    for y, x in zip(*np.where(m_ul)):
        if not m_ul[min(F - 1, y + 1), x]: cv.put(x, y, 'c' if x % 2 else 'q')

    # 2) 가운데 상아 프릴 네 단: 단마다 위는 밝고, 밑단은 물결(밝음·어둠 번갈아), 그 아래 한 줄 그늘, 세로 잔주름
    TIERS = [42, 46, 50, 54, 58]
    def ruffle(x, y):
        # 단마다 세로 주름(밝음·중간·그늘 세 칸 결, 단마다 한 칸씩 어긋남), 윗단 밑으로 한 단 짙은 그늘, 밑단은 주름 골이 한 칸 처져 물결
        t = max(i for i, ty in enumerate(TIERS) if ty <= y) if y >= TIERS[0] else 0
        top, bot = TIERS[t], TIERS[min(t + 1, len(TIERS) - 1)]
        cx = 32 - (y - 42) * 0.15
        side = x - cx
        ramp = ['V', 'W', 'C'] if side < -4 else ['W', 'C', 'c'] if side < 5 else ['C', 'c', 'q']
        fold = (x + t) % 3
        k = ramp[fold]
        dark = {'V': 'W', 'W': 'C', 'C': 'c', 'c': 'q', 'q': 'q'}
        if y == top and t > 0: k = dark[k]
        if y == bot - 1 and fold == 2: k = 'q'
        return k
    cv.fill(m_ruf, ruffle)

    # 3) 겉치마 (왼쪽·오른쪽 자락): 허리에서 모이는 주름, 금테 앞자락 가장자리, 금테 치맛단과 금실 잎
    def ridges_left(y):
        t = (y - 41) / 15
        return [(28 - 9 * t, 1), (25.5 - 12 * t, 0), (23 - 9.5 * t, 1)]
    def ridges_right(y):
        t = (y - 41) / 15
        return [(36.5 + 7 * t, 1), (38 + 13 * t, 0), (40 + 12 * t, 1)]
    cv.fill(m_lp, lambda x, y: shade_green(x, y, ridges_left))
    cv.fill(m_rp, lambda x, y: str(max(0, int(shade_green(x, y, ridges_right)) - (1 if x > 47 else 0))))
    for m, ruf_side in ((m_lp, 1), (m_rp, -1)):
        ys, xs = np.where(m)
        for y, x in zip(ys, xs):
            below = m[min(F - 1, y + 1), x]
            # 앞자락 가장자리(가운데 프릴과 맞닿는 쪽): 금테
            if m_ruf[y, x + ruf_side] and not m[y, x + ruf_side]:
                cv.put(x, y, 'Y' if ruf_side > 0 and y % 3 == 0 else 'y')
            # 치맛단 금테 두 줄 (위는 밝은 금, 아래 짙은 금)
            if not below:
                cv.put(x, y, 'o' if (x % 4) else 'y')
                cv.put(x, y - 1, 'Y' if x < 30 and x % 3 else 'y')
            elif not m[min(F - 1, y + 2), x]:
                pass
            # 금실 잎 무늬: 치맛단 위 세 번째 줄에 4칸마다 작은 잎(가운데 금, 양옆 짙은 금)
            if not m[min(F - 1, y + 3), x] and m[min(F - 1, y + 2), x] and y >= 47:
                if x % 4 == 1: cv.put(x, y, 'y'); cv.put(x, y + 1, 'o')
                elif x % 4 == 0 and (x + 1, y) in cv.c: cv.put(x, y - 1, 'o') if m[y - 1, x] else None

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

    # 5) 허리 큰 리본: 고리 둘(왼쪽이 빛을 받음) · 에메랄드 매듭 · 길게 늘어진 꼬리
    cv.sprite(24, 39, [
        "   0000    0000   ",
        "  034450  054430  ",
        " 03455430034443200",
        "0345554430K44333210",
        "0234443320K33322210",
        " 02333220 0222210 ",
        "  001100 3 011100 ",
    ])
    cv.put(32, 42, 'E'); cv.put(33, 42, 'L'); cv.put(32, 43, 'e'); cv.put(33, 43, 'E')
    for (x, y), k in {(31, 45): '4', (30, 46): '4', (31, 46): '3', (30, 47): '3', (29, 48): '4', (30, 48): '2', (29, 49): '3', (28, 50): 'y',
                      (34, 45): '3', (35, 46): '3', (34, 46): '2', (35, 47): '2', (36, 48): '3', (35, 48): '1', (36, 49): '2', (37, 50): 'y'}.items():
        cv.put(x, y, k)

    # 6) 왼손: 종 모양 소맷부리가 드릴 끝 아래로 나오고, 흰 장갑 손이 치마 자락에 얹힘
    left_hand = {}
    for (x, y), k in {(16, 44): 'W', (17, 44): 'C', (15, 45): 'W', (16, 45): 'C', (17, 45): 'c', (14, 46): 'W', (15, 46): 'C', (16, 46): 'c', (17, 46): 'q',
                      (13, 47): 'G', (14, 47): 'H', (15, 47): 'G', (13, 48): 'g', (14, 48): 'G', (15, 48): 'g', (14, 49): 'g'}.items():
        left_hand[(x, y)] = k
    # 7) 지팡이 든 오른팔 아래로 늘어진 상아 종 모양 소맷부리 (오른팔과 함께 움직임)
    right_cuff = {}
    for (x, y), k in {(44, 40): 'W', (45, 40): 'W', (43, 41): 'W', (44, 41): 'C', (45, 41): 'C', (46, 41): 'c',
                      (42, 42): 'W', (43, 42): 'C', (44, 42): 'C', (45, 42): 'c', (46, 42): 'q',
                      (42, 43): 'C', (43, 43): 'c', (44, 43): 'C', (45, 43): 'q', (43, 44): 'c', (44, 44): 'q'}.items():
        right_cuff[(x, y)] = k

    # 8) 다리: 왼발(화면 왼쪽)은 곧게 디디고, 오른발은 비스듬히 내딛음 — 스타킹 두 칸, 발목 리본·에메랄드, 굽 있는 구두
    legs = {}
    LEG = [  # x0 = 25, y0 = 57
        "    GHg  GHg     ",   # 57
        "    GHg   GHg    ",   # 58
        "   34E43 34E43   ",   # 59 발목 리본 (오른발은 한 칸 바깥으로 내딛음)
        "    GHg    GHg   ",   # 60
        "   kKyKk   KyKk  ",   # 61 구두 (금 버클)
        "   k  kk   bKKkk ",   # 62 굽·밑창
    ]
    for j, row in enumerate(LEG):
        for i, ch in enumerate(row):
            if ch != ' ': legs[(25 + i, 57 + j)] = ch
    return cv.c, left_hand, right_cuff, legs

def compose():
    body, left_hand, right_cuff, legs = build()
    A4 = B4[..., 3] > 0
    YY = np.mgrid[0:F, 0:F][0]
    rgb = B4[..., :3].astype(int)
    hairish = (rgb[..., 0] > rgb[..., 1] + 12) & (rgb[..., 0] > 70)     # 금발·적갈색 머리칼 (4판 드릴 영역에 섞인 몸통 칸은 뺌)
    drills = (P4['drillL'] | P4['drillR']) & A4 & ((YY < TOP) | hairish)
    keep = ((P4['bowL'] | P4['bowR'] | P4['arm']) & A4) | drills | (A4 & (YY < TOP))
    out = np.zeros_like(B4); out[keep] = B4[keep]
    parts = {k: np.zeros((F, F), bool) for k in ('head', 'bowL', 'bowR', 'arm', 'drillL', 'drillR', 'backhand', 'legs')}
    for k in ('bowL', 'bowR', 'drillL', 'drillR', 'arm'):
        parts[k] = P4[k] & A4 & keep & (drills if k.startswith('drill') else True)
    parts['head'] = P4['head'] & A4 & keep & (YY < TOP)
    def put(x, y, ch):
        out[y, x, :3] = PAL[ch]; out[y, x, 3] = 255
    for (x, y), ch in body.items():
        if not keep[y, x]: put(x, y, ch)
    for (x, y), ch in legs.items():
        put(x, y, ch); parts['legs'][y, x] = True
    for (x, y), ch in left_hand.items():
        if parts['drillL'][y, x]: continue
        put(x, y, ch); parts['backhand'][y, x] = True
    for (x, y), ch in right_cuff.items():
        if P4['arm'][y, x] and A4[y, x]: continue
        put(x, y, ch); parts['arm'][y, x] = True
        for k in ('drillR', 'drillL', 'head'): parts[k][y, x] = False
    # 부위끼리 겹치지 않게
    order = ['arm', 'head', 'bowL', 'bowR', 'drillL', 'drillR', 'backhand', 'legs']
    used = np.zeros((F, F), bool)
    for k in order:
        parts[k] &= ~used & (out[..., 3] > 0); used |= parts[k]
    return out, parts

if __name__ == '__main__':
    out, parts = compose()
    np.save(os.path.join(HERE, 'base.npy'), out)
    np.savez(os.path.join(HERE, 'parts.npz'), **parts)
    print('opaque', int((out[..., 3] > 0).sum()), {k: int(v.sum()) for k, v in parts.items()})
