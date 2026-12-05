# 도트 명암 도우미
# - 재질(글자)마다 색을 하나만 정하면, 모양(원통/평면/공)에 맞춰 4~5단계 명암을 자동으로 넣음
# - 어두운 쪽은 푸른/보랏빛, 밝은 쪽은 노란빛으로 색조를 살짝 돌림 (hue shift)
# - 외곽선 'k'는 검정이 아니라 맞닿은 재질의 가장 어두운 색으로 칠함 (sel-out)
import colorsys, math
from PIL import Image

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))

def _shift_hue(h, target, amt):
    d = ((target - h + 0.5) % 1.0) - 0.5
    return (h + d * amt) % 1.0

def ramp(rgb, n=6, spread=1.0, warm=0.10, cool=0.16):
    """rgb 기준색 -> [외곽, 그림자, 반그림자, 기본, 밝음, 하이라이트] (n=6)"""
    r, g, b = [c / 255 for c in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    # 기본색은 3번 자리
    steps = [-0.46, -0.27, -0.12, 0.0, 0.12, 0.24][:n]
    for i, st in enumerate(steps):
        st *= spread
        if st < 0:
            t = -st / 0.46
            sv = (max(r, g, b) - min(r, g, b)) / max(max(r, g, b), 1e-6)
            if sv < 0.16:                                      # 흰색·회색: 그림자를 살짝 푸른 회색으로
                hv, _, vv = colorsys.rgb_to_hsv(r, g, b)
                hh2 = _shift_hue(hv if sv > 0.02 else 0.60, 0.60, 0.65 * min(1, t * 1.6))
                ll2 = clamp(l + st * (0.85 + 0.3 * l))
                vv2 = clamp(ll2 * 1.06)
                rr, gg, bb = colorsys.hsv_to_rgb(hh2, clamp(sv + 0.09 * t), vv2)
                out.append((int(rr * 255 + .5), int(gg * 255 + .5), int(bb * 255 + .5)))
                continue
            hh = _shift_hue(h, 0.70, cool * t * 1.4)          # 푸른/보랏빛 쪽
            ss = clamp(s + 0.12 * t)
            if i == 0: ss = min(ss, 0.62) * 0.8               # 외곽선은 채도를 낮춤
            ll = clamp(l + st * (0.85 + 0.3 * l))
        elif st > 0:
            t = st / 0.24
            hh = _shift_hue(h, 0.14, warm * t)               # 노란빛 쪽
            ll = clamp(l + st * (1.0 - l) * 1.6 + 0.02 * t)
            ss = clamp(s - 0.10 * t * s if s > 0.08 else 0.06 + 0.04 * t)
        else:
            hh, ll, ss = h, l, s
        rr, gg, bb = colorsys.hls_to_rgb(hh, ll, ss)
        out.append((int(rr * 255 + .5), int(gg * 255 + .5), int(bb * 255 + .5)))
    return out

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t + .5) for i in range(3))

class M:
    """재질: 기준색, 모양, 광택"""
    def __init__(self, rgb, shape='flat', gloss=False, spread=1.0, light=(0.3, 0.25), lo=1, hi=None, edge=True):
        self.rgb = rgb; self.shape = shape; self.gloss = gloss; self.edge = edge
        self.r = ramp(rgb, spread=spread)
        self.light = light; self.lo = lo
        self.hi = hi if hi is not None else (5 if gloss else 4)

def _components(grid, ch):
    H, W = len(grid), len(grid[0])
    seen = set(); comps = []
    for y in range(H):
        for x in range(W):
            if grid[y][x] == ch and (x, y) not in seen:
                st = [(x, y)]; seen.add((x, y)); comp = []
                while st:
                    cx, cy = st.pop(); comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and grid[ny][nx] == ch:
                            seen.add((nx, ny)); st.append((nx, ny))
                comps.append(comp)
    return comps

def _val(shape, u, v, light):
    lx, ly = light
    if shape == 'cyl':        # 세로 원통: 왼쪽 30% 근처가 가장 밝음
        d = (u - lx) / (1 - lx) if u > lx else (lx - u) / lx * 0.55
        return 1 - d * d * 0.95 - v * 0.08
    if shape == 'hcyl':       # 가로 원통
        d = (v - ly) / (1 - ly) if v > ly else (ly - v) / ly * 0.55
        return 1 - d * d * 0.95 - u * 0.08
    if shape == 'sphere':
        d = math.hypot(u - lx, v - ly)
        return 1 - d * 0.95
    if shape == 'flat':       # 평면: 왼쪽 위가 살짝 밝음
        return 0.80 - (u * 0.5 + v * 0.5) * 0.42
    if shape == 'top':        # 윗면 (밝은 면)
        return 0.92 - u * 0.25
    if shape == 'side':       # 옆면 (어두운 면)
        return 0.42 - v * 0.15
    if shape == 'even':
        return 0.62
    return 0.6

def render(art, mats, fixed=None, outline='k', edge=True):
    """art: 여러 줄 문자열. mats: 글자 -> M 또는 (재질글자, 단계) 또는 RGB. fixed: 글자 -> RGB"""
    fixed = fixed or {}
    rows = [r for r in art.strip('\n').split('\n')]
    W = max(len(r) for r in rows); H = len(rows)
    grid = [list(r.ljust(W, '.')) for r in rows]
    out = [[None] * W for _ in range(H)]
    owner = [[None] * W for _ in range(H)]   # 외곽선 계산용: 칸마다 재질 램프

    def inside(x, y): return 0 <= x < W and 0 <= y < H and grid[y][x] != '.'

    # 재질 칸
    for ch, m in mats.items():
        if isinstance(m, M):
            for comp in _components(grid, ch):
                xs = [p[0] for p in comp]; ys = [p[1] for p in comp]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                w = x1 - x0 + 1; h = y1 - y0 + 1
                for (x, y) in comp:
                    u = (x - x0 + 0.5) / w; v = (y - y0 + 0.5) / h
                    val = _val(m.shape, u, v, m.light)
                    if edge and m.edge:
                        up = grid[y-1][x] if y > 0 else '.'
                        dn = grid[y+1][x] if y < H-1 else '.'
                        lf = grid[y][x-1] if x > 0 else '.'
                        rt = grid[y][x+1] if x < W-1 else '.'
                        if up != ch and up != '.' and up != outline and m.shape not in ('top',): val -= 0.10   # 위에 다른 물체: 그늘
                        if dn != ch and m.shape not in ('top', 'side'): val -= 0.10
                        if rt != ch and m.shape in ('flat', 'sphere', 'even'): val -= 0.08
                        if (up == outline or up == '.') and m.shape in ('flat', 'even', 'hcyl'): val += 0.10
                    if val < 0.22: idx = 1
                    elif val < 0.44: idx = 2
                    elif val < 0.70: idx = 3
                    elif val < 0.90: idx = 4
                    else: idx = 5
                    idx = max(m.lo, min(m.hi, idx))
                    out[y][x] = m.r[idx]; owner[y][x] = m.r
        elif isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], str):
            base = mats[m[0]]
            for y in range(H):
                for x in range(W):
                    if grid[y][x] == ch:
                        out[y][x] = base.r[m[1]]; owner[y][x] = base.r
    for ch, c in fixed.items():
        for y in range(H):
            for x in range(W):
                if grid[y][x] == ch:
                    out[y][x] = c; owner[y][x] = ramp(c)
    # 외곽선
    for y in range(H):
        for x in range(W):
            if grid[y][x] != outline: continue
            cands = []
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and owner[ny][nx] is not None and grid[ny][nx] != outline:
                    cands.append(owner[ny][nx])
            if cands:
                # 가장 어두운 재질 기준
                rr = min(cands, key=lambda r: sum(r[0]))
                c = rr[0]
                # 왼쪽 위 바깥 테두리는 조금 밝게, 오른쪽 아래는 더 어둡게
                outside_tl = (not inside(x-1, y)) or (not inside(x, y-1))
                outside_br = (not inside(x+1, y)) or (not inside(x, y+1))
                if outside_br and not outside_tl:
                    c = mix(c, (20, 14, 30), 0.35)
                elif outside_tl and not outside_br:
                    c = mix(c, rr[1], 0.25)
            else:
                c = (36, 28, 44)
            out[y][x] = c
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if out[y][x] is not None:
                im.putpixel((x, y), tuple(out[y][x]) + (255,))
    return im

def count_colors(im):
    return len(set(p for p in im.getdata() if p[3] > 0))

def preview(images, path, scale=5, cols=10, bg=(52, 44, 36), label=None):
    cw = 16 * scale + 16
    rows = (len(images) + cols - 1) // cols
    pv = Image.new('RGBA', (cols * cw, rows * cw), bg + (255,))
    for i, im in enumerate(images):
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        ox = (i % cols) * cw + (cw - big.width) // 2
        oy = (i // cols) * cw + (cw - big.height) // 2
        pv.paste(big, (ox, oy), big)
    pv.save(path)
