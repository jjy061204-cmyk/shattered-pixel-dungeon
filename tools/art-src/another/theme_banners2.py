# 새 테마 배너 4장 (12-08 밤): 낡은 도서관 · 외계 기술 (도박사) / 이차원 도서관 · 외계 함선 (마스터)
#  160x80, interfaces/gacha.png 의 (0,640) (0,720) (0,800) (0,880) — 시트는 256x960으로 늘어남 (GachaArt 그림 번호 8·9·10·11)
#  이름표 리본: (160,182) (160,192) (160,202) (160,212)
#  gacha/ui.py · master_banners.py 의 도구를 그대로 씀
# 실행: python3 theme_banners2.py [write]
import math, sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/gacha')
import ui
from ui import Canvas, hexc, mix, ramp, glow, sparkle, bayer, _noise, W, H, FX, FY, ribbon
from master_banners import left_fade
from PIL import Image


def bg(cv, pal, sx=0.8, sy=1.2, k=115.0, off=0.9):
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - FX) * sx, (y - FY) * sy) / k
            t = off - d - (0.12 if x < 60 else 0) * (1 - x / 60.0)
            cv.put(x, y, ramp(pal, t, x, y))


SPINES = ['#7a2a22', '#2a4a6a', '#5a3a1a', '#2a5a3a', '#6a5a2a', '#4a2a5a', '#8a6a3a', '#3a2a1a']


def shelf(cv, x0, x1, y0, rows, spine_cols, shade=1.0, wood='#3a2210', wood_hi='#5a3a1c'):
    """책장: 나무 선반 줄마다 책등이 늘어섬"""
    h = 13
    for r in range(rows):
        top = y0 + r * h
        x = x0
        i = r * 7
        while x < x1:
            w = 2 + (i * 5) % 3
            ht = 8 + (i * 3) % 4
            col = hexc(spine_cols[i % len(spine_cols)])
            col = mix(col, (0, 0, 0, 255), 1 - shade)
            for dx in range(w):
                for dy in range(ht):
                    yy = top + h - 2 - dy
                    c = col
                    if dx == 0: c = mix(col, (255, 255, 255, 255), 0.18)
                    if dy == ht - 3 and w > 2: c = mix(col, hexc('#e8c060'), 0.6)   # 책등 금박 줄
                    cv.put(x + dx, yy, c)
            x += w + (1 if i % 4 == 0 else 0)
            i += 1
        for xx in range(x0 - 1, x1 + 1):
            cv.put(xx, top + h - 1, hexc(wood_hi)); cv.put(xx, top + h, hexc(wood))


def banner_library():
    """낡은 도서관: 촛불이 밝힌 오래된 서고, 양쪽 높은 책장, 나무 바닥, 떠도는 먼지, 가운데 촛대 빛"""
    cv = Canvas(W, H)
    bg(cv, [hexc('#0a0604'), hexc('#160d07'), hexc('#24160b'), hexc('#34200f'), hexc('#4a2e14'), hexc('#66421c')])
    shelf(cv, 62, 92, 2, 5, SPINES, 0.75)
    shelf(cv, 134, 160, 2, 5, SPINES, 0.8)
    # 나무 바닥
    for y in range(68, H):
        for x in range(56, W):
            c = hexc('#2a1a0c') if (x + (y // 3) * 7) % 14 else hexc('#1a1006')
            cv.put(x, y, mix(cv.get(x, y), c, 0.85))
    # 촛대 (픽업 뒤)
    for (cx, cy) in ((FX - 14, 52), (FX + 14, 52)):
        for k in range(10): cv.put(cx, cy + k, hexc('#c89a3a'))
        cv.put(cx - 1, cy + 10, hexc('#c89a3a')); cv.put(cx + 1, cy + 10, hexc('#c89a3a'))
        for k in range(4): cv.put(cx, cy - k - 1, hexc('#f4ecd8'))
        cv.put(cx, cy - 6, hexc('#ffb040')); cv.put(cx, cy - 7, hexc('#fff4c0')); cv.put(cx, cy - 5, hexc('#ff8020'))
        glow(cv, cx, cy - 6, 10, hexc('#ffb050'), 0.45)
    glow(cv, FX, FY, 28, hexc('#ffc070'), 0.5)
    glow(cv, FX, FY, 12, hexc('#fff4d8'), 0.7)
    # 먼지
    for i in range(26):
        x = 60 + (i * 47) % 100; y = 4 + (i * 29) % 64
        cv.put(x, y, hexc('#f0d8a0', 90 + (i * 13) % 80))
    for (cx, cy, b) in [(100, 10, False), (126, 66, False), (70, 40, True)]:
        sparkle(cv, cx, cy, hexc('#fff0c8'), b)
    left_fade(cv, hexc('#050302'))
    return cv.im


def banner_alien():
    """외계 기술: 별이 뜬 밤하늘 아래 모래 언덕, 위에 뜬 원반이 초록 빛줄기로 픽업을 비춤, 땅에 박힌 외계 비석과 빛나는 문자"""
    cv = Canvas(W, H)
    bg(cv, [hexc('#020406'), hexc('#040a0c'), hexc('#081414'), hexc('#0c1e1c'), hexc('#123026'), hexc('#1a4430')])
    for i in range(60):
        x = (i * 53 + 17) % W; y = (i * 29 + 5) % 50
        cv.put(x, y, hexc('#d8fff0', 80 + (i * 37) % 170))
    # 모래 언덕
    for x in range(W):
        top = int(64 + 6 * math.sin(x / 19.0) + 3 * math.sin(x / 7.0 + 1))
        for y in range(top, H):
            cv.put(x, y, mix(hexc('#2a2418'), hexc('#100c08'), min(1, (y - top) / 12.0)))
    # 원반
    ux, uy = FX, 12
    for x in range(ux - 16, ux + 17):
        for y in range(uy - 3, uy + 4):
            e = ((x - ux) / 16.0) ** 2 + ((y - uy) / 3.5) ** 2
            if e <= 1: cv.put(x, y, hexc('#8a96a8') if y < uy else hexc('#4a5468'))
    for x in range(ux - 6, ux + 7):
        for y in range(uy - 7, uy - 2):
            if ((x - ux) / 6.0) ** 2 + ((y - uy + 3) / 4.0) ** 2 <= 1: cv.put(x, y, hexc('#7affb0', 200))
    for k in (-10, -4, 2, 8):
        cv.put(ux + k, uy + 1, hexc('#7affb0'))
    # 빛줄기
    for y in range(uy + 4, FY + 22):
        half = 4 + (y - uy) * 0.35
        for x in range(int(ux - half), int(ux + half) + 1):
            a = int(70 * (1 - abs(x - ux) / (half + 1)))
            if a > 0: cv.put(x, y, mix(cv.get(x, y), hexc('#7affb0'), a / 255.0))
    # 외계 비석 (왼쪽)
    for x in range(70, 78):
        for y in range(40 - (x - 70) // 3, 70):
            cv.put(x, y, hexc('#1a2228') if x > 71 else hexc('#3a4a52'))
    for (gx, gy) in ((73, 46), (74, 50), (73, 54), (75, 58)):
        cv.put(gx, gy, hexc('#7affb0')); cv.put(gx + 1, gy, hexc('#2aa060'))
    glow(cv, FX, FY, 26, hexc('#60ffa0'), 0.5)
    glow(cv, FX, FY, 11, hexc('#eafff2'), 0.7)
    for (cx, cy, b) in [(140, 30, True), (96, 24, False), (132, 58, False)]:
        sparkle(cv, cx, cy, hexc('#d8fff0'), b)
    left_fade(cv, hexc('#010203'))
    return cv.im


def banner_dim_library():
    """이차원 도서관 (마스터): 허공에 떠서 비틀린 책장, 날아다니는 펼친 책, 하늘빛·보랏빛 균열, 금 테 문"""
    cv = Canvas(W, H)
    bg(cv, [hexc('#04030a'), hexc('#0a0818'), hexc('#120e28'), hexc('#1a163a'), hexc('#24204e'), hexc('#302a66')])
    for i in range(40):
        x = (i * 61 + 7) % W; y = (i * 23 + 3) % H
        cv.put(x, y, hexc('#c8e8ff', 60 + (i * 31) % 140))
    # 기울어 떠 있는 책장 조각 셋
    sp = ['#4a3a8a', '#2a5a8a', '#6a3a7a', '#3a6a7a', '#8a6a3a', '#2a2a5a']
    for (x0, y0, rows) in ((62, 6, 2), (132, 2, 3), (140, 52, 1)):
        shelf(cv, x0, x0 + 22, y0, rows, sp, 0.9, wood='#1a1430', wood_hi='#3a2e6a')
    # 날아다니는 펼친 책
    for (bx, by) in ((84, 44), (124, 30), (98, 12)):
        for dx in range(-4, 5):
            for dy in range(0, 3 - abs(dx) // 3):
                cv.put(bx + dx, by + dy - (1 if abs(dx) > 2 else 0), hexc('#e8e4ff') if dx != 0 else hexc('#8a80c8'))
        cv.put(bx - 4, by + 1, hexc('#5a4a9a')); cv.put(bx + 4, by + 1, hexc('#5a4a9a'))
    # 균열 (하늘빛 테두리)
    pts = [(FX - 2, FY - 24), (FX + 3, FY - 16), (FX - 1, FY - 8)]
    for (a, b) in zip(pts, pts[1:]):
        steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for k in range(steps + 1):
            x = a[0] + (b[0] - a[0]) * k // steps; y = a[1] + (b[1] - a[1]) * k // steps
            cv.put(x, y, hexc('#e0f4ff')); cv.put(x + 1, y, hexc('#78c8ff', 170)); cv.put(x - 1, y, hexc('#9a6aff', 150))
    glow(cv, FX, FY, 28, hexc('#78c8ff'), 0.5)
    glow(cv, FX, FY, 12, hexc('#f0f8ff'), 0.7)
    for (cx, cy, b) in [(70, 30, True), (150, 20, False), (110, 70, False), (88, 62, False)]:
        sparkle(cv, cx, cy, hexc('#e0f4ff'), b)
    left_fade(cv, hexc('#020106'))
    return cv.im


def banner_ship():
    """외계 함선 (마스터): 자홍 네온이 흐르는 둥근 함교, 갈비뼈 같은 기둥, 큰 창 너머 행성, 바닥의 빛나는 판"""
    cv = Canvas(W, H)
    bg(cv, [hexc('#06020a'), hexc('#100416'), hexc('#1a0822'), hexc('#260c30'), hexc('#341040'), hexc('#461652')])
    # 창 너머 행성과 별
    for i in range(30):
        x = 80 + (i * 41) % 70; y = 4 + (i * 17) % 34
        cv.put(x, y, hexc('#ffe0f8', 70 + (i * 29) % 150))
    px_, py_ = 138, 18
    for y in range(py_ - 12, py_ + 13):
        for x in range(px_ - 12, px_ + 13):
            d = math.hypot(x - px_, y - py_)
            if d <= 11.5:
                c = mix(hexc('#ff80d0'), hexc('#5a1048'), min(1, max(0, (x - px_ + 6) / 18.0)))
                if (y + (x // 3)) % 7 == 0: c = mix(c, hexc('#ffd0f0'), 0.3)
                cv.put(x, y, c)
    # 창틀(둥근 아치)
    for x in range(70, W):
        y = int(40 - 26 * math.sqrt(max(0, 1 - ((x - 115) / 48.0) ** 2)))
        for k in range(3): cv.put(x, y + k, hexc('#2a1030'))
        cv.put(x, y + 3, hexc('#ff60d0', 160))
    # 갈비뼈 기둥
    for cx in (72, 156):
        for y in range(10, H):
            for dx in range(-2, 3):
                cv.put(cx + dx, y, hexc('#3a2440') if dx else hexc('#5a3a62'))
        for y in range(14, H, 6): cv.put(cx, y, hexc('#ff60d0'))
    # 바닥 판
    for y in range(64, H):
        for x in range(60, W):
            c = hexc('#160a1a')
            if (x - 60) % 16 == 0 or y == 64: c = hexc('#ff60d0', 160)
            cv.put(x, y, mix(cv.get(x, y), c, 0.85 if c[3] == 255 else 0.6))
    glow(cv, FX, FY, 28, hexc('#ff70d8'), 0.5)
    glow(cv, FX, FY, 12, hexc('#fff0fa'), 0.7)
    for (cx, cy, b) in [(92, 20, True), (120, 58, False), (66, 50, False)]:
        sparkle(cv, cx, cy, hexc('#ffe0f8'), b)
    left_fade(cv, hexc('#030104'))
    return cv.im


BANNERS = [banner_library, banner_alien, banner_dim_library, banner_ship]
RIBBONS = [(hexc('#d8a050'), hexc('#a06a28'), hexc('#5e3a14')),    # 낡은 도서관: 호박
           (hexc('#50d890'), hexc('#2a9a5a'), hexc('#145a32')),    # 외계 기술: 초록
           (hexc('#78b8f0'), hexc('#4a70c0'), hexc('#2a3a7a')),    # 이차원 도서관: 하늘·쪽빛
           (hexc('#f070c8'), hexc('#b03a90'), hexc('#601a50'))]    # 외계 함선: 자홍

if __name__ == '__main__':
    A = ui.A + 'interfaces/gacha.png'
    ims = [f() for f in BANNERS]
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        sh = Image.open(A).convert('RGBA')
        if sh.height < 960:
            big = Image.new('RGBA', (256, 960), (0, 0, 0, 0)); big.paste(sh, (0, 0)); sh = big
        for i, im in enumerate(ims):
            sh.paste(Image.new('RGBA', (160, 80), (0, 0, 0, 0)), (0, 640 + i * 80)); sh.alpha_composite(im, (0, 640 + i * 80))
        for i, r in enumerate(RIBBONS):
            sh.paste(Image.new('RGBA', (46, 10), (0, 0, 0, 0)), (160, 182 + i * 10)); sh.alpha_composite(ribbon(*r), (160, 182 + i * 10))
        sh.save(A); print('written', sh.size)
    out = Image.new('RGBA', (160 * 2 + 2, 82 * 2), (40, 40, 40, 255))
    for i, im in enumerate(ims): out.alpha_composite(im, ((i % 2) * 162, (i // 2) * 82))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save('/tmp/theme_banners2.png')
