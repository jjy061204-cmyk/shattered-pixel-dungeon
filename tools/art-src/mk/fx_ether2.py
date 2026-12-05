# 마법 기사 공격 이펙트 v2: 반투명 에테르 초승달 참격 (6장, 48x48, hero_fx.png 3줄)
# - 칼끝이 위에서 아래로 휘두르며 지나가고, 꼬리부터 흩어져 사라짐
# - 빛깔은 분홍→보라→파랑→하늘빛으로 부드럽게 이어지고, 무지갯빛 물결이 흐름
# - 바깥 가장자리는 하얗게 빛나고 안쪽은 옅게 비침 + 은은한 번짐(광채)
# - 뒤로 남는 잔상 줄기, 대상에 닿는 순간의 작은 섬광, 사방으로 튀는 별빛 가루
import math
import numpy as np
from PIL import Image, ImageFilter

S = 48
STOPS = [(0.0, (255, 112, 214)), (0.35, (176, 108, 255)), (0.68, (88, 128, 255)), (1.0, (70, 214, 255))]
A0, A1 = -78.0, 78.0          # 휘두르는 각도 범위 (위 → 아래)
CX, CY, R = 16.0, 24.0, 19.0  # 바깥 원
OX, OY, RI = 9.5, 24.0, 16.5  # 안쪽 원 (빼서 초승달)


def grad(t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(c0[i] + (c1[i] - c0[i]) * k for i in range(3))
    return STOPS[-1][1]


def smooth(e0, e1, x):
    k = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return k * k * (3 - 2 * k)


def arc_layer(head, tail, alpha, grow=0.0, phase=0.0, shift=(0.0, 0.0), thin=1.0):
    """head/tail: 0~1 (휘두른 정도). 꼬리 쪽으로 갈수록 옅어짐"""
    rgb = np.zeros((S, S, 3), np.float32)
    a = np.zeros((S, S), np.float32)
    ah = A0 + (A1 - A0) * head
    at = A0 + (A1 - A0) * tail
    cx, cy = CX + shift[0], CY + shift[1]
    ox, oy = OX + shift[0] - grow * 0.6, OY + shift[1]
    rr = R + grow
    ri = RI + grow * 1.15 + (1 - thin) * 3.0
    for y in range(S):
        for x in range(S):
            d1 = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            d2 = math.hypot(x + 0.5 - ox, y + 0.5 - oy)
            if d1 > rr + 0.8 or d2 < ri - 0.8:
                continue
            ang = math.degrees(math.atan2(y + 0.5 - cy, x + 0.5 - cx))
            if ang > ah + 2 or ang < at - 2:
                continue
            # 가장자리 부드럽게 (반 칸 안티에일리어싱)
            cov = min(1.0, rr + 0.5 - d1) * min(1.0, d2 - ri + 0.5)
            cov *= min(1.0, (ah + 2 - ang) / 4.0) * min(1.0, (ang - at + 2) / 4.0)
            if cov <= 0:
                continue
            # 이 방향에서 초승달의 두께 (안쪽 원과 만나는 거리)
            dx_, dy_ = (x + 0.5 - cx) / max(d1, 1e-3), (y + 0.5 - cy) / max(d1, 1e-3)
            vx, vy = cx - ox, cy - oy
            vd = vx * dx_ + vy * dy_
            disc_ = vd * vd - (vx * vx + vy * vy) + ri * ri
            tin = (-vd + math.sqrt(disc_)) if disc_ > 0 else 0.0
            T = max(0.5, rr - tin)
            depth = rr - d1
            span0 = max(1e-3, ah - at)
            life0 = (ang - at) / span0
            # 칼끝·꼬리는 뾰족하게
            tp = 1.0
            if head < 1.0: tp *= smooth(0.0, 0.45, 1.0 - life0)
            tp *= smooth(0.0, 0.18, life0) * 0.8 + 0.2
            lim = T * tp
            if depth > lim + 0.5:
                continue
            cov = min(cov, lim + 0.5 - depth) if depth > lim - 0.5 else cov
            u = max(0.0, min(1.0, 1.0 - depth / max(1.0, lim)))  # 1 = 바깥 가장자리
            t = (ang - A0) / (A1 - A0)
            c = grad(t)
            # 무지갯빛 물결
            sh = 0.5 + 0.5 * math.sin(t * 15.0 - phase * 2.2 + u * 2.0)
            w = 0.03 + 0.16 * sh * (0.3 + 0.7 * u) + 0.62 * smooth(0.72, 1.0, u)
            col = [c[i] * (1 - w) + 255 * w for i in range(3)]
            # 칼끝(머리)은 밝게, 꼬리로 갈수록 옅어짐
            span = max(1e-3, ah - at)
            life = (ang - at) / span
            fall = 0.25 + 0.75 * smooth(0.0, 0.55, life)
            near_head = smooth(0.80, 1.0, life) if head < 1.0 else 0.0
            col = [col[i] * (1 - 0.35 * near_head) + 255 * 0.35 * near_head for i in range(3)]
            aa = alpha * (0.42 + 0.58 * u) * fall * cov
            rgb[y, x] = col
            a[y, x] = aa
    return rgb, a


def over(dst_rgb, dst_a, rgb, a):
    a3 = a[..., None] / 255.0
    da = dst_a[..., None] / 255.0
    out_a = a3 + da * (1 - a3)
    out_rgb = np.where(out_a > 0, (rgb * a3 + dst_rgb * da * (1 - a3)) / np.maximum(out_a, 1e-6), 0)
    return out_rgb, (out_a[..., 0] * 255.0)


def glow(a, color, strength, radius):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(radius))
    g = np.asarray(im, np.float32) * strength
    rgb = np.zeros((S, S, 3), np.float32) + np.array(color, np.float32)
    return rgb, np.clip(g, 0, 255)


def star(rgb, a, x, y, size, color, alpha):
    """4갈래 별빛 (가운데 하양)"""
    pts = [(0, 0, 1.0)]
    for i in range(1, size + 1):
        f = 1.0 - i / (size + 1.0)
        pts += [(i, 0, f), (-i, 0, f), (0, i, f), (0, -i, f)]
    if size >= 2:
        pts += [(1, 1, 0.35), (-1, 1, 0.35), (1, -1, 0.35), (-1, -1, 0.35)]
    for dx, dy, f in pts:
        px, py = int(round(x + dx)), int(round(y + dy))
        if 0 <= px < S and 0 <= py < S:
            c = (255, 255, 255) if (dx, dy) == (0, 0) else color
            na = alpha * f
            if na > a[py, px]:
                rgb[py, px] = c
                a[py, px] = na


def burst(rgb, a, x, y, r, alpha):
    """대상에 닿는 순간의 작은 섬광: 8갈래 빛살"""
    for k in range(8):
        ang = math.radians(k * 45 + 22.5)
        ln = r if k % 2 == 0 else r * 0.6
        for i in range(1, int(ln) + 1):
            px = int(round(x + math.cos(ang) * i)); py = int(round(y + math.sin(ang) * i))
            if 0 <= px < S and 0 <= py < S:
                f = 1 - i / (ln + 1)
                na = alpha * f
                if na > a[py, px]:
                    rgb[py, px] = (240, 230, 255) if i < 2 else (205, 175, 255)
                    a[py, px] = na
    star(rgb, a, x, y, 1, (255, 235, 250), alpha)


# 별빛 가루: (출발 x, y, 방향 각, 속도, 색, 크기, 나타나는 장)
SPARKS = [
    (34, 10, -40, 2.2, (255, 170, 236), 2, 1),
    (37, 20, -10, 2.6, (190, 160, 255), 1, 2),
    (36, 31, 15, 2.4, (130, 180, 255), 2, 2),
    (31, 41, 50, 2.0, (120, 230, 255), 1, 2),
    (38, 25, 0, 3.0, (255, 255, 255), 1, 2),
    (28, 8, -70, 1.6, (255, 190, 240), 1, 3),
    (33, 38, 35, 2.8, (170, 200, 255), 1, 3),
]


def frame(i):
    rgb = np.zeros((S, S, 3), np.float32)
    a = np.zeros((S, S), np.float32)
    # 휘두름: 머리 0.42 → 0.82 → 1.0, 그 뒤 꼬리부터 사라짐
    head = [0.42, 0.82, 1.0, 1.0, 1.0, 1.0][i]
    tail = [0.0, 0.0, 0.08, 0.40, 0.68, 0.88][i]
    alpha = [205, 230, 240, 215, 160, 100][i]
    grow = [0.0, 0.0, 0.3, 1.0, 1.8, 2.6][i]
    thin = [1.0, 1.0, 1.0, 0.85, 0.65, 0.45][i]
    # 잔상: 조금 안쪽(영웅 쪽)에 옅고 가는 호
    if i <= 3:
        r2, a2 = arc_layer(min(1.0, head * 0.93), tail, alpha * 0.32, grow, i, shift=(-3.0, 0.0), thin=0.55)
    else:
        r2, a2 = rgb.copy(), a.copy()
    r1, a1 = arc_layer(head, tail, alpha, grow, i, thin=thin)
    # 광채
    gr, ga = glow(a1, (176, 140, 255), 0.55, 2.2)
    rgb, a = over(rgb, a, gr, ga)
    rgb, a = over(rgb, a, r2, a2)
    rgb, a = over(rgb, a, r1, a1)
    # 섬광 (대상에 닿는 순간)
    if i == 2:
        burst(rgb, a, 34, 24, 7, 250)
    elif i == 3:
        burst(rgb, a, 35, 24, 5, 170)
    # 별빛 가루
    for (sx, sy, ang, spd, col, sz, born) in SPARKS:
        if i < born:
            continue
        k = i - born
        x = sx + math.cos(math.radians(ang)) * spd * k
        y = sy + math.sin(math.radians(ang)) * spd * k
        fade = max(0.0, 1.0 - k * 0.28)
        size = max(0, sz + 1 - (1 if k >= 1 else 0) - (1 if k >= 3 else 0))
        star(rgb, a, x, y, size, col, 245 * fade)
    out = np.zeros((S, S, 4), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    out[out[..., 3] < 6] = 0
    return Image.fromarray(out, 'RGBA')


frames = [frame(i) for i in range(6)]
P = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/hero_fx.png'
fx = Image.open(P).convert('RGBA')
out = fx.copy()
out.paste(Image.new('RGBA', (288, 48), (0, 0, 0, 0)), (0, 144))
for i, f in enumerate(frames):
    out.paste(f, (i * 48, 144))
out.save(P)

# 미리보기: 크게 확대 + 게임 크기(0.56배)로 바닥 타일 위에
big = out.crop((0, 144, 288, 192)).resize((288 * 3, 48 * 3), Image.NEAREST)
bg = Image.new('RGBA', big.size, (52, 50, 48, 255)); bg.alpha_composite(big); bg.save('fx_ether2_pv.png')
