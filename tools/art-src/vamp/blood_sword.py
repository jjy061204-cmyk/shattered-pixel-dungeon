# 뱀파이어 갑옷 능력 '생명선'의 피의 검 그림 (effects/blood_sword.png)
#  - (0,0) 16x7: 피로 빚은 검 (오른쪽을 겨눔, 손잡이 (3,3)이 돌림 축) — 짙은 핏빛 칼날에 가운데 밝은 홈, 검붉은 날밑과 손잡이, 붉은 보석 끝
#  - (0,8) 24x24 x 5장: 휘두를 때 남는 초승달 자국 (오른쪽으로 휘어 짐, 둘레가 가장 밝고 안쪽으로 식음, 1장 → 5장 점점 흐려짐)
#  - (0,32) 16x16: 갑옷 능력 아이콘 (hero_icons 115)에도 같은 검을 비스듬히
#  - (0,48) 48x48 x 6장: 버프 동안의 근접 참격 — 반투명한 붉은빛 초승달이 휘둘러지며 커지고(1~3장) 흩어짐(4~6장),
#    날 끝 가장자리는 흰빛에 가깝게 밝고 안쪽은 반투명한 핏빛, 둘레에 작은 불티
import os
from PIL import Image
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
OUT = os.path.join(ROOT, 'effects', 'blood_sword.png')

C = {
    'k': (44, 6, 16), 'd': (112, 10, 28), 'm': (176, 22, 44), 'l': (232, 66, 80), 'h': (255, 190, 196),
    'G': (64, 18, 26), 'g': (150, 40, 52), 'w': (28, 8, 12), 'p': (255, 96, 116), 'P': (150, 20, 40),
}
SWORD = [
    "....k...........",
    "...kgk.kkkkkk...",
    "kpwwGkkdmmmmmmk.",
    "kPwwGglhhhhhhllk",
    "kkwwGkkdddddddk.",
    "...kgk.kkkkkk...",
    "....k...........",
]

def main():
    img = Image.new('RGBA', (288, 96), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(SWORD):
        for x, ch in enumerate(row):
            if ch != '.': px[x, y] = C[ch] + (255,)
    # 초승달 자국
    for f in range(5):
        ox, oy = f * 24, 8
        fade = [1.0, 0.95, 0.7, 0.45, 0.22][f]
        span = [55, 75, 80, 80, 78][f]
        for y in range(24):
            for x in range(24):
                dx, dy = x + 0.5 - 6, y + 0.5 - 12
                r = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
                if abs(a) > span: continue
                taper = 1 - abs(a) / span
                r2 = 15.5; r1 = r2 - (1.2 + 3.6 * taper)
                if r1 <= r <= r2:
                    u = (r - r1) / max(0.5, r2 - r1)
                    col = C['h'] if u > 0.8 else C['l'] if u > 0.5 else C['m'] if u > 0.25 else C['d']
                    al = int(255 * fade * (0.55 + 0.45 * u) * (0.4 + 0.6 * taper))
                    if al > 20: px[ox + x, oy + y] = col + (al,)
    # 아이콘: 검을 비스듬히 (왼쪽 아래 손잡이 → 오른쪽 위 칼끝), 둘레 핏방울
    icon = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); ip = icon.load()
    pts = [(2 + i, 13 - i) for i in range(12)]
    for i, (x, y) in enumerate(pts):
        if i < 3: ip[x, y] = C['w'] + (255,); ip[x + 1, y] = C['k'] + (255,)
        elif i == 3:
            for d in (-2, -1, 0, 1, 2): ip[x + d, y + d] = (C['g'] if d else C['G']) + (255,)
        else:
            ip[x, y] = C['h'] + (255,) if i < 10 else C['l'] + (255,)
            ip[x + 1, y] = C['m'] + (255,); ip[x, y - 1] = C['l'] + (255,)
            if x + 1 < 16 and y + 1 < 16: ip[x + 1, y + 1] = C['d'] + (255,)
    ip[1, 14] = C['p'] + (255,)
    for (x, y) in ((11, 11), (12, 12), (13, 10)): ip[x, y] = C['m'] + (255,)
    ip[12, 11] = C['l'] + (255,)
    # 외곽선
    out = icon.copy(); op = out.load()
    for y in range(16):
        for x in range(16):
            if ip[x, y][3] == 0 and any(0 <= x + dx < 16 and 0 <= y + dy < 16 and ip[x + dx, y + dy][3] > 0
                                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = (24, 4, 10, 255)
    img.paste(out, (0, 32))
    # 반투명 핏빛 참격 6장
    import random
    rnd = random.Random(7)
    for f in range(6):
        ox, oy = f * 48, 48
        grow = [0.35, 0.7, 1.0, 1.0, 1.0, 1.0][f]
        fade = [0.85, 1.0, 1.0, 0.7, 0.42, 0.18][f]
        thick = [0.7, 1.0, 1.0, 0.85, 0.6, 0.4][f]
        R2 = 21.0; span = 80 * grow
        start = -80
        for y in range(48):
            for x in range(48):
                dx, dy = x + 0.5 - 14, y + 0.5 - 24
                r = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
                if not (start <= a <= start + 2 * span): continue
                k = (a - start) / max(1e-3, 2 * span)          # 0 = 휘두르기 시작(꼬리) → 1 = 날 끝(머리)
                taper = math.sin(math.pi * min(1, k * 1.05)) ** 0.7
                w = (1.5 + 6.5 * taper) * thick
                r1 = R2 - w
                if r1 <= r <= R2:
                    u = (r - r1) / max(0.5, R2 - r1)          # 0 안쪽 → 1 바깥 날
                    if u > 0.82: col, al = (255, 236, 236), 235
                    elif u > 0.62: col, al = (255, 120, 130), 200
                    elif u > 0.35: col, al = (220, 40, 64), 150
                    else: col, al = (150, 14, 40), 95
                    al = int(al * fade * (0.45 + 0.55 * taper))
                    if al > 14: px[ox + x, oy + y] = col + (al,)
        # 불티
        for _ in range([2, 5, 7, 6, 4, 2][f]):
            a = math.radians(rnd.uniform(start, start + 2 * span)); r = rnd.uniform(R2 + 1, R2 + 4 + 2 * f)
            x, y = int(14 + r * math.cos(a)), int(24 + r * math.sin(a))
            if 0 <= x < 48 and 0 <= y < 48:
                px[ox + x, oy + y] = (255, 170, 170, int(220 * fade))
    img.save(OUT)
    # 갑옷 능력 아이콘 칸에 붙임
    hp = os.path.join(ROOT, 'interfaces', 'hero_icons.png')
    hi = Image.open(hp).convert('RGBA')
    idx = 115
    hi.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), ((idx % 8) * 16, (idx // 8) * 16))
    hi.alpha_composite(out, ((idx % 8) * 16, (idx // 8) * 16))
    hi.save(hp)
    print('saved', OUT)

if __name__ == '__main__':
    main()
