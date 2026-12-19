# 운명의 룰렛 2판 그림 (12-20): 모두 게임 안 크기의 3배로 그려 1/3로 줄여 그림
#  - interfaces/roulette_wheel.png 288x288 : 돌아가는 판 (칸 색 방사 그러데이션·금 칸막이·핀·벡터 아이콘)
#  - interfaces/roulette_blur.png  288x288 : 빨리 돌 때 겹쳐 그리는 회전 흐림판
#  - interfaces/roulette_rim.png   336x336 : 멈춰 있는 마호가니 테두리(전구 자리 24개) + 판 위 유리 광택은 parts
#  - interfaces/roulette_parts.png : 전구(꺼짐/켜짐)·빛무리·바늘·가운데 덮개·유리 광택·당첨 칸 빛(보통/잭팟)·카지노 단추·결과 띠
# 칸 차례·너비는 RouletteSpins.Sector와, parts 좌표는 WndRoulette 상수와 맞출 것
# 실행: python3 roulette2.py [write]
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
OUT = '/home/claude/work/roulette/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

JACK_W = 18.0
NORMAL_W = (360.0 - JACK_W) / 7
SECTORS = [('power', '#d8343c'), ('swift', '#1ea8b4'), ('guard', '#3a62d4'), ('focus', '#3caa48'),
           ('dodge', '#8444c4'), ('crit', '#ec8418'), ('leech', '#d43c8c'), ('jackpot', '#f2c23a')]
def width(i): return JACK_W if i == 7 else NORMAL_W
def start(i): return i * NORMAL_W

OUTLINE = (42, 24, 20, 255)
WHITE = (255, 250, 238, 255)

# ---------- 벡터 아이콘 (위를 향해 그림, 96x96, 4배로 그려 줄임) ----------
def icon(name):
    S = 4; N = 96 * S
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    def poly(pts, fill=WHITE, ol=OUTLINE, w=5):
        d.polygon(P(pts), fill=fill)
        d.line(P(pts + [pts[0]]), fill=ol, width=w * S, joint='curve')
        d.polygon(P(pts), fill=fill)
    def outline_poly(pts, fill=WHITE, w=6):
        # 굵은 바깥선 먼저, 그 위에 채움
        d.line(P(pts + [pts[0], pts[1]]), fill=OUTLINE, width=w * 2 * S, joint='curve')
        d.polygon(P(pts), fill=OUTLINE)
        d.polygon(P(pts), fill=fill)
    def ell(cx, cy, r, fill=WHITE, w=6):
        d.ellipse([(cx - r - w) * S, (cy - r - w) * S, (cx + r + w) * S, (cy + r + w) * S], fill=OUTLINE)
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill)
    if name == 'power':      # 칼
        outline_poly([(48, 6), (56, 18), (56, 58), (40, 58), (40, 18)])
        d.line(P([(48, 14), (48, 56)]), fill=(200, 196, 186, 255), width=3 * S)
        outline_poly([(26, 58), (70, 58), (70, 66), (26, 66)], fill=(255, 214, 90, 255))
        outline_poly([(43, 66), (53, 66), (53, 82), (43, 82)], fill=(150, 90, 50, 255))
        ell(48, 86, 6, fill=(255, 214, 90, 255), w=5)
    elif name == 'swift':    # 겹 화살
        for oy in (0, 26):
            outline_poly([(48, 10 + oy), (80, 40 + oy), (66, 40 + oy), (48, 24 + oy), (30, 40 + oy), (16, 40 + oy)])
    elif name == 'guard':    # 방패
        outline_poly([(18, 14), (78, 14), (78, 46), (66, 70), (48, 86), (30, 70), (18, 46)])
        outline_poly([(30, 24), (66, 24), (66, 46), (57, 64), (48, 72), (39, 64), (30, 46)], fill=(120, 150, 230, 255), w=3)
        d.rectangle([44 * S, 28 * S, 52 * S, 66 * S], fill=WHITE)
        d.rectangle([34 * S, 40 * S, 62 * S, 48 * S], fill=WHITE)
    elif name == 'focus':    # 조준점
        d.ellipse([12 * S, 12 * S, 84 * S, 84 * S], fill=OUTLINE)
        d.ellipse([18 * S, 18 * S, 78 * S, 78 * S], fill=WHITE)
        d.ellipse([26 * S, 26 * S, 70 * S, 70 * S], fill=OUTLINE)
        d.ellipse([31 * S, 31 * S, 65 * S, 65 * S], fill=(0, 0, 0, 0))
        for (x0, y0, x1, y1) in [(43, 4, 53, 34), (43, 62, 53, 92), (4, 43, 34, 53), (62, 43, 92, 53)]:
            d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=OUTLINE)
            d.rectangle([(x0 + 3) * S, (y0 + 3) * S, (x1 - 3) * S, (y1 - 3) * S], fill=WHITE)
        ell(48, 48, 6, fill=(255, 90, 90, 255), w=4)
    elif name == 'dodge':    # 깃털
        pts = [(70, 8), (78, 20), (72, 44), (54, 66), (30, 80), (20, 84), (24, 74), (34, 52), (50, 28)]
        outline_poly(pts)
        d.line(P([(74, 14), (22, 82)]), fill=OUTLINE, width=4 * S)
        for t in (0.3, 0.5, 0.7):
            x = 74 + (22 - 74) * t; y = 14 + (82 - 14) * t
            d.line(P([(x, y), (x + 12, y + 4)]), fill=OUTLINE, width=3 * S)
        d.line(P([(22, 82), (12, 92)]), fill=OUTLINE, width=6 * S)
    elif name == 'crit':     # 여덟 갈래 별
        pts = []
        for k in range(16):
            r = 42 if k % 2 == 0 else (18 if k % 4 == 1 or k % 4 == 3 else 18)
            if k % 4 == 2: r = 28
            a = math.radians(k * 22.5 - 90)
            pts.append((48 + r * math.cos(a), 48 + r * math.sin(a)))
        outline_poly(pts)
        ell(48, 48, 9, fill=(255, 220, 120, 255), w=0)
    elif name == 'leech':    # 핏방울
        pts = [(48, 6)]
        for k in range(0, 181, 10):
            a = math.radians(k)
            pts.append((48 + 28 * math.cos(a), 60 + 28 * math.sin(a)))
        pts = [(48, 6)] + [(48 + 28 * math.cos(math.radians(k)), 60 + 26 * math.sin(math.radians(k))) for k in range(-20, 201, 10)]
        outline_poly(pts)
        d.ellipse([34 * S, 54 * S, 44 * S, 70 * S], fill=(255, 200, 220, 255))
    elif name == 'jackpot':  # 7
        pts = [(20, 10), (78, 10), (78, 24), (52, 88), (34, 88), (60, 26), (20, 26)]
        outline_poly(pts, fill=(214, 30, 44, 255))
        d.line(P([(24, 16), (70, 16)]), fill=(255, 150, 150, 255), width=3 * S)
    return im.resize((96, 96), Image.LANCZOS)

def paste_rot(canvas, ic, cx, cy, ang, size):
    """ic를 size 크기로, 시계 방향 ang도 돌려 (cx,cy)에 가운데 맞춰 붙임"""
    big = ic.resize((size * 2, size * 2), Image.LANCZOS)
    r = big.rotate(-ang, resample=Image.BICUBIC, expand=True)
    r = r.resize((r.width // 2, r.height // 2), Image.LANCZOS)
    canvas.alpha_composite(r, (int(round(cx - r.width / 2)), int(round(cy - r.height / 2))))

# ---------- 판 ----------
def wheel():
    SS = 3
    N = 288 * SS
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = (xx - N / 2) / SS; dy = (yy - N / 2) / SS
    r = np.hypot(dx, dy)
    th = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360
    sec = np.zeros(th.shape, np.int32)
    for i in range(8):
        sec[th >= start(i)] = i
    base = np.array([hexc(c)[:3] for _, c in SECTORS], np.float32)
    col = base[sec]
    # 방사 그러데이션: 가운데 어둡게, 바깥 밝게
    t = np.clip((r - 30) / 100, 0, 1)[..., None]
    col = col * (0.62 + 0.5 * t)
    # 칸 가운데 볼록한 느낌 (가장자리 쪽 어둡게)
    rel = np.zeros_like(th)
    for i in range(8):
        c = start(i) + width(i) / 2
        dd = np.abs(((th - c + 180) % 360) - 180) / (width(i) / 2)
        rel = np.where(sec == i, dd, rel)
    col = col * (1.06 - 0.22 * rel[..., None] ** 2)
    img = np.zeros((N, N, 4), np.float32)
    img[..., :3] = col; img[..., 3] = 255
    # 바깥 주머니 띠 (어두운 칸 색) 132~141
    band = (r > 131) & (r <= 141.5)
    img[band, :3] = col[band] * 0.42
    # 칸막이 (금 3px + 어두운 가장자리)
    gold = np.array(hexc('#f6cc56')[:3], np.float32); goldd = np.array(hexc('#8a5c14')[:3], np.float32)
    for i in range(8):
        s0 = start(i)
        arc = np.abs(((th - s0 + 180) % 360) - 180) * np.pi / 180 * r
        m = (r > 27) & (r < 141.5)
        img[m & (arc < 1.4), :3] = gold
        e = m & (arc >= 1.4) & (arc < 2.6)
        img[e, :3] = img[e, :3] * 0.35 + goldd * 0.65
    # 금 고리: 안쪽 27~31, 띠 경계 130~132
    for r0, r1 in ((26.5, 31), (129.8, 132.2)):
        m = (r > r0) & (r < r1)
        sh = np.clip((r - r0) / (r1 - r0), 0, 1)
        img[m, :3] = (gold * (1 - sh[m, None] * 0.5) + goldd * sh[m, None] * 0.5)
    # 가운데 (덮개 아래) 진한 나무
    img[r <= 26.5, :3] = np.array(hexc('#4a2010')[:3], np.float32)
    # 바깥 가장자리 부드럽게
    img[r > 142.5, 3] = 0
    e = (r > 141.5) & (r <= 142.5)
    img[e, 3] = 255 * (142.5 - r[e])
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA').resize((288, 288), Image.LANCZOS)
    # 핀: 칸막이 끝마다 금 단추
    d = ImageDraw.Draw(im)
    for i in range(8):
        a = math.radians(start(i))
        px, py = 144 + 136 * math.sin(a), 144 - 136 * math.cos(a)
        d.ellipse([px - 4.5, py - 4.5, px + 4.5, py + 4.5], fill=hexc('#3a2208'))
        d.ellipse([px - 3.5, py - 3.5, px + 3.5, py + 3.5], fill=hexc('#f6cc56'))
        d.ellipse([px - 2.2, py - 2.8, px + 0.2, py - 0.6], fill=hexc('#fff6c8'))
    # 주머니 띠의 작은 금 점 (칸 가운데)
    for i in range(7):
        a = math.radians(start(i) + width(i) / 2)
        px, py = 144 + 136 * math.sin(a), 144 - 136 * math.cos(a)
        d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=hexc('#f6cc56'))
    # 아이콘
    for i, (name, _) in enumerate(SECTORS):
        ic = icon(name)
        if i == 7:
            c = start(i) + width(i) / 2
            # 잭팟 칸: 반짝이 두 개 + 큰 7
            dd = ImageDraw.Draw(im)
            for rr, sz in ((72, 3.2), (52, 2.4)):
                x, y = 144 + rr * math.sin(math.radians(c)), 144 - rr * math.cos(math.radians(c))
                dd.polygon([(x, y - sz * 2), (x + sz * 0.6, y - sz * 0.6), (x + sz * 2, y), (x + sz * 0.6, y + sz * 0.6),
                            (x, y + sz * 2), (x - sz * 0.6, y + sz * 0.6), (x - sz * 2, y), (x - sz * 0.6, y - sz * 0.6)], fill=hexc('#fffbe0'))
            paste_rot(im, ic, 144 + 104 * math.sin(math.radians(c)), 144 - 104 * math.cos(math.radians(c)), c, 32)
        else:
            c = start(i) + width(i) / 2
            paste_rot(im, ic, 144 + 88 * math.sin(math.radians(c)), 144 - 88 * math.cos(math.radians(c)), c, 40)
    return im

def blur(w):
    a = np.array(w).astype(np.float32)
    acc = np.zeros_like(a)
    n = 24
    for k in range(n):
        ang = (k - n / 2) * 1.6
        acc += np.array(w.rotate(ang, resample=Image.BICUBIC)).astype(np.float32)
    return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8), 'RGBA')

BULBS = 24

def rim():
    S = 336; c = S / 2
    SS = 3; N = S * SS
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = (xx - N / 2) / SS; dy = (yy - N / 2) / SS
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    img = np.zeros((N, N, 4), np.float32)
    rng = np.random.default_rng(3)
    grain = (np.sin(ang * 40 + r * 0.9) * 0.5 + np.sin(r * 2.3 + ang * 7) * 0.5)
    wood = np.array(hexc('#6e2a16')[:3], np.float32); woodl = np.array(hexc('#9a4422')[:3], np.float32); woodd = np.array(hexc('#3c140a')[:3], np.float32)
    gold = np.array(hexc('#f6cc56')[:3], np.float32); goldd = np.array(hexc('#8a5c14')[:3], np.float32); goldl = np.array(hexc('#fff2b0')[:3], np.float32)
    light = -np.cos(ang + math.pi * 0.75)        # 왼쪽 위에서 빛
    m = (r >= 140) & (r <= 167)
    t = (np.clip(grain, -1, 1) * 0.5 + 0.5)
    wc = wood * (1 - t[..., None] * 0.3) + woodl * (t[..., None] * 0.3)
    wc = wc * (0.85 + 0.25 * light[..., None])
    img[m, :3] = wc[m]; img[m, 3] = 255
    # 바깥 금 테 162~167, 안쪽 금 테 140~145.5
    for r0, r1 in ((161.5, 167.5), (140, 145.5)):
        mm = (r >= r0) & (r <= r1)
        sh = np.clip((r - r0) / (r1 - r0), 0, 1)
        bev = np.where((light > 0)[..., None], goldl * 0.6 + gold * 0.4, gold)
        gc = bev * (1 - sh[..., None]) + goldd * sh[..., None] if r0 > 150 else goldd * (1 - sh[..., None]) + bev * sh[..., None]
        img[mm, :3] = gc[mm]; img[mm, 3] = 255
    # 가장 바깥 어두운 선
    mm = (r > 167.5) & (r <= 168.5); img[mm, :3] = woodd; img[mm, 3] = 255 * np.clip(168.5 - r[mm], 0, 1)
    mm = (r >= 139) & (r < 140); img[mm, :3] = woodd * 0.6; img[mm, 3] = 255
    # 전구 자리 (어두운 오목)
    for k in range(BULBS):
        a = math.radians(k * 360 / BULBS)
        bx, by = 155 * math.sin(a), -155 * math.cos(a)
        dd = np.hypot(dx - bx, dy - by)
        sock = dd < 7.5
        img[sock, :3] = woodd * 0.8 + goldd * 0.2
        ring = (dd >= 7.5) & (dd < 8.6)
        img[ring, :3] = gold
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA').resize((S, S), Image.LANCZOS)
    return im

def radial(size, stops):
    """stops: [(반지름비, (r,g,b,a)), ...] 바깥으로"""
    N = size
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    rr = np.hypot(xx - N / 2, yy - N / 2) / (N / 2)
    out = np.zeros((N, N, 4), np.float32)
    for i in range(len(stops) - 1):
        r0, c0 = stops[i]; r1, c1 = stops[i + 1]
        m = (rr >= r0) & (rr < r1)
        t = ((rr - r0) / (r1 - r0))[..., None]
        out[m] = (np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t)[m]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')

def bulb(on):
    S = 4; N = 18 * S
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on:
        d.ellipse([1 * S, 1 * S, 17 * S, 17 * S], fill=hexc('#b8700c'))
        d.ellipse([2.5 * S, 2.5 * S, 15.5 * S, 15.5 * S], fill=hexc('#ffd440'))
        d.ellipse([4.5 * S, 4.5 * S, 13.5 * S, 13.5 * S], fill=hexc('#fff3a8'))
        d.ellipse([5 * S, 4 * S, 9 * S, 8 * S], fill=hexc('#ffffff'))
    else:
        d.ellipse([1 * S, 1 * S, 17 * S, 17 * S], fill=hexc('#2a1606'))
        d.ellipse([2.5 * S, 2.5 * S, 15.5 * S, 15.5 * S], fill=hexc('#7a4a14'))
        d.ellipse([5 * S, 5 * S, 13 * S, 13 * S], fill=hexc('#9a6420'))
        d.ellipse([5 * S, 4 * S, 8.5 * S, 7.5 * S], fill=hexc('#d8a860'))
    return im.resize((18, 18), Image.LANCZOS)

def glow():
    return radial(42, [(0, (255, 236, 140, 200)), (0.3, (255, 210, 80, 120)), (1.0, (255, 180, 40, 0)), (1.01, (0, 0, 0, 0))])

def pointer():
    S = 4; W, H = 48, 66
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    outer = [(24, 64), (6, 26), (8, 14), (16, 6), (24, 4), (32, 6), (40, 14), (42, 26)]
    d.polygon(P(outer), fill=hexc('#3a2006'))
    inner = [(24, 58), (10, 26), (12, 16), (18, 10), (24, 8), (30, 10), (36, 16), (38, 26)]
    d.polygon(P(inner), fill=hexc('#e8b838'))
    d.polygon(P([(24, 58), (24, 8), (30, 10), (36, 16), (38, 26)]), fill=hexc('#b8841c'))
    d.polygon(P([(14, 24), (18, 14), (22, 12), (20, 26), (24, 50)]), fill=hexc('#fff0a0'))
    d.ellipse([15 * S, 13 * S, 33 * S, 31 * S], fill=hexc('#3a2006'))
    d.ellipse([17 * S, 15 * S, 31 * S, 29 * S], fill=hexc('#c81c2c'))
    d.ellipse([19 * S, 17 * S, 27 * S, 24 * S], fill=hexc('#ff6a70'))
    d.ellipse([20 * S, 17.5 * S, 23.5 * S, 21 * S], fill=hexc('#ffffff'))
    return im.resize((W, H), Image.LANCZOS)

def hub():
    S = 4; N = 96
    im = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def C(r, col, ox=0, oy=0): d.ellipse([(48 - r + ox) * S, (48 - r + oy) * S, (48 + r + ox) * S, (48 + r + oy) * S], fill=hexc(col))
    C(47, '#2a1606'); C(45, '#8a5c14'); C(43, '#f6cc56'); C(40, '#b8841c'); C(36, '#f0c048')
    for k in range(12):
        a = math.radians(k * 30)
        x, y = 48 + 31 * math.sin(a), 48 - 31 * math.cos(a)
        d.ellipse([(x - 3) * S, (y - 3) * S, (x + 3) * S, (y + 3) * S], fill=hexc('#8a5c14'))
        d.ellipse([(x - 2) * S, (y - 2.4) * S, (x + 1) * S, (y + 0.4) * S], fill=hexc('#fff2b0'))
    C(24, '#2a1606'); C(22, '#9a1420'); C(19, '#d8283a'); C(11, '#ff5a64', -5, -5); C(5, '#ffd0d4', -9, -9)
    out = im.resize((N, N), Image.LANCZOS)
    # 위 왼쪽 광택
    gl = radial(96, [(0, (255, 255, 255, 60)), (1, (255, 255, 255, 0)), (1.01, (0, 0, 0, 0))])
    out.alpha_composite(gl.crop((0, 0, 96, 96)).resize((60, 60)), (8, 6))
    return out

def gloss():
    N = 288
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = xx - N / 2; dy = yy - N / 2
    r = np.hypot(dx, dy) / 142
    a = np.zeros((N, N), np.float32)
    # 위 왼쪽 초승달 광택 + 바깥 가장자리 그늘
    k = (-(dx * 0.6 + dy * 0.8)) / 142
    a += np.clip((k - 0.25) * 1.2, 0, 1) * 70 * (r < 0.98)
    out = np.zeros((N, N, 4), np.float32)
    out[..., :3] = 255
    out[..., 3] = a
    sh = (r > 0.82) & (r < 1.0)
    out[sh, :3] = 0
    out[sh, 3] = np.clip((r[sh] - 0.82) / 0.18, 0, 1) * 70
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')

def wedge(w):
    N = 288
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = xx - N / 2; dy = yy - N / 2
    r = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dx, -dy))
    inside = (np.abs(th) <= w / 2) & (r > 30) & (r < 141)
    edge = np.clip(1 - (np.abs(th) - (w / 2 - 2.5)) / 2.5, 0, 1)
    out = np.zeros((N, N, 4), np.float32)
    out[..., :3] = (255, 250, 210)
    a = np.where(inside, 90 + 110 * (1 - edge), 0)
    rim_ = inside & ((np.abs(th) > w / 2 - 1.6) | (r > 138) | (r < 33))
    a = np.where(rim_, 255, a)
    out[..., 3] = a
    return Image.fromarray(out.astype(np.uint8), 'RGBA')

def casino_button(pressed=False):
    W, H = 30, 24
    S = 4
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W * S - 1, H * S - 1], radius=6 * S, fill=hexc('#2a0c08'))
    d.rounded_rectangle([1 * S, 1 * S, (W - 1) * S - 1, (H - 1) * S - 1], radius=5 * S, fill=hexc('#f0c048'))
    d.rounded_rectangle([2.5 * S, 2.5 * S, (W - 2.5) * S - 1, (H - 2.5) * S - 1], radius=4 * S, fill=hexc('#7a1018'))
    top = '#b8202c' if not pressed else '#8a1420'
    d.rounded_rectangle([3.5 * S, 3.5 * S, (W - 3.5) * S - 1, (H - 3.5) * S - 1], radius=3 * S, fill=hexc(top))
    d.rounded_rectangle([3.5 * S, (H / 2) * S, (W - 3.5) * S - 1, (H - 3.5) * S - 1], radius=3 * S, fill=hexc('#9a1824' if not pressed else '#701018'))
    if not pressed:
        d.rounded_rectangle([5 * S, 4.5 * S, (W - 5) * S - 1, 7 * S], radius=1 * S, fill=hexc('#e8606a'))
    return im.resize((W, H), Image.LANCZOS)

def ribbon():
    W, H = 48, 24
    S = 4
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 2 * S), (W * S, 2 * S), (W * S - 6 * S, H * S / 2), (W * S, H * S - 2 * S), (0, H * S - 2 * S), (6 * S, H * S / 2)], fill=hexc('#3a0a10'))
    d.rectangle([3 * S, 3.5 * S, W * S - 3 * S, H * S - 3.5 * S], fill=hexc('#f0c048'))
    d.rectangle([4 * S, 5 * S, W * S - 4 * S, H * S - 5 * S], fill=hexc('#1c0c14'))
    return im.resize((W, H), Image.LANCZOS)

def parts():
    sh = Image.new('RGBA', (512, 320), (0, 0, 0, 0))
    sh.alpha_composite(bulb(False), (0, 0))      # 전구 꺼짐 18x18
    sh.alpha_composite(bulb(True), (18, 0))      # 전구 켜짐
    sh.alpha_composite(glow(), (36, 0))          # 빛무리 42x42
    sh.alpha_composite(pointer(), (78, 0))       # 바늘 48x66 (끝이 아래, 회전 중심은 위 가운데 24,10)
    sh.alpha_composite(hub(), (126, 0))          # 덮개 96x96
    sh.alpha_composite(casino_button(False), (222, 0))   # 단추 30x24 (나인패치 여백 7)
    sh.alpha_composite(casino_button(True), (252, 0))
    sh.alpha_composite(ribbon(), (282, 0))       # 결과 띠 48x24 (나인패치 여백 8)
    sh.alpha_composite(gloss(), (0, 0 + 30) if False else (224, 30))   # 유리 광택 288x288
    return sh

def wedges():
    sh = Image.new('RGBA', (576, 288), (0, 0, 0, 0))
    sh.alpha_composite(wedge(NORMAL_W), (0, 0))
    sh.alpha_composite(wedge(JACK_W), (288, 0))
    return sh

def action_icon():
    # hero_icons 103: 갑옷 기술·버튼 아이콘 (16x16 손도트, 판 색 그대로)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    cx, cy, R = 8, 8.5, 6.8
    for y in range(16):
        for x in range(16):
            ddx, ddy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(ddx, ddy)
            if d > R + 0.9: continue
            if d > R - 0.2: px[x, y] = hexc('#3a2006'); continue
            if d > R - 1.3: px[x, y] = hexc('#f6cc56') if ddx + ddy < 2 else hexc('#b8841c'); continue
            if d < 1.6: px[x, y] = hexc('#d8283a'); continue
            if d < 2.4: px[x, y] = hexc('#f0c048'); continue
            a = (math.degrees(math.atan2(ddx, -ddy)) + 360) % 360
            k = 0
            for i in range(8):
                if a >= start(i): k = i
            c = hexc(SECTORS[k][1])
            if d < R - 3.5: c = tuple(int(v * 0.8) for v in c[:3]) + (255,)
            px[x, y] = c
    for (x, y, col) in [(7, 0, '#3a2006'), (8, 0, '#3a2006'), (6, 0, '#3a2006'), (9, 0, '#3a2006'),
                        (7, 1, '#f0c048'), (8, 1, '#c81c2c'), (6, 1, '#3a2006'), (9, 1, '#3a2006'),
                        (7, 2, '#f0c048'), (8, 2, '#b8841c'), (7, 3, '#3a2006'), (8, 3, '#3a2006')]:
        px[x, y] = hexc(col)
    return im

if __name__ == '__main__':
    w = wheel(); b = blur(w); rm = rim(); pa = parts(); we = wedges()
    # 확인 그림: 게임 안 크기 x3 (= 텍스처 크기)
    pv = Image.new('RGBA', (336 * 2 + 30, 336 + 20), (30, 22, 30, 255))
    for k, (ang, wb) in enumerate(((10, 0.0), (130, 0.8))):
        cv = Image.new('RGBA', (336, 336), (0, 0, 0, 0))
        ww = w.rotate(-ang, resample=Image.BICUBIC)
        if wb > 0:
            bb = b.rotate(-ang, resample=Image.BICUBIC)
            ww = Image.blend(ww, bb, wb)
        cv.alpha_composite(ww, (24, 24))
        if k == 0:
            wg = we.crop((0, 0, 288, 288)).rotate(-(ang + 2 * NORMAL_W + NORMAL_W / 2 - 0), resample=Image.BICUBIC)
        cv.alpha_composite(pa.crop((224, 30, 512, 318)), (24, 24))
        cv.alpha_composite(rm, (0, 0))
        for i in range(BULBS):
            a = math.radians(i * 360 / BULBS)
            x, y = 168 + 155 * math.sin(a), 168 - 155 * math.cos(a)
            on = (i % 3 == k)
            if on: cv.alpha_composite(pa.crop((36, 0, 78, 42)), (int(x - 21), int(y - 21)))
            cv.alpha_composite(pa.crop((18 if on else 0, 0, 36 if on else 18, 18)), (int(x - 9), int(y - 9)))
        cv.alpha_composite(pa.crop((126, 0, 222, 96)), (120, 120))
        cv.alpha_composite(pa.crop((78, 0, 126, 66)), (144, -4))
        pv.alpha_composite(cv, (10 + k * 346, 10))
    pv.save(OUT + 'roulette2_pv.png')
    pa.save(OUT + 'parts_pv.png')
    action_icon().resize((96, 96), Image.NEAREST).save(OUT + 'icon103_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        w.save(A + 'roulette_wheel.png'); b.save(A + 'roulette_blur.png'); rm.save(A + 'roulette_rim.png')
        pa.save(A + 'roulette_parts.png'); we.save(A + 'roulette_wedge.png')
        hi = Image.open(A + 'hero_icons.png').convert('RGBA')
        x, y = (103 % 8) * 16, (103 // 8) * 16
        hi.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); hi.alpha_composite(action_icon(), (x, y))
        hi.save(A + 'hero_icons.png')
        print('written')
