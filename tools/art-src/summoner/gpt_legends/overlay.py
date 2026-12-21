# 씌울 그림 → 도트 (12-22 새벽): 덧씌울 머리·갑옷을 먼저 8배 크기 그림(다각형·타원·선)으로 그린 뒤
#  칸마다 가장 많이 덮인 재질을 골라 48칸 도트로 단순화하고, 재질마다 네 단 빛깔(외곽선·그늘·바탕·빛)로 녹픽던식 베벨 명암을 넣음
#   빛은 왼쪽 위: 위·왼쪽이 다른 재질이면 빛, 아래·오른쪽이 다른 재질이면 그늘. flat 재질(가는 줄·문양)은 바탕색 그대로
#   바깥(빈 칸)과 닿는 곳에는 그 재질의 외곽선 색을 한 칸 두름
import numpy as np
from PIL import Image, ImageDraw
from collections import Counter

S = 8
F = 48
ERASE = 255

def render(shapes, mats):
    """shapes: [(재질 이름 또는 'erase', 종류, 좌표, 굵기)] — 종류 poly·ell·line·rect, 좌표는 48칸 기준(소수 가능)"""
    names = [m for m in mats]
    lab = Image.new('L', (F * S, F * S), 0); d = ImageDraw.Draw(lab)
    for mat, kind, pts, *rest in shapes:
        k = ERASE if mat == 'erase' else names.index(mat) + 1
        P = [(x * S, y * S) for x, y in pts]
        if kind == 'poly': d.polygon(P, fill=k)
        elif kind == 'ell': d.ellipse([P[0], P[1]], fill=k)
        elif kind == 'rect': d.rectangle([P[0], P[1]], fill=k)
        elif kind == 'line': d.line(P, fill=k, width=max(1, int(round((rest[0] if rest else 1) * S))), joint='curve')
    a = np.asarray(lab)
    g = np.zeros((F, F), int)
    for y in range(F):
        for x in range(F):
            blk = a[y * S:(y + 1) * S, x * S:(x + 1) * S].reshape(-1)
            c = Counter(blk.tolist()).most_common()
            top, n = c[0]
            if top == 0 and len(c) > 1 and n < S * S * 0.6: top = c[1][0]     # 가는 모양도 남게: 빈 칸이 6할 안 되면 덮인 쪽
            g[y, x] = top
    return g, names

def apply(o, shapes, mats):
    """mats: {이름: (외곽선, 그늘, 바탕, 빛[, 'flat' | 'tint'])}
       tint: 밑그림이 있는 칸은 밑그림의 밝기 차례대로 네 단에 옮겨 칠함(밑그림의 주름·명암을 살림), 새로 생기는 칸만 베벨"""
    g, names = render(shapes, mats)
    base = o.copy()
    o = o.copy()
    o[g == ERASE] = 0
    pal = {i + 1: mats[n] for i, n in enumerate(names)}
    lum = lambda c: 0.3 * int(c[0]) + 0.59 * int(c[1]) + 0.11 * int(c[2])
    tints = {}
    for k, m in pal.items():
        if len(m) > 4 and m[4] == 'tint':
            ls = sorted(lum(base[y, x]) for y, x in zip(*np.where((g == k) & (base[..., 3] > 0))))
            tints[k] = ls
    for y in range(F):
        for x in range(F):
            k = g[y, x]
            if k == 0 or k == ERASE: continue
            m = pal[k]
            opt = m[5] if len(m) > 5 else {}
            if opt.get('under') and base[y, x, 3]:
                continue                                              # 몸 뒤: 밑그림이 있는 칸은 그대로
            if k in tints and base[y, x, 3] and not opt.get('repaint'):
                ls = tints[k]; r = np.searchsorted(ls, lum(base[y, x])) / max(1, len(ls))
                c = m[0] if r < 0.12 else m[1] if r < 0.45 else m[2] if r < 0.85 else m[3]
                o[y, x, :3] = c; o[y, x, 3] = 255; continue
            if 'pat' in opt:
                # 새로 생기는 칸: 결 무늬(머리 가닥·천 주름) + 왼쪽 위 빛·오른쪽 아래 그늘
                same = lambda xx, yy: 0 <= xx < F and 0 <= yy < F and g[yy, xx] == k
                v = opt['pat'](x, y)
                if not same(x - 1, y) or not same(x, y - 1): v += 0.22
                if not same(x + 1, y) or not same(x, y + 1): v -= 0.22
                c = m[0] if v < 0.14 else m[1] if v < 0.42 else m[2] if v < 0.74 else m[3]
                o[y, x, :3] = c; o[y, x, 3] = 255; continue
            if len(m) > 4 and m[4] == 'flat': c = m[2]
            else:
                same = lambda xx, yy: 0 <= xx < F and 0 <= yy < F and g[yy, xx] == k
                lit = not same(x - 1, y) or not same(x, y - 1)
                dark = not same(x + 1, y) or not same(x, y + 1)
                c = m[3] if (lit and not dark) else m[1] if (dark and not lit) else m[2]
                if lit and dark: c = m[2]
            o[y, x, :3] = c; o[y, x, 3] = 255
    # 외곽선: 덧씌운 칸 둘레의 빈 칸
    for y in range(F):
        for x in range(F):
            if o[y, x, 3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < F and 0 <= yy < F and 0 < g[yy, xx] < ERASE and o[yy, xx, 3] and not (len(pal[g[yy, xx]]) > 4 and pal[g[yy, xx]][4] == 'flat'):
                    o[y, x, :3] = pal[g[yy, xx]][0]; o[y, x, 3] = 255; break
    # 덧씌운 칸과 아래 몸 사이의 경계: 덧씌운 쪽 가장자리 아래·오른쪽을 외곽선 색으로 한 칸 (겹이 또렷하게)
    for y in range(F):
        for x in range(F):
            k = g[y, x]
            if k == 0 or k == ERASE or (len(pal[k]) > 4 and pal[k][4] in ('flat', 'tint')): continue
            if len(pal[k]) > 5 and pal[k][5].get('under'): continue
            for dx, dy in ((1, 0), (0, 1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < F and 0 <= yy < F and g[yy, xx] == 0 and o[yy, xx, 3]:
                    o[y, x, :3] = pal[k][0]; break
    return o


# ---------- 결 무늬 (0~1) ----------
import math
def strands(ang_deg, period=2.6, base=0.55, amp=0.22, grad=0.012):
    """머리 가닥: ang 방향으로 흐르는 줄 + 위가 밝게"""
    a = math.radians(ang_deg); nx, ny = -math.sin(a), math.cos(a)
    def f(x, y):
        t = (x * nx + y * ny) / period
        return base + amp * math.sin(t * 2 * math.pi) - grad * (y - 20)
    return f

def folds(period=3.2, base=0.55, amp=0.2, grad=0.01):
    """천 주름: 세로 주름 + 아래로 갈수록 어둡게"""
    def f(x, y):
        return base + amp * math.sin(x / period * 2 * math.pi + y * 0.15) - grad * (y - 30)
    return f

def smooth(base=0.55, grad=0.02, cx=0, cy=0):
    def f(x, y):
        return base - grad * ((x - cx) + (y - cy)) * 0.5
    return f
