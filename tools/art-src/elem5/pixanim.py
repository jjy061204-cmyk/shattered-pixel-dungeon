# 정령사 64x64 동작 (도트 이동식)
#  - 몸을 휘거나 늘이는 변형(warp)을 전혀 쓰지 않음: 모든 칸은 원래 색 그대로 '정수 칸'만큼만 옮겨 그림
#    → 도트가 뭉개지지 않고, 몸이 길어지거나 늘어나지 않음
#  - 드릴 머리는 줄마다 0~2칸씩 옆으로 밀어 흔들고, 머리는 아래로만 1~2칸 숙임, 치맛단은 줄마다 1칸씩 나부낌
import sys, math, json
sys.path.insert(0, '/home/claude/work/hd'); sys.path.insert(1, '/home/claude/work/chibi')
import numpy as np, cv2
from PIL import Image
from extra import draw, sprite_at
from anim64 import scroll
import make64

F = 64
BASE = np.array(Image.open('elem64_base.png').convert('RGBA'))
EYE_SKIN = {tuple(int(v) for v in k.split(',')): tuple(c) for k, c in json.load(open('eye_skin.json')).items()}
LASH = (40, 16, 26)

def poly(pts):
    m = np.zeros((F, F), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
YY, XX = np.mgrid[0:F, 0:F]
ALPHA = BASE[..., 3] > 0
_bm = np.zeros((F, F), np.uint8)
cv2.ellipse(_bm, (34, 14), (11, 12), 0, 0, 360, 1, -1)
cv2.fillPoly(_bm, [np.array([(25, 22), (44, 22), (46, 36), (24, 36)], np.int32)], 1)
cv2.fillPoly(_bm, [np.array([(23, 34), (47, 34), (54, 51), (14, 51)], np.int32)], 1)
cv2.fillPoly(_bm, [np.array([(27, 50), (43, 50), (43, 63), (27, 63)], np.int32)], 1)
BODY_REGION = _bm.astype(bool)
DRILL_L = poly([(12, 9), (20, 7), (25, 12), (25, 20), (23, 30), (23, 40), (19, 46), (12, 44), (7, 35), (6, 24), (8, 15)]) & ALPHA & ~BODY_REGION
DRILL_R = poly([(40, 5), (46, 7), (51, 13), (55, 22), (57, 30), (56, 38), (51, 44), (44, 42), (44, 30), (42, 22), (41, 14)]) & ALPHA & ~BODY_REGION
HEAD = ALPHA & (YY <= 23) & ~DRILL_L & ~DRILL_R
FEET = ALPHA & (YY >= 55) & (XX >= 27) & (XX <= 43)
BODY = ALPHA & ~HEAD & ~DRILL_L & ~DRILL_R & ~FEET
DROOT = {'L': (12, 46), 'R': (10, 44)}     # 흔들림이 시작되는 줄 ~ 끝 줄

def layer(src, mask):
    L = np.zeros_like(src); L[mask] = src[mask]; return L

def shift(img, dx, dy):
    out = np.zeros_like(img)
    h, w = img.shape[:2]
    xs0, xs1 = max(0, -dx), min(w, w - dx); ys0, ys1 = max(0, -dy), min(h, h - dy)
    if xs1 > xs0 and ys1 > ys0:
        out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = img[ys0:ys1, xs0:xs1]
    return out

def over(dst, src):
    m = src[..., 3] > 0; dst[m] = src[m]; return dst

def row_shift(img, offs):
    """줄마다 정수 칸만큼 옆으로 (offs: 줄 → dx)"""
    out = np.zeros_like(img)
    for y in range(F):
        d = int(offs.get(y, 0))
        if d == 0: out[y] = img[y]
        elif d > 0: out[y, d:] = img[y, :-d]
        else: out[y, :d] = img[y, -d:]
    return out

def flare(img, rows, k):
    """치맛단 벌어짐: 가운데를 기준으로 왼쪽 반은 왼쪽으로, 오른쪽 반은 오른쪽으로 k칸 (가운데 칸은 늘려 메움)"""
    out = img.copy(); cx = 35
    for y, kk in rows.items():
        kk = int(round(kk * k))
        if kk <= 0: continue
        row = img[y].copy(); new = np.zeros_like(row)
        new[:cx - kk + 1] = row[kk:cx + 1]
        new[cx + kk:] = row[cx:F - kk]
        new[cx - kk + 1:cx + kk] = row[cx]
        out[y] = new
    return out

def sway(key, A=0.0, ph=0.0, W=0.0, k=2.2):
    y0, y1 = DROOT[key]; side = -1 if key == 'L' else 1
    offs = {}
    for y in range(F):
        s = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
        offs[y] = round(A * s**1.4 * math.sin(ph - k*s) + W * s**1.3)
    return offs

# ── 눈 ── 왼쪽 눈(눈썹 30~31,18 / 눈꼬리 29,19 / 눈동자 30~31,19~20), 오른쪽 눈은 6칸 오른쪽·1칸 위
EYES = [dict(lash=[(30, 18), (31, 18)], wing=(29, 19), top=[(30, 19), (31, 19)], bot=[(30, 20), (31, 20)]),
        dict(lash=[(36, 17), (37, 17)], wing=(38, 18), top=[(36, 18), (37, 18)], bot=[(36, 19), (37, 19)])]

def eyes(img, state):
    if state is None: return img
    img = img.copy()
    def put(p, c): img[p[1], p[0], :3] = c; img[p[1], p[0], 3] = 255
    for e in EYES:
        for p in e['lash'] + e['top'] + e['bot'] + [e['wing']]: put(p, EYE_SKIN[p])
        if state == 'half':        # 눈꺼풀이 반쯤 내려옴: 아래 눈동자 한 줄만 남음
            for p in e['top']: put(p, LASH)
            put(e['wing'], LASH)
            for p, q in zip(e['bot'], [(68, 140, 88), (124, 190, 120)]): put(p, q)
        elif state == 'closed':    # 감은 눈: 아래로 둥근 선
            for p in e['bot']: put(p, LASH)
            put(e['wing'], LASH)
        elif state == 'happy':     # 웃는 눈 ^
            (x0, y0), (x1, _) = e['top']
            for p in [(x0 - 1, y0 + 1), (x0, y0), (x1, y0), (x1 + 1, y0 + 1)]: put(p, LASH)
    return img

def render(head=(0, 0), L=None, R=None, lean=0, hem=None, flr=0, feet=((0, 0), (0, 0)), whole=(0, 0), eye=None):
    src = eyes(BASE, eye)
    out = np.zeros_like(src)
    # 몸통·치마 (윗몸은 기울임만큼, 치맛단은 줄마다 나부낌)
    body = layer(src, BODY)
    up = body.copy(); up[44:] = 0; lo = body.copy(); lo[:44] = 0
    up = shift(up, lean, 0)
    if hem: lo = row_shift(lo, hem)
    if flr: lo = flare(lo, {y: min(1.0, (y - 45) / 6) for y in range(46, 55)}, flr)
    over(out, lo); over(out, up)
    # 발
    fl = layer(src, FEET & (XX <= 35)); fr_ = layer(src, FEET & (XX > 35))
    over(out, shift(fl, *feet[0])); over(out, shift(fr_, *feet[1]))
    # 드릴 머리 (머리와 함께 움직이고, 줄마다 흔들림)
    hx, hy = head[0] + lean, head[1]
    for key, mask, prm in (('L', DRILL_L, L), ('R', DRILL_R, R)):
        d = layer(src, mask)
        if prm: d = row_shift(d, sway(key, **prm))
        over(out, shift(d, hx, hy))
    # 머리
    over(out, shift(layer(src, HEAD), hx, hy))
    out = shift(out, *whole)
    return out

def outline(fr):
    a = fr[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    fr[ring] = (16, 10, 18, 255)
    return fr

# ── 소품 ──
WOOD = (184, 122, 62); WOOD_L = (222, 168, 100); WOOD_D = (92, 56, 30)
LEAF = (84, 176, 70); LEAF_L = (150, 220, 110); GEM = (110, 236, 150); GEM_L = (220, 255, 220)
def wand(hx, hy, ang, L=11):
    a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    pts = {}
    for t in np.arange(-2.0, L + 0.01, 0.35):
        x, y = hx + d[0]*t, hy + d[1]*t
        if t < L - 2: pts[(x + n[0]*0.9, y + n[1]*0.9)] = WOOD_D
        pts[(x, y)] = WOOD_L if t > L*0.5 else WOOD
    tx, ty = hx + d[0]*(L + 1.2), hy + d[1]*(L + 1.2)
    for k in (-1.6, 1.6):
        for u in (0.6, 1.4):
            pts[(tx - d[0]*1.5 + n[0]*k*u, ty - d[1]*1.5 + n[1]*k*u)] = LEAF if u > 1 else LEAF_L
    for (ox, oy) in ((0, 0), (1, 0), (0, 1), (1, 1)): pts[(tx + ox - 0.5, ty + oy - 0.5)] = GEM
    pts[(tx - 0.5, ty - 0.5)] = GEM_L
    return pts

def burst(fr, cx, cy, r, phase=0.0):
    cols = ((200, 255, 170), (110, 230, 120), (60, 170, 80))
    pts = {}
    for i in range(10):
        a = phase + i*math.pi/5; rr = r*(0.75 if i % 2 else 1.0)
        pts[(cx + rr*math.cos(a), cy + rr*math.sin(a))] = cols[1] if i % 2 else cols[0]
        if r > 2.5: pts[(cx + (rr - 1.2)*math.cos(a), cy + (rr - 1.2)*math.sin(a))] = cols[2]
    for (ox, oy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        pts[(cx + ox, cy + oy)] = (255, 255, 236) if (ox, oy) == (0, 0) else cols[0]
    draw(fr, pts, outline=False)

WISP = (["..w..", ".wGw.", "wGWGw", ".wGw.", "..w.."], {'w': (90, 210, 110), 'G': (170, 255, 170), 'W': (255, 255, 240)})
WISP_S = ([".w.", "wWw", ".w."], WISP[1])
HAND = (40, 31)    # 가슴에 올린 오른손

# ───────── 동작 ─────────
def idle(eye_at=None):
    eye_at = eye_at or {}
    out = []
    for k in range(8):
        t = k/8*2*math.pi
        hy = 1 if k in (3, 4, 5) else 0                          # 숨을 내쉴 때 머리가 한 칸 내려옴
        L = dict(A=1.3, ph=t); R = dict(A=1.3, ph=t - 0.8)
        hem = {y: (1 if math.sin(t + 0.6) > 0.55 else (-1 if math.sin(t + 0.6) < -0.55 else 0)) for y in range(49, 55)}
        out.append(outline(render(head=(0, hy), L=L, R=R, hem=hem, eye=eye_at.get(k))))
    return out

def blink():
    return [idle({5: 'half'})[5], idle({5: 'closed'})[5], idle({6: 'half'})[6]]

def walk():
    out = []
    for k in range(8):
        t = k/8*2*math.pi; sn = math.sin(t); bob = abs(sn)
        dy = -1 if bob > 0.7 else 0                              # 발을 디딜 때마다 한 칸 들썩
        L = dict(A=1.0, ph=t, W=-1.6); R = dict(A=1.0, ph=t - 0.6, W=-1.4)   # 뒤로 날림
        hem = {y: (-1 if (y + k) % 4 < 2 else 0) for y in range(48, 55)}
        lf = (round(1.4*sn), -1 if sn > 0.5 else 0); rf = (round(-1.4*sn), -1 if sn < -0.5 else 0)
        out.append(outline(render(head=(0, 0), L=L, R=R, hem=hem, feet=(lf, rf), whole=(0, dy))))
    return out

def die():
    frames = []
    frames.append(outline(render(head=(0, 2), L=dict(W=1), R=dict(W=1), flr=1, eye='half')))
    for deg in (30, 58, 84):
        img = render(head=(0, 1), L=dict(A=0.8, ph=deg/20), R=dict(A=0.8, ph=deg/25), eye='closed')
        frames.append(outline(make64.fall(img, deg)))
    img = render(eye='closed', L=dict(W=1), R=dict(W=1))
    f = make64.fall(img, 90); f = np.roll(f, -2, axis=0); f[-2:] = 0
    frames.append(outline(f))
    frames.append(outline(make64.fall(render(eye='closed', L=dict(W=2), R=dict(W=2)), 90)))
    return frames

def attack():
    """22~27: 가슴께 오른손에 쥔 완드를 치켜들었다가 대상을 겨눠 정령빛을 터뜨림 (몸은 한 칸 앞으로만 기울임)"""
    specs = [  # 기울임, 머리, 완드 각도, 빛 반지름, 드릴 쏠림
        (-1, 0, -105, 0, 0.8), (0, 0, -82, 1.5, 0.6), (0, 0, -40, 2.0, -0.6),
        (1, 0, -6, 3.5, -1.4), (1, 0, 4, 5.0, -1.0), (0, 0, 50, 0, 0.0)]
    out = []
    for i, (lean, hy, ang, rad, w) in enumerate(specs):
        fr = outline(render(head=(0, hy), L=dict(W=w, A=0.6, ph=i), R=dict(W=w, A=0.6, ph=i + 0.5), lean=lean))
        h = (HAND[0] + lean, HAND[1])
        draw(fr, wand(h[0], h[1], ang))
        draw(fr, {(h[0], h[1]): (250, 222, 212), (h[0] - 1, h[1]): (236, 200, 192)}, outline=False)
        if rad:
            a = math.radians(ang); burst(fr, h[0] + math.cos(a)*12.5, h[1] + math.sin(a)*12.5, rad, phase=i*0.4)
        out.append(fr)
    return out

def operate():
    """28~31: 한 칸 숙이고, 가슴 앞에 모은 손만 꼼지락"""
    out = []
    for i in range(4):
        fr = outline(render(head=(0, 1), L=dict(A=0.6, ph=i*1.6), R=dict(A=0.6, ph=i*1.6 + 0.5)))
        hx, hy = (34, 33) if i % 2 == 0 else (35, 34)
        draw(fr, {(hx, hy): (250, 222, 212), (hx + 1, hy): (236, 200, 192), (hx + 2, hy + 1): (250, 222, 212)}, outline=False)
        out.append(fr)
    return out

def fly():
    out = []
    for i in range(2):
        out.append(outline(render(L=dict(W=1 + i, A=0.6, ph=i*2.5), R=dict(W=-(1 + i), A=0.6, ph=i*2.5),
                                  flr=1, whole=(0, -4 - i))))
    return out

def read():
    out = []
    for i in range(3):
        fr = outline(render(head=(0, min(i, 1)), L=dict(A=0.5, ph=i*1.5), R=dict(A=0.5, ph=i*1.5 + 0.5), eye='half' if i else None))
        if i > 0: scroll(fr, 36, 33 + (i - 1))
        out.append(fr)
    return out

def spirit():
    """고유 대기 1: 작은 숲의 정령빛이 둘레를 한 바퀴 돌고, 가슴 앞으로 내려앉으면 방긋 웃음 → 반짝이며 흩어짐"""
    steps = [((52, 36), 0, 0, None), ((55, 26), 1, 0, None), ((51, 13), 2, 0, None), ((40, 3), 2, 0, None),
             ((25, 4), 2, 0, None), ((13, 16), 2, 0, None), ((20, 30), 2, 0, None), ((34, 31), 2, 1, 'happy'),
             ((34, 30), 3, 1, 'happy'), ((34, 28), 4, 0, None)]
    out = []
    for k, ((wx, wy), sz, hy, eye) in enumerate(steps):
        t = k*0.7
        fr = outline(render(head=(0, hy), L=dict(A=0.8, ph=t), R=dict(A=0.8, ph=t + 0.6), eye=eye))
        if sz == 0: draw(fr, {(wx, wy): (200, 255, 190)}, outline=False)
        elif sz == 1: draw(fr, sprite_at(WISP_S[0], WISP_S[1], wx, wy), outline=False)
        elif sz == 2: draw(fr, sprite_at(WISP[0], WISP[1], wx, wy), outline=False)
        elif sz == 3: burst(fr, wx, wy, 2.0)
        else:
            for (dx, dy) in ((-5, -3), (5, -4), (-3, 4), (4, 3), (0, -7)):
                draw(fr, sprite_at(WISP_S[0], WISP_S[1], wx + dx, wy + dy), outline=False)
        out.append(fr)
    return out

def curtsy():
    """고유 대기 2: 고개를 숙이며 치맛자락을 살짝 펼쳐 인사 → 고개를 들며 방긋"""
    steps = [(0, 0, None, 0), (1, 0, None, 1), (1, 1, 'half', 1), (2, 1, 'closed', 2),
             (2, 1, 'closed', 2), (1, 0, 'happy', 1), (0, 0, 'happy', 0), (0, 0, None, 0)]
    out = []
    for k, (hy, dip, eye, fl) in enumerate(steps):
        fr = render(head=(0, hy), L=dict(A=0.6, ph=k, W=0.6*hy), R=dict(A=0.6, ph=k + 0.5, W=-0.6*hy), flr=fl, eye=eye)
        out.append(outline(shift(fr, 0, dip)))
    return out

def stop():
    seq = [(2.0, 0.8, 1), (1.0, 1.0, 1), (-0.6, 0.8, 0), (0.2, 0.5, 0)]
    out = []
    for i, (w, a, h) in enumerate(seq):
        hem = {y: h for y in range(49, 55)}
        out.append(outline(render(L=dict(W=w, A=a, ph=1 + i*1.3), R=dict(W=w, A=a, ph=1.5 + i*1.3), hem=hem)))
    return out

LAYOUT = [('idle', idle), ('run', walk), ('die', die), ('attack', attack), ('operate', operate),
          ('fly', fly), ('read', read), ('spirit', spirit), ('curtsy', curtsy), ('stop', stop), ('blink', blink)]

if __name__ == '__main__':
    allf = []; index = {}
    for name, fn in LAYOUT:
        fr = fn(); index[name] = list(range(len(allf), len(allf) + len(fr))); allf += fr
        print(name, index[name])
    s = np.zeros((F, F*len(allf), 4), np.uint8)
    for i, f in enumerate(allf): s[:, i*F:(i+1)*F] = f
    Image.fromarray(s).save('elementalist_hd.png')
    cols = 12; rows = (len(allf) + cols - 1)//cols
    sheet = Image.new('RGBA', (cols*F*3, rows*F*3), (61, 59, 72, 255))
    for i, f in enumerate(allf):
        sheet.alpha_composite(Image.fromarray(f).resize((F*3, F*3), Image.NEAREST), ((i % cols)*F*3, (i//cols)*F*3))
    sheet.save('e_sheet.png')
    def gif(fn, seq, dur):
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (61, 59, 72, 255)); im.alpha_composite(Image.fromarray(allf[i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(fn, save_all=True, append_images=ims[1:], duration=dur, loop=0)
    I = index['idle']; B = index['blink']
    dbl = lambda L: [x for x in L for _ in (0, 1)]
    gif('e_idle.gif', dbl(I) + dbl(I[:5]) + [B[0], B[1], B[2], I[6]] + dbl(I[7:]), 83)
    gif('e_walk.gif', index['run']*4, 70)
