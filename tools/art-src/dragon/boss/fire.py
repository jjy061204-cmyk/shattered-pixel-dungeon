# 붉은 고룡 전용 불길·휩쓸기 이펙트
#  effects/dragon_flame.png : 용의 불길 혀 (12x20, 게임 칸과 같은 도트 크기) 8장 x 3줄
#     붙는 불(블롭 DragonFlame)·불씨탄·불꽃 혀·브레스가 칸마다 이 불길을 여러 개 겹쳐 피움
#     흰빛 속 → 금 → 주황 → 진홍 → 검붉은 테. 솟았다가 끝이 갈라지며 연기로 사그라짐
#  effects/dragon_swipe.png : 큰 휩쓸기 (2배 도트, 게임 안 1/2배)
#     0줄 할퀴기 160x48 x 9장 : 발톱 세 개가 줄을 따라 그어지고, 뒤로 불티 섞인 금빛 자국 → 식어 검붉은 홈
#     아래 꼬리 48x224 x 9장  : 가시 돋친 꼬리가 세로 줄을 위에서 아래로 휩씀 (먼지·비늘 빛)
#  python3 fire.py [출력 폴더]  → 출력 폴더에 png 두 장 + 확인용 미리보기(gif)
import os, sys, math, random
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

# ── 불길 팔레트 (뜨거운 쪽부터) ──
HEAT = [(255, 252, 228), (255, 232, 136), (255, 190, 64), (248, 128, 32), (214, 64, 22), (150, 28, 16)]
RIM = (84, 12, 12)
SMOKE = [(92, 70, 66), (62, 48, 48)]

TW, TH, TF = 12, 20, 8

def tongue(variant, f):
    # 갈래진 불길: 혀 두세 가닥이 엇갈려 치솟고(끝이 날카롭게 찢김), 밑동만 희게 달아오름
    im = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    rnd = random.Random(variant * 31 + 7)
    life = [0.45, 0.8, 1.0, 1.0, 0.95, 0.82, 0.55, 0.3][f]
    base = TH - 1
    # 가닥: (가운데 x, 높이 비, 폭, 흔들림 위상)
    licks = {0: [(5.5, 1.0, 2.6, 0.0), (3.0, 0.62, 1.8, 1.7), (8.3, 0.55, 1.7, 3.1)],
             1: [(6.0, 0.95, 2.4, 0.8), (3.4, 0.78, 1.9, 2.4), (8.6, 0.45, 1.6, 4.0)],
             2: [(4.4, 0.92, 2.2, 1.2), (7.4, 0.86, 2.2, 3.3), (5.9, 0.5, 2.8, 5.0)]}[variant]
    tops = []
    for x in range(TW):
        top = 0.0
        for (lx, lh, lw, lp) in licks:
            # 가닥마다 따로 일렁이며 옆으로 휨
            sway = 1.3 * math.sin(lp + f * 0.9) * life
            hh = lh * (TH - 2) * life * (0.88 + 0.12 * math.sin(lp * 2 + f * 1.7))
            d = (x - (lx + sway)) / lw
            top = max(top, hh * math.exp(-d * d * 0.9))
        # 들쭉날쭉한 테
        top += 0.9 * math.sin(x * 2.3 + f * 1.9 + variant) * life
        tops.append(top)
    width = max(1.0, 4.8 * min(1.0, life + 0.25))
    cx = TW / 2 - 0.5
    for x in range(TW):
        for y in range(TH):
            h = base - y
            # 밑동은 둥글게 (가장자리 칸은 낮게 시작)
            side = abs(x - cx) / width
            if side > 1.05: continue
            if h < 0 or h > tops[x]: continue
            if h < 2 and side > 0.85: continue
            t = h / max(tops[x], 1)
            heat = 0.55 * t ** 0.9 + 0.55 * side ** 1.5 + 0.12 * math.sin(x * 3.1 + y * 1.7 + f)
            if f >= 6: heat += 0.22 * (f - 5)
            k = int(max(0, min(len(HEAT) - 1, round(heat * (len(HEAT) - 1)))))
            c = HEAT[k]
            # 가닥 끝·바깥 테는 검붉게 (불길 모양이 또렷하게)
            if t > 0.86 or side > 0.9: c = RIM if k >= 3 else HEAT[min(5, k + 2)]
            im.putpixel((x, y), c + (255,))
    # 찢겨 나가는 불똥 / 사그라질 때 연기
    if 2 <= f <= 5:
        for _ in range(2):
            sx = rnd.randint(2, TW - 3)
            sy = int(round(base - tops[sx] - 2 - rnd.randint(0, 3)))
            if 0 <= sy < TH: im.putpixel((sx, sy), HEAT[rnd.randint(1, 3)] + (255,))
    if f >= 6:
        for k in range(2 + (f - 6) * 2):
            sx = int(round(cx + rnd.uniform(-3, 3)))
            sy = int(round(base - max(tops) - 1 - k * 1.5))
            if 0 <= sy < TH: im.putpixel((sx, sy), SMOKE[k % 2] + (190,))
    return im

def flame_sheet():
    sh = Image.new('RGBA', (TW * TF, TH * 3), (0, 0, 0, 0))
    for v in range(3):
        for f in range(TF):
            sh.alpha_composite(tongue(v, f), (f * TW, v * TH))
    return sh

# ── 할퀴기 휩쓸기 (2배 도트) ──
CW, CH, CF = 160, 48, 9
OL = (40, 10, 14)
BONE = [(150, 108, 70), (206, 164, 112), (238, 208, 160), (255, 244, 220)]
GOUGE = [(70, 22, 20), (110, 36, 28)]

def put(im, x, y, c, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), tuple(c[:3]) + (int(a),))

def talon(im, x, y, s=1.0):
    # 갈고리 발톱 하나: 뿌리(왼쪽)에서 앞(오른쪽)으로 뻗다가 끝이 아래로 휨. 위 테는 밝게, 안쪽은 어둡게, 검은 외곽선
    from PIL import ImageDraw
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    up = [(x - 10 * s, y - 4 * s), (x - 4 * s, y - 6 * s), (x + 2 * s, y - 6 * s), (x + 7 * s, y - 3 * s), (x + 10 * s, y + 2 * s), (x + 10 * s, y + 6 * s)]
    lo = [(x + 8 * s, y + 3 * s), (x + 5 * s, y), (x, y - 1 * s), (x - 5 * s, y + 1 * s), (x - 10 * s, y + 3 * s)]
    d.polygon(up + lo, fill=255)
    W, H = im.size
    px = m.load()
    inside = {(i, j) for j in range(H) for i in range(W) if px[i, j]}
    for (i, j) in inside:
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if (i + di, j + dj) not in inside: put(im, i + di, j + dj, OL)
    for (i, j) in inside:
        top = (i, j - 1) not in inside
        bot = (i, j + 1) not in inside
        c = BONE[3] if top else BONE[1] if bot else BONE[2]
        if i < x - 6 * s: c = BONE[1] if not top else BONE[2]
        put(im, i, j, c)

def claw_swipe(f):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    # 발톱 끝 자리 (0~5장에서 왼쪽 → 오른쪽)
    head = [10, 44, 80, 114, 146, 176, 176, 176, 176][f]
    cool = max(0, f - 4)                     # 0 뜨거움 → 4 식은 홈
    lanes = (11, 23, 35)
    rnd = random.Random(3)
    lane_y = lambda ly, x: ly + 4.0 * math.sin(min(1.0, x / CW) * math.pi * 0.9) - 2
    for li, ly in enumerate(lanes):
        lag = li * 5                          # 아래 발톱이 조금 늦음
        hx = head - lag
        for x in range(2, min(CW - 2, hx - 6)):
            y = lane_y(ly, x)
            age = (hx - x) / 55.0 + cool * 0.5
            # 자국: 뿌리는 가늘고 발톱 쪽으로 굵음 (식으면 가는 홈만 남음)
            th = 1 if (x < 14 or age > 1.9) else (3 if (hx - x) < 40 and age < 1.0 else 2)
            if age < 0.3:    core, rim = HEAT[0], HEAT[1]
            elif age < 0.65: core, rim = HEAT[1], HEAT[2]
            elif age < 1.0:  core, rim = HEAT[2], HEAT[3]
            elif age < 1.45: core, rim = HEAT[3], HEAT[4]
            elif age < 1.9:  core, rim = HEAT[4], GOUGE[1]
            else:            core, rim = GOUGE[1], GOUGE[0]
            put(im, x, y - th, OL if age < 1.9 else GOUGE[0])
            for dd in range(-th + 1, th):
                put(im, x, y + dd, core if dd == 0 else rim)
            put(im, x, y + th, OL)
            # 불티: 뜨거운 자국에서 위로 튐
            if age < 0.9 and rnd.random() < 0.07:
                put(im, x + rnd.randint(-1, 1), y - rnd.randint(3, 8), HEAT[rnd.randint(0, 2)])
        if f <= 4:
            talon(im, hx, lane_y(ly, hx) - 1, 1.25)
    # 끝 무렵 연기 몇 점
    if f >= 6:
        r2 = random.Random(f)
        for _ in range(6):
            put(im, r2.randint(10, CW - 10), r2.randint(3, 10), SMOKE[r2.randint(0, 1)], 150)
    return im

# ── 꼬리 휩쓸기 (세로, 2배 도트) ──
LW, LH = 48, 224
SCL = [(70, 12, 20), (130, 26, 34), (190, 50, 48), (236, 104, 76)]
DUSTC = [(120, 96, 80), (168, 140, 116), (206, 184, 158)]

def tail_swipe(f):
    # 꼬리 끝이 세로 줄을 위에서 아래로 휩쓸며 남기는 잔상 (바깥으로 볼록한 초승달 띠)
    im = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))
    head = [14, 58, 102, 146, 190, 232, 232, 232, 232][f]
    fadeA = [1, 1, 1, 1, 1, 0.85, 0.6, 0.35, 0.15][f]
    rnd = random.Random(9)
    bul = lambda y: 6 + 16 * math.sin(min(1.0, max(0.0, y / LH)) * math.pi)
    for y in range(2, min(LH - 2, head - 8)):
        age = (head - y) / 60.0
        a = max(0.0, 1 - age * 0.55) * fadeA
        if a <= 0.06: continue
        w = int(round(2 + 8 * max(0.0, 1 - age)))          # 앞머리 가까이는 굵은 띠
        x0 = bul(y)
        for dx in range(w + 1):
            u = dx / max(w, 1)
            c = SCL[3] if u < 0.25 else SCL[2] if u < 0.6 else SCL[1]
            put(im, x0 + dx, y, c, 235 * a)
        put(im, x0 - 1, y, OL, 200 * a); put(im, x0 + w + 1, y, DUSTC[0], 150 * a)
        if rnd.random() < 0.18:
            put(im, x0 + w + rnd.randint(2, 9), y + rnd.randint(-2, 2), DUSTC[rnd.randint(0, 2)], 210 * a)
    # 꼬리 끝 곤봉 + 바깥으로 뻗은 뼈 가시 셋
    if f <= 4:
        from PIL import ImageDraw
        cxh = bul(head) + 6
        m = Image.new('L', im.size, 0)
        ImageDraw.Draw(m).ellipse((cxh - 7, head - 12, cxh + 7, head + 6), fill=255)
        for k, (oy, ln) in enumerate(((-8, 9), (-2, 11), (4, 8))):
            ImageDraw.Draw(m).polygon([(cxh + 4, head + oy - 2), (cxh + 4 + ln, head + oy + 1), (cxh + 4, head + oy + 3)], fill=128)
        px = m.load()
        W, H = im.size
        ins = {(i, j): px[i, j] for j in range(max(0, head - 16), min(H, head + 10)) for i in range(W) if px[i, j]}
        for (i, j) in ins:
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (i + di, j + dj) not in ins: put(im, i + di, j + dj, OL)
        for (i, j), v in ins.items():
            if v == 128:
                c = BONE[3] if (i, j - 1) not in ins else BONE[1] if (i, j + 1) not in ins else BONE[2]
            else:
                c = SCL[3] if (i - 1, j) not in ins or (i, j - 1) not in ins else SCL[1] if (i + 1, j) not in ins else SCL[2]
            put(im, i, j, c)
    return im

def swipe_sheet():
    sh = Image.new('RGBA', (CW * CF, CH + LH), (0, 0, 0, 0))
    for f in range(CF):
        sh.alpha_composite(claw_swipe(f), (f * CW, 0))
        sh.alpha_composite(tail_swipe(f), (f * LW, CH))
    return sh

def main():
    fs = flame_sheet()
    fs.save(os.path.join(OUT, 'dragon_flame.png'))
    ss = swipe_sheet()
    ss.save(os.path.join(OUT, 'dragon_swipe.png'))
    if len(sys.argv) > 2:
        prev = sys.argv[2]
        bg = Image.new('RGBA', fs.size, (60, 52, 50, 255)); bg.alpha_composite(fs)
        bg.resize((fs.width * 8, fs.height * 8), Image.NEAREST).save(os.path.join(prev, 'flame_sheet.png'))
        bg = Image.new('RGBA', ss.size, (200, 192, 176, 255)); bg.alpha_composite(ss)
        bg.resize((ss.width, ss.height), Image.NEAREST).save(os.path.join(prev, 'swipe_sheet.png'))

if __name__ == '__main__':
    main()
