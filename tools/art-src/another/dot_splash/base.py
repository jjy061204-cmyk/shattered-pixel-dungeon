# 도트판 영웅 선택 화면 공용 (12-26) — 인물은 사용자가 GPT로 뽑은 그림 그대로(*_src.png), 배경은 같은 도트 굵기로 여기서 그림
#  받은 그림의 도트 한 칸은 1254픽셀 그림에서 13~15픽셀. 0.53배로 줄이면 기사단장과 키가 같고(450줄 화면에서 250줄 안팎) 한 칸이 7~8픽셀 → 배경은 한 칸 8픽셀, 200x113칸
#  저장은 1600x900 (HeroSelectScene이 그림 크기에 맞춰 배율을 정함)
#  세로 휴대폰에는 칸으로 가로 75~125만 보이고 아래 22%는 단추에 가려짐. 발은 80줄
import os, sys, math, random
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes')
W, H, S, FEET = 200, 113, 8, 80
YY, XX = np.mgrid[0:H, 0:W]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16. - .47
BB = BAYER[YY % 4, XX % 4]
img = np.zeros((H, W, 3), int)

def px(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H: img[y, x] = c
def box(x0, y0, x1, y1, c): img[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = c
def mul(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mix(a, b, t): return tuple(int(u + (v - u) * t) for u, v in zip(a, b))
def pick(cols, t, dither=.34):
    """t(0~1 배열)를 빛깔 단으로 끊음 (경계는 체크 디더)"""
    n = len(cols) - 1; return np.array(cols)[np.clip(np.floor(t * n + .5 + BB * dither), 0, n).astype(int)]
def put(mask, col): img[mask] = col[mask] if isinstance(col, np.ndarray) and col.ndim == 3 else col
def art(rows, x, y, pal, flip=False):
    """글자 격자 손도트 ('.'은 비움)"""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r[::-1] if flip else r):
            if ch != '.': px(x + i, y + j, pal[ch])
def line(x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for k in range(n):
        t = k / float(max(1, n - 1)); x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
        if abs(x1 - x0) >= abs(y1 - y0): box(x, y, x + 1, y + w, c)
        else: box(x, y, x + w, y + 1, c)

def bricks(mask, base, bw=9, bh=4, seed=1, joint=.74, var=.09, light=1.10, x0=0, y0=0):
    """돌벽을 mask 안에만: 줄마다 어긋난 돌, 윗변은 밝게·줄눈은 어둡게"""
    r = random.Random(seed)
    for j, y in enumerate(range(y0, H, bh)):
        x = x0 - (bw // 2 if j % 2 else 0) - r.randint(0, 1)
        while x < W:
            w = bw + r.choice((-1, 0, 0, 1)); c = mul(base, 1 + r.uniform(-var, var))
            for yy in range(y, min(y + bh, H)):
                for xx in range(max(x, 0), min(x + w, W)):
                    if mask[yy, xx]: img[yy, xx] = mul(c, joint) if (yy == y + bh - 1 or xx == x + w - 1) else mul(c, light) if yy == y else c
            x += w

def light(cx, cy, r, col, k=.6, steps=5, sq=1.0, mask=None):
    """빛 웅덩이: 몇 단으로 끊어 더함"""
    d = np.hypot(XX - cx, (YY - cy) * sq); g = np.clip(np.floor(np.clip(1 - d / r, 0, 1) * steps + BB * .35 + .3) / steps, 0, 1) * k
    if mask is not None: g = g * mask
    img[:] = np.clip(img + np.array(col) * g[..., None], 0, 255).astype(int)
def dark(v, n=9, top=.55):
    v = np.clip(np.round(v * n + BB * .3) / n, 0, top); img[:] = (img * (1 - v)[..., None]).astype(int)
def oval(cx, cy, a, b):
    """납작한 고리용: (안쪽 비율 e, e에서 r까지의 칸 거리를 주는 함수, 각도)"""
    x, y = (XX + .5 - cx) / a, (YY + .5 - cy) / b; e = np.hypot(x, y); g = np.hypot(x / a, y / b) / np.maximum(e, .02)
    return e, (lambda r: (e - r) / np.maximum(g, 1e-4)), np.arctan2(y, x)
def vignette(side=.30, foot=.28):
    dark(np.clip((np.abs(XX - 99.5) - 66) / 34., 0, 1) * side + np.clip((YY - 88) / 25., 0, 1) * foot)

def clean(path):
    """받은 그림에서 칸 경계의 번짐을 없앰: 고르지 않은 점은 둘레 고른 점 가운데 빛깔이 가장 가까운 것으로"""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int); h, w = a.shape[:2]
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); v = np.zeros((h, w), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): v = np.maximum(v, np.abs(p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] - a).sum(2))
    flat = v < 26; R = 4; best = np.where(flat, 0, 10 ** 6); out = a.copy()
    q = np.pad(a, ((R, R), (R, R), (0, 0)), 'edge'); f = np.pad(flat, R, constant_values=False)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            nb = q[R + dy:R + dy + h, R + dx:R + dx + w]; d = np.where(f[R + dy:R + dy + h, R + dx:R + dx + w], np.abs(nb - a).sum(2) + 6 * (abs(dy) + abs(dx)), 10 ** 6)
            t = d < best; best[t] = d[t]; out[t] = nb[t]
    return out

def cut(name, k=.53):
    m = clean(os.path.join(HERE, name + '_src.png')); r, g, b = m[..., 0], m[..., 1], m[..., 2]
    bg = (r > 200) & (b > 200) & (g < 70); mix_ = ~bg & (r > g + 60) & (b > g + 60) & (np.minimum(r, b) > 40)
    m[mix_ & (g < 70)] = (30, 16, 40)                                                   # 가장자리에 남은 마젠타는 외곽선 빛깔로
    ys, xs = np.where(~bg); x0, x1, y0, y1 = int(np.percentile(xs, .02)), int(np.percentile(xs, 99.98)) + 1, int(np.percentile(ys, .02)), int(np.percentile(ys, 99.98)) + 1
    w, h = int(round((x1 - x0) * k)), int(round((y1 - y0) * k)); X = np.clip((x0 + (np.arange(w) + .5) / k).astype(int), 0, m.shape[1] - 1); Y = np.clip((y0 + (np.arange(h) + .5) / k).astype(int), 0, m.shape[0] - 1)
    return Image.fromarray(np.dstack([m[Y][:, X], np.where(bg[Y][:, X], 0, 255)]).astype(np.uint8), 'RGBA')

def finish(name, out, person, dx=0, shade=(20, 2.6), old=()):
    big = Image.fromarray(img.astype(np.uint8)).resize((W * S, H * S), 0).crop((0, 0, 1600, 900)).convert('RGBA')
    sh = np.zeros((H, W), np.uint8); sh[((XX - 99.5 - dx / 8.) / shade[0]) ** 2 + ((YY - (FEET - .4)) / shade[1]) ** 2 < 1] = 120
    s = Image.new('RGBA', (W, H), (12, 8, 26, 255)); s.putalpha(Image.fromarray(sh)); big.alpha_composite(s.resize((W * S, H * S), 0).crop((0, 0, 1600, 900)))
    a = cut(person); x = 800 - a.width // 2 + dx; big.alpha_composite(a, (x, FEET * S - a.height)); im = big.convert('RGB')
    print(name, '인물', a.size, '가로', x / 2., (x + a.width) / 2., '(세로 휴대폰 299~501)')
    if 'write' in sys.argv: im.save(os.path.join(OUT, out), optimize=True); print(os.path.normpath(os.path.join(OUT, out)), os.path.getsize(os.path.join(OUT, out)))
    d = '/home/claude/work/dsp'
    if os.path.isdir(d): im.save('%s/%s.png' % (d, name)); im.crop((598, 0, 1002, 900)).save('%s/%s_port.png' % (d, name))
    return im
