# 30층 보스 방에 덧그리는 것 (12-28): 바닥 끝의 돌 난간과 시간의 원
#   rift_fence.png  16x16, 가로 = 이어진 쪽(북1·동2·남4·서8 더한 값), 세로 = 보통·기둥·부서짐. 빛깔은 원작 드워프 도시 벽(tiles_city.png)에서
#   time_circle.png 48x48(3x3 타일) 8장 x 2줄: 느린 원(보라, 바늘이 느리게 거꾸로)·빠른 원(하늘빛, 바늘이 빠르게)
#   python3 arena.py [write] [확인.png]
import math, os, random, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
HI, LT, MD, DK, SH, BK = [hx(c) for c in ('e6d6c0', 'd0bca3', 'b2988a', '8d766e', '5f4e4c', '2c2630')]
def fence(mask, kind):
    im = Image.new('RGBA', (16, 16)); P = im.putpixel
    def p(x, y, c, a=255):
        if 0 <= x < 16 and 0 <= y < 16: P((x, y), c + (a,))
    rnd = random.Random(mask * 7 + kind); gap = set()
    if kind == 2: gap = set(range(9, 14)) if mask & 2 else set(range(2, 7))
    if mask & 5:                                    # 세로로 이어지는 난간: 위에서 내려다본 두꺼운 줄
        for y in range(0 if mask & 1 else 6, 16 if mask & 4 else 10):
            if kind == 2 and mask & 5 == 5 and 5 <= y <= 9: continue
            for x, c in zip(range(5, 12), (BK, HI, LT, LT, MD, DK, BK)): p(x, y, c, 255 if x not in (5, 11) else 120)
            if y % 4 == 3: [p(x, y, c) for x, c in ((6, MD), (7, MD), (8, MD), (9, DK), (10, SH))]
    if mask & 10:                                   # 가로로 이어지는 난간: 윗돌·작은 기둥·아랫돌
        for x in range(0 if mask & 8 else 7, 16 if mask & 2 else 9):
            if x in gap: continue
            p(x, 3, BK, 130)
            for y, c in ((4, HI), (5, LT), (6, MD), (7, DK), (12, LT), (13, MD), (14, BK)): p(x, y, c)
            for y in range(8, 12): p(x, y, (LT if x % 4 == 1 else DK) if x % 4 in (1, 2) else BK, 255 if x % 4 in (1, 2) else 150)
        if gap:
            for x in gap:
                if rnd.random() < .6: p(x, 13, MD); p(x, 14, SH)
                if rnd.random() < .3: p(x, 12, LT)
    if kind == 1 or mask not in (5, 10):             # 모퉁이와 사이사이의 기둥
        for y in range(1, 15):
            for x in range(4, 12):
                if y < 4: c = HI if y == 1 else LT if y == 2 else MD
                elif y > 11: c = LT if y == 12 else MD if y == 13 else SH
                else: c = BK if x in (4, 11) else (HI, LT, LT, MD, MD, DK)[x - 5]
                p(x, y, c, 140 if c == BK else 255)
        for x in range(4, 12): p(x, 15, BK, 150); 
        p(7, 7, hx('a868ff')); p(8, 7, hx('d6a0ff')); p(7, 8, hx('7838d4')); p(8, 8, hx('a868ff'))
    if kind == 2:                                    # 부서진 자리에 남은 시공의 빛
        for _ in range(3): x, y = rnd.randrange(3, 13), rnd.randrange(4, 13); p(x, y, hx('a868ff')); p(x + 1, y, hx('e4ccff'))
    return im
def circle(fast, f):
    im = Image.new('RGBA', (48, 48)); L = [hx(c) for c in (('2a8acc', '66e0ff', 'e0faff') if fast else ('6a3ac0', 'a868ff', 'ecd8ff'))]
    def d(x, y, c, a):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < 48 and 0 <= y < 48 and im.getpixel((x, y))[3] <= a: im.putpixel((x, y), c + (a,))
    for y in range(48):
        for x in range(48):
            r = math.hypot(x + .5 - 24, y + .5 - 24)
            if r < 21.5: im.putpixel((x, y), L[0] + (46,))
            if 21.2 <= r < 22.4: im.putpixel((x, y), L[1] + (210,))
            elif 18.2 <= r < 19.1 and (int(math.degrees(math.atan2(y - 23.5, x - 23.5)) // 10) + (f if fast else 0)) % 3: im.putpixel((x, y), L[1] + (130,))
    for k in range(12):
        a = k * math.pi / 6
        for q in ((13.5, 14.5, 15.5, 16.5) if k % 3 == 0 else (15.5, 16.5)): d(24 + math.cos(a) * q, 24 + math.sin(a) * q, L[2], 220)
    t = f / 8 * 2 * math.pi; m = t - math.pi / 2 if fast else -t / 4 - math.pi / 2; h = (t / 4 + .8) if fast else (.6 - t / 16)
    if fast: h = f / 8 * math.pi / 6 + .5
    for a, n, c in ((m, 13, L[2]), (h, 8, L[1])):
        for i in range(n * 2): d(24 + math.cos(a) * i / 2, 24 + math.sin(a) * i / 2, c, 235)
    for x, y in ((23, 23), (24, 23), (23, 24), (24, 24)): im.putpixel((x, y), (255, 255, 255, 240))
    if fast:                                         # 빠른 원: 도는 쪽으로 나는 화살촉 넷
        for k in range(4):
            a = t + k * math.pi / 2
            for s in (-1, 0, 1): d(24 + math.cos(a - abs(s) * .12) * (10.5 + s * 1.6), 24 + math.sin(a - abs(s) * .12) * (10.5 + s * 1.6), L[2], 200)
    return im
if __name__ == '__main__':
    F = Image.new('RGBA', (256, 48)); [F.paste(fence(m, k), (m * 16, k * 16)) for m in range(16) for k in range(3)]
    T = Image.new('RGBA', (384, 96)); [T.paste(circle(r == 1, f), (f * 48, r * 48)) for r in range(2) for f in range(8)]
    if 'write' in sys.argv: F.save(os.path.join(A, 'environment', 'custom_tiles', 'rift_fence.png')); T.save(os.path.join(A, 'effects', 'time_circle.png')); print('write')
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            fl = Image.open(os.path.join(A, 'environment', 'tiles_city.png')).convert('RGBA').crop((0, 0, 16, 16)); W = Image.new('RGBA', (384, 260), (10, 8, 16, 255))
            M = ['.........', '.6aaaac..', '.5....3c.', '.5.....5.', '.3aaaaa9.']
            for y, r in enumerate(M):
                for x, ch in enumerate(r):
                    if ch == '.' and not (1 < x < 7 and 1 < y < 4): continue
                    W.paste(fl, (x * 16, y * 16))
                    if ch != '.': W.alpha_composite(fence(int(ch, 16), 2 if (x, y) in ((4, 1), (1, 3)) else 1 if (x + y) % 3 == 0 else 0), (x * 16, y * 16))
            for i in range(9): [W.paste(fl, (160 + i * 16, j * 16)) for j in range(6)]
            W.alpha_composite(T.crop((0, 0, 48, 48)), (168, 8)); W.alpha_composite(T.crop((96, 48, 144, 96)), (232, 8)); W.alpha_composite(F, (0, 110)); W.alpha_composite(T, (0, 162)); W.resize((1536, 1040), 0).convert('RGB').save(a)
