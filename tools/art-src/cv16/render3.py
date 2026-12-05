# 수정 광맥 꾸미기 규칙을 흉내 낸 방 몇 개 (수정맥 몰림, 둘레로 갈수록 옅어짐)
import random, sys
from PIL import Image
import mock16
rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
W, H = 30, 13
g = [['#'] * W for _ in range(H)]
def room(x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): g[y][x] = '.'
room(2, 2, 11, 9); room(15, 2, 26, 6); room(15, 9, 27, 10); room(12, 5, 14, 5); room(20, 7, 20, 8)
g[5][3:6] = list('~~~'); g[6][3:7] = list('~~~~'); g[7][4:6] = list('~~')
g[3][4] = '<'; g[9][24] = '>'; g[5][14] = '+'; g[7][20] = '.'
# 방 모서리 수정 기둥
for (x, y) in ((11, 2), (26, 6)): g[y][x] = 'R'
# 수정맥: 몇 군데에 몰림
for (y, xs) in ((1, (6, 7, 8)), (1, (21, 22)), (8, (17, 18))):
    for x in xs:
        if g[y][x] == '#' and g[y + 1][x] in '.~': g[y][x] = 'D'
# 둘레 거리
src = {(x, y) for y in range(H) for x in range(W) if g[y][x] in 'DR'}
def dist(x, y): return min((max(abs(x - a), abs(y - b)) for (a, b) in src), default=99)
for y in range(H):
    for x in range(W):
        if g[y][x] != '.': continue
        d = dist(x, y); r = rnd.random()
        if d == 1: g[y][x] = '"' if r < .3 else ',' if r < .44 else '.'
        elif d == 2: g[y][x] = '"' if r < .2 else 'T' if r < .28 else '.'
        elif d == 3: g[y][x] = '"' if r < .1 else '.'
ROOM = [''.join(r) for r in g]
print('\n'.join(ROOM))
WATER = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water2.png'
im = mock16.render(ROOM, 'tiles_crystal_vein16.png', WATER, 1, TS=16, carpet=False, water_k=1, seed=3)
im.resize((im.width * 3, im.height * 3), Image.NEAREST).save('crystal_vein_v7.png')
