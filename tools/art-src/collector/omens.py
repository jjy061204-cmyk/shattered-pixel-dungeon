# 유물수집가 고유 능력 그림 (12-26)
#   예지의 부적 '한 수 앞' 표식 → interfaces/foresight.png  9x9 두 장 (맞음 · 빗나감)
#   모래시계 '멈춘 자리' 바닥 → effects/still_sand.png  48x48 여섯 장 (0~3 퍼짐, 4 멈춤, 5 흩어짐)
# python3 omens.py [확인.png] [write]
import sys, math, os, random
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../core/src/main/assets'))

HIT = """
..OOOOO..
.ORRRRwO.
ORRRRwsWO
OrRRwsWRO
OgRwsWRRO
OrgsWRRrO
OrkgrRrrO
.OkrgrrO.
..OOOOO..
"""
MISS = """
..OOOOO..
.OBBBWWO.
OBBBBBBWO
OWWWWWWBO
OBBBBBBBO
OBWWWWBBO
ObbbbbWbO
.ObbWWbO.
..OOOOO..
"""
PAL = {'O': (24, 18, 22, 255), 'R': (214, 52, 40, 255), 'r': (150, 28, 30, 255), 'w': (255, 255, 255, 255), 's': (222, 226, 232, 255),
       'W': (240, 246, 255, 255), 'g': (246, 196, 72, 255), 'k': (120, 74, 34, 255),
       'B': (92, 128, 172, 255), 'b': (62, 88, 128, 255)}
PAL_HIT = dict(PAL, W=(168, 172, 184, 255))

def grid(txt, pal):
    rows = txt.strip('\n').split('\n')
    im = Image.new('RGBA', (9, 9))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal: im.putpixel((x, y), pal[c])
    return im

def marks():
    im = Image.new('RGBA', (18, 9))
    im.paste(grid(HIT, PAL_HIT), (0, 0)); im.paste(grid(MISS, PAL), (9, 0))
    return im

# 모래로 그린 시계판: 바깥 고리(모래알이 성기게) · 눈금 열둘 · 열두 시에 멈춘 두 바늘
SAND = [(110, 78, 40), (158, 116, 60), (204, 160, 88), (236, 204, 132), (255, 238, 188)]
def dial(grow, fade, seed=7):
    im = Image.new('RGBA', (48, 48))
    rnd = random.Random(seed)
    cx = cy = 23.5
    def put(x, y, tone, a):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < 48 and 0 <= y < 48 and a > 0:
            old = im.getpixel((x, y))
            if a >= old[3]: im.putpixel((x, y), SAND[tone] + (int(a),))
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy); n = rnd.random(); m = rnd.random()
            if d > 23.4: continue
            if d > 23.4 * grow + 0.5: continue
            keep = 1 - fade * (0.35 + 0.65 * n)
            if keep <= 0.05: continue
            if 20.6 <= d <= 22.4:                       # 고리
                if n < 0.86: put(x, y, 3 if m < .25 else 2 if m < .75 else 1, 205 * keep)
            elif 18.9 <= d < 19.7:                      # 안쪽 가는 고리
                if n < 0.5: put(x, y, 1, 120 * keep)
            elif d < 18.9 and n < 0.10:                 # 흩어진 모래알
                put(x, y, 2 if m < .5 else 1, 120 * keep)
            elif d > 22.4 and n < 0.22: put(x, y, 1, 110 * keep)
    if grow > 0.8:
        k = 1 - fade
        for h in range(12):
            a = math.pi / 6 * h
            r0, r1 = (15.2, 18.2) if h % 3 == 0 else (17.0, 18.2)
            r = r0
            while r <= r1:
                put(cx + math.sin(a) * r, cy - math.cos(a) * r, 4 if h % 3 == 0 else 3, 230 * k); r += 0.5
        for ang, ln in ((0.0, 13), (math.radians(120), 8.5)):   # 멈춘 바늘
            r = 0
            while r <= ln:
                put(cx + math.sin(ang) * r, cy - math.cos(ang) * r, 4 if r > ln - 2 else 3, 235 * k); r += 0.5
        for dx in (0, 1):
            for dy in (0, 1): put(23 + dx, 23 + dy, 4, 245 * k)
    return im

def sand():
    im = Image.new('RGBA', (48 * 6, 48))
    for i, (g, f) in enumerate(((0.3, 0), (0.6, 0), (0.9, 0.1), (1, 0), (1, 0), (1, 0.55))):
        im.paste(dial(g, f), (48 * i, 0))
    return im

if __name__ == '__main__':
    args = sys.argv[1:]
    a, b = marks(), sand()
    if 'write' in args:
        a.save(ROOT + '/interfaces/foresight.png'); b.save(ROOT + '/effects/still_sand.png')
    for p in args:
        if p.endswith('.png'):
            z = Image.new('RGBA', (48 * 6 * 4, 48 * 4 + 9 * 16 + 20), (74, 74, 70, 255))
            z.alpha_composite(a.resize((18 * 16, 9 * 16), 0), (10, 5))
            z.alpha_composite(a.resize((18 * 4, 9 * 4), 0), (340, 5))
            z.alpha_composite(b.resize((b.width * 4, b.height * 4), 0), (0, 9 * 16 + 15))
            z.save(p)
