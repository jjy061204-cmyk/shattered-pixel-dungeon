# 고룡의 둥지 몹 손도트 도구: 글자 격자 → 그림, 부분 겹치기, 바깥 외곽선
from PIL import Image

PAL = {
    # 흰 비늘
    'W': (252, 248, 238), 'w': (230, 222, 204), 's': (196, 184, 164), 'S': (150, 136, 118),
    # 금 (뿔·발톱·장식·배)
    'Y': (255, 232, 140), 'y': (234, 186, 76), 'o': (184, 126, 44), 'O': (128, 82, 30),
    # 날개막 (따뜻한 금빛 살구)
    'M': (250, 212, 140), 'm': (222, 166, 92), 'n': (172, 116, 60),
    # 눈·불
    'R': (224, 56, 40), 'E': (90, 214, 200), 'F': (255, 176, 64), 'f': (255, 244, 186),
    # 옷 (흰 천·금 테두리·붉은 띠)
    'C': (246, 242, 234), 'c': (214, 206, 192), 'x': (170, 160, 146), 'r': (176, 52, 48), 'q': (124, 34, 34),
    # 뼈·넋불
    'B': (240, 234, 218), 'b': (196, 186, 168), 'g': (120, 110, 100), 'G': (58, 50, 48), 'T': (70, 230, 210), 't': (30, 140, 132),
    # 나무·가죽·쇠
    'L': (150, 104, 62), 'l': (104, 70, 42), 'I': (200, 206, 214), 'i': (130, 138, 150),
    # 짙은 칸 (입 안·그림자)
    'K': (52, 40, 36), 'k': (92, 72, 62),
    # 12-15 추가: 뼈 중간빛·붉은 넋불·찢어진 날개막
    'p': (222, 214, 196), 'H': (255, 170, 140), 'h': (132, 26, 26), 'P': (158, 136, 142), 'Q': (108, 90, 100),
}

# 명암 단계 (밝음 → 어두움)
DARKER = {'W': 'w', 'w': 's', 's': 'S', 'Y': 'y', 'y': 'o', 'o': 'O', 'M': 'm', 'm': 'n',
          'C': 'c', 'c': 'x', 'B': 'p', 'p': 'b', 'b': 'g', 'L': 'l', 'P': 'Q', 'r': 'q'}
LIGHTER = {'w': 'W', 's': 'w', 'y': 'Y', 'o': 'y', 'm': 'M', 'c': 'C', 'p': 'B', 'b': 'p', 'l': 'L', 'Q': 'P', 'q': 'r'}

def shade(c, keep=''):
    """덩어리 아래 가장자리는 한 단계 어둡게, 위 가장자리는 한 단계 밝게 (두께 2칸 이상인 곳만)"""
    out = dict(c)
    for (x, y), ch in c.items():
        if ch in keep: continue
        up, dn = (x, y - 1) in c, (x, y + 1) in c
        if up and not dn and ch in DARKER and (x, y - 2) in c: out[(x, y)] = DARKER[ch]
        elif dn and not up and ch in LIGHTER and (x, y + 2) in c: out[(x, y)] = LIGHTER[ch]
    return out

def scales(c, area='W', to='w', step=3):
    """넓은 흰 비늘 면에 비늘 무늬 (사방이 같은 색일 때만)"""
    out = dict(c)
    for (x, y), ch in c.items():
        if ch != area: continue
        if (x + 2 * y) % step: continue
        if all(c.get((x + dx, y + dy)) == area for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[(x, y)] = to
    return out

def line(c, a, b, ch, over=True):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    pts = []
    for t in range(n + 1):
        p = (round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n))
        if over or p not in c: c[p] = ch
        pts.append(p)
    return pts
OUTLINE = (52, 40, 38, 255)

def grid(rows):
    w = max(len(r) for r in rows)
    return [r.ljust(w, '.') for r in rows]

def draw(canvas, rows, ox=0, oy=0):
    """canvas: dict (x,y)->char. '.' 는 비움, ' ' 도 비움"""
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ': continue
            canvas[(x + ox, y + oy)] = ch
    return canvas

def erase(canvas, rows, ox=0, oy=0):
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '#': canvas.pop((x + ox, y + oy), None)
    return canvas

def render(canvas, W, H, outline=True):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
    for (x, y), ch in canvas.items():
        if 0 <= x < W and 0 <= y < H: p[x, y] = PAL[ch] + (255,)
    if outline:
        out = im.copy(); q = out.load()
        for y in range(H):
            for x in range(W):
                if p[x, y][3]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and p[nx, ny][3] and p[nx, ny][:3] not in (PAL['f'], PAL['F'], PAL['H']):
                        q[x, y] = OUTLINE; break
        im = out
    return im

def sheet(frames, fw, fh):
    s = Image.new('RGBA', (fw * len(frames), fh), (0, 0, 0, 0))
    for i, f in enumerate(frames): s.alpha_composite(f, (i * fw, 0))
    return s

def preview(sheets, path, scale=6):
    W = max(s.width for s in sheets) * scale + 20
    H = sum(s.height * scale + 12 for s in sheets) + 10
    pv = Image.new('RGBA', (W, H), (96, 92, 100, 255)); y = 8
    for s in sheets:
        pv.alpha_composite(s.resize((s.width * scale, s.height * scale), Image.NEAREST), (10, y)); y += s.height * scale + 12
    pv.save(path)
