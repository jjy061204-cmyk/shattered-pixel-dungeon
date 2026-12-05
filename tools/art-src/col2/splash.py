# 유물수집가 시작화면 그림: 200x113 도트로 그려 4배로 키움 (800x450)
import sys, math, random
sys.path.insert(0, '/home/claude/work/boss')
from eng import *
from PIL import Image, ImageFilter

W, H = 200, 113
R.update({
    'coat':  [(10, 12, 28), (18, 22, 46), (28, 34, 68), (40, 50, 96), (56, 70, 128), (78, 96, 162), (108, 128, 192)],
    'vest':  [(30, 18, 22), (50, 28, 32), (74, 40, 42), (100, 58, 54), (128, 80, 70)],
    'shirt': [(120, 112, 100), (160, 152, 136), (198, 192, 176), (228, 224, 210), (246, 244, 236)],
    'skin':  [(96, 56, 44), (140, 86, 64), (182, 124, 92), (214, 160, 122), (236, 192, 156), (250, 220, 190)],
    'hair':  [(46, 44, 66), (72, 70, 98), (104, 104, 134), (140, 142, 172), (180, 184, 210), (216, 220, 238), (240, 242, 252)],
    'lth':   [(22, 14, 10), (38, 24, 16), (58, 38, 24), (82, 56, 34), (110, 78, 48), (140, 104, 66)],
    'scarf': [(92, 44, 10), (138, 70, 16), (184, 104, 26), (222, 146, 44), (246, 192, 92), (255, 228, 160)],
    'bag':   [(40, 26, 16), (62, 42, 26), (90, 62, 38), (122, 88, 54), (154, 116, 74), (186, 150, 100)],
    'pants': [(20, 16, 18), (32, 26, 28), (46, 38, 40), (62, 52, 52), (80, 68, 66)],
})

# ───────────── 배경: 유물이 늘어선 지하 보관실 ─────────────
def background():
    bg = Image.new('RGB', (W, H), (12, 12, 18))
    p = bg.load()
    rr = random.Random(3)
    for y in range(H):
        for x in range(W):
            # 가운데 아치 쪽이 밝은 푸르스름한 어둠
            d = math.hypot((x-100)/70, (y-50)/60)
            k = max(0, 1-d)
            c = (14+int(26*k), 15+int(30*k), 24+int(44*k))
            p[x, y] = c
    # 돌 벽돌
    for y in range(0, 100):
        for x in range(W):
            row = y // 7; off = (row % 2) * 9
            if y % 7 == 0 or (x + off) % 18 == 0:
                c = p[x, y]; p[x, y] = (max(0, c[0]-7), max(0, c[1]-7), max(0, c[2]-8))
            elif y % 7 == 1:
                c = p[x, y]; p[x, y] = (min(255, c[0]+4), min(255, c[1]+4), min(255, c[2]+5))
    # 가운데 아치 (빛이 들어오는 통로)
    for y in range(8, 100):
        for x in range(64, 137):
            dx = (x-100)/36
            top = 34 - 26*math.sqrt(max(0, 1-dx*dx))
            if y >= top and abs(x-100) <= 36:
                inner = abs(x-100) <= 31 and y >= top+5
                if inner:
                    k = (y-8)/92
                    c = (34+int(40*(1-k)), 44+int(52*(1-k)), 70+int(60*(1-k)))
                    p[x, y] = c
                else:
                    p[x, y] = (40, 42, 56) if (x+y) % 5 else (52, 54, 70)
    # 아치 너머 빛줄기
    for y in range(12, 100):
        for x in range(70, 131):
            if abs(x-100) + (y-10)*0.15 < 22 and (x*3 + y) % 11 < 4:
                c = p[x, y]; p[x, y] = (min(255, c[0]+10), min(255, c[1]+12), min(255, c[2]+14))
    # 양쪽 선반과 유물
    for sx0, sx1 in ((4, 58), (142, 196)):
        for sy in (30, 56, 82):
            for x in range(sx0, sx1):
                p[x, sy] = (74, 52, 34); p[x, sy+1] = (52, 36, 24); p[x, sy+2] = (30, 20, 14)
                if sy-1 >= 0: p[x, sy-1] = (96, 70, 46)
            for x in (sx0, sx1-1):
                for y in range(sy-24, sy+3):
                    if 0 <= y < H: p[x, y] = (46, 32, 22)
    # 바닥: 원근 타일
    for y in range(96, H):
        for x in range(W):
            t = (y-96)/17
            base = (26+int(16*t), 26+int(15*t), 34+int(16*t))
            u = (x-100) / (1 + t*2.2)
            if (y-96) in (0, 3, 7, 12) or abs((u % 9) - 0) < 0.5:
                base = (base[0]-8, base[1]-8, base[2]-8)
            p[x, y] = base
    return bg

RELICS = []   # (x, y, 빛 색)
def relic_icons(cv):
    """선반 위 유물들: 단순한 실루엣 + 빛"""
    G = R['gd']
    def chalice(x, y):
        cv.part(ell(x, y-6, 3, 2) | rect(x-1, y-5, x+1, y-2) | rect(x-2, y-1, x+2, y-1), 'gd', 3, seed=x)
        cv.put(x, y-7, (220, 40, 50), True); cv.put(x-1, y-7, (180, 20, 36), True); cv.put(x+1, y-7, (240, 70, 70), True)
        RELICS.append((x, y-7, (255, 60, 70)))
    def hourglass(x, y):
        cv.part(rect(x-3, y-9, x+3, y-9) | rect(x-3, y-1, x+3, y-1) | rect(x-3, y-8, x-3, y-2) | rect(x+3, y-8, x+3, y-2), 'lth', 3, seed=x)
        for yy in range(y-8, y-1):
            w = abs(yy-(y-5))
            for xx in range(x-w+1 if w else x, x+(w if w else 1)):
                cv.put(xx, yy, (190, 220, 240))
        cv.put(x, y-3, (255, 210, 90), True); cv.put(x, y-2, (255, 190, 70), True); cv.put(x-1, y-2, (240, 170, 60), True)
        RELICS.append((x, y-3, (255, 200, 90)))
    def book(x, y):
        cv.part(rect(x-4, y-7, x+3, y-1), 'vest', 2, seed=x)
        cv.fill(rect(x-4, y-7, x-4, y-1), (30, 16, 20))
        cv.put(x, y-4, (170, 110, 255), True); cv.put(x+1, y-4, (140, 90, 230), True)
        RELICS.append((x, y-4, (170, 120, 255)))
    def rose(x, y):
        cv.part(rect(x-2, y-4, x+2, y-1), 'lth', 2, seed=x)
        cv.fill(line(x, y-5, x, y-9), (60, 96, 50))
        cv.part(ell(x, y-10, 2, 2), 'scarf', 1, seed=x)
        cv.put(x, y-10, (255, 120, 150), True)
        RELICS.append((x, y-10, (255, 130, 160)))
    def horn(x, y):
        cv.part(capsule(x-4, y-2, x+3, y-6, 1.0, 2.2), 'bag', 3, seed=x)
        cv.put(x+3, y-6, (255, 230, 150), True)
        RELICS.append((x+3, y-6, (255, 220, 140)))
    def talisman(x, y):
        cv.part(ell(x, y-4, 3, 3), 'gd', 2, seed=x)
        cv.put(x, y-4, (120, 255, 200), True); cv.put(x-1, y-4, (60, 200, 150), True)
        RELICS.append((x, y-4, (120, 255, 200)))
    def chains(x, y):
        for i in range(5):
            cv.part(ell(x-6+i*3, y-2-(i % 2), 1.6, 1.2), 'st', 5, seed=i)
        cv.put(x+6, y-3, (140, 220, 255), True)
        RELICS.append((x+6, y-3, (140, 220, 255)))
    def key(x, y):
        cv.part(ell(x-3, y-3, 2, 2) | rect(x-1, y-3, x+4, y-3) | rect(x+3, y-2, x+4, y-2), 'gd', 3, seed=x)
        cv.put(x-3, y-3, (12, 12, 18))
    def cloak(x, y):
        cv.part(poly([(x-4, y-12), (x+4, y-12), (x+6, y), (x-6, y)]), 'coat', 2, seed=x)
        cv.fill(rect(x-1, y-13, x+1, y-12), (60, 60, 70))
    def toolkit(x, y):
        cv.part(rect(x-5, y-5, x+5, y-1), 'bag', 3, seed=x)
        cv.fill(rect(x-1, y-7, x+1, y-6), R['gd'][2])
        cv.put(x+3, y-3, (120, 255, 140), True)
        RELICS.append((x+3, y-3, (120, 255, 140)))
    shelf = {30: [(14, chalice), (30, hourglass), (47, book)], 56: [(12, rose), (28, horn), (46, talisman)],
             82: [(16, cloak), (34, key), (48, toolkit)]}
    for sy, items in shelf.items():
        for x, fn in items: fn(x, sy-1)
    shelf2 = {30: [(152, book), (168, chalice), (184, horn)], 56: [(154, chains), (172, hourglass), (186, rose)],
              82: [(152, toolkit), (170, talisman), (185, key)]}
    for sy, items in shelf2.items():
        for x, fn in items: fn(x, sy-1)

# ───────────── 인물: 유물수집가 ─────────────
CX = 100
def collector(cv):
    # 다리와 장화
    for sx in (-1, 1):
        lx = CX + sx*6
        cv.part(poly([(lx-5, 70), (lx+5, 70), (lx+4, 96), (lx-4, 96)]), 'pants', 2, top=70, bot=96, seed=sx+5)
        cv.part(poly([(lx-5, 94), (lx+5, 94), (lx+6, 106), (lx+7, 109), (lx-6, 109), (lx-5, 104)]), 'lth', 3, top=94, bot=109, seed=sx+7)
        cv.fill(rect(lx-5, 99, lx+5, 99), R['lth'][1])
        cv.put(lx+3, 99, R['gd'][4]); cv.put(lx+4, 99, R['gd'][3])
    # 외투 뒷자락 (다리 뒤로 늘어진 부분)
    cv.part(poly([(CX-20, 60), (CX+20, 60), (CX+30, 96), (CX+20, 99), (CX-20, 99), (CX-30, 96)]), 'coat', 1, top=60, bot=99, seed=11)
    # 다리가 자락 앞에 오도록 다시 그림
    for sx in (-1, 1):
        lx = CX + sx*6
        cv.part(poly([(lx-5, 68), (lx+5, 68), (lx+4, 95), (lx-4, 95)]), 'pants', 2, top=68, bot=96, seed=sx+15)
        cv.part(poly([(lx-5, 94), (lx+5, 94), (lx+6, 106), (lx+7, 109), (lx-6, 109), (lx-5, 104)]), 'lth', 3, top=94, bot=109, seed=sx+17)
        cv.fill(rect(lx-5, 100, lx+5, 100), R['lth'][1])
        cv.put(lx+3, 100, R['gd'][4]); cv.put(lx+4, 100, R['gd'][3])
    # 외투 앞자락 (양쪽으로 열림)
    cv.part(poly([(CX-17, 36), (CX-4, 38), (CX-6, 66), (CX-12, 92), (CX-26, 94), (CX-20, 60)]), 'coat', 3, top=36, bot=94, seed=21)
    cv.part(poly([(CX+17, 36), (CX+4, 38), (CX+6, 66), (CX+12, 92), (CX+26, 94), (CX+20, 60)]), 'coat', 3, top=36, bot=94, seed=22)
    # 조끼와 셔츠
    cv.part(poly([(CX-6, 38), (CX+6, 38), (CX+7, 66), (CX-7, 66)]), 'vest', 2, top=38, bot=66, seed=23)
    cv.part(poly([(CX-2, 37), (CX+2, 37), (CX+1, 50), (CX-1, 50)]), 'shirt', 2, seed=24)
    for by in (44, 50, 56, 62):
        cv.put(CX+4, by, R['gd'][4]); cv.put(CX-4, by, R['gd'][3])
    # 금빛 테두리: 외투 앞섶과 밑단
    for (a, b) in (((CX-4, 38), (CX-6, 66)), ((CX-6, 66), (CX-12, 92)), ((CX+4, 38), (CX+6, 66)), ((CX+6, 66), (CX+12, 92)),
                   ((CX-12, 92), (CX-26, 94)), ((CX+12, 92), (CX+26, 94))):
        for q in line(a[0], a[1], b[0], b[1]): cv.put(q[0], q[1], R['gd'][3])
    # 허리띠
    cv.part(rect(CX-8, 64, CX+8, 67), 'lth', 2, seed=25)
    cv.part(rect(CX-2, 64, CX+2, 67), 'gd', 3, seed=26); cv.put(CX, 65, R['lth'][0]); cv.put(CX, 66, R['lth'][0])
    # 비스듬한 가방끈과 왼쪽 엉덩이의 가죽 가방
    for q in capsule(CX+15, 38, CX-18, 66, 1.2): cv.put(q[0], q[1], R['bag'][3] if (q[0]+q[1]) % 3 else R['bag'][2])
    cv.part(poly([(CX-28, 62), (CX-14, 62), (CX-13, 78), (CX-29, 78)]), 'bag', 3, top=62, bot=78, seed=27)
    cv.part(poly([(CX-28, 62), (CX-14, 62), (CX-14, 68), (CX-28, 68)]), 'bag', 4, seed=28)
    cv.put(CX-21, 69, R['gd'][4]); cv.put(CX-21, 70, R['gd'][2])
    cv.part(capsule(CX-25, 54, CX-24, 62, 1.4), 'shirt', 2, seed=29)          # 가방에 꽂힌 두루마리
    cv.put(CX-25, 53, (200, 60, 50))
    # 어깨와 팔
    cv.part(ell(CX-16, 39, 6, 4) | ell(CX+16, 39, 6, 4), 'coat', 4, seed=30)
    # 왼팔: 아래로 늘어뜨려 가방끈을 쥠
    cv.part(capsule(CX-19, 40, CX-23, 58, 4.0, 3.4), 'coat', 3, top=38, bot=60, seed=31)
    cv.part(capsule(CX-23, 58, CX-22, 62, 3.4), 'coat', 2, seed=32)
    cv.fill(rect(CX-26, 60, CX-19, 60), R['gd'][3])
    cv.part(ell(CX-22, 64, 2.6, 2.6), 'skin', 3, seed=33)
    # 오른팔: 팔꿈치를 굽혀 빛나는 반지를 든 손을 들어 올림
    cv.part(capsule(CX+19, 40, CX+25, 54, 4.0, 3.6), 'coat', 3, top=38, bot=56, seed=34)
    cv.part(capsule(CX+25, 54, CX+30, 40, 3.6, 3.0), 'coat', 3, top=38, bot=56, seed=35)
    cv.fill(rect(CX+27, 41, CX+33, 42), R['gd'][3])
    cv.part(ell(CX+30, 36, 3.0, 3.4), 'skin', 3, seed=36)
    cv.part(rect(CX+31, 31, CX+32, 34), 'skin', 3, seed=37)
    # 목도리
    cv.part(ell(CX, 34, 9, 4), 'scarf', 3, seed=38)
    cv.part(capsule(CX+6, 35, CX+9, 52, 2.6, 2.0), 'scarf', 3, top=34, bot=52, seed=39)
    cv.fill(rect(CX+7, 52, CX+10, 53), R['scarf'][1])
    # 목
    cv.part(rect(CX-3, 27, CX+3, 31), 'skin', 2, seed=40)
    # 뒤로 묶은 머리
    cv.part(capsule(CX-5, 20, CX-11, 34, 4.0, 2.0), 'hair', 3, top=14, bot=34, seed=41)
    # 얼굴
    face = ell(CX, 21, 7.2, 8.6)
    cv.part(face, 'skin', 3, top=12, bot=30, seed=42)
    # 머리카락: 정수리와 옆머리, 이마 위로 흘러내린 앞머리
    hair = (ell(CX, 15, 8.4, 6.4) | ell(CX-6, 19, 3.6, 6) | ell(CX+6.5, 18, 2.6, 4.6)) - {(x, y) for (x, y) in face if y >= 17}
    cv.part(hair, 'hair', 4, top=8, bot=24, seed=43)
    for q in line(CX-2, 15, CX-3, 17) | line(CX+3, 15, CX+4, 17) | line(CX-6, 16, CX-6, 19): cv.put(q[0], q[1], R['hair'][3])
    # 이마에 올려 쓴 고글
    cv.fill(rect(CX-8, 13, CX+8, 14), R['lth'][2])
    for gx in (CX-4, CX+4):
        cv.part(ell(gx, 13.5, 3.2, 3.0), 'gd', 3, seed=gx)
        cv.fill(ell(gx, 13.5, 2.0, 1.8), (70, 170, 190))
        cv.put(gx-1, 13, (200, 250, 255)); cv.put(gx, 12, (150, 230, 240))
    # 눈·눈썹·코·입
    for ex in (CX-3, CX+3):
        cv.put(ex, 21, (30, 24, 36)); cv.put(ex + (1 if ex > CX else -1), 21, (240, 236, 230))
        cv.put(ex, 22, (60, 120, 140))
        for q in line(ex-2, 18, ex+1, 18): cv.put(q[0], q[1], R['hair'][1])
    cv.put(CX, 24, R['skin'][2]); cv.put(CX+1, 25, R['skin'][1])
    for q in line(CX-2, 27, CX+2, 27): cv.put(q[0], q[1], R['skin'][1])
    cv.put(CX+2, 26, R['skin'][1])
    # 손에 든 수호의 반지와 빛
    cv.part(ell(CX+31, 29, 2.6, 2.6) - ell(CX+31, 29, 1.2, 1.2), 'st', 7, seed=50)
    cv.put(CX+31, 26, (150, 240, 255), True)
    for q in ell(CX+31, 29, 1.2, 1.2): cv.put(q[0], q[1], (120, 230, 255), True)

def glow_layer(img, points, rad, amt):
    """빛나는 점 둘레를 부드럽게 밝힘"""
    base = img.convert('RGB'); p = base.load(); w, h = base.size
    for (gx, gy, col) in points:
        for y in range(max(0, gy-rad), min(h, gy+rad+1)):
            for x in range(max(0, gx-rad), min(w, gx+rad+1)):
                d = math.hypot(x-gx, y-gy)
                if d > rad: continue
                k = amt*(1-d/rad)**2
                c = p[x, y]
                p[x, y] = tuple(min(255, int(c[i] + col[i]*k)) for i in range(3))
    return base

def build():
    bg = background()
    rel = Cv(W, H); relic_icons(rel); rel.spill(2.5, 0.25, (255, 220, 160))
    ri = rel.img(outline=True)
    canvas = bg.convert('RGBA'); canvas.alpha_composite(ri)
    canvas = glow_layer(canvas, RELICS, 9, 0.45).convert('RGBA')
    # 바닥 그림자
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(104, 112):
        for x in range(64, 137):
            if ((x-100)/36)**2 + ((y-108)/3.6)**2 <= 1: sh.putpixel((x, y), (0, 0, 0, 120))
    canvas.alpha_composite(sh)
    cv = Cv(W, H); collector(cv)
    cv.spill(6.0, 0.45, (110, 220, 255))
    ci = cv.img(outline=True)
    canvas.alpha_composite(ci)
    canvas = glow_layer(canvas, [(CX+31, 29, (90, 210, 255))], 18, 0.5)
    canvas = glow_layer(canvas, [(CX+31, 29, (140, 240, 255))], 5, 0.6)
    # 떠다니는 먼지
    rr = random.Random(9); p = canvas.load()
    for i in range(60):
        x, y = rr.randrange(W), rr.randrange(4, 100)
        c = p[x, y]; k = rr.choice((18, 26, 34))
        p[x, y] = (min(255, c[0]+k), min(255, c[1]+k+4), min(255, c[2]+k+10))
    # 가장자리 어둡게
    for y in range(H):
        for x in range(W):
            d = math.hypot((x-100)/105, (y-56)/70)
            if d > 0.75:
                k = max(0.35, 1-(d-0.75)*1.4)
                c = p[x, y]; p[x, y] = (int(c[0]*k), int(c[1]*k), int(c[2]*k))
    return canvas

if __name__ == '__main__':
    small = build()
    small.save('splash_small.png')
    big = small.resize((W*4, H*4), Image.NEAREST).crop((0, 0, 800, 450))
    big.save('collector_splash.jpg', quality=92)
    small.resize((W*4, H*4), Image.NEAREST).save('splash_pv.png')
