# 유물수집가 시작화면: 붓으로 칠한 느낌의 일러스트 (2배로 그려 800x450으로 줄임)
import numpy as np, cv2, math, random
from scipy import ndimage as ndi

SS = 0.5
PIXEL = True
W, H = int(800*SS), int(450*SS)
rng = np.random.default_rng(7)

def S(v): return v*SS
XF = None   # (cx, cy, k): 머리처럼 한 부분만 키울 때
def tf(x, y):
    if XF is None: return x, y
    cx, cy, k = XF
    return cx + (x-cx)*k, cy + (y-cy)*k
def tk(): return 1.0 if XF is None else XF[2]
def pts(p): return np.array([[int(tf(x, y)[0]*SS*8), int(tf(x, y)[1]*SS*8)] for x, y in p], np.int32)

# ── 마스크 ──
def m_poly(p):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [pts(p)], 255, cv2.LINE_AA, shift=3)
    return m/255.0
def m_ell(cx, cy, rx, ry, ang=0):
    m = np.zeros((H, W), np.uint8)
    cx, cy = tf(cx, cy); rx, ry = rx*tk(), ry*tk()
    cv2.ellipse(m, (int(cx*SS*8), int(cy*SS*8)), (int(rx*SS*8), int(ry*SS*8)), ang, 0, 360, 255, -1, cv2.LINE_AA, shift=3)
    return m/255.0
def m_cap(x0, y0, x1, y1, r0, r1=None, n=24):
    if r1 is None: r1 = r0
    m = np.zeros((H, W))
    for i in range(n+1):
        t = i/n
        m = np.maximum(m, m_ell(x0+(x1-x0)*t, y0+(y1-y0)*t, r0+(r1-r0)*t, r0+(r1-r0)*t))
    return m
def m_line(p, w):
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [pts(p)], False, 255, max(1, int(round(w*SS*tk()))), 8 if PIXEL else cv2.LINE_AA, shift=3)
    return m/255.0
def smooth_noise(scale, amp, seed):
    r = np.random.default_rng(int(abs(seed)))
    scale = max(1, int(scale))
    small = r.standard_normal((H//scale+2, W//scale+2))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC)
    return big*amp

def c(rgb): return np.array(rgb, float)/255.0

# ── 입체 음영 ──
LIGHT = np.array([-0.55, -0.65, 0.52]); LIGHT /= np.linalg.norm(LIGHT)
LAST_RIM = None
def shade(mask, base, bulge=14, amb=0.42, kd=0.75, spec=0.0, shin=18, rim=None, rimdir=(1, 0), rimw=0.6,
          grad=0.0, tex=0.0, seed=0, flat=0.0, edge_dark=0.35):
    """mask 안을 둥근 덩어리로 보고 빛을 계산한 색 (H,W,3)"""
    global LAST_RIM
    b = mask > 0.5
    d = ndi.distance_transform_edt(b).astype(float)/SS
    dd = np.clip(d, 0, bulge)
    h = np.sqrt(np.maximum(0, bulge**2 - (bulge - dd)**2))
    h = ndi.gaussian_filter(h, 1.5*SS)
    gy, gx = np.gradient(h*SS)
    n = np.dstack([-gx, -gy, np.ones_like(h)*(1+flat*4)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = np.clip((n*LIGHT).sum(2), 0, 1)
    col = c(base)[None, None, :]*(amb*np.array([0.86, 0.93, 1.12])[None, None, :] + (kd*lam)[..., None]*np.array([1.10, 1.0, 0.86])[None, None, :])
    col = col if col.ndim == 3 else col
    if spec:
        hv = LIGHT + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
        sp = np.clip((n*hv).sum(2), 0, 1)**shin*spec
        col = col + sp[..., None]
    if grad:
        ys = np.linspace(0, 1, H)[:, None]
        col = col*(1 - grad*ys)[..., None]
    LAST_RIM = None
    if rim is not None:
        rd = np.array([rimdir[0], rimdir[1], 0.25]); rd /= np.linalg.norm(rd)
        rl = np.clip((n*rd).sum(2), 0, 1)**3*rimw
        LAST_RIM = rl*b
        col = col + c(rim)[None, None, :]*rl[..., None]
    if tex:
        col = col*(1 + smooth_noise(6*SS, tex*0.4, seed)[..., None] + smooth_noise(16*SS, tex*0.7, seed+1)[..., None])
    # 가장자리로 갈수록 살짝 어둡게 (덩어리 구분)
    edge = np.exp(-d/2.2)
    col = col*(1 - edge_dark*edge)[..., None]
    return np.clip(col, 0, 1.5)

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16.0
RAMP_M = [0.30, 0.45, 0.60, 0.76, 0.92, 1.08, 1.26, 1.45]
def lum3(a): return a[..., 0]*0.3 + a[..., 1]*0.59 + a[..., 2]*0.11
def make_ramp(base):
    """그림자는 보랏빛으로, 밝은 곳은 노란빛으로 살짝 틀어진 색 단계"""
    b = c(base); out = []
    for m in RAMP_M:
        col = b*m
        if m < 1: col = col*(1-(1-m)*0.35) + c((40, 30, 90))*((1-m)*0.35)*m
        else: col = col + (c((255, 236, 190)) - col)*((m-1)*0.35)
        out.append(np.clip(col, 0, 1))
    return np.array(out)

class Canvas:
    def __init__(s, img): s.img = img; s.track = False; s.fig = np.zeros(img.shape[:2], bool)
    def put(s, mask, col, a=1.0):
        if PIXEL and s.track:
            mask = (mask > 0.5).astype(float); s.fig |= mask > 0.5
        m = (mask*a)[..., None]
        if np.ndim(col) == 1: col = np.array(col)[None, None, :]
        s.img = s.img*(1-m) + col*m
    def part(s, mask, base, shadow=0.0, dither=0.11, contour=False, **kw):
        if shadow:
            sh = ndi.shift(mask, (4*SS, 3*SS), order=0)
            sh = ndi.gaussian_filter(sh, 3*SS)
            s.darken(sh, shadow)
        col = shade(mask, base, **kw)
        if not PIXEL:
            s.put(mask, col); return
        b = mask > 0.5
        if not b.any(): return
        rim = LAST_RIM
        ramp = make_ramp(base)
        ms = np.array(RAMP_M)
        q = lum3(col)/max(1e-3, lum3(c(base)[None, None, :])[0, 0])
        yy, xx = np.mgrid[0:H, 0:W]
        if tuple(base) in (SKIN, (200, 150, 116), (210, 158, 124)): dither = min(dither, 0.03)
        q = q + (BAYER4[yy % 4, xx % 4] - 0.47)*dither
        idx = np.abs(q[..., None] - ms[None, None, :]).argmin(2)
        # 가장자리 한 칸은 두 단계 어둡게 (덩어리 구분선)
        er = b & ~ndi.binary_erosion(b)
        idx = np.where(er, np.maximum(0, idx-2), idx)
        out = ramp[idx]
        if False:
            rc = c(kw['rim'])
            out = np.where(((rim > 0.16) & b)[..., None], out*0.45 + rc*0.55, out)
            out = np.where(((rim > 0.38) & b)[..., None], np.minimum(1, rc*1.15), out)
        if contour:
            ring = ndi.binary_dilation(b) & ~b & s.fig
            s.img = np.where(ring[..., None], ramp[0][None, None, :], s.img)
        s.img = np.where(b[..., None], out, s.img)
        if s.track: s.fig |= b
    def stroke(s, p, w, col, a=1.0, blur=0.6):
        m = m_line(p, w)
        if PIXEL:
            b = m > 0.4
            if a < 0.45: return
            s.img = np.where(b[..., None], s.img*(1-min(1, a*1.2)) + c(col)[None, None, :]*min(1, a*1.2), s.img)
            if s.track: s.fig |= b
            return
        if blur: m = ndi.gaussian_filter(m, blur*SS)
        s.put(m, c(col), a)
    def glow(s, x, y, r, col, a):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot(xx-x*SS, yy-y*SS)/(r*SS)
        g = np.exp(-d*d*2.2)*a
        s.img = s.img + c(col)[None, None, :]*g[..., None]
    def darken(s, mask, k):
        s.img = s.img*(1 - mask*k)[..., None]

# ───────────────────────── 배경 ─────────────────────────
def background():
    yy, xx = np.mgrid[0:H, 0:W]/SS
    img = np.zeros((H, W, 3))
    # 차가운 어둠, 가운데 아치 쪽이 밝음
    d = np.hypot((xx-400)/330, (yy-200)/260)
    k = np.clip(1-d, 0, 1)
    img[:] = c((14, 16, 24))
    img += c((40, 62, 84))[None, None, :]*(k**1.6)[..., None]
    cv = Canvas(img)
    # 뒷벽 돌 (원근 없이 정면)
    stone = np.zeros((H, W))
    for row in range(0, 30):
        y0 = 18*row
        off = (row % 2)*26
        for col in range(-1, 18):
            x0 = col*52 + off
            m = np.zeros((H, W), np.uint8)
            cv2.rectangle(m, (int((x0+2)*SS), int((y0+2)*SS)), (int((x0+50)*SS), int((y0+16)*SS)), 255, -1)
            stone = np.maximum(stone, m/255.0*(0.75 + 0.5*random.Random(row*99+col).random()))
    stone = ndi.gaussian_filter(stone, 1.2*SS)
    cv.img *= (0.55 + 0.45*stone)[..., None]
    cv.img *= (1 + smooth_noise(4*SS, 0.10, 3) + smooth_noise(20*SS, 0.12, 4))[..., None]
    # 가운데 큰 아치문: 너머에서 푸른 빛
    arch = m_poly([(300, 400)] + [(400 + 100*math.cos(a), 150 - 110*math.sin(a)) for a in np.linspace(math.pi, 0, 40)] + [(500, 400)])
    inner = m_poly([(316, 400)] + [(400 + 84*math.cos(a), 154 - 96*math.sin(a)) for a in np.linspace(math.pi, 0, 40)] + [(484, 400)])
    frame = np.clip(arch - inner, 0, 1)
    cv.part(frame, (70, 70, 84), bulge=8, amb=0.3, kd=0.7, tex=0.12, seed=5, rim=(120, 200, 230), rimdir=(0, 1), rimw=0.35)
    # 문 너머: 안개 낀 푸른 복도
    corr = np.zeros((H, W, 3))
    t = np.clip((yy-40)/360, 0, 1)
    corr[:] = c((60, 120, 150))
    corr = corr*(1.15 - 0.6*t)[..., None]
    corr += c((150, 220, 235))[None, None, :]*np.exp(-((xx-400)/60)**2 - ((yy-250)/120)**2)[..., None]*0.55
    # 복도 안쪽 기둥 실루엣
    for i, (px, pw) in enumerate([(338, 10), (366, 7), (434, 7), (462, 10)]):
        corr *= (1 - 0.55*m_poly([(px-pw/2, 400), (px-pw/2, 90), (px+pw/2, 90), (px+pw/2, 400)]))[..., None]
    corr *= (1 + smooth_noise(30*SS, 0.12, 8))[..., None]
    cv.put(inner, corr)
    # 빛줄기
    for i in range(5):
        x0 = 340 + i*30
        beam = m_poly([(x0, 60), (x0+14, 60), (x0+70+i*10, 420), (x0+20+i*10, 420)])
        beam = ndi.gaussian_filter(beam, 6*SS)
        cv.img += c((120, 200, 220))[None, None, :]*(beam*0.10)[..., None]
    # 양쪽 기둥
    for px in (262, 538):
        col = m_poly([(px-22, 420), (px-22, 0), (px+22, 0), (px+22, 420)])
        cv.part(col, (44, 44, 54), bulge=22, amb=0.3, kd=0.6, tex=0.06, seed=px, rim=(90, 170, 200), rimdir=(1 if px < 400 else -1, 0), rimw=0.25)
        for yb in (0, 380):
            cv.part(m_poly([(px-28, yb), (px+28, yb), (px+28, yb+24), (px-28, yb+24)]), (74, 70, 80), bulge=8, amb=0.35, tex=0.1, seed=px+yb)
    # 양쪽 벽: 아치 쪽으로 멀어지는 원근 선반
    global XF
    relics = []
    def top(x): return -70 + (x/236)*110      # 벽 윗선
    def bot(x): return 470 - (x/236)*68       # 벽 아랫선(바닥과 만나는 선)
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        wall = m_poly([(mx(0), top(0)), (mx(236), top(236)), (mx(236), bot(236)), (mx(0), bot(0))])
        cv.put(wall, c((26, 18, 14)), 1.0)
        for i in range(14):
            x = i*17
            cv.stroke([(mx(x), top(x)), (mx(x), bot(x))], 1.2, (16, 10, 8), 0.6, blur=0.8)
        for x in (4, 118, 226):
            w = 9*(bot(x)-top(x))/400
            post = m_poly([(mx(x), top(x)), (mx(x+w), top(x+w)), (mx(x+w), bot(x+w)), (mx(x), bot(x))])
            cv.part(post, (92, 62, 40), bulge=4, amb=0.35, kd=0.7, tex=0.15, seed=x+side)
        for f in (0.24, 0.45, 0.66, 0.87):
            def y_at(x, f=f): return top(x) + (bot(x)-top(x))*f
            th = 8
            plank = m_poly([(mx(0), y_at(0)), (mx(236), y_at(236)), (mx(236), y_at(236)+th*0.8), (mx(0), y_at(0)+th*1.3)])
            cv.part(plank, (116, 80, 50), bulge=3, amb=0.4, kd=0.7, tex=0.2, seed=int(f*100)+side, edge_dark=0.2)
            under = m_poly([(mx(0), y_at(0)+th*1.3), (mx(236), y_at(236)+th*0.8), (mx(236), y_at(236)+th*1.6), (mx(0), y_at(0)+th*2.6)])
            cv.put(ndi.gaussian_filter(under, 1.5*SS), c((6, 4, 4)), 0.6)
            rr = random.Random(int(f*1000) + (5 if side > 0 else 0))
            kinds = ['chalice', 'hourglass', 'book', 'rose', 'horn', 'orb', 'books', 'key', 'jar', 'books']
            rr.shuffle(kinds)
            x = 16; ki = 0
            while x < 210:
                k = (bot(x)-top(x))/380
                kind = kinds[ki % len(kinds)]; ki += 1
                bx = mx(x) if side < 0 else mx(x) - 22*k
                by = y_at(x)
                XF = (bx, by, k)
                got = []
                wdt = item(cv, kind, bx, by, got, rr)
                XF = None
                for (gx, gy, colr, r) in got:
                    relics.append((bx + (gx-bx)*k, by + (gy-by)*k, colr, r*k))
                x += (wdt + rr.randint(12, 24))*k
        cv.put(ndi.gaussian_filter(m_poly([(mx(0), top(0)), (mx(236), top(236)), (mx(236), top(236)+60), (mx(0), top(0)+90)]), 20*SS), c((6, 6, 10)), 0.7)
    for px in (262, 538):
        cv.stroke([(px, 120), (px, 150)], 1.4, (30, 24, 20))
        lamp = m_poly([(px-7, 150), (px+7, 150), (px+9, 172), (px-9, 172)])
        cv.part(lamp, (80, 60, 40), bulge=3, amb=0.4)
        cv.put(m_ell(px, 162, 5, 8), c((255, 210, 120)))
        relics.append((px, 162, (255, 150, 60), 130))
        relics.append((px, 162, (255, 220, 150), 18))
    # 바닥: 돌판
    wx = np.minimum(xx, 800-xx)
    floor = yy > np.where(wx < 236, 470 - (wx/236)*68, 400)
    fl = np.zeros((H, W, 3)); t = np.clip((yy-400)/50, 0, 1)
    fl[:] = c((34, 36, 44)); fl *= (0.8 + 0.5*t)[..., None]
    for k_ in range(-14, 15):
        lx = 400 + k_*30
        cv2.line(fl, (int(lx*SS), int(400*SS)), (int((400 + k_*80)*SS), int(460*SS)), (0.08, 0.08, 0.1), max(1, int(1.2*SS)), 8)
    for ly in (406, 416, 432):
        cv2.line(fl, (0, int(ly*SS)), (W, int(ly*SS)), (0.08, 0.08, 0.1), max(1, int(1.2*SS)), 8)
    fl *= (1 + smooth_noise(6*SS, 0.12, 11))[..., None]
    # 문에서 흘러나온 빛이 바닥에 번짐
    fl += c((80, 150, 170))[None, None, :]*np.exp(-((xx-400)/90)**2 - ((yy-410)/20)**2)[..., None]*0.6
    cv.img = np.where(floor[..., None], fl, cv.img)
    # 깊이감: 배경 전체를 살짝 흐리게
    cv.img = cv2.GaussianBlur(cv.img, (0, 0), 0.9*SS)
    for (x, y, colr, r) in relics:
        cv.glow(x, y, r, colr, 0.5 if r < 60 else 0.42)
    return cv.img, relics

def shelf_items(cv, x0, x1, side):
    rr = random.Random(1 if side < 0 else 2)
    out = []
    kinds = ['chalice', 'hourglass', 'book', 'rose', 'horn', 'orb', 'books', 'key', 'jar', 'chalice', 'orb', 'hourglass']
    rr.shuffle(kinds)
    ki = 0
    for sy in (110, 200, 290, 380):
        x = x0 + 22
        while x < x1 - 30:
            kind = kinds[ki % len(kinds)]; ki += 1
            w = item(cv, kind, x, sy, out, rr)
            x += w + rr.randint(14, 26)
    return out

def item(cv, kind, x, y, out, rr):
    if kind == 'chalice':
        cv.part(m_ell(x+9, y-24, 9, 5), (210, 160, 60), bulge=4, spec=0.5)
        cv.part(m_poly([(x, y-26), (x+18, y-26), (x+12, y-14), (x+6, y-14)]), (200, 150, 54), bulge=5, spec=0.6, rim=(255, 120, 100), rimw=0.3)
        cv.part(m_poly([(x+8, y-14), (x+10, y-14), (x+10, y-5), (x+8, y-5)]), (180, 130, 50), bulge=2)
        cv.part(m_ell(x+9, y-3, 7, 3), (170, 120, 46), bulge=3, spec=0.4)
        cv.put(m_ell(x+9, y-25, 6.5, 2.5), c((200, 30, 40)))
        out.append((x+9, y-26, (255, 50, 60), 16)); return 18
    if kind == 'hourglass':
        cv.part(m_poly([(x, y-34), (x+18, y-34), (x+18, y-30), (x, y-30)]), (120, 80, 46), bulge=3)
        cv.part(m_poly([(x, y-4), (x+18, y-4), (x+18, y), (x, y)]), (120, 80, 46), bulge=3)
        glass = m_poly([(x+3, y-30), (x+15, y-30), (x+10, y-17), (x+15, y-4), (x+3, y-4), (x+8, y-17)])
        cv.put(glass, c((150, 190, 210)), 0.45)
        cv.put(m_poly([(x+5, y-10), (x+13, y-10), (x+14, y-4), (x+4, y-4)]), c((255, 200, 90)))
        cv.stroke([(x+9, y-17), (x+9, y-10)], 0.8, (255, 210, 120))
        out.append((x+9, y-12, (255, 190, 80), 14)); return 18
    if kind == 'book':
        cv.part(m_poly([(x, y-26), (x+20, y-26), (x+20, y), (x, y)]), (110, 40, 70), bulge=5, tex=0.15, seed=int(x))
        cv.put(m_ell(x+10, y-13, 4, 4), c((200, 150, 255)))
        out.append((x+10, y-13, (170, 110, 255), 14)); return 20
    if kind == 'books':
        xx = x
        for i in range(4):
            hgt = rr.randint(22, 32); w = rr.randint(6, 9)
            colr = rr.choice([(90, 40, 30), (40, 60, 90), (60, 80, 40), (110, 90, 50)])
            cv.part(m_poly([(xx, y-hgt), (xx+w, y-hgt), (xx+w, y), (xx, y)]), colr, bulge=3, tex=0.15, seed=int(xx))
            cv.stroke([(xx+1, y-hgt+5), (xx+w-1, y-hgt+5)], 1, (200, 170, 90), 0.7)
            xx += w + 1
        return xx - x
    if kind == 'rose':
        cv.part(m_poly([(x+2, y-14), (x+16, y-14), (x+14, y), (x+4, y)]), (90, 70, 60), bulge=4)
        cv.stroke([(x+9, y-14), (x+8, y-28)], 1.6, (60, 90, 50))
        cv.part(m_ell(x+8, y-31, 5, 4.5), (200, 60, 90), bulge=4, rim=(255, 160, 180))
        out.append((x+8, y-31, (255, 110, 150), 12)); return 18
    if kind == 'horn':
        cv.part(m_cap(x, y-6, x+26, y-20, 3, 7), (210, 180, 130), bulge=5, spec=0.3)
        cv.put(m_ell(x+26, y-20, 3, 6), c((40, 30, 20)))
        out.append((x+26, y-20, (255, 220, 150), 10)); return 30
    if kind == 'orb':
        cv.part(m_ell(x+9, y-4, 9, 4), (120, 90, 50), bulge=3)
        cv.part(m_ell(x+9, y-15, 8, 8), (100, 230, 200), bulge=8, spec=0.8, amb=0.7)
        out.append((x+9, y-15, (110, 255, 210), 16)); return 18
    if kind == 'key':
        cv.part(m_ell(x+5, y-6, 5, 5) - 0.0, (210, 170, 70), bulge=3, spec=0.5)
        cv.put(m_ell(x+5, y-6, 2.2, 2.2), c((22, 16, 14)))
        cv.part(m_poly([(x+9, y-7), (x+26, y-7), (x+26, y-4), (x+9, y-4)]), (210, 170, 70), bulge=2, spec=0.4)
        return 28
    if kind == 'jar':
        cv.part(m_ell(x+10, y-12, 10, 12), (70, 110, 90), bulge=8, spec=0.6, amb=0.45)
        cv.part(m_poly([(x+5, y-27), (x+15, y-27), (x+15, y-22), (x+5, y-22)]), (110, 80, 50), bulge=2)
        return 20
    return 20

# ───────────────────────── 인물 ─────────────────────────
X = 400
COAT = (44, 56, 108); COAT_D = (26, 32, 66); SLEEVE = (62, 78, 144)
GOLD = (214, 168, 72)
SKIN = (226, 176, 140)
HAIR = (196, 198, 214)
SCARF = (226, 146, 46)
LEATHER = (110, 72, 44)
BOOT = (86, 56, 36)
VEST = (110, 44, 46)
SHIRT = (226, 222, 210)
PANTS = (52, 46, 50)
RIM = (130, 220, 255)

def figure(cv):
    kw = dict(rim=RIM, rimdir=(1, -0.2), rimw=0.55)
    # 외투 뒷자락 (다리 뒤)
    back = m_poly([(X-44, 200), (X+44, 200), (X+62, 382), (X+30, 392), (X, 388), (X-34, 392), (X-62, 382)])
    cv.part(back, COAT_D, bulge=30, amb=0.3, kd=0.55, tex=0.05, seed=1, **kw)
    # 다리: 왼쪽(화면) 다리에 무게, 오른쪽 다리는 살짝 벌림
    for sx, (tx, kx, ax) in ((-1, (X-14, X-15, X-16)), (1, (X+14, X+18, X+22))):
        leg = m_poly([(tx-14, 232), (tx+13, 232), (kx+11, 322), (ax+9, 372), (ax-9, 372), (kx-11, 322)])
        cv.part(leg, PANTS, bulge=14, amb=0.38, kd=0.75, tex=0.05, seed=2+sx, shadow=0.3, **kw)
        cv.stroke([(tx-4, 250), (kx-2, 300)], 1.4, (30, 26, 30), 0.5, blur=1.2)
        boot = m_poly([(kx-12, 318), (kx+12, 316), (ax+11, 398), (ax+12+sx*3, 414), (ax+14+sx*6, 424),
                       (ax-12+sx*3, 424), (ax-12, 404)])
        cv.part(boot, BOOT, bulge=12, amb=0.38, kd=0.8, spec=0.3, shin=14, tex=0.07, seed=4+sx, shadow=0.3, **kw)
        cuff = m_poly([(kx-14, 314), (kx+14, 312), (kx+13, 330), (kx-13, 332)])
        cv.part(cuff, (124, 84, 52), bulge=5, amb=0.42, tex=0.08, seed=30+sx, **kw)
        cv.stroke([(kx-12, 331), (kx+12, 329)], 1.2, (50, 32, 20), 0.8)
        for by in (352, 378):
            cv.stroke([(ax-10, by), (ax+10, by-1)], 2.4, (54, 36, 24), 0.95)
            cv.part(m_poly([(ax+2, by-3.5), (ax+8, by-3.5), (ax+8, by+2), (ax+2, by+2)]), GOLD, bulge=2, spec=0.7)
        cv.stroke([(ax-8, 404), (ax, 400), (ax+8, 403)], 1.2, (50, 32, 20), 0.6, blur=0.8)
        cv.part(m_poly([(ax-13+sx*3, 421), (ax+15+sx*6, 421), (ax+15+sx*6, 427), (ax-13+sx*3, 427)]), (34, 24, 18), bulge=2)
    # 몸통: 조끼와 셔츠
    torso = m_poly([(X-34, 122), (X+34, 122), (X+32, 160), (X+27, 212), (X+29, 236), (X-29, 236), (X-27, 212), (X-32, 160)])
    cv.part(torso, VEST, bulge=22, amb=0.38, kd=0.8, tex=0.08, seed=6, **kw)
    shirt = m_poly([(X-12, 118), (X+12, 118), (X+6, 170), (X, 178), (X-6, 170)])
    cv.part(shirt, SHIRT, bulge=8, amb=0.5, kd=0.6, **kw)
    cv.stroke([(X-3, 124), (X-1, 166)], 1.0, (170, 166, 156), 0.6, blur=0.8)
    for by in (186, 199, 212):
        cv.part(m_ell(X+1, by, 2.2, 2.2), GOLD, bulge=2, spec=0.7)
    cv.stroke([(X+1, 178), (X+1, 222)], 1.0, (70, 26, 28), 0.8)
    for sx in (-1, 1):
        cv.stroke([(X+sx*8, 204), (X+sx*20, 203)], 1.4, (70, 26, 28), 0.8)
    # 회중시계 줄
    cv.stroke([(X+2, 199), (X+8, 205), (X+14, 207), (X+20, 204)], 1.2, (240, 200, 100), 1.0, blur=0.2)
    # 허리띠와 주머니
    belt = m_poly([(X-31, 222), (X+31, 222), (X+31, 232), (X-31, 232)])
    cv.part(belt, LEATHER, bulge=4, amb=0.45, spec=0.2, **kw)
    cv.part(m_poly([(X-6, 220), (X+8, 220), (X+8, 234), (X-6, 234)]), GOLD, bulge=3, spec=0.8)
    cv.put(m_poly([(X-2, 224), (X+4, 224), (X+4, 230), (X-2, 230)]), c((60, 40, 24)))
    cv.part(m_poly([(X+12, 228), (X+25, 228), (X+25, 248), (X+12, 248)]), (96, 64, 40), bulge=5, tex=0.1, seed=20, shadow=0.25, **kw)
    cv.part(m_poly([(X+11, 226), (X+26, 226), (X+26, 234), (X+11, 234)]), (120, 82, 50), bulge=3, **kw)
    # 외투 앞자락 (열린 앞섶) + 안감
    lf = m_poly([(X-40, 120), (X-16, 124), (X-26, 230), (X-30, 300), (X-36, 384), (X-76, 378), (X-60, 260), (X-50, 160)])
    rf = m_poly([(X+40, 120), (X+16, 124), (X+26, 230), (X+30, 300), (X+36, 384), (X+76, 378), (X+60, 260), (X+50, 160)])
    cv.part(lf, COAT, bulge=30, amb=0.36, kd=0.85, tex=0.06, seed=7, shadow=0.25, **kw)
    cv.part(rf, COAT, bulge=30, amb=0.32, kd=0.8, tex=0.06, seed=8, shadow=0.25, **kw)
    for sx in (-1, 1):
        lin = m_poly([(X+sx*24, 236), (X+sx*28, 300), (X+sx*34, 382), (X+sx*44, 381), (X+sx*36, 300), (X+sx*30, 236)])
        cv.part(lin, (96, 30, 40), bulge=4, amb=0.4, kd=0.6, tex=0.06, seed=40+sx)
    # 옷주름: 어두운 골과 밝은 등성이를 짝지어
    folds = [[(X-52, 240), (X-48, 300), (X-54, 368)], [(X-40, 262), (X-38, 334), (X-42, 376)], [(X-62, 300), (X-66, 372)],
             [(X+48, 240), (X+52, 312), (X+56, 372)], [(X+38, 276), (X+42, 352)], [(X+64, 310), (X+68, 370)]]
    for p in folds:
        cv.stroke(p, 3.0, (14, 18, 40), 0.5, blur=1.6)
        cv.stroke([(x-2.5, y) for x, y in p], 1.6, (90, 110, 176), 0.3, blur=1.4)
    cv.put(ndi.gaussian_filter(m_poly([(X-80, 330), (X+80, 330), (X+80, 390), (X-80, 390)]), 14*SS)*np.maximum(lf, rf), c((8, 10, 24)), 0.35)
    # 금빛 테두리
    for p in ([(X-16, 124), (X-26, 230), (X-30, 300), (X-36, 384)], [(X-36, 384), (X-76, 378)],
              [(X+16, 124), (X+26, 230), (X+30, 300), (X+36, 384)], [(X+36, 384), (X+76, 378)]):
        cv.stroke(p, 2.6, GOLD, 1.0, blur=0.4)
        cv.stroke(p, 0.8, (255, 230, 150), 0.6, blur=0.2)
    # 뒤로 넘긴 깃
    for sx in (-1, 1):
        lap = m_poly([(X+sx*16, 124), (X+sx*32, 118), (X+sx*36, 150), (X+sx*22, 178)])
        cv.part(lap, (34, 44, 90), bulge=6, amb=0.45, shadow=0.3, **kw)
        cv.stroke([(X+sx*16, 124), (X+sx*22, 178)], 1.6, GOLD, 0.9, blur=0.3)
    # 가방끈 (오른쪽 어깨 → 왼쪽 엉덩이)
    strap = [(X+32, 124), (X-10, 182), (X-50, 240)]
    cv.darken(ndi.gaussian_filter(m_line([(x+2, y+3) for x, y in strap], 7), 2*SS), 0.4)
    cv.stroke(strap, 6, (92, 62, 38), 1.0, blur=0.5)
    cv.stroke(strap, 1.2, (150, 108, 70), 0.7, blur=0.3)
    # 가죽 가방 (왼쪽 엉덩이)
    bag = m_poly([(X-88, 238), (X-46, 234), (X-44, 284), (X-86, 290)])
    cv.part(m_cap(X-78, 244, X-84, 210, 4.2), (222, 208, 172), bulge=4, **kw)            # 두루마리
    cv.put(m_ell(X-84, 209, 4.2, 2.6), c((170, 48, 40)))
    cv.part(m_cap(X-66, 240, X-68, 216, 3.4), (150, 120, 80), bulge=3, **kw)            # 지도 통
    cv.part(bag, (114, 76, 46), bulge=12, amb=0.4, kd=0.78, tex=0.12, seed=9, spec=0.15, shadow=0.35, **kw)
    flap = m_poly([(X-89, 236), (X-45, 232), (X-44, 258), (X-66, 266), (X-88, 262)])
    cv.part(flap, (134, 92, 54), bulge=9, amb=0.45, tex=0.12, seed=10, shadow=0.2, **kw)
    cv.stroke([(X-87, 240), (X-47, 236)], 0.8, (180, 140, 90), 0.6)
    cv.part(m_poly([(X-69, 257), (X-63, 257), (X-63, 270), (X-69, 270)]), GOLD, bulge=2, spec=0.7)
    # ── 팔 ──
    for sx in (-1, 1):
        cv.part(m_ell(X+sx*40, 136, 15, 13), COAT, bulge=12, amb=0.36 if sx < 0 else 0.32, kd=0.85, tex=0.05, seed=60+sx, shadow=0.2, **kw)
    # 왼팔: 아래로 내려 가방 덮개를 짚음
    cv.part(m_cap(X-40, 134, X-54, 194, 13, 11), SLEEVE, bulge=12, amb=0.36, kd=0.85, tex=0.05, seed=11, shadow=0.6, contour=True, **kw)
    cv.part(m_cap(X-54, 194, X-58, 228, 11, 10), SLEEVE, bulge=11, amb=0.36, kd=0.85, tex=0.05, seed=12, shadow=0.3, contour=True, **kw)
    cv.stroke([(X-62, 196), (X-50, 200)], 2.2, (14, 18, 40), 0.55, blur=1.2)
    cv.stroke([(X-48, 150), (X-56, 186)], 1.4, (14, 18, 40), 0.45, blur=1.2)
    cuff = m_poly([(X-71, 222), (X-46, 222), (X-45, 236), (X-71, 236)])
    cv.part(cuff, (52, 66, 124), bulge=5, amb=0.42, shadow=0.25, **kw)
    cv.stroke([(X-71, 223), (X-46, 223)], 1.6, GOLD, 0.95, blur=0.3)
    cv.stroke([(X-71, 235), (X-45, 235)], 1.6, GOLD, 0.95, blur=0.3)
    hand = m_ell(X-58, 245, 9, 9.5)
    cv.part(hand, SKIN, bulge=7, amb=0.45, shadow=0.3, **kw)
    for i in range(4):
        cv.stroke([(X-63+i*3.4, 244), (X-63.5+i*3.4, 253)], 2.6, (214, 162, 126), 1.0, blur=0.3)
        cv.stroke([(X-61.5+i*3.4, 245), (X-62+i*3.4, 252)], 0.6, (150, 98, 76), 0.6, blur=0.2)
    # 오른팔: 팔꿈치를 굽혀 손을 들어 올림
    cv.part(m_cap(X+40, 134, X+62, 194, 13, 11), SLEEVE, bulge=12, amb=0.32, kd=0.8, tex=0.05, seed=13, shadow=0.6, contour=True, **kw)
    cv.part(m_cap(X+62, 194, X+70, 156, 11, 9), SLEEVE, bulge=11, amb=0.32, kd=0.8, tex=0.05, seed=14, shadow=0.3, contour=True, **kw)
    cv.stroke([(X+54, 192), (X+68, 190)], 2.2, (14, 18, 40), 0.55, blur=1.2)
    cuff = m_poly([(X+58, 160), (X+82, 160), (X+82, 147), (X+58, 147)])
    cv.part(cuff, (52, 66, 124), bulge=5, amb=0.42, **kw)
    cv.stroke([(X+58, 148), (X+82, 148)], 1.6, GOLD, 0.95, blur=0.3)
    cv.stroke([(X+58, 159), (X+82, 159)], 1.6, GOLD, 0.95, blur=0.3)
    hk = dict(rim=RIM, rimdir=(0.3, -1), rimw=0.9)
    cv.part(m_ell(X+70, 139, 7.5, 8.5), SKIN, bulge=7, amb=0.5, shadow=0.25, **hk)
    for i in range(3):
        cv.stroke([(X+65+i*3, 136), (X+64.5+i*3, 142)], 2.4, (214, 162, 126), 1.0, blur=0.3)
    cv.part(m_cap(X+76, 134, X+76, 117, 2.8, 2.4), SKIN, bulge=3, amb=0.55, **hk)        # 검지
    cv.part(m_cap(X+66, 137, X+68, 120, 3.0, 2.4), SKIN, bulge=3, amb=0.55, **hk)        # 엄지
    # ── 목·목도리 ──
    cv.part(m_poly([(X-8, 96), (X+8, 96), (X+9, 120), (X-9, 120)]), (200, 150, 116), bulge=6, amb=0.4, **kw)
    scarf = m_ell(X, 120, 26, 11)
    cv.part(scarf, SCARF, bulge=10, amb=0.42, kd=0.8, tex=0.1, seed=15, **kw)
    for p in ([(X-20, 118), (X+20, 120)], [(X-16, 126), (X+18, 127)]):
        cv.stroke(p, 1.8, (150, 80, 20), 0.6, blur=1.0)
    tail = m_poly([(X+12, 122), (X+26, 124), (X+30, 168), (X+24, 196), (X+16, 194), (X+18, 166)])
    cv.part(tail, SCARF, bulge=8, amb=0.42, kd=0.8, tex=0.1, seed=16, **kw)
    cv.stroke([(X+20, 130), (X+22, 190)], 1.6, (150, 80, 20), 0.5, blur=1.0)
    for i in range(5):
        cv.stroke([(X+17+i*2, 194), (X+16+i*2.2, 200)], 1.2, (200, 120, 36), 0.9, blur=0.3)
    # ── 머리 ── (몸에 비해 작아 보여 턱을 기준으로 키움)
    global XF
    XF = (X, 106, 1.16)
    # 뒤로 묶은 머리 (목 뒤로 흘러내림)
    cv.part(m_cap(X-12, 76, X-20, 120, 9, 4), HAIR, bulge=6, amb=0.45, kd=0.7, tex=0.12, seed=17, **kw)
    # 얼굴
    face = m_poly([(X-17, 66), (X+17, 66), (X+17, 86), (X+11, 100), (X+4, 106), (X-4, 106), (X-11, 100), (X-17, 86)])
    face = np.maximum(face, m_ell(X, 76, 17, 14))
    cv.part(face, SKIN, bulge=10, amb=0.62, kd=0.62, tex=0.03, seed=18, rim=RIM, rimdir=(1, -0.2), rimw=0.4)
    # 귀
    cv.part(m_ell(X+17, 84, 3.5, 6), (210, 158, 124), bulge=3, amb=0.45, **kw)
    # 볼 그늘·코·입
    cv.put(ndi.gaussian_filter(m_ell(X-12, 92, 6, 8), 2*SS), c((170, 110, 86)), 0.35)
    cv.stroke([(X+1, 82), (X+3, 92), (X, 94)], 1.4, (168, 112, 86), 0.8, blur=0.5)
    cv.put(ndi.gaussian_filter(m_ell(X+6, 100, 9, 6), 2.5*SS)*face, c((150, 96, 76)), 0.3)
    cv.stroke([(X-5, 99), (X, 99.6), (X+5, 99)], 1.4, (140, 76, 64), 0.85, blur=0.4)
    cv.put(ndi.gaussian_filter(m_ell(X, 101, 3.5, 1.2), 0.8*SS), c((196, 128, 112)), 0.5)
    cv.put(ndi.gaussian_filter(m_ell(X, 102, 4, 1.5), SS), c((236, 190, 156)), 0.5)
    # 눈과 눈썹
    for ex in (X-7, X+7):
        cv.put(m_ell(ex, 84, 3.6, 1.8), c((240, 236, 230)))
        cv.put(m_ell(ex+0.5, 84, 1.8, 1.8), c((60, 130, 150)))
        cv.put(m_ell(ex+0.5, 84, 0.8, 0.9), c((20, 20, 26)))
        cv.stroke([(ex-4, 82.4), (ex, 81.5), (ex+4, 82.4)], 1.2, (90, 60, 50), 0.9, blur=0.3)
        cv.stroke([(ex-5, 78), (ex, 76.5), (ex+5, 77.5)], 2.0, (150, 150, 170), 0.95, blur=0.4)
    # 머리카락: 정수리, 옆머리, 이마로 흘러내린 앞머리
    top = m_ell(X-1, 66, 21, 15)
    side = np.maximum(m_poly([(X-21, 64), (X-14, 66), (X-15, 96), (X-21, 92)]), m_poly([(X+21, 64), (X+15, 68), (X+16, 84), (X+20, 80)]))
    hair = np.clip(np.maximum(top, side) - np.clip(face*(np.mgrid[0:H, 0:W][0] > tf(X, 72)[1]*SS), 0, 1), 0, 1)
    cv.part(hair, HAIR, bulge=9, amb=0.5, kd=0.7, spec=0.35, shin=14, tex=0.14, seed=19, rim=RIM, rimdir=(1, -0.4), rimw=0.6)
    for p in ([(X-10, 58), (X-14, 70), (X-14, 78)], [(X-2, 56), (X-4, 66)], [(X+8, 58), (X+12, 68), (X+14, 76)], [(X-16, 62), (X-18, 74)]):
        cv.stroke(p, 1.2, (120, 120, 146), 0.7, blur=0.5)
    for p in ([(X-6, 56), (X-8, 64)], [(X+4, 55), (X+6, 63)]):
        cv.stroke(p, 1.2, (240, 242, 252), 0.7, blur=0.5)
    # 이마 위에 올려 쓴 고글
    cv.stroke([(X-21, 70), (X-10, 67), (X+10, 67), (X+21, 70)], 4.5, (70, 46, 30), 1.0, blur=0.4)
    for gx in (X-8, X+8):
        cv.part(m_ell(gx, 66, 7.5, 6.5), (170, 130, 60), bulge=4, spec=0.7, shin=10)
        lens = m_ell(gx, 66, 5, 4.2)
        cv.part(lens, (70, 170, 190), bulge=5, amb=0.7, kd=0.4, spec=1.0, shin=30)
        cv.put(ndi.gaussian_filter(m_ell(gx-2, 64.5, 1.6, 1.0), 0.6*SS), c((240, 255, 255)), 0.9)
    XF = None
    # ── 반지 ──
    ring = np.clip(m_ell(X+72, 111, 6, 6) - m_ell(X+72, 111, 3.6, 3.6), 0, 1)
    cv.part(ring, (220, 230, 245), bulge=2, amb=0.8, spec=1.0, shin=8)
    cv.put(m_ell(X+72, 105, 2.6, 2.6), c((200, 250, 255)))

def ground_shadow(cv):
    sh = ndi.gaussian_filter(m_ell(X, 424, 70, 8), 4*SS)
    cv.darken(sh, 0.55)

def grade(img):
    yy, xx = np.mgrid[0:H, 0:W]/SS
    # 반지에서 퍼지는 청록빛
    d = np.hypot(xx-(X+72), yy-110)
    img = img + c((80, 200, 255))[None, None, :]*(np.exp(-(d/60)**2)*0.3 + np.exp(-(d/10)**2)*0.4)[..., None]
    # 등불의 따뜻한 빛이 인물 가장자리까지 번짐
    for lx in (262, 538):
        d2 = np.hypot(xx-lx, yy-170)
        img = img + c((255, 150, 70))[None, None, :]*(np.exp(-(d2/150)**2)*0.16)[..., None]
    # 가장자리 어둡게
    v = np.hypot((xx-400)/460, (yy-225)/300)
    img = img*np.clip(1.25 - v*0.9, 0.35, 1)[..., None]
    # 떠다니는 먼지
    r = random.Random(4)
    for i in range(90):
        x, y = r.uniform(250, 560), r.uniform(40, 400)
        rad = r.uniform(0.5, 1.6)
        img = img + c((170, 230, 255))[None, None, :]*np.exp(-((xx-x)**2 + (yy-y)**2)/(rad**2))[..., None]*r.uniform(0.15, 0.5)
    # 약간 따뜻하게·대비
    # 붓결: 비스듬히 번진 잡음
    nz = np.random.default_rng(5).standard_normal((H, W)).astype(np.float32)
    k = np.zeros((9, 9), np.float32); np.fill_diagonal(k, 1/9)
    nz = cv2.filter2D(nz, -1, k)
    img = img*(1 + 0.05*nz[..., None])
    img = np.clip(img, 0, 1)
    img = img**0.95
    return img

def quantize(img, k=56, region=None, dither=10):
    if region is None: region = np.ones(img.shape[:2], bool)
    px = (np.clip(img[region], 0, 1)*255).astype(np.float32).reshape(-1, 3)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, lab, cen = cv2.kmeans(px, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    yy, xx = np.mgrid[0:H, 0:W]
    d = (img*255 + ((BAYER4[yy % 4, xx % 4] - 0.47)*dither)[..., None])[region]
    dist = ((d.reshape(-1, 1, 3) - cen[None, :, :])**2).sum(2)
    out = img.copy()
    out[region] = cen[dist.argmin(1)]/255.0
    return out

if __name__ == '__main__':
    bg, relics = background()
    cv = Canvas(bg)
    ground_shadow(cv)
    bg0 = cv.img.copy()
    cv.track = True
    figure(cv)
    cv.track = False
    fig = cv.fig
    # 역광: 인물 실루엣 가장자리에만 푸른 테두리빛
    img0 = cv.img
    rc = c((150, 230, 255))
    def nb(dx, dy): return ~np.roll(np.roll(fig, -dy, 0), -dx, 1)
    right1 = fig & nb(1, 0); right2 = fig & nb(2, 0) & ~right1
    left1 = fig & nb(-1, 0); top1 = fig & nb(0, -1)
    for m_, k_ in ((right2, 0.3), (left1, 0.28), (top1, 0.4), (right1, 0.62)):
        img0 = np.where(m_[..., None], img0*(1-k_) + rc*k_, img0)
    cv.img = img0
    img = grade(cv.img)
    # 인물 바깥 테두리 한 칸
    ring = ndi.binary_dilation(fig) & ~fig
    img = np.where(ring[..., None], c((12, 10, 22))[None, None, :], img)
    img = quantize(img, 64, ~fig, 10)
    img = quantize(img, 72, fig, 4)
    # 반지를 쥔 손은 직접 찍음
    bgq = quantize(grade(bg0), 64, None, 10)
    img[40:74, 226:246] = bgq[40:74, 226:246]
    HAND = [
        "....cGc.....",
        "...cgGgc....",
        "....KgK.....",
        "...KRWRK....",
        "..KR...rK...",
        "..KW...rK...",
        "..KRr.rrK...",
        "...KSrrK....",
        "..KLSKKSK...",
        "..KLSK.KSK..",
        ".KLLSK.KLSK.",
        ".KLSSK.KLSK.",
        ".KLSSKKKLSK.",
        ".KLLSSSSLSK.",
        ".KLLLSSSSSK.",
        ".KSLLLSSSsK.",
        ".KSLLLSSSsK.",
        ".KsSSSSSssK.",
        "..KsssssssK.",
    ]
    PAL = {'K': (20, 16, 28), 's': (150, 96, 74), 'S': (206, 150, 114), 'L': (240, 196, 158),
           'r': (110, 130, 170), 'R': (200, 216, 236), 'W': (250, 255, 255), 'g': (80, 210, 250), 'G': (210, 252, 255),
           'c': (120, 200, 235)}
    x0, y0 = 230, 74 - len(HAND)
    for j, row in enumerate(HAND):
        for i, ch in enumerate(row):
            if ch in PAL: img[y0+j, x0+i] = c(PAL[ch])
    for (gx, gy) in ((x0+1, y0+2), (x0+9, y0+1), (x0+10, y0+5), (x0, y0+6), (x0+6, y0-2), (x0+3, y0-1), (x0+11, y0+3)):
        img[gy, gx] = c((150, 225, 250))
    out = (np.clip(img, 0, 1)*255).astype(np.uint8)
    cv2.imwrite('pix_small.png', cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    big = cv2.resize(out, (800, 450), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite('pix.png', cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
