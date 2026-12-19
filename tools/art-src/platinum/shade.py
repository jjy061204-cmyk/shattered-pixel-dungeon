# 작은 도트 명암 엔진 (12-20): 글자 격자로 재질 영역을 그리면, 재질마다 색 다섯 단계(색상을 살짝 옮긴 명암 띠)로
# 왼쪽 위 빛을 받은 것처럼 칠하고(가장자리 밝음/어두움 + 대각선 그러데이션), 바깥에 재질의 가장 어두운 색보다 더 어두운 외곽선을 두름.
#  - 격자 글자: '.' 빈칸, 재질 글자(대문자·소문자), '*' 반짝(흰빛), '#' 그 칸 재질을 한 단계 밝게 하는 대신 따로 지정할 때는 tones로
#  - 칸마다 강제 단계: tone_map[(x,y)] = 0~4
import colorsys
import numpy as np
from PIL import Image

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def ramp(base, n=5, hue_dark=-0.035, hue_light=0.03, dark=0.42, light=1.32, sat_dark=0.12, sat_light=-0.3):
    """base 색에서 어두움→밝음 n단계. 어두운 쪽은 색상을 푸른·보라 쪽으로, 밝은 쪽은 노란 쪽으로 살짝 옮김"""
    r, g, b = hexrgb(base) if isinstance(base, str) else base
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for i in range(n):
        t = i / (n - 1)                       # 0 어두움 → 1 밝음
        k = t * 2 - 1                         # -1 → 1
        if k < 0:
            hh = h + hue_dark * (-k); ss = s + sat_dark * (-k); vv = v * (1 + (dark - 1) * (-k))
        else:
            hh = h + hue_light * k; ss = s + sat_light * k; vv = min(1.0, v * (1 + (light - 1) * k))
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1, min(1, max(0, ss)), min(1, max(0, vv)))
        out.append((int(rr * 255), int(gg * 255), int(bb * 255), 255))
    return out

def render(rows, mats, light=(-1, -1), grad=1.1, outline=True, tones=None, spec=(255, 255, 255, 255), size=None, rim=True):
    """rows: 글자 격자, mats: {글자: 다섯 단계 색 목록 또는 기준 색 문자열}"""
    H = len(rows); W = max(len(r) for r in rows)
    if size: W, H = size
    grid = [[(rows[y][x] if y < len(rows) and x < len(rows[y]) else '.') for x in range(W)] for y in range(H)]
    def tc(c):
        if isinstance(c, str):
            r, g, b = hexrgb(c); return (int(r * 255), int(g * 255), int(b * 255), 255)
        return c
    R = {k: (ramp(v) if isinstance(v, str) else [tc(c) for c in v]) for k, v in mats.items()}
    img = np.zeros((H, W, 4), np.uint8)
    occ = [[grid[y][x] != '.' for x in range(W)] for y in range(H)]
    # 무게 중심 (그러데이션 기준)
    pts = [(x, y) for y in range(H) for x in range(W) if occ[y][x]]
    if not pts: return Image.fromarray(img, 'RGBA')
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    span = max(4, max(abs(p[0] - cx) + abs(p[1] - cy) for p in pts))
    lx, ly = light
    def same(x, y, ch):
        return 0 <= x < W and 0 <= y < H and grid[y][x] == ch
    for y in range(H):
        for x in range(W):
            ch = grid[y][x]
            if ch == '.': continue
            if ch == '*':
                img[y, x] = spec; continue
            ramp_ = R[ch]
            t = 2.0
            # 대각선 그러데이션: 빛 쪽(왼쪽 위)이 밝음
            t += grad * ((x - cx) * lx + (y - cy) * ly) / span
            # 같은 재질 경계: 빛 쪽 가장자리 밝게, 반대쪽 어둡게
            if rim:
                if not same(x + lx, y, ch) or not same(x, y + ly, ch): t += 0.9
                if not same(x - lx, y, ch) or not same(x, y - ly, ch): t -= 0.9
            if tones and (x, y) in tones: t = tones[(x, y)]
            i = int(round(min(4, max(0, t))))
            img[y, x] = ramp_[i]
    if outline:
        out = img.copy()
        for y in range(H):
            for x in range(W):
                if occ[y][x]: continue
                nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W and 0 <= y + dy < H and occ[y + dy][x + dx]]
                if not nb: continue
                ch = grid[nb[0][1]][nb[0][0]]
                base = R.get(ch, R[next(iter(R))])[0]
                out[y, x] = (int(base[0] * 0.45), int(base[1] * 0.4), int(base[2] * 0.48), 255)
        img = out
    return Image.fromarray(img.copy(), 'RGBA').copy()

def paste_grid(img, rows, pal, ox=0, oy=0):
    """색을 손으로 정할 때: pal {글자: (r,g,b,a)}"""
    px = img.load()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and ch in pal: px[ox + i, oy + j] = pal[ch]
    return img
