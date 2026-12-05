# 뱀파이어 성배 기술 이펙트 시트: effects/vampire_fx.png (48x48 칸, 8장 x 18줄)
import math, random
from PIL import Image, ImageDraw
S, N = 48, 8
OUT = (38, 2, 12)          # 외곽선
DK  = (96, 8, 28)          # 어두운 피
MD  = (176, 18, 44)        # 피
BR  = (236, 48, 72)        # 밝은 피
HL  = (255, 150, 160)      # 하이라이트
WH  = (255, 240, 240)
BONE= (246, 240, 232); BONE_S = (190, 176, 190)
BAT = (124, 44, 104); BAT_D = (24, 6, 28)
GOLD= (255, 214, 96); GOLD_D = (214, 140, 40)
PUR = (44, 12, 52)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def new(): return Image.new('RGBA', (S, S), (0, 0, 0, 0))
def A(c): return c + (255,)
def outline(im, col=OUT):
    px = im.load(); o = im.copy(); po = o.load()
    for y in range(S):
        for x in range(S):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < S and 0 <= Y < S and px[X, Y][3] > 0:
                        po[x, y] = A(col); break
    return o
def dither(im, lvl):
    # lvl 0 = 그대로, 1 = 모두 지움 (픽셀 단위로 흩어지며 사라짐)
    if lvl <= 0: return im
    px = im.load()
    for y in range(S):
        for x in range(S):
            if BAYER[y % 4][x % 4] < lvl * 16: px[x, y] = (0, 0, 0, 0)
    return im
def circ(d, cx, cy, r, col): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=A(col))
def ring(d, cx, cy, r, w, col):
    for i in range(int(w)): d.ellipse([cx - r + i, cy - r + i, cx + r - i, cy + r - i], outline=A(col))
def drop(d, x, y, r=1, col=BR):
    d.ellipse([x - r, y - r, x + r, y + r], fill=A(col))
    if r >= 1: d.point((x - r + 0, y - r + 0), fill=A(HL)) if r > 1 else None
def lerp(a, b, t): return a + (b - a) * t
def ease(t): return 1 - (1 - t) ** 2
def stamp(im, grid, pal, x, y, flip=False, sc=1):
    px = im.load()
    for j, row in enumerate(grid):
        r = row[::-1] if flip else row
        for i, ch in enumerate(r):
            if ch in pal:
                for a in range(sc):
                    for b in range(sc):
                        X, Y = int(x) + i * sc + a, int(y) + j * sc + b
                        if 0 <= X < S and 0 <= Y < S: px[X, Y] = A(pal[ch])

BAT_A = ["X.......X", "XX.X.X.XX", "XXXXXXXXX", ".XXrXrXX.", "...XXX..."]
BAT_B = [".........", "...X.X...", ".XXXXXXX.", "XXXrXrXXX", "X..XXX..X"]
BPAL = {'X': BAT, 'r': (255, 60, 70)}
def bat(im, cx, cy, flap, flip=False, sc=1):
    g = BAT_A if flap else BAT_B
    stamp(im, g, BPAL, cx - 4.5 * sc, cy - 2.5 * sc, flip, sc)
HEART = [".XX.XX.", "XhXXXXX", "XhXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]

def fang(d, x, y, h, w=3, up=False):
    if up: d.polygon([(x - w, y), (x + w, y), (x, y - h)], fill=A(BONE)); d.line([(x + 1, y - 1), (x + w - 1, y - 1)], fill=A(BONE_S))
    else:  d.polygon([(x - w, y), (x + w, y), (x, y + h)], fill=A(BONE)); d.line([(x + 1, y + 1), (x + w - 1, y + 1)], fill=A(BONE_S))

def splatter(d, cx, cy, t, n, seed, reach=20, grav=6):
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, math.tau); sp = rnd.uniform(0.5, 1.0); r = rnd.choice([0, 1, 1, 2])
        x = cx + math.cos(a) * reach * sp * ease(t); y = cy + math.sin(a) * reach * sp * ease(t) + grav * t * t
        d.ellipse([x - r, y - r, x + r, y + r], fill=A(rnd.choice([BR, MD, MD])))

# 0 흡혈: 위아래 송곳니가 닫히고 피가 튐
def f_bite(i):
    im = new(); d = ImageDraw.Draw(im)
    if i <= 3:
        t = [0, 0.45, 0.85, 1][i]
        uy = lerp(6, 15, t); ly = lerp(42, 33, t)
        d.arc([10, uy - 8, 38, uy + 6], 180, 360, fill=A(MD), width=2)
        d.arc([13, ly - 5, 35, ly + 7], 0, 180, fill=A(MD), width=2)
        fang(d, 17, uy, 10); fang(d, 31, uy, 10)
        fang(d, 21, ly, 6, 2, True); fang(d, 27, ly, 6, 2, True)
        if i == 3:
            for a in range(0, 360, 45):
                d.line([(24 + math.cos(math.radians(a)) * 4, 24 + math.sin(math.radians(a)) * 3), (24 + math.cos(math.radians(a)) * 8, 24 + math.sin(math.radians(a)) * 6)], fill=A(WH))
            circ(d, 24, 24, 2, BR)
        im = outline(im)
    else:
        t = (i - 3) / 4
        uy, ly = 15 - 3 * t, 33 + 3 * t
        fang(d, 17, uy, 10); fang(d, 31, uy, 10); fang(d, 21, ly, 6, 2, True); fang(d, 27, ly, 6, 2, True)
        im = dither(outline(im), 0.25 + 0.75 * t)
        sp = new(); splatter(ImageDraw.Draw(sp), 24, 24, t, 12, 7, 19)
        sp = dither(outline(sp), max(0, t - 0.5) * 1.6)
        im.alpha_composite(sp)
    return im

# 1 핏빛 날개: 박쥐 날개가 펼쳐지며 솟구침
def wing(d, s, yo, col, sign):
    pts = [(1, 22), (8 * s, 11), (21 * s, 9), (18 * s, 19), (14 * s, 16), (12 * s, 26), (8 * s, 21), (5 * s, 31), (1, 28)]
    d.polygon([(24 + sign * x, y + yo) for x, y in pts], fill=A(col))
    for ex, ey in ((18 * s, 19), (12 * s, 26), (5 * s, 31)):
        d.line([(24 + sign * 8 * s, 11 + yo), (24 + sign * ex, ey + yo)], fill=A(BR))
    d.line([(24 + sign * 1, 22 + yo), (24 + sign * 8 * s, 11 + yo), (24 + sign * 21 * s, 9 + yo)], fill=A(HL))
def f_wings(i):
    im = new(); d = ImageDraw.Draw(im)
    s = [0.3, 0.6, 0.9, 1.0, 1.0, 0.95, 0.9, 0.85][i]
    yo = [8, 5, 2, 0, -2, -4, -7, -10][i]
    wing(d, s, yo, DK, 1); wing(d, s, yo, DK, -1)
    im = outline(im)
    d = ImageDraw.Draw(im)
    if i >= 2:
        for k, x in enumerate((14, 24, 34)):
            y0 = 36 + yo + (k % 2) * 3
            d.line([(x, y0), (x, y0 + 4 + i)], fill=A(MD))
    return dither(im, [0, 0, 0, 0, 0, 0.2, 0.5, 0.8][i])

# 2 내려찍기: 핏빛 충격파와 솟는 가시
def f_slam(i):
    im = new(); d = ImageDraw.Draw(im)
    t = i / 7; r = lerp(4, 21, ease(t))
    for k in range(10):
        a = math.tau * k / 10 + 0.3
        L = lerp(3, 7, math.sin(math.pi * min(1, t * 1.4))) + (k % 2) * 2
        bx, by = 24 + math.cos(a) * r, 24 + math.sin(a) * r
        tx, ty = 24 + math.cos(a) * (r + L), 24 + math.sin(a) * (r + L)
        px, py = -math.sin(a) * 2, math.cos(a) * 2
        d.polygon([(bx + px, by + py), (bx - px, by - py), (tx, ty)], fill=A(BR if k % 2 else MD))
    ring(d, 24, 24, r, 3 if t < 0.6 else 2, MD); ring(d, 24, 24, r - 1, 1, BR)
    if i <= 1: circ(d, 24, 24, 6 - i * 2, WH)
    if i <= 3:
        for a in (0.5, 2.2, 3.9, 5.3):
            d.line([(24, 24), (24 + math.cos(a) * r * 0.8, 24 + math.sin(a) * r * 0.8)], fill=A(DK))
    return dither(outline(im), max(0, (t - 0.55) / 0.45) * 0.9)

# 3 안개: 핏빛 안개가 퍼지며 흩어짐 (거꾸로 틀면 모여듦)
def f_mist(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7; rnd = random.Random(11)
    for k in range(12):
        a = rnd.uniform(0, math.tau); dist = rnd.uniform(5, 17); r0 = rnd.uniform(4, 7)
        x = 24 + math.cos(a) * dist * (0.25 + 0.75 * t); y = 25 + math.sin(a) * dist * (0.25 + 0.75 * t) * 0.75 - 4 * t
        r = r0 * (0.8 + 0.5 * t)
        circ(d, x, y, r, DK if k % 3 == 0 else MD)
        circ(d, x - r * 0.25, y - r * 0.3, r * 0.55, BR if k % 3 else MD)
        if k % 2: circ(d, x - r * 0.35, y - r * 0.4, r * 0.2, HL)
    return dither(outline(im, DK), [0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.72, 0.85][i])

# 4 피의 재생: 핏줄기가 나선으로 오르고 심장이 뜀
def f_mend(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    for k in range(10):
        ph = k / 10; yy = 42 - ((ph + t) % 1.0) * 36
        a = (ph * 2 + t) * math.tau
        x = 24 + math.cos(a) * 11; back = math.sin(a) < 0
        r = 1 if back else 2
        circ(d, x, yy, r, DK if back else BR)
        if not back: d.point((x - 1, yy - 1), fill=A(HL))
    pul = [0, 0, 1, 2, 1, 2, 1, 0][i]
    if 1 <= i <= 6:
        sc = 1 if pul < 2 else 2
        w = 7 * sc
        stamp(im, HEART, {'X': BR, 'h': HL}, 24 - w / 2, 22 - w / 2, sc=sc)
    im = outline(im)
    d = ImageDraw.Draw(im)
    for k, (x, y) in enumerate(((9, 12), (38, 18), (12, 30), (36, 34))):
        if (i + k) % 4 < 2:
            d.line([(x - 2, y), (x + 2, y)], fill=A(HL)); d.line([(x, y - 2), (x, y + 2)], fill=A(HL))
    return dither(im, [0.5, 0.2, 0, 0, 0, 0, 0.3, 0.65][i])

# 눈 모양 (매혹·공포 공용)
def almond(d, h, fill, edge, w=2):
    top = [(x, 24 - h * math.sin(math.pi * (x - 7) / 34)) for x in range(7, 42)]
    bot = [(x, 24 + h * 0.8 * math.sin(math.pi * (x - 7) / 34)) for x in range(41, 6, -1)]
    d.polygon(top + bot, fill=A(fill))
    d.line(top, fill=A(edge), width=w); d.line(bot, fill=A(edge), width=w)

# 5 매혹의 시선: 눈이 뜨이고 하트 눈동자가 빛남
def f_charm(i):
    im = new(); d = ImageDraw.Draw(im)
    h = [1, 5, 9, 10, 10, 10, 6, 2][i]
    almond(d, h, (255, 226, 232), MD)
    if h >= 5:
        circ(d, 24, 24, min(h - 2, 7), (236, 70, 130)); ring(d, 24, 24, min(h - 2, 7), 1, DK)
        if h >= 9: stamp(im, HEART, {'X': (120, 10, 50), 'h': HL}, 21, 21)
        for x, y in ((14, 24 - h - 1), (24, 24 - h - 3), (34, 24 - h - 1)):
            d.line([(x, y), (x + (x - 24) // 5, y - 3)], fill=A(MD))
    im = outline(im)
    if 3 <= i <= 5:
        d = ImageDraw.Draw(im)
        for k, (x, y) in enumerate(((7, 9), (40, 11), (9, 38), (39, 37))):
            yy = y - (i - 3) * 2
            stamp(im, ["X.X", "XXX", ".X."], {'X': (255, 120, 170) if k % 2 else BR}, x, yy)
    return dither(im, [0.3, 0, 0, 0, 0, 0, 0.3, 0.6][i])

# 6 박쥐 떼: 박쥐들이 덮치며 할큄
def f_bats(i):
    im = new(); t = i / 7
    starts = [(-20, -12), (-22, 2), (-16, 14), (20, -14), (22, 8)]
    for k, (sx, sy) in enumerate(starts):
        p = min(1.3, t * 1.6 + k * 0.05)
        x = 24 + sx * (1 - p); y = 24 + sy * (1 - p) + math.sin((t * 3 + k) * 3) * 2
        bat(im, x, y, (i + k) % 2 == 0, flip=sx > 0)
    im = outline(im, BAT_D)
    if 3 <= i <= 6:
        sl = new(); d = ImageDraw.Draw(sl); L = [6, 11, 13, 13][i - 3]
        for off in (-6, 0, 6):
            d.line([(24 + off - L * 0.5, 24 - L), (24 + off + L * 0.5, 24 + L)], fill=A(BR), width=2)
            d.line([(24 + off - L * 0.5, 24 - L), (24 + off + L * 0.2, 24 + L * 0.4)], fill=A(HL))
        sl = dither(outline(sl), [0, 0, 0.3, 0.6][i - 3]); sl.alpha_composite(im); im = sl
    return dither(im, [0, 0, 0, 0, 0, 0.2, 0.5, 0.8][i])

# 7 피의 창 명중: 핏빛 가시가 사방으로 터짐
def f_splash(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    for k in range(8):
        a = math.tau * k / 8 + 0.2; L = lerp(6, 20, ease(t)) * (1 if k % 2 else 0.7); r0 = lerp(2, 8, t)
        bx, by = 24 + math.cos(a) * r0, 24 + math.sin(a) * r0
        tx, ty = 24 + math.cos(a) * L, 24 + math.sin(a) * L
        px, py = -math.sin(a) * 2.5 * (1 - t), math.cos(a) * 2.5 * (1 - t)
        d.polygon([(bx + px, by + py), (bx - px, by - py), (tx, ty)], fill=A(BR if k % 2 else MD))
    if i <= 4: circ(d, 24, 24, [7, 6, 5, 4, 2][i], MD if i > 2 else WH)
    if i <= 2: ring(d, 24, 24, 7 - i * 2, 1, HL)
    splatter(d, 24, 24, t, 10, 3, 21, 4)
    return dither(outline(im), max(0, (t - 0.45) / 0.55) * 0.9)

# 8 핏빛 장막: 피가 솟아 몸을 둥글게 감쌈
def f_veil(i):
    im = new(); d = ImageDraw.Draw(im)
    frac = [0.25, 0.55, 0.85, 1, 1, 1, 1, 1][i]
    cx, cy, rx, ry = 24, 25, 17, 20
    top = cy + ry - 2 * ry * frac
    px = im.load()
    for y in range(S):
        for x in range(S):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if y >= top and e <= 1:
                if e > 0.78: px[x, y] = A(BR if e > 0.9 else MD)
                elif (x + y) % 2 == 0: px[x, y] = A(DK)
    if frac < 1:
        for x in range(cx - rx, cx + rx + 1, 4):
            e = ((x - cx) / rx) ** 2
            if e < 1: d.line([(x, top - 2 - (x % 3)), (x, top)], fill=A(BR))
    else:
        d.arc([cx - rx + 4, cy - ry + 4, cx + rx - 4, cy + ry - 4], 200, 250 + (i - 3) * 12, fill=A(HL), width=2)
        if i in (3, 4): d.arc([cx - rx + 4, cy - ry + 4, cx + rx - 4, cy + ry - 4], 20, 50, fill=A(HL))
    return dither(outline(im), [0, 0, 0, 0, 0, 0.25, 0.5, 0.8][i])

# 9 공포의 눈: 어둠 속에서 세로 눈동자가 번뜩임
def f_dread(i):
    im = new(); d = ImageDraw.Draw(im)
    h = [1, 6, 11, 12, 12, 12, 7, 2][i]
    spikes = []
    for k in range(18):
        a = math.tau * k / 18; R = (20 if k % 2 else 12 + h * 0.5) if h > 3 else 9
        if k % 2 and i in (3, 4, 5): R += (i % 2) * 2
        spikes.append((24 + math.cos(a) * R * 1.05, 24 + math.sin(a) * R * 0.85))
    d.polygon(spikes, fill=A(PUR))
    almond(d, h, (30, 4, 14), BR)
    if h >= 6:
        r = min(h - 2, 9)
        circ(d, 24, 24, r, BR); circ(d, 24, 24, r - 2, (255, 96, 60)); ring(d, 24, 24, r, 1, DK)
        d.polygon([(24, 24 - r), (26, 24), (24, 24 + r), (22, 24)], fill=A((10, 0, 6)))
        d.rectangle([20, 19, 21, 20], fill=A(WH))
    im = outline(im, (12, 0, 16))
    if i in (3, 5):
        d = ImageDraw.Draw(im)
        for a in range(0, 360, 30):
            ra = math.radians(a + 15)
            d.line([(24 + math.cos(ra) * 21, 24 + math.sin(ra) * 18), (24 + math.cos(ra) * 23, 24 + math.sin(ra) * 20)], fill=A(BR))
    return dither(im, [0.4, 0, 0, 0, 0, 0, 0.3, 0.65][i])

# 10 피의 폭발: 핵이 터지고 고리가 퍼짐
def f_nova(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    if i <= 2:
        r = [5, 10, 15][i]
        circ(d, 24, 24, r, MD); circ(d, 24, 24, r - 2, BR); circ(d, 24, 24, max(1, r - 5), HL); circ(d, 24, 24, max(1, r - 8), WH)
    else:
        r = lerp(15, 22.5, ease((i - 2) / 5)); w = [0, 0, 0, 6, 5, 4, 3, 2][i]
        ring(d, 24, 24, r, w, MD); ring(d, 24, 24, r, max(1, w - 2), BR); ring(d, 24, 24, r - w + 1, 1, HL)
        for k in range(12):
            a = math.tau * k / 12 + 0.26
            x, y = 24 + math.cos(a) * (r - w - 3 + (k % 3)), 24 + math.sin(a) * (r - w - 3 + (k % 3))
            if w < 6: circ(d, x, y, 1, BR if k % 2 else MD)
    for k in range(12):
        a = math.tau * k / 12; L = lerp(4, 23, ease(t))
        if i >= 1 and L < 23: d.line([(24 + math.cos(a) * (L - 3), 24 + math.sin(a) * (L - 3)), (24 + math.cos(a) * L, 24 + math.sin(a) * L)], fill=A(HL if k % 2 else BR))
    return dither(outline(im), max(0, (t - 0.5) / 0.5) * 0.9)

# 11 진조의 포식: 커다란 아가리가 닫힘
def jaw(d, y, up):
    s = -1 if up else 1
    d.chord([5, y - 13, 43, y + 13], 180 if up else 0, 360 if up else 180, fill=A(DK))
    d.arc([5, y - 13, 43, y + 13], 180 if up else 0, 360 if up else 180, fill=A(MD), width=2)
    for x, hgt, w in ((11, 5, 2), (17, 11, 3), (24, 5, 2), (31, 11, 3), (37, 5, 2)):
        if up: fang(d, x, y, hgt, w)
        else:  fang(d, x + (3 if x < 24 else -3 if x > 24 else 0), y, hgt - 2, w, True)
def f_jaws(i):
    im = new(); d = ImageDraw.Draw(im)
    if i <= 3:
        t = [0, 0.5, 0.9, 1][i]
        jaw(d, lerp(6, 18, t), True); jaw(d, lerp(42, 30, t), False)
        if i == 3:
            for x in (4, 44):
                d.line([(x, 24), (x + (3 if x > 24 else -3), 24)], fill=A(WH)); d.line([(x, 20), (x + (3 if x > 24 else -3), 18)], fill=A(WH)); d.line([(x, 28), (x + (3 if x > 24 else -3), 30)], fill=A(WH))
        im = outline(im)
    else:
        t = (i - 3) / 4
        jaw(d, 18 - 2 * t, True); jaw(d, 30 + 2 * t, False)
        im = dither(outline(im), 0.2 + 0.8 * t)
        sp = new(); splatter(ImageDraw.Draw(sp), 24, 24, t, 18, 21, 22, 8)
        sp = dither(outline(sp), max(0, t - 0.5) * 1.6); im.alpha_composite(sp)
    return im

# 12 박쥐 변신: 연기 속에서 박쥐들이 사방으로 날아오름
def f_batburst(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    if i <= 3:
        rnd = random.Random(5)
        for k in range(7):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(4, 7) * (1 + t)
            circ(d, 24 + math.cos(a) * 6 * (1 + t * 2), 26 + math.sin(a) * 5 * (1 + t * 2), r, PUR if k % 2 else DK)
        im = dither(im, 0.2 + t * 1.6)
    b = new()
    for k, a in enumerate((-2.6, -1.9, -1.2, -0.5, 0.4, 2.7, 1.6)):
        dist = lerp(2, 22, ease(t)) * (0.8 + 0.2 * (k % 3) / 2)
        x, y = 24 + math.cos(a) * dist, 24 + math.sin(a) * dist * 0.9 - 4 * t
        bat(b, x, y, (i + k) % 2 == 0, flip=math.cos(a) < 0)
    b = dither(outline(b, BAT_D), [0, 0, 0, 0, 0, 0.2, 0.5, 0.8][i])
    im.alpha_composite(b)
    return im

# 13 대흡혈: 사방의 피가 소용돌이치며 모여듦
def f_siphon(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    for k in range(8):
        a0 = math.tau * k / 8
        for tail in range(5):
            tt = max(0, t - tail * 0.05)
            r = lerp(22, 3, ease(min(1, tt * 1.15))); a = a0 + tt * 2.6
            x, y = 24 + math.cos(a) * r, 24 + math.sin(a) * r
            if tail == 0: circ(d, x, y, 2, BR); d.point((x - 1, y - 1), fill=A(HL))
            elif tail < 3: circ(d, x, y, 1, MD)
            else: d.point((x, y), fill=A(DK))
    cr = [0, 1, 2, 3, 4, 6, 8, 5][i]
    if cr:
        circ(d, 24, 24, cr, MD); circ(d, 24, 24, max(0, cr - 2), BR)
        if i == 6: circ(d, 24, 24, 4, WH)
    return dither(outline(im), [0, 0, 0, 0, 0, 0, 0.15, 0.6][i])

# 14 핏빛 검: 피가 칼날을 타고 올라 번뜩임
def f_blade(i):
    im = new(); d = ImageDraw.Draw(im)
    a, b = (13, 39), (36, 9)
    p = [0.2, 0.45, 0.7, 0.9, 1, 1, 1, 1][i]
    e = (lerp(a[0], b[0], p), lerp(a[1], b[1], p))
    d.line([a, e], fill=A(DK), width=5); d.line([a, e], fill=A(BR), width=3); d.line([a, e], fill=A(HL), width=1)
    d.line([(8, 34), (18, 44)], fill=A(GOLD_D), width=3); d.line([(9, 43), (12, 40)], fill=A(GOLD_D), width=3)
    im = outline(im)
    d = ImageDraw.Draw(im)
    if i in (4, 5):
        L = 7 if i == 4 else 4
        d.line([(b[0] - L, b[1]), (b[0] + L, b[1])], fill=A(WH)); d.line([(b[0], b[1] - L), (b[0], b[1] + L)], fill=A(WH))
        d.line([(b[0] - L // 2, b[1] - L // 2), (b[0] + L // 2, b[1] + L // 2)], fill=A(HL)); d.line([(b[0] - L // 2, b[1] + L // 2), (b[0] + L // 2, b[1] - L // 2)], fill=A(HL))
    if i >= 3:
        for k, q in enumerate((0.3, 0.55, 0.8)):
            x = lerp(a[0], b[0], q) + 3; y = lerp(a[1], b[1], q) + 3 + (i - 3) * (2 + k)
            if y < 46: d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=A(BR)); d.point((x, y - 2), fill=A(MD))
    return dither(im, [0, 0, 0, 0, 0, 0, 0.35, 0.7][i])

# 15 생명 주입: 금빛과 핏빛 기운이 기둥처럼 솟음
def f_infuse(i):
    im = new(); d = ImageDraw.Draw(im); t = i / 7
    w = [2, 5, 8, 9, 8, 6, 4, 2][i]
    d.rectangle([24 - w, 4, 24 + w, 40], fill=A(MD)); d.rectangle([24 - w + 2, 4, 24 + w - 2, 40], fill=A(BR))
    if w > 4: d.rectangle([24 - w + 4, 4, 24 + w - 4, 40], fill=A(GOLD))
    if w > 6: d.rectangle([23, 4, 25, 40], fill=A(WH))
    rr = lerp(4, 20, ease(t))
    d.ellipse([24 - rr, 40 - rr * 0.3, 24 + rr, 40 + rr * 0.3], outline=A(GOLD))
    d.ellipse([24 - rr + 2, 40 - rr * 0.3 + 1, 24 + rr - 2, 40 + rr * 0.3 - 1], outline=A(BR))
    rnd = random.Random(9)
    for k in range(9):
        x = rnd.randint(6, 42); y0 = rnd.randint(18, 44); y = y0 - t * rnd.randint(14, 28)
        if y > 2 and (i + k) % 3:
            c = GOLD if k % 2 else HL
            d.line([(x - 1, y), (x + 1, y)], fill=A(c)); d.line([(x, y - 1), (x, y + 1)], fill=A(c))
    im = dither(im, [0.5, 0.25, 0, 0, 0, 0.25, 0.5, 0.75][i])
    return im

# 16 핏빛 사슬: 핏빛 족쇄가 조여듦
def f_shackle(i):
    im = new(); d = ImageDraw.Draw(im)
    r = [20, 15, 11, 9, 9, 9, 9, 9][i]
    for sx in (-1, 1):
        for k in range(3):
            x = 24 + sx * (r + 3 + k * 5)
            d.ellipse([x - 2, 22 - (k % 2), x + 2, 26 - (k % 2)], outline=A(MD))
    d.ellipse([24 - r, 24 - r * 0.62, 24 + r, 24 + r * 0.62], outline=A(DK), width=4)
    d.ellipse([24 - r + 1, 24 - r * 0.62 + 1, 24 + r - 1, 24 + r * 0.62 - 1], outline=A(BR), width=2)
    d.arc([24 - r + 1, 24 - r * 0.62 + 1, 24 + r - 1, 24 + r * 0.62 - 1], 200, 260, fill=A(HL))
    for a in (0, 90, 180, 270):
        ra = math.radians(a + 45); x, y = 24 + math.cos(ra) * r, 24 + math.sin(ra) * r * 0.62
        d.polygon([(x, y), (x + math.cos(ra) * 5 - 2, y + math.sin(ra) * 5), (x + math.cos(ra) * 5 + 2, y + math.sin(ra) * 5)], fill=A(MD))
    im = outline(im)
    if i == 3:
        d = ImageDraw.Draw(im)
        for a in range(0, 360, 60):
            ra = math.radians(a); d.line([(24 + math.cos(ra) * 13, 24 + math.sin(ra) * 9), (24 + math.cos(ra) * 18, 24 + math.sin(ra) * 13)], fill=A(WH))
    return dither(im, [0.3, 0, 0, 0, 0, 0.2, 0.5, 0.8][i])

# 17 날아가는 것: 0 피의 창(오른쪽을 향함), 1~2 박쥐 날갯짓
def f_proj(i):
    im = new(); d = ImageDraw.Draw(im)
    if i == 0:
        d.line([(6, 24), (36, 24)], fill=A(DK), width=3); d.line([(8, 24), (36, 24)], fill=A(BR), width=1)
        d.polygon([(34, 19), (46, 24), (34, 29), (37, 24)], fill=A(BR)); d.line([(37, 22), (44, 24)], fill=A(HL))
        for x, y in ((4, 21), (2, 26), (9, 28), (11, 20)): d.point((x, y), fill=A(MD))
        return outline(im)
    if i in (1, 2):
        bat(im, 24, 24, i == 1, sc=2)
        return outline(im, BAT_D)
    return im

ROWS = [f_bite, f_wings, f_slam, f_mist, f_mend, f_charm, f_bats, f_splash, f_veil, f_dread, f_nova, f_jaws,
        f_batburst, f_siphon, f_blade, f_infuse, f_shackle, f_proj]
NAMES = ['흡혈', '핏빛 강하(날개)', '핏빛 강하(착지)', '안개 걸음', '피의 재생', '매혹의 시선', '박쥐 떼', '피의 창(명중)', '핏빛 장막',
         '공포의 눈', '피의 폭발', '진조의 포식', '박쥐 변신', '대흡혈', '핏빛 검', '생명 주입', '핏빛 사슬', '창·박쥐']
if __name__ == '__main__':
    sheet = Image.new('RGBA', (S * N, S * len(ROWS)), (0, 0, 0, 0))
    for r, f in enumerate(ROWS):
        for i in range(N): sheet.alpha_composite(f(i), (i * S, r * S))
    sheet.save('vampire_fx.png')
    # 미리보기 (던전 바닥 느낌의 어두운 배경, 3배)
    bg = Image.new('RGBA', sheet.size, (52, 48, 60, 255))
    for y in range(0, sheet.height, 16):
        for x in range(0, sheet.width, 16):
            if (x // 16 + y // 16) % 2: ImageDraw.Draw(bg).rectangle([x, y, x + 15, y + 15], fill=(60, 56, 68, 255))
    bg.alpha_composite(sheet)
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save('pv_all.png')
    h = len(ROWS) // 2
    bg.crop((0, 0, S * N, S * h)).resize((S * N * 3, S * h * 3), Image.NEAREST).save('pv1.png')
    bg.crop((0, S * h, S * N, S * len(ROWS))).resize((S * N * 3, S * (len(ROWS) - h) * 3), Image.NEAREST).save('pv2.png')
