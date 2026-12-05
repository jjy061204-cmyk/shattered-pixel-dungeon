# 진조의 왕관: 얇고 섬세한 은빛 왕관이 천천히 도는 16장 (effects/vampire_crown.png, 36x26 칸)
import math
import numpy as np
from PIL import Image

W, H, SS = 24, 14, 4
#뱀파이어 그림의 머리카락 색(보랏빛 은색)과 외곽선, 눈·장미의 붉은색을 그대로 씀
SIL = [(61, 41, 55), (100, 80, 99), (137, 114, 138), (173, 147, 170), (213, 195, 209), (247, 239, 243)]
GEM = [(43, 11, 24), (81, 16, 34), (130, 20, 44), (196, 40, 64), (240, 150, 165)]
OUTLINE = (16, 10, 18)
ALPHA = math.radians(13)
L = np.array([-0.55, 0.62, 0.56]); L = L / np.linalg.norm(L)
R, HB = 9.0, 2.0
SPIKES = 8

def project(p):
    x, y, z = p
    yp = y * math.cos(ALPHA) - z * math.sin(ALPHA)
    zp = y * math.sin(ALPHA) + z * math.cos(ALPHA)
    return x, yp, zp

def rot_n(n):
    x, y, z = n
    return np.array([x, y * math.cos(ALPHA) - z * math.sin(ALPHA), y * math.sin(ALPHA) + z * math.cos(ALPHA)])

def frame(phi):
    cw, ch = W * SS, H * SS
    zbuf = np.full((ch, cw), -1e9); col = np.zeros((ch, cw), np.int16) - 1; mat = np.zeros((ch, cw), np.int8)
    cx, cy = cw / 2, ch - 3.4 * SS   # 받침 중심
    def splat(p, n, kind, extra=0.0):
        x, yp, zp = project(p)
        sx = int(cx + x * SS); sy = int(cy - yp * SS)
        if not (0 <= sx < cw and 0 <= sy < ch): return
        if zp <= zbuf[sy, sx]: return
        nn = rot_n(n); nn = nn / (np.linalg.norm(nn) + 1e-9)
        d = max(0.0, float(nn @ L)); r = 2 * (nn @ L) * nn - L; spec = max(0.0, r[2]) ** 18
        v = 0.32 + 0.66 * d + extra
        if kind == 0:
            idx = min(5, int(v * 5.2)); 
            if spec > 0.55: idx = 5
        else:
            idx = min(4, int(v * 4.2))
            if spec > 0.4: idx = 4
        zbuf[sy, sx] = zp; col[sy, sx] = idx; mat[sy, sx] = kind
    def top(t):
        # t: 원래 각도 (회전 전). 가시 높이
        k = t / (2 * math.pi / SPIKES); i = round(k); dt = abs(k - i)
        w = 0.38
        if dt > w: return HB
        hgt = 5.2 if i % 2 == 0 else 3.0
        return HB + hgt * (1 - dt / w) ** 1.25
    nt = 1400
    for j in range(nt):
        t = 2 * math.pi * j / nt; a = t + phi
        n_out = np.array([math.cos(a), 0, math.sin(a)])
        tp = top(t)
        for v in np.arange(0, tp, 0.12):
            p = (R * math.cos(a), v, R * math.sin(a))
            facing = rot_n(n_out)[2] >= 0
            # 테두리 띠는 위·아래 가장자리를 밝게, 가시는 가운데 등줄기를 밝게
            extra = 0.12 if (v < 0.5 or abs(v - HB) < 0.35) else 0.0
            if v > HB:
                k = t / (2 * math.pi / SPIKES); dt = abs(k - round(k))
                if dt < 0.06: extra += 0.12
            splat(p, n_out if facing else -n_out, 0, extra if facing else extra + 0.05)
    # 가시 끝 진주와 띠의 보석
    for i in range(SPIKES):
        t = 2 * math.pi * i / SPIKES; a = t + phi
        tall = i % 2 == 0
        tipy = HB + (5.2 if tall else 3.0)
        for (cxp, cyp, czp, rr, kind) in ([(R * math.cos(a), tipy + 0.2, R * math.sin(a), 0.45, 0)] +
                                         ([((R + 0.4) * math.cos(a), HB / 2, (R + 0.4) * math.sin(a), 0.85, 1)] if tall else [])):
            for u in np.linspace(0, math.pi, 22):
                for w in np.linspace(0, 2 * math.pi, 44):
                    n = np.array([math.sin(u) * math.cos(w), math.cos(u), math.sin(u) * math.sin(w)])
                    splat((cxp + rr * n[0], cyp + rr * n[1], czp + rr * n[2]), n, kind, 0.1)
    # 줄이기: 칸마다 가장 많이 덮인 쪽을 고름
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = out.load()
    for y in range(H):
        for x in range(W):
            blk = col[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]; mk = mat[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]
            cov = (blk >= 0).sum()
            if cov >= SS * SS * 0.2:
                vals = blk[blk >= 0]; kinds = mk[blk >= 0]
                kind = 1 if (kinds == 1).sum() * 2 >= len(kinds) else 0
                vv = vals[kinds == kind]
                idx = int(round(np.median(vv)))
                if vv.max() == (5 if kind == 0 else 4) and (vv == vv.max()).sum() >= 3: idx = vv.max()
                px[x, y] = (SIL if kind == 0 else GEM)[idx] + (255,)
    a = np.array(out); m = a[..., 3] > 0
    o = a.copy()
    for y in range(H):
        for x in range(W):
            if not m[y, x] and any(0 <= y + dy < H and 0 <= x + dx < W and m[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[y, x] = OUTLINE + (255,)
    return Image.fromarray(o)

def clean(im):
    """도트 정리: 색을 4단으로 줄이고, 외톨이 점을 이웃 색으로 메움 (영웅 도트처럼 덩어리지게)"""
    a = np.array(im); h, w = a.shape[:2]
    ramp = [SIL[0], SIL[2], SIL[3], SIL[5]]
    def near(c, pal): return min(pal, key=lambda p: sum((int(c[i]) - p[i]) ** 2 for i in range(3)))
    for y in range(h):
        for x in range(w):
            if a[y, x, 3] and tuple(a[y, x, :3]) != OUTLINE and tuple(a[y, x, :3]) not in GEM:
                a[y, x, :3] = near(a[y, x], ramp)
    b = a.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not a[y, x, 3] or tuple(a[y, x, :3]) == OUTLINE or tuple(a[y, x, :3]) in GEM: continue
            nb = [tuple(a[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if a[y + dy, x + dx, 3]]
            me = tuple(a[y, x, :3])
            if nb and nb.count(me) == 0:
                b[y, x, :3] = max(set(nb), key=nb.count)
    return Image.fromarray(b)

def strip_and_fill(im):
    """렌더러가 붙인 외곽선을 걷어 내고, 왕관 안쪽에 갇힌 빈 칸(앞·뒤 띠 사이)은 안쪽 벽 색으로 채움"""
    from scipy.ndimage import binary_fill_holes
    a = np.array(im)
    k = (a[..., 3] > 0) & np.all(a[..., :3] == OUTLINE, axis=2)
    a[k] = 0
    m = a[..., 3] > 0
    holes = binary_fill_holes(m) & ~m
    a[holes, :3] = SIL[1]; a[holes, 3] = 255
    return Image.fromarray(a)

def outline8(im, pad=2):
    """칸 둘레에 빈 여백을 두고(부드럽게 그릴 때 옆 칸이 번지지 않게), 뱀파이어처럼 8방향 외곽선을 빈틈없이 두름"""
    a = np.array(im); h, w = a.shape[:2]
    b = np.zeros((h + pad * 2, w + pad * 2, 4), np.uint8); b[pad:pad + h, pad:pad + w] = a
    m = b[..., 3] > 0; o = b.copy()
    for y in range(b.shape[0]):
        for x in range(b.shape[1]):
            if m[y, x]: continue
            if any(0 <= y + dy < b.shape[0] and 0 <= x + dx < b.shape[1] and m[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[y, x, :3] = OUTLINE; o[y, x, 3] = 255
    return Image.fromarray(o)

if __name__ == '__main__':
    N = 4
    frames = [outline8(clean(strip_and_fill(frame(-(math.pi / 2) * k / N)))) for k in range(N)]
    CW, CH = frames[0].size
    print('cell', CW, CH)
    sheet = Image.new('RGBA', (CW * N, CH), (0, 0, 0, 0))
    for k, f in enumerate(frames): sheet.paste(f, (k * CW, 0))
    sheet.save('vampire_crown_px.png')
    hero = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64))
    pv = Image.new('RGBA', (64 * N, 76), (52, 48, 60, 255))
    for k, f in enumerate(frames):
        pv.alpha_composite(hero, (k * 64, 12))
        pv.alpha_composite(f, (k * 64 + 31 - CW // 2, 12 + 10 - CH + 2))
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save('crown_px_pv.png')
