# 도박사 꼬마 도트 (64x64): GPT 그림(검은 실크해트+초록 장미, 긴 생머리 흑발, 초록 눈, 뾰족귀,
#  금테 검은 코트, 흰 주름 블라우스, 초록 리본·주름 치마, 검은 장갑·니삭스, 카드 부채)을
#  테이머·뱀파이어와 같은 꼬마 비율로 한 칸씩 다시 찍음. 부위(PART)를 같이 기록해 동작 만들 때 씀
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

F = 64
RING = (16, 10, 18)
PALS = {   # 어두움 → 밝음
    'hair': [(18, 16, 28), (32, 30, 46), (50, 50, 72), (86, 90, 122)],
    'hat': [(20, 18, 24), (36, 32, 40), (60, 56, 66), (96, 92, 104)],
    'coat': [(22, 18, 24), (38, 32, 40), (58, 50, 58), (84, 76, 84)],
    'gold': [(132, 96, 40), (200, 158, 70), (242, 212, 128), (255, 240, 190)],
    'green': [(20, 56, 32), (38, 98, 48), (74, 150, 66), (140, 206, 104)],
    'skin': [(206, 150, 146), (240, 200, 192), (254, 228, 220), (255, 244, 238)],
    'white': [(150, 150, 170), (206, 206, 222), (240, 240, 248), (255, 255, 255)],
    'leg': [(20, 18, 26), (36, 34, 48), (58, 56, 76), (88, 86, 110)],
    'card': [(170, 150, 118), (222, 208, 176), (246, 240, 222), (255, 252, 242)],
    'glove': [(20, 18, 24), (36, 32, 42), (56, 52, 64), (82, 78, 92)],
}
MATS = list(PALS)
MAT = np.full((F, F), -1, int)
PART = np.full((F, F), '', object)
im_m = Image.new('L', (F, F), 255)

def poly(pts, mat, part):
    m = Image.new('L', (F, F), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1, outline=1)
    k = np.array(m) > 0
    MAT[k] = MATS.index(mat); PART[k] = part
def ell(box, mat, part):
    m = Image.new('L', (F, F), 0)
    ImageDraw.Draw(m).ellipse(box, fill=1, outline=1)
    k = np.array(m) > 0
    MAT[k] = MATS.index(mat); PART[k] = part
def rect(x0, y0, x1, y1, mat, part):
    MAT[y0:y1 + 1, x0:x1 + 1] = MATS.index(mat); PART[y0:y1 + 1, x0:x1 + 1] = part

# ── 뒷머리: 등 뒤로 길게 곧게 떨어지는 흑발 (왼쪽으로 넘겨 허리 아래까지) ──
poly([(20, 14), (42, 14), (44, 22), (44, 32), (42, 40), (38, 44), (27, 46), (21, 51), (17, 53), (14, 50), (15, 40), (16, 28), (18, 18)], 'hair', 'hairb')
# ── 코트 자락 (뒤로 퍼지는 연미 + 초록 안감은 나중에 칠함) ──
poly([(20, 40), (25, 42), (24, 52), (19, 57), (14, 56), (16, 49)], 'coat', 'coatL')
poly([(39, 40), (44, 40), (48, 48), (50, 56), (45, 57), (40, 50)], 'coat', 'coatR')
# ── 다리: 검은 니삭스 + 굽 높은 구두 ──
poly([(28, 47), (31, 47), (31, 59), (28, 59)], 'leg', 'legL')
poly([(33, 47), (36, 47), (36, 59), (33, 59)], 'leg', 'legR')
rect(27, 60, 31, 61, 'coat', 'legL'); MAT[62, 28:32] = MATS.index('coat'); PART[62, 28:32] = 'legL'
rect(33, 60, 37, 61, 'coat', 'legR'); MAT[62, 33:37] = MATS.index('coat'); PART[62, 33:37] = 'legR'
rect(28, 47, 31, 48, 'skin', 'legL'); rect(33, 47, 36, 48, 'skin', 'legR')     # 치마와 니삭스 사이 맨살
# ── 초록 주름 치마 ──
poly([(27, 40), (37, 40), (40, 46), (38, 47), (26, 47), (24, 46)], 'green', 'torso')
# ── 몸통: 코트(어깨·소매 윗부분) + 가운데 흰 블라우스·검은 코르셋 ──
poly([(24, 29), (40, 29), (42, 33), (41, 41), (37, 42), (27, 42), (23, 41), (22, 33)], 'coat', 'torso')
poly([(29, 30), (35, 30), (36, 34), (35, 41), (29, 41), (28, 34)], 'white', 'torso')
poly([(29, 35), (35, 35), (35, 41), (29, 41)], 'coat', 'torso')
# ── 왼팔(뒤쪽, 화면 왼쪽): 넓은 소매가 늘어지고 흰 주름 소맷부리, 검은 장갑 ──
poly([(22, 31), (26, 32), (25, 40), (22, 43), (18, 42), (19, 36)], 'coat', 'armL')
poly([(18, 41), (23, 42), (23, 44), (18, 44)], 'white', 'armL')
ell((18, 44, 22, 47), 'glove', 'armL')
# ── 머리: 얼굴 ──
poly([(26, 16), (39, 16), (39, 23), (37, 27), (34, 29), (31, 29), (28, 27), (26, 23)], 'skin', 'head')
# 앞머리 (일자로 곧은 끝 + 가운데 갈라짐)
poly([(25, 14), (41, 14), (41, 19), (39, 19), (39, 21), (37, 19), (35, 20), (33, 18), (31, 20), (29, 19), (27, 21), (26, 20), (25, 22)], 'hair', 'head')
# 옆머리 (얼굴 양옆으로 곧게)
poly([(23, 15), (27, 16), (27, 28), (26, 33), (23, 34), (22, 26)], 'hair', 'head')
poly([(38, 16), (41, 16), (42, 24), (42, 33), (40, 36), (38, 30)], 'hair', 'head')
# 뾰족귀 (옆머리 밖으로 오른쪽 위로 삐죽)
poly([(40, 20), (46, 16), (44, 20), (41, 23)], 'skin', 'head')
# ── 실크해트 ──
poly([(25, 3), (37, 3), (36, 11), (26, 11)], 'hat', 'head')
ell((18, 10, 44, 15), 'hat', 'head')
rect(26, 8, 36, 10, 'green', 'head')                                  # 초록 띠
# 장미 (왼쪽) + 흰·초록 리본이 뒤로 늘어짐
poly([(22, 10), (24, 11), (20, 20), (18, 19)], 'white', 'head')
poly([(20, 11), (22, 12), (17, 21), (15, 20)], 'green', 'head')
ell((21, 6, 27, 12), 'green', 'head')
# ── 오른팔(화면 오른쪽): 카드 부채를 얼굴 높이로 들어 올림 ──
poly([(39, 30), (42, 29), (46, 26), (48, 28), (45, 33), (41, 35)], 'coat', 'hand')
poly([(45, 25), (48, 24), (49, 27), (47, 29)], 'white', 'hand')
ell((45, 21, 49, 25), 'glove', 'hand')
CARDS = [[(41, 15), (45, 13), (47, 21), (43, 23)], [(45, 11), (50, 11), (50, 20), (45, 20)], [(49, 13), (54, 15), (52, 22), (48, 21)]]
for c in CARDS: poly(c, 'card', 'hand')

# ── 칠하기: 왼쪽 위 빛, 오른쪽 아래 그늘 (같은 재질 경계 기준) ──
img = np.zeros((F, F, 4), np.uint8)
TONE = np.full((F, F), -1, int)
for k, mat in enumerate(MATS):
    m = MAT == k
    if not m.any(): continue
    # 같은 재질·같은 부위끼리 한 덩어리로 봄
    for part in set(PART[m]):
        mm = m & (PART == part)
        ul = mm & ~np.roll(np.roll(mm, 1, 0), 1, 1)        # 왼쪽 위가 비었음 = 빛
        dr = mm & ~np.roll(np.roll(mm, -1, 0), -1, 1)      # 오른쪽 아래가 비었음 = 그늘
        dr2 = mm & ~np.roll(np.roll(mm, -2, 0), -2, 1)
        t = np.where(mm, 1, -1)
        t[dr2] = 1; t[dr] = 0; t[ul & ~dr] = 2
        TONE[mm] = t[mm]
for k, mat in enumerate(MATS):
    m = MAT == k
    P = np.array(PALS[mat])
    img[m, :3] = P[TONE[m].clip(0, 3)]; img[m, 3] = 255

def put(x, y, c, part=None):
    if isinstance(c, str):
        mat, t = c.split(':'); c = PALS[mat][int(t)]
        if part is None and MAT[y, x] < 0: part = 'torso'
    img[y, x, :3] = c; img[y, x, 3] = 255
    if part: PART[y, x] = part

# 금테: 코트 앞섶·밑단·소맷부리 위, 코트 자락 가장자리
coat = MAT == MATS.index('coat')
YY_ = np.mgrid[0:F, 0:F][0]
inner = (MAT == MATS.index('white')) | (MAT == MATS.index('green'))
near = ndi.binary_dilation(MAT == MATS.index('white'), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & coat & (PART == 'torso') & (YY_ < 41)
for (y, x) in zip(*np.where(near)): put(x, y, 'gold:1')
for part in ('coatL', 'coatR'):
    m = coat & (PART == part)
    edge = m & ~ndi.binary_erosion(m, np.ones((3, 3)))
    low = edge & (np.mgrid[0:F, 0:F][0] >= 50)
    for (y, x) in zip(*np.where(low)): put(x, y, 'gold:1')
    # 초록 안감 한 줄 (밑단 바로 위)
    lin = m & ~edge & ndi.binary_dilation(low, np.ones((3, 3)))
    for (y, x) in zip(*np.where(lin)): put(x, y, 'green:1')
# 코르셋 금단추·사슬
for y in (36, 38, 40): put(32, y, 'gold:2')
for (x, y) in ((25, 34), (26, 35), (27, 36), (28, 37), (36, 37), (37, 36), (38, 35), (39, 34)): put(x, y, 'gold:1')
# 블라우스 주름 (흰 바탕에 그늘 점)
for (x, y) in ((30, 31), (33, 31), (31, 33), (34, 33)): put(x, y, 'white:1')
# 초록 나비 리본 (목)
for (x, y) in ((30, 29), (31, 29), (33, 29), (34, 29), (30, 30), (34, 30)): put(x, y, 'green:2', 'torso')
put(32, 29, 'green:3', 'torso'); put(32, 30, 'green:1', 'torso')
for (x, y) in ((31, 31), (33, 31), (31, 32), (33, 33)): put(x, y, 'green:1', 'torso')
# 치마 주름 (세로 진한 줄)
for x in (28, 31, 34, 37):
    for y in range(42, 47):
        if MAT[y, x] == MATS.index('green'): put(x, y, 'green:0')
for x in range(26, 39):
    if MAT[47, x] == MATS.index('green') or MAT[46, x] == MATS.index('green'): put(x, 46, 'green:3' if x % 2 else 'green:2')
# 니삭스 가터 금고리
put(29, 49, 'gold:2'); put(34, 49, 'gold:2')
# 구두 굽 반짝
put(28, 60, 'gold:1'); put(34, 60, 'gold:1')

# 머리카락: 곧게 떨어지는 결 (세로 밝은 줄 + 정수리 천사 고리)
hair = MAT == MATS.index('hair')
YY, XX = np.mgrid[0:F, 0:F]
for (y, x) in zip(*np.where(hair & (PART == 'hairb'))):
    if (x * 3 + (y // 9)) % 7 == 0 and 18 < y < 50: put(x, y, 'hair:2')
for (y, x) in zip(*np.where(hair & (PART == 'head') & (YY > 22))):
    if x in (24, 40) and y % 3 != 0: put(x, y, 'hair:2')
for x in range(27, 38):
    if x not in (30, 31, 34): put(x, 15, 'hair:3' if 29 <= x <= 35 else 'hair:2')
# 모자: 꼭대기 밝은 테, 챙 아래 그늘, 띠 위 금장식
for x in range(26, 37): put(x, 3, 'hat:3' if x < 31 else 'hat:2')
for x in range(20, 43): put(x, 14, 'hat:0') if MAT[14, x] == MATS.index('hat') else None
for (x, y) in ((33, 9), (34, 8), (34, 10), (35, 9)): put(x, y, 'gold:2')
put(34, 9, 'gold:3')
# 장미 꽃잎 소용돌이
for (x, y, t) in ((23, 8, 3), (24, 7, 2), (25, 8, 2), (25, 9, 1), (24, 10, 1), (23, 10, 2), (22, 9, 1), (24, 9, 0), (23, 9, 3)):
    put(x, y, PALS['green'][t])
# 얼굴: 초록 눈(오른쪽을 보는 꼬마 눈), 속눈썹, 입, 볼
EYE = {'lash': (24, 18, 30), 'g0': (22, 70, 40), 'g1': (54, 150, 70), 'g2': (150, 230, 120), 'w': (255, 255, 255)}
def eye(x0):
    for i in range(4): put(x0 + i, 21, EYE['lash'])
    put(x0 - 1, 21, EYE['lash']) if x0 < 32 else put(x0 + 4, 21, EYE['lash'])
    for i in range(3):
        put(x0 + i + (0 if x0 < 32 else 1), 22, EYE['g0'])
        put(x0 + i + (0 if x0 < 32 else 1), 23, EYE['g1'])
        put(x0 + i + (0 if x0 < 32 else 1), 24, EYE['g2'] if i == 1 else EYE['g1'])
    put(x0 + (0 if x0 < 32 else 1), 22, EYE['w'])
eye(28); eye(34)
put(33, 27, PALS['skin'][0]); put(34, 27, PALS['skin'][0])
put(29, 25, (246, 172, 172)); put(37, 25, (246, 172, 172))
# 카드: 한 장씩 뒤에서 앞으로 (각자 테두리) + 가운데 초록 무늬
for ci, c in enumerate(CARDS):
    mm = Image.new('L', (F, F), 0); ImageDraw.Draw(mm).polygon(c, fill=1, outline=1); mm = np.array(mm) > 0
    ed = mm & ~ndi.binary_erosion(mm, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    for (y, x) in zip(*np.where(mm)): put(x, y, PALS['card'][0] if ed[y, x] else PALS['card'][2 if ci == 1 else 1], 'hand')
    cy, cx = [int(round(v.mean())) for v in np.where(mm & ~ed)]
    if ci == 1:
        for (dx, dy, t) in ((0, -2, 2), (-1, -1, 2), (0, -1, 3), (1, -1, 2), (-1, 0, 1), (0, 0, 2), (1, 0, 1), (0, 1, 1)): put(cx + dx, cy + dy, PALS['green'][t])
        put(cx - 2, cy - 4, PALS['green'][1])
    else:
        put(cx, cy - 1, PALS['green'][2]); put(cx, cy, PALS['green'][1])
BASE = img.copy()
np.save('part.npy', PART.astype(str))
def ring(a):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = RING + (255,); return a
if __name__ == '__main__':
    Image.fromarray(BASE).save('base_noring.png')
    b = Image.new('RGBA', (F, F), (190, 190, 200, 255)); b.alpha_composite(Image.fromarray(ring(BASE)))
    b.resize((F * 6, F * 6), Image.NEAREST).save('base_x6.png')
    print('ok', (BASE[..., 3] > 0).sum())
