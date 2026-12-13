# 정령사 인게임 도트 v9: 몸(목 아래)
# 원본(캐릭터 선택 그림)은 7등신이라 몸을 꼬마 비율로 줄이면 주름·프릴·금테가 한 칸보다 얇아져 뭉개짐 →
#  - 윗몸·팔·다리는 원본(좌우 뒤집음)을 보며 칸 단위로 새로 찍음:
#    흰 레이스 깃, 드러난 어깨, 금테 두른 어깨 트인 짙은 초록 드레스, 가슴 가운데 상아색 블라우스와 금빛 끈,
#    허리의 큰 초록 리본과 에메랄드·리본 끈, 짙은 초록 소매 + 겹겹의 상아색 종 모양 소맷자락과 흰 장갑
#    (앞손은 지팡이를 쥐려고 가슴 높이로 듦, 뒷손은 치마 옆에), 흰 스타킹, 리본·에메랄드 달린 짙은 초록 굽 구두
#  - 치마는 줄인 밑그림의 자리 나눔(겉치마 초록 / 앞트임 프릴 상아색)만 빌려 와 다시 칠함:
#    겉치마는 비스듬한 주름(밝음·어둠 줄), 밑단은 금테 + 금실 잎 자수 띠, 프릴은 세 칸마다 한 단(위는 밝고 아래는 물결 그림자)
import numpy as np, cv2
from scipy import ndimage as ndi

F = 64
YY, XX = np.mgrid[0:F, 0:F]
PAL = {
    'K': (22, 20, 16),
    'g': (30, 36, 24), 'h': (44, 52, 34), 'i': (62, 72, 46), 'j': (86, 96, 60), 'k': (112, 122, 78),        # 드레스 초록
    'a': (120, 78, 40), 'b': (176, 128, 62), 'c': (226, 182, 98), 'd': (250, 226, 156),                     # 금테
    '1': (140, 116, 112), '2': (190, 168, 160), '3': (228, 214, 202), '4': (248, 242, 232), '5': (255, 253, 248),   # 상아색 프릴
    's': (206, 140, 120), 't': (236, 186, 164), 'u': (250, 214, 196), 'v': (255, 234, 222),                 # 살
    'w': (168, 164, 172), 'x': (214, 212, 220), 'y': (244, 244, 248),                                       # 흰 장갑·스타킹
    'e': (18, 84, 66), 'f': (44, 160, 122), 'm': (130, 232, 190), 'n': (236, 255, 246),                     # 에메랄드
}
G = [PAL[c] for c in 'ghijk']; A = [PAL[c] for c in 'abcd']; I = [PAL[c] for c in '12345']

def put(o, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < F and 0 <= y < F: o[y, x, :3] = c; o[y, x, 3] = 255

def rows(o, spec, mask=None):
    """spec: {y: (x 시작, 글자줄)} — '.'은 건드리지 않음, ' '는 지움"""
    for y, (x0, s) in spec.items():
        for i, ch in enumerate(s):
            x = x0 + i
            if ch == '.': continue
            if ch == ' ':
                if 0 <= x < F and 0 <= y < F: o[y, x] = 0
                continue
            put(o, x, y, PAL[ch])
            if mask is not None and 0 <= x < F and 0 <= y < F: mask[y, x] = True

# ── 치마 ──
OPENING = [(30, 41), (34, 41), (36, 48), (36, 55), (16, 55), (19, 50), (26, 44)]   # 앞트임(프릴이 보이는 곳): 허리 가운데에서 왼쪽 아래로 넓어짐

def poly(pts):
    m = np.zeros((F, F), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)

def skirt(o, ref, y0=40, y1=55):
    """ref: 줄인 밑그림의 몸 겹(뒤집은 뒤)에서 치마 실루엣만 빌려 옴.
    오른쪽 큰 겉치마 자락과 왼쪽 뒷자락은 짙은 초록(비스듬한 주름), 그 사이 앞트임에 상아색 프릴 네 단,
    겉치마 가장자리·밑단은 금테, 밑단 위 띠에 금실 잎 자수"""
    a = ref[..., 3] > 0
    S = a & (YY >= y0) & (YY <= y1)
    S = ndi.binary_opening(ndi.binary_closing(S, np.ones((3, 3))), np.ones((2, 2))) & (YY >= y0) & (YY <= y1)
    S = ndi.binary_fill_holes(S)
    iv = S & poly(OPENING); gr = S & ~iv
    # 겉치마: 비스듬한 주름 (오른쪽 자락은 오른쪽 아래로, 왼쪽 뒷자락은 왼쪽 아래로 퍼짐)
    for y, x in zip(*np.where(gr)):
        lean = 0.45 if x >= 30 else -0.45
        t = np.sin((x - lean * (y - y0)) / 1.6)
        k = 2 + (1 if t > 0.6 else -1 if t < -0.4 else 0)
        if y <= y0 + 1: k = min(k, 2)
        put(o, x, y, G[k])
    # 프릴: 네 칸마다 한 단 (위는 밝고, 아랫줄은 물결 그림자)
    for y, x in zip(*np.where(iv)):
        rr = (y - y0 - 1) % 4
        c = (I[3] if x % 3 == 0 else I[4]) if rr == 0 else I[3] if rr == 1 else (I[2] if x % 2 else I[3]) if rr == 2 else (I[1] if x % 4 == 0 else I[2])
        put(o, x, y, c)
    # 겉치마 가장자리 금테: 앞트임과 맞닿는 곳 + 밑단
    near_iv = ndi.binary_dilation(iv, np.ones((3, 3)))
    bottom = gr & ~np.vstack([gr[1:], np.zeros((1, F), bool)])
    trim = gr & (near_iv | bottom) & (YY > y0)
    for y, x in zip(*np.where(trim)):
        put(o, x, y, A[2] if (x + y) % 3 else A[3] if bottom[y, x] else A[1])
    # 프릴 단 밑단: 마지막 줄은 물결
    for x in range(F):
        col = np.where(iv[:, x])[0]
        if len(col): put(o, x, col.max(), I[1] if x % 2 else I[2])
    # 금실 잎 자수: 밑단 위 두 줄
    for x in range(F):
        col = np.where(gr[:, x] & ~trim[:, x])[0]
        if len(col) == 0: continue
        for y in (col.max() - 1, col.max()):
            if y <= y0 + 3 or trim[y, x]: continue
            v = (x * 3 + y * 5) % 6
            if v == 0: put(o, x, y, A[2])
            elif v == 3: put(o, x, y, A[1])
            elif y == col.max(): put(o, x, y, G[1])
    return S

# ── 윗몸·팔 (화면 오른쪽을 봄, 빛은 왼쪽 위) ──
TORSO = {
    30: (30, '45454'),                                                # 흰 레이스 깃 (목 리본·보석은 이 크기에선 턱 밑에서 입처럼 보여서 뺌)
    31: (26, 'tuvv' + '34543' + 'vuut'),
    32: (24, 'stuuv' + 'v' + '34543' + 'v' + 'vuuts'),
    33: (23, 'ijcdcdcdcdcdcdcdcij'),
    34: (23, 'jihiihc45c43chhhihg'),
    35: (22, 'kjihjihb44b32bihgjihg'),
    36: (21, '45432ihhc33c22chhg'),
    37: (20, '345432' + 'K' + 'jkji' + 'cmc' + 'hijih' + 'K'),        # 허리 리본: 왼 고리 · 에메랄드 매듭 · 오른 고리
    38: (19, '2344321' + 'K' + 'ijih' + 'bfb' + 'ghihg' + 'K'),
    39: (19, '123321' + '.' + 'K' + 'hih' + 'K' + 'heh' + 'K' + 'hhg' + 'K'),
}
FRONT_ARM = {                                 # 지팡이를 쥔 앞팔 (드릴 머리 위에 그림)
    33: (39, 'ij'),
    34: (39, 'ihhhgyyx'),
    35: (39, 'jiihgxyyx'),
    36: (39, '45432wxw'),
    37: (39, '345432'),
    38: (39, '2344321'),
    39: (40, '123321'),
    40: (41, '1.1'),
}
BACK_HAND = {
    40: (20, 'wyyx'),
    41: (20, 'wxyw'),
    42: (21, 'wx'),
}
GRIP = (45, 35)                                # 지팡이를 쥔 자리
def tails(o, mask=None, y0=40, y1=46):
    """허리 리본 끈 두 가닥: 매듭에서 아래로 조금씩 벌어지며, 바깥쪽에 금테"""
    for y in range(y0, y1):
        d = (y - y0) // 2
        for side in (-1, 1):
            x = 32 + side * (1 + d)
            cs = [('h', 0), ('i', side), ('c' if (y - y0) % 2 else 'b', 2 * side)]
            if y == y1 - 1: cs = [('K', 0), ('K', side)]
            for ch, dx in cs:
                put(o, x + dx, y, PAL[ch])
                if mask is not None: mask[y, x + dx] = True
LEGS = {
    56: (25, 'wyx      xyw'),                 # 흰 스타킹 → 에메랄드 리본 → 발등 → 짙은 초록 굽 구두 (앞코가 오른쪽)
    57: (24, 'ijfji    ijfji'),
    58: (24, 'hbcbh    hbcbh'),
    59: (25, 'xyw      wyx'),
    60: (24, 'Kiij     Kiij'),
    61: (24, 'Kjihhg   Kjihhg'),
    62: (24, 'K hhgg   K hhgg'),
}

def draw(o, ref):
    """ref: 줄인 밑그림 몸 겹 → 몸 전체를 o에 찍고, 부위 표시를 돌려줌"""
    parts = {k: np.zeros((F, F), bool) for k in ('torso', 'arm', 'backhand', 'skirt', 'legs')}
    parts['skirt'] = skirt(o, ref)
    rows(o, TORSO, parts['torso'])
    tails(o, parts['skirt'])
    rows(o, BACK_HAND, parts['backhand'])
    rows(o, LEGS, parts['legs'])
    return parts

def front_arm(o, mask=None):
    rows(o, FRONT_ARM, mask)
