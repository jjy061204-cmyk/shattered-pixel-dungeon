# 4성 8종 — 제미나이(나노바나나)에 줄 참고 그림 만들기 (12-23)
#  A_<번호>_<이름>.png : 1024x1024 = 64x64칸(한 칸 16px), 지금 4성 그림을 이 규격으로 다시 찍어 제자리에 둔 것 (배경 = 오려 낼 단색)
#  B_style.png        : 그림체 기준 (게임에 든 5성 셋, 한 칸 16px)
import os, sys, importlib
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'epic'))
import eng4, build4
A = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
MG, GR = (255, 0, 255), (0, 255, 0)
#  이름, 한 칸에 넣을 원본 픽셀 수(8 = 지금 게임 그림 그대로), 배경
L = [('minotaur', 11, MG), ('harpy', 12, GR), ('siren', 10, MG), ('mermaid', 11, MG), ('griffin', 11, MG), ('unicorn', 11, GR), ('dullahan', 10, MG), ('monolith_golem', 11, MG)]
G, C, FOOT = 64, 16, 60          # 칸 수, 한 칸 픽셀, 발바닥이 놓이는 줄

def coarse(name, Q):
    m = importlib.import_module(build4.MOD.get(name, name)); c = m.draw({})
    # 엔진의 8배 그림을 Q픽셀씩 묶어 더 굵은 칸으로 찍음 (얼굴 도장은 자리만 옮김)
    H, W = c.pid.shape; h, w = H//Q*Q, W//Q*Q
    c.pid, c.lum = c.pid[:h, :w], c.lum[:h, :w]; c.H, c.W = h//Q, w//Q
    k = 8/Q; c.stamps = [(round((x+len(g[0])/2)*k-len(g[0])/2), round((y+len(g)/2)*k-len(g)/2), g, p, f) for x, y, g, p, f in c.stamps]
    old = eng4.S; eng4.S = Q
    try: return c.render(m.M)
    finally: eng4.S = old

def main():
    for i, (n, Q, bg) in enumerate(L):
        a = coarse(n, Q); ys, xs = np.where(a[..., 3] > 0); a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]; h, w = a.shape[:2]
        im = Image.new('RGB', (G, G), bg); s = Image.fromarray(a); im.paste(s, ((G-w)//2, FOOT-h+1), s)
        im.resize((G*C, G*C), 0).save(os.path.join(HERE, 'A_%d_%s.png' % (i+1, n))); print(n, w, h)
        assert w <= 62 and h <= 60, n
    st = [Image.open(os.path.join(A, 'legend_%s.png' % n)).convert('RGBA').crop((0, 0, 48, 48)) for n in ('astrea', 'lunaris', 'elysia')]
    st = [s.crop(s.getbbox()) for s in st]; W = sum(s.width for s in st)+4*(len(st)+1); H = max(s.height for s in st)+8
    o = Image.new('RGB', (W, H), (64, 62, 78)); x = 4
    for s in st: o.paste(s, (x, H-4-s.height), s); x += s.width+4
    o.resize((W*C, H*C), 0).save(os.path.join(HERE, 'B_style.png')); print('style', W*C, H*C)
if __name__ == '__main__': main()
