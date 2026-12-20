# 정령사 5판 (12-21): 몸통·다리·드릴 아래쪽을 손도트로 다시 찍음. 얼굴·머리 윗부분(4판 base.npy)은 그대로 둠.
#
# 왜 뱀파이어는 깔끔했나 (chibi/make64.py · vamp_anim2.py와 elem11 비교):
#  1) 뱀파이어는 '처음부터 꼬마 비율로 그린 원화'를 64칸으로 바로 줄였음 — 부위 크기가 원화와 같아 줄여도 덩어리가 남음.
#     정령사는 7등신 원화를 꼬마 비율로 '휘어서' 줄였음(down2) — 몸통·치마·다리는 원화의 아주 가는 선과 작은 무늬(레이스·금실 잎)가
#     한 칸보다 작게 뭉개져 초록 바탕에 흰·살구 점이 흩뿌려진 노이즈가 됨. 다리는 원화의 긴 다리를 세로로만 줄여 일자 막대가 됨
#  2) 뱀파이어는 큰 덩어리끼리 명암 차이가 큼(흰 머리 ↔ 검붉은 드레스) — 실루엣만으로 읽힘.
#     정령사는 짙은 초록 드레스·상아 레이스·금테가 비슷한 크기로 섞여 있어, 덩어리 대신 점으로 읽힘
#  3) 뱀파이어 다리는 치마에 거의 가려지고 발끝만 보임. 정령사는 치맛단을 올려 긴 다리가 다 드러남
# → 5판: 몸 아래는 색 덩어리(재질마다 3~5단)로 손으로 찍고, 원화의 큰 모양만 살림 —
#   어깨가 드러난 초록 드레스와 금테, 가운데 상아 레이스, 허리의 큰 초록 리본과 에메랄드, 앞이 갈라진 초록 겉치마 사이로
#   상아 프릴 세 단, 금실 잎 무늬 치맛단, 치마 아래로 살짝 보이는 프릴, 짧은 다리(발목 리본·구두)는 치마에 거의 가려짐.
#   오른손(화면 오른쪽)은 팔꿈치를 굽혀 가슴 높이에서 지팡이를 감싸 쥐고, 왼손은 치마 옆에 내림.
# 결과: base.npy · parts.npz 덮어씀(4판은 base4.npy · parts4.npz로 남김), GRIP은 body5.GRIP → anim3.py가 읽음
import os, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = 64
if not os.path.exists(os.path.join(HERE, 'base4.npy')):
    shutil.copy(os.path.join(HERE, 'base.npy'), os.path.join(HERE, 'base4.npy'))
    shutil.copy(os.path.join(HERE, 'parts.npz'), os.path.join(HERE, 'parts4.npz'))
B4 = np.load(os.path.join(HERE, 'base4.npy'))
P4 = dict(np.load(os.path.join(HERE, 'parts4.npz')))

GRIP = (45, 41)          # 지팡이를 쥔 오른손 (주먹 가운데)

PAL = {
    'K': (40, 24, 26),
    # 드레스 초록 (짙음 → 밝음)
    '1': (28, 34, 26), '2': (40, 52, 34), '3': (58, 74, 44), '4': (86, 110, 58), '5': (124, 150, 78),
    # 금테
    'o': (122, 82, 40), 'y': (206, 156, 70), 'Y': (244, 214, 128),
    # 상아 레이스·프릴
    'c': (170, 154, 136), 'C': (226, 216, 196), 'W': (252, 247, 234),
    # 살
    's': (214, 164, 146), 'S': (246, 214, 194), 'P': (255, 238, 226),
    # 흰 장갑·스타킹
    'g': (168, 160, 172), 'G': (228, 224, 232), 'H': (255, 255, 255),
    # 에메랄드
    'e': (30, 120, 84), 'E': (70, 208, 140), 'L': (196, 252, 224),
    # 금발 (그늘 → 밝음)
    'a': (84, 38, 34), 'b': (140, 55, 35), 'd': (207, 116, 74), 'f': (242, 165, 108), 'h': (251, 187, 142),
    'i': (251, 214, 169), 'j': (254, 239, 201),
}

# ── 몸 아래: 왼쪽 절반을 규칙으로 찍고 가운데(x 32.5)를 축으로 뒤집어 오른쪽을 만듦 (오른쪽은 빛을 덜 받아 한 단 짙게).
#    그 위에 좌우가 다른 것(리본 매듭 에메랄드, 두 손, 다리 자세)을 덧찍음
DARKER = {'5': '4', '4': '3', '3': '2', 'Y': 'y', 'W': 'C', 'C': 'c', 'P': 'S', 'S': 's', 'H': 'G', 'G': 'g', 'j': 'i', 'i': 'h'}
XL = {44: 26, 45: 25, 46: 24, 47: 23, 48: 21, 49: 20, 50: 19, 51: 17, 52: 16, 53: 15, 54: 14, 55: 14}   # 겉치마 왼쪽 끝
def hem_row(x):           # 치맛단(금테) 줄: 가운데로 갈수록 아래로 둥글게
    return 54 if x <= 17 else 55 if x <= 24 else 56
def open_x(y):            # 앞이 갈라진 곳(상아 프릴)의 왼쪽 끝
    return 32 - int((y - 44) * 0.62)
PLEATS = [17, 23]     # 치맛단에서의 주름 자리 (허리 x 28로 모임)

def left_half():
    c = {}
    def p(x, y, ch): c[(x, y)] = ch
    # 목·초커·어깨
    for x, ch in zip(range(30, 33), 'sSS'): p(x, 32, ch)
    for x, ch in zip(range(29, 33), 'K344'): p(x, 33, ch)
    for x, ch in zip(range(26, 33), 'sSPPSSS'): p(x, 34, ch)
    for x, ch in zip(range(22, 33), '2345sSSyWWC'): p(x, 35, ch)
    # 어깨에 걸친 퍼프 소매와 금테 목둘레선
    for x, ch in zip(range(21, 33), '2345YYyyyyyy'): p(x, 36, ch)
    for x, ch in zip(range(20, 33), '1345432233yWC'): p(x, 37, ch)
    for x, ch in zip(range(20, 33), '1234321233yWC'): p(x, 38, ch)
    for x, ch in zip(range(21, 33), 'oyyyo12332yC'): p(x, 39, ch)
    for x, ch in zip(range(26, 33), '12321yW'): p(x, 40, ch)
    # 허리 큰 리본 (왼쪽 고리) — 몸판 짙은 바탕 위
    for x, ch in zip(range(26, 31), '24554'): p(x, 41, ch)
    for x, ch in zip(range(25, 31), '345554'): p(x, 42, ch)
    for x, ch in zip(range(25, 31), '234443'): p(x, 43, ch)
    for x, ch in zip(range(26, 31), '12232'): p(x, 44, ch)
    for x, ch in zip(range(31, 33), 'WC'): p(x, 41, ch)
    # 겉치마 (주름이 허리로 모임) · 금실 잎 · 금테 치맛단
    for y in range(44, 57):
        xl = XL.get(y, 14); xo = open_x(y)
        for x in range(xl, xo):
            if y > hem_row(x): continue
            if (x, y) in c and y == 44: continue
            ch = '2'
            for h in PLEATS:
                px = int(round(28 + (h - 28) * (y - 44) / 11))
                if x == px: ch = '3'
                elif x == px + 1: ch = '1'
            if x == xl: ch = '2'
            if x == xl + 1 and ch == '2': ch = '3'
            if x == xo - 1: ch = 'y'
            if y == hem_row(x): ch = 'Y' if x < 22 else 'y'
            elif y == hem_row(x) - 2 and (x - xl) % 4 == 2 and x < xo - 2: ch = 'y'      # 금실 잎
            elif y == hem_row(x) - 1 and (x - xl) % 4 in (1, 3) and x < xo - 2: ch = 'o'
            p(x, y, ch)
    # 앞의 상아 프릴 세 단
    for y in range(45, 57):
        for x in range(open_x(y), 33):
            if y > hem_row(x): continue
            tier_end = y in (48, 52) or y == hem_row(x)
            if tier_end: ch = 'c' if (x + y) % 2 == 0 else 'C'
            elif y in (49, 53): ch = 'W'
            elif x <= open_x(y) + 1: ch = 'W'
            else: ch = 'C'
            p(x, y, ch)
    # 치마 아래로 살짝 보이는 프릴 (물결)
    for x in range(15, 33):
        y = hem_row(x) + 1
        p(x, y, 'W' if x % 3 == 0 else 'C' if x % 3 == 1 else 'c')
        if x % 3 == 1 and x < 27: p(x, y + 1, 'c')
    return c

def grid_cells():
    L = left_half()
    out = dict(L)
    for (x, y), ch in L.items():
        out[(65 - x, y)] = DARKER.get(ch, ch)
    # 리본 매듭과 에메랄드 (가운데)
    for (x, y), ch in {(31, 41): '3', (32, 41): '4', (33, 41): '4', (34, 41): '3',
                       (31, 42): 'K', (32, 42): 'E', (33, 42): 'L', (34, 42): 'K',
                       (31, 43): 'K', (32, 43): 'e', (33, 43): 'E', (34, 43): 'K',
                       (32, 44): '3', (33, 44): '2',
                       (32, 33): 'E', (33, 33): 'L'}.items():
        out[(x, y)] = ch
    # 리본 꼬리 (프릴 위로 늘어짐)
    for (x, y), ch in {(31, 45): '4', (30, 46): '4', (31, 46): '3', (29, 47): '4', (30, 47): '3', (29, 48): '3', (28, 49): 'y',
                       (34, 45): '3', (35, 46): '3', (34, 46): '2', (36, 47): '3', (35, 47): '2', (36, 48): '2', (37, 49): 'y'}.items():
        out[(x, y)] = ch
    # 다리: 치마 아래로 짧게, 두 발끝이 살짝 안쪽(왼발)·바깥(오른발)으로
    legs = {
        (29, 58): 'G', (30, 58): 'H', (31, 58): 'g',
        (28, 59): '3', (29, 59): '4', (30, 59): 'E', (31, 59): '3',
        (28, 60): '2', (29, 60): '3', (30, 60): 'y', (31, 60): '2',
        (28, 61): '1', (29, 61): '2', (30, 61): '2', (31, 61): '1', (29, 62): 'K', (30, 62): 'K',
        (34, 58): 'G', (35, 58): 'G', (36, 58): 'g',
        (34, 59): '3', (35, 59): 'E', (36, 59): '3', (37, 59): '2',
        (34, 60): '2', (35, 60): 'y', (36, 60): '2', (37, 60): '2',
        (34, 61): '1', (35, 61): '2', (36, 61): '2', (37, 61): '2', (38, 61): '1',
        (35, 62): 'K', (36, 62): 'K', (37, 62): 'K',
    }
    for k, ch in legs.items(): out[k] = ch
    return out

LEFT_HAND = {(24, 40): 'W', (25, 40): 'C', (24, 41): 'W', (25, 41): 'C', (23, 42): 'W', (24, 42): 'C', (25, 42): 'c',
             (23, 43): 'W', (24, 43): 'C', (25, 43): 'c', (22, 44): 'C', (23, 44): 'c', (24, 44): 'c',
             (23, 45): 'G', (24, 45): 'H', (25, 45): 'G', (23, 46): 'g', (24, 46): 'G', (25, 46): 'g', (24, 47): 'g'}

# ── 드릴 머리 아래쪽 (나선 마디 둘·끝) ──
def curl(cells, cx, top, w, h, flip=False):
    """둥근 드릴 마디 하나: 위는 밝은 금발, 아래로 갈수록 짙어지고, 빛을 받는 쪽(왼쪽 위)에 비스듬한 윤기 한 줄, 아래 가장자리에 짙은 주름선"""
    for y in range(top, top + h):
        t = (y - top) / max(1, h - 1)
        half = w / 2 * (0.8 + 0.2 * (1 - abs(2 * t - 1)))
        x0, x1 = int(round(cx - half)), int(round(cx + half)) - 1
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if flip: u = 1 - u
            v = 0.45 * u + 0.7 * t
            if y == top + h - 1: ch = 'b' if 0 < x - x0 < x1 - x0 else 'a'
            elif abs((x - x0) - (1 + (y - top))) < 0.6 and t < 0.8: ch = 'j'      # 비스듬한 윤기
            elif v < 0.35: ch = 'j'
            elif v < 0.62: ch = 'i'
            elif v < 0.85: ch = 'f'
            else: ch = 'd'
            if x in (x0, x1) and ch in 'ji': ch = 'f'
            cells[(x, y)] = ch

def drills():
    L, R = {}, {}
    curl(L, 20.5, 34, 7, 5); curl(L, 20.0, 39, 6, 4); curl(L, 19.5, 43, 4, 3)
    curl(R, 51.0, 33, 8, 5, True); curl(R, 51.5, 38, 6, 4, True); curl(R, 52.0, 42, 4, 3, True)
    return L, R

def build():
    body = grid_cells()
    L, R = drills()
    out = np.zeros_like(B4)
    keep = B4[..., 3] > 0
    head = P4['head'] & keep & (np.mgrid[0:F, 0:F][0] < 32)
    bowL, bowR = P4['bowL'] & keep, P4['bowR'] & keep
    YY = np.mgrid[0:F, 0:F][0]
    dL = P4['drillL'] & keep & (YY < 34) & ~head
    dR = P4['drillR'] & keep & (YY < 33) & ~head
    for m in (head, bowL, bowR, dL, dR):
        out[m] = B4[m]
    parts = {k: np.zeros((F, F), bool) for k in ('head', 'bowL', 'bowR', 'arm', 'drillL', 'drillR', 'backhand', 'legs')}
    parts['head'] |= head; parts['bowL'] |= bowL; parts['bowR'] |= bowR
    parts['drillL'] |= dL; parts['drillR'] |= dR

    def put(x, y, ch):
        out[y, x, :3] = PAL[ch]; out[y, x, 3] = 255
    # 몸 (드릴 머리 위쪽·얼굴은 건드리지 않음)
    protect = head | bowL | bowR | dL | dR
    for (x, y), ch in body.items():
        if protect[y, x]: continue
        put(x, y, ch)
    # 드릴 아래쪽 (몸 위에 겹침)
    for (x, y), ch in L.items():
        if not protect[y, x]: put(x, y, ch); parts['drillL'][y, x] = True
    for (x, y), ch in R.items():
        if not protect[y, x]: put(x, y, ch); parts['drillR'][y, x] = True
    # 오른팔(지팡이 쥔 손): 굽힌 팔의 상아 소맷부리가 손 아래로 늘어지고, 흰 장갑 주먹이 지팡이를 감쌈 — 드릴 앞
    ARM = {(41, 39): '2', (42, 39): '1',
           (40, 40): 'C', (41, 40): 'W', (42, 40): 'W', (43, 40): 'C', (44, 40): 'G', (45, 40): 'H', (46, 40): 'H', (47, 40): 'G',
           (40, 41): 'C', (41, 41): 'W', (42, 41): 'C', (43, 41): 'C', (44, 41): 'H', (45, 41): 'H', (46, 41): 'G', (47, 41): 'g',
           (39, 42): 'c', (40, 42): 'C', (41, 42): 'C', (42, 42): 'c', (43, 42): 'c', (44, 42): 'G', (45, 42): 'g', (46, 42): 'g',
           (39, 43): 'c', (40, 43): 'C', (41, 43): 'c', (42, 43): 'c', (40, 44): 'c', (41, 44): 'c'}
    for (x, y), ch in ARM.items():
        put(x, y, ch); parts['arm'][y, x] = True
        parts['drillR'][y, x] = False
    # 왼손(치마 옆으로 내린 손)과 소맷부리 — 드릴 끝 아래로 보임
    for (x, y), ch in LEFT_HAND.items():
        if parts['drillL'][y, x]: continue
        put(x, y, ch); parts['backhand'][y, x] = True
    # 다리
    for (x, y), ch in body.items():
        if y >= 58 and ch in 'GHg4E3K12y':
            parts['legs'][y, x] = True
    for k in parts:
        parts[k] &= out[..., 3] > 0
    # 부위가 겹치지 않게 (드릴·팔이 앞)
    parts['backhand'] &= ~parts['drillL']
    return out, parts

if __name__ == '__main__':
    out, parts = build()
    np.save(os.path.join(HERE, 'base.npy'), out)
    np.savez(os.path.join(HERE, 'parts.npz'), **parts)
    print('opaque', int((out[..., 3] > 0).sum()))
