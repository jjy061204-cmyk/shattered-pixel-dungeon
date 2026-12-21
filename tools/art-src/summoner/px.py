# 소환사 소환수 손도트 도구: 글자 격자(종마다 팔레트) → 13장 동작 시트
#  격자는 오른쪽을 보는 서 있는 모습 A 하나(+ 걷는 모습 B의 다리 줄, 공격 모습 C는 선택).
#  동작은 A·B·C에서 자동으로: 대기(눈 깜빡임) · 걷기(B·한 칸 뜀) · 공격(뒤로 젖혔다 앞으로 내지름/기울임) · 쓰러짐(눌리며 흐려짐)
#  시트 칸 차례 (SummonSprite와 맞출 것): 0-1 대기, 2-5 걷기, 6-8 공격, 9-12 쓰러짐
from PIL import Image

def parse(rows, W, H, dx=0, dy=0):
    c = {}
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ': continue
            X, Y = x + dx, y + dy
            if 0 <= X < W and 0 <= Y < H: c[(X, Y)] = ch
    return c

def shift(c, dx, dy, rows=None):
    """rows=(y0,y1) 이면 그 줄들만 옮김"""
    out = {}
    for (x, y), ch in c.items():
        if rows is None or rows[0] <= y <= rows[1]: out[(x + dx, y + dy)] = ch
        else: out[(x, y)] = ch
    return out

def lean(c, top, waist, amount):
    """허리(waist) 위 줄들을 위로 갈수록 amount칸까지 앞으로 (기울이기)"""
    out = {}
    for (x, y), ch in c.items():
        if y < waist:
            k = round(amount * (waist - y) / max(1, waist - top))
            out[(x + k, y)] = ch
        else: out[(x, y)] = ch
    return out

def squash(c, H, k):
    """바닥에 붙인 채 세로로 눌러 줄임 (쓰러짐)"""
    ys = [y for (_, y) in c]
    if not ys: return c
    bot = max(ys); out = {}
    for (x, y), ch in c.items():
        ny = bot - round((bot - y) * k)
        nx = x + round((bot - y) * (1 - k) * 0.35)
        out[(nx, ny)] = ch
    return out

def replace(c, a, b):
    return {p: (b if ch == a else ch) for p, ch in c.items()}

def render(c, pal, W, H, outline=(30, 24, 30), alpha=255, glow=()):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
    for (x, y), ch in c.items():
        if 0 <= x < W and 0 <= y < H and ch in pal:
            col = pal[ch]
            p[x, y] = tuple(col[:3]) + (alpha if len(col) < 4 else min(alpha, col[3]),)
    if outline:
        q = im.copy().load()
        for y in range(H):
            for x in range(W):
                if p[x, y][3]: continue
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + ddx, y + ddy
                    if 0 <= nx < W and 0 <= ny < H and p[nx, ny][3] and c.get((nx, ny)) not in glow:
                        q[x, y] = tuple(outline) + (alpha,); break
        out = Image.new('RGBA', (W, H)); out.putdata([q[x, y] for y in range(H) for x in range(W)])
        im = out
    return im

def build(spec):
    """spec: dict(W,H,pal,A,[B legs rows dict or full],[C],eyes='e',blink='3',waist,top,ranged,hand,float)"""
    W, H, pal = spec['W'], spec['H'], spec['pal']
    A = parse(spec['A'], W, H)
    if 'B' in spec: B = parse(spec['B'], W, H)
    elif 'legsB' in spec:
        y0, rows = spec['legsB']
        B = {p: ch for p, ch in A.items() if p[1] < y0}
        B.update(parse(rows, W, H, 0, y0))
    elif spec.get('float'):
        B = shift(A, 0, -1)
    else:
        B = squash(A, H, 0.88)
    blink = replace(A, spec.get('eye', 'e'), spec.get('blink', '3'))
    frames = [A, blink]
    if spec.get('float'):
        run = [shift(A, 0, -1), A, shift(A, 0, 1), A]
    else:
        run = [B, shift(A, 0, -1), B, A]
    frames += run
    top, waist = spec.get('top', 3), spec.get('waist', 10)
    if 'C' in spec:
        C = parse(spec['C'], W, H)
    elif spec.get('ranged'):
        C = lean(A, top, waist, 1)
        hx, hy = spec.get('hand', (W - 3, waist - 2))
        for (gx, gy, ch) in ((hx, hy, 'G'), (hx + 1, hy, 'g'), (hx - 1, hy, 'g'), (hx, hy - 1, 'g'), (hx, hy + 1, 'g')):
            C[(gx, gy)] = ch
    else:
        C = shift(lean(A, top, waist, 2), 1, 0)
    frames += [lean(shift(A, -1, 0), top, waist, -1), C, A]
    die = [squash(A, H, 0.8), squash(A, H, 0.6), squash(A, H, 0.4), squash(A, H, 0.25)]
    imgs = [render(f, pal, W, H, glow=spec.get('glowchars', ('G', 'g'))) for f in frames]
    imgs += [render(d, pal, W, H, alpha=a) for d, a in zip(die, (255, 230, 190, 140))]
    sheet = Image.new('RGBA', (W * len(imgs), H), (0, 0, 0, 0))
    for i, f in enumerate(imgs): sheet.alpha_composite(f, (i * W, 0))
    return sheet
