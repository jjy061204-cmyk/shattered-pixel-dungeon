# 원래 막대 빛깔만으로 빚은 조형물 같은 막대 넷 (12-25 새벽, 사용자 요청: 색을 더하지 말고 모양만 예술적인 조형으로, 빛과 어둠은 둘을 섞기)
#  프리즘 = 굴절광의 회백색 세 단 / 파괴 = 붕괴의 흑요석~보라 / 빛과 어둠 = 두 막대의 빛깔이 서로 감김 / 대지 = 대지 막대의 갈색과 노란 띠
#  막대를 따라가는 축 (u: 왼쪽 아래 → 오른쪽 위, w: 그 왼쪽 위)에서 굵기 있는 곡선을 8배로 그린 뒤 칸마다 가장 많이 덮은 것 하나만 골라 원래 막대의 단으로 찍음
import numpy as np
from PIL import Image
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)); OUT = (0, 0, 0, 102)
PRISM = ['b3b3b3', 'cccccc', 'e6e6e6']
RUIN = ['000007', '110b20', '24193a', '342853', '47366d', '5d478f', '745bb0']
EARTH = ['33250a', '4d3608', '805500']; BAND = ['80791a', 'aba000', 'fff568']
SS = 8; N = 16; c = (np.arange(N * SS) + .5) / SS; X, Y = np.meshgrid(c, c); R = 2 ** .5
def xy(u, w): return 1.2 + u / R - w / R, 14.8 - u / R - w / R          # (u, w) → 그림 칸
class Sculpt:
    def __init__(s): s.z = np.full(X.shape, -1e9); s.b = np.zeros(X.shape); s.m = np.full(X.shape, -1); s.lads = []
    def tube(s, f, r, lad, z=lambda t: 0, tone=lambda t: 0., n=220, lit=.9):
        """f(t) → (u, w), r(t) 굵기. z가 큰 쪽이 앞"""
        k = len(s.lads); s.lads.append(lad)
        for t in np.linspace(0, 1, n):
            x, y = xy(*f(t)); q = r(t); dx, dy = (X - x) / q, (Y - y) / q; d = np.hypot(dx, dy); m = d < 1; h = z(t) + np.sqrt(np.clip(1 - d * d, 0, 1)) * .6; m &= h > s.z
            s.z[m] = h[m]; s.m[m] = k; s.b[m] = np.clip(.5 + lit * .5 * (-(dx + dy) / R)[m] + tone(t), 0, .999)
        return s
    def poly(s, pts, lad, b, z=1.):
        """(u, w) 점들로 된 면 하나"""
        k = len(s.lads); s.lads.append(lad); P = [xy(*p) for p in pts]; m = np.zeros(X.shape, bool); j = len(P) - 1
        for i in range(len(P)):
            (xi, yi), (xj, yj) = P[i], P[j]; m ^= ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / (yj - yi + 1e-9) + xi); j = i
        m &= z > s.z; s.z[m] = z; s.m[m] = k; s.b[m] = b if np.isscalar(b) else b(X, Y)[m]; return s
    def image(s, need=.42):
        im = Image.new('RGBA', (N, N)); on = {}
        for y in range(N):
            for x in range(N):
                m = s.m[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]; b = s.b[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]
                if (m >= 0).mean() < need: continue
                k = np.bincount(m[m >= 0]).argmax(); L = s.lads[k]; on[x, y] = hx(L[int(b[m == k].mean() * len(L))]) + (255,)
        for (x, y) in on:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < N and 0 <= q[1] < N and q not in on: im.putpixel(q, OUT)
        for q, p in on.items(): im.putpixel(q, p)
        return im
sin, cos, pi = np.sin, np.cos, np.pi

def lyre(t):
    """잎처럼 부풀었다 오므라들고 끝에서 다시 바깥으로 젖혀지는 갈래의 벌어진 폭"""
    return np.interp(t, [0, .12, .3, .5, .7, .86, 1], [0, 1.6, 3.3, 3.8, 3.3, 3.05, 3.9])
def arm(s, g, lad, tone, t1=1., r0=.95, r1=.42, u0=6.4, u1=18.2, z=0.):
    return s.tube(lambda t: (u0 + (u1 - u0) * t * t1, g * lyre(t * t1)), lambda t: r0 + (r1 - r0) * t ** 1.3, lad, z=lambda t: z, tone=tone)
def prism():
    # 유리 백합: 비틀린 유리 자루가 두 갈래로 벌어져 오므라들었다 끝에서 젖혀지고, 그 사이에 결정 하나가 닿지 않고 떠 있음
    s = Sculpt(); s.tube(lambda t: (t * 7.4, .3 * sin(t * 9)), lambda t: .62 + .34 * t, PRISM, tone=lambda t: .1 + .3 * sin(t * 15))
    arm(s, 1, PRISM, lambda t: .2); arm(s, -1, PRISM, lambda t: .02)
    return s.poly([(11.2, 0), (13.6, 1.35), (17.4, 0), (13.6, -1.35)], PRISM, lambda x, y: np.where(x + y < 16., .95, .4), 2).image()
def ruin():
    # 부서진 고리: 비틀린 흑요석이 크게 말려 돌다가 끝에서 갈라져, 떨어져 나간 조각이 안으로 흩어짐
    s = Sculpt(); C, Q = 13.1, 4.
    s.tube(lambda t: (t * 9.4, .5 * sin(t * 7.5)), lambda t: .62 + .3 * t, RUIN, tone=lambda t: -.35 + .3 * t)
    s.tube(lambda t: (C + Q * cos(pi + .1 - t * 4.2), Q * sin(pi + .1 - t * 4.2)), lambda t: 1.15 * (1 - .75 * t) + .12, RUIN, tone=lambda t: -.22 + .55 * t)
    s.poly([(14.2, -2.9), (13.1, -1.9), (13.6, -3.7)], RUIN, .95); s.poly([(12.1, -3.2), (11.6, -2.2), (11.2, -3.4)], RUIN, .8)
    return s.poly([(12.2, .5), (13.4, 1.1), (13.2, -.3)], RUIN, .9).image()
def lightdark(dark):
    # 유리 가닥과 흑요석 가닥이 감겨 올라가, 하나는 유리 갈래로 젖혀지고 하나는 부서진 고리로 말림. 사이에 뜬 구슬이 다음에 나갈 힘 (유리 / 보랏빛)
    s = Sculpt()
    for g, lad, b in ((1, PRISM, .15), (-1, RUIN, -.1)): s.tube(lambda t, g=g: (t * 7.2, g * .8 * cos(t * 9.4)), lambda t: .66, lad, z=lambda t, g=g: g * .5 * sin(t * 9.4), tone=lambda t, b=b: b)
    arm(s, 1, PRISM, lambda t: .15); s.tube(lambda t: (12.6 + 4.6 * cos(pi - .35 + 3.1 * t) * 1.05, -1.1 + 3.4 * sin(pi - .35 + 3.1 * t)), lambda t: 1.0 - .5 * t, RUIN, tone=lambda t: -.15 + .5 * t)
    s.poly([(17.3, -.2), (18.3, .5), (18.2, -.7)], RUIN, .95)
    return s.tube(lambda t: (13.6, .4), lambda t: 1.3, RUIN if dark else PRISM, z=lambda t: 3, tone=lambda t: .35, n=2).image()
def earth():
    # 대지: 노란 띠를 감은 자루 끝에서 깎은 돌 세 덩이가 서로 닿지 않은 채 노란 씨돌을 둘러싸고 떠 있음 (칸마다 손으로 찍음)
    p = dict(a='805500', b='4d3608', e='33250a', w='fff568', y='aba000', d='80791a')
    g = ['................',
         '.......aaab.....',
         '......aaabe..ab.',
         '.....aab.....aab',
         '.....ab..ww..abe',
         '.....be..wyd.abe',
         '..........d..be.',
         '................',
         '......ab..aab...',
         '.....wy..aabe...',
         '....ab...bbe....',
         '...ab...........',
         '..wy............',
         '.ab.............',
         'be..............']
    im = Image.new('RGBA', (N, N)); on = {(x, y): p[ch] for y, r in enumerate(g) for x, ch in enumerate(r) if ch != '.'}
    for (x, y) in on:
        for i in range(-1, 2):
            for j in range(-1, 2):
                q = (x + i, y + j)
                if 0 <= q[0] < N and 0 <= q[1] < N and q not in on: im.putpixel(q, OUT)
    for q, ch in on.items(): im.putpixel(q, hx(ch) + (255,))
    return im
def glass(im):
    """원래 굴절광 막대처럼 끝으로 갈수록 유리가 비침 (회백색 칸만)"""
    for y in range(N):
        for x in range(N):
            p = im.getpixel((x, y))
            if p[3] == 255 and p[0] == p[1] == p[2] and p[0] > 150: im.putpixel((x, y), p[:3] + (int(255 - 75 * np.clip(((x - y) + 6) / 20, 0, 1)),))
    return im
def sheet(): return [glass(prism()), ruin(), glass(lightdark(False)), glass(lightdark(True)), earth()]
if __name__ == '__main__':
    ims = sheet(); W = Image.new('RGBA', (18 * len(ims) + 2, 18), (90, 86, 80, 255))
    for k, im in enumerate(ims): W.alpha_composite(im, (1 + k * 18, 1))
    W.resize((W.width * 16, W.height * 16), 0).save('/tmp/o.png')
