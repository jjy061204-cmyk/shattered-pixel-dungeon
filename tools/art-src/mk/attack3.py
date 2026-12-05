# 마법 기사 전용 공격 동작 v3: 서 있을 때 곁에서 일렁이던 에테르(점토)를 칼날처럼 길게 뽑아 휘두름
# - 몸은 원본 그대로, 움직임은 그림 전체 기울이기·이동만 (잘려 보이지 않게)
# - 칼날: 손 앞에서 뻗어 나온, 끝이 뾰족한 반투명 에테르 칼날 (분홍→보라→파랑→하늘빛, 짙은 보라 테두리, 앞날은 하얗게)
# - 뒤로 크게 치켜들었다가(머리 뒤로 넘어갈 땐 몸 뒤에) 앞으로 내려베고, 휘두른 자리에 잔상 호가 남음
# - 끝나면 칼날이 빛가루로 풀리며 다시 곁에서 일렁이는 점토로 돌아옴
import math, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/mk')
import anim2 as A
from anim2 import F, full, put, star, shift, XX, YY, EY, EX
from anim3 import lean

PIV = (41.0, 41.0)   # 손 앞 (칼날 뿌리)
CUR = {'piv': PIV}
STOPS = [(0.0, (255, 150, 226)), (0.3, (200, 140, 255)), (0.65, (120, 160, 255)), (1.0, (110, 226, 255))]
OUTL = (64, 40, 128)


def grad(t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(c0[i] + (c1[i] - c0[i]) * k for i in range(3))
    return STOPS[-1][1]


def blade_pixels(theta, L, W=3.4, curve=-14.0, start=3.0, piv=None):
    piv = piv or CUR['piv']
    """theta: 칼날 방향(도, 0=오른쪽 앞, 음수=위). 살짝 휜 칼날. 반환: {(x,y): (t, u)} t=뿌리→끝, u=-1(뒷날)~1(앞날)"""
    pts = {}
    steps = int(L * 3) + 4
    for i in range(steps + 1):
        s = start + (L - start) * i / steps
        t = (s - start) / max(1e-3, L - start)
        ang = math.radians(theta + curve * t * t)
        cx = piv[0] + math.cos(ang) * s
        cy = piv[1] + math.sin(ang) * s
        # 두께: 뿌리는 가늘게 → 가운데 두툼 → 끝은 뾰족
        w = W * (0.55 + 0.45 * math.sin(min(1.0, t * 1.6) * math.pi / 2)) * max(0.0, 1 - t ** 2.2) + 0.2
        nx, ny = -math.sin(ang), math.cos(ang)
        for k in range(-8, 9):
            o = k * 0.25
            if abs(o) > w / 2 + 0.25:
                continue
            x = int(round(cx + nx * o)); y = int(round(cy + ny * o))
            u = o / max(0.5, w / 2)
            if (x, y) not in pts or abs(pts[(x, y)][1]) > abs(u):
                pts[(x, y)] = (t, u)
    return pts


def draw_blade(img, theta, L, alpha=235, W=4.3, curve=-14.0, lead=1, behind=None):
    """lead: 앞날 방향(+1: 휘두르는 쪽이 u>0)"""
    pts = blade_pixels(theta, L, W, curve)
    for (x, y), (t, u) in pts.items():
        if not (0 <= x < F and 0 <= y < F):
            continue
        if behind is not None and behind[y, x]:
            continue
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        c = grad(t)
        if edge:
            if u * lead > 0.3:               # 앞날: 하얗게 빛남
                col = tuple(int(c[i] * 0.25 + 255 * 0.75) for i in range(3)); a = alpha
            else:
                col = OUTL; a = int(alpha * 0.9)
        else:
            w = 0.22 + 0.45 * max(0, u * lead) ** 1.5
            col = tuple(int(c[i] * (1 - w) + 255 * w) for i in range(3)); a = int(alpha * (0.78 + 0.22 * max(0, u * lead)))
        img[y, x] = col + (a,)
    # 칼끝 반짝임
    ang = math.radians(theta + curve)
    tx, ty = CUR['piv'][0] + math.cos(ang) * L, CUR['piv'][1] + math.sin(ang) * L
    return (tx, ty)


def smear(img, th0, th1, L, alpha=150, inner=0.62, curve=-14.0):
    """휘두른 자리의 잔상 호: 칼날 바깥쪽이 지나간 얇은 부채꼴. 최근(칼날 쪽)일수록, 바깥일수록 진함. 맨 바깥은 하얀 줄"""
    if abs(th1 - th0) < 1:
        return
    n = int(abs(th1 - th0) * L / 40) + 3
    acc = {}
    for i in range(n + 1):
        f = i / n
        th = th0 + (th1 - th0) * f
        for s10 in range(int(L * inner * 10), int(L * 10) + 1, 3):
            s = s10 / 10.0
            t = s / L
            ang = math.radians(th + curve * t * t)
            x = int(round(CUR['piv'][0] + math.cos(ang) * s)); y = int(round(CUR['piv'][1] + math.sin(ang) * s))
            if not (0 <= x < F and 0 <= y < F):
                continue
            g = max(0.0, (t - inner) / (1 - inner))
            a = min(235.0, alpha * 1.55) * (0.5 + 0.5 * f ** 1.3) * (0.55 + 0.45 * g ** 1.2)
            c0 = grad(0.12 + 0.3 * t + 0.25 * (1 - f))
            wmix = 0.06 + 0.45 * g ** 3
            c = tuple(c0[k] * (1 - wmix) + 255 * wmix for k in range(3))
            if t > 0.96:
                c = (250, 232, 255); a = min(255, a * 1.35)
            if a > acc.get((x, y), (0, None))[0]:
                acc[(x, y)] = (a, c)
    for (x, y), (a, c) in acc.items():
        if a < 14:
            continue
        old = img[y, x]
        if old[3] > 0:
            k = a / 255.0
            img[y, x] = tuple(int(old[j] * (1 - k) + c[j] * k) for j in range(3)) + (int(old[3]),)
        else:
            img[y, x] = tuple(int(v) for v in c) + (int(a),)


# 곁의 일렁이는 점토(오른쪽)만 칼날이 되고, 왼쪽 반짝이는 그대로
LEFT_SPARK = np.zeros((F, F), bool)
LEFT_SPARK[EY[EX <= 20], EX[EX <= 20]] = True


def energy_keep(frac, seed=3):
    rng = np.random.RandomState(seed)
    m = LEFT_SPARK.copy()
    right = np.where(EX > 20)[0]
    order = rng.permutation(len(right))
    sel = right[order[:int(len(right) * frac)]]
    m[EY[sel], EX[sel]] = True
    return m


def body_mask(img):
    return img[..., 3] > 0


def frame(t, keep, sway, top, dx, dy, blade=None, sm=None, sparks=(), boost=0.15, eye=None, dust=None, piv=PIV):
    CUR['piv'] = piv
    base = full(t, 8, sway, eye, boost, energy_keep(keep))
    behind_body = None
    out = base.copy()
    if sm:
        smear(out, *sm)
    if blade:
        th, L, alpha = blade
        if th < -100:   # 머리 뒤로 넘어간 칼날은 몸 뒤에
            behind_body = body_mask(base)
        tip = draw_blade(out, th, L, alpha, behind=behind_body)
    if dust:
        rng = np.random.RandomState(dust[2])
        for k in range(dust[3]):
            r = rng.uniform(2, dust[4]); a = rng.uniform(0, 2 * math.pi)
            x = dust[0] + math.cos(a) * r; y = dust[1] + math.sin(a) * r
            put(out, x, y, A.ETH[k % len(A.ETH)], 230)
    for (x, y, r) in sparks:
        star(out, x, y, r)
    out = lean(out, top)
    if dx or dy:
        out = shift(out, dx, dy)
    return out


def attack():
    fr = []
    UP = (45.0, 35.0)    # 치켜든 손
    MID = (44.0, 38.0)
    LOW = (43.0, 41.0)   # 내려벤 손
    #          t keep  sway         top dx dy  blade(theta, L, alpha)   smear(th0, th1, L, alpha)
    fr.append(frame(0, 0.5, (0, 0, 0, 0), -1, 0, 0, (-55, 9, 215), None, [(50, 30, 1)], 0.3, piv=MID))          # 0 곁의 점토를 손 앞에 끌어모아 짧은 칼날로
    fr.append(frame(1, 0.12, (1, 1, 1, 0), -1, 0, -1, (-84, 17, 235), (-55, -84, 14, 60), piv=UP))              # 1 높이 치켜듦
    fr.append(frame(2, 0.0, (1, 1, 1, 1), -2, 0, -1, (-100, 19, 240), None, [(41, 11, 2)], piv=UP))             # 2 정점에서 한순간 멈춤, 칼끝이 번쩍
    fr.append(frame(3, 0.0, (0, 0, 0, 1), 1, 1, 0, (-48, 19, 240), (-100, -48, 19, 120), piv=MID))              # 3 내려베기 시작
    fr.append(frame(4, 0.0, (-1, -1, -1, 0), 2, 1, 0, (6, 18, 245), (-95, 6, 18, 180), [(62, 39, 1)], piv=MID))  # 4 앞으로 쭉 (가장 빠름)
    fr.append(frame(5, 0.0, (-1, -1, -1, -1), 2, 1, 1, (52, 18, 240), (-30, 52, 18, 160), [(53, 57, 2)], piv=LOW))  # 5 아래로 따라 베기, 끝에 섬광
    fr.append(frame(6, 0.0, (0, -1, -1, -1), 1, 1, 0, (66, 16, 205), (35, 66, 16, 90), piv=LOW))                # 6 멈추며 잔상이 옅어짐
    fr.append(frame(7, 0.35, (0, 0, 0, -1), 0, 0, 0, (60, 11, 140), None, [], 0.2, None, (50, 51, 7, 8, 7), piv=LOW))   # 7 칼날이 빛가루로 풀림
    fr.append(frame(0, 0.8, (0, 0, 0, 0), 0, 0, 0, None, None, [(49, 33, 1)], 0.2, None, (48, 44, 9, 5, 6)))    # 8 다시 곁에서 일렁임
    return fr


if __name__ == '__main__':
    fr = attack()
    S = 5
    pv = Image.new('RGBA', (len(fr) * 64 * S, 64 * S), (54, 50, 48, 255))
    for i, f in enumerate(fr):
        pv.alpha_composite(Image.fromarray(f).resize((64 * S, 64 * S), Image.NEAREST), (i * 64 * S, 0))
    pv.save('atk3_frames.png')
    g = []
    for f in fr + [fr[-1]] * 3:
        b = Image.new('RGBA', (256, 256), (54, 50, 48, 255)); b.alpha_composite(Image.fromarray(f).resize((256, 256), Image.NEAREST)); g.append(b.convert('RGB'))
    g[0].save('atk3.gif', save_all=True, append_images=g[1:], duration=[70] * 9 + [200] * 3, loop=0)
