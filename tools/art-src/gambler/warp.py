# 도박사 GPT 그림(cut.png) → 뱀파이어 인게임 도트와 같은 방식의 64x64 꼬마 도트
#  1) 부위별로 휘어 옮김 (머리·모자는 크게, 몸은 작게, 카드 쥔 손은 따로) - 64칸의 S배 고해상도로
#  2) S x S 칸마다 대표색(가운데 색, 어두운 선이 많으면 어두운 색)으로 줄임
#  3) 또렷하게·채도 살짝 올리고, 색 수를 줄이고, 눈을 다시 찍고, 외곽선
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

S = 4
SRC = np.array(Image.open(sys.argv[1] if len(sys.argv) > 1 else 'cut.png').convert('RGBA')).astype(np.float64)
A = (SRC[..., 3] / 255.0)
H0, W0 = A.shape
YY, XX = np.mgrid[0:H0, 0:W0]
def sat(x):
    s = np.zeros((x.shape[0] + 1, x.shape[1] + 1) + x.shape[2:]); s[1:, 1:] = x.cumsum(0).cumsum(1); return s
def box(s, x0, y0, x1, y1):
    x0 = int(np.clip(round(x0), 0, W0)); x1 = int(np.clip(round(x1), 0, W0)); y0 = int(np.clip(round(y0), 0, H0)); y1 = int(np.clip(round(y1), 0, H0))
    if x1 <= x0: x1 = min(W0, x0 + 1)
    if y1 <= y0: y1 = min(H0, y0 + 1)
    if x1 <= x0 or y1 <= y0: return None, 0
    return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0], (x1 - x0) * (y1 - y0)
def lin(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return lambda v: float(np.interp(v, xs, ys))

# ── 원본의 기준점 (cut.png 좌표) ──
P = dict(
    hat_top=5, brim=150, eyes=225, chin=272,       # 머리
    cx_head=510,                                   # 얼굴 가운데
    cx_body=520,
    hand=(650, 135, 830, 450),                     # 카드 부채를 쥔 손 + 소매 상자
)
CHIN = P['chin']
HAND = (XX >= P['hand'][0]) & (XX <= P['hand'][2]) & (YY >= P['hand'][1]) & (YY <= P['hand'][3]) & ((YY < 330) | (XX >= 695))
HEAD = (YY < CHIN) & ~HAND & ~((XX < 385) & (YY > 165))
BODY = ~HEAD & ~HAND
# 출력(64칸) 좌표: 모자 꼭대기 2, 챙 12, 눈 23, 턱 29, 발 63
hy = lin([(-10, 5 - 12 / 0.076), (2, 5), (13, P['brim']), (22.5, P['eyes']), (29, CHIN), (40, CHIN + 11 / 0.13)])
def hxs(oy): return float(np.interp(oy, [2, 11, 15, 30], [0.13, 0.13, 0.16, 0.16]))
by = lin([(28, CHIN - 8), (29, CHIN), (32, 330), (41, 560), (47, 700), (54, 900), (63.9, H0)])
def bsx(oy): return float(np.interp(oy, [28.5, 31, 36, 50, 64], [0.10, 0.075, 0.052, 0.046, 0.046]))
SC = 0.08
HOX, HOY = 41.0, 11.0

def build(S):
    N = 64 * S
    out = np.zeros((N, N, 4))
    rgb = SRC[..., :3]
    parts = np.full((N, N), '', object)
    for name, mask, xm, ym in (
            ('body', BODY, lambda ox, oy: (P['cx_body'] + (ox - 32) / bsx(oy), P['cx_body'] + (ox + 1 / S - 32) / bsx(oy)),
             lambda oy: None if oy + 1 / S < 28.5 else (by(oy), by(oy + 1 / S))),
            ('head', HEAD, lambda ox, oy: (P['cx_head'] + (ox - 32) / hxs(oy), P['cx_head'] + (ox + 1 / S - 32) / hxs(oy)),
             lambda oy: None if oy > 30 else (hy(oy), hy(oy + 1 / S))),
            ('hand', HAND, lambda ox, oy: (P['hand'][0] + (ox - HOX) / SC, P['hand'][0] + (ox + 1 / S - HOX) / SC),
             lambda oy: (P['hand'][1] + (oy - HOY) / SC, P['hand'][1] + (oy + 1 / S - HOY) / SC))):
        Mk = (mask * A)
        S_PM = sat(rgb * Mk[..., None]); S_M = sat(Mk)
        L = np.zeros((N, N, 4))
        for j in range(N):
            oy = j / S
            yr = ym(oy)
            if yr is None: continue
            for i in range(N):
                ox = i / S
                xr = xm(ox, oy)
                if xr[1] <= 0 or xr[0] >= W0 or yr[1] <= 0 or yr[0] >= H0: continue
                c, n = box(S_PM, xr[0], yr[0], xr[1], yr[1])
                if c is None: continue
                a, _ = box(S_M, xr[0], yr[0], xr[1], yr[1])
                if a <= 0: continue
                L[j, i, :3] = c / a; L[j, i, 3] = a / n
        m = L[..., 3] > 0.5
        out[m, :3] = L[m, :3]; out[m, 3] = 1; parts[m] = name
    return out, parts

def lum(c): return c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
def down(hr, parts, S, dark_th=30, dark_frac=0.5, cov=0.5):
    N = hr.shape[0] // S
    out = np.zeros((N, N, 4), np.uint8); P2 = np.full((N, N), '', object)
    for y in range(N):
        for x in range(N):
            blk = hr[y * S:(y + 1) * S, x * S:(x + 1) * S].reshape(-1, 4)
            on = blk[:, 3] > 0.5
            if on.mean() < cov: continue
            px = blk[on, :3]
            d = ((px[:, None, :] - px[None, :, :]) ** 2).sum(-1) ** 0.5
            c = px[d.sum(1).argmin()]
            L = lum(px); dk = L < dark_th
            if dk.mean() >= dark_frac and lum(c) >= dark_th:
                c = px[dk][np.argmin(lum(px[dk]))] * 0.5 + px[dk].mean(0) * 0.5
            out[y, x, :3] = np.clip(c, 0, 255); out[y, x, 3] = 255
            pb = parts[y * S:(y + 1) * S, x * S:(x + 1) * S].ravel()[on]
            vals, cnt = np.unique(pb, return_counts=True); P2[y, x] = vals[cnt.argmax()]
    return out, P2

def enhance(img, amt=0.7, satk=1.12, con=1.08):
    m = img[..., 3] > 0
    rgb = img[..., :3].astype(np.float64)
    _, (iy, ix) = ndi.distance_transform_edt(~m, return_indices=True)
    fill = rgb[iy, ix]
    bl = np.stack([ndi.gaussian_filter(fill[..., k], 0.8) for k in range(3)], -1)
    sh = fill + amt * (fill - bl)
    mean = sh.mean(-1, keepdims=True)
    sh = mean + (sh - mean) * satk
    sh = (sh - 128) * con + 128
    L = sh.mean(-1, keepdims=True)
    sh = np.where(L < 60, sh * 1.18 + 7, sh)          # 검은 옷·머리카락이 뭉개지지 않게 어두운 색을 살짝 들어 올림
    o = img.copy(); o[..., :3] = np.where(m[..., None], sh.clip(0, 255), 0).astype(np.uint8)
    return o

def quant(img, K=40):
    m = img[..., 3] > 0
    rgb = Image.fromarray(img[..., :3])
    q = rgb.quantize(K, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE).convert('RGB')
    o = img.copy(); o[..., :3] = np.where(m[..., None], np.array(q), 0); return o

# 줄이면 흐려지는 눈·카드는 원본 모양대로 한 칸씩 다시 찍음
EYES = [  # 크고 초록인 눈 (뱀파이어처럼 위 속눈썹 + 반짝임)
    (28, 21, (20, 14, 24)), (29, 21, (20, 14, 24)), (30, 21, (20, 14, 24)), (31, 21, (20, 14, 24)),
    (29, 22, (52, 160, 84)), (30, 22, (190, 250, 170)), (31, 22, (28, 96, 54)),
    (29, 23, (30, 112, 60)), (30, 23, (84, 206, 104)), (31, 23, (20, 78, 44)),
    (35, 21, (20, 14, 24)), (36, 21, (20, 14, 24)), (37, 21, (20, 14, 24)), (38, 21, (20, 14, 24)),
    (35, 22, (52, 160, 84)), (36, 22, (190, 250, 170)), (37, 22, (28, 96, 54)),
    (35, 23, (30, 112, 60)), (36, 23, (84, 206, 104)), (37, 23, (20, 78, 44)),
    (28, 25, (244, 176, 176)), (38, 25, (244, 176, 176)), (33, 26, (196, 120, 126)),
]
GOLD_D, GOLD, GOLD_L = (150, 110, 46), (214, 172, 82), (250, 226, 150)
FACE, FACE_L, SUIT = (34, 58, 38), (54, 86, 54), (150, 220, 110)
CARDS = [[(41, 13), (44, 11), (46, 19), (43, 21)], [(44, 10), (48, 10), (48, 18), (44, 18)], [(47, 11), (51, 12), (50, 19), (46, 19)]]
def despeckle(img, region, rounds=2):
    from collections import Counter
    for _ in range(rounds):
        o = img.copy(); m = img[..., 3] > 0
        for y in range(1, 63):
            for x in range(1, 63):
                if not m[y, x] or not region[y, x]: continue
                c = tuple(img[y, x, :3])
                nb = [tuple(img[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx]]
                if len(nb) < 4 or c in nb: continue
                col, cnt = Counter(nb).most_common(1)[0]
                if cnt >= 2: o[y, x, :3] = col
        img = o
    return img
def clean_strips(img):
    o = img.copy(); a = img[..., 3] > 0
    for y in range(1, 63):
        for x in range(0, 24):
            if a[y, x] and not a[y - 1, x] and not a[y + 1, x]: o[y, x] = 0
    return o
def retouch(img):
    from PIL import ImageDraw
    o = clean_strips(img)
    reg = np.zeros((64, 64), bool); reg[30:, :] = True
    o = despeckle(o, reg)
    for (x, y, c) in EYES:
        o[y, x, :3] = c; o[y, x, 3] = 255
    for ci, poly in enumerate(CARDS):
        mm = Image.new('L', (64, 64), 0); ImageDraw.Draw(mm).polygon(poly, fill=1, outline=1); mm = np.array(mm) > 0
        ed = mm & ~ndi.binary_erosion(mm, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        ys, xs = np.where(mm)
        for y, x in zip(ys, xs):
            if ed[y, x]: c = GOLD_L if (y == ys.min() or x == xs.min()) else (GOLD if ci == 1 else GOLD_D)
            else: c = FACE_L if ci == 1 else FACE
            o[y, x, :3] = c; o[y, x, 3] = 255
        iy, ix = np.where(mm & ~ed)
        cy, cx = int(round(iy.mean())), int(round(ix.mean()))
        for (dx, dy) in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)) if ci == 1 else ((0, 0), (0, -1)):
            o[cy + dy, cx + dx, :3] = SUIT
    return o

RING = (16, 10, 18)
def ring(img):
    a = img[..., 3] > 0
    r = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r] = RING + (255,); return img

if __name__ == '__main__':
    hr, parts = build(S)
    np.save('hr.npy', hr); np.save('hr_parts.npy', parts.astype(str))
    b, p2 = down(hr, parts, S)
    for nm, im_ in (('raw', b), ('enh', enhance(b, 0.4, 1.08, 1.04)), ('q', quant(enhance(b, 0.4, 1.08, 1.04), 48))):
        bg = Image.new('RGBA', (64, 64), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(im_)))
        bg.resize((512, 512), Image.NEAREST).save('v_' + nm + '.png')
    e = retouch(quant(enhance(b, 0.4, 1.08, 1.04), 48))
    np.save('base64.npy', e); np.save('parts64.npy', p2.astype(str))
    Image.fromarray(e).save('base64_noring.png')
    bg = Image.new('RGBA', (64, 64), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(e)))
    bg.resize((512, 512), Image.NEAREST).save('base64_x8.png')
    print('ok', (e[..., 3] > 0).sum())
