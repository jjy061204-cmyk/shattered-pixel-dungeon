# 진조의 왕관: 얇고 섬세한 은빛 왕관이 천천히 도는 16장 (effects/vampire_crown.png, 36x26 칸)
import math
import numpy as np
from PIL import Image

W, H, SS = 36, 26, 4
#뱀파이어 그림의 머리카락 색(보랏빛 은색)과 외곽선, 눈·장미의 붉은색을 그대로 씀
SIL = [(61, 41, 55), (100, 80, 99), (137, 114, 138), (173, 147, 170), (213, 195, 209), (247, 239, 243)]
GEM = [(43, 11, 24), (81, 16, 34), (130, 20, 44), (196, 40, 64), (240, 150, 165)]
OUTLINE = (16, 10, 18)
ALPHA = math.radians(24)
L = np.array([-0.55, 0.62, 0.56]); L = L / np.linalg.norm(L)
R, HB = 13.0, 2.6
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
    cx, cy = cw / 2, ch - 7.5 * SS   # 받침 중심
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
        hgt = 7.5 if i % 2 == 0 else 4.2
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
        tipy = HB + (7.5 if tall else 4.2)
        for (cxp, cyp, czp, rr, kind) in ([(R * math.cos(a), tipy + 0.6, R * math.sin(a), 1.05, 0)] +
                                         ([((R + 0.5) * math.cos(a), HB / 2, (R + 0.5) * math.sin(a), 1.25, 1)] if tall else [])):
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
            if cov >= SS * SS * 0.34:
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

if __name__ == '__main__':
    N = 16
    frames = [frame(-(math.pi / 2) * k / N) for k in range(N)]
    sheet = Image.new('RGBA', (W * N, H), (0, 0, 0, 0))
    for k, f in enumerate(frames): sheet.paste(f, (k * W, 0))
    sheet.save('vampire_crown.png')
    pv = Image.new('RGBA', (W * 8, H * 2), (52, 48, 60, 255))
    for k in range(N): pv.alpha_composite(frames[k], ((k % 8) * W, (k // 8) * H))
    pv.resize((pv.width * 6, pv.height * 6), Image.NEAREST).save('crown_pv.png')
    gif = []
    for f in frames * 2:
        b = Image.new('RGBA', (W, H), (52, 48, 60, 255)); b.alpha_composite(f)
        gif.append(b.resize((W * 8, H * 8), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    gif[0].save('crown.gif', save_all=True, append_images=gif[1:], duration=180, loop=0)
