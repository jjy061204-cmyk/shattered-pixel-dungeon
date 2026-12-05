# 수호의 반지 갑옷 껍데기 - 세밀한 도트 영웅 맞춤형 (영웅 그림과 같은 64x64 칸·같은 순서)
#  유물수집가: 머리 위 룬 고리, 둥근 어깨 갑옷, 가슴의 룬 문양
#  뱀파이어: 목 뒤로 솟은 고딕풍 높은 깃, 박쥐 날개 모양 어깨 갑옷, 코르셋 판갑과 가슴 보석
import math, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, gaussian_filter

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
F = 64
HI, MID, LO = (185, 230, 255), (95, 165, 245), (40, 95, 210)
GLOW = (235, 255, 255)
L = np.array([-0.6, -0.8])

def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + 0.5

def shell_frame(fr, kind):
    a = fr[..., 3] > 0
    out = np.zeros((F, F, 4), np.float32)
    if a.sum() < 30: return out
    ys, xs = np.nonzero(a); top, bot = ys.min(), ys.max(); h = bot - top + 1
    head = int(top + 0.46 * h)
    torso_rows = a[head:head + max(3, int(0.25 * h))]
    cols = np.nonzero(torso_rows.any(0))[0]
    cx = float(np.nonzero(torso_rows)[1].mean()) if torso_rows.any() else F / 2

    d1 = binary_dilation(a, disk(1)); d3 = binary_dilation(a, disk(3))
    rim = d3 & ~d1
    # 테두리: 바깥 방향과 빛(왼쪽 위)에 따라 밝기
    g = gaussian_filter(d3.astype(np.float32), 1.5)
    gy, gx = np.gradient(g)
    nrm = np.dstack([-gx, -gy]); nl = np.linalg.norm(nrm, axis=2, keepdims=True) + 1e-6; nrm /= nl
    lit = nrm @ (L / np.linalg.norm(L))
    def put(m, col, al):
        out[m, :3] = col; out[m, 3] = np.maximum(out[m, 3], al)
    put(rim & (lit > 0.35), HI, 225); put(rim & (lit <= 0.35) & (lit > -0.35), MID, 200); put(rim & (lit <= -0.35), LO, 190)
    # 몸통에 옅은 막 (얼굴은 덮지 않음)
    yy, xx = np.mgrid[0:F, 0:F]
    body = d1 & (yy >= head)
    put(body & (out[..., 3] == 0), (70, 150, 245), 48)

    im = Image.new('L', (F, F), 0)
    def layer(fn):
        m = Image.new('L', (F, F), 0); fn(ImageDraw.Draw(m)); return np.asarray(m) > 0

    if kind == 'vampire':
        # 고딕풍 높은 깃: 목 뒤에서 부채꼴로 솟은 가시 (머리 뒤로만 보이게)
        ny = head - 1
        spikes = layer(lambda d: [d.line([(cx + dx * 0.4, ny), (cx + dx, ny - L2)], fill=255, width=2)
                                  for dx, L2 in ((-24, 12), (-19, 18), (19, 18), (24, 12))])
        put(spikes & ~a, HI, 200)
        # 박쥐 날개 어깨 갑옷
        if True:
            for sx, side in ((cx - 8, -1), (cx + 8, 1)):
                sy = head + 3
                pts = [(sx - side * 2, sy - 2), (sx + side * 6, sy - 4), (sx + side * 4, sy), (sx + side * 6, sy + 2), (sx + side * 2, sy + 2), (sx + side * 3, sy + 5), (sx - side * 2, sy + 4)]
                pm = layer(lambda d: d.polygon(pts, fill=255))
                put(pm, MID, 175)
                pe = pm & ~binary_dilation(~pm)
                put(pe & (yy < sy + 1), HI, 210)
        # 코르셋 판갑: 허리로 모이는 V자 줄과 가슴 보석
        wy = head + int(0.28 * h)
        v = layer(lambda d: (d.line([(cx - 7, head + 4), (cx, wy)], fill=255, width=1), d.line([(cx + 7, head + 4), (cx, wy)], fill=255, width=1)))
        put(v & d1, HI, 150)
        gem = layer(lambda d: d.ellipse([cx - 1.5, head + 4, cx + 1.5, head + 7], fill=255))
        put(gem, GLOW, 230)
    else:
        # 머리 위에 떠 있는 룬 고리
        ring = layer(lambda d: d.ellipse([cx - 11, top - 6, cx + 11, top], outline=255, width=1))
        put(ring & ~a, HI, 180)
        for k in range(4):
            ang = math.tau * k / 4 + 0.4
            rx, ry = cx + math.cos(ang) * 11, top - 3 + math.sin(ang) * 3
            dot = layer(lambda d: d.rectangle([rx - 0.5, ry - 0.5, rx + 0.5, ry + 0.5], fill=255))
            put(dot & ~a, GLOW, 220)
        # 둥근 어깨 갑옷
        if True:
            for sx, side in ((cx - 9, -1), (cx + 9, 1)):
                sy = head + 3
                pm = layer(lambda d: d.ellipse([sx + side * 2 - 4, sy - 4, sx + side * 2 + 4, sy + 3], fill=255))
                put(pm, MID, 170)
                pe = pm & ~binary_dilation(~pm)
                put(pe & (yy < sy), HI, 210)
        # 가슴의 룬 문양 (동그라미 안에 마름모)
        ry0 = head + int(0.12 * h)
        rune = layer(lambda d: (d.ellipse([cx - 4, ry0 - 4, cx + 4, ry0 + 4], outline=255, width=1),
                                d.polygon([(cx, ry0 - 2.5), (cx + 2.5, ry0), (cx, ry0 + 2.5), (cx - 2.5, ry0)], outline=255)))
        put(rune, GLOW, 200)
    return out

def build(name, kind):
    sh = np.array(Image.open(A + name + '.png').convert('RGBA'))
    n = sh.shape[1] // F
    res = np.zeros_like(sh)
    for k in range(n):
        res[:, k * F:(k + 1) * F] = np.clip(shell_frame(sh[:, k * F:(k + 1) * F], kind), 0, 255).astype(np.uint8)
    Image.fromarray(res, 'RGBA').save(A + name.replace('_hd', '_aegis') + '.png')
    return sh, res

if __name__ == '__main__':
    pv = Image.new('RGBA', (64 * 6, 64 * 2), (52, 48, 60, 255))
    for r, (name, kind, fr) in enumerate((('collector_hd', 'collector', [0, 8, 18, 24, 28, 33]), ('vampire_hd', 'vampire', [0, 8, 12, 22, 25, 37]))):
        sh, res = build(name, kind)
        for k, f in enumerate(fr):
            pv.alpha_composite(Image.fromarray(sh[:, f * 64:(f + 1) * 64]), (k * 64, r * 64))
            pv.alpha_composite(Image.fromarray(res[:, f * 64:(f + 1) * 64]), (k * 64, r * 64))
    pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save('aegis_pv.png')
