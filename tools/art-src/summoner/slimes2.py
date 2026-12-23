# 슬라임 계통 2·3성 여덟 (12-23) — 원작 슬라임의 짜임 그대로(짙은 외곽선 한 줄 + 반투명 몸 + 비스듬한 빛 세 칸, 같은 8장 동작)
#  몸만 키우고, 종마다 위·안에 얹는 것(작은 슬라임·투구·고드름·수정·불꽃·용암 껍질·눈)을 몸의 꼭대기·가운데에 맞춰 붙임
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slimes import A
# 원작 8장의 몸 (너비, 높이, 바닥에서 뜬 칸) — 원작 12x7 기준
POSE = [(12, 7, 0), (12, 8, 0), (12, 8, 0), (10, 9, 0), (10, 10, 1), (14, 6, 0), (14, 5, 0), (14, 4, 0)]
PAL = {
 'green': ((0, 128, 0), (0, 255, 0, 153), (128, 255, 128)), 'blue': ((0, 64, 160), (32, 150, 255, 160), (160, 220, 255)),
 'red': ((144, 16, 8), (255, 60, 24, 165), (255, 178, 136)), 'black': ((14, 10, 24), (58, 44, 88, 215), (150, 128, 200)),
}
# 액체 빛깔 사다리: 짙은 그늘 → 바탕 → 밝음 → 빛 고임 → 반짝임
LIQ = {
 'green': ((4, 92, 20), (10, 140, 28), (26, 190, 40), (74, 226, 70), (150, 250, 120), (236, 255, 214)),
 'blue':  ((10, 58, 142), (18, 94, 192), (38, 136, 232), (86, 184, 250), (158, 222, 255), (240, 252, 255)),
 'red':   ((130, 18, 10), (186, 36, 14), (232, 70, 20), (255, 122, 34), (255, 184, 76), (255, 240, 180)),
 'black': ((24, 14, 48), (42, 26, 80), (66, 44, 118), (98, 68, 160), (144, 108, 212), (224, 204, 255)),
}
def liquid(im, m, cx, bot, w, h, pal, phase=0.0, alpha=235, bubbles=True, shine=True):
    """m: {(x, y)} 몸 칸(그림 좌표). 물처럼: 위는 맑고 가운데는 깊고, 빛이 건너편(오른쪽 아래)에 고임 + 물결 한 줄 + 젖은 반짝임 + 떠오르는 거품"""
    L = LIQ[pal]; line = PAL[pal][0]; top = bot - h + 1; N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    dist = {p: 1 for p in m if any((p[0]+a, p[1]+b) not in m for a, b in N4)}; fr = list(dist); k = 1
    while fr:
        nx = []
        for p in fr:
            for a, b in N4:
                q = (p[0]+a, p[1]+b)
                if q in m and q not in dist: dist[q] = k + 1; nx.append(q)
        fr = nx; k += 1
    for (x, y) in m:
        d = dist[(x, y)]; u = (x - cx + .5) / (w / 2); v = (y - top + .5) / h
        if d == 1: put(im, x, y, line + (255,)); continue
        t = 2.0 - 1.1 * max(0, 1 - abs(v - .62) / .3) * max(0, 1 - abs(u) * .8)          # 가운데는 깊고 짙게
        if v < .34: t += .7 * (1 - v / .34)                                               # 윗면은 맑게
        g = u * .75 + v * .95 - 1.02                                                      # 오른쪽 아래에 고인 빛
        if d in (2, 3) and g > 0: t += min(1.7, 1.1 + g * 1.8) - (d == 3) * .7
        if d == 2 and g < -.55 and v < .7: t += .8                                        # 왼쪽 위 안쪽 테두리
        wy = .40 + .035 * math.sin(u * 5.0 + phase * 6.283)                               # 몸속 물결 한 줄
        if h > 8 and abs(v - wy) < .5 / h: t += .9
        elif h > 8 and 0 < v - wy < 1.6 / h: t -= .35
        f = math.floor(t); t = f + (1 if t - f > .62 or (t - f > .42 and (x + y) % 2) else 0)
        put(im, x, y, L[max(0, min(4, t))] + (alpha,))
    if bubbles and h > 9:
        for i, (bx, r, sp) in enumerate(((-.42, 1, 1), (.30, 0, 2), (.52, 1, 1), (-.08, 0, 1), (-.62, 0, 2))):
            q = (phase * sp + i * .23) % 1; x, y = int(cx + bx * w / 2), int(bot - 2 - q * h * .6)
            ring = ((0, -1), (-1, 0), (1, 0), (0, 1)) if r else ((0, 0),)
            if all(dist.get((x+a, y+b), 0) > 2 for a, b in ring):
                for a, b in ring: put(im, x+a, y+b, L[4 if (a, b) != (0, -1) else 5] + (255,))
    if shine and h > 5:                                                                   # 젖은 반짝임: 굽은 띠와 점
        s = max(1, w // 12); px = int(cx - w * .27); py = top + max(2, h // 6)
        band = [(0, 2), (1, 1), (2, 0), (3, 0)] if w < 24 else [(-1, 4), (-1, 3), (0, 3), (0, 2), (1, 2), (1, 1), (2, 1), (3, 0), (4, 0), (2, 2)]
        for a, b in band + ([(-1, 5)] if w < 24 else [(-2, 7), (-2, 6)]):
            if dist.get((px+a, py+b), 0) > 1: put(im, px+a, py+b, L[5] + (255,))
PHASE = [0.0]
def body(im, cx, bot, w, h, pal, hl=True):
    line, fill, li = PAL[pal]; top = bot - h + 1; m = {}
    for r in range(h):
        t = (r + .5) / h                                  # 위 0 → 아래 1
        k = (1 - (1 - min(1, t / .78)) ** 2.3) ** .62     # 둥근 지붕
        ww = max(4, int(round(w * k / 2)) * 2)
        if r == h - 1: ww = w - 2
        for x in range(cx - ww // 2, cx - ww // 2 + ww): m[(x, top + r)] = 1
    liquid(im, m, cx, bot, w, h, pal, PHASE[0], 215 if pal != 'black' else 240, shine=hl)
    return top, m
def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), c if len(c) > 3 else tuple(c) + (255,))
def grid(im, x, y, g, pal):
    for j, r in enumerate(g):
        for i, ch in enumerate(r):
            if ch != '.': put(im, x + i, y + j, pal[ch])
def H(s, a=255): return (int(s[:2], 16), int(s[2:4], 16), int(s[4:], 16), a)

ICE = {'k': H('1c4f96'), 'a': H('5aa8f0'), 'b': H('a8dcff'), 'w': H('f4fcff')}
FIRE = [["...o....", "..oo.o..", ".oyo.oo.", ".oyyoyo.", "oyywwyyo", "oywwwwyo"], ["....o...", ".o.oo...", ".oooyo..", ".oyyyoo.", "oyywwyyo", "oywwwwyo"], ["..o.....", "..oo..o.", ".oyoo.o.", "ooyyoyo.", "oyywwyyo", "oywwwwyo"]]
FP = {'o': H('ff6a1c'), 'y': H('ffb82c'), 'w': H('fff0a0')}

def draw(name, f):
    """f번째 장. 돌려주는 그림의 크기는 SIZE[name]"""
    W, Hh, big = SIZE[name]; w, h, up = POSE[f]; PHASE[0] = f / 8
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); cx = W // 2; bot = Hh - 1 - up * 2
    w = w + (2 if big == 2 else 6); h = h + (1 if big == 2 else 3) - (f >= 5) * (1 if big == 3 else 0)
    if name == 'slime_heap':
        t, _ = body(im, cx, bot, w + 2, h, 'green'); sw, sh = (8, 5) if f < 5 else (10, 4)
        t2, _ = body(im, cx - (1 if f in (2, 3) else 0), t + 1 if f < 6 else t + 2, sw, sh, 'green', hl=False)
        put(im, cx + 1, t2 + 1, PAL['green'][2] + (255,)); put(im, cx + 2, t2 + 2, PAL['green'][2] + (255,))
        for x, y in ((cx - 4, bot - 3), (cx + 4, bot - 2), (cx - 1, bot - 2)): put(im, x, y, (200, 255, 190, 255))
    elif name == 'slime_frost':
        d = Image.new('RGBA', im.size); t = bot - h + 1
        grid(im, cx - 6, t - 4, ["......k.....", "..k..kbk....", ".kbk.kbak.k.", ".kbakkwakkbk", ".kwakkwakkwk"], ICE)
        t, m = body(im, cx, bot, w, h, 'blue')
        for (x, y) in m:                                         # 서리 낀 윗면
            if y <= t + 1 + ((x * 7) % 3 == 0) and (x, y - 1) in m: put(im, x, y, ICE['w'] if y <= t + 1 else ICE['b'])
        if h > 5: grid(im, cx - 4, bot - 4, ["w.w", ".w.", "w.w"], ICE)
    elif name == 'slime_flame':
        t = bot - h + 1; g = FIRE[f % 3]
        if f >= 6: g = g[2:]
        grid(im, cx - 4, t - len(g) + 2, g, FP)
        t, m = body(im, cx, bot, w, h, 'red')
        for x, y in ((cx - 4, bot - 2), (cx + 4, bot - 3), (cx, bot - 2), (cx - 2, bot - 3)):
            if h > 4: put(im, x, y, FP['y'])
    elif name == 'slime_shadow':
        t = bot - h + 1; k = f % 2
        P = {'k': PAL['black'][0] + (255,), 'v': (92, 70, 140, 230)}
        grid(im, cx - 7, t - 3, [["..k........k..", ".kvk......kv..", ".kvvk.kk.kvvk.", "..kvvkvvkvvk.."], [".k..........k.", ".vk......k.kvk", ".kvvk.kk.kvvk.", "..kvvkvvkvvk.."]][k], P)
        t, m = body(im, cx, bot, w, h, 'black', hl=False)
        y = t + max(2, h // 2 - 1)
        grid(im, cx - 3, y, ["rr...rr.", ".rw...rw"] if f != 1 else ["........", ".rr...rr"], {'r': H('e8407c'), 'w': H('ffd0e0')})
    elif name == 'slime_helm':
        t, m = body(im, cx, bot, w + 1, h, 'green')
        g = ["....rrr.....", "...rrRrr....", "....kRk.....", "..kkIIIkk...", ".kIIwIIIIk..", "kIIwIIIIiik.", "kIwIIIIiiik.", "kkkkkYkkkkkk", "kKeeKYKeeKk.", ".kKKKYKKKk..", "..kikkkik..."]
        P = {'r': H('c82c30'), 'R': H('f46048'), 'k': H('2c3044'), 'I': H('a4aec4'), 'w': H('f0f6ff'), 'i': H('727c96'), 'Y': H('ecc044'), 'K': H('141828'), 'e': H('b8ff78')}
        grid(im, cx - 6, t - 6 + (1 if f >= 5 else 0), g, P)
    elif name == 'slime_crystal':
        t = bot - h + 1; dy = 2 if f >= 5 else 0
        grid(im, cx - 10, t - 6 + dy, ["........kk..........", ".......kbwk....k....", "..k....kbwk...kbk...", ".kbk..kabwak..kbwk..", ".kbwk.kabwak.kabwk..", ".kabwkkabwakkkabwak.", "..kabwkabwakkabwak..", "..kkabkabwakkabakk..", "....kkkabwakkakk....", "......kabwakkk......"], ICE)
        t, m = body(im, cx, bot, w, h, 'blue')
        for (x, y) in m:
            if y == t + 1 and (x, y - 1) in m: put(im, x, y, ICE['w'])
        if h > 5: grid(im, cx - 6, bot - 5, [".k...", "kbk..", "kwbk.", ".kbk.", "..k.."], ICE)
    elif name == 'slime_lava':
        t, m = body(im, cx, bot, w, h, 'red', hl=False)
        rk = [H('2a1a20'), H('4c3034'), H('6e4844'), H('946456')]
        for (x, y) in m:                                         # 굳은 껍질 판: 위쪽은 두껍고 갈라진 틈으로 용암빛
            u = (x - cx) * 14 / w; v = (y - t) * 10 / h
            crack = abs((u * 1.0 + v * 1.7 + 40) % 7 - 3.5) < .62 or abs((u * 1.3 - v * 1.2 + 40) % 8 - 4) < .62
            if v < 6.4 + (x * 5 % 3) * .5 and not crack:
                e = any((x + a, y + b) not in m for a, b in ((1, 0), (-1, 0), (0, -1)))
                put(im, x, y, rk[0] if e else rk[3] if v < 2.4 and u < 3 else rk[2] if v < 4 else rk[1])
            elif (x, y - 1) in m and (x - 1, y) in m and (x + 1, y) in m and (x, y + 1) in m: put(im, x, y, FP['y'] if v < 5 else FP['o'])
        grid(im, cx - 3 + f % 2, t - 4 + (f >= 5), [["..o...", ".oy.o.", ".oyoo.", "oywyyo"], [".o....", ".o.oo.", "ooyyo.", "oywyyo"]][f % 2], FP)
        y = t + h // 2
        grid(im, cx - 4, y - 1, ["kk...kk..", "kyw..kyw.", ".kk...kk."], {'k': rk[0], 'y': FP['y'], 'w': FP['w']}) if h > 5 else None
    elif name == 'slime_void':
        t = bot - h + 1; k = f % 2; P = {'k': PAL['black'][0] + (255,), 'v': H('5a3c9c'), 'p': H('a070f0')}
        for s in (-1, 1):                                        # 촉수 둘
            pts = [(0, 0), (1, -1), (2, -2), (2, -3), (2 - k, -4), (1 - k, -5)]
            for i, (a, b) in enumerate(pts):
                x = cx + s * (w // 2 - 3 + a); yy = t + 2 + b
                for q in (-1, 0, 1): put(im, x + q, yy, P['k'])
            for i, (a, b) in enumerate(pts): put(im, cx + s * (w // 2 - 3 + a), t + 2 + b, P['p'] if i == 5 else P['v'])
            put(im, cx + s * (w // 2 - 3 + 1 - k), t - 4, P['k'])
        t, m = body(im, cx, bot, w, h, 'black', hl=False)
        for i, (a, b) in enumerate(((-7, 2), (6, 1), (-5, -1), (7, 4), (4, -2), (-3, 5), (2, 5))):   # 몸속의 별
            x, y = cx + a, t + h // 2 + b
            if (x, y) in m and all((x + p, y + q) in m for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))): put(im, x, y, [H('d8c0ff'), H('80a0ff'), H('ff90d8')][(i + f) % 3])
        eye = ["..kkkkk..", ".kppwppk.", "kpwwKwwpk", ".kppwppk.", "..kkkkk.."] if f != 1 else [".........", ".kkkkkkk.", "kpppppppk", ".kkkkkkk."]
        grid(im, cx - 4, t + max(1, h // 2 - 3), eye if h > 6 else eye[1:4], {'k': H('0a0616'), 'p': H('b060ff'), 'w': H('f4e4ff'), 'K': H('200838')})
        for i in range(3):                                       # 떠도는 조각
            a = [(-10, -3), (9, -6), (-7, -8)][i]; put(im, cx + a[0] + (k if i % 2 else 0), t + a[1] + 4 + k, P['p'])
    return im
SIZE = {'slime_heap': (20, 18, 2), 'slime_frost': (20, 18, 2), 'slime_flame': (20, 18, 2), 'slime_shadow': (20, 18, 2),
        'slime_helm': (24, 25, 3), 'slime_crystal': (24, 24, 3), 'slime_lava': (24, 23, 3), 'slime_void': (26, 23, 3)}
def sheet(name):
    F = [draw(name, f) for f in range(8)]; s = Image.new('RGBA', (F[0].width * 8, F[0].height), (0, 0, 0, 0))
    for i, x in enumerate(F): s.paste(x, (i * x.width, 0))
    return s
def make():
    for n in SIZE: sheet(n).save(os.path.join(A, 'summons', n + '.png'))
if __name__ == '__main__':
    make(); import idle; idle.main()      # 고유 대기 동작을 이어 붙임
