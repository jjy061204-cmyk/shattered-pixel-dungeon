# 고룡 손질 확인 그림 (12-15 둘째): 할퀴기 휩쓸기 · 용의 불 · 고개를 돌리며 쓸어 내는 브레스
#  python3 mock_fire.py 출력폴더  → claw.gif, sweep.gif, flame.gif
#  게임 안 계산(RedDragon.aimBreath)을 그대로 옮겨 갈래를 나눔. 불길은 칸마다 불길 혀를 겹쳐 그려 이미터를 흉내 냄
import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
subprocess.run([sys.executable, os.path.join(HERE, 'mock_boss.py'), '/tmp/_room.png', 'empty'], check=True, capture_output=True)
ROOM = Image.open('/tmp/_room.png').convert('RGBA')
SHEET = Image.open(A + 'sprites/dragon_boss.png').convert('RGBA')
FLAME = Image.open(A + 'effects/dragon_flame.png').convert('RGBA')
SWIPE = Image.open(A + 'effects/dragon_swipe.png').convert('RGBA')
HERO = Image.open(A + 'sprites/warrior.png').convert('RGBA').crop((0, 0, 12, 15))
FW, FH, AX, BY = 232, 208, 145, 193
SC = 2 / 3
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 12)
PILLARS = {(9, 9), (21, 9), (9, 19), (21, 19)}
_cache = {}

def dragon(im, frame, cx, cy, facing=1):
    key = (frame, facing)
    if key not in _cache:
        r, c = divmod(frame, 8)
        f = SHEET.crop((c * FW, r * FH, (c + 1) * FW, (r + 1) * FH)).resize((round(FW * SC), round(FH * SC)), Image.LANCZOS)
        if facing < 0: f = f.transpose(Image.FLIP_LEFT_RIGHT)
        _cache[key] = f
    ax = AX if facing > 0 else FW - AX
    im.alpha_composite(_cache[key], (int((cx + 0.5) * 16 - ax * SC), int((cy + 3) * 16 - 3 - BY * SC)))

def warn(im, cells, col):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (x, y) in cells:
        d.rectangle([x * 16 + 2, y * 16 + 2, x * 16 + 13, y * 16 + 13], outline=col + (230,), width=1)
        d.rectangle([x * 16 + 2, y * 16 + 2, x * 16 + 13, y * 16 + 13], fill=col + (50,))
    im.alpha_composite(ov)

def tongue_img(v, f, scl=1.0):
    t = FLAME.crop((f * 12, v * 20, f * 12 + 12, v * 20 + 20))
    if scl != 1.0: t = t.resize((max(1, round(12 * scl)), max(1, round(20 * scl))), Image.NEAREST)
    return t

class Burner:
    # 칸마다 불길 혀를 주기적으로 피움 (DragonFlame 이미터 흉내)
    def __init__(self, seed): self.r = random.Random(seed); self.live = []
    def emit(self, cell, t, n=1, scl=1.0):
        for _ in range(n):
            x, y = cell
            self.live.append([x * 16 + self.r.uniform(1, 15), y * 16 + self.r.uniform(9, 16), t, self.r.randint(0, 2),
                              self.r.uniform(0.055, 0.075), self.r.uniform(3, 9), scl * self.r.uniform(0.8, 1.15), self.r.random() < 0.5])
    def draw(self, im, t):
        keep = []
        for L in self.live:
            x, y, t0, v, ft, rise, scl, fl = L
            f = int((t - t0) / ft)
            if f < 0: keep.append(L); continue
            if f >= 8: continue
            img = tongue_img(v, f, scl)
            if fl: img = img.transpose(Image.FLIP_LEFT_RIGHT)
            im.alpha_composite(img, (int(x - img.width / 2), int(y - img.height - rise * (t - t0))))
            keep.append(L)
        self.live = keep

def swipe_frame(kind, f):
    if kind == 'claw': return SWIPE.crop((f * 160, 0, f * 160 + 160, 48))
    return SWIPE.crop((f * 48, 48, f * 48 + 48, 272))

def crop2(im, x0, y0, w, h, title):
    c = im.crop((x0 * 16, y0 * 16, (x0 + w) * 16, (y0 + h) * 16)).resize((w * 32, h * 32), Image.NEAREST)
    d = ImageDraw.Draw(c)
    d.text((6, 4), title, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    return c.convert('P', palette=Image.ADAPTIVE, colors=255)

# ── 1. 할퀴기: 영웅은 예고 줄 밖으로 비켰지만 발톱 자국은 줄 전체에 그어짐 ──
def claw_gif():
    CX, CY = 15, 14
    row = [(CX + fx, CY + 3) for fx in range(-1, 4)]
    frames = []
    for i in range(34):
        t = i * 0.05
        im = ROOM.copy()
        fr = 21 if t < 0.4 else (22 if t < 0.6 else (23 if t < 0.75 else 24 if t < 0.9 else 0))
        dragon(im, fr, CX, CY)
        if t < 0.6: warn(im, row, (255, 90, 30))
        im.alpha_composite(HERO, ((CX + 1) * 16 + 2, (CY + 4) * 16 + 1) if t >= 0.3 else ((CX + 1) * 16 + 2, (CY + 3) * 16 + 1))
        if t >= 0.6:
            st = t - 0.6
            f = int(st / 0.045)
            if f < 9 or st < 9 * 0.045 + 0.8:
                img = swipe_frame('claw', min(8, f)).resize((80, 24), Image.LANCZOS)
                if f >= 9:
                    a = 1 - (st - 9 * 0.045) / 0.8
                    img.putalpha(img.getchannel('A').point(lambda v: int(v * max(0, a))))
                im.alpha_composite(img, (int((CX + 1.5) * 16 - 40), int((CY + 3.5) * 16 - 12)))
        frames.append(crop2(im, CX - 6, CY - 6, 13, 11, '할퀴기 — 비켜도 예고한 줄 전체에 발톱 자국'))
    frames[0].save(os.path.join(OUT, 'claw.gif'), save_all=True, append_images=frames[1:], duration=50, loop=0)

# ── 2. 고개를 돌리며 쓸어 내는 브레스 ──
def slices(px, py, facing, hero, K=5, span_deg=42, rng=22):
    mx, my = px + 3 * facing, py - 1
    span = math.radians(span_deg)
    cells = {}
    for y in range(4, 25):
        for x in range(2, 29):
            if abs(x - px) <= 2 and abs(y - py) <= 2: continue
            if (x, y) in PILLARS: continue
            fx = (x - mx) * facing; dy = y - my
            if fx < 0 or fx > rng: continue
            if fx == 0:
                if abs(dy) > 1: continue
                ang = dy * 0.1
            else:
                ang = math.atan2(dy, fx)
                if abs(ang) > span: continue
            # 기둥 그늘 (대충 선을 따라가며)
            n = max(abs(x - mx), abs(y - my)); blocked = False
            for k in range(1, n):
                xx = round(mx + (x - mx) * k / n); yy = round(my + (y - my) * k / n)
                if (xx, yy) in PILLARS: blocked = True; break
            if blocked: continue
            g = max(0, min(K - 1, int(math.floor((ang + span) / (2 * span / K)))))
            cells[(x, y)] = g
    hfx = (hero[0] - mx) * facing; hdy = hero[1] - my
    d = 1 if math.atan2(hdy, max(1, hfx)) <= 0 else -1
    return {c: (g if d > 0 else K - 1 - g) for c, g in cells.items()}, d, (mx, my)

def pitch_of(k, K, d):
    g = k if d > 0 else K - 1 - k
    c = -1 + (g + 0.5) * 2.0 / K
    return max(0, min(6, round(c * 3.6) + 3))

def sweep_gif():
    PX, PY = 4, 14
    hero = [17, 8]
    order, d, mouth = slices(PX, PY, 1, hero)
    K = 5
    B = Burner(4)
    lingering = [c for c in order if random.Random(hash(c)).random() < 1 / 6]
    jet = []
    frames = []
    T_IN = 0.8; T_SL = 0.55
    total = T_IN + K * T_SL + 0.8
    rr = random.Random(2)
    fired = set()
    n = int(total / 0.05)
    # 영웅: 첫 갈래(위) 예고 → 둘째 갈래로 비켜섰다가 첫 갈래가 타고 나면 다시 탄 자리로
    for i in range(n):
        t = i * 0.05
        im = ROOM.copy()
        k_now = int((t - T_IN) // T_SL) if t >= T_IN else -1
        # 예고
        if k_now < K:
            dim = [c for c, k in order.items() if k > max(k_now, 0) + (0 if k_now < 0 else 0)]
            nxt = k_now + 1 if k_now >= 0 else 0
            warn(im, [c for c, k in order.items() if k > nxt], (120, 40, 20))
            warn(im, [c for c, k in order.items() if k == nxt], (255, 90, 30))
        # 갈래 불
        if 0 <= k_now < K and k_now not in fired:
            fired.add(k_now)
            t0 = T_IN + k_now * T_SL
            for c, k in order.items():
                if k == k_now:
                    dist = math.hypot(c[0] - mouth[0], c[1] - mouth[1]) * 16
                    B.emit(c, t0 + dist / 240 + rr.uniform(0.05, 0.2), 3)
                    if c in lingering:
                        for j in range(1, 12): B.emit(c, t0 + 0.4 + j * 0.12, 1)
            for _ in range(60):
                tc = rr.choice([c for c, k in order.items() if k == k_now])
                jet.append([t0 + rr.uniform(0, 0.6), tc])
        # 고룡
        if t < T_IN: fr = 35 + int(t * 6) % 4
        elif k_now < K: fr = 102 + 2 * pitch_of(k_now, K, d) + (int(t * 10) % 2)
        else: fr = 0
        dragon(im, fr, PX, PY)
        # 영웅 움직임
        hx, hy = hero
        if k_now >= 0 and k_now < 1: hy = 10  # 둘째 갈래로 비켜섬
        if k_now >= 1: hy = 8                 # 이미 탄 첫 갈래로 돌아옴
        if t < T_IN * 0.5: hy = 8
        elif t < T_IN: hy = 9
        im.alpha_composite(HERO, (hx * 16 + 2, hy * 16 + 1))
        # 불줄기 (입에서 날아가는 큰 불티)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        mpx, mpy = (PX + 0.5) * 16 + 50, (PY - 1) * 16 + 4
        for (t0, tc) in jet:
            age = t - t0
            if age < 0: continue
            tx, ty = tc[0] * 16 + 8, tc[1] * 16 + 8
            dist = math.hypot(tx - mpx, ty - mpy); life = dist / 240 * 1.15
            if age > life: continue
            p = age / life
            x = mpx + (tx - mpx) * p; y = mpy + (ty - mpy) * p
            col = [(255, 246, 208), (255, 212, 92), (255, 156, 48), (240, 88, 28), (180, 36, 14)][min(4, int(p * 5))]
            s = 3 * (1 - p) + 1
            dd.rectangle([x - s, y - s, x + s, y + s], fill=col + (210,))
        im.alpha_composite(ov)
        B.draw(im, t)
        frames.append(crop2(im, 1, 3, 28, 23, '브레스 — 고개를 돌리며 한 갈래씩 (밝은 칸 = 다음에 탈 자리)'))
    frames[0].save(os.path.join(OUT, 'sweep.gif'), save_all=True, append_images=frames[1:], duration=50, loop=0)

# ── 3. 용의 불 (블롭) 가까이 ──
def flame_gif():
    B = Burner(7)
    cells = [(12, 15), (13, 15), (14, 15), (13, 16), (12, 16), (15, 16)]
    frames = []
    for i in range(40):
        t = i * 0.05
        for c in cells:
            if random.Random(i * 31 + c[0] * 7 + c[1]).random() < 0.6: B.emit(c, t, 1)
        im = ROOM.copy()
        B.draw(im, t)
        frames.append(crop2(im, 10, 12, 8, 6, '용의 불'))
    frames[0].save(os.path.join(OUT, 'flame.gif'), save_all=True, append_images=frames[1:], duration=50, loop=0)

if __name__ == '__main__':
    claw_gif()
    sweep_gif()
    flame_gif()
