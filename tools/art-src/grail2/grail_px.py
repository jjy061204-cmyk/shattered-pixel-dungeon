# 핏빛 성배 32x32: 예전 16x16 도트(보석을 강조한 단순한 모양)를 그대로 키우고 디테일을 더함
from PIL import Image
P = {
    'K': (40, 14, 24),
    'W': (255, 255, 255), 'a': (214, 218, 232), 'b': (162, 166, 186), 'c': (110, 112, 136), 'd': (66, 64, 88),
    'H': (255, 150, 160), 'R': (214, 36, 58), 'r': (150, 16, 38), 'q': (92, 6, 24),
    'G': (255, 214, 222), 'g': (226, 34, 70), 'm': (176, 14, 50), 'n': (112, 0, 30),
}
W = H = 32
CX = 15.5
# 높이별 반너비 (예전 도트의 윤곽을 2배로)
HALF = {2: 13, 3: 14, 4: 14, 5: 14, 6: 14, 7: 14, 8: 13, 9: 13, 10: 12, 11: 12, 12: 11, 13: 11, 14: 10, 15: 10,
        16: 8, 17: 8, 18: 5, 19: 4, 20: 3, 21: 3, 22: 4, 23: 4, 24: 4, 25: 5, 26: 8, 27: 9, 28: 11, 29: 12}
px = {}
def put(x, y, c): px[(x, y)] = c
def silver(x, y, half, bright=0):
    t = (x + 0.5 - CX) / max(1, half)
    if t < -0.8: c = 'b'
    elif t < -0.55: c = 'a'
    elif t < -0.42: c = 'W' if bright >= 0 else 'a'
    elif t < 0.0: c = 'a'
    elif t < 0.4: c = 'b'
    elif t < 0.78: c = 'c'
    else: c = 'd'
    if bright > 0 and c in 'bc': c = {'b': 'a', 'c': 'b'}[c]
    if bright < 0 and c in 'ab': c = {'a': 'b', 'b': 'c'}[c]
    return c
for y, h in HALF.items():
    for x in range(int(CX - h + 0.5), int(CX + h + 0.5)):
        put(x, y, silver(x, y, h))
# 입구: 맨 윗줄 밝은 테, 그 아래 피의 수면 (왼쪽에 반사광), 아래 입술 테
for x in range(3, 29): put(x, 2, 'a' if x < 20 else 'b')
for y in (3, 4, 5):
    for x in range(4, 28):
        t = (x - 4) / 23
        c = 'R' if t < 0.55 else ('r' if t < 0.85 else 'q')
        if y == 5 and t > 0.3: c = 'r' if t < 0.8 else 'q'
        put(x, y, c)
for x in range(6, 12): put(x, 3, 'H')
for x in (13, 14): put(x, 4, 'H')
put(5, 4, 'R'); put(17, 3, 'R')
# 입술 테: 구슬 장식
for x in range(2, 30):
    put(x, 6, silver(x, 6, 14, 1))
    put(x, 7, silver(x, 7, 14, -1))
# 잔 몸통: 보석 받침 아래로 흘러내리는 가는 홈 두 줄
for (x, y) in [(10, 13), (10, 14), (11, 15), (12, 16), (21, 13), (21, 14), (20, 15), (19, 16)]:
    put(x, y, 'b' if x < 16 else 'd')
# 가운데 큰 루비 (면을 깎은 듯한 명암)
GEM = ["....aaaaaa....",
       "..aannnnnnaa..",
       ".anGGHggmmmnc.",
       "anGGgggggmmmnc",
       "anggggggmmmnnc",
       ".cnmmmmmmnnnc.",
       "..ccnnnnnncc..",
       "....cccccc...."]
for j, row in enumerate(GEM):
    for i, ch in enumerate(row):
        if ch != '.': put(9 + i, 8 + j, ch)
put(12, 11, 'W'); put(13, 10, 'W')
# 양옆 작은 루비
for gx in (5, 25):
    put(gx, 11, 'G' if gx < 16 else 'g'); put(gx + 1, 11, 'g'); put(gx, 12, 'm'); put(gx + 1, 12, 'n')
# 기둥 매듭의 루비
for x, c in zip(range(12, 20), "KGggmmnK"):
    put(x, 22, c)
for x, c in zip(range(12, 20), "KgmmmnnK"):
    put(x, 23, c)
# 받침 윗면 밝은 띠, 아래 테
for x in range(int(CX - 9 + 0.5), int(CX + 9 + 0.5)): put(x, 27, silver(x, 27, 9, 1))
for x in range(int(CX - 12 + 0.5), int(CX + 12 + 0.5)): put(x, 29, 'c' if x > 18 else 'b')
# 잔 옆으로 흘러내린 핏방울
for (x, y, c) in ((26, 6, 'R'), (26, 7, 'R'), (26, 8, 'r'), (25, 9, 'r'), (25, 10, 'q'), (27, 6, 'r')):
    put(x, y, c)
put(26, 6, 'H')
# 외곽선
im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for (x, y), c in px.items(): im.putpixel((x, y), P[c] + (255,))
o = im.copy()
for y in range(H):
    for x in range(W):
        if (x, y) in px: continue
        if any((x + dx, y + dy) in px for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            o.putpixel((x, y), P['K'] + (255,))
o.save('grail32px.png')
old = Image.open('/home/claude/work/grail/grail16.png').convert('RGBA').resize((32, 32), Image.NEAREST)
bg = Image.new('RGBA', (32 * 2 + 8, 32), (60, 56, 70, 255))
bg.alpha_composite(old, (0, 0)); bg.alpha_composite(o, (40, 0))
bg.resize((bg.width * 8, bg.height * 8), Image.NEAREST).save('grail_px_pv.png')
