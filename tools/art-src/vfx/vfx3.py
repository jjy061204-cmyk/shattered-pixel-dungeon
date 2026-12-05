# 뱀파이어 갑옷 능력 전용 이펙트 (반투명 붉은 에너지, 큰 칸): effects/vampire_fx_big.png (96x96 칸, 10장 x 8줄)
import math, random
import numpy as np
from PIL import Image
import vfx2 as v
v.S = 96; v.W = v.S * v.F
S, N = 96, 10
from vfx2 import Cv, render, lerp, ease, heart_pts, wings

def fade(i, start, n=N): return 1.0 if i < start else max(0.0, 1 - (i - start + 1) / (n - start + 1))
def empty(): return Image.new('RGBA', (S, S), (0, 0, 0, 0))

# 0 심장 꿰뚫기 - 모으기: 핏빛 기운이 나선으로 모여 손끝에 응축되고, 두 겹 고리가 조여듦
def r_charge(i):
    c = Cv(); t = min(1, i / 6)
    for k in range(14):
        a0 = math.tau * k / 14; pts = []
        for tail in range(6):
            tt = max(0, t - tail * 0.04)
            r = lerp(42, 4, ease(tt)); a = a0 + tt * 3.2
            pts.append((48 + math.cos(a) * r, 46 + math.sin(a) * r * 0.85))
        if i <= 6:
            c.line(pts, 1.2, 0.45); c.edot(pts[0][0], pts[0][1], 1.6, 0.8)
    rr = lerp(30, 9, ease(t))
    for sgn, ph in ((1, 0), (-1, 60)):
        a0 = ph + sgn * i * 40
        for seg in range(3):
            c.arc(48, 46, rr + (4 if sgn < 0 else 0), (rr + (4 if sgn < 0 else 0)) * 0.85, a0 + seg * 120, a0 + seg * 120 + 70, 1.4, 0.6, 0.9)
    core = [2, 3, 4, 5, 7, 9, 12, 8, 5, 2][i]
    c.dot(48, 46, core * 1.8, 0.45); c.dot(48, 46, core, 0.85); c.dot(48, 46, core * 0.45, 1.0)
    if i in (6, 7):
        for a in range(0, 360, 45):
            ra = math.radians(a + 22); L = 26 if i == 6 else 34
            c.eline([(48 + math.cos(ra) * 12, 46 + math.sin(ra) * 12), (48 + math.cos(ra) * L, 46 + math.sin(ra) * L)], 1.2, 0.7)
    return render(c.get(), fade(i, 8), glow=0.6, sigma=1.8)

# 1 심장 꿰뚫기 - 날아가는 말뚝 (오른쪽을 향함, 0~3 반복)
def r_stake(i):
    if i >= 4: return empty()
    c = Cv()
    # 꼬리: 흩날리는 핏빛 궤적
    rnd = random.Random(30 + i)
    for k in range(7):
        y = 48 + rnd.uniform(-8, 8); x0 = rnd.uniform(0, 8); L = rnd.uniform(10, 22)
        c.line([(x0, y), (x0 + L, 48 + (y - 48) * 0.5)], rnd.choice([0.8, 1.2]), rnd.uniform(0.35, 0.6))
    # 깃: 뒤쪽 세 갈래 가시
    for dy, L in ((-7, 10), (0, 12), (7, 10)):
        c.eshape([(26, 48 + dy * 0.4), (26 - L, 48 + dy), (22, 48 + dy * 0.6)], 0.55, 0.85, 0.8)
    # 몸통: 굵은 말뚝 (뒤 7 → 앞 4 두께)
    body = [(22, 44.5), (76, 46), (76, 50), (22, 51.5)]
    c.poly(body, 0.62)
    c.line([(22, 44.5), (76, 46)], 0.9, 0.9); c.line([(22, 51.5), (76, 50)], 0.9, 0.8)
    c.line([(24, 48), (80, 48)], 1.0, 1.0)
    # 나선 홈: 프레임마다 흘러가는 밝은 빗금
    for k in range(7):
        x = 26 + ((k * 8 + i * 2) % 52)
        c.line([(x, 45.5), (x + 3.5, 50.5)], 0.8, 1.0)
    # 촉: 날카로운 삼각과 빛
    c.eshape([(74, 42.5), (93, 48), (74, 53.5), (78, 48)], 0.8, 1.0, 1.0)
    c.dot(88, 48, 2.2, 1.0)
    return render(c.get(), 1.0, glow=0.6, sigma=1.5)

# 2 심장 꿰뚫기 - 명중: 섬광, 심장이 갈라지며 터지고 피가 흩날림
def r_impact(i):
    c = Cv()
    if i == 0:
        c.dot(48, 48, 16, 0.55); c.dot(48, 48, 10, 0.9); c.dot(48, 48, 5, 1.0)
        for a in range(0, 360, 30):
            ra = math.radians(a); c.eline([(48 + math.cos(ra) * 10, 48 + math.sin(ra) * 10), (48 + math.cos(ra) * 30, 48 + math.sin(ra) * 30)], 1.4, 0.75)
    if 1 <= i <= 3:
        s = [0, 17, 19, 20][i]
        pts = heart_pts(48, 47, s)
        c.poly(pts, [0, 0.5, 0.35, 0.2][i]); c.eline(pts + [pts[0]], 2.0, 0.85)
        # 갈라지는 틈
        crack = [(48, 30), (45, 38), (51, 44), (46, 52), (50, 58), (48, 66)]
        n = [0, 3, 5, 6][i]
        if n >= 2: c.eline(crack[:n], 1.4, 1.0)
        # 꽂힌 말뚝
        c.eline([(18, 30), (52, 50)], 2.2, 0.8)
    if i >= 2:
        t = (i - 2) / 7
        r = lerp(14, 44, ease(t))
        c.ering(48, 48, r, r * 0.9, lerp(4, 1, t))
        for k in range(16):
            a = math.tau * k / 16 + 0.1; L = lerp(8, 20, math.sin(math.pi * min(1, t * 1.4))) * (1 if k % 2 else 0.6)
            b = (48 + math.cos(a) * (r - 2), 48 + math.sin(a) * (r - 2) * 0.9)
            tp = (48 + math.cos(a) * (r + L), 48 + math.sin(a) * (r + L) * 0.9)
            px, py = -math.sin(a) * 2.4, math.cos(a) * 2.4
            c.eshape([(b[0] + px, b[1] + py), (b[0] - px, b[1] - py), tp], 0.6, 0.85, 0.7)
        rnd = random.Random(8)
        for k in range(22):
            a = rnd.uniform(0, math.tau); d = 46 * ease(t) * rnd.uniform(0.4, 1)
            c.edot(48 + math.cos(a) * d, 48 + math.sin(a) * d + 16 * t * t, rnd.choice([1.0, 1.6, 2.2]), 0.75)
    return render(c.get(), fade(i, 6), glow=0.6, sigma=1.6)

# 3 진조의 왕관 - 씌우기: 두 줄기 핏빛 나선이 머리 위로 솟아 왕관 모양으로 맺힘
CROWN = [(30, 30), (30, 16), (37, 23), (42, 12), (48, 20), (54, 12), (59, 23), (66, 16), (66, 30)]
def r_crown(i):
    c = Cv(); t = min(1, i / 5)
    top = lerp(84, 24, ease(t))
    for ph in (0, math.pi):
        pts = []
        for k in range(40):
            y = 86 - (86 - top) * k / 39
            a = ph + k * 0.32 + i * 0.5
            rad = lerp(18, 10, k / 39)
            pts.append((48 + math.cos(a) * rad, y + math.sin(a) * 3))
        if i <= 6: c.line(pts, 1.6 if i < 5 else 1.0, 0.6 if i < 5 else 0.4)
        if i <= 5: c.edot(pts[-1][0], pts[-1][1], 2.0, 0.85)
    if i >= 4:
        k = min(1, (i - 3) / 3)
        n = max(2, int(len(CROWN) * k))
        c.eline(CROWN[:n], 2.0, 0.85)
        if i >= 6:
            c.eline([(30, 30), (66, 30)], 2.0, 0.85)
            for x in (37, 48, 59): c.edot(x, 26, 2.0, 0.9)
            for x, y in CROWN[1::2]: c.dot(x, y, 2.2, 1.0)
        if i == 6:
            c.dot(48, 22, 14, 0.4)
            for a in range(0, 360, 45):
                ra = math.radians(a); c.eline([(48 + math.cos(ra) * 16, 22 + math.sin(ra) * 12), (48 + math.cos(ra) * 26, 22 + math.sin(ra) * 18)], 1.0, 0.75)
    if i >= 6:
        rnd = random.Random(14)
        for k in range(10):
            x = rnd.uniform(20, 76); y = rnd.uniform(10, 44) - (i - 6) * 4
            if (k + i) % 3: c.line([(x - 2, y), (x + 2, y)], 0.7, 0.85); c.line([(x, y - 2), (x, y + 2)], 0.7, 0.85)
    return render(c.get(), fade(i, 8), glow=0.6, sigma=1.6)

# 4 진조의 왕관 - 발밑 문양: 겹고리와 눈금, 도는 룬
def r_sigil(i):
    c = Cv(); cy = 78
    rot = i * 9
    c.ering(48, cy, 42, 13, 1.8, 0.7)
    c.ring(48, cy, 35, 10.5, 0.9, 0.55)
    for k in range(24):
        a = math.radians(k * 15 + rot)
        x0, y0 = 48 + math.cos(a) * 35, cy + math.sin(a) * 10.5
        x1, y1 = 48 + math.cos(a) * (39 if k % 2 else 41), cy + math.sin(a) * (12 if k % 2 else 12.5)
        c.line([(x0, y0), (x1, y1)], 0.7, 0.6)
    for k in range(6):
        a = math.radians(k * 60 - rot * 1.5)
        x, y = 48 + math.cos(a) * 28, cy + math.sin(a) * 8
        c.eshape([(x, y - 2.6), (x + 2.2, y), (x, y + 2.6), (x - 2.2, y)], 0.6, 0.9, 0.6)
    a0 = rot * 2
    c.arc(48, cy, 42, 13, a0, a0 + 50, 2.4, 0.9, 1.0)
    return render(c.get(), [0.35, 0.7, 1, 1, 1, 1, 1, 0.8, 0.55, 0.3][i], glow=0.55, sigma=1.4)

# 5 불멸의 피 - 끓어오름: 커다란 심장이 두 번 고동치고 핏줄이 뻗어 나감
def r_heart(i):
    c = Cv()
    s = [11, 19, 15, 21, 17, 16.5, 16, 15.5, 15, 14.5][i]
    pts = heart_pts(48, 44, s)
    c.poly(pts, [0.3, 0.45, 0.3, 0.5, 0.3, 0.25, 0.2, 0.18, 0.15, 0.12][i])
    c.eline(pts + [pts[0]], 1.6, 0.8)
    rnd = random.Random(5)
    grow = min(1, i / 5)
    for k in range(7):
        a = math.tau * k / 7 + 0.3; pts2 = [(48 + math.cos(a) * 20, 46 + math.sin(a) * 18)]
        ang = a
        for seg in range(5):
            if seg / 5 > grow: break
            ang += rnd.uniform(-0.5, 0.5)
            x, y = pts2[-1]; pts2.append((x + math.cos(ang) * 6, y + math.sin(ang) * 6))
            if seg == 2 and rnd.random() < 0.7:
                b = ang + rnd.choice([-0.8, 0.8]); c.line([(x, y), (x + math.cos(b) * 5, y + math.sin(b) * 5)], 0.7, 0.55)
        if len(pts2) > 1: c.line(pts2, 1.0, 0.65)
    rnd = random.Random(9)
    for k in range(12):
        x = rnd.uniform(18, 78); y = rnd.uniform(40, 92) - i * rnd.uniform(3, 6)
        if y > 6: c.edot(x, y, rnd.choice([1.0, 1.4]), 0.7)
    if i in (1, 3):
        c.ring(48, 46, 40, 36, 1.2, 0.6)
    return render(c.get(), fade(i, 6), glow=0.6, sigma=1.6)

# 6 불멸의 피 - 부활: 빛기둥, 크게 펼쳐지는 날개, 퍼지는 고리
def r_revive(i):
    c = Cv()
    w = [16, 12, 9, 7, 5, 4, 3, 2, 1, 0][i]
    if w:
        yy, xx = np.mgrid[0:v.W, 0:v.W] / v.F
        beam = np.clip(1 - np.abs(xx - 48) / w, 0, 1) * np.clip((yy - 2) / 8, 0, 1) * np.clip((90 - yy) / 6, 0, 1)
        c.a = np.maximum(c.a, (beam * 0.95).astype(np.float32))
    if i >= 1:
        s = [0, 1.2, 1.7, 2.0, 2.0, 2.0, 2.0, 1.95, 1.9, 1.85][i]
        flap = [0, -0.4, 0.6, 1, 0.5, -0.2, 0.4, 1, 0.8, 0.6][i]
        wings(c, 48, 44 - (i - 1) * 0.8, s, flap, 0.3, 0.8)
    t = i / 9; r = lerp(8, 44, ease(t))
    c.ering(48, 84, r, r * 0.3, lerp(3, 1, t))
    rnd = random.Random(2)
    for k in range(14):
        x = rnd.uniform(12, 84); y0 = rnd.uniform(50, 92); y = y0 - i * rnd.uniform(4, 8)
        if y > 4: c.eline([(x, y), (x, y + 5)], 1.0, 0.6)
    return render(c.get(), fade(i, 6), glow=0.6, sigma=1.7)

# 7 불멸의 피 - 지속 중 발밑 고동 (0~5 반복)
def r_aura(i):
    if i >= 6: return empty()
    c = Cv(); beat = [0, 1, 0.4, 0.8, 0.2, 0][i]
    rx = 24 + 4 * beat
    c.ering(48, 80, rx, rx * 0.32, 1.2 + beat, 0.5 + 0.25 * beat)
    for k in range(5):
        ph = (k / 5 + i / 6) % 1
        x = 48 + math.cos(k * 2.1) * 16; y = 80 - ph * 34
        c.edot(x, y, 1.2, 0.65 * (1 - ph))
    return render(c.get(), 0.85, glow=0.5, sigma=1.4)

ROWS = [r_charge, r_stake, r_impact, r_crown, r_sigil, r_heart, r_revive, r_aura]

if __name__ == '__main__':
    sheet = Image.new('RGBA', (S * N, S * len(ROWS)), (0, 0, 0, 0))
    for r, f in enumerate(ROWS):
        for i in range(N): sheet.alpha_composite(f(i), (i * S, r * S))
    sheet.save('vampire_fx_big.png')
    pv = v.additive(v.floor(*sheet.size), sheet)
    pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save('pv_big.png')
    # 움직임 미리보기: 4x2 칸
    frames = []
    for i in range(12):
        f = min(i, N - 1)
        sh = Image.new('RGBA', (S * 4, S * 2), (0, 0, 0, 0))
        if i < N:
            for k, r in enumerate(range(8)):
                ff = f % 4 if r == 1 else (f % 6 if r == 7 else f)
                sh.alpha_composite(ROWS[r](ff), ((k % 4) * S, (k // 4) * S))
        im = v.additive(v.floor(S * 4, S * 2), sh)
        frames.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST).convert('P', palette=Image.ADAPTIVE, colors=96))
    frames[0].save('vfx_big.gif', save_all=True, append_images=frames[1:], duration=85, loop=0)
