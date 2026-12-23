# 진화형 4성 확인: python3 show4.py 출력.png [이름…]
import sys, evo4a, evo4b
from eng4 import *
SP = {**evo4a.SP, **evo4b.SP}
if __name__ == '__main__':
    names = sys.argv[2:] or list(SP); ims = [SP[n][1]({}).render(SP[n][0]) for n in names]
    H = max(i.shape[0] for i in ims); W = max(i.shape[1] for i in ims); k = 4; q = min(4, len(ims))
    s = Image.new('RGBA', (W*k*q, H*k*((len(ims)+q-1)//q)), (70, 66, 80, 255))
    for j, i in enumerate(ims): s.alpha_composite(Image.fromarray(i).resize((i.shape[1]*k, i.shape[0]*k), 0), ((j % q)*W*k, (j//q)*H*k))
    s.save(sys.argv[1])
