# 뱀파이어 갑옷 능력 이펙트 (명암을 살린 도트): effects/vampire_fx_big.png (96x96 칸, 10장 x 8줄)
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, binary_dilation

S, N = 96, 10
OUT = (30, 6, 16)
BLOOD = [(62, 4, 18), (112, 10, 30), (168, 20, 42), (214, 40, 58), (246, 100, 108), (255, 214, 214)]
WING = [(24, 8, 20), (46, 14, 32), (76, 20, 44), (118, 28, 58), (176, 44, 72), (226, 96, 110)]
SILVER = [(78, 82, 104), (130, 136, 160), (190, 196, 214), (236, 240, 250), (255, 255, 255)]
LIGHT = np.array([-0.5, -0.62, 0.6]); LIGHT /= np.linalg.norm(LIGHT)

def blank(): return np.zeros((S, S, 4), np.float32)
def mask_of(draw_fn):
    im = Image.new('L', (S, S), 0); draw_fn(ImageDraw.Draw(im)); return np.asarray(im) > 0

def shade(canvas, mask, pal, flat=0.0, dome=1.0, spec=True, outline=True, alpha=1.0, bias=0.0):
    """mask 영역을 둥글게 부풀린 것처럼 명암을 넣어 canvas 위에 그림"""
    if not mask.any(): return
    d = distance_transform_edt(mask)
    h = np.sqrt(np.clip(d / max(1.0, d.max()), 0, 1)) * dome * max(2.0, d.max())
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h) * (1.0 + flat * 3)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    v = np.clip(n @ LIGHT, 0, 1) * 0.85 + 0.15 + bias
    idx = np.clip((v * (len(pal) - 1.2)).astype(int), 0, len(pal) - 2)
    if spec:
        r = 2 * (n @ LIGHT)[..., None] * n - LIGHT
        sp = np.clip(r[..., 2], 0, 1) ** 14
        idx = np.where(sp > 0.7, len(pal) - 1, idx)
    col = np.array(pal, np.float32)[idx]
    if outline:
        ring = binary_dilation(mask) & ~mask
        canvas[ring] = list(OUT) + [255 * alpha]
    canvas[mask, :3] = col[mask]; canvas[mask, 3] = 255 * alpha

def line_mask(pts, w): return mask_of(lambda d: d.line(pts, fill=255, width=w, joint='curve'))
def ellipse_mask(cx, cy, rx, ry): return mask_of(lambda d: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255))
def poly_mask(pts): return mask_of(lambda d: d.polygon(pts, fill=255))

def droplet(c, x, y, r, ang=None, tail=0, alpha=1.0, pal=BLOOD):
    m = ellipse_mask(x, y, r, r)
    if ang is not None and tail > 0:
        tx, ty = x + math.cos(ang) * (r + tail), y + math.sin(ang) * (r + tail)
        px, py = -math.sin(ang) * r * 0.8, math.cos(ang) * r * 0.8
        m |= poly_mask([(x + px, y + py), (x - px, y - py), (tx, ty)])
    shade(c, m, pal, alpha=alpha)

def heart_pts(cx, cy, s):
    return [(cx + s * 16 * math.sin(t) ** 3 / 16, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
            for t in np.linspace(0, math.tau, 60)]

def star(c, x, y, r, alpha=1.0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    m = mask_of(lambda d: (d.line([(x - r, y), (x + r, y)], fill=255, width=1), d.line([(x, y - r), (x, y + r)], fill=255, width=1)))
    core = ellipse_mask(x, y, max(1, r * 0.25), max(1, r * 0.25))
    c[m, :3] = SILVER[2]; c[m, 3] = 230 * alpha
    c[core, :3] = SILVER[4]; c[core, 3] = 255 * alpha

def img(c, fade=1.0):
    a = c.copy(); a[..., 3] *= fade
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def lerp(a, b, t): return a + (b - a) * t
def ease(t): return 1 - (1 - t) ** 2

# 0 심장 꿰뚫기 - 모으기: 핏방울이 나선으로 모여 손끝의 피 구슬로 뭉침
def r_charge(i):
    c = blank(); t = min(1.0, i / 6)
    for k in range(8):
        a = math.tau * k / 8 + t * 2.4
        r = lerp(34, 3, ease(t))
        if r > 5 and i <= 6:
            x, y = 48 + math.cos(a) * r, 46 + math.sin(a) * r * 0.8
            droplet(c, x, y, 2.4 - 1.0 * t, a + 0.5, 3.5)
    core = [0, 2, 3, 4, 5, 6.5, 8, 7, 5, 3][i]
    if core:
        shade(c, ellipse_mask(48, 46, core, core), BLOOD)
    if i in (6, 7):
        for k in range(6):
            a = math.tau * k / 6 + 0.3; star(c, 48 + math.cos(a) * (core + 6), 46 + math.sin(a) * (core + 6), 2)
    return img(c, [1, 1, 1, 1, 1, 1, 1, 1, 0.7, 0.4][i])

# 1 심장 꿰뚫기 - 날아가는 핏빛 수정 말뚝 (오른쪽을 향함, 0~3 반복)
def r_stake(i):
    c = blank()
    if i >= 4: return img(c)
    rnd = random.Random(40 + i)
    for k in range(5):
        droplet(c, rnd.uniform(2, 14), 48 + rnd.uniform(-6, 6), rnd.choice([1.0, 1.4, 1.8]), math.pi, 2.5, alpha=0.85)
    shaft = poly_mask([(14, 43), (74, 44.5), (74, 51.5), (14, 53)])
    tip = poly_mask([(72, 42), (93, 48), (72, 54)])
    fin = poly_mask([(10, 39), (24, 46), (24, 50), (10, 57), (16, 48)])
    allm = shaft | tip | fin
    ring = binary_dilation(allm) & ~allm
    c[ring] = list(OUT) + [255]
    yy, xx = np.mgrid[0:S, 0:S]
    # 면마다 밝기를 달리해 깎은 수정처럼 (위 밝음, 가운데, 아래 어두움)
    for m, top in ((shaft, 44), (fin, 40)):
        rel = (yy - top) / 9.0
        band = np.where(rel < 0.25, 4, np.where(rel < 0.55, 3, np.where(rel < 0.8, 2, 1)))
        col = np.array(BLOOD, np.float32)[band]
        c[m, :3] = col[m]; c[m, 3] = 255
    tu = tip & (yy < 48); tl = tip & (yy >= 48)
    c[tu, :3] = BLOOD[4]; c[tu, 3] = 255; c[tl, :3] = BLOOD[2]; c[tl, 3] = 255
    # 면이 만나는 줄과 흐르는 반짝임
    for x in range(16, 74, 9):
        c[44:53, x, :3] = BLOOD[1]
    gx = 20 + (i * 15) % 52
    hl = (yy >= 45) & (yy <= 46) & (xx >= gx) & (xx <= gx + 6) & shaft
    c[hl, :3] = BLOOD[5]
    c[47:49, 86:90, :3] = BLOOD[5]
    return img(c)

# 2 심장 꿰뚫기 - 명중: 말뚝에 꿰뚫린 심장이 갈라져 터짐
def r_impact(i):
    c = blank()
    if i == 0:
        for k in range(8):
            a = math.tau * k / 8; L = 14 if k % 2 else 8
            m = line_mask([(48, 48), (48 + math.cos(a) * L, 48 + math.sin(a) * L)], 2)
            c[m, :3] = BLOOD[4]; c[m, 3] = 255
        shade(c, ellipse_mask(48, 48, 5, 5), BLOOD)
    elif i <= 3:
        s = [0, 15, 18, 19][i]
        shade(c, poly_mask(heart_pts(48, 47, s)), BLOOD)
        # 금
        crack = [(49, 32), (46, 39), (51, 45), (45, 52), (49, 59)][:[0, 2, 4, 5][i]]
        if len(crack) >= 2:
            m = line_mask(crack, 1); c[m, :3] = OUT; c[m, 3] = 255
        # 박힌 말뚝
        st = poly_mask([(14, 26), (17, 23), (56, 50), (52, 53)])
        ring = binary_dilation(st) & ~st; c[ring] = list(OUT) + [255]
        yy, xx = np.mgrid[0:S, 0:S]
        up = st & ((yy - 24) - (xx - 15) * 0.66 < 1.5)
        c[st, :3] = BLOOD[2]; c[st, 3] = 255; c[up, :3] = BLOOD[4]
    else:
        t = (i - 4) / 5
        rnd = random.Random(12)
        for k in range(9):   # 심장 조각
            a = rnd.uniform(0, math.tau); d = lerp(6, 34, ease(t)) * rnd.uniform(0.6, 1)
            x, y = 48 + math.cos(a) * d, 47 + math.sin(a) * d + 18 * t * t
            sz = rnd.uniform(3, 5) * (1 - 0.4 * t)
            pts = [(x + math.cos(a + q) * sz * (1 if q < 3 else 0.6), y + math.sin(a + q) * sz) for q in (0, 2.1, 4.2)]
            shade(c, poly_mask(pts), BLOOD, alpha=1 - 0.6 * t)
        for k in range(16):  # 핏방울
            a = rnd.uniform(0, math.tau); d = lerp(4, 42, ease(t)) * rnd.uniform(0.4, 1)
            droplet(c, 48 + math.cos(a) * d, 47 + math.sin(a) * d + 22 * t * t, rnd.choice([1.2, 1.8, 2.4]) * (1 - 0.3 * t),
                    a + math.pi, 2.0, alpha=1 - 0.7 * t)
        if i >= 6:
            shade(c, ellipse_mask(48, 82, 10 + (i - 6) * 3, 3 + (i - 6)), BLOOD, alpha=0.8 - 0.15 * (i - 6))
    return img(c)

# 3 진조의 왕관 - 씌울 때: 머리 둘레에서 은빛 별이 반짝이고 붉은 안개가 감돎
def r_sparkle(i):
    c = blank(); rnd = random.Random(3)
    for k in range(7):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(10, 26)
        x, y = 48 + math.cos(a + i * 0.25) * r, 30 + math.sin(a + i * 0.25) * r * 0.55 - i * 0.8
        al = max(0.0, 1 - abs(((i + k * 1.7) % 6) - 3) / 3)
        shade(c, ellipse_mask(x, y + 12, 4, 3), BLOOD, alpha=0.35 * al, outline=False, spec=False)
    for k in range(9):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(8, 22)
        x, y = 48 + math.cos(a) * r, 30 + math.sin(a) * r * 0.5
        ph = (i + k * 3) % 5
        if ph < 3: star(c, x, y - i * 0.6, [2, 4, 2][ph], alpha=1 - i / 12)
    return img(c)

# 4 불멸의 피 - 끓어오름: 발밑에서 핏방울이 솟아오름
def r_rise(i):
    c = blank(); rnd = random.Random(21)
    for k in range(12):
        x = rnd.uniform(24, 72); y0 = rnd.uniform(70, 88); sp = rnd.uniform(4, 7)
        y = y0 - i * sp
        if y > 8: droplet(c, x, y, rnd.choice([1.4, 2.0, 2.6]), math.pi / 2, 3.0, alpha=1 - i / 11)
    rr = 10 + i * 2.5
    m = ellipse_mask(48, 84, rr, rr * 0.3) & ~ellipse_mask(48, 84, rr - 2, rr * 0.3 - 1.2)
    c[m, :3] = BLOOD[3]; c[m, 3] = 200 * (1 - i / 10)
    return img(c)

# 5 불멸의 피 - 고동치는 심장 (대동맥과 핏줄까지)
def r_heart(i):
    c = blank()
    s = [11, 17, 14, 18, 15, 15, 14.5, 14, 13.5, 13][i]
    k = s / 16
    m = poly_mask(heart_pts(48, 50, s))
    # 대동맥과 혈관 줄기
    tubes = line_mask([(46, 50 - 13 * k), (45, 50 - 21 * k), (52, 50 - 25 * k), (58, 50 - 19 * k)], max(3, int(5 * k))) \
            | line_mask([(40, 50 - 12 * k), (36, 50 - 20 * k)], max(2, int(4 * k))) \
            | line_mask([(54, 50 - 13 * k), (57, 50 - 21 * k)], max(2, int(3.5 * k)))
    al = [0.85, 0.95, 0.95, 0.95, 0.9, 0.85, 0.7, 0.5, 0.35, 0.2][i]
    shade(c, tubes, BLOOD, alpha=al)
    shade(c, m, BLOOD, alpha=al)
    # 표면의 어두운 핏줄
    for pts in ([(44, 50 - 8 * k), (47, 50), (45, 50 + 6 * k), (48, 50 + 11 * k)], [(52, 50 - 6 * k), (55, 50 + 1 * k), (53, 50 + 7 * k)]):
        vm = line_mask(pts, 1) & m; c[vm, :3] = BLOOD[1]
    # 바깥으로 뻗는 핏줄
    rnd = random.Random(5); grow = min(1, i / 5)
    for q in range(6):
        a = math.tau * q / 6 + 0.4; p = [(48 + math.cos(a) * s * 1.05, 50 + math.sin(a) * s * 0.95)]
        ang = a
        for seg in range(4):
            if seg / 4 > grow: break
            ang += rnd.uniform(-0.5, 0.5); x, y = p[-1]; p.append((x + math.cos(ang) * 5, y + math.sin(ang) * 5))
        if len(p) > 1:
            vm = line_mask(p, 1); c[vm, :3] = BLOOD[2]; c[vm, 3] = 220 * al
    return img(c)

# 6 불멸의 피 - 부활: 핏빛 박쥐 날개가 크게 펼쳐지고 핏방울이 솟음
def wing_mask(cx, cy, s, spread, side):
    sh = (cx + side * 6, cy - 4)
    tip = (cx + side * 44 * s, cy - lerp(2, 26, spread) * s)
    el = (cx + side * 22 * s, cy - lerp(6, 18, spread) * s)
    f1 = (cx + side * 38 * s, cy + lerp(14, 6, spread) * s)
    f2 = (cx + side * 26 * s, cy + lerp(18, 12, spread) * s)
    f3 = (cx + side * 14 * s, cy + 18 * s)
    mem = [sh, el, tip, (tip[0] - side * 4 * s, tip[1] + 10 * s), f1, (f1[0] - side * 5 * s, f1[1] - 2 * s), f2,
           (f2[0] - side * 5 * s, f2[1] - 2 * s), f3, (cx + side * 6, cy + 10)]
    bones = [(sh, el), (el, tip), (el, f1), (el, f2), (el, f3)]
    return poly_mask(mem), bones
def r_revive(i):
    c = blank()
    spread = [0, 0.2, 0.5, 0.85, 1, 1, 0.9, 1, 1, 1][i]
    s = [0, 0.45, 0.7, 0.9, 1, 1, 1, 1, 1, 1][i]
    al = [0, 1, 1, 1, 1, 1, 0.9, 0.7, 0.45, 0.25][i]
    if s > 0:
        for side in (-1, 1):
            m, bones = wing_mask(48, 46, s, spread, side)
            shade(c, m, WING, flat=1.0, alpha=al, spec=False)
            # 날개 막 가장자리에 붉은 빛
            rim = m & ~binary_dilation(~m, iterations=2)
            edge = m & ~rim
            c[edge, :3] = WING[4]
            for a, b in bones:
                bm = line_mask([a, b], 2); c[bm, :3] = WING[3]; c[bm, 3] = 255 * al
    rnd = random.Random(2)
    for k in range(10):
        x = rnd.uniform(20, 76); y = rnd.uniform(60, 90) - i * rnd.uniform(4, 7)
        if y > 6 and i > 0: droplet(c, x, y, rnd.choice([1.2, 1.8]), math.pi / 2, 2.5, alpha=al)
    rr = 8 + i * 3.6
    m = ellipse_mask(48, 84, rr, rr * 0.3) & ~ellipse_mask(48, 84, rr - 2, rr * 0.3 - 1.2)
    c[m, :3] = BLOOD[3]; c[m, 3] = 230 * (1 - i / 10)
    return img(c)

# 7 불멸의 피 - 지속 중 발밑의 핏빛 물결 (0~5 반복)
def r_aura(i):
    c = blank()
    if i >= 6: return img(c)
    shade(c, ellipse_mask(48, 82, 15, 4.5), BLOOD, alpha=0.45, outline=False, bias=-0.15)
    for k in range(2):
        ph = ((i / 6) + k * 0.5) % 1
        rr = 10 + ph * 14
        m = ellipse_mask(48, 82, rr, rr * 0.3) & ~ellipse_mask(48, 82, rr - 1.6, rr * 0.3 - 1)
        c[m, :3] = BLOOD[4] if k == 0 else BLOOD[3]; c[m, 3] = 210 * (1 - ph)
    return img(c)

ROWS = [r_charge, r_stake, r_impact, r_sparkle, r_rise, r_heart, r_revive, r_aura]

def floor(w, h):
    bg = Image.new('RGBA', (w, h), (44, 40, 50, 255)); d = ImageDraw.Draw(bg)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if (x // 16 + y // 16) % 2: d.rectangle([x, y, x + 15, y + 15], fill=(52, 48, 58, 255))
    return bg

if __name__ == '__main__':
    sheet = Image.new('RGBA', (S * N, S * len(ROWS)), (0, 0, 0, 0))
    for r, f in enumerate(ROWS):
        for i in range(N): sheet.alpha_composite(f(i), (i * S, r * S))
    sheet.save('vampire_fx_big.png')
    pv = floor(*sheet.size); pv.alpha_composite(sheet)
    pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save('pv_big.png')
