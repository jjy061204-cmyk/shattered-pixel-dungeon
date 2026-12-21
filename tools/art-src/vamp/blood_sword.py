# 뱀파이어 궁극기 '생명선'의 그림 (effects/blood_sword.png, 1760x272) — 12-21 2판: 3연격(내려베기 → 올려베기 → 찌르기), 3판: 짙은 적색·짧은 찌르기, 4판: 베기 참격을 더 굵고 반투명하게, 5판: 베기 참격을 화려하게(빛 겹 (0,208)을 따로 찍어 빛 섞기로 덧그림)
#  모든 동작은 '시간'으로 계산해 촘촘한 장(0.018초마다 한 장)으로 찍음 → 게임에서 끊기지 않고 매끄럽게 이어짐.
#  불티·핏방울은 장마다 새로 뿌리지 않고 정해 둔 알갱이가 장을 넘어 이어 움직임(깜빡이지 않음)
#  - (0,0) 16x7: 피로 빚은 검(소환 연출) — 짙은 핏빛 칼날에 가운데 밝은 홈, 검붉은 날밑과 손잡이, 붉은 보석 끝
#  - (16,0) 16x16: 능력 아이콘 (hero_icons 115에도 붙임)
#  - (32,0) 40x9: 적 몸에 남는 핏빛 칼자국 (가운데 흰빛, 양 끝이 가늘어짐)
#  - (0,16) 64x64 x 20장: 큰 참격 — 축 (18,32), 오른쪽을 겨눈 채 위(-120도)에서 아래(+115도)로 휩쓺(1타; 2타는 게임에서 위아래 뒤집어 올려베기).
#    날 끝이 빠르게 출발해 끝에서 느려지고, 지나간 자리는 달아오른 주홍 → 진홍 → 검붉게 식으며 가늘어짐. 안쪽 겹날(한 박자 늦은 잔상)·바깥 빠르기 줄·불티
#  - (0,80) 80x32 x 22장: 찌르기(3타) — 축 (8,16), 오른쪽으로. 앞에 핏빛 빛이 모였다가 창끝처럼 뾰족한 짙은 적색 칼날이 3칸(꿰뚫는 마지막 칸)까지 뻗고,
#    두 갈래 띠가 칼날을 감아 돌며, 끝에서 세로 충격파 고리와 십자 섬광, 칼날은 밑동부터 흩어짐
#  - (0,112) 32x32 x 8장: 맞은 자리의 핏빛 충격 — 십자 섬광 + 퍼지는 고리 + 튀는 핏방울
#  - (0,144) 64x64 x 12장: 베기 때 뱀파이어 둘레로 퍼지는 검풍 고리(둘레 1칸의 적을 휩쓸었음을 보여 줌)
#  - (0,208) 64x64 x 20장: 큰 참격의 빛 겹(5판) — 큰 참격과 같은 장·같은 축으로 빛 섞기로 덧그림: 달아오른 바깥 날 테두리·안쪽 날 선,
#    휩쓰는 동안 날 끝의 4갈래 섬광, 지나간 자리 곳곳에서 커졌다 줄어드는 반짝임, 불티, 빠르기 줄.
#    몸 겹(0,16)은 짙은 적색 바탕에 날 끝을 따라 끌리는 밝은 결 세 줄·바깥 빛무리·핏방울
import os
from PIL import Image
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
OUT = os.path.join(ROOT, 'effects', 'blood_sword.png')
W, H = 1760, 272

C = {
    'k': (44, 6, 16), 'd': (112, 10, 28), 'm': (176, 22, 44), 'l': (232, 66, 80), 'h': (255, 190, 196),
    'G': (64, 18, 26), 'g': (150, 40, 52), 'w': (28, 8, 12), 'p': (255, 96, 116), 'P': (150, 20, 40),
}
SWORD = [
    "....k...........",
    "...kgk.kkkkkk...",
    "kpwwGkkdmmmmmmk.",
    "kPwwGglhhhhhhllk",
    "kkwwGkkdddddddk.",
    "...kgk.kkkkkk...",
    "....k...........",
]

def main():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(SWORD):
        for x, ch in enumerate(row):
            if ch != '.': px[x, y] = C[ch] + (255,)
    # 아이콘: 검을 비스듬히 (왼쪽 아래 손잡이 → 오른쪽 위 칼끝), 둘레 핏방울
    icon = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); ip = icon.load()
    pts = [(2 + i, 13 - i) for i in range(12)]
    for i, (x, y) in enumerate(pts):
        if i < 3: ip[x, y] = C['w'] + (255,); ip[x + 1, y] = C['k'] + (255,)
        elif i == 3:
            for d in (-2, -1, 0, 1, 2): ip[x + d, y + d] = (C['g'] if d else C['G']) + (255,)
        else:
            ip[x, y] = C['h'] + (255,) if i < 10 else C['l'] + (255,)
            ip[x + 1, y] = C['m'] + (255,); ip[x, y - 1] = C['l'] + (255,)
            if x + 1 < 16 and y + 1 < 16: ip[x + 1, y + 1] = C['d'] + (255,)
    ip[1, 14] = C['p'] + (255,)
    for (x, y) in ((11, 11), (12, 12), (13, 10)): ip[x, y] = C['m'] + (255,)
    ip[12, 11] = C['l'] + (255,)
    # 외곽선
    out = icon.copy(); op = out.load()
    for y in range(16):
        for x in range(16):
            if ip[x, y][3] == 0 and any(0 <= x + dx < 16 and 0 <= y + dy < 16 and ip[x + dx, y + dy][3] > 0
                                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = (24, 4, 10, 255)
    img.paste(out, (16, 0))
    cut_mark(px)
    sweep(px)
    thrust(px)
    impact(px)
    ring(px)
    img.save(OUT)
    # 갑옷 능력 아이콘 칸에 붙임
    hp = os.path.join(ROOT, 'interfaces', 'hero_icons.png')
    hi = Image.open(hp).convert('RGBA')
    idx = 115
    hi.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), ((idx % 8) * 16, (idx // 8) * 16))
    hi.alpha_composite(out, ((idx % 8) * 16, (idx // 8) * 16))
    hi.save(hp)
    print('saved', OUT)


# ---- 공용 ----
# 12-21 3판: 기존 뱀파이어 기술(밝은 핏빛·분홍)과 다르게 짙은 적색 — 게임에서는 빛 섞기 없이 보통으로 겹쳐 그려 짙게 보임.
# 이름은 1·2판 그대로 두고 빛깔만 바꿈: WHITE = 갓 지나간 날 끝의 달아오른 주홍, PINK = 날 테두리 진홍, ROSE·CRIM = 짙은 적색 몸, DARK = 검붉은 안쪽
WHITE = (255, 92, 66); PINK = (212, 26, 34); ROSE = (166, 10, 26); CRIM = (116, 2, 18); DARK = (64, 0, 12)
BLOOD = (96, 0, 14); BLOOD2 = (76, 0, 12)

def put(px, ox, oy, w, h, x, y, col, al):
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= x < w and 0 <= y < h and al > 12:
        old = px[ox + x, oy + y]
        if old[3] >= al: return
        px[ox + x, oy + y] = tuple(col) + (min(255, int(al)),)

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))


# ---- 적 몸에 남는 칼자국 40x9 at (32,0) ----
def cut_mark(px):
    for x in range(40):
        k = (x + 0.5) / 40
        h = 4.2 * math.sin(math.pi * k) ** 0.75
        for y in range(9):
            d = abs(y + 0.5 - 4.5)
            if d > h: continue
            u = d / max(0.01, h)
            if u < 0.28: col, al = WHITE, 250
            elif u < 0.6: col, al = PINK, 220
            elif u < 0.85: col, al = CRIM, 180
            else: col, al = DARK, 120
            px[32 + x, y] = col + (al,)


# ---- 큰 참격 (0,16) 64x64 x 20 ----
SW_N, SW_DT, SW_T = 20, 0.018, 0.20
A0, A1, R = -120.0, 115.0, 27.0
SW_E = 2.5
SW_ALPHA = 1.0          # 반투명 정도는 위 알파값에서 정함(4판에서 낮춤)
def sw_head(t):
    u = clamp(t / SW_T)
    return A0 + (A1 - A0) * (1 - (1 - u) ** SW_E)
def sw_pass(th):
    k = clamp((th - A0) / (A1 - A0))
    return SW_T * (1 - (1 - k) ** (1 / SW_E))
def sw_decay(tau, life=0.2):
    return clamp(1 - tau / life) ** 0.9

GLOW_Y = 208        # 5판: 큰 참격의 빛 겹(게임에서 빛 섞기로 덧그림)

def star(px, ox, oy, x, y, arm, core, edge, al, w=64, h=64):
    """4갈래 반짝임: 가운데 한 칸 + 가로세로 팔 (끝으로 갈수록 흐림)"""
    put(px, ox, oy, w, h, x, y, core, al)
    for i in range(1, arm + 1):
        a2 = al * (1 - (i - 1) / (arm + 0.5)) * 0.9
        for (ex, ey) in ((i, 0), (-i, 0), (0, i), (0, -i)):
            put(px, ox, oy, w, h, x + ex, y + ey, edge, a2)

def sweep(px):
    """5판: 몸 겹(짙은 적색, 보통 겹치기 — (0,16)) + 빛 겹(테두리·날 끝 섬광·반짝임·불티 — (0,GLOW_Y), 빛 섞기)"""
    import random
    rnd = random.Random(21)
    sparks = []
    for _ in range(34):
        th = rnd.uniform(A0 + 12, A1 - 6)
        sparks.append((th, sw_pass(th), rnd.uniform(70, 150), rnd.uniform(0.10, 0.2), rnd.uniform(-60, 60), rnd.random() < 0.3))
    drops = []
    for _ in range(9):
        th = rnd.uniform(A0 + 40, A1 - 10)
        drops.append((th, sw_pass(th), rnd.uniform(40, 90), rnd.uniform(0.15, 0.26)))
    glints = []
    for _ in range(16):
        th = rnd.uniform(A0 + 18, A1 - 8)
        glints.append((th, sw_pass(th) + rnd.uniform(0.0, 0.04), rnd.uniform(2, 11), rnd.uniform(0.10, 0.18)))
    STREAKS = ((0.80, 0.07), (0.56, 0.11), (0.33, 0.15))   # 띠 안 줄의 자리(안 0 → 바깥 1)와 남는 시간: 바깥 줄이 짧게, 안쪽 줄이 길게 끌림
    OX0, OY, GY = 0, 16, GLOW_Y; CX, CY = 18, 32
    for f in range(SW_N):
        ox = OX0 + f * 64
        t = (f + 1) * SW_DT
        head = sw_head(t)
        for y in range(64):
            for x in range(64):
                dx, dy = x + 0.5 - CX, y + 0.5 - CY
                r = math.hypot(dx, dy); th = math.degrees(math.atan2(dy, dx))
                if th < A0 - 1 or th > head: continue
                tau = t - sw_pass(th)
                if tau < 0: continue
                k = (th - A0) / (A1 - A0)
                taper = math.sin(math.pi * clamp(k * 0.94 + 0.04)) ** 0.55
                tip = clamp((head - th) / 7.0) ** 0.5          # 날 끝은 뾰족하게
                dec = sw_decay(tau)
                w = 17.0 * taper * dec * tip
                col = None
                if w > 0.6 and R - w <= r <= R:
                    u = (r - (R - w)) / w                    # 0 안쪽 → 1 바깥 날
                    # 몸 겹: 짙은 적색 바탕
                    if u > 0.82: col, al = ROSE, 150
                    elif u > 0.25: col, al = CRIM, 118
                    else: col, al = DARK, 76
                    # 띠 안을 흐르는 결: 날 끝을 따라 끌리는 세 줄 (밝은 진홍)
                    for (us, life) in STREAKS:
                        if abs(u - us) * w < 0.62 and tau < life and w > 4:
                            col, al = (PINK if tau < life * 0.45 else ROSE), 175 * (1 - tau / life) + 60
                    al *= 0.35 + 0.65 * dec
                    put(px, ox, OY, 64, 64, x, y, col, al)
                    # 빛 겹: 바깥 날 테두리 (막 지난 곳은 주홍빛으로 달아오름)
                    if r >= R - 1.7:
                        gc = (255, 150, 118) if tau < 0.035 else (255, 72, 52) if tau < 0.1 else (190, 22, 28)
                        put(px, ox, GY, 64, 64, x, y, gc, 235 * dec ** 1.2)
                    elif w > 3.5 and r <= R - w + 1.0:
                        put(px, ox, GY, 64, 64, x, y, (176, 14, 26), 120 * dec)      # 안쪽 날 선
                else:
                    # 바깥 은은한 빛무리 (몸 겹)
                    if R < r <= R + 2.4 and tau < 0.16 and taper > 0.2:
                        put(px, ox, OY, 64, 64, x, y, ROSE, 70 * sw_decay(tau, 0.16) * (1 - (r - R) / 2.6))
                    # 빠르기 줄 (빛 겹)
                    if R + 2.0 <= r <= R + 4.6 and 0.006 < tau < 0.09 and ((th - A0) % 14) < 4.5 and 0.15 < k < 0.92:
                        put(px, ox, GY, 64, 64, x, y, (230, 40, 40), 170 * (1 - tau / 0.09))
        # 날 끝 섬광: 휩쓰는 동안 날 끝에 4갈래 빛
        if t < SW_T * 0.95:
            a = math.radians(head - 2)
            hx, hy = CX + (R - 3) * math.cos(a), CY + (R - 3) * math.sin(a)
            star(px, ox, GY, hx, hy, 4, (255, 214, 190), (255, 96, 70), 245)
            star(px, ox, GY, hx, hy, 1, (255, 240, 225), (255, 150, 120), 250)
        # 반짝임: 날 끝이 지난 자리 곳곳에서 4갈래 빛이 커졌다 줄어듦
        for (th, tb, depth, life) in glints:
            age = t - tb
            if age < 0 or age > life: continue
            p = age / life
            arm = int(round(2.6 * math.sin(math.pi * p)))
            a = math.radians(th)
            gx, gy = CX + (R - depth) * math.cos(a), CY + (R - depth) * math.sin(a)
            star(px, ox, GY, gx, gy, arm, (255, 196, 170), (255, 80, 60), 235 * (1 - p * 0.5))
        # 불티 (빛 겹): 날 끝이 지날 때 태어나 바깥으로 날아감
        for (th, tb, v, life, drift, big) in sparks:
            age = t - tb
            if age < 0 or age > life: continue
            rr = R + 1 + v * age; a = math.radians(th + drift * age)
            p = age / life
            col = (255, 170, 140) if p < 0.25 else (255, 70, 50) if p < 0.6 else (180, 16, 24)
            x, y = CX + rr * math.cos(a), CY + rr * math.sin(a)
            put(px, ox, GY, 64, 64, x, y, col, 240 * (1 - p * 0.8))
            if big and p < 0.5: put(px, ox, GY, 64, 64, x + 1, y, col, 200 * (1 - p))
        # 핏방울 (몸 겹)
        for (th, tb, v, life) in drops:
            age = t - tb
            if age < 0.02 or age > life: continue
            rr = R - 2 + v * age; a = math.radians(th + 25 * age)
            x, y = CX + rr * math.cos(a), CY + rr * math.sin(a)
            p = age / life
            for (ex, ey) in ((0, 0), (1, 0), (0, 1)):
                if (ex or ey) and p > 0.55: continue
                put(px, ox, OY, 64, 64, x + ex, y + ey, BLOOD, 235 * (1 - p * 0.7))


# ---- 찌르기 (0,80) 80x32 x 22 ----
TH_N, TH_DT = 22, 0.018
TH_W0, TH_S, TH_H = 0.07, 0.06, 0.06          # 모으기 / 뻗기 / 멈춤
X0, XT, LEN = 10.0, 12.0, 41.0          # 3판: 칼끝이 영웅에게서 3칸(꿰뚫는 마지막 칸)까지만 — 2판은 4칸 넘게 뻗었음
def th_tip(t):
    if t < TH_W0: return XT
    s = clamp((t - TH_W0) / TH_S)
    return XT + LEN * (1 - (1 - s) ** 2)

def thrust(px):
    import random
    rnd = random.Random(33)
    OX0, OY, CY = 0, 80, 16
    gather = [(rnd.uniform(0, 6.283), rnd.uniform(8, 13)) for _ in range(10)]
    dashes = [(rnd.choice((-1, 1)) * rnd.uniform(5, 10), rnd.uniform(0.07, 0.15), rnd.uniform(5, 10)) for _ in range(9)]
    drops = [(rnd.uniform(-1, 1), rnd.uniform(50, 110), rnd.uniform(0.12, 0.22)) for _ in range(8)]
    T_END = TH_W0 + TH_S + TH_H
    for f in range(TH_N):
        ox = OX0 + f * 80
        t = (f + 1) * TH_DT
        tip = th_tip(t)
        # 모으기: 앞에 핏빛 빛이 모임
        if t < TH_W0 + 0.02:
            p = clamp(t / TH_W0)
            rad = 1 + 2.2 * p
            for y in range(32):
                for x in range(20):
                    d = math.hypot(x + 0.5 - 13, y + 0.5 - CY)
                    if d < rad: put(px, ox, OY, 80, 32, x, y, WHITE if d < rad * 0.45 else PINK, 240)
                    elif d < rad + 1.2: put(px, ox, OY, 80, 32, x, y, CRIM, 170)
            for (a, r0) in gather:
                rr = r0 * (1 - p)
                if rr > rad + 0.5:
                    put(px, ox, OY, 80, 32, 13 + rr * math.cos(a), CY + rr * math.sin(a), PINK, 220)
        # 칼날
        if t >= TH_W0:
            fade = 1.0 if t < T_END else clamp(1 - (t - T_END) / 0.17)
            base = X0 if t < T_END else X0 + (tip - X0) * clamp((t - T_END) / 0.15) ** 0.8   # 밑동부터 흩어짐
            L = max(1.0, tip - X0)
            for x in range(80):
                xc = x + 0.5
                if xc < base or xc > tip: continue
                q = (xc - X0) / L                                    # 0 밑동 → 1 끝
                prof = (q / 0.16) ** 0.6 if q < 0.16 else 1 - ((q - 0.16) / 0.84) ** 1.5
                hw = 4.4 * prof * clamp((xc - base) / 4 + 0.25) * (0.35 + 0.65 * fade)
                if q > 0.97: hw = min(hw, 0.6)
                for y in range(32):
                    d = abs(y + 0.5 - CY)
                    if d > hw + 0.6: continue
                    if d < 0.75 and q < 0.92: col, al = WHITE, 250
                    elif d < hw * 0.55: col, al = PINK, 225
                    elif d < hw: col, al = CRIM, 190
                    else: col, al = DARK, 120
                    put(px, ox, OY, 80, 32, x, y, col, al * (0.3 + 0.7 * fade))
                # 감아 도는 두 갈래 띠
                if xc < tip - 4 and q > 0.08:
                    phase = 0.2 * xc - 40 * t
                    yy = CY + (hw + 1.3) * math.sin(phase)
                    front = math.cos(phase) > 0
                    put(px, ox, OY, 80, 32, x, yy, PINK if front else ROSE, (210 if front else 110) * fade * (1 - q * 0.6))
            # 끝의 충격파 고리(세로로 납작한 타원)와 십자 섬광
            if t > TH_W0 + TH_S * 0.7:
                a2 = t - (TH_W0 + TH_S * 0.7)
                ry = 3 + 55 * a2; rx = 1.2 + 12 * a2
                al = 230 * clamp(1 - a2 / 0.15)
                cx = XT + LEN + 1
                for y in range(32):
                    for x in range(80):
                        e = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - CY) / ry)
                        if abs(e - 1) < 0.16 + 0.5 / max(rx, 1): put(px, ox, OY, 80, 32, x, y, PINK if a2 < 0.08 else CRIM, al)
                if a2 < 0.07:
                    ln = 8 * (1 - a2 / 0.07) + 2
                    for i in range(-int(ln), int(ln) + 1):
                        put(px, ox, OY, 80, 32, cx + 0.5, CY + i, WHITE, 240)
                        put(px, ox, OY, 80, 32, cx + 0.5 + i * 0.6, CY, WHITE, 240)
            # 빠르기 줄: 칼날 위아래로 앞으로 달리는 짧은 선
            for (yo, t0, ln) in dashes:
                a2 = t - t0
                if a2 < 0 or a2 > 0.1: continue
                xs = 10 + 330 * a2
                for i in range(int(ln)):
                    put(px, ox, OY, 80, 32, xs - i, CY + yo, PINK, 170 * (1 - a2 / 0.1) * (1 - i / ln))
            # 핏방울: 대상 자리(16칸 앞)에서 앞쪽으로 튐
            for (sy, v, life) in drops:
                a2 = t - (TH_W0 + TH_S * 0.35)
                if a2 < 0 or a2 > life: continue
                x = 26 + v * a2; y = CY + sy * v * 0.45 * a2 + 60 * a2 * a2
                put(px, ox, OY, 80, 32, x, y, BLOOD, 235 * (1 - a2 / life * 0.7))


# ---- 맞은 자리 충격 (0,112) 32x32 x 8 ----
def impact(px):
    import random
    rnd = random.Random(5)
    drops = [(rnd.uniform(0, 6.283), rnd.uniform(50, 110)) for _ in range(12)]
    OY = 112
    for f in range(8):
        ox = f * 32
        t = (f + 1) * 0.03
        rr = 2 + 9 * (1 - (1 - min(1, t / 0.2)) ** 2)
        al = 235 * clamp(1 - t / 0.2) ** 1.3
        for y in range(32):
            for x in range(32):
                d = math.hypot(x + 0.5 - 16, y + 0.5 - 16)
                if abs(d - rr) < 0.9: put(px, ox, OY, 32, 32, x, y, PINK if t < 0.1 else CRIM, al)
                elif f < 2 and d < 2.6 - f: put(px, ox, OY, 32, 32, x, y, WHITE, 250)
        if f < 3:
            ln = [10, 7, 4][f]
            for i in range(-ln, ln + 1):
                a = 250 if abs(i) < ln - 2 else 170
                put(px, ox, OY, 32, 32, 16 + i, 15.5, WHITE, a); put(px, ox, OY, 32, 32, 15.5, 16 + i, WHITE, a)
        for (a, v) in drops:
            rr2 = 3 + v * t
            x, y = 16 + rr2 * math.cos(a), 16 + rr2 * math.sin(a) + 60 * t * t
            al2 = 245 * clamp(1 - t / 0.26)
            put(px, ox, OY, 32, 32, x, y, BLOOD, al2)
            if t < 0.13: put(px, ox, OY, 32, 32, x + 1, y, BLOOD2, al2); put(px, ox, OY, 32, 32, x, y + 1, BLOOD2, al2)


# ---- 검풍 고리 (0,144) 64x64 x 12 ----
def ring(px):
    OY = 144
    for f in range(12):
        ox = f * 64
        u = (f + 1) / 12
        rr = 5 + 23 * (1 - (1 - u) ** 2)
        wdt = 2.2 - 1.2 * u
        al = 220 * (1 - u) ** 0.8 + 20
        for y in range(64):
            for x in range(64):
                d = math.hypot(x + 0.5 - 32, y + 0.5 - 32)
                e = d - rr
                if -wdt <= e <= 0.4:
                    col = PINK if e > -0.9 else CRIM
                    put(px, ox, OY, 64, 64, x, y, col, al)
                elif -wdt - 2.5 < e < -wdt and u < 0.7:
                    put(px, ox, OY, 64, 64, x, y, DARK, al * 0.45)

if __name__ == '__main__':
    main()
