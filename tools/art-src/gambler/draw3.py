# 도박사 인게임 도트 3판: 2판(base2.py)의 비율·선 자세를 그대로 두고, GPT 그림의 옷차림을
# 부위별로 깔끔하게 다시 찍음 (재질마다 4단 음영 + 금테·버클·주름·머리 윤기 같은 잔손질)
#  - 실크해트(초록 띠·금 마름모 장식·왼쪽 초록 장미와 흰·초록 리본), 긴 검은 머리, 뾰족 귀, 초록 눈
#  - 흰 주름 블라우스 + 초록 리본 타이, 금 버클 코르셋, 금테 두른 검은 코트(안감 초록, 너덜한 자락)
#  - 초록·검정 겹치마, 금 가터의 검은 스타킹, 부츠, 오른손에 쥔 트럼프 카드
# 결과: base64c.npy(그림) · parts64c.npy(부위 이름: 동작 만들 때 씀)
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

F = 64
OUT = (16, 10, 18)
RAMP = {  # 그림자, 중간, 밝음, 하이라이트
    'hairb': [(14, 12, 22), (26, 24, 38), (42, 42, 62), (66, 70, 98)],
    'hair':  [(14, 12, 22), (28, 26, 40), (46, 46, 68), (78, 84, 116)],
    'coat':  [(18, 14, 24), (34, 30, 42), (54, 50, 66), (80, 76, 96)],
    'sleeve':[(18, 14, 24), (34, 30, 42), (54, 50, 66), (80, 76, 96)],
    'hat':   [(16, 12, 22), (30, 26, 38), (50, 46, 62), (84, 80, 104)],
    'vest':  [(20, 16, 26), (38, 32, 46), (58, 52, 70), (84, 78, 98)],
    'skirtk':[(18, 14, 24), (36, 32, 44), (56, 52, 68), (80, 76, 96)],
    'stock': [(14, 12, 20), (30, 26, 38), (50, 46, 62), (72, 68, 88)],
    'boot':  [(14, 12, 20), (34, 28, 34), (56, 48, 56), (90, 80, 86)],
    'glove': [(14, 12, 20), (30, 26, 38), (48, 44, 60), (70, 66, 86)],
    'lining':[(18, 52, 32), (34, 88, 48), (60, 134, 70), (110, 190, 100)],
    'skirtg':[(18, 52, 32), (36, 94, 50), (66, 142, 74), (120, 200, 104)],
    'band':  [(18, 52, 32), (40, 102, 54), (74, 156, 80), (140, 214, 116)],
    'rose':  [(18, 56, 32), (44, 112, 58), (84, 170, 86), (160, 226, 130)],
    'gold':  [(118, 84, 36), (184, 142, 62), (230, 196, 106), (252, 236, 170)],
    'white': [(150, 146, 162), (204, 202, 214), (236, 234, 242), (255, 255, 255)],
    'ribbon':[(150, 146, 162), (204, 202, 214), (236, 234, 242), (255, 255, 255)],
    'skin':  [(206, 150, 140), (238, 200, 184), (250, 224, 210), (255, 240, 230)],
}
ORDER = []
LAB = np.zeros((F, F), np.int16)
NAMES = ['']
PARTOF = {}   # 영역 → 동작용 부위
def region(name, part):
    NAMES.append(name); PARTOF[len(NAMES) - 1] = part; return len(NAMES) - 1
def poly(rid, pts):
    m = Image.new('L', (F, F), 0); ImageDraw.Draw(m).polygon(pts, fill=1, outline=1)
    LAB[np.array(m) > 0] = rid
def ell(rid, box):
    m = Image.new('L', (F, F), 0); ImageDraw.Draw(m).ellipse(box, fill=1, outline=1)
    LAB[np.array(m) > 0] = rid
def rect(rid, x0, y0, x1, y1):
    LAB[y0:y1 + 1, x0:x1 + 1] = rid
def px(rid, pts):
    for (x, y) in pts: LAB[y, x] = rid

# ── 뒤쪽부터 ──
R_HAIRB = region('hairb', 'hairb')
poly(R_HAIRB, [(26, 15), (23, 19), (21, 26), (19, 33), (18, 40), (17, 47), (18, 52), (20, 50), (21, 54), (23, 48), (25, 40), (27, 30)])
poly(R_HAIRB, [(38, 16), (41, 21), (42, 28), (41, 33), (39, 30)])
R_TAILL = region('coat', 'coatL'); R_TAILR = region('coat', 'coatR')
poly(R_TAILL, [(26, 33), (23, 40), (21, 47), (19, 54), (20, 58), (22, 56), (23, 60), (25, 57), (27, 60), (28, 55), (29, 44), (28, 35)])
poly(R_TAILR, [(38, 33), (40, 40), (43, 47), (46, 53), (46, 58), (44, 56), (43, 60), (41, 57), (39, 60), (37, 55), (36, 44), (37, 35)])
R_LINL = region('lining', 'coatL'); R_LINR = region('lining', 'coatR')
poly(R_LINL, [(28, 43), (26, 49), (24, 55), (25, 58), (27, 56), (28, 59), (29, 50)])
poly(R_LINR, [(36, 43), (38, 49), (40, 55), (40, 58), (38, 56), (37, 59), (36, 50)])
# 다리
R_LEGL = region('stock', 'legL'); R_LEGR = region('stock', 'legR')
rect(R_LEGL, 29, 47, 31, 58); rect(R_LEGR, 34, 47, 36, 58)
R_THL = region('skin', 'legL'); R_THR = region('skin', 'legR')
rect(R_THL, 29, 46, 31, 48); rect(R_THR, 34, 46, 36, 48)
R_BOOTL = region('boot', 'legL'); R_BOOTR = region('boot', 'legR')
rect(R_BOOTL, 28, 58, 31, 62); px(R_BOOTL, [(32, 61), (32, 62)])
rect(R_BOOTR, 34, 58, 37, 62); px(R_BOOTR, [(38, 61), (38, 62)])
# 치마 (초록 속치마 위에 검은 겉치마)
R_SKG = region('skirtg', 'torso')
poly(R_SKG, [(28, 40), (37, 40), (40, 45), (39, 46), (26, 46), (25, 45)])
R_SKK = region('skirtk', 'torso')
poly(R_SKK, [(28, 40), (37, 40), (39, 44), (37, 45), (35, 44), (33, 45), (31, 44), (29, 45), (26, 44)])
# 몸통: 코르셋 + 블라우스
R_VEST = region('vest', 'torso')
poly(R_VEST, [(28, 33), (37, 33), (37, 40), (28, 40)])
R_SHIRT = region('white', 'torso')
poly(R_SHIRT, [(28, 29), (37, 29), (37, 34), (28, 34)])
# 코트 앞판 (어깨~허리, 앞이 열림)
R_COATL = region('coat', 'torso'); R_COATR = region('coat', 'torso')
poly(R_COATL, [(24, 31), (27, 29), (30, 29), (29, 34), (29, 41), (28, 45), (26, 41), (25, 36)])
poly(R_COATR, [(41, 31), (38, 29), (35, 29), (36, 34), (36, 41), (37, 45), (39, 41), (40, 36)])
# 왼팔 (화면 왼쪽): 늘어뜨림
R_ARML = region('sleeve', 'armL')
poly(R_ARML, [(24, 31), (22, 35), (21, 40), (20, 43), (23, 44), (24, 40), (26, 35), (26, 32)])
R_CUFFL = region('white', 'armL')
poly(R_CUFFL, [(20, 43), (24, 43), (24, 44), (20, 45)])
R_GLOVEL = region('glove', 'armL')
poly(R_GLOVEL, [(20, 45), (23, 45), (23, 47), (21, 48), (20, 47)])
# 오른팔 (화면 오른쪽): 종 모양 소매, 손은 허리 옆에서 카드를 쥠
R_ARMR = region('sleeve', 'torso')
poly(R_ARMR, [(40, 31), (42, 34), (43, 37), (45, 40), (44, 41), (40, 41), (39, 37), (38, 33)])
R_CUFFR = region('white', 'torso')
poly(R_CUFFR, [(40, 40), (44, 40), (43, 42), (40, 42)])
# 머리: 얼굴 → 앞머리·옆머리 → 모자
R_FACE = region('skin', 'head')
poly(R_FACE, [(27, 17), (39, 17), (39, 23), (37, 26), (34, 28), (32, 28), (29, 26), (27, 23)])
R_EAR = region('skin', 'head')
px(R_EAR, [(26, 20), (25, 20), (24, 19), (26, 21), (25, 21), (26, 22)])
R_NECK = region('skin', 'head')
rect(R_NECK, 32, 27, 34, 28)
R_HAIR = region('hair', 'head')
ell(R_HAIR, (25, 11, 41, 22))
# 얼굴 위쪽을 앞머리로 덮고(삐죽삐죽), 아래는 얼굴로 되돌림
fm = np.zeros((F, F), bool)
mf = Image.new('L', (F, F), 0); ImageDraw.Draw(mf).polygon([(27, 17), (39, 17), (39, 23), (37, 26), (34, 28), (32, 28), (29, 26), (27, 23)], fill=1, outline=1)
fm = np.array(mf) > 0
BANG = {27: 23, 28: 20, 29: 19, 30: 20, 31: 18, 32: 19, 33: 20, 34: 19, 35: 18, 36: 19, 37: 20, 38: 21, 39: 24}
for x in range(26, 41):
    for y in range(16, 29):
        if fm[y, x] or LAB[y, x] == R_EAR:
            if y >= BANG.get(x, 99): LAB[y, x] = R_FACE if fm[y, x] else LAB[y, x]
            elif fm[y, x]: LAB[y, x] = R_HAIR
# 옆머리 (얼굴 양옆으로 가슴까지)
R_LOCKL = region('hair', 'head'); R_LOCKR = region('hair', 'head')
poly(R_LOCKL, [(26, 17), (28, 19), (28, 26), (28, 31), (27, 34), (26, 30), (25, 24)])
poly(R_LOCKR, [(39, 17), (40, 21), (40, 27), (39, 32), (38, 33), (38, 26), (38, 20)])
px(R_EAR, [(25, 20), (24, 20), (23, 19), (25, 21), (24, 21), (25, 22)])
# 모자
R_HAT = region('hat', 'head')
poly(R_HAT, [(27, 12), (27, 3), (29, 2), (37, 2), (38, 3), (38, 12)])
R_BRIM = region('hat', 'head')
poly(R_BRIM, [(20, 13), (23, 11), (42, 11), (45, 12), (44, 14), (40, 15), (25, 15), (21, 15)])
R_BAND = region('band', 'head')
rect(R_BAND, 27, 9, 38, 11)
R_RIBB = region('ribbon', 'head')
poly(R_RIBB, [(17, 8), (21, 6), (24, 8), (23, 11), (19, 12), (17, 11)])
poly(R_RIBB, [(19, 12), (16, 15), (18, 16), (22, 12)])
R_TAILG = region('band', 'head')
poly(R_TAILG, [(21, 13), (19, 17), (18, 22), (20, 21), (22, 15)])
R_ROSE = region('rose', 'head')
ell(R_ROSE, (22, 6, 28, 12))
# 오른손 (카드는 나중에 덧그림)
R_GLOVER = region('glove', 'hand')
poly(R_GLOVER, [(41, 42), (44, 42), (45, 43), (44, 44), (41, 44)])

def shade():
    img = np.zeros((F, F, 4), np.uint8)
    for rid in range(1, len(NAMES)):
        m = LAB == rid
        if not m.any(): continue
        r = RAMP[NAMES[rid]]
        ys, xs = np.where(m)
        for y, x in zip(ys, xs):
            def out(dx, dy):
                xx, yy = x + dx, y + dy
                return not (0 <= xx < F and 0 <= yy < F) or LAB[yy, xx] != rid
            up, lf, dn, rt = out(0, -1), out(-1, 0), out(0, 1), out(1, 0)
            c = r[1]
            if dn or rt: c = r[0]
            if up or lf: c = r[2]
            if up and lf: c = r[3]
            if (dn and rt): c = r[0]
            img[y, x, :3] = c; img[y, x, 3] = 255
    return img

def put(img, x, y, c):
    if 0 <= x < F and 0 <= y < F: img[y, x, :3] = c; img[y, x, 3] = 255
def line(img, pts, c):
    for (x, y) in pts: put(img, x, y, c)

G = RAMP['gold']; W = RAMP['white']; GR = RAMP['band']; HR = RAMP['hair']; K = RAMP['coat']
def details(img):
    # 모자: 위 테두리 윤기, 띠 위아래 금선, 금 마름모 장식과 늘어진 사슬
    line(img, [(x, 3) for x in range(28, 37)], RAMP['hat'][2])
    line(img, [(28, 4), (28, 5), (28, 6), (28, 7)], RAMP['hat'][3])
    line(img, [(x, 8) for x in range(27, 39)], G[1]); line(img, [(x, 12) for x in range(27, 39)], G[0])
    line(img, [(33, 9), (32, 10), (34, 10), (33, 11)], G[2]); put(img, 33, 10, (110, 220, 120))
    line(img, [(24, 13), (23, 14)], G[1])
    line(img, [(x, 12) for x in range(22, 27)] + [(x, 12) for x in range(39, 44)], RAMP['hat'][2])
    # 장미 겹꽃잎
    line(img, [(25, 8), (24, 9), (26, 9), (25, 10)], RAMP['rose'][0]); put(img, 25, 9, RAMP['rose'][3])
    put(img, 23, 8, RAMP['rose'][2]); put(img, 27, 10, RAMP['rose'][0])
    # 리본 접힌 선
    line(img, [(20, 8), (21, 9), (22, 10)], W[0])
    # 머리 윤기 (모자 아래 띠 모양)
    line(img, [(29, 16), (30, 16), (31, 17), (35, 16), (36, 16), (37, 17)], HR[3])
    line(img, [(27, 24), (27, 27), (39, 25), (39, 28)], HR[2])
    line(img, [(22, 30), (21, 35), (20, 41), (19, 46)], RAMP['hairb'][2])
    # 눈·볼·입
    for (x, y, c) in EYES: put(img, x, y, c)
    # 블라우스 주름과 초록 리본 타이 (금 장식)
    line(img, [(30, 30), (30, 32), (35, 30), (35, 32)], W[0]); line(img, [(29, 31), (36, 31)], W[2])
    line(img, [(31, 29), (32, 30), (34, 30), (35, 29), (31, 30), (35, 30)], GR[1])
    put(img, 33, 29, GR[2]); put(img, 33, 30, G[2]); line(img, [(32, 31), (34, 31), (32, 32), (34, 32)], GR[0])
    # 코르셋: 끈·금 버클 두 줄, 사슬
    line(img, [(x, 35) for x in range(29, 37)], G[0]); line(img, [(x, 38) for x in range(29, 37)], G[0])
    for (bx, by) in ((32, 35), (32, 38)):
        line(img, [(bx, by), (bx + 1, by)], G[2]); put(img, bx + 1, by - 1 if by == 38 else by + 1, G[1])
    line(img, [(29, 36), (30, 37), (31, 37), (33, 37), (34, 37), (35, 36)], G[1])
    # 코트 앞자락 금테 + 단추
    for (x, y) in ((29, 30), (29, 31), (29, 32), (29, 33), (29, 34), (29, 35), (29, 36), (29, 37), (29, 38), (29, 39), (29, 40), (28, 41), (28, 42), (28, 43), (27, 44)):
        put(img, x, y, G[1])
    for (x, y) in ((36, 30), (36, 31), (36, 32), (36, 33), (36, 34), (36, 35), (36, 36), (36, 37), (36, 38), (36, 39), (36, 40), (37, 41), (37, 42), (37, 43), (38, 44)):
        put(img, x, y, G[0])
    for (x, y) in ((26, 33), (26, 37), (39, 33), (39, 37)): put(img, x, y, G[2])
    # 어깨 장식 (금 사슬)
    line(img, [(24, 32), (25, 33), (26, 32)], G[1]); line(img, [(39, 32), (40, 33), (41, 32)], G[0])
    # 코트 자락 밑단 금테 (너덜한 끝)
    tails = np.isin(LAB, [R_TAILL, R_TAILR, R_LINL, R_LINR])
    for y in range(40, 63):
        for x in range(F):
            if tails[y, x] and (y + 1 >= F or not tails[y + 1, x]) and LAB[y + 1, x] not in (R_LEGL, R_LEGR, R_BOOTL, R_BOOTR):
                put(img, x, y, G[1] if (x + y) % 3 else G[2])
    # 자락 접힌 선
    line(img, [(23, 44), (22, 48), (21, 52)], K[0]); line(img, [(41, 44), (43, 49), (44, 53)], K[0])
    line(img, [(25, 42), (24, 46)], K[2]); line(img, [(39, 42), (40, 46)], K[2])
    # 소매: 금 소맷부리, 주름
    line(img, [(21, 42), (22, 42), (23, 42)], G[1]); line(img, [(41, 39), (42, 39), (43, 39), (44, 40)], G[0])
    line(img, [(23, 35), (22, 38)], K[2])
    line(img, [(21, 44), (23, 44)], W[2]); line(img, [(41, 41), (43, 41)], W[2])
    # 치마 주름 (초록 속치마 세로 줄 + 금 밑단), 겉치마 윤기
    for x in (27, 30, 33, 36, 39): put(img, x, 45, RAMP['skirtg'][0])
    for x in range(26, 40): put(img, x, 46, G[1] if x % 2 else G[2])
    line(img, [(29, 41), (31, 41), (33, 41), (35, 41)], RAMP['skirtk'][2])
    # 스타킹: 금 가터, 무릎 윤기 / 부츠: 금 버클
    for x0 in (29, 34):
        line(img, [(x0, 49), (x0 + 1, 49), (x0 + 2, 49)], G[1]); put(img, x0 + 1, 48, G[0])
        put(img, x0, 52, RAMP['stock'][2]); put(img, x0, 53, RAMP['stock'][2])
        put(img, x0 + 1, 59, G[2]); put(img, x0 + 2, 59, G[1])
        line(img, [(x0 - (1 if x0 == 29 else 0) + i, 58) for i in range(4)], RAMP['boot'][2])
    # 왼손 손가락 마디
    put(img, 21, 47, RAMP['glove'][2])
    return img

# 카드 세 장 (2판과 같은 자리)
from warp import EYES, GOLD_D, GOLD, GOLD_L, FACE, FACE_L, SUIT
CARDS2 = [[(39, 43), (42, 43), (41, 49), (38, 49)], [(43, 43), (46, 43), (47, 49), (44, 49)], [(41, 44), (44, 44), (44, 50), (41, 50)]]
def cards(img, hand):
    """늘어뜨린 손에 부채꼴로 쥔 카드 석 장: 뒤 두 장은 비스듬히, 가운데 한 장은 똑바로"""
    def card(x0, y0, w, h, slant, face, edge, hi, suit=None):
        for j in range(h):
            dx = (j * slant) // 3
            for i in range(w):
                x, y = x0 + i + dx, y0 + j
                e = i in (0, w - 1) or j in (0, h - 1)
                c = (hi if (i == 0 or j == 0) else edge) if e else face
                put(img, x, y, c); hand[y, x] = True
        if suit:
            cx, cy = x0 + w // 2 + ((h // 2) * slant) // 3, y0 + h // 2
            for (dx, dy, c) in suit: put(img, cx + dx, cy + dy, c)
    CF, CF2, CE, CEH = (240, 234, 216), (204, 194, 172), (64, 46, 40), (255, 250, 236)
    RED, BLK = (198, 40, 48), (30, 26, 36)
    card(40, 45, 4, 6, -1, CF2, CE, CEH, [(0, 0, BLK), (0, -1, BLK)])
    card(44, 45, 4, 6, 1, CF2, CE, CEH, [(0, 0, RED), (0, -1, RED)])
    #맨 앞: 스페이드 에이스
    card(42, 45, 4, 7, 0, CF, CE, CEH, [(0, -1, BLK), (-1, 0, BLK), (0, 0, BLK), (1, 0, BLK), (0, 1, BLK)])
    put(img, 43, 46, RED)
    # 카드를 감싼 장갑 손가락
    for (x, y) in ((42, 44), (43, 44), (44, 44), (43, 45)): put(img, x, y, RAMP['glove'][1]); hand[y, x] = True
    put(img, 42, 44, RAMP['glove'][2])

def build():
    img = shade()
    img = details(img)
    hand = LAB == R_GLOVER
    cards(img, hand)
    parts = np.full((F, F), '', object)
    for rid, p in PARTOF.items(): parts[LAB == rid] = p
    parts[hand] = 'hand'
    parts[img[..., 3] == 0] = ''
    return img, parts

def ring(a):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = OUT + (255,); return a

if __name__ == '__main__':
    img, parts = build()
    np.save('base64c.npy', img); np.save('parts64c.npy', parts.astype(str))
    bg = Image.new('RGBA', (F, F), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(img)))
    bg.resize((512, 512), Image.NEAREST).save('/tmp/d3_x8.png')
    print('ok')
