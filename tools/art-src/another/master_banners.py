# 어나더 마스터 전용 테마 배너 3장 (12-08 밤): 엔드리스 카지노 · 적뢰의 성 · 고대 기술 공방
#  160x80, interfaces/gacha.png 의 (0,400) (0,480) (0,560) — 시트는 256x640으로 늘어남
#  이름표 리본 셋: (160,152) (160,162) (160,172)
#  gacha/ui.py 의 도구(Canvas·ramp·glow·sparkle·gear)를 그대로 씀
# 실행: python3 master_banners.py [write]
import math, sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/gacha')
import ui
from ui import Canvas, hexc, mix, ramp, glow, sparkle, rays, bayer, _noise, gear, W, H, FX, FY, CARD_S, CARD_SB, CARD_BACK_S, COIN_S, PAL_S, ribbon
from PIL import Image

AMETHYST = [hexc('#2a1040'), hexc('#5a2a8a'), hexc('#9a5ad8'), hexc('#d6b0ff'), hexc('#f6ecff')]


def left_fade(cv, col):
    for y in range(H):
        for x in range(0, 72):
            k = (1 - x / 72.0) * 0.4
            if k > bayer(x, y) * 0.8:
                c = cv.get(x, y); cv.put(x, y, mix(c, col, 0.3))


def amethyst_shard(cv, x, y, h):
    """작은 자수정 조각: 위아래로 뾰족한 반투명 결정"""
    for k in range(-h, h + 1):
        w = h - abs(k)
        for dx in range(-(w // 2), w // 2 + 1):
            c = AMETHYST[3] if dx < 0 else AMETHYST[2]
            if abs(k) == h or (w // 2 == abs(dx)): c = AMETHYST[1]
            if k == -h + 1 and dx == 0: c = AMETHYST[4]
            cv.put(x + dx, y + k, c[:3] + (200,))


def banner_endless():
    """엔드리스 카지노: 픽업 자리로 끝없이 이어지는 금테 아치 회랑, 흑금 바둑판 바닥, 보랏빛 네온, 떠도는 카드·칩·자수정"""
    cv = Canvas(W, H)
    pal = [hexc('#06030a'), hexc('#0e0618'), hexc('#180a28'), hexc('#24103a'), hexc('#32184e'), hexc('#442264')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.8, (y - FY) * 1.2) / 115.0
            t = 0.9 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    # 바닥: 소실점(FX, FY)으로 모이는 금 줄(세로)과 멀수록 촘촘한 가로 줄
    fy0 = FY + 8
    for y in range(fy0, H):
        depth = (y - FY) / float(H - FY)
        for x in range(56, W):
            cv.put(x, y, mix(cv.get(x, y), hexc('#0a0610'), 0.55 + 0.3 * depth))
    for k in range(-7, 8):
        bx = FX + k * 22                       # 아래 끝 자리
        for y in range(fy0, H):
            t = (y - FY) / float(H - FY)
            x = int(round(FX + (bx - FX) * t))
            if 56 <= x < W: cv.put(x, y, hexc('#c8962a', int(90 + 140 * t)))
    d = 1.0
    while True:
        y = int(round(FY + (H - FY) * d))
        if y < fy0: break
        for x in range(56, W): cv.put(x, y, hexc('#a8781e', int(60 + 150 * d)))
        d *= 0.72
    # 끝없이 줄어드는 금테 아치 (가까운 것부터)
    for i in range(9):
        s = 0.86 ** i
        hw, top, bot = 62 * s, 46 * s, 40 * s
        x0, x1, y0, y1 = FX - hw, FX + hw, FY - top, FY + bot * 0.25
        col = mix(hexc('#ffd45a'), hexc('#3a2410'), i / 9.0)
        neon = mix(hexc('#c890ff'), hexc('#2a1040'), i / 9.0)
        for x in range(int(x0), int(x1) + 1):
            # 둥근 아치 윗변
            dx = (x - FX) / hw
            yy = y0 + (1 - math.sqrt(max(0, 1 - dx * dx))) * top * 0.35
            cv.put(x, int(yy), col); cv.put(x, int(yy) + 2, neon[:3] + (150,))
        for y in range(int(y0 + top * 0.35), int(y1) + 1):
            cv.put(int(x0), y, col); cv.put(int(x1), y, col)
            cv.put(int(x0) + 2, y, neon[:3] + (120,)); cv.put(int(x1) - 2, y, neon[:3] + (120,))
    glow(cv, FX, FY, 30, hexc('#c890ff'), 0.55)
    glow(cv, FX, FY, 14, hexc('#fff2d8'), 0.75)
    # 떠도는 카드·칩·금화·자수정
    for (cx, cy, rows) in [(148, 12, CARD_S), (84, 58, CARD_BACK_S), (150, 60, CARD_SB), (92, 10, CARD_S)]:
        cv.sprite(rows, PAL_S, cx - 3, cy - 4)
    for (cx, cy) in [(132, 30), (100, 64), (140, 70), (72, 40)]:
        cv.sprite(COIN_S, PAL_S, cx - 2, cy - 2)
    for (cx, cy, h) in [(78, 18, 4), (156, 36, 3), (126, 8, 3), (96, 36, 2), (66, 64, 3)]:
        amethyst_shard(cv, cx, cy, h)
    for (cx, cy, b) in [(104, 16, True), (130, 58, False), (146, 44, True), (88, 46, False), (120, 24, False)]:
        sparkle(cv, cx, cy, hexc('#f0e0ff'), b)
    left_fade(cv, hexc('#04020a'))
    return cv.im


def red_bolt(cv, pts, core='#fff0f0', mid='#ff5060', outer='#b01828'):
    for (a, b) in zip(pts, pts[1:]):
        steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        for k in range(steps + 1):
            x = int(round(a[0] + (b[0] - a[0]) * k / steps)); y = int(round(a[1] + (b[1] - a[1]) * k / steps))
            for dx in (-2, -1, 1, 2):
                cv.put(x + dx, y, hexc(mid if abs(dx) == 1 else outer, 150 if abs(dx) == 1 else 70))
            cv.put(x, y, hexc(core))


def banner_redthunder():
    """적뢰의 성: 핏빛 먹구름 하늘과 붉은 달, 붉은 테를 두른 검은 성, 붉은 벼락, 붉은 비"""
    cv = Canvas(W, H)
    sky = [hexc('#080204'), hexc('#140408'), hexc('#22060e'), hexc('#340a16'), hexc('#4a0e1e'), hexc('#661428')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.8, (y - FY) * 1.2) / 115.0
            t = 0.85 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            n = _noise(x, y * 1.6)
            if y < 36 and n > 0.12: t -= 0.2 * (1 - y / 36.0)
            if y < 30 and n > 0.45: t += 0.14
            cv.put(x, y, ramp(sky, t, x, y))
    # 붉은 달
    mx, my = 140, 14
    for y in range(my - 9, my + 10):
        for x in range(mx - 9, mx + 10):
            d = math.hypot(x - mx, y - my)
            if d <= 8.5:
                c = hexc('#e8504a') if d < 7 else hexc('#a02030')
                if _noise(x * 4, y * 4) > 0.4 and d < 7: c = hexc('#c83a3a')
                cv.put(x, y, c)
    glow(cv, mx, my, 16, hexc('#ff6060'), 0.35)
    # 붉은 비
    for i in range(70):
        x0 = (i * 37 + 11) % 175; y0 = (i * 53 + 7) % 90 - 10; ln = 3 + i % 3
        for k in range(ln):
            cv.put(x0 - k // 2, y0 + k, hexc('#d05060', 80))
    red_bolt(cv, [(104, -1), (99, 10), (106, 17), (98, 28), (107, 35), (101, 45), (110, 56)])
    red_bolt(cv, [(70, -1), (74, 8), (69, 15), (75, 24)])
    glow(cv, 104, 20, 22, hexc('#ff5060'), 0.35)
    # 성 (검은 실루엣, 붉은 테두리)
    sil = hexc('#0a0306'); rim = hexc('#c02838'); win = hexc('#ff6050')
    def solid(x, y):
        if y > 62 - (x - 118) * 0.18 and x >= 118: return True
        if y > 70 - (x - 100) * 0.4 and 100 <= x < 118: return True
        if 124 <= x <= 160 and y >= 42: return (y > 42 or (x % 4) < 2)
        for (cx, top, w) in ((129, 30, 4), (147, 20, 5), (157, 28, 3)):
            if cx - w <= x <= cx + w and y >= top:
                if y == top and (x - cx + w) % 3 == 2: return False
                return True
            if abs(x - cx) <= (y - (top - 10)) * w / 10.0 and top - 10 <= y < top: return True
        return False
    for y in range(H):
        for x in range(96, W):
            if solid(x, y):
                c = sil
                if not solid(x - 1, y) or not solid(x, y - 1): c = rim
                cv.put(x, y, c)
    for (wx, wy) in ((129, 36), (147, 27), (147, 35), (157, 34), (138, 50), (151, 48)):
        cv.put(wx, wy, win); cv.put(wx, wy + 1, hexc('#a02020'))
    glow(cv, FX, FY, 28, hexc('#ff7080'), 0.5)
    glow(cv, FX, FY, 13, hexc('#fff0f0'), 0.7)
    for (rx, ry) in ((78, 18), (86, 12), (62, 28)):
        for (dx, dy) in ((-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)):
            cv.put(rx + dx, ry + dy, hexc('#050102'))
    for (cx, cy, b) in [(88, 32, False), (124, 6, True), (72, 52, False), (92, 68, False)]:
        sparkle(cv, cx, cy, hexc('#ffd0d0'), b)
    left_fade(cv, hexc('#040102'))
    return cv.im


def banner_ancient():
    """고대 기술 공방: 녹청 이끼 낀 돌벽에 빛나는 청록 룬 회로, 픽업 뒤 거대한 고대 돌 톱니 고리, 부서진 돌기둥, 떠 있는 돌 조각"""
    cv = Canvas(W, H)
    pal = [hexc('#030807'), hexc('#071210'), hexc('#0c1c19'), hexc('#132824'), hexc('#1c3632'), hexc('#274642')]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * 0.85, (y - FY) * 1.15) / 110.0
            t = 0.9 - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))
    # 돌벽 블록 줄
    for y in range(0, H, 12):
        for x in range(58, W):
            cv.put(x, y, hexc('#0a1614', 170))
        off = 0 if (y // 12) % 2 == 0 else 9
        for x in range(58 + off, W, 18):
            for k in range(12): cv.put(x, y + k, hexc('#0a1614', 140))
    # 룬 회로: 벽을 따라 꺾이며 흐르는 청록 빛줄
    circuits = [[(60, 8), (78, 8), (78, 20), (92, 20)], [(160, 52), (146, 52), (146, 66), (124, 66)],
                [(152, 2), (152, 14), (136, 14)], [(64, 74), (86, 74), (86, 64)]]
    for path in circuits:
        for (a, b) in zip(path, path[1:]):
            steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
            for k in range(steps + 1):
                x = a[0] + (b[0] - a[0]) * k // steps; y = a[1] + (b[1] - a[1]) * k // steps
                cv.put(x, y, hexc('#8ff0e0')); cv.put(x + 1, y + 1, hexc('#2a8a80', 150))
        ex, ey = path[-1]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): cv.put(ex + dx, ey + dy, hexc('#c8fff4' if dx == dy == 0 else '#5ad0c0'))
    # 거대한 고대 돌 톱니 고리 (뒤) + 작은 톱니
    gear(cv, FX + 36, FY - 26, 14, 9, hexc('#7a8a80'), hexc('#4a5a52'), hexc('#26302c'), hexc('#0c1412'), 4, 0.2)
    gear(cv, FX, FY, 31, 14, hexc('#9aa89c'), hexc('#5e6e64'), hexc('#2e3a34'), hexc('#0e1a17'), 6, 0.1)
    # 톱니 고리에 새긴 룬 (청록 점)
    for i in range(14):
        a = i / 14.0 * 2 * math.pi + 0.3
        rx, ry = FX + math.cos(a) * 25, FY + math.sin(a) * 25
        cv.put(int(rx), int(ry), hexc('#8ff0e0'))
    glow(cv, FX, FY, 26, hexc('#5ae0d0'), 0.6)
    glow(cv, FX, FY, 12, hexc('#e8fffa'), 0.7)
    # 부서진 돌기둥 (오른쪽)
    for x in range(150, 158):
        top = 30 + (x * 7) % 5
        for y in range(top, H):
            c = hexc('#4e5e56') if x < 153 else hexc('#2e3a34')
            if x == 150: c = hexc('#7a8a80')
            cv.put(x, y, c)
    # 떠 있는 돌 조각 (밑에 청록 빛)
    for (sx, sy, w) in ((74, 30, 5), (134, 8, 4), (96, 70, 4), (66, 52, 3)):
        for k in range(w):
            for j in range(3 - (1 if k in (0, w - 1) else 0)):
                cv.put(sx + k, sy + j, hexc('#7a8a80') if j == 0 else hexc('#3e4c46'))
        for k in range(w): cv.put(sx + k, sy + 4, hexc('#5ad0c0', 120))
    # 이끼 (녹청)
    for i in range(40):
        x = 60 + (i * 41) % 100; y = 74 + (i * 17) % 6
        cv.put(x, y, hexc('#3a8a6a', 180))
    for (cx, cy, b) in [(86, 12, True), (120, 74, False), (70, 40, False), (104, 6, False)]:
        sparkle(cv, cx, cy, hexc('#d8fff6'), b)
    left_fade(cv, hexc('#010403'))
    return cv.im


BANNERS = [banner_endless, banner_redthunder, banner_ancient]
RIBBONS = [(hexc('#b47ae8'), hexc('#7a44b0'), hexc('#4a2070')),    # 엔드리스 카지노: 자수정
           (hexc('#e04050'), hexc('#a01e2c'), hexc('#5e0e18')),    # 적뢰의 성: 진홍
           (hexc('#4ac0b0'), hexc('#2a8078'), hexc('#164a44'))]    # 고대 기술 공방: 청록

if __name__ == '__main__':
    A = ui.A + 'interfaces/gacha.png'
    ims = [f() for f in BANNERS]
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        sh = Image.open(A).convert('RGBA')
        if sh.height < 640:
            big = Image.new('RGBA', (256, 640), (0, 0, 0, 0)); big.paste(sh, (0, 0)); sh = big
        for i, im in enumerate(ims):
            sh.paste(Image.new('RGBA', (160, 80), (0, 0, 0, 0)), (0, 400 + i * 80)); sh.alpha_composite(im, (0, 400 + i * 80))
        for i, r in enumerate(RIBBONS):
            sh.paste(Image.new('RGBA', (46, 10), (0, 0, 0, 0)), (160, 152 + i * 10)); sh.alpha_composite(ribbon(*r), (160, 152 + i * 10))
        sh.save(A); print('written', sh.size)
    out = Image.new('RGBA', (160, 80 * 3 + 4), (40, 40, 40, 255))
    for i, im in enumerate(ims): out.alpha_composite(im, (0, i * 82))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).save('/tmp/master_banners.png')
