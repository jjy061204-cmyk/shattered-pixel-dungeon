# 정령사 v14: 손도트(elem14.txt) + 부위(parts14.txt) → base.npy, parts.npz. anim14.py가 여기서 눈·테두리 색·지팡이 쥔 자리를 가져감.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art14

LINE_RING = (16, 10, 18); K2 = (40, 26, 30)
GRIP = (49, 37)                     # 앞손 장갑 안, 지팡이가 지나는 칸
EYE_BOX = (25, 21, 40, 26)          # 눈 칸을 찾는 상자 (x0, y0, x1, y1)

def load_parts():
    lines = [l.rstrip('\n') for l in open(os.path.join(HERE, 'parts14.txt'), encoding='utf-8')]
    return np.array([list(l.ljust(64, '.')[:64]) for l in lines])

def eye_pixels():
    mat, lv = art14.load()
    out = []
    x0, y0, x1, y1 = EYE_BOX
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if mat[y, x] == 'line': out.append((x, y, 'L'))
            elif mat[y, x] == 'eye': out.append((x, y, 'I'))
    return out

def build():
    mat, lv = art14.load()
    img = art14.render(mat, lv)
    PT = load_parts()
    A = img[..., 3] > 0
    assert ((PT != '.') == A).all(), '부위 표와 그림이 어긋남'
    m = lambda *k: A & np.isin(PT, list(k))
    parts = dict(head=m('h'), bowL=m('l'), bowR=m('r'), arm=m('a'), drillL=m('L'), drillR=m('R'), backhand=m('b'), legs=m('g'))
    np.save(os.path.join(HERE, 'base.npy'), img)
    np.savez_compressed(os.path.join(HERE, 'parts.npz'), **parts)
    return img, parts

if __name__ == '__main__':
    img, parts = build()
    print('cells', int((img[..., 3] > 0).sum()), {k: int(v.sum()) for k, v in parts.items()}, 'eyes', len(eye_pixels()))
