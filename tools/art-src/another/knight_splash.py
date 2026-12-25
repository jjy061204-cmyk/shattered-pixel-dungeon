# 기사단장 영웅 선택 화면 '북부 요새의 계단' (12-25, 지금 쓰는 것)
#  인물: 사용자가 GPT로 뽑은 그림(knight_archmage_guide/knight_src.png, 마젠타 바탕) 그대로 — 여기서는 오려서 줄이기만 함
#  배경: 그 그림의 도트 굵기(화면에서 한 칸 5픽셀)에 맞춰 160x90칸으로 그림 — 새벽 하늘과 설산, 뾰족지붕 본성, 흉벽, 기사단 깃발, 화로, 융단 깔린 계단
#  세로 휴대폰은 가운데 299~501(칸으로 60~100)만 보이고 아래 22%는 단추에 가려지므로, 발을 318줄에 두고 그 아래는 계단으로 채움
# 실행: python3 knight_splash.py [write]  → splashes/knight_commander.png (write 없으면 /home/claude/work/kc/splash*.png 확인용)
import os, sys, math, random
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'knight_archmage_guide', 'knight_src.png')
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes', 'knight_commander.png')
W, H = 160, 90
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16. - .47
R = random.Random(7)
img = np.zeros((H, W, 3), int)
def px(x, y, c):
    if 0 <= x < W and 0 <= y < H: img[y, x] = c
def box(x0, y0, x1, y1, c): img[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = c
def mul(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mix(a, b, t): return tuple(int(u + (v - u) * t) for u, v in zip(a, b))
def ramp(cols, t):
    """t(배열 0~1)를 빛깔 단으로 끊어 칠함 (경계는 체크 디더)"""
    n = len(cols) - 1; k = np.clip(np.floor(t * n + .5 + BAYER[YY % 4, XX % 4] * .34), 0, n).astype(int); return np.array(cols)[k]

def bricks(x0, y0, x1, y1, base, bw=7, bh=3, seed=1, joint=.72, var=.10, light=1.12):
    """돌벽: 줄마다 어긋난 돌, 윗변은 밝게·줄눈은 어둡게"""
    r = random.Random(seed)
    for j, y in enumerate(range(y0, y1, bh)):
        x = x0 - (bw // 2 if j % 2 else 0) - r.randint(0, 1)
        while x < x1:
            w = bw + r.choice((-1, 0, 0, 1)); c = mul(base, 1 + r.uniform(-var, var))
            for yy in range(y, min(y + bh, y1)):
                for xx in range(max(x, x0), min(x + w, x1)):
                    last = yy == y + bh - 1 or xx == x + w - 1
                    px(xx, yy, mul(c, joint) if last else mul(c, light) if yy == y else c)
            x += w

def background():
    # ── 새벽 하늘
    img[:] = ramp([(52, 74, 112), (70, 98, 136), (96, 128, 160), (130, 160, 182), (168, 190, 198), (206, 210, 200), (238, 214, 178), (246, 196, 150)], np.clip((YY + 4) / 46., 0, 1) ** .9)
    for y, x0, n, c in ((7, 4, 26, (112, 138, 166)), (8, 10, 30, (112, 138, 166)), (12, 104, 34, (128, 152, 176)), (13, 112, 38, (128, 152, 176)), (20, 20, 30, (176, 190, 200)), (21, 14, 26, (176, 190, 200)),
                        (24, 118, 34, (194, 198, 198)), (25, 126, 30, (194, 198, 198)), (31, 2, 26, (240, 204, 176)), (32, 8, 32, (240, 204, 176)), (34, 122, 30, (244, 200, 166))):
        for x in range(x0, x0 + n): px(x, y, c)
    # ── 설산 두 겹
    def ridge(pts, body, shade, snow, depth):
        xs, ys = zip(*pts); top = np.interp(np.arange(W), xs, ys)
        for x in range(W):
            t = int(round(top[x] + (1 if (x * 7) % 5 == 0 else 0))); right = x + 1 < W and top[min(W - 1, x + 1)] > top[x]
            for y in range(t, 52):
                s = y - t < depth - (x * 5 % 4) - max(0, (t - min(ys)) // 3)
                px(x, y, (snow if not right else mix(snow, body, .38)) if s else (shade if right else body))
    ridge([(0, 30), (10, 25), (20, 31), (34, 22), (46, 33), (60, 27), (72, 36), (92, 34), (104, 25), (116, 33), (128, 21), (142, 31), (152, 26), (159, 30)], (134, 156, 176), (112, 136, 160), (232, 236, 240), 7)
    ridge([(0, 40), (14, 34), (26, 41), (40, 35), (54, 42), (80, 40), (104, 42), (120, 35), (134, 41), (148, 34), (159, 39)], (98, 120, 144), (80, 102, 128), (206, 216, 226), 4)
    # 산기슭 침엽수 숲
    for x in range(W):
        h = 3 + (x * 13 % 7) // 2 + (x % 3 == 1) * 2
        for y in range(46 - h, 52): px(x, y, (52, 72, 88) if (x + y) % 3 else (62, 84, 98))
    # ── 본성: 가운데 높은 탑과 양옆 낮은 탑, 청록 뾰족지붕
    st, lt, dk = (116, 128, 150), (146, 158, 176), (86, 98, 122); roof, rl, rd = (44, 92, 108), (70, 126, 138), (28, 64, 82)
    def tower(x0, x1, top, bot, rh, win):
        for y in range(top, bot):
            for x in range(x0, x1): px(x, y, lt if x < x0 + max(1, (x1 - x0) // 5) else dk if x >= x1 - max(2, (x1 - x0) // 4) else st)
            if (y - top) % 4 == 3:
                for x in range(x0 + (y // 4 % 2) * 2 + 1, x1 - 1, 5): px(x, y, mul(img[y, x], .88)); px(x + 1, y, mul(img[y, min(W - 1, x + 1)], .88))
        box(x0 - 1, top - 2, x1 + 1, top, lt); box(x1 - 2, top - 2, x1 + 1, top, dk); box(x0 - 1, top, x1 + 1, top + 1, mul(dk, .9))
        cx = (x0 + x1 - 1) / 2.; hw = (x1 - x0) / 2. + 1
        for k in range(rh):
            y = top - 3 - k; w = hw * (1 - k / float(rh)) + .3
            for x in range(int(math.ceil(cx - w)), int(math.floor(cx + w)) + 1): px(x, y, rl if x < cx - w * .35 else rd if x > cx + w * .3 else roof)
        for x, y in win: px(x, y, (255, 214, 128)); px(x, y + 1, (240, 164, 76)); px(x, y - 1, mul(dk, .8))
        return int(round(cx)), top - 3 - rh
    bricks(46, 30, 116, 48, (108, 120, 142), 6, 3, 5, .86, .05, 1.06)
    for x in range(46, 116, 5): box(x, 28, x + 3, 30, (124, 136, 156))
    tower(47, 57, 24, 48, 10, [(51, 30), (51, 37)]); tower(104, 114, 24, 48, 10, [(108, 30), (108, 37)])
    tower(61, 69, 19, 48, 9, [(64, 25)]); tower(93, 101, 19, 48, 9, [(96, 25)])
    fx, fy = tower(70, 92, 15, 48, 11, [])
    for y in range(fy - 1, fy + 2): px(fx, y, (70, 66, 80))
    # ── 흉벽: 돌이빨마다 눈이 얹힘
    stone = (104, 104, 124)
    bricks(0, 50, W, 60, stone, 8, 3, 11); box(0, 49, W, 50, mul(stone, 1.3))
    for k, x in enumerate(range(-3, W, 11)):
        bricks(x, 44, x + 7, 50, mul(stone, 1.04), 7, 3, 20 + k); box(x + 6, 44, x + 7, 50, mul(stone, .62)); box(x, 43, x + 7, 44, (236, 240, 246)); px(x + 1, 44, (214, 222, 234)); px(x + 4, 44, (214, 222, 234)); box(x + 7, 49, x + 11, 50, (222, 228, 238))
    # ── 테라스 바닥
    fl = (128, 126, 142)
    for y in range(58, 66):
        row = 0 if y < 60 else 1 if y < 63 else 2; sp = (9., 12., 15.)[row]
        for x in range(W):
            u = (x - 80) / sp + row * .5 + .25; f = (u % 1) * sp; c = mul(fl, .94 + .05 * ((int(math.floor(u)) * 7 + row * 3) % 3)); px(x, y, mul(c, .76) if f < 1 else mul(c, 1.10) if y in (60, 63) else c)
    box(0, 58, W, 59, mul(fl, .62)); box(0, 59, W, 60, mul(fl, .8))
    # ── 계단: 디딤판은 밝게, 챌면은 어둡게 — 아래로 갈수록 크게
    y = 66; k = 0
    for th, rh in ((1, 2), (1, 3), (2, 3), (2, 4), (2, 4)):
        t = mul((150, 146, 160), 1 - k * .055); r = mul((92, 88, 108), 1 - k * .06)
        for yy in range(y, min(H, y + th)): box(0, yy, W, yy + 1, t)
        bricks(0, y + th, W, min(H, y + th + rh), r, 13 + k * 2, rh, 40 + k, .78, .07, .84); box(0, y + th, W, y + th + 1, mul(r, .62)); y += th + rh; k += 1
        if y >= H: break
    # ── 융단: 짙은 남빛 + 금테. 디딤판에서는 밝고 챌면에서는 어두움
    base = img.copy(); cloth, gold = (52, 56, 104), (232, 176, 78)
    for y in range(59, H):
        hw = 14.5 + (y - 59) * .30
        lum = 1.0 if y < 66 else np.clip(base[y, 4].sum() / 330., .55, 1.35)
        for x in range(int(80 - hw), int(80 + hw) + 1):
            e = hw - abs(x - 80); c = mul(gold, .62 + .38 * lum) if 1.4 <= e < 2.6 else mul(cloth, lum * (1.12 if e < 1.4 else 1)); px(x, y, c)
        if y < 66 and y in (60, 63): pass
    # ── 난간 기둥과 화로
    for s in (-1, 1):
        cx = 80 + s * 42
        bricks(cx - 7, 56, cx + 7, H, (112, 110, 130), 8, 4, 60 + s); box(cx + 5, 56, cx + 7, H, (64, 62, 82)); box(cx - 9, 53, cx + 9, 56, (138, 136, 156)); box(cx - 9, 52, cx + 9, 53, (238, 242, 248)); box(cx - 9, 55, cx + 9, 56, (82, 80, 100))
        for x in (cx - 8, cx - 3, cx + 4, cx + 7): px(x, 53, (222, 228, 240))
        # 화로 그릇
        for i, (a, c) in enumerate(((7, (62, 54, 64)), (6, (86, 74, 82)), (5, (62, 54, 64)), (3, (44, 38, 50)))): box(cx - a, 46 + i, cx + a, 47 + i, c)
        box(cx - 2, 50, cx + 2, 52, (44, 38, 50)); box(cx - 7, 46, cx - 3, 47, (128, 106, 100))
        flame = ['.......r......', '...r..rr..r...', '...rr.rrr.r...', '..rroorrrrrr..', '..roooroooorr.', '.rrooyooyoorr.', '.rooyyyyyyoor.', '.rooyywwyyyoo.', '..oyywwwwyyo..']
        for j, row in enumerate(flame):
            for i, ch in enumerate(row if s < 0 else row[::-1]):
                if ch != '.': px(cx - 7 + i, 37 + j, dict(r=(206, 72, 36), o=(244, 132, 44), y=(255, 206, 92), w=(255, 246, 206))[ch])
    # ── 기사단 깃발: 깃대, 가로대, 청록 천, 금빛 검 문양
    for s in (-1, 1):
        cx = 80 + s * 62; box(cx - 1, 2, cx + 1, 58, (92, 70, 56)); box(cx, 2, cx + 1, 58, (62, 46, 42)); box(cx - 1, 0, cx + 1, 2, (240, 190, 92)); box(cx - 11, 7, cx + 11, 9, (104, 80, 62)); box(cx - 11, 8, cx + 11, 9, (66, 48, 42)); box(cx - 12, 6, cx - 10, 10, (232, 180, 84)); box(cx + 10, 6, cx + 12, 10, (196, 138, 58))
        for y in range(9, 47):
            for x in range(cx - 9, cx + 9):
                i = x - cx + 9; cut = 47 - max(0, 6 - abs(i - 8.5) * .9)            # 제비꼬리
                wave = int(round(math.sin(y / 5.) * .8)) if y > 14 else 0
                if y >= cut: continue
                fold = (i * 2 + (y // 9)) % 9; c = (38, 104, 116) if fold in (0, 1, 2, 3) else (52, 128, 138) if fold in (4, 5) else (28, 82, 96)
                if i in (1, 16) or y == 10 or cut - y <= 2 and cut - y > 1: c = (226, 172, 78) if i < 10 else (190, 136, 60)
                px(x + wave, y, c)
        g, d, w = (246, 198, 96), (196, 140, 60), (232, 236, 244)
        for y in range(16, 33): px(cx - 1, y, w); px(cx, y, (178, 188, 208))         # 검날(아래로)
        px(cx - 1, 33, w); box(cx - 5, 15, cx + 5, 16, g); box(cx - 5, 16, cx + 5, 17, d); px(cx - 6, 14, g); px(cx + 5, 14, d); box(cx - 1, 11, cx + 1, 15, (126, 84, 58)); box(cx - 1, 11, cx + 1, 12, g)
        for k in range(5): px(cx - 6 + k // 2, 20 + k * 2, g); px(cx + 5 - k // 2, 20 + k * 2, d); px(cx - 5 + k // 2, 21 + k * 2, d); px(cx + 4 - k // 2, 21 + k * 2, d)
    # ── 화로 불빛과 흩날리는 눈, 불티
    a = img.astype(float)
    for s in (-1, 1):
        cx = 80 + s * 42; d = np.hypot(XX - cx, (YY - 43) * 1.05); g = np.floor(np.clip(1 - d / 24., 0, 1) * 4 + BAYER[YY % 4, XX % 4] * .35 + .3) / 4.
        a = a + np.array([74, 34, 4]) * np.clip(g, 0, 1)[..., None] * .62
    a = np.clip(a, 0, 255)
    v = np.clip((np.abs(XX - 80) - 58) / 30., 0, 1) * .20 + np.clip((YY - 72) / 18., 0, 1) * .22; v = np.round(v * 9 + BAYER[YY % 4, XX % 4] * .3) / 9.; a *= (1 - np.clip(v, 0, .5))[..., None]
    img[:] = a.astype(int)
    for _ in range(46):
        x, y = R.randrange(W), R.randrange(0, 78); px(x, y, (244, 248, 252) if R.random() < .6 else (206, 218, 232)) if y < 62 or R.random() < .4 else None
    for s in (-1, 1):
        for _ in range(7): px(80 + s * 42 + R.randint(-7, 7), R.randint(24, 36), R.choice(((255, 196, 90), (244, 132, 44))))
    return img.astype(np.uint8)

def cut(width=200):
    """받은 그림을 오려 줄임: 마젠타를 빼고, 줄일 때 섞이지 않게 가운데값으로 고름 → 도트 한 칸이 약 5픽셀"""
    a = Image.open(SRC).convert('RGB'); m = np.asarray(a).astype(int); bg = (m[..., 0] > 170) & (m[..., 2] > 170) & (m[..., 1] < 110)
    ys, xs = np.where(~bg); x0, x1, y0, y1 = int(np.percentile(xs, .02)), int(np.percentile(xs, 99.98)) + 1, int(np.percentile(ys, .02)), int(np.percentile(ys, 99.98)) + 1
    k = (x1 - x0) / float(width); h = int(round((y1 - y0) / k)); out = np.zeros((h, width, 4), np.uint8)
    for j in range(h):
        for i in range(width):
            ya, yb = int(y0 + j * k), int(y0 + (j + 1) * k); xa, xb = int(x0 + i * k), int(x0 + (i + 1) * k); b = bg[ya:yb, xa:xb]
            if b.mean() >= .5: continue
            p = m[ya:yb, xa:xb][~b]; c = p[np.argmin(np.abs(p - np.median(p, 0)).sum(1))]
            if c[0] > c[1] + 60 and c[2] > c[1] + 60: c = np.array([30, 18, 40])                 # 가장자리에 남은 마젠타는 외곽선 빛깔로
            out[j, i] = (*c, 255)
    return Image.fromarray(out)

def compose():
    big = Image.fromarray(background()).resize((800, 450), 0).convert('RGBA'); art = cut(); feet = 320; x0, y0 = 300, feet - art.height
    sh = np.zeros((H, W), np.uint8); sh[((XX - 79.5) / 19.) ** 2 + ((YY - 63.4) / 2.4) ** 2 < 1] = 120                       # 발밑 그늘
    s = Image.new('RGBA', (W, H), (14, 12, 30, 255)); s.putalpha(Image.fromarray(sh)); big.alpha_composite(s.resize((800, 450), 0)); big.alpha_composite(art, (x0, y0)); return big.convert('RGB')

if __name__ == '__main__':
    im = compose()
    if 'write' in sys.argv: im.save(OUT); print(OUT)
    else: im.resize((1600, 900), 0).save('/home/claude/work/kc/splash.png'); im.crop((299, 0, 501, 450)).resize((606, 1350), 0).save('/home/claude/work/kc/splash_port.png')
