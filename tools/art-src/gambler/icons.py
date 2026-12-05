# 도박사의 카드덱(16x16)·던지는 타로 카드(10x13) 아이콘을 items.png 모드 무기 둘째 줄 1·2칸에 찍음
import sys
import numpy as np
from PIL import Image
P = {'#': (16, 10, 18), 'k': (34, 28, 38), 'K': (56, 48, 60), 'g': (38, 98, 48), 'G': (74, 150, 66), 'L': (140, 206, 104),
     'o': (150, 112, 48), 'O': (214, 172, 82), 'Y': (246, 220, 140), 'c': (200, 184, 150), 'C': (240, 232, 210), 'W': (255, 252, 242)}
DECK = [
 '................',
 '.....#######....',
 '....#OYYYYYO#...',
 '...#OkKKKKKkO#..',
 '..#OkKgGGgKk#O#.',
 '..#OkgGLLGgk#O#.',
 '..#OkGL##LGk#O#.',
 '..#OkGL#YLGk#O#.',
 '..#OkgGLLGgk#O#.',
 '..#OkKgGGgKk#O#.',
 '..#OkKKKKKKk#O#.',
 '..#OYYYYYYYO#O#.',
 '..#OOOOOOOOO#O#.',
 '..#ccccccccc##..',
 '...#########....',
 '................',
]
CARD = [
 '##########',
 '#WCCCCCCc#',
 '#C#####Cc#',
 '#C#OYO#Cc#',
 '#C#YgY#Cc#',
 '#C#GLG#Cc#',
 '#C#YgY#Cc#',
 '#C#OYO#Cc#',
 '#C#####Cc#',
 '#CCCCCCCc#',
 '#cccccccc#',
 '#cccccccc#',
 '##########',
]
def draw(rows):
    a = np.zeros((len(rows), len(rows[0]), 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': a[y, x, :3] = P[ch]; a[y, x, 3] = 255
    return a
path = sys.argv[1]
im = np.array(Image.open(path).convert('RGBA'))
Y0 = 43 * 16
im[Y0:Y0 + 16, 16:32] = 0; im[Y0:Y0 + 16, 32:48] = 0
d = draw(DECK); im[Y0:Y0 + 16, 16:32] = d
c = draw(CARD); im[Y0:Y0 + 13, 32:42] = c
Image.fromarray(im).save(path)
Image.fromarray(im[Y0:Y0 + 16, 0:48]).resize((288, 96), Image.NEAREST).save('icons_x6.png')
print('ok')
