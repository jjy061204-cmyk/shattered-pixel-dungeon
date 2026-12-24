"""도박사 갑옷 기술 '운명의 동전' 그림 (모두 게임 안 1배 도트)
python3 coin_px.py [확인.png]  →  interfaces/coin.png        44x44 16장(8칸x2줄): 앞면(태양) → 옆 → 뒷면(달) → 옆 → 앞면 한 바퀴
                                 interfaces/casino_ui.png    전구 빛무리·카지노 단추·결과 띠(예전 룰렛 그림에서 옮김, 슬롯머신 창도 씀)
                                                             + 펠트 판·그림자·반짝임·작은 동전 둘
                                 hero_icons 103 · talent_icons 397
"""
from PIL import Image
import numpy as np, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(HERE, '../../../core/src/main/assets/interfaces/')
CELL, R, THICK = 44, 18.6, 3

hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
#        외곽선    가장짙음 그늘    바탕     빛       밝음     하이라이트
GOLD = [hx(c) for c in ('3a1e0c', '7a4a14', 'a86e1c', 'd89a2c', 'f0c04a', 'fce080', 'fff8cc')]
SILV = [hx(c) for c in ('1a1c30', '40466a', '646c96', '949cc2', 'bcc4e0', 'dee4f4', 'ffffff')]

def tri(u, v, ax, ay, bx, by, cx, cy):
    d = lambda x1, y1, x2, y2: (u - x2) * (y1 - y2) - (x1 - x2) * (v - y2)
    a, b, c = d(ax, ay, bx, by), d(bx, by, cx, cy), d(cx, cy, ax, ay)
    return (a >= 0 and b >= 0 and c >= 0) or (a <= 0 and b <= 0 and c <= 0)

def sun(u, v):
    r = math.hypot(u, v)
    if r <= 5.6:
        if abs(abs(u) - 2.0) < .55 and -2.0 < v < .2: return 1          # 눈
        if v > 1.2 and abs(math.hypot(u, v - .4) - 2.7) < .5 and abs(u) < 2.4: return 1   # 웃는 입
        k = (-u - v) / 7.9
        return 6 if k > .62 else 5 if k > -.35 else 4
    if r <= 6.7: return 1                                             # 얼굴 테
    for i in range(8):                                                # 햇살: 긴 것·짧은 것 번갈아
        a = i * math.pi / 4; L = 12.4 if i % 2 == 0 else 10.8; w = 2.2 if i % 2 == 0 else 1.9
        ca, sa = math.sin(a), -math.cos(a)
        x, y = u * ca + v * sa, -u * sa + v * ca
        if 6.7 < x < L and abs(y) < w * (L - x) / (L - 6.7): return 6 if (y > 0) == (ca + sa < 0) else 4
    return None

def moon(u, v):
    out, cut = math.hypot(u + 1.2, v), math.hypot(u - 3.4, v + 1.0)
    if out <= 10.6 and cut > 8.2:
        if out > 9.6 or cut < 9.1: return 4 if out > 9.6 and u + v < 0 else 2
        if abs(u + 7.0) < .6 and abs(v + 1.6) < .9: return 1            # 감은 눈
        return 6 if u + v < -7.5 else 5
    for sx, sy, L in ((4.6, -2.6, 3.4), (7.6, 4.4, 2.2), (2.2, 4.6, 1.7)):   # 별
        x, y = abs(u - sx), abs(v - sy)
        if x + y <= L and min(x, y) <= max(.45, (L - max(x, y)) * .34): return 6
    return None

def face(u, v, motif):
    r = math.hypot(u, v)
    if r > R: return None
    k = (-u - v) / (r * 1.414 + .01)
    if r > R - 1.5: return 5 if k > .35 else 4 if k > -.3 else 2           # 도톰한 테
    if r > R - 2.6: return 1 if k > -.2 else 3                              # 홈 (빛 반대로)
    if r > R - 4.4 and int((math.atan2(v, u) + math.pi) / (2 * math.pi) * 40) % 2 == 0 and r < R - 3.2: return 4 if k > 0 else 2  # 구슬 테
    m = motif(u, v)
    if m is not None: return m
    for du, dv in ((-1, -1), (0, -1), (-1, 0)):                             # 돋을새김 그림자
        if motif(u + du, v + dv) is not None: return 2
    return 3

def frame(c, heads, up):
    """c: 눌린 정도(1 = 정면), up: 두께가 위로 보이는지"""
    pal, motif = (GOLD, sun) if heads else (SILV, moon)
    im = np.zeros((CELL, CELL, 4), np.uint8); idx = np.full((CELL, CELL), -1)
    cx = cy = CELL / 2 - .5
    th = THICK * math.sqrt(max(0, 1 - c * c)); s = -1 if up else 1
    oy = -s * th / 2
    glow = 1 if .85 < c < .99 and not up else 0                             # 비스듬할 때 빛이 스침
    N = 5
    for y in range(CELL):
        for x in range(CELL):
            cnt = {}
            for i in range(N):
                for j in range(N):
                    u, sy = x - cx + (i + .5) / N - .5, y - cy + (j + .5) / N - .5 - oy
                    q = None
                    if c > .04:
                        q = face(u, sy / c, motif)
                        if q is not None and glow: q = min(6, q + 1)
                    if q is None and abs(u) <= R:                              # 옆면 (톱니)
                        h = c * math.sqrt(max(0, R * R - u * u)); z = sy * s
                        if h - .01 <= z <= h + th or (c <= .04 and abs(sy + oy) <= th / 2 + .2):
                            a = math.asin(max(-1, min(1, u / R))) / math.pi * 26
                            q = (4 if int(a + 40) % 2 else 2) if u < R * .45 else (3 if int(a + 40) % 2 else 1)
                            q = -10 - q
                    cnt[q] = cnt.get(q, 0) + 1
            q = max(cnt, key=cnt.get)
            if q is None: continue
            idx[y, x] = -q - 10 if q <= -10 else q
            im[y, x, :3] = pal[idx[y, x]]; im[y, x, 3] = 255
    for _ in range(2):                                                      # 끝줄에 한두 칸만 튀어나온 점 깎기
        solid = im[..., 3] > 0
        ys, xs = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
        for y in (ys[0], ys[-1]):
            if solid[y].sum() < 6: im[y] = 0
        for x in (xs[0], xs[-1]):
            if solid[:, x].sum() < (6 if c > .5 else 2): im[:, x] = 0
    solid = im[..., 3] > 0                                                  # 바깥 한 칸 외곽선
    for y in range(CELL):
        for x in range(CELL):
            if solid[y, x]: continue
            if any(0 <= y + a < CELL and 0 <= x + b < CELL and solid[y + a, x + b] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                im[y, x] = pal[0] + (255,)
    return Image.fromarray(im)

def frames():
    out = []
    for k in range(16):
        c = math.cos(k * math.pi / 8)
        heads = c > .04 or (abs(c) <= .04 and k == 4)
        out.append(frame(abs(c) if abs(c) > .04 else 0, heads, k in (5, 6, 7, 13, 14, 15)))
    return out

SPARK = ["..o..", "..W..", "oWWWo", "..W..", "..o.."]
MINI = {                                                                    # 12x12 작은 동전 (단추·아이콘)
 'sun':  ["....kkkk....", "..kkLHHLkk..", ".kLBHBBHBLk.", ".kHBBWWBBBk.", "kLBHWWWWHBDk", "kHBWWkWkWBDk",
          "kHBWWWWWWBDk", "kLBHWkkWHBDk", ".kBBBWWBBDk.", ".kLBHBBHBDk.", "..kkDDDDkk..", "....kkkk...."],
 'moon': ["....kkkk....", "..kkLHHLkk..", ".kLBBWWBBLk.", ".kHBWWBBBBk.", "kLBWWBBBWBDk", "kHBWWBBBBBDk",
          "kHBWWBBBBBDk", "kLBWWWBBWBDk", ".kBBWWWWBDk.", ".kLBBWWBBDk.", "..kkDDDDkk..", "....kkkk...."] }

def grid(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), pal[c] + (255,) if len(pal[c]) == 3 else pal[c])
    return im
P = lambda L: dict(k=L[0], D=L[2], B=L[3], L=L[4], H=L[5], W=L[6])
mini = lambda n: grid(MINI[n], P(GOLD if n == 'sun' else SILV))

def felt():
    """펠트 판 나인패치 24x24 (여백 6): 검은 선 · 금테(위·왼 밝게) · 안쪽 그늘 · 초록 펠트"""
    im = Image.new('RGBA', (24, 24)); px = im.load()
    for y in range(24):
        for x in range(24):
            d = min(x, y, 23 - x, 23 - y); lit = x + y < 23
            if (x in (0, 23)) and (y in (0, 23)): continue
            c = hx('24120c') if d == 0 else (hx('f4cc60') if lit else hx('9a6420')) if d == 1 else (hx('b07a28') if lit else hx('6a3e14')) if d == 2 \
                else hx('0c2018') if d == 3 else hx('173a2a') if d == 4 and lit else hx('1f4a36')
            px[x, y] = c + (255,)
    for x, y in ((2, 2), (21, 2), (2, 21), (21, 21)): px[x, y] = hx('fff0b0') + (255,)
    return im

def sheet_ui():
    p = UI + 'casino_ui.png'; old = UI + 'roulette_px.png'
    ui = Image.new('RGBA', (128, 64))
    if os.path.exists(old):                                                 # 예전 룰렛 그림에서 슬롯머신과 같이 쓰던 것만 옮김
        r = Image.open(old).convert('RGBA')
        ui.paste(r.crop((118, 0, 125, 7)), (0, 0)); ui.paste(r.crop((138, 32, 154, 44)), (8, 0)); ui.paste(r.crop((170, 32, 190, 44)), (24, 0))
    else:
        ui.paste(Image.open(p).convert('RGBA').crop((0, 0, 44, 12)), (0, 0))
    ui.paste(mini('sun'), (48, 0)); ui.paste(mini('moon'), (60, 0))
    ui.paste(grid(SPARK, dict(o=(255, 224, 140, 130), W=(255, 250, 220, 255))), (72, 0))
    ui.paste(felt(), (0, 16))
    for i, (w, h) in enumerate(((30, 7), (22, 5), (14, 3))):                # 바닥 그림자 (가까움 → 멂)
        for y in range(h):
            for x in range(w):
                if ((x + .5 - w / 2) / (w / 2)) ** 2 + ((y + .5 - h / 2) / (h / 2)) ** 2 <= 1: ui.putpixel((32 + x, 16 + i * 8 + y), (0, 0, 0, 110 - i * 25))
    ui.save(p); return ui

def icon_sheet(path, i, im):
    s = Image.open(path).convert('RGBA'); n = s.width // 16
    s.paste(im, (i % n * 16, i // n * 16)); s.save(path)

def icons():
    hero = Image.new('RGBA', (16, 16))                                      # 앞뒤 동전 둘이 겹친 모양
    hero.alpha_composite(mini('moon'), (4, 4)); hero.alpha_composite(mini('sun'), (0, 0))
    icon_sheet(UI + 'hero_icons.png', 103, hero)
    t = Image.open(UI + 'talent_icons.png').convert('RGBA'); n = t.width // 16
    bg = t.getpixel((397 % n * 16 + 1, 397 // n * 16 + 1))
    im = Image.new('RGBA', (16, 16), bg)                                    # 기울어진 동전: 동전 + 초록 위 화살표
    old = t.crop((397 % n * 16, 397 // n * 16, 397 % n * 16 + 16, 397 // n * 16 + 16))
    for x in range(16):
        for y in range(16):
            if x in (0, 15) or y in (0, 15): im.putpixel((x, y), old.getpixel((0 if x == 0 else 15, 1)) if x in (0, 15) else old.getpixel((1, 0 if y == 0 else 15)))
    im.alpha_composite(mini('sun'), (1, 3))
    g, d = hx('7cf06a') + (255,), hx('10300c') + (255,)
    for y, r in enumerate(["..d..", ".dgd.", "dgggd", "ddgdd", ".dgd.", ".ddd."]):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((10 + x, 1 + y), g if c == 'g' else d)
    icon_sheet(UI + 'talent_icons.png', 397, im)
    return hero, im

if __name__ == '__main__':
    fr = frames()
    sh = Image.new('RGBA', (CELL * 8, CELL * 2))
    for i, f in enumerate(fr): sh.paste(f, (i % 8 * CELL, i // 8 * CELL))
    sh.save(UI + 'coin.png'); ui = sheet_ui(); hero, tal = icons()
    if len(sys.argv) > 1:
        o = Image.new('RGBA', (352, 200), hx('1f4a36') + (255,)); o.alpha_composite(sh); o.alpha_composite(ui, (0, 92))
        o.alpha_composite(hero, (140, 100)); o.alpha_composite(tal, (160, 100))
        o.resize((352 * 4, 200 * 4), 0).convert('RGB').save(sys.argv[1])
