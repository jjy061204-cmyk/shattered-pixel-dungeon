"""소환사 갑옷 능력 '이차원의 문' — 보관해 둔 마법궁 옛 마법진(saved_fx/arcane_big_ring 1판)의 테를 그대로 문틀로 쓰고 안에 밤하늘을 채움
python3 gate.py [확인.png]  →  effects/dimension_gate.png  32x40 13장 (0~3 열림 · 4~9 열려 있음 · 10~12 닫힘), 1배 도트"""
from PIL import Image
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../../../core/src/main/assets/effects/dimension_gate.png')
SRC = Image.open(os.path.join(HERE, '../saved_fx/arcane_big_ring/v1_violet_blue.png')).convert('RGBA')
W, H, N = 32, 40, 13
CX, CY = 15.5, 19.5
def ring(k):
    """원본 k번째 마법진에서 가운데 빛줄기를 뺀 테만 (타원 띠)"""
    c = SRC.crop((k * 48, 0, k * 48 + 48, 48)); o = Image.new('RGBA', (W, H)); s, d = c.load(), o.load()
    ys = [y for y in range(48) for x in range(48) if s[x, y][3] and abs(y - 23.5) > 2]; xs = [x for x in range(48) if s[x, 20][3] or s[x, 27][3]]
    t, b = min(ys), max(ys); l, r = min(xs), max(xs); mx = (l + r) / 2; my = (t + b) / 2; rx, ry = (r - l) / 2 + .5, (b - t) / 2 + .5
    for y in range(t, b + 1):
        for x in range(l, r + 1):
            e = math.hypot((x - mx) / rx, (y - my) / ry)
            p = s[x, y]
            if e < .62 or e > 1.06: continue
            if not p[3] or abs(y - 23.5) <= 2 and e < .8:      # 빛줄기가 지나던 자리는 위아래 칸으로 메움
                if abs(y - 23.5) <= 2 and e > .66: p = s[x, int(20 if y < 24 else 27)]
                else: continue
            if p[3]: d[int(round(x - mx + CX)), int(round(y - my + CY))] = p
    return o, rx, ry
def boost(im, k):
    o = im.copy(); p = o.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = p[x, y]
            if a: p[x, y] = (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), min(255, int(a * 1.5)))
    return o
NIGHT = [(14, 10, 34), (24, 18, 58), (40, 30, 92), (66, 52, 140)]
random.seed(11)
STARS = [(random.uniform(0, math.pi * 2), random.uniform(.15, .95), random.random()) for _ in range(9)]
def inside(im, rx, ry, phase, seed=0):
    """안쪽: 가장자리가 밝고 가운데가 깊은 밤, 소용돌이 띠 둘과 가라앉는 별"""
    p = im.load()
    for y in range(H):
        for x in range(W):
            u, v = (x - CX) / (rx * .86), (y - CY) / (ry * .9); e = math.hypot(u, v)
            if e > 1 or p[x, y][3] > 150: continue
            a = math.atan2(v, u); sw = math.sin(a * 2 + e * 5.2 - phase * 2 * math.pi)
            k = 3 if e > .86 else 2 if sw > .55 and e > .22 else 1 if sw > -.2 else 0
            p[x, y] = NIGHT[k] + (232,)
    for a, r, q in STARS:
        r2 = (r - phase * (1 if q < .5 else 2)) % 1.0
        x, y = int(round(CX + math.cos(a + r2) * r2 * rx * .66)), int(round(CY + math.sin(a + r2) * r2 * ry * .74))
        if math.hypot((x - CX) / (rx * .74), (y - CY) / (ry * .82)) < .84: p[x, y] = (200, 190, 255, 255) if q < .4 else (130, 150, 250, 255) if q < .75 else (90, 228, 255, 255)
frames = []
for k in (1, 2, 3):
    im, rx, ry = ring(k); im = boost(im, 1.15); inside(im, rx, ry, 0); frames.append(im)
frames.append(frames[2])
big, rx, ry = ring(4)
for i in range(6):
    im = boost(big, 1.2 + .12 * math.sin(i / 6 * 2 * math.pi)); inside(im, rx, ry, i / 6); frames.append(im)
for k in (5, 2, 1):
    im, a, b = ring(k); im = boost(im, .95); inside(im, a, b, .3); frames.append(im)
sheet = Image.new('RGBA', (W * N, H))
for i, f in enumerate(frames): sheet.paste(f, (i * W, 0))
sheet.save(OUT)
if len(sys.argv) > 1:
    bg = Image.new('RGBA', sheet.size, (74, 70, 66, 255)); bg.alpha_composite(sheet); bg.resize((sheet.width * 4, H * 4), 0).save(sys.argv[1])
