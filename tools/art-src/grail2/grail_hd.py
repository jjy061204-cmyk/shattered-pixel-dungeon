# 핏빛 성배 고해상도 아이템 그림 (32x32, items_hd.png 3번 칸): 회전체로 그려 명암을 넣고 팔레트로 정리
import math
import numpy as np
from PIL import Image

W = H = 32; SS = 4
ALPHA = math.radians(17)
L = np.array([-0.75, 0.35, 0.56]); L /= np.linalg.norm(L)
PAL = {
    0: [(52, 54, 76), (92, 96, 124), (140, 146, 172), (192, 198, 218), (240, 243, 252)],   # 은
    1: [(104, 54, 18), (170, 104, 30), (226, 168, 58), (255, 226, 140)],                   # 금
    2: [(52, 4, 16), (104, 8, 28), (168, 20, 44), (226, 60, 80), (255, 170, 176)],          # 피
    3: [(70, 6, 26), (150, 12, 44), (228, 40, 72), (255, 190, 200)],                         # 루비
}
OUT = (22, 10, 20)

def prof(y):
    """높이 y(0=바닥)에서의 반지름과 재질"""
    if y < 1.2: return 7.6, 0
    if y < 2.6: return 7.6 - (y - 1.2) * 0.4, 1           # 받침 테(금)
    if y < 7.0: return 7.0 - (y - 2.6) * 1.05, 0          # 받침 경사
    if y < 9.0: return 2.4, 0                             # 기둥
    if y < 11.5: return 2.4 + 1.6 * math.sin((y - 9) / 2.5 * math.pi), 1  # 매듭(금)
    if y < 13.5: return 2.2, 0
    if y <= 27.0:
        t = (y - 13.5) / 13.5
        return 2.4 + 8.4 * math.sin(t * math.pi * 0.62) / math.sin(math.pi * 0.62), (1 if y > 25.6 else 0)   # 둥근 잔, 입구 테두리(금)
    return None, None

def proj(x, y, z):
    yp = (y * 0.93) * math.cos(ALPHA) - z * math.sin(ALPHA)
    zp = y * math.sin(ALPHA) + z * math.cos(ALPHA)
    return x, yp, zp

def rn(n):
    x, y, z = n
    return np.array([x, y * math.cos(ALPHA) - z * math.sin(ALPHA), y * math.sin(ALPHA) + z * math.cos(ALPHA)])

def render():
    cw, ch = W * SS, H * SS
    zb = np.full((ch, cw), -1e9); val = np.zeros((ch, cw)); mat = np.full((ch, cw), -1, np.int8)
    cx, cy = cw / 2, ch - 1.6 * SS
    def splat(p, n, m, bias=0.0):
        x, yp, zp = proj(*p)
        sx, sy = int(cx + x * SS), int(cy - yp * SS)
        if not (0 <= sx < cw and 0 <= sy < ch) or zp <= zb[sy, sx]: return
        nn = rn(n); nn /= np.linalg.norm(nn) + 1e-9
        d = max(0.0, float(nn @ L)); r = 2 * (nn @ L) * nn - L; sp = max(0.0, r[2]) ** 16
        zb[sy, sx] = zp; val[sy, sx] = min(1.0, 0.2 + 0.72 * d + 0.45 * sp + bias); mat[sy, sx] = m
    ys = np.arange(0, 27.0, 0.1)
    for j in range(900):
        th = 2 * math.pi * j / 900
        c, s = math.cos(th), math.sin(th)
        for y in ys:
            r, m = prof(y)
            r2, _ = prof(min(26.99, y + 0.1)); r0, _ = prof(max(0, y - 0.1))
            dr = (r2 - r0) / 0.2
            n = np.array([c, -dr, s])
            front = rn(n)[2] >= 0
            # 잔의 안쪽 벽(뒤쪽 위로 보이는 부분)은 어둡게
            if not front and y > 13.5:
                splat((r * 0.97 * c, y, r * 0.97 * s), -n, m, -0.25)
            else:
                splat((r * c, y, r * s), n, m)
    # 피의 수면 (입구보다 조금 아래)
    yb = 25.4; rb, _ = prof(yb)
    for k in range(5000):
        a = math.sqrt(k / 5000) * (rb - 0.4); th = k * 2.399
        splat((a * math.cos(th), yb, a * math.sin(th)), np.array([0.15 * math.cos(th), 1, 0.15 * math.sin(th)]), 2, -0.05)
    # 잔의 루비 세 알
    for ang, yy in ((math.pi / 2, 19.5), (math.pi / 2 - 0.75, 18.8), (math.pi / 2 + 0.75, 18.8)):
        r, _ = prof(yy); rr = 1.35
        for u in np.linspace(0, math.pi, 26):
            for v in np.linspace(0, 2 * math.pi, 52):
                n = np.array([math.sin(u) * math.cos(v), math.cos(u), math.sin(u) * math.sin(v)])
                splat(((r + 0.5) * math.cos(ang) + rr * n[0], yy + rr * n[1], (r + 0.5) * math.sin(ang) + rr * n[2]), n, 3, 0.05)
    # 칸마다 다수결로 재질, 평균 밝기로 색 단계
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            bm = mat[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]; bv = val[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]
            ok = bm >= 0
            if ok.sum() < SS * SS * 0.4: continue
            ms = bm[ok]; m = np.bincount(ms).argmax()
            v = bv[ok][ms == m]
            pal = PAL[m]
            idx = min(len(pal) - 1, int(np.mean(v) * (len(pal) - 0.01)))
            if v.max() > 0.97 and (v > 0.97).sum() >= 4: idx = len(pal) - 1
            out[y, x, :3] = pal[idx]; out[y, x, 3] = 255
    # 넘쳐 흘러내린 핏방울 줄기 (앞쪽 왼편)
    r27, _ = prof(26.9); ang = math.pi / 2 + 0.55
    px_, yp_, _ = proj(r27 * math.cos(ang), 26.9, r27 * math.sin(ang))
    dx0 = int(round((cx + px_ * SS) / SS)); dy0 = int(round((cy - yp_ * SS) / SS)) + 1
    for k in range(6):
        x = dx0 - (1 if k > 3 else 0); y = dy0 + k
        if 0 <= y < H: out[y, x, :3] = PAL[2][2 if k < 5 else 3]; out[y, x, 3] = 255
    if 0 <= dy0 < H: out[dy0, dx0, :3] = PAL[2][4]
    # 외곽선 (8방향, 뱀파이어 도트처럼 빈틈 없이)
    a = out[..., 3] > 0; o = out.copy()
    for y in range(H):
        for x in range(W):
            if a[y, x]: continue
            if any(0 <= y + dy < H and 0 <= x + dx < W and a[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                o[y, x, :3] = OUT; o[y, x, 3] = 255
    return Image.fromarray(o, 'RGBA')

if __name__ == '__main__':
    im = render(); im.save('grail32.png')
    bg = Image.new('RGBA', (32 * 3 + 16, 32), (60, 56, 70, 255))
    bg.alpha_composite(im, (0, 0))
    old = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png').convert('RGBA')
    bg.save('pv_tmp.png')
    bg.resize((bg.width * 6, bg.height * 6), Image.NEAREST).save('grail_pv.png')
