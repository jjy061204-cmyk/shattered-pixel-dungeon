# 트럼프 덱 아이콘(16x16): 카드 세 장이 비스듬히 겹친 더미, 맨 앞은 스페이드 에이스 → items.png 모드 무기 둘째 줄 4번째 칸
import sys
import numpy as np
from PIL import Image
O = (16, 10, 18); W = (255, 252, 242); C = (226, 216, 196); c = (176, 162, 138); R = (206, 44, 52); K = (30, 26, 36); KL = (84, 76, 96)
a = np.zeros((16, 16, 4), np.uint8)
def rect(x0, y0, x1, y1, fill, shade):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            col = O if edge else (shade if (x == x1 - 1 or y == y1 - 1) else fill)
            a[y, x, :3] = col; a[y, x, 3] = 255
rect(6, 3, 15, 15, C, c)       # 맨 뒤
rect(4, 2, 13, 14, C, c)       # 가운데
rect(1, 0, 10, 12, W, C)       # 맨 앞
SP = ['...k...', '..kkk..', '.kkkkk.', 'kkkkkkk', 'kkKkKkk', '...k...', '..kkk..']
for j, r in enumerate(SP):
    for i, ch in enumerate(r):
        if ch == 'k': a[3 + j, 2 + i, :3] = K
        elif ch == 'K': a[3 + j, 2 + i, :3] = KL
for (x, y) in ((2, 1), (2, 2), (9, 10), (9, 11)): a[y, x, :3] = R
path = sys.argv[1]
im = np.array(Image.open(path).convert('RGBA'))
Y0 = 43 * 16; X0 = 48
im[Y0:Y0 + 16, X0:X0 + 16] = a
Image.fromarray(im).save(path)
b = Image.new('RGBA', (16, 16), (120, 120, 130, 255)); b.alpha_composite(Image.fromarray(a))
b.resize((192, 192), Image.NEAREST).save('/tmp/trump_icon.png')
print('ok')
