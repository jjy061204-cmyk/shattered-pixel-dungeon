# 정령사 v14 그림 읽기: elem14.txt (64줄 x 64글자, 한 글자 = 한 칸; paint14.py가 만듦) → 색.
#  글자 → (재질, 단)은 아래 KEY, 재질 사다리는 pix.RAMP.
#  python3 art14.py → 크게 본 그림(/tmp/e14/a14.png)
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pix import RAMP, F, gridview

KEY = {}
for i, ch in enumerate('ABCDEFGHI'): KEY[ch] = ('hair', i)
for i, ch in enumerate('stuvwz'): KEY[ch] = ('skin', i)
for i, ch in enumerate('01234567'): KEY[ch] = ('green', i)
for i, ch in enumerate('abcdefg'): KEY[ch] = ('cream', i)
for i, ch in enumerate('yYoOp'): KEY[ch] = ('gold', i)
for i, ch in enumerate('jJkK'): KEY[ch] = ('gem', i)
for i, ch in enumerate('LMNQR'): KEY[ch] = ('eye', i)
for i, ch in enumerate('xX'): KEY[ch] = ('line', i)
for i, ch in enumerate('mn'): KEY[ch] = ('mouth', i)
KEY['r'] = ('blush', 0)
for i, ch in enumerate('UVZW'): KEY[ch] = ('wood', i)
REV = {v: k for k, v in KEY.items()}
TXT = os.path.join(HERE, 'elem14.txt')

def load():
    lines = [l.rstrip('\n') for l in open(TXT, encoding='utf-8')]
    lines = [l for l in lines if not l.startswith('#')]
    assert len(lines) == F, len(lines)
    mat = np.full((F, F), '', object); lv = np.zeros((F, F), int)
    for y, l in enumerate(lines):
        l = l.ljust(F, '.')
        for x, ch in enumerate(l[:F]):
            if ch in KEY: mat[y, x], lv[y, x] = KEY[ch]
            elif ch != '.': raise ValueError(f'unknown {ch!r} at {x},{y}')
    return mat, lv

def render(mat, lv):
    o = np.zeros((F, F, 4), np.uint8)
    for y in range(F):
        for x in range(F):
            if mat[y, x]: o[y, x, :3] = RAMP[mat[y, x]][lv[y, x]]; o[y, x, 3] = 255
    return o

if __name__ == '__main__':
    mat, lv = load()
    img = render(mat, lv)
    gridview(img, '/tmp/e14/a14.png', Z=10)
