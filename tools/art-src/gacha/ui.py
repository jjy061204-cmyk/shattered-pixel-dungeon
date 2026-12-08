# 운명의 딜러 뽑기 창 그림: interfaces/gacha.png (256x256)
#  - 배너 5장 (160x80): 로열 카지노 / 골동품 경매 / 행운의 테이블 / 폭풍의 성 / 스팀펑크 공방  (테두리는 게임에서 그림)
#  - 카드 뒷면·앞면(3·4·5성), 카드 후광, 별, 칩, 화살표, 쪽 점, 이름표 리본, 둥근 후광
import math, random, sys
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/gacha/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(c1[i] + (c2[i]-c1[i])*t)) for i in range(3)) + (255,)

BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def bayer(x, y): return (BAYER[y%4][x%4] + 0.5) / 16.0

def ramp(colors, t, x, y):
    """여러 색 사이를 디더링으로 고름 (도트 느낌의 그라데이션)"""
    t = max(0.0, min(0.9999, t))
    n = len(colors) - 1
    f = t * n
    i = int(f); frac = f - i
    return colors[i+1] if frac > bayer(x, y) else colors[i]

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w, h), (0,0,0,0)); self.px = self.im.load()
    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            if len(c) == 4 and c[3] < 255:
                b = self.px[x, y]
                a = c[3] / 255.0
                self.px[x, y] = tuple(int(b[i]*(1-a) + c[i]*a) for i in range(3)) + (max(b[3], c[3]),)
            else:
                self.px[x, y] = c
    def get(self, x, y): return self.px[x, y]
    def sprite(self, rows, pal, ox, oy):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == '.' or ch == ' ': continue
                self.put(ox+i, oy+j, pal[ch])

# ---------- 작은 소품 ----------
CARD_S = ["kkkkkkk", "kWWWWWk", "kRWWWWk", "kWWRWWk", "kWRRRWk", "kWWRWWk", "kWWWWRk", "kWWWWWk", "kkkkkkk"]
CARD_SB = ["kkkkkkk", "kWWWWWk", "kKWWWWk", "kWWKWWk", "kWKKKWk", "kWWKWWk", "kWWWWKk", "kWWWWWk", "kkkkkkk"]
CARD_BACK_S = ["kkkkkkk", "kRRRRRk", "kRYRYRk", "kRRYRRk", "kRYRYRk", "kRRYRRk", "kRYRYRk", "kRRRRRk", "kkkkkkk"]
CHIP_S = [".kkkkk.", "kRWRWRk", "kWrrrWk", "kRrYrRk", "kWrrrWk", "kRWRWRk", ".kkkkk."]
COIN_S = [".kkk.", "kYYyk", "kYyyk", "kyyok", ".kkk."]
DICE_S = ["kkkkk", "kWWWk", "kWPWk", "kWWWk", "kkkkk"]
PAL_S = {'k': hexc('#1a1020'), 'W': hexc('#f4efe4'), 'R': hexc('#d8343e'), 'K': hexc('#2a2236'),
         'Y': hexc('#ffe27a'), 'y': hexc('#e0a830'), 'o': hexc('#a8701c'), 'r': hexc('#8e1c2a'), 'P': hexc('#2a2236')}

def rotated_sprite(cv, rows, pal, cx, cy, ang):
    """작은 그림을 기울여 찍음 (가장 가까운 점)"""
    h = len(rows); w = len(rows[0])
    ca, sa = math.cos(ang), math.sin(ang)
    R = int(math.hypot(w, h)) + 2
    for y in range(-R, R+1):
        for x in range(-R, R+1):
            sx = ca*x + sa*y + w/2.0
            sy = -sa*x + ca*y + h/2.0
            ix, iy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= ix < w and 0 <= iy < h:
                ch = rows[iy][ix]
                if ch not in '. ':
                    cv.put(cx + x, cy + y, pal[ch])

def sparkle(cv, x, y, c, big=False):
    cv.put(x, y, c)
    for d in ((1,0),(-1,0),(0,1),(0,-1)):
        cv.put(x+d[0], y+d[1], c[:3]+(170,))
    if big:
        for d in ((2,0),(-2,0),(0,2),(0,-2)):
            cv.put(x+d[0], y+d[1], c[:3]+(90,))

def glow(cv, cx, cy, r, col, strength=1.0):
    for y in range(int(cy-r-1), int(cy+r+2)):
        for x in range(int(cx-r-1), int(cx+r+2)):
            d = math.hypot(x-cx, y-cy) / r
            if d >= 1: continue
            a = (1-d)**1.6 * strength
            # 디더링으로 단계 나누기
            lv = int(a*5 + bayer(x, y)) / 5.0
            if lv <= 0: continue
            cv.put(x, y, col[:3] + (int(255*min(1, lv)),))

def rays(cv, cx, cy, n, c1, c2, rmin, rmax, x0=0, x1=None, phase=0.0):
    x1 = cv.w if x1 is None else x1
    for y in range(cv.h):
        for x in range(x0, x1):
            dx, dy = x-cx, y-cy
            d = math.hypot(dx, dy)
            if d < rmin or d > rmax: continue
            a = (math.atan2(dy, dx) + phase) % (2*math.pi)
            wedge = int(a / (2*math.pi) * n) % 2
            if wedge == 0:
                fade = 1 - (d - rmin) / (rmax - rmin)
                if fade * 0.9 > bayer(x, y) * 1.1:
                    cv.put(x, y, c1)

# ---------- 배너 ----------
W, H = 160, 80
FX, FY = 114, 40          # 픽업 아이템 자리 (게임 코드와 같아야 함)

def banner_casino():
    cv = Canvas(W, H)
    # 픽업 자리를 비추는 스포트라이트처럼: 가운데가 밝은 자홍, 바깥은 짙은 와인색
    pal = [hexc('#12040c'), hexc('#1e0814'), hexc('#2c0c20'), hexc('#3c102c'), hexc('#4e163a'), hexc('#621c4a'), hexc('#76245a')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.85, (y - FY) * 1.2) / 115.0
            t = 0.95 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    rays(cv, FX, FY, 24, hexc('#8a3070'), None, 12, 92, x0=44)
    rays(cv, FX, FY, 24, hexc('#a8428a'), None, 12, 46, x0=60)
    glow(cv, FX, FY, 32, hexc('#ffc870'), 0.7)
    glow(cv, FX, FY, 17, hexc('#fff2c8'), 0.85)
    # 붉은 벨벳 휘장 (위)
    for x in range(W):
        sag = int(3 + 2.5 * abs(math.sin(x / 160.0 * math.pi * 4)))
        for y in range(sag):
            c = hexc('#8a1428') if y < sag - 1 else hexc('#c8283c')
            if (x // 10) % 2 == 0 and y < sag - 1: c = hexc('#6e0e20')
            cv.put(x, y, c)
        cv.put(x, sag, hexc('#f0c04a') if x % 3 else hexc('#a8781e'))
    # 받침대: 금테를 두른 보랏빛 원반
    for x in range(FX - 21, FX + 22):
        for y in range(FY + 14, FY + 26):
            d = ((x - FX) / 21.0) ** 2 + ((y - (FY + 19)) / 5.0) ** 2
            if d > 1: continue
            top = ((x - FX) / 19.0) ** 2 + ((y - (FY + 18)) / 3.4) ** 2 <= 1
            c = hexc('#7a3a94') if top else hexc('#3a1450')
            if top and y < FY + 17: c = hexc('#9a52b0')
            cv.put(x, y, c)
            if not top and d > 0.72: cv.put(x, y, hexc('#f0c04a') if y < FY + 21 else hexc('#a8781e'))
    # 흩어진 카드·금화 (왼쪽 글자 자리는 비움)
    for (cx, cy, rows) in [(146, 10, CARD_S), (80, 60, CARD_BACK_S), (149, 58, CARD_SB), (90, 9, CARD_S)]:
        cv.sprite(rows, PAL_S, cx - 3, cy - 4)
    for (cx, cy) in [(96, 26), (138, 30), (100, 62), (131, 12), (72, 40), (154, 40)]:
        cv.sprite(COIN_S, PAL_S, cx - 2, cy - 2)
    for (cx, cy, b) in [(104, 14, True), (128, 62, False), (145, 46, True), (86, 44, False), (122, 22, False), (66, 22, False), (156, 24, False), (76, 72, False)]:
        sparkle(cv, cx, cy, hexc('#fff6c8'), b)
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#0a0208'), 0.3))
    return cv.im

def banner_auction():
    cv = Canvas(W, H)
    bg = [hexc('#06101c'), hexc('#0a1a2a'), hexc('#0e2638'), hexc('#123448'), hexc('#184458')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x-FX)*0.8, y-FY) / 110
            cv.put(x, y, ramp(bg, 0.85 - d, x, y))
    # 아치형 진열창
    ax0, ax1, atop, abot = FX-21, FX+21, 6, 66
    r = 21
    for y in range(atop, abot):
        for x in range(ax0, ax1+1):
            if y < atop + r:
                if math.hypot(x-FX, y-(atop+r)) > r: continue
            inside = True
            t = (y - atop) / (abot - atop)
            c = ramp([hexc('#1e5a6a'), hexc('#2a7080'), hexc('#3a8a98'), hexc('#58a8b0')], 0.9 - t*0.7 + 0.15*(1-abs(x-FX)/21), x, y)
            cv.put(x, y, c)
    # 진열창 안 빛줄기 (위에서 아래로)
    for y in range(atop, abot):
        for x in range(ax0, ax1+1):
            if y < atop + r and math.hypot(x-FX, y-(atop+r)) > r: continue
            for bx in (FX-9, FX, FX+9):
                if abs((x - bx) - (y-atop)*0.15) < 2.2 and (1-(y-atop)/60.0) > bayer(x, y):
                    cv.put(x, y, hexc('#8ad8d8', 120))
    # 금테 아치
    for y in range(atop-2, abot+1):
        for x in range(ax0-3, ax1+4):
            if y < atop + r:
                d = math.hypot(x-FX, y-(atop+r))
                ring = r <= d < r+2.6
            else:
                ring = (ax0-3 <= x < ax0) or (ax1 < x <= ax1+3)
            if ring:
                lt = (x < FX and y < atop + r) or x < ax0
                cv.put(x, y, hexc('#f4d27a') if lt else hexc('#b88a2a'))
    glow(cv, FX, FY, 26, hexc('#b8f4ff'), 0.6)
    glow(cv, FX, FY, 13, hexc('#f0ffff'), 0.7)
    # 대리석 받침대
    for y in range(FY+14, H):
        for x in range(FX-14, FX+15):
            edge = y < FY+17
            if edge and abs(x-FX) > 14: continue
            if not edge and abs(x-FX) > 10: continue
            c = hexc('#e8e4dc') if (x < FX-4) else (hexc('#c8c2b8') if x < FX+6 else hexc('#9a948a'))
            if edge: c = hexc('#f6f2ea') if y == FY+14 else hexc('#b8b2a6')
            cv.put(x, y, c)
    # 붉은 휘장 (양옆)
    for side in (0, 1):
        for y in range(H):
            wv = 9 + int(2*math.sin(y/7.0 + side*2))
            for i in range(wv):
                x = i if side == 0 else W-1-i
                fold = (i + int(y/12)) % 4
                c = [hexc('#5a0a1a'), hexc('#7a1024'), hexc('#a01830'), hexc('#7a1024')][fold]
                cv.put(x, y, c)
            xe = wv if side == 0 else W-1-wv
            cv.put(xe, y, hexc('#d8a84a') if y % 4 else hexc('#8a6018'))
    # 먼지 반짝임
    for (cx, cy, b) in [(80, 18, True), (98, 64, False), (138, 14, True), (146, 52, False), (70, 52, False), (128, 72, False), (90, 30, False)]:
        sparkle(cv, cx, cy, hexc('#d8ffff'), b)
    for y in range(H):
        for x in range(10, 70):
            k = (1 - (x-10)/60.0) * 0.3
            if k > bayer(x, y) * 0.7:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#020810'), 0.35))
    return cv.im

def banner_table():
    cv = Canvas(W, H)
    felt = [hexc('#06200f'), hexc('#0b3018'), hexc('#104222'), hexc('#16562c'), hexc('#1e6a36')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x-FX)*0.7, (y-FY)*1.1) / 95
            c = ramp(felt, 0.95 - d, x, y)
            # 펠트 결
            if (x*7 + y*13) % 29 == 0: c = mix(c, hexc('#000000'), 0.25)
            cv.put(x, y, c)
    # 테이블 가장자리 (아래 곡선 나무 + 금 줄)
    for x in range(W):
        yb = int(70 + 7*((x-FX)/90.0)**2)
        for y in range(yb, H):
            c = hexc('#5a2e16') if y > yb+2 else hexc('#7a4220')
            if (x + y*3) % 11 == 0: c = hexc('#4a2410')
            cv.put(x, y, c)
        cv.put(x, yb-1, hexc('#f0c04a')); cv.put(x, yb-2, hexc('#a8781e'))
    # 딜러 반원 줄 (펠트 위 금 곡선)
    for x in range(60, W):
        y = int(FY + 26 - 10*math.cos((x-FX)/60.0))
        if 0 <= y < H: cv.put(x, y, hexc('#c8a040', 200))
    glow(cv, FX, FY+2, 34, hexc('#fff0b0'), 0.55)
    # 칩 더미 (오른쪽 아래)
    def stack(x0, ybot, n, c1, c2):
        for i in range(n):
            y = ybot - i*2
            for xx in range(x0, x0+9):
                cv.put(xx, y, c1 if (xx - x0) not in (2, 6) else hexc('#f4efe4'))
                cv.put(xx, y+1, c2)
            cv.put(x0-1, y, hexc('#10080a')); cv.put(x0+9, y, hexc('#10080a'))
            cv.put(x0-1, y+1, hexc('#10080a')); cv.put(x0+9, y+1, hexc('#10080a'))
        for xx in range(x0, x0+9): cv.put(xx, ybot - n*2 + 1, hexc('#10080a'))
    stack(140, 66, 6, hexc('#d8343e'), hexc('#8e1c2a'))
    stack(150, 68, 4, hexc('#3c6cd8'), hexc('#1c3c8a'))
    stack(84, 66, 3, hexc('#3a3446'), hexc('#1a1622'))
    stack(132, 70, 2, hexc('#e8c040'), hexc('#9a7018'))
    # 부채꼴 카드와 주사위
    cv.sprite(CARD_S, PAL_S, 74, 17)
    cv.sprite(CARD_SB, PAL_S, 79, 15)
    cv.sprite(CARD_S, PAL_S, 84, 17)
    cv.sprite(DICE_S, PAL_S, 150, 16)
    cv.sprite(DICE_S, PAL_S, 144, 22)
    for (cx, cy, b) in [(100, 12, True), (126, 16, False), (104, 62, False), (156, 40, True), (70, 44, False)]:
        sparkle(cv, cx, cy, hexc('#fff6c8'), b)
    for y in range(H):
        for x in range(0, 70):
            k = (1 - x/70.0) * 0.3
            if k > bayer(x, y) * 0.7:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#020a04'), 0.35))
    return cv.im

def banner_roulette():
    """황금 룰렛: 호박빛 바탕에 커다란 룰렛판이 픽업 아이템 뒤에서 빛남"""
    cv = Canvas(W, H)
    pal = [hexc('#140a02'), hexc('#24120a'), hexc('#3a1e0c'), hexc('#542c10'), hexc('#6e3c14'), hexc('#8a521c'), hexc('#a86a24')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.85, (y - FY) * 1.15) / 112.0
            t = 0.95 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    rays(cv, FX, FY, 20, hexc('#b8782c'), None, 36, 90, x0=48)
    # 룰렛판: 금 테 · 칸 37개(초록 0 하나) · 안쪽 금 고리 · 나무 원뿔과 바퀴살
    R0, R1, R2, R3 = 35.5, 33.0, 25.5, 23.0
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - FX, y - FY)
            if d > R0: continue
            ang = (math.degrees(math.atan2(y - FY, x - FX)) + 90 + 4) % 360
            if d > R1:
                c = hexc('#f4d27a') if (ang < 180) else hexc('#b8862a')
                if int(ang / 10) % 3 == 0: c = hexc('#fff0b0')
            elif d > R2:
                pocket = int(ang / (360 / 37.0))
                if pocket == 0: c = hexc('#22a046')
                elif pocket % 2: c = hexc('#c82838')
                else: c = hexc('#221a26')
                # 칸 사이 금 줄
                if (ang % (360 / 37.0)) < 1.4: c = hexc('#d8a84a')
                if d > R1 - 1.2: c = mix(c, hexc('#000000'), 0.35)
            elif d > R3:
                c = hexc('#e8c060')
            else:
                spoke = min(abs(((ang + 22.5) % 45) - 22.5), 99) < 4
                c = ramp([hexc('#4a2a12'), hexc('#6e4220'), hexc('#8a5a2a'), hexc('#a8743a')], 0.9 - d / 30.0, x, y)
                if spoke and d > 8: c = hexc('#e8c060')
            cv.put(x, y, c)
    glow(cv, FX, FY, 24, hexc('#fff0b0'), 0.7)
    # 굴러가는 공 (흰 공)
    for (bx, by) in [(FX + 20, FY - 21)]:
        cv.sprite([".WW.", "WWWs", "WWss", ".ss."], {'W': hexc('#ffffff'), 's': hexc('#c8c2d0')}, bx - 2, by - 2)
    # 흩날리는 칩·금화
    for (cx, cy) in [(70, 18), (78, 66), (150, 10), (152, 70), (62, 46)]:
        cv.sprite(COIN_S, PAL_S, cx - 2, cy - 2)
    cv.sprite(CHIP_S, PAL_S, 140, 60)
    cv.sprite(CHIP_S, PAL_S, 76, 30)
    for (cx, cy, b) in [(92, 8, True), (138, 6, False), (154, 46, True), (84, 52, False), (66, 10, False), (100, 74, False)]:
        sparkle(cv, cx, cy, hexc('#fff6c8'), b)
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#0a0402'), 0.3))
    return cv.im

def banner_lounge():
    """VIP 라운지: 남보라 밤빛, 아르데코 금빛 부채무늬, 보랏빛 조명, 벨벳 줄"""
    cv = Canvas(W, H)
    pal = [hexc('#05040e'), hexc('#0a0818'), hexc('#120e26'), hexc('#1c1436'), hexc('#281a48'), hexc('#36225a')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.9, (y - FY) * 1.1) / 110.0
            t = 0.95 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    # 아르데코 부채: 받침 가운데(아래)에서 위로 퍼지는 금 줄과 동심 호
    ox, oy = FX, FY + 30
    for y in range(H):
        for x in range(40, W):
            dx, dy = x - ox, y - oy
            if dy > 0: continue
            d = math.hypot(dx, dy)
            if d < 10 or d > 58: continue
            ang = math.degrees(math.atan2(-dy, dx))       # 0~180
            line = (ang % 12) < 1.3
            arc = any(abs(d - r) < 0.6 for r in (24, 36, 48))
            if line or arc:
                fade = 1 - (d - 10) / 50.0
                # 가까운 곳은 또렷하게, 먼 곳만 점점이 흐려짐
                if d < 44 or fade > bayer(x, y) * 0.9:
                    cv.put(x, y, hexc('#e0b050') if arc else hexc('#a8782c'))
    glow(cv, FX, FY, 30, hexc('#c88cff'), 0.55)
    glow(cv, FX, FY, 15, hexc('#f4e0ff'), 0.75)
    # 위에서 내려오는 보랏빛 조명 두 줄기
    for (sx, tx) in [(92, 104), (138, 124)]:
        for y in range(0, 60):
            cx = sx + (tx - sx) * y / 60.0
            w = 2 + y * 0.18
            for x in range(int(cx - w), int(cx + w) + 1):
                if 0.35 * (1 - y / 70.0) > bayer(x, y) * 0.9:
                    cv.put(x, y, hexc('#b48cff', 110))
    # 받침: 검은 대리석 단 + 금테
    for y in range(FY + 16, FY + 24):
        for x in range(FX - 20, FX + 21):
            edge = y == FY + 16
            c = hexc('#f0c64a') if edge else (hexc('#2a2238') if (x + y) % 7 else hexc('#3a3050'))
            cv.put(x, y, c)
    # 벨벳 줄과 금 기둥 (아래)
    for px in (72, 152):
        for y in range(56, 76):
            cv.put(px, y, hexc('#f0c64a')); cv.put(px + 1, y, hexc('#a8781e'))
        for (dx, dy) in [(-1, 55), (0, 54), (1, 54), (2, 55)]:
            cv.put(px + dx, dy, hexc('#ffe27a'))
    for x in range(74, 152):
        t = (x - 74) / 78.0
        y = int(60 + 8 * math.sin(t * math.pi))
        cv.put(x, y, hexc('#a01830')); cv.put(x, y + 1, hexc('#6a0e20'))
    for (cx, cy, b) in [(96, 10, True), (132, 6, False), (150, 24, True), (86, 34, False), (68, 14, False), (124, 72, False)]:
        sparkle(cv, cx, cy, hexc('#f0e0ff'), b)
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#020108'), 0.3))
    return cv.im


def _noise(x, y, s=1.0):
    """정해진 값으로 나오는 부드러운 잡음 (구름·연기 무늬)"""
    v = (math.sin(x * 0.11 * s + y * 0.07 * s) + math.sin(x * 0.051 * s - y * 0.13 * s + 1.7)
         + math.sin((x + y) * 0.031 * s + 4.1) + 0.5 * math.sin(x * 0.23 * s + y * 0.19 * s))
    return v / 3.5

def banner_storm():
    """폭풍의 성: 먹구름 낀 남보라 밤하늘, 오른쪽 벼랑 위 고딕 성(불 켜진 창), 픽업 뒤로 내리꽂는 벼락, 비, 까마귀"""
    cv = Canvas(W, H)
    sky = [hexc('#05040c'), hexc('#0a0918'), hexc('#121228'), hexc('#1c1c3a'), hexc('#28284e'), hexc('#363864')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.8, (y - FY) * 1.2) / 115.0
            t = 0.85 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            # 먹구름: 위쪽에 짙은 구름 띠
            n = _noise(x, y * 1.6)
            if y < 34 and n > 0.15: t -= 0.18 * (1 - y / 34.0)
            if y < 30 and n > 0.45: t += 0.12
            cv.put(x, y, ramp(sky, t, x, y))
    # 비: 기울어진 가는 줄
    for i in range(70):
        x0 = (i * 37 + 11) % 175; y0 = (i * 53 + 7) % 90 - 10; ln = 3 + i % 3
        for k in range(ln):
            cv.put(x0 - k // 2, y0 + k, hexc('#8090c8', 90))
    # 벼락: 위에서 픽업 뒤로 지그재그
    bolt = [(104, -1), (100, 10), (106, 16), (99, 28), (107, 34), (102, 44), (110, 56)]
    for (a, b) in zip(bolt, bolt[1:]):
        steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for k in range(steps + 1):
            x = int(round(a[0] + (b[0] - a[0]) * k / steps)); y = int(round(a[1] + (b[1] - a[1]) * k / steps))
            for dx in (-2, -1, 1, 2):
                cv.put(x + dx, y, hexc('#6cb4ff', 140 if abs(dx) == 1 else 60))
            cv.put(x, y, hexc('#ffffff'))
    glow(cv, 104, 20, 22, hexc('#9fc8ff'), 0.35)
    # 벼랑과 성 (실루엣, 왼쪽 가장자리만 번갯빛)
    sil = hexc('#0b0a16'); rim = hexc('#5a6aa8'); win = hexc('#ffd070')
    def solid(x, y):
        # 벼랑
        if y > 62 - (x - 118) * 0.18 and x >= 118: return True
        if y > 70 - (x - 100) * 0.4 and 100 <= x < 118: return True
        # 성벽
        if 124 <= x <= 160 and y >= 40: return (y > 40 or (x % 4) < 2)
        # 탑 셋 (가운데가 가장 높음)
        for (cx, top, w) in ((130, 26, 4), (146, 12, 5), (157, 22, 4)):
            if cx - w <= x <= cx + w and y >= top:
                if y == top and (x - cx + w) % 3 == 2: return False   # 성가퀴
                return True
            # 뾰족 지붕
            if abs(x - cx) <= (y - (top - 9)) * w / 9.0 and top - 9 <= y < top: return True
        return False
    for y in range(H):
        for x in range(96, W):
            if solid(x, y):
                c = sil
                if not solid(x - 1, y) or not solid(x, y - 1): c = rim
                cv.put(x, y, c)
    for (wx, wy) in ((130, 32), (146, 20), (146, 28), (157, 30), (138, 48), (151, 46), (130, 50)):
        cv.put(wx, wy, win); cv.put(wx, wy + 1, hexc('#c88a30'))
    # 픽업 뒤 차가운 빛
    glow(cv, FX, FY, 28, hexc('#9fc8ff'), 0.55)
    glow(cv, FX, FY, 13, hexc('#eaf6ff'), 0.7)
    # 까마귀
    for (rx, ry) in ((76, 14), (84, 9), (150, 4), (68, 24)):
        for (dx, dy) in ((-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)):
            cv.put(rx + dx, ry + dy, hexc('#05040a'))
    for (cx, cy, b) in [(88, 30, False), (124, 8, True), (70, 50, False), (92, 66, False)]:
        sparkle(cv, cx, cy, hexc('#cfe6ff'), b)
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#020208'), 0.3))
    return cv.im

def gear(cv, cx, cy, R, teeth, c_light, c_mid, c_dark, hole, spokes=6, rot=0.0):
    for y in range(int(cy - R - 2), int(cy + R + 3)):
        for x in range(int(cx - R - 2), int(cx + R + 3)):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) + rot) % (2 * math.pi)
            tooth = int(a / (2 * math.pi) * teeth * 2) % 2 == 0
            outer = R if tooth else R - max(2, R * 0.12)
            if d > outer: continue
            inner = R * 0.72
            if d < R * 0.18:
                c = c_dark
            elif d < R * 0.28:
                c = c_mid
            elif d < inner:
                sp = (a * spokes / (2 * math.pi)) % 1.0
                if abs(sp - 0.5) < 0.16 or d < R * 0.34 or d > inner - 1.5:
                    c = c_mid
                else:
                    c = hole
                    cv.put(x, y, c); continue
            else:
                c = c_mid
            # 빛은 위 왼쪽에서
            lit = (-dx - dy) / (R * 1.4)
            if c is c_mid and lit > 0.25 - bayer(x, y) * 0.3: c = c_light
            if c is c_mid and lit < -0.45 + bayer(x, y) * 0.3: c = c_dark
            cv.put(x, y, c)

def banner_steam():
    """스팀펑크 공방: 세피아빛 공방, 픽업 뒤에서 도는 커다란 황동 톱니바퀴, 구리 관과 밸브, 압력계, 피어오르는 증기"""
    cv = Canvas(W, H)
    pal = [hexc('#0e0804'), hexc('#1a0f08'), hexc('#2a180c'), hexc('#3e2412'), hexc('#563218'), hexc('#70441e')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.85, (y - FY) * 1.15) / 110.0
            t = 0.9 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    # 뒤쪽 벽의 리벳 판 줄
    for y in range(0, H, 16):
        for x in range(60, W):
            if (x + y) % 2 == 0: cv.put(x, y, hexc('#2a1a0c', 160))
        for x in range(64, W, 10): cv.put(x, y + 3, hexc('#6e4820', 140))
    # 톱니바퀴들
    gear(cv, FX + 34, FY - 28, 15, 12, hexc('#c8904a'), hexc('#8a5a26'), hexc('#4a2c10'), hexc('#24140a'), 5, 0.3)
    gear(cv, FX - 36, FY + 28, 13, 10, hexc('#c8904a'), hexc('#8a5a26'), hexc('#4a2c10'), hexc('#24140a'), 5, 0.1)
    gear(cv, FX, FY, 31, 16, hexc('#f0c870'), hexc('#b88a3c'), hexc('#6a4618'), hexc('#2a180a'), 6, 0.0)
    glow(cv, FX, FY, 26, hexc('#ffd890'), 0.6)
    glow(cv, FX, FY, 12, hexc('#fff4d8'), 0.7)
    # 아래 구리 관 (마디·리벳), 오른쪽으로 올라가는 관과 밸브
    for x in range(56, W):
        for k, c in enumerate(('#f0a060', '#c86a32', '#a04e22', '#6c3216')):
            cv.put(x, 70 + k, hexc(c))
        if x % 22 == 0:
            for k in range(-1, 6): cv.put(x, 69 + k, hexc('#5a2a10')); cv.put(x + 1, 69 + k, hexc('#e08a4c'))
    for y in range(20, 70):
        for k, c in enumerate(('#f0a060', '#c86a32', '#a04e22', '#6c3216')):
            cv.put(152 + k, y, hexc(c))
    for (vx, vy) in ((154, 44),):
        for y in range(vy - 4, vy + 5):
            for x in range(vx - 4, vx + 5):
                d = math.hypot(x - vx, y - vy)
                if 3 <= d <= 4.3 or (abs(x - vx) < 1 or abs(y - vy) < 1) and d < 4: cv.put(x, y, hexc('#d83a2a') if d > 2.5 else hexc('#8a1c14'))
    # 압력계 (위 오른쪽)
    gx, gy = 140, 12
    for y in range(gy - 8, gy + 9):
        for x in range(gx - 8, gx + 9):
            d = math.hypot(x - gx, y - gy)
            if d <= 8:
                c = hexc('#c89040') if d > 6.5 else hexc('#f4ead0')
                if 5 < d <= 6.5 and int(math.degrees(math.atan2(y - gy, x - gx)) + 360) % 30 < 8: c = hexc('#3a2a1a')
                cv.put(x, y, c)
    for k in range(6):
        cv.put(gx + int(round(k * 0.8)), gy - int(round(k * 0.6)), hexc('#c02020'))
    cv.put(gx, gy, hexc('#2a1a0c'))
    # 증기
    for (sx, sy, r) in ((74, 62, 9), (84, 58, 7), (96, 64, 6), (150, 26, 6), (144, 30, 5), (128, 70, 6)):
        for y in range(sy - r, sy + r + 1):
            for x in range(sx - r, sx + r + 1):
                d = math.hypot(x - sx, (y - sy) * 1.3) / r
                if d < 1 and (1 - d) * 0.9 + _noise(x * 3, y * 3) * 0.3 > bayer(x, y) * 0.9:
                    cv.put(x, y, hexc('#f4f0e8', 150 if d < 0.6 else 90))
    for (cx, cy, b) in [(86, 12, True), (120, 74, False), (70, 36, False), (100, 6, False)]:
        sparkle(cv, cx, cy, hexc('#fff0c8'), b)
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, hexc('#060302'), 0.3))
    return cv.im

# ---------- 카드 ----------
CW, CH = 22, 30
def card_base(border, inner, body, corner=True):
    cv = Canvas(CW, CH)
    for y in range(CH):
        for x in range(CW):
            edge = x == 0 or y == 0 or x == CW-1 or y == CH-1
            if corner and (x in (0, CW-1)) and (y in (0, CH-1)): continue
            if edge: cv.put(x, y, hexc('#140c18')); continue
            b1 = x == 1 or y == 1 or x == CW-2 or y == CH-2
            if b1: cv.put(x, y, border); continue
            b2 = x == 2 or y == 2 or x == CW-3 or y == CH-3
            if b2: cv.put(x, y, inner); continue
            cv.put(x, y, body(x, y))
    return cv

def card_back():
    cv = card_base(hexc('#f0c04a'), hexc('#8a6018'), lambda x, y: hexc('#1e1a44') if ((x + y) % 4 == 0 or (x - y) % 4 == 0) else hexc('#2a2660'))
    # 가운데 금빛 마름모와 별
    cx, cy = 11, 15
    for y in range(CH):
        for x in range(CW):
            d = abs(x - cx + 0.5) + abs(y - cy + 0.5)
            if d <= 6.5 and 3 <= x <= CW-4 and 3 <= y <= CH-4:
                cv.put(x, y, hexc('#3a3480') if d <= 5.5 else hexc('#f0c04a'))
    for (x, y) in [(10, 12), (10, 13), (9, 14), (10, 14), (11, 14), (8, 15), (9, 15), (10, 15), (11, 15), (12, 15), (9, 16), (10, 16), (11, 16), (9, 17), (11, 17)]:
        cv.put(x+0.5, y, hexc('#ffe27a'))
    # 모서리 장식
    for (x, y) in [(4, 4), (CW-5, 4), (4, CH-5), (CW-5, CH-5)]:
        cv.put(x, y, hexc('#f0c04a'))
    return cv.im

def card_face(stars):
    col = {3: ('#5aa8f0', '#2a5a9a', '#14284a'), 4: ('#c88cff', '#6a38a8', '#2a1448'), 5: ('#ffe27a', '#c8901e', '#4a2c08')}[stars]
    border, inner, deep = hexc(col[0]), hexc(col[1]), hexc(col[2])
    def body(x, y):
        if y >= 21: return deep          # 별 띠
        # 아이템 자리: 크림색 바탕에 위쪽이 살짝 밝게
        return hexc('#fbf6ea') if y < 11 else hexc('#f2ead8')
    cv = card_base(border, inner, body)
    for x in range(3, CW-3): cv.put(x, 20, inner)
    if stars == 5:
        # 5성: 금빛 반짝이 모서리
        for (x, y) in [(3, 3), (CW-4, 3), (4, 3), (3, 4), (CW-5, 3), (CW-4, 4)]:
            cv.put(x, y, hexc('#ffe27a'))
    if stars == 4:
        for (x, y) in [(3, 3), (CW-4, 3)]:
            cv.put(x, y, hexc('#d8b0ff'))
    return cv.im

RAINBOW = ['#ff5a6a', '#ffa84a', '#ffe85a', '#6ae07a', '#5ab4ff', '#a07aff', '#ff6ad8']

def card_face6():
    """6성 카드 (어나더 캐릭터 마스터): 무지갯빛 테두리, 별 띠는 밤하늘빛, 네 모서리에 흰 반짝임"""
    def body(x, y):
        if y >= 21: return hexc('#1a1030')
        return hexc('#fdf8f0') if y < 11 else hexc('#f4ecdc')
    cv = card_base(hexc('#ffffff'), hexc('#ffffff'), body)
    # 테두리 두 줄을 둘레를 따라 무지개로
    per = 2 * (CW + CH)
    for y in range(CH):
        for x in range(CW):
            b1 = x in (1, CW-2) or y in (1, CH-2)
            b2 = x in (2, CW-3) or y in (2, CH-3)
            if not (b1 or b2) or x < 1 or y < 1 or x > CW-2 or y > CH-2: continue
            if (x in (0, CW-1)) and (y in (0, CH-1)): continue
            t = ((x + y) / float(CW + CH)) * len(RAINBOW)
            c = hexc(RAINBOW[int(t) % len(RAINBOW)])
            cv.put(x, y, c if b1 else mix(c, hexc('#3a2050'), 0.45))
    for x in range(3, CW-3): cv.put(x, 20, hexc('#6a4aa8'))
    for (x, y) in [(3, 3), (CW-4, 3), (4, 3), (3, 4), (CW-5, 3), (CW-4, 4), (3, 18), (CW-4, 18)]:
        cv.put(x, y, hexc('#ffffff'))
    return cv.im

def star6(rows):
    """6성 별: 위에서 아래로 무지갯빛"""
    h = len(rows); w = len(rows[0])
    cv = Canvas(w, h)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == 'X':
                c = hexc(RAINBOW[min(len(RAINBOW)-1, int(y / float(h) * len(RAINBOW)))])
                cv.put(x, y, hexc('#ffffff') if (y <= h//2 and x == w//2) else c)
    return cv.im

def card_glow():
    cv = Canvas(30, 38)
    for y in range(38):
        for x in range(30):
            dx = max(0, abs(x - 14.5) - 9) / 6.0
            dy = max(0, abs(y - 18.5) - 13) / 6.0
            d = math.hypot(dx, dy)
            if d >= 1: continue
            a = (1 - d) ** 1.5
            lv = int(a * 4 + bayer(x, y) * 0.999) / 4.0
            if lv > 0: cv.put(x, y, (255, 255, 255, int(230 * lv)))
    return cv.im

STAR7 = ["...X...", "...X...", "XXXXXXX", ".XXXXX.", "..XXX..", ".XX.XX.", ".X...X."]
STAR5 = ["..X..", ".XXX.", "XXXXX", ".XXX.", ".X.X."]
def star(rows, c, hi):
    h = len(rows); w = len(rows[0])
    cv = Canvas(w, h)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == 'X': cv.put(x, y, hi if (y <= h//2 and abs(x - w//2) <= 0) else c)
    return cv.im

def chip():
    rows = ["..kkkkk..", ".kRRWRRk.", "kRrrrrrRk", "kWrRRRrWk", "kRrRYRrRk", "kWrRRRrWk", "kRrrrrrRk", ".kRRWRRk.", "..kkkkk.."]
    pal = {'k': hexc('#3a0c14'), 'R': hexc('#e0403e'), 'r': hexc('#9a1c2a'), 'W': hexc('#f6f0e2'), 'Y': hexc('#ffe27a')}
    cv = Canvas(9, 9); cv.sprite(rows, pal, 0, 0); return cv.im

def arrow(right):
    cv = Canvas(11, 13)
    for y in range(13):
        for x in range(11):
            d = math.hypot((x - 5) / 5.2, (y - 6) / 6.2)
            if d <= 1: cv.put(x, y, (12, 8, 16, 150))
    pts = [(6,3),(5,4),(4,5),(3,6),(4,7),(5,8),(6,9)]
    for (x, y) in pts:
        xx = (10 - x) if right else x
        for dx in (0, 1):
            cv.put(xx + (dx if not right else -dx), y, hexc('#ffffff'))
    return cv.im

def dot(active):
    if active:
        cv = Canvas(5, 3)
        for x in range(5):
            for y in range(3):
                if (x in (0, 4)) and y in (0, 2): continue
                cv.put(x, y, hexc('#ffd45a'))
    else:
        cv = Canvas(3, 3)
        for x in range(3):
            for y in range(3):
                if (x in (0, 2)) and y in (0, 2): continue
                cv.put(x, y, hexc('#8a8098'))
    return cv.im

def ribbon(c1, c2, c3):
    """제비꼬리 이름표 (오른쪽 끝이 V자로 파임)"""
    cv = Canvas(46, 10)
    right = [45, 44, 43, 42, 41, 41, 42, 43, 44, 45]
    K = hexc('#1a0c10')
    for y in range(10):
        for x in range(0, right[y] + 1):
            if y == 0 or y == 9 or x == 0 or x == right[y]:
                cv.put(x, y, K); continue
            if y == 1: c = hexc('#f0c04a')
            elif y == 8: c = hexc('#a8781e')
            else: c = c1 if y < 4 else (c2 if y < 7 else c3)
            cv.put(x, y, c)
    return cv.im

def halo():
    cv = Canvas(50, 50)
    for y in range(50):
        for x in range(50):
            d = math.hypot(x - 24.5, y - 24.5) / 24.5
            if d >= 1: continue
            a = (1 - d) ** 1.8
            lv = int(a * 6 + bayer(x, y) * 0.999) / 6.0
            if lv > 0: cv.put(x, y, (255, 255, 255, int(255 * min(1, lv))))
    return cv.im

def build_sheet():
    # 배너는 Gacha.Banner 순서대로 세로로 (로열 카지노 · 골동품 경매 · 행운의 테이블 · 폭풍의 성 · 스팀펑크 공방)
    # (12-07 저녁: 황금 룰렛·VIP 라운지 자리를 폭풍의 성·스팀펑크 공방이 이어받음)
    sh = Image.new('RGBA', (256, 512), (0, 0, 0, 0))
    for i, f in enumerate((banner_casino, banner_auction, banner_table, banner_storm, banner_steam)):
        sh.alpha_composite(f(), (0, i * 80))
    sh.alpha_composite(card_back(), (160, 0))
    for i, s in enumerate((3, 4, 5)):
        sh.alpha_composite(card_face(s), (182 + i * 22, 0))
    sh.alpha_composite(card_glow(), (160, 30))
    cols = {5: ('#ffd45a', '#fff4c0'), 4: ('#c88cff', '#f0dcff'), 3: ('#7cc4ff', '#dcf0ff')}
    for i, s in enumerate((5, 4, 3)):
        sh.alpha_composite(star(STAR7, hexc(cols[s][0]), hexc(cols[s][1])), (190 + i * 7, 30))
        sh.alpha_composite(star(STAR5, hexc(cols[s][0]), hexc(cols[s][1])), (190 + i * 5, 37))
    sh.alpha_composite(chip(), (211, 30))
    sh.alpha_composite(arrow(False), (220, 30))
    sh.alpha_composite(arrow(True), (231, 30))
    sh.alpha_composite(dot(False), (190, 44))
    sh.alpha_composite(dot(True), (194, 44))
    sh.alpha_composite(ribbon(hexc('#e8404c'), hexc('#c0283a'), hexc('#8a1428')), (160, 68))
    sh.alpha_composite(ribbon(hexc('#3aa8b8'), hexc('#1e7a8a'), hexc('#0e4e5e')), (160, 78))
    sh.alpha_composite(ribbon(hexc('#4ac06a'), hexc('#2a8a46'), hexc('#145a2a')), (160, 88))
    sh.alpha_composite(ribbon(hexc('#6a88d8'), hexc('#44589e'), hexc('#28346a')), (160, 98))   # 폭풍의 성: 먹구름 남색
    sh.alpha_composite(ribbon(hexc('#e8944a'), hexc('#b45c2c'), hexc('#6c3418')), (160, 108))  # 스팀펑크: 구리
    sh.alpha_composite(halo(), (206, 68))
    # 6성 (어나더 캐릭터 마스터): 카드 앞면 · 큰 별 · 작은 별
    sh.alpha_composite(card_face6(), (160, 120))
    sh.alpha_composite(star6(STAR7), (182, 120))
    sh.alpha_composite(star6(STAR5), (189, 120))
    return sh

if __name__ == '__main__':
    sh = build_sheet()
    sh.save(OUT + 'gacha.png')
    pv = sh.resize((256 * 2, 512 * 2), Image.NEAREST)
    bg = Image.new('RGBA', pv.size, (60, 56, 70, 255)); bg.alpha_composite(pv); bg.save(OUT + 'gacha_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        sh.save(A + 'interfaces/gacha.png'); print('written')
