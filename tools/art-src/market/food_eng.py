# 현대 도시 음식 정밀 도트 엔진 (12-28, 사용자 요청: 햄버거·치킨 같은 음식 도트를 더 자세하게)
#  summoner/epic/eng4.py(4성 소환수와 같은 엔진)를 32x32 칸에 맞춰 씀 — 게임에서는 0.5배로 16칸 자리에 그려짐
#  그림 함수는 c(캔버스)를 받아 모양을 얹고 끝. 재질은 rp(바탕색)로 만든 7단 빛깔(외곽선~반짝)
import os, sys, math, colorsys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'summoner', 'epic'))
import eng4
from eng4 import Canvas, noise, scales, scallop, fur, grad, add, hx, np, Image
eng4.PX = 1; eng4.PY = 1
W = H = 32
def _mix(a, b, t): return tuple(int(round(p + (q - p) * t)) for p, q in zip(a, b))
def rp(col, lo=1.0, hi=1.0, line=None):
    """바탕색 하나 → 외곽선·아주 짙음·그늘·바탕·밝음·빛·반짝. 그늘은 붉은 쪽, 빛은 노란 쪽으로 (파랑·초록은 저마다 이웃 빛깔로)"""
    if isinstance(col, str): col = hx(col)
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in col])
    def at(dl, dh, ds=0.0):
        H = h
        if s > .06:
            deg = h * 360
            if deg < 60 or deg > 330: H = (h - dh * (1 if dl < 0 else -1)) % 1         # 따뜻한 빛깔: 그늘 → 붉게, 빛 → 노랗게
            elif deg < 170: H = h + dh * (1 if dl < 0 else -1)                          # 초록: 그늘 → 푸르게, 빛 → 노랗게
            else: H = h + dh * (.5 if dl < 0 else -.5)
        return tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(H, min(.985, max(.05, l + dl)), min(1, max(0, s + ds))))
    room = 1 - l
    hh, sv, vv = colorsys.rgb_to_hsv(*[v / 255 for v in col])
    def dn(k, ds, dh):                                                          # 그늘은 채도를 조금만 올려 어둡게 (흰 것이 주황으로 물들지 않게)
        H = hh; deg = hh * 360
        if sv > .12: H = ((hh - dh) if (deg < 60 or deg > 330) else (hh + dh)) % 1
        return tuple(int(round(v * 255)) for v in colorsys.hsv_to_rgb(H, min(1, sv * (1 + ds) + ds * (.6 if sv > .02 and (deg < 70 or deg > 330) else .35)), vv * k))
    d3 = dn(1 - .19 * lo, .10, .014); d2 = dn(1 - .41 * lo, .20, .028); d1 = dn(1 - .64 * lo, .26, .04)
    warm = s > .25 and (h * 360 < 60 or h * 360 > 330)
    h1 = at(room * .24 * hi, .02 + (.012 if warm else 0), .06 if s > .2 else 0); h2 = at(room * .46 * hi, .032 if warm else .03, .08 if s > .2 else 0); h3 = at(room * .78 * hi, .05 if warm else .035, .1 if s > .2 else 0)
    o = hx(line) if line else _mix(d1, (26, 14, 20), .35)
    return [o, d2, d3, tuple(col), h1, h2, h3]
E_ = lambda col: [tuple(hx(col) if isinstance(col, str) else col)] * 7      # 한 빛깔

class Food(Canvas):
    def __init__(s): super().__init__(W, H); s.M = {}; s.n = 0
    def m(s, col, **k):
        """빛깔 → 재질 이름 (같은 빛깔은 한 번만)"""
        if isinstance(col, list): key = str(col)
        else: key = str(col) + str(sorted(k.items()))
        if key not in s.M: s.M[key] = col if isinstance(col, list) else rp(col, **k)
        return key
    def P(s, pts, col, smooth=True, **k): return s.poly(pts, s.m(col), smooth=smooth, **k)
    def O(s, x, y, rx, ry, col, **k): return s.ell(x, y, rx, ry, s.m(col), **k)
    def LM(s, pts, col, r=None, **k): return s.limb([(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts], s.m(col), **k)
    def Q(s, pts, col, **k): k.setdefault('gain', .5); return s.poly([(x, y, 's') for x, y in pts], s.m(col), smooth=False, **k)   # 모난 판
    def B(s, x0, y0, x1, y1, col, **k): return s.Q([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, **k)
    def F(s, pts, col, lum=.6, smooth=True, **k):                       # 평평하게 한 단으로 칠한 무늬
        k.setdefault('line', False); k.setdefault('shadow', 0); return s.poly(pts, s.m(col), smooth=smooth, flat=lum, **k)
    def FO(s, x, y, rx, ry, col, lum=.6, **k):
        k.setdefault('line', False); k.setdefault('shadow', 0); return s.ell(x, y, rx, ry, s.m(col), flat=lum, **k)
    def FL(s, pts, col, r=.5, lum=.6, **k):
        k.setdefault('line', False); k.setdefault('shadow', 0); return s.limb([(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts], s.m(col), flat=lum, **k)
    def dots(s, pts, *cols):
        """한 칸짜리 점들. cols가 둘이면 번갈아"""
        for i, (x, y) in enumerate(pts): s.stamp(x, y, ['a'], {'a': hx(cols[i % len(cols)]) if isinstance(cols[i % len(cols)], str) else cols[i % len(cols)]})
    def grid(self_, x_, y_, rows, **pal): self_.stamp(x_, y_, rows, {k: hx(v) if isinstance(v, str) else v for k, v in pal.items()})
    def RING(s, x, y, rx, ry, t, col, ang=0, **k):                         # 고리 (안이 뚫림)
        def e(a, b): 
            r = math.radians(ang); return [(x+a*math.cos(u)*math.cos(r)-b*math.sin(u)*math.sin(r), y+a*math.cos(u)*math.sin(r)+b*math.sin(u)*math.cos(r)) for u in np.linspace(0, 2*math.pi, 40, endpoint=False)]
        return s._put(s._fill([e(rx, ry)]) & (1 - s._fill([e(rx-t, ry-t)])), s.m(col), **k)
    def V(s, x, y0, y1, w=.4, d=.18): s.line([(x, y0), (x, y1)], w, d)       # 세로 빛줄기
    def cut(s, pts, smooth=True):                                            # 도려내기 (베어 문 자국·뚫린 곳)
        m = s._fill([eng4.cr(pts) if smooth else pts]) > 0; s.pid[m] = 0; s.lum[m] = 0
def circ(x, y, r, n=14, ry=None): return [(x+r*math.cos(a), y+(ry or r)*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
def make(fn):
    c = Food(); fn(c); a = c.render(c.M); im = Image.fromarray(a, 'RGBA'); b = im.getbbox(); return im.crop(b)
def rnd(i): return (math.sin(i * 127.1 + 3.7) * 43758.5453) % 1.0
def sheet(ims, cols=8, z=8, bg=(70, 74, 80), names=None):
    from PIL import ImageDraw
    r = (len(ims) + cols - 1) // cols; o = Image.new('RGBA', (cols * 36 * z, r * 36 * z), bg + (255,))
    for i, im in enumerate(ims): o.alpha_composite(im.resize((im.width * z, im.height * z), 0), ((i % cols) * 36 * z + (36 - im.width) // 2 * z, (i // cols) * 36 * z + (36 - im.height) // 2 * z))
    return o
