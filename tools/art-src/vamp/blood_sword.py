# 뱀파이어 갑옷 능력 '생명선'의 피의 검 그림 (effects/blood_sword.png)
#  - (0,0) 16x7: 피로 빚은 검 (오른쪽을 겨눔, 손잡이 (3,3)이 돌림 축) — 짙은 핏빛 칼날에 가운데 밝은 홈, 검붉은 날밑과 손잡이, 붉은 보석 끝
#  - (0,8) 24x24 x 5장: 휘두를 때 남는 초승달 자국 (오른쪽으로 휘어 짐, 둘레가 가장 밝고 안쪽으로 식음, 1장 → 5장 점점 흐려짐)
#  - (0,32) 16x16: 갑옷 능력 아이콘 (hero_icons 115)에도 같은 검을 비스듬히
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
    img = Image.new('RGBA', (120, 48), (0, 0, 0, 0))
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
