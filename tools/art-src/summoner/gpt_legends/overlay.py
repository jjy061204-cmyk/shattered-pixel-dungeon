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
    """mats: {이름: (외곽선, 그늘, 바탕, 빛[, 'flat'])}"""
    g, names = render(shapes, mats)
    o = o.copy()
    o[g == ERASE] = 0
    pal = {i + 1: mats[n] for i, n in enumerate(names)}
    for y in range(F):
        for x in range(F):
            k = g[y, x]
            if k == 0 or k == ERASE: continue
            m = pal[k]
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
                if 0 <= xx < F and 0 <= yy < F and 0 < g[yy, xx] < ERASE and o[yy, xx, 3]:
                    o[y, x, :3] = pal[g[yy, xx]][0]; o[y, x, 3] = 255; break
    # 덧씌운 칸과 아래 몸 사이의 경계: 덧씌운 쪽 가장자리 아래·오른쪽을 외곽선 색으로 한 칸 (겹이 또렷하게)
    for y in range(F):
        for x in range(F):
            k = g[y, x]
            if k == 0 or k == ERASE or (len(pal[k]) > 4 and pal[k][4] == 'flat'): continue
            for dx, dy in ((1, 0), (0, 1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < F and 0 <= yy < F and g[yy, xx] == 0 and o[yy, xx, 3]:
                    o[y, x, :3] = pal[k][0]; break
    return o
