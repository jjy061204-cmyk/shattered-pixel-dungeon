# 운명의 룰렛 3판 — 도트판 (12-20): 모두 게임 안 1배 크기 도트, 판은 돌린 모습을 5도마다 미리 찍음
#  - interfaces/roulette_frames.png : 판 98x98 x 144장 (12칸 x 12줄). 0~71 = 5도씩 시계 방향으로 돌린 판,
#                                     72~143 = 같은 각도의 '빠른' 판(빨리 돌 때: 아이콘·칸막이 없이 칸 색만, 경계는 섞인 색)
#  - interfaces/roulette_px.png     : 테두리 112x112 · 전구(꺼짐/켜짐 3x3, 빛무리 7x7) · 바늘 5장(24x24, -30..+10도) ·
#                                     덮개 26x26 · 당첨 빛줄기 98x98 · 카지노 단추 나인패치(보통/눌림 16x12) · 결과 띠 20x12
# 칸 차례·너비는 RouletteSpins.Sector와, 좌표는 WndRoulette 상수와 맞출 것
# 실행: python3 roulette_px.py [write]
import math, sys
import numpy as np
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
OUT = '/home/claude/work/px/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

JACK_W = 18.0
NORMAL_W = (360.0 - JACK_W) / 7
def width(i): return JACK_W if i == 7 else NORMAL_W
def start(i): return i * NORMAL_W

# 칸마다 (어두움, 중간, 밝음, 주머니 띠) — 12-20 밤 개편: 금화·행운 버프·혼돈·연금술 에너지·속임수·칩·기적·잭팟
SHADES = [
    ('#a04a08', '#e07a14', '#f8a43c', '#6a3006'),   # 금화
    ('#8a1820', '#c82c34', '#e8504c', '#5a0e14'),   # 행운 버프
    ('#4c1c84', '#7a40be', '#a068dc', '#30105a'),   # 혼돈
    ('#0e6a76', '#1ea2ae', '#4ccad0', '#084650'),   # 연금술 에너지
    ('#1c6a28', '#34a044', '#5cc864', '#10461a'),   # 속임수
    ('#1c3c94', '#3060cc', '#5a8ae8', '#122660'),   # 칩
    ('#861c56', '#c83888', '#e860a8', '#5a1038'),   # 기적
    ('#a87410', '#e8b428', '#ffe070', '#6a4a08'),   # 잭팟
]
GOLD = hexc('#f0c048'); GOLD_L = hexc('#fff0a0'); GOLD_D = hexc('#a06c14'); INK = hexc('#2a1410')
WOOD = hexc('#6e2a16'); WOOD_L = hexc('#94401e'); WOOD_D = hexc('#3e160a')

# 11x11 아이콘 (k 외곽선, W 흰색, 그 밖 색)
ICONS = {
 'coin': [
  "...kkkkk...",
  "..kYYYYYk..",
  ".kYWYYYYBk.",
  "kYWYkkkYYBk",
  "kYYkYYYkYBk",
  "kYYkYYYkYBk",
  "kYYkYYYkYBk",
  "kYYYkkkYYBk",
  ".kYYYYYYBk.",
  "..kBBBBBk..",
  "...kkkkk...",
 ],
 'wand': [
  ".......kWk.",
  "..k.....k..",
  ".kWk...kk..",
  "..k...kWWk.",
  ".....kWWk..",
  "....kWWk...",
  "...kBBk....",
  "..kBBk..k..",
  ".kBBk..kWk.",
  "kBBk....k..",
  "kkk........",
 ],
 'energy': [
  ".....k.....",
  "....kWk....",
  "...kWWWk...",
  "..kWWEWWk..",
  ".kWWEWWWWk.",
  "kWWEWWWWWWk",
  ".kWWWWWWEk.",
  "..kWWWWEk..",
  "...kWWWk...",
  "....kWk....",
  ".....k.....",
 ],
 'cards': [
  ".kkkkkkk...",
  ".kWWWWWkkk.",
  ".kWRWWWkWk.",
  ".kWWRWWkWk.",
  ".kWRRRWkWk.",
  ".kRRRRRkWk.",
  ".kWWRWWkWk.",
  ".kWWWWWkWk.",
  ".kWWWWRkWk.",
  ".kkkkkkkWk.",
  "...kkkkkkk.",
 ],
 'chip': [
  "...kkkkk...",
  "..kWCWCWk..",
  ".kCWWWWWCk.",
  "kWWkkkkkWWk",
  "kCWkCCCkWCk",
  "kWWkCWCkWWk",
  "kCWkCCCkWCk",
  "kWWkkkkkWWk",
  ".kCWWWWWCk.",
  "..kWCWCWk..",
  "...kkkkk...",
 ],
 'sparkle': [
  "....k......",
  "...kWk...k.",
  "...kWk..kWk",
  "..kWYWk..k.",
  "kkWYYYWkk..",
  "kWYYYYYWk..",
  "kkWYYYWkk..",
  "..kWYWk....",
  "...kWk..k..",
  "...kWk.kWk.",
  "....k...k..",
 ],
 'power': [
  ".....k.....",
  "....kWk....",
  "....kWk....",
  "....kWk....",
  "....kWk....",
  "....kWk....",
  "..kkkWkkk..",
  "..kYYYYYk..",
  "...kkBkk...",
  ".....Bk....",
  "....kYk....",
 ],
 'swift': [
  "......kkkk.",
  ".....kWWk..",
  "....kWWk...",
  "...kWWk....",
  "..kWWWWWWk.",
  "..kkkkWWk..",
  ".....kWk...",
  "....kWk....",
  "...kWk.....",
  "..kWk......",
  "..kk.......",
 ],
 'guard': [
  ".kkkkkkkkk.",
  ".kWWWWWWWk.",
  ".kWBBWBBWk.",
  ".kWBBWBBWk.",
  ".kWWWWWWWk.",
  ".kWBBWBBWk.",
  "..kWBWBWk..",
  "..kWWWWWk..",
  "...kWWWk...",
  "....kWk....",
  ".....k.....",
 ],
 'focus': [
  "...kkkkk...",
  "..kRRRRRk..",
  ".kRkkkkkRk.",
  "kRkWWWWWkRk",
  "kRkWkkkWkRk",
  "kRkWkRkWkRk",
  "kRkWkkkWkRk",
  "kRkWWWWWkRk",
  ".kRkkkkkRk.",
  "..kRRRRRk..",
  "...kkkkk...",
 ],
 'dodge': [
  ".......kkk.",
  "......kWWk.",
  ".....kWWWk.",
  "....kWWkWk.",
  "...kWWkWk..",
  "..kWWkWk...",
  "..kWkWk....",
  ".kWkWk.....",
  ".kkWk......",
  ".kWk.......",
  "kk.........",
 ],
 'crit': [
  ".....k.....",
  "....kWk....",
  ".k..kWk..k.",
  "..kkWWWkk..",
  "..kWWYWWk..",
  "kWWWYYYWWWk",
  "..kWWYWWk..",
  "..kkWWWkk..",
  ".k..kWk..k.",
  "....kWk....",
  ".....k.....",
 ],
 'leech': [
  ".....k.....",
  "....kWk....",
  "....kWk....",
  "...kWWWk...",
  "..kWWWWWk..",
  ".kWWWWWWWk.",
  ".kWPWWWWWk.",
  ".kWPWWWWWk.",
  ".kWWPWWWWk.",
  "..kWWWWWk..",
  "...kkkkk...",
 ],
 'jackpot': [
  "kkkkkkk",
  "kRRRRRk",
  "kkkkRRk",
  "...kRk.",
  "..kRRk.",
  "..kRk..",
  ".kRRk..",
  ".kRk...",
  ".kkk...",
 ],
}
ICON_PAL = {'k': INK, 'W': hexc('#fffaf0'), 'Y': hexc('#ffd84a'), 'B': hexc('#8a5a2a'), 'R': hexc('#e0283a'), 'P': hexc('#ffc8dc'),
            'C': hexc('#3060cc'), 'E': hexc('#8ae8f0')}
ICON_PAL_GUARD = dict(ICON_PAL, B=hexc('#7a9ae8'))

def icon_arr(name):
    rows = ICONS[name]
    h, w = len(rows), max(len(r) for r in rows)
    pal = ICON_PAL_GUARD if name == 'guard' else ICON_PAL
    arr = np.zeros((h, w, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': arr[j, i] = pal[ch]
    return arr

def epx(a):
    """Scale2x (EPX): 도트 외곽을 살린 채 두 배"""
    h, w = a.shape[:2]
    out = np.zeros((h * 2, w * 2, 4), np.uint8)
    def g(y, x):
        y = min(max(y, 0), h - 1); x = min(max(x, 0), w - 1); return tuple(a[y, x])
    for y in range(h):
        for x in range(w):
            P = g(y, x); A_ = g(y - 1, x); B_ = g(y, x + 1); C = g(y, x - 1); D = g(y + 1, x)
            e = [P, P, P, P]
            if C == A_ and C != D and A_ != B_: e[0] = A_
            if A_ == B_ and A_ != C and B_ != D: e[1] = B_
            if D == C and D != B_ and C != A_: e[2] = C
            if B_ == D and B_ != A_ and D != C: e[3] = D
            out[2 * y, 2 * x] = e[0]; out[2 * y, 2 * x + 1] = e[1]; out[2 * y + 1, 2 * x] = e[2]; out[2 * y + 1, 2 * x + 1] = e[3]
    return out

ICON_BIG = {k: epx(epx(epx(icon_arr(k)))) for k in ICONS}   # 8배 (RotSprite식으로 돌린 뒤 1배로 뽑음)

def rot_sample(big, scale, ang_deg, dx, dy):
    """big(8배 아이콘)을 시계 방향 ang도 돌렸을 때, 아이콘 가운데로부터 (dx,dy) 칸에 오는 색"""
    a = math.radians(ang_deg)
    # 화면 → 아이콘: 반시계로 되돌림
    u = dx * math.cos(a) + dy * math.sin(a)
    v = -dx * math.sin(a) + dy * math.cos(a)
    h, w = big.shape[:2]
    x = int(math.floor(u * scale + w / 2)); y = int(math.floor(v * scale + h / 2))
    if 0 <= x < w and 0 <= y < h: return big[y, x]
    return None

S = 98
C = 49.0

ICON_SCALE = 1.35   # 아이콘 한 칸이 판 위 몇 칸이 되는지

def wheel_frame(rot, fast=False):
    img = np.zeros((S, S, 4), np.uint8)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) + 0.5
    dx = xx - C; dy = yy - C
    r = np.hypot(dx, dy)
    th = (np.degrees(np.arctan2(dx, -dy)) - rot) % 360   # 판 위 각도
    sec = np.zeros(th.shape, np.int32)
    for i in range(8): sec[th >= start(i)] = i
    # 칸 몸통: 세 띠
    for i in range(8):
        d, m, l, band = [hexc(c) for c in SHADES[i]]
        m_ = sec == i
        if fast:
            # 빨리 돌 때: 띠 없이 한 색, 칸 경계는 두 칸 색이 섞여 번짐
            img[m_ & (r < 40.5)] = m
            img[m_ & (r < 22)] = d
        else:
            img[m_ & (r < 24)] = d
            img[m_ & (r >= 24) & (r < 33)] = m
            img[m_ & (r >= 33) & (r < 40.5)] = l
        img[m_ & (r >= 42) & (r < 47)] = band
    if fast:
        # 칸 경계 앞뒤 2.5도를 두 칸의 중간색으로
        for i in range(8):
            j = (i - 1) % 8
            a0 = np.array(hexc(SHADES[i][1])[:3]); a1 = np.array(hexc(SHADES[j][1])[:3])
            mix = tuple(((a0 + a1) // 2).tolist()) + (255,)
            arc = np.abs(((th - start(i) + 180) % 360) - 180)
            img[(arc < 4.5) & (r >= 15) & (r < 40.5)] = mix
    # 칸막이 금줄 (호 길이 0.7칸 안)
    for i in range(8):
        if fast: break
        arc = np.abs(((th - start(i) + 180) % 360) - 180) * np.pi / 180 * r
        m = (r >= 13) & (r < 47) & (arc < 0.75)
        img[m] = GOLD
    # 금 고리
    img[(r >= 40.5) & (r < 42)] = GOLD
    img[(r >= 13) & (r < 15)] = GOLD
    img[(r >= 46.5) & (r < 47.5)] = INK
    img[r < 13] = hexc('#4a2010')
    # 핀 (칸막이 끝, 반지름 44.5): 가운데 금 · 밝은 칸
    for i in range(8):
        a = math.radians(start(i) + rot)
        px, py = C + 44.5 * math.sin(a), C - 44.5 * math.cos(a)
        dd = np.hypot(xx - px, yy - py)
        img[dd < 1.6] = GOLD_D
        img[dd < 1.0] = GOLD_L
    # 칸 가운데 띠의 작은 금 점
    for i in range(7):
        a = math.radians(start(i) + width(i) / 2 + rot)
        px, py = C + 44.5 * math.sin(a), C - 44.5 * math.cos(a)
        dd = np.hypot(xx - px, yy - py)
        img[dd < 0.75] = GOLD
    # 아이콘
    for i, name in enumerate(['coin', 'crit', 'wand', 'energy', 'cards', 'chip', 'sparkle', 'jackpot']):
        if fast: break
        c = start(i) + width(i) / 2
        rr = 36 if i == 7 else 28
        a = math.radians(c + rot)
        icx, icy = C + rr * math.sin(a), C - rr * math.cos(a)
        big = ICON_BIG[name]
        sc = 8 / (ICON_SCALE if i != 7 else 1.15)
        for y in range(int(icy - 11), int(icy + 12)):
            for x in range(int(icx - 11), int(icx + 12)):
                if not (0 <= x < S and 0 <= y < S): continue
                col = rot_sample(big, sc, c + rot, x + 0.5 - icx, y + 0.5 - icy)
                if col is not None and col[3] > 0: img[y, x] = col
    img[r >= 47.5] = 0
    return img

def palette_of(frames):
    cols = set()
    for f in frames:
        for c in f.reshape(-1, 4):
            if c[3] > 0: cols.add(tuple(int(v) for v in c[:3]))
    return np.array(sorted(cols), np.float32)

def smear(frames, k, pal):
    # 앞뒤 5장(25도)을 섞고 판 색 가운데 가장 가까운 색으로 다시 칠함
    acc = np.zeros((S, S, 3), np.float32); al = None
    idx = [(k - j) % 72 for j in range(5)]
    for j in idx:
        acc += frames[j][..., :3].astype(np.float32)
    acc /= len(idx)
    flat = acc.reshape(-1, 3)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(2)
    q = pal[d.argmin(1)].reshape(S, S, 3)
    out = np.zeros((S, S, 4), np.uint8)
    out[..., :3] = q; out[..., 3] = frames[k][..., 3]
    return out

def frames_sheet():
    fr = [wheel_frame(k * 5) for k in range(72)]
    sm = [wheel_frame(k * 5, fast=True) for k in range(72)]
    sheet = Image.new('RGBA', (S * 12, S * 12), (0, 0, 0, 0))
    for k, f in enumerate(fr + sm):
        sheet.paste(Image.fromarray(f, 'RGBA'), ((k % 12) * S, (k // 12) * S))
    return sheet

# ---------- 테두리·부품 ----------
def rim():
    N = 112; c = 56.0
    img = np.zeros((N, N, 4), np.uint8)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = xx - c; dy = yy - c
    r = np.hypot(dx, dy)
    light = -(dx + dy) / np.maximum(r, 1) / 1.414     # 왼쪽 위 1
    def ring(r0, r1, col): img[(r >= r0) & (r < r1)] = col
    ring(47.5, 48.4, INK)
    m = (r >= 48.4) & (r < 49.6); img[m & (light > 0.2)] = GOLD_L; img[m & (light <= 0.2)] = GOLD; img[m & (light < -0.5)] = GOLD_D
    m = (r >= 49.6) & (r < 54.2)
    ang = np.arctan2(dy, dx)
    grain = np.sin(ang * 34 + r * 1.3)
    img[m] = WOOD
    img[m & (grain > 0.55)] = WOOD_L
    img[m & (light < -0.55)] = WOOD_D
    m = (r >= 54.2) & (r < 55.3); img[m & (light > 0.2)] = GOLD_L; img[m & (light <= 0.2)] = GOLD; img[m & (light < -0.5)] = GOLD_D
    ring(55.3, 56.1, INK)
    # 전구 자리
    for k in range(24):
        a = math.radians(k * 15)
        bx, by = c + 51.9 * math.sin(a), c - 51.9 * math.cos(a)
        dd = np.hypot(xx - bx, yy - by)
        img[(dd < 2.4) & (r > 49.6) & (r < 54.2)] = WOOD_D
    return img

def bulb(on):
    a = np.zeros((3, 3, 4), np.uint8)
    if on:
        a[:] = hexc('#ffd040'); a[1, 1] = hexc('#ffffff'); a[0, 0] = a[0, 2] = a[2, 0] = a[2, 2] = hexc('#e8a020')
    else:
        a[:] = hexc('#7a4814'); a[1, 1] = hexc('#a8702a'); a[0, 0] = a[0, 2] = a[2, 0] = a[2, 2] = hexc('#4a280c')
    return a

def glow():
    a = np.zeros((7, 7, 4), np.uint8)
    for y in range(7):
        for x in range(7):
            d = math.hypot(x - 3, y - 3)
            if d < 3.6: a[y, x] = (255, 220, 110, int(150 if d < 2.2 else 70))
    return a

POINTER = [
 "....kkkkk....",
 "...kYYYYYk...",
 "..kYkkkkkYk..",
 "..kYkRRrkYk..",
 "..kYkRWRkyk..",
 "..kYkrRrkyk..",
 "...kYkkkyk...",
 "...kYYYYyk...",
 "....kYYyk....",
 "....kYYyk....",
 ".....kYk.....",
 ".....kYk.....",
 "......k......",
]
PPAL = {'k': INK, 'Y': GOLD, 'y': GOLD_D, 'R': hexc('#d8283a'), 'r': hexc('#8a1420'), 'W': hexc('#ffc8c8')}

def pointer_frames():
    base = np.zeros((len(POINTER), 13, 4), np.uint8)
    for j, row in enumerate(POINTER):
        for i, ch in enumerate(row):
            if ch != '.': base[j, i] = PPAL[ch]
    big = epx(epx(epx(base)))
    out = []
    # 회전 중심 = 보석 가운데 (5.5, 4.5)
    for ang in (-30, -20, -10, 0, 10):
        f = np.zeros((24, 24, 4), np.uint8)
        for y in range(24):
            for x in range(24):
                dx, dy = x + 0.5 - 12, y + 0.5 - 6
                a = math.radians(ang)
                u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
                bx = int(math.floor((u + 6.5) * 8)); by = int(math.floor((v + 4.5) * 8))
                if 0 <= bx < big.shape[1] and 0 <= by < big.shape[0] and big[by, bx, 3] > 0:
                    f[y, x] = big[by, bx]
        out.append(f)
    return out

def hub():
    N = 26; c = 13.0
    img = np.zeros((N, N, 4), np.uint8)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = xx - c; dy = yy - c; r = np.hypot(dx, dy)
    light = -(dx + dy) / np.maximum(r, 0.5) / 1.414
    img[r < 13] = INK
    m = r < 12; img[m] = GOLD; img[m & (light > 0.35)] = GOLD_L; img[m & (light < -0.45)] = GOLD_D
    img[(r >= 8.3) & (r < 9.2)] = GOLD_D
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        px, py = c + 10.3 * math.sin(a), c - 10.3 * math.cos(a)
        img[(np.hypot(xx - px, yy - py) < 0.8)] = GOLD_L
    img[r < 7] = INK
    img[r < 6] = hexc('#8a1420')
    m = r < 5; img[m] = hexc('#d8283a')
    img[m & (dx + dy < -2.5)] = hexc('#ff7078')
    img[(np.hypot(dx + 2.2, dy + 2.2) < 1.0)] = hexc('#ffffff')
    return img

def spotlight():
    img = np.zeros((S, S, 4), np.uint8)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) + 0.5
    dx = xx - C; dy = yy - C; r = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dx, -dy))
    m = (np.abs(th) <= 6) & (r >= 15) & (r < 46.5)
    img[m] = (255, 248, 200, 110)
    edge = m & ((np.abs(th) > 4.2) | (r > 44.5) | (r < 16.5))
    img[edge] = (255, 250, 220, 200)
    return img

def nine_btn(pressed):
    rows = [
     ".kkkkkkkkkkkkkk.",
     "kYYYYYYYYYYYYYYk",
     "kYkkkkkkkkkkkkYk",
     "kYkHHHHHHHHHHkYk",
     "kYkRRRRRRRRRRkYk",
     "kYkRRRRRRRRRRkYk",
     "kYkRRRRRRRRRRkYk",
     "kYkDDDDDDDDDDkYk",
     "kYkDDDDDDDDDDkYk",
     "kYkkkkkkkkkkkkYk",
     "kyyyyyyyyyyyyyyk",
     ".kkkkkkkkkkkkkk.",
    ]
    pal = {'k': INK, 'Y': GOLD, 'y': GOLD_D, 'R': hexc('#b8202c'), 'D': hexc('#8a1622'), 'H': hexc('#e8606a')}
    if pressed: pal.update({'R': hexc('#8a1622'), 'D': hexc('#6a1018'), 'H': hexc('#8a1622')})
    a = np.zeros((12, 16, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': a[j, i] = pal[ch]
    return a

def nine_ribbon():
    rows = [
     "kkkkkkkkkkkkkkkkkkkk",
     "kYYYYYYYYYYYYYYYYYYk",
     ".kYkkkkkkkkkkkkkkYk.",
     "..kYNNNNNNNNNNNNYk..",
     "..kYNNNNNNNNNNNNYk..",
     "..kYNNNNNNNNNNNNYk..",
     "..kYNNNNNNNNNNNNYk..",
     "..kYNNNNNNNNNNNNYk..",
     "..kYNNNNNNNNNNNNYk..",
     ".kYkkkkkkkkkkkkkkYk.",
     "kyyyyyyyyyyyyyyyyyyk",
     "kkkkkkkkkkkkkkkkkkkk",
    ]
    pal = {'k': INK, 'Y': GOLD, 'y': GOLD_D, 'N': hexc('#1c0c14')}
    a = np.zeros((12, 20, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': a[j, i] = pal[ch]
    return a

def parts():
    sh = Image.new('RGBA', (256, 128), (0, 0, 0, 0))
    def put(a, x, y): sh.paste(Image.fromarray(a, 'RGBA'), (x, y))
    put(rim(), 0, 0)                  # 테두리 112x112
    put(bulb(False), 112, 0)          # 전구 3x3
    put(bulb(True), 115, 0)
    put(glow(), 118, 0)               # 빛무리 7x7
    for k, f in enumerate(pointer_frames()):
        put(f, 112 + k * 24, 8)       # 바늘 24x24 x5 (회전 중심 12,6)
    put(hub(), 112, 32)               # 덮개 26x26
    put(nine_btn(False), 138, 32)     # 단추 16x12 (여백 4)
    put(nine_btn(True), 154, 32)
    put(nine_ribbon(), 170, 32)       # 결과 띠 20x12 (여백 5)
    put(spotlight(), 112, 0 + 58 + 0) if False else None
    return sh

def spot_sheet():
    return Image.fromarray(spotlight(), 'RGBA')

if __name__ == '__main__':
    fs = frames_sheet(); pa = parts(); sp = spot_sheet()
    # 확인 그림 (x4): 테두리 + 판 몇 각도 + 부품
    pv = Image.new('RGBA', (112 * 3 + 40, 112 + 20), (34, 28, 34, 255))
    for n, k in enumerate((0, 9, 100)):
        cv = Image.new('RGBA', (112, 112), (0, 0, 0, 0))
        fx, fy = (k % 12) * S, (k // 12) * S
        cv.alpha_composite(fs.crop((fx, fy, fx + S, fy + S)), (7, 7))
        if n == 0: cv.alpha_composite(sp, (7, 7))
        cv.alpha_composite(pa.crop((0, 0, 112, 112)), (0, 0))
        for i in range(24):
            a = math.radians(i * 15)
            bx, by = 56 + 51.9 * math.sin(a), 56 - 51.9 * math.cos(a)
            on = i % 4 == n
            if on: cv.alpha_composite(pa.crop((118, 0, 125, 7)), (int(bx - 3.5), int(by - 3.5)))
            cv.alpha_composite(pa.crop((115 if on else 112, 0, 118 if on else 115, 3)), (int(bx - 1.5), int(by - 1.5)))
        cv.alpha_composite(pa.crop((112, 32, 138, 58)), (43, 43))
        cv.alpha_composite(pa.crop((112 + 3 * 24, 8, 112 + 4 * 24, 32)), (56 - 12, 56 - 53 - 6))
        pv.alpha_composite(cv, (10 + n * 122, 10))
    pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save(OUT + 'roulette_px_pv.png')
    pa.resize((pa.width * 4, pa.height * 4), Image.NEAREST).save(OUT + 'parts_px_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        fs.save(A + 'roulette_frames.png'); pa.save(A + 'roulette_px.png'); sp.save(A + 'roulette_spot.png')
        print('written')
