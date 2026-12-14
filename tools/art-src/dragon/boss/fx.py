# 붉은 고룡 공격 이펙트 시트 (effects/dragon_fx.png)
#  32x32 칸(게임 안에서는 1/2배 = 한 칸 크기), 6프레임 x 7줄. 손으로 찍는 도트 (안티에일리어싱 없음)
#   0 물기: 위아래 송곳니 줄이 맞물림   1 할퀴기: 발톱 자국 세 줄이 그어짐
#   2 날개 바람: 휘어진 바람 줄기가 위로 밀려감 (아래로는 뒤집어 씀)
#   3 꼬리: 세로로 휩쓰는 먼지 초승달    4 내려찍기: 바닥 금 + 먼지 고리
#   5 불씨: 불꽃이 튀며 퍼짐             6 비늘 파편: 붉은 비늘 조각이 흩어짐 (부위가 부서질 때)
import os, sys, math, random
from PIL import Image

N, F = 32, 6
ROWS = 7
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

OL = (40, 10, 14, 255)
CREAM = [(150, 108, 70, 255), (206, 164, 112, 255), (238, 208, 160, 255), (255, 244, 220, 255)]
FIRE = [(150, 30, 20, 255), (214, 70, 30, 255), (246, 136, 44, 255), (255, 208, 90, 255), (255, 246, 200, 255)]
WIND = [(232, 216, 186, 150), (246, 236, 214, 210), (255, 252, 240, 240)]
DUST = [(120, 96, 80, 150), (168, 140, 116, 190), (206, 184, 158, 220)]
SCALE = [(70, 12, 20, 255), (130, 26, 34, 255), (190, 50, 48, 255), (236, 104, 76, 255)]

def blank():
    return Image.new('RGBA', (N, N), (0, 0, 0, 0))

def put(im, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < N and 0 <= y < N and c is not None:
        im.putpixel((x, y), c)

def fade(c, a):
    return (c[0], c[1], c[2], int(c[3] * a))

def fang(im, x, y, h, down, a=1.0):
    # 송곳니 하나: 뿌리 3칸 폭 → 끝 1칸, 외곽선
    d = 1 if down else -1
    for k in range(h):
        w = 1 if k >= h - 2 else (2 if k >= h // 2 else 3)
        yy = y + d * k
        for i in range(-1, w + 1):
            put(im, x + i - w // 2, yy, fade(OL, a))
        for i in range(w):
            c = CREAM[3] if i == 0 and k < h - 1 else CREAM[2 if k < h - 2 else 1]
            put(im, x + i - w // 2, yy, fade(c, a))
    put(im, x, y + d * h, fade(OL, a))

def bite(f):
    im = blank()
    close = [0.0, 0.35, 0.75, 1.0, 1.0, 1.0][f]
    a = [1, 1, 1, 1, 0.7, 0.35][f]
    gap = int(round(12 * (1 - close)))
    top = 16 - 6 - gap // 2
    bot = 16 + 6 + gap // 2
    # 잇몸 (어두운 띠)
    for x in range(5, 27):
        put(im, x, top - 2, fade(OL, a)); put(im, x, top - 1, fade((120, 24, 30, 255), a))
        put(im, x, bot + 2, fade(OL, a)); put(im, x, bot + 1, fade((120, 24, 30, 255), a))
    for i, x in enumerate((7, 12, 17, 22)):
        fang(im, x + (1 if i % 2 else 0), top, 7 if i in (0, 3) else 6, True, a)
    for i, x in enumerate((9, 14, 19, 24)):
        fang(im, x, bot, 6 if i in (0, 3) else 5, False, a)
    if f == 3:
        for x in range(4, 28, 2):
            put(im, x, 16, (255, 255, 240, 230))
    return im

def claw(f):
    im = blank()
    grow = [0.3, 0.7, 1.0, 1.0, 1.0, 1.0][f]
    a = [1, 1, 1, 0.8, 0.5, 0.25][f]
    for k, off in enumerate((-8, 0, 8)):
        L = int(26 * grow)
        x0, y0 = 4 + off, 3
        for t in range(L):
            x = x0 + t * 0.75; y = y0 + t
            wdt = 1 if t < 3 or t > L - 4 else 2
            for j in range(-1, wdt + 1):
                c = OL if j in (-1, wdt) else (FIRE[4] if j == 0 else FIRE[3])
                put(im, x + j, y, fade(c, a))
    return im

def wind(f):
    im = blank()
    a = [0.6, 1, 1, 0.9, 0.6, 0.3][f]
    rise = f * 4
    for k, (x0, ln) in enumerate(((6, 14), (14, 18), (22, 12), (10, 9), (19, 10))):
        y0 = 28 - rise - (k % 2) * 6
        for t in range(ln):
            x = x0 + 2.2 * math.sin((t + f * 2 + k) / 3.0)
            y = y0 - t
            c = WIND[2] if t < 2 else WIND[1] if t < ln // 2 else WIND[0]
            put(im, x, y, fade(c, a))
    return im

def tail(f):
    im = blank()
    a = [0.8, 1, 1, 0.8, 0.55, 0.3][f]
    sweep = [0.25, 0.55, 0.85, 1.0, 1.0, 1.0][f]
    for r, c in ((14, DUST[0]), (12, DUST[1]), (10, DUST[2])):
        for t in range(int(40 * sweep)):
            ang = -math.pi / 2 + t / 40 * math.pi
            x = 4 + r * math.cos(ang) * 0.8
            y = 16 + r * math.sin(ang)
            put(im, x, y, fade(c, a))
    random.seed(f + 30)
    for _ in range(6 + f * 2):
        x = random.randint(8, 26); y = random.randint(3, 29)
        put(im, x, y, fade(DUST[random.randint(0, 2)], a))
    return im

def slam(f):
    im = blank()
    a = [1, 1, 1, 0.85, 0.6, 0.35][f]
    random.seed(7)
    # 금: 가운데서 뻗는 들쭉날쭉한 선
    for k in range(6):
        ang = k / 6 * 2 * math.pi + 0.3
        L = min(15, 4 + f * 4)
        x, y = 16.0, 16.0
        for t in range(L):
            x += math.cos(ang) + random.uniform(-0.5, 0.5); y += math.sin(ang) * 0.7 + random.uniform(-0.5, 0.5)
            put(im, x, y, fade(OL, a))
            put(im, x, y + 1, fade((90, 60, 50, 255), a * 0.7))
    # 먼지 고리
    r = 4 + f * 2.4
    for t in range(48):
        ang = t / 48 * 2 * math.pi
        put(im, 16 + r * math.cos(ang), 16 + r * math.sin(ang) * 0.6, fade(DUST[2 if t % 3 else 1], a * (1 - f / 7)))
    return im

def ember(f):
    im = blank()
    a = [1, 1, 1, 0.9, 0.6, 0.3][f]
    random.seed(11)
    r = [3, 6, 9, 11, 12, 12][f]
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 16, (y - 18) * 1.2)
            flick = 1.5 * math.sin(x * 1.7 + f) + 1.2 * math.cos(y * 1.3 + f * 2)
            if d + flick < r:
                k = d / max(r, 1)
                c = FIRE[4] if k < 0.25 else FIRE[3] if k < 0.5 else FIRE[2] if k < 0.75 else FIRE[1]
                if f >= 3 and k < 0.5: c = FIRE[2]
                put(im, x, y - (f // 2), fade(c, a))
    for _ in range(5 + f * 2):
        x = random.randint(4, 28); y = random.randint(2, 20 - f)
        put(im, x, y, fade(FIRE[3 if random.random() < 0.5 else 4], a))
    return im

def shatter(f):
    im = blank()
    a = [1, 1, 1, 0.9, 0.6, 0.3][f]
    random.seed(5)
    for k in range(9):
        ang = k / 9 * 2 * math.pi + random.uniform(-0.3, 0.3)
        sp = random.uniform(2.0, 2.8)
        x = 16 + math.cos(ang) * (2 + f * sp); y = 16 + math.sin(ang) * (2 + f * sp) + f * f * 0.25
        # 비늘 조각: 3x2 마름모
        for dx, dy, c in ((0, 0, SCALE[2]), (1, 0, SCALE[3]), (-1, 0, SCALE[1]), (0, 1, SCALE[1]), (0, -1, SCALE[3])):
            put(im, x + dx, y + dy, fade(c, a))
        put(im, x + 2, y, fade(OL, a)); put(im, x - 2, y, fade(OL, a))
    return im

def main():
    sheet = Image.new('RGBA', (N * F, N * ROWS), (0, 0, 0, 0))
    for r, fn in enumerate((bite, claw, wind, tail, slam, ember, shatter)):
        for f in range(F):
            sheet.alpha_composite(fn(f), (f * N, r * N))
    sheet.save(os.path.join(OUT, 'dragon_fx.png'))
    prev = Image.new('RGBA', sheet.size, (110, 100, 96, 255))
    prev.alpha_composite(sheet)
    prev.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(os.path.join(OUT, 'dragon_fx_preview.png'))

if __name__ == '__main__':
    main()
