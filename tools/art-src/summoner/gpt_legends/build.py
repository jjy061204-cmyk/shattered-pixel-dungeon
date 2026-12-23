# 5성 전설 GPT판 (12-22): 사용자가 준 GPT 그림(마젠타 바탕) → 녹픽던식으로 조금 다듬은 48x48 정밀 도트 16장
#  게임에서는 0.5배(SummonSprite.Legend 48칸) — 원작 영웅과 같은 키, 도트만 촘촘하게
#  칸 차례는 원작 HeroSprite와 같음: 0-1 대기(1은 숨쉬기), 2-7 걷기, 8-12 쓰러짐(흐려지며 가라앉음), 13-15 공격
#  python3 build.py [미리보기.png] [--nowrite]
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import down, tidy

OUT = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
F = 48
CELL = 19.5          # 원본 한 칸 (아스트레아 그림의 칸 크기 — 셋 모두 같은 키가 되게 같은 값으로 줄임)

def skin(c): r, g, b = int(c[0]), int(c[1]), int(c[2]); return r > 215 and g > 150 and b > 120 and r - b > 25 and r >= g
def purple(c): r, g, b = int(c[0]), int(c[1]), int(c[2]); return b > r + 10 and b > g + 25
def bluish(c): r, g, b = int(c[0]), int(c[1]), int(c[2]); return b >= r

def m_astrea(x, y, c):
    if y <= 26: return x >= 29 and bluish(c)
    if y <= 28: return x >= 29
    return 31 <= x <= 33 and y <= 34 and not skin(c)
def m_lunaris(x, y, c): return x >= 32 and y >= 18 and not purple(c) and not skin(c)
def m_elysia(x, y, c): return x >= 32 and y >= 12 and not skin(c)

def fix_lunaris(o):
    """눈과 모자 별을 또렷하게 (줄이며 뭉개진 곳만)"""
    dark, iris, hi = (42, 22, 64, 255), (160, 64, 208, 255), (236, 150, 244, 255)
    for x in (23, 27):
        o[25, x] = dark; o[25, x + 1] = dark; o[26, x] = iris; o[26, x + 1] = hi
    hat = tuple(o[13, 17]); band = tuple(o[16, 22])
    for y in range(15, 19):
        for x in range(15, 21):
            c = o[y, x]
            if c[3] and int(c[0]) > 180 and int(c[1]) > 120: o[y, x] = hat
    gold, pale, edge = (246, 204, 92, 255), (255, 240, 170, 255), (150, 92, 30, 255)
    for (x, y) in ((18, 15), (16, 16), (17, 16), (19, 16), (20, 16), (17, 17), (19, 17), (17, 18), (19, 18)): o[y, x] = gold
    o[16, 18] = pale; o[17, 18] = pale
    o[18, 18] = edge
    return o

LEG = {
    'astrea':  dict(idle='astrea', cx=660, fy=990,  mask=m_astrea,  pivot=(32, 31), kind='sword', neck=28, split=24),
    'lunaris': dict(idle='lunaris', cx=640, fy=1037, mask=m_lunaris, pivot=(33, 33), kind='staff', neck=30, split=24, fix=fix_lunaris),
    'elysia':  dict(idle='elysia', cx=640, fy=1060, mask=m_elysia,  pivot=(34, 31), kind='staff', neck=29, split=24),
}

# ── 평소 대기 6장 (24~29, 12-24): 그림마다 흔들리는 곳이 다름
def _sway(b, r, amp, n):
    """머리·천 자락: 아래로 갈수록 크게 옆으로 (r = x0,y0,x1,y1)"""
    x0, y0, x1, y1 = r; o = b.copy(); reg = b[y0:y1 + 1, x0:x1 + 1].copy(); o[y0:y1 + 1, x0:x1 + 1] = 0
    for i in range(reg.shape[0]):
        d = int(round(amp * min(1, (i + 1) / n)))
        for j in range(reg.shape[1]):
            if reg[i, j, 3] and 0 <= x0 + j + d < F: o[y0 + i, x0 + j + d] = reg[i, j]
        if d < 0 and b[y0 + i, x1, 3] and x1 + 1 < F and b[y0 + i, x1 + 1, 3]:
            for q in range(-d): o[y0 + i, x1 - q] = b[y0 + i, x1]
    return o
def _blink(b, eyes, skin, dark):
    o = b.copy()
    for (x, y) in eyes: o[y, x] = skin + (255,); o[y + 1, x] = dark + (255,)
    return o
def _px(a, x, y, c):
    if 0 <= x < F and 0 <= y < F and not a[y, x, 3]: a[y, x] = c
def idle_astrea(b, w, i):                    # 꼬리 머리와 망토가 바람에 날리고, 검날을 따라 빛이 흐름
    s = np.sin(i / 6 * 2 * np.pi); b = _sway(b, (7, 21, 14, 35), 1.5 * s, 12); b = _sway(b, (9, 36, 14, 43), -1.4 * np.sin((i + 1) / 6 * 2 * np.pi), 6)
    if i == 4: b = _blink(b, ((23, 23), (27, 23)), (253, 214, 180), (96, 44, 24))
    w = w.copy(); y = 12 + i * 3
    for q in (y, y + 1):
        for x in range(31, 35):
            if q < 27 and w[q, x, 3] and int(w[q, x, :3].sum()) > 300: w[q, x, :3] = (255, 255, 255)
    return b, w
def idle_lunaris(b, w, i):                   # 긴 머리가 넘실거리고, 지팡이 둘레로 별가루가 맴돎
    s = np.sin(i / 6 * 2 * np.pi); b = _sway(b, (9, 29, 15, 40), 1.5 * s, 8)
    if i == 4: b = _blink(b, ((23, 25), (24, 25), (27, 25), (28, 25)), (254, 214, 192), (58, 24, 88))
    w = glow(w, (0, 25, 50, 60, 35, 10)[i]); o = w.copy()
    for j in range(3):
        a = 2 * np.pi * (i / 6 + j) / 3; _px(o, int(round(37 + 6 * np.cos(a))), int(round(22 + 5 * np.sin(a))), (255, 236, 150, 255) if j % 2 == 0 else (214, 160, 255, 255))
    return b, o
def idle_elysia(b, w, i):                    # 후광이 떠오르내리며 빛나고, 긴 금발이 살랑임
    s = np.sin(i / 6 * 2 * np.pi); b = _sway(b, (8, 29, 13, 42), 1.4 * s, 9); h = b[7:13].copy(); b[7:13] = 0; g = (0, 10, 25, 35, 25, 10)[i]
    m = h[..., 3] > 0; h[m, :3] = np.minimum(255, h[m, :3].astype(int) + g).astype(np.uint8); y = (0, -1, -2, -2, -1, 0)[i]; r = b[7 + y:13 + y]; m2 = m & (r[..., 3] == 0); r[m2] = h[m2]
    if i == 4: b = _blink(b, ((24, 22), (28, 22)), (253, 214, 184), (112, 52, 20))
    for j, x in enumerate((17, 23, 28)): _px(b, x, 7 - (i + j * 2) % 6, (255, 240, 170, 220))
    return b, w

def base(name):
    sp = LEG[name]
    o = down.down(os.path.join(HERE, name + '_src.png'), CELL, sp['cx'] - 24 * CELL, sp['fy'] - 45 * CELL, F, F)
    o = tidy.tidy(o)
    if sp.get('fix'): o = sp['fix'](o)
    w = np.zeros_like(o)
    for y in range(F):
        for x in range(F):
            if o[y, x, 3] and sp['mask'](x, y, o[y, x]): w[y, x] = o[y, x]; o[y, x] = 0
    return o, w

def shift(a, dx, dy):
    out = np.zeros_like(a)
    H, W = a.shape[:2]
    ys, xs = slice(max(0, dy), min(H, H + dy)), slice(max(0, dx), min(W, W + dx))
    ys0, xs0 = slice(max(0, -dy), min(H, H - dy)), slice(max(0, -dx), min(W, W - dx))
    out[ys, xs] = a[ys0, xs0]
    return out

def over(a, b):
    out = a.copy(); m = b[..., 3] > 0; out[m] = b[m]; return out

def rot(layer, pivot, ang):
    """RotSprite식: 8배로 키워 돌린 뒤 칸 가운데를 집어 다시 줄임 (도트가 뭉개지지 않게)"""
    if ang == 0: return layer
    k = 8; im = Image.fromarray(layer).resize((F * k, F * k), Image.NEAREST)
    im = im.rotate(-ang, resample=Image.NEAREST, center=(pivot[0] * k + k / 2, pivot[1] * k + k / 2))
    a = np.asarray(im)
    return a[k // 2::k, k // 2::k].copy()

def glow(layer, amt):
    """지팡이 끝 빛: 밝은 칸을 더 밝게"""
    out = layer.copy()
    for y, x in zip(*np.where(layer[..., 3] > 0)):
        c = layer[y, x, :3].astype(int)
        if c.sum() > 520: out[y, x, :3] = np.minimum(255, c + amt)
    return out

def frames(name):
    sp = LEG[name]
    body, weap = base(name)
    return frames_from(body, weap, sp)

def frames_from(body, weap, sp):
    """몸 겹·무기 겹 → 16장. sp: kind(sword·shift·custom), pivot, neck, split, angles/poses/attack, hand(앞손 칸 — 무기 위에 다시 얹음)"""
    fy = 44; px, py = sp['pivot']
    hand = np.zeros_like(body)
    for (x, y) in sp.get('hand', ()): hand[y, x] = body[y, x]
    def comp(b, w, dx=0, dy=0, under=False):
        if under: return over(over(w, b), hand)          # 무기를 몸 뒤에 (대기·걷기 때 땅에 꽂거나 등에 멘 무기)
        return over(over(b, w), shift(hand, dx, dy) if (dx or dy) else hand)
    fr = []
    if sp.get('rest_weapon') is not None:
        rw = sp['rest_weapon'](weap)
        full = comp(body, rw, under=sp.get('rest_under', False))
    else:
        full = comp(body, weap)
    fr.append(full)                                     # 0
    top = body.copy(); top[sp['neck'] + 1:] = 0
    low = body.copy(); low[:sp['neck'] + 1] = 0
    fr.append(over(over(low, shift(top, 0, 1)), full) if False else
              (comp(over(low, shift(top, 0, 1)), sp['rest_weapon'](weap), under=sp.get('rest_under', False)) if sp.get('rest_weapon') is not None
               else comp(over(low, shift(top, 0, 1)), weap)))  # 1 숨쉬기
    # 걷기 6장: 몸 들썩임 + 발 하나씩 들기
    plan = [(0, 'L'), (-1, 'L'), (-1, None), (0, 'R'), (-1, 'R'), (-1, None)]
    for bob, foot in plan:
        b = full.copy()
        if foot:
            feet = b.copy(); feet[:fy - 2] = 0
            if foot == 'L': feet[:, sp['split']:] = 0
            else: feet[:, :sp['split']] = 0
            rest = b.copy(); rest[feet[..., 3] > 0] = 0
            b = over(rest, shift(feet, 0, -1))
        fr.append(shift(b, 0, bob))
    # 쓰러짐 5장: 흐려지며 가라앉음
    for k in (0.92, 0.8, 0.66, 0.52, 0.4):
        im = Image.fromarray(full)
        h = max(1, int(round(F * k))); w = int(round(F * (1 + 0.2 * (1 - k))))
        sq = im.resize((w, h), Image.NEAREST)
        c = Image.new('RGBA', (F, F)); c.alpha_composite(sq, ((F - w) // 2, F - h - (F - 1 - fy) + int(round((F - 1 - fy) * (1 - k)))))
        a = np.asarray(c).copy(); a[..., 3] = (a[..., 3].astype(float) * (1.45 * k - 0.43)).clip(0, 255).astype(np.uint8)
        fr.append(a)
    # 공격 3장
    kind = sp['kind']
    if kind == 'sword':
        for ang, lean in zip(sp.get('angles', (-35, 140, 30)), (0, 1, 1)):   # 뒤로 치켜듦 → 앞으로 내려벰 → 되돌림
            fr.append(shift(comp(body, rot(weap, (px, py), ang)), lean, 0))
    elif kind == 'custom':
        for w, lean in zip(sp['attack'](weap), (0, 1, 1)):
            fr.append(shift(comp(body, w), lean, 0))
    else:
        poses = sp.get('poses', [(0, -3, 0, 0), (2, -1, 1, 90), (1, 0, 1, 40)])   # 치켜듦 → 앞으로 내밀며 끝이 빛남 → 되돌림 (가는 지팡이는 돌리면 끊겨서 옮기기만)
        for dx, lift, lean, g in poses:
            w = shift(weap, dx, lift)
            if g: w = glow(w, g)
            fr.append(shift(comp(body, w, dx, lift) if sp.get('hand_moves') else comp(body, w), lean, 0))
    # 특별 대기 8장 (16~23): 가만히 있을 때 가끔 — 무기를 돌려 보거나·지팡이 끝을 빛내거나·시위를 당겨 보거나·방패를 들어 봄, 몸은 숨쉬기
    spec = sp.get('special')
    if spec is not None:
        layers = spec(weap)
    elif kind == 'sword':
        layers = [rot(weap, (px, py), a) for a in (0, -25, -50, -75, -50, -25, 0, 0)]
    elif kind == 'shift':
        lifts = (0, -1, -2, -2, -2, -1, 0, 0); gl = (0, 40, 80, 120, 80, 40, 0, 0)
        layers = []
        for i, (d, g) in enumerate(zip(lifts, gl)):
            l = shift(weap, 0, d)
            if g: l = glow(l, g)
            if sp.get('sparkle', True) and 2 <= i <= 5: l = sparkle(l, i)
            layers.append(l)
    else:
        layers = [weap] * 8
    breath = over(low, shift(top, 0, 1))
    for i, l in enumerate(layers):
        b = body if i % 4 < 2 else breath
        if sp.get('rest_under') and i in (0, 7): fr.append(comp(b, l, under=True))
        else: fr.append(comp(b, l))
    if sp.get('idle'):
        for i in range(6):
            b, l = globals()['idle_' + sp['idle']](body, weap, i)
            if i in (2, 3, 4): tp = b.copy(); tp[sp['neck'] + 1:] = 0; lw = b.copy(); lw[:sp['neck'] + 1] = 0; b = over(lw, shift(tp, 0, 1))
            fr.append(comp(b, l))
    sheet = Image.new('RGBA', (F * len(fr), F))
    for i, a in enumerate(fr): sheet.alpha_composite(Image.fromarray(a.astype(np.uint8)), (i * F, 0))
    return sheet

def sparkle(layer, t):
    """무기 맨 위 칸 둘레에 반짝임 (특별 대기)"""
    out = layer.copy()
    ys, xs = np.where(layer[..., 3] > 0)
    if not len(ys): return out
    y0 = ys.min(); x0 = int(round(xs[ys == y0].mean()))
    pts = [((-3, -1), (3, 1)), ((-2, -3), (3, -2)), ((-4, 1), (2, -4)), ((3, -3), (-3, 2))][(t - 2) % 4]
    for dx, dy in pts:
        x, y = x0 + dx, y0 + dy
        if 0 <= x < F and 0 <= y < F and out[y, x, 3] == 0:
            out[y, x] = (255, 252, 220, 255)
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + ex < F and 0 <= y + ey < F and out[y + ey, x + ex, 3] == 0:
                    out[y + ey, x + ex] = (255, 236, 150, 170)
    return out

def main(preview=None, write=True):
    sheets = {}
    import variants             # 나머지 다섯: GPT 몸 틀을 다시 칠함 + 씌울 그림(overlay.py)으로 머리·갑옷 바꿈 (hero_variants.py 원작 영웅판은 사용자가 되돌림)
    import native               # 가론·실피나·바르칸(12-23): GPT 그림의 칸 그대로 36장 — native.py가 따로 만듦
    for n in list(LEG) + [v for v in variants.VAR if v not in native.ALL]:
        sh = frames(n) if n in LEG else variants.frames(n); sheets[n] = sh
        if write: sh.save(os.path.join(OUT, 'legend_' + n + '.png'))
    if preview:
        k = 4
        pv = Image.new('RGBA', (F * 24 * k + 10, len(sheets) * (F * k + 6) + 6), (62, 58, 72, 255))
        for i, sh in enumerate(sheets.values()):
            pv.alpha_composite(sh.resize((sh.width * k, sh.height * k), Image.NEAREST), (5, 4 + i * (F * k + 6)))
        pv.save(preview)
    return sheets

if __name__ == '__main__':
    a = sys.argv[1:]
    main(next((x for x in a if x.endswith('.png')), None), write='--nowrite' not in a)
