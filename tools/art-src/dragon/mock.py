# 고룡의 둥지 확인용 장면 (게임을 돌리지 않고 타일·덧그림·몹을 어림으로 겹침)
import sys
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
import os
T = Image.open(os.environ.get('SHEET', A + 'environment/tiles_dragon_nest.png')).convert('RGBA')
HALLS = 'SHEET' in os.environ and 'halls' in os.environ['SHEET']
O = Image.open(A + 'environment/custom_tiles/dragon_nest.png').convert('RGBA')
WAT = Image.open(A + 'environment/' + ('water4.png' if HALLS else 'water_dragon_nest.png')).convert('RGBA')
def t(c, r, im=T): return im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
LAY = [
    "##############",
    "#....M...#...#",
    "#.d..h...+..g#",
    "#..LLL.....h.#",
    "#.LLLLL..cc..#",
    "#..LLL...ccc.#",
    "#.g....s..ww.#",
    "#....h....ww.#",
    "#.........w..#",
    "##############",
]
W, H = len(LAY[0]), len(LAY)
im = Image.new('RGBA', (W * 16, H * 16 + 16), (20, 18, 22, 255))
def at(x, y): return LAY[y][x] if 0 <= y < H and 0 <= x < W else '#'
for y in range(H):
    for x in range(W):
        ch = at(x, y); X, Y = x * 16, y * 16 + 16
        floor = t((x * 7 + y * 3) % 5 == 0 and 6 or 0, 0)
        if ch in '#M':
            if at(x, y + 1) not in '#M+':
                im.alpha_composite(t(8 if ch == 'M' else (x % 4), 5), (X, Y))
                im.alpha_composite(t(0, 12), (X, Y - 16))
            else:
                im.alpha_composite(t(0, 9), (X, Y))
            if ch == 'M': im.alpha_composite(t(9, 0, O), (X, Y))
            continue
        im.alpha_composite(floor, (X, Y))
        if ch == 'd': im.alpha_composite(t(1, 0), (X, Y))
        if ch == 'g': im.alpha_composite(t(2, 0), (X, Y))
        if ch == 's': im.alpha_composite(t(4, 0), (X, Y))
        if ch == '+': im.alpha_composite(t(0, 7), (X, Y))
        if ch == 'L':
            im.alpha_composite(t((x + y) % 4, 0, O), (X, Y))
            m = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if at(x + dx, y + dy) != 'L')
            if m: im.alpha_composite(t(m, 1, O), (X, Y))
        if ch == 'c': im.alpha_composite(t(4 + (x + y) % 4, 0, O), (X, Y))
        if ch == 'w':
            im.alpha_composite(WAT.crop(((x % 2) * 16, (y % 2) * 16, (x % 2) * 16 + 16, (y % 2) * 16 + 16)), (X, Y))
            m = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if at(x + dx, y + dy) not in 'w#M')
            im.alpha_composite(t(m, 2), (X, Y))
        if ch == 'h':
            im.alpha_composite(t(10, 7), (X, Y)); im.alpha_composite(t(10, 14), (X, Y - 16))
S = A + 'sprites/'
def spr(name, fw, fh, fr, x, y, scale=1.0):
    s = Image.open(S + name).convert('RGBA').crop((fr * fw, 0, fr * fw + fw, fh))
    if scale != 1.0: s = s.resize((int(fw * scale), int(fh * scale)), Image.NEAREST)
    im.alpha_composite(s, (x * 16 + (16 - s.width) // 2, y * 16 + 16 + 16 - s.height))
spr('dn_priestess.png', 14, 16, 0, 6, 2)
spr('dn_wyvern.png', 20, 18, 0, 4, 4)
spr('dn_hunter.png', 14, 16, 0, 11, 5)
spr('dn_whelp.png', 15, 14, 0, 2, 6)
spr('dn_bone_tail.png', 24, 20, 0, 8, 6)
spr('dn_bone_dragon.png', 24, 20, 0, 9, 6)
spr('dn_egg_nest.png', 16, 16, 1, 12, 3)
spr('elementalist_hd.png', 64, 64, 0, 7, 5, 0.25) if False else None
im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
im.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/dn_mock.png')
