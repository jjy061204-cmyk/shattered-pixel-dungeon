# 거대 슬라임 그림: 원작 슬라임(14x12) 프레임을 Scale2x(EPX)로 28x24로 키우고, 안쪽에 핵과 기포를 더함
from PIL import Image
import sys
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
src = Image.open(A + 'sprites/slime.png').convert('RGBA')
FW, FH = 14, 12
def frame(i):
    cols = src.size[0] // FW
    x = (i % cols) * FW; y = (i // cols) * FH
    return src.crop((x, y, x + FW, y + FH))
def epx(im):
    w, h = im.size; p = im.load()
    out = Image.new('RGBA', (w * 2, h * 2)); o = out.load()
    def g(x, y):
        x = min(max(x, 0), w - 1); y = min(max(y, 0), h - 1); return p[x, y]
    for y in range(h):
        for x in range(w):
            P = p[x, y]; A_ = g(x, y - 1); B = g(x + 1, y); C = g(x - 1, y); D = g(x, y + 1)
            e1 = A_ if (C == A_ and C != D and A_ != B) else P
            e2 = B if (A_ == B and A_ != C and B != D) else P
            e3 = C if (D == C and D != B and C != A_) else P
            e4 = D if (B == D and B != A_ and D != C) else P
            o[2*x, 2*y] = e1; o[2*x+1, 2*y] = e2; o[2*x, 2*y+1] = e3; o[2*x+1, 2*y+1] = e4
    return out
def decorate(im, k):
    # 몸통 안쪽(불투명하고 외곽선이 아닌 칸)에 어두운 핵과 밝은 기포
    w, h = im.size; p = im.load()
    body = [(x, y) for y in range(h) for x in range(w) if p[x, y][3] > 0]
    if not body: return im
    xs = [b[0] for b in body]; ys = [b[1] for b in body]
    cx = (min(xs) + max(xs)) // 2; cy = (min(ys) + max(ys)) // 2 + 2
    def inside(x, y):
        return 0 <= x < w and 0 <= y < h and p[x, y][3] > 0 and all(
            0 <= x+dx < w and 0 <= y+dy < h and p[x+dx, y+dy][3] > 0 for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
    def lum(c): return c[0] + c[1] + c[2]
    # 핵 (짙은 초록)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx*dx + dy*dy <= 5 and inside(cx+dx, cy+dy):
                c = p[cx+dx, cy+dy]
                p[cx+dx, cy+dy] = (max(0, c[0]-60), max(0, c[1]-70), max(0, c[2]-50), 255)
    for (dx, dy) in ((-1, -1), (0, -1)):
        if inside(cx+dx, cy+dy): p[cx+dx, cy+dy] = (60, 120, 40, 255)
    # 기포
    for (bx, by) in ((cx-5, cy-3), (cx+4, cy-4), (cx+6, cy+1)):
        if inside(bx, by): p[bx, by] = (220, 255, 200, 255)
    return im
def thin(im):
    # Scale2x로 두꺼워진 외곽선을 1칸으로: 투명한 칸과 맞닿지 않은 외곽선 칸은 옆의 몸통 색으로
    w, h = im.size; p = im.load()
    def lum(c): return c[0] + c[1] + c[2]
    out = im.copy(); o = out.load()
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if c[3] == 0 or lum(c) > 200: continue
            nb = [(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))]
            if any(not (0 <= nx < w and 0 <= ny < h) or p[nx, ny][3] == 0 for nx, ny in nb): continue
            body = [p[nx, ny] for nx, ny in nb if lum(p[nx, ny]) > 200]
            if body: o[x, y] = body[0]
    return out
def decorate2(im, k):
    w, h = im.size; p = im.load()
    body = [(x, y) for y in range(h) for x in range(w) if p[x, y][3] > 0]
    if not body: return im
    xs = [b[0] for b in body]; ys = [b[1] for b in body]
    cx = (min(xs) + max(xs)) // 2; cy = (min(ys) + max(ys)) // 2 + 2
    def inside(x, y):
        return 0 <= x < w and 0 <= y < h and p[x, y][3] > 0 and all(
            0 <= x+dx < w and 0 <= y+dy < h and p[x+dx, y+dy][3] > 0 for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)))
    for dy in range(-1, 2):
        for dx in range(-2, 2):
            if inside(cx+dx, cy+dy):
                p[cx+dx, cy+dy] = (44, 128, 44, 255) if (dx in (-2, 1) or dy != 0) else (36, 104, 36, 255)
    for (bx, by) in ((cx-5, cy-3), (cx+4, cy-4), (cx+6, cy+1)):
        if inside(bx, by): p[bx, by] = (210, 250, 190, 255)
    return im
frames = [decorate2(thin(epx(frame(i))), i) for i in range(8)]
sheet = Image.new('RGBA', (28 * 8, 24), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.paste(f, (i * 28, 0))
pv = sheet.resize((sheet.size[0] * 4, sheet.size[1] * 4), Image.NEAREST)
bg = Image.new('RGBA', pv.size, (40, 40, 48, 255)); bg.paste(pv, (0, 0), pv)
orig = Image.new('RGBA', (14*8, 12), (0,0,0,0))
for i in range(8): orig.paste(frame(i), (i*14, 0))
o2 = orig.resize((orig.size[0]*4, orig.size[1]*4), Image.NEAREST)
cmp_ = Image.new('RGBA', (max(bg.size[0], o2.size[0]), bg.size[1] + o2.size[1] + 8), (40, 40, 48, 255))
cmp_.paste(o2, (0, 0), o2); cmp_.paste(bg, (0, o2.size[1] + 8))
cmp_.save('pv.png')
if len(sys.argv) > 1: sheet.save(A + 'sprites/giant_slime.png'); print('written')
