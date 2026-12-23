# 기존 4성 8종 정밀 이펙트 엔진 (12-24): 스프라이트와 같은 촘촘함(0.5배), 번짐 없이 딱딱한 빛깔 단
import math, numpy as np
from PIL import Image, ImageDraw
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def ramp(*k, m=8):
    k = [hx(c) for c in k]; o = []
    for i in range(m):
        u = i/(m-1)*(len(k)-1); a = min(len(k)-2, int(u)); f = u-a; o.append([round(k[a][c]*(1-f)+k[a+1][c]*f) for c in range(3)])
    return np.array(o, np.uint8)
def h(i, s=0): x = math.sin(i*127.1+s*311.7+1.3)*43758.5453; return x-math.floor(x)
def ha(a, s=0): x = np.sin(a*127.1+s*311.7+1.3)*43758.5453; return x-np.floor(x)
def cl(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return cl((t-a)/(b-a))
def out(t, p=2.4): return 1-(1-cl(t))**p
def inn(t, p=2.): return cl(t)**p
class K:
    def __init__(s, n, m=None):
        m = m or n; s.w, s.hh = n, m; Y, X = np.mgrid[0:m, 0:n].astype(float); s.X, s.Y = X+.5-n/2, Y+.5-m/2; s.rgb = np.zeros((m, n, 3), np.uint8); s.a = np.zeros((m, n), bool)
    def img(s): return Image.fromarray(np.dstack([s.rgb, s.a.astype(np.uint8)*255]), 'RGBA')
    def lay(s, m, lv, rp, ol=None, under=False):
        if under: m = m & ~s.a
        if not m.any(): return
        if ol is not None:
            d = np.zeros_like(m); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]; d &= ~m
            if under: d &= ~s.a
            s.rgb[d] = ol if not isinstance(ol, str) else hx(ol); s.a |= d
        i = np.clip((np.broadcast_to(lv, m.shape)*len(rp)).astype(int), 0, len(rp)-1); s.rgb[m] = rp[i[m]]; s.a |= m
    # ── 바탕 도형
    def poly(s, P): im = Image.new('L', (s.w, s.hh)); ImageDraw.Draw(im).polygon([(x+s.w/2-.5, y+s.hh/2-.5) for x, y in P], fill=1, outline=1); return np.array(im) > 0
    def line(s, P, w=1): 
        im = Image.new('L', (s.w, s.hh)); q = [(x+s.w/2-.5, y+s.hh/2-.5) for x, y in P]
        if len(q) > 1: ImageDraw.Draw(im).line(q, fill=1, width=w)
        return np.array(im) > 0
    def ell(s, cx, cy, a, b=None): b = b or a; return ((s.X-cx)/max(a, .1))**2+((s.Y-cy)/max(b, .1))**2 <= 1
    def ball(s, cx, cy, r, rp, ol=None, lo=.15, hi=.95, sq=1, **kw):
        if r < .6: return
        d = ((s.X-cx)*.6+(s.Y-cy)*.8/sq)/r; s.lay(s.ell(cx, cy, r, r*sq), lo+(hi-lo)*(.5-d*.5), rp, ol, **kw)
    # ── 베기: 결이 살아 있는 초승달. a0→a1(도), 바깥 날이 가장 밝고 결마다 꼬리 길이가 다름
    def slash(s, t, R, a0, a1, w, rp, cx=0, cy=0, sq=1., rot=0, ol=None, dur=.5, grow=0, strands=1., white=.0):
        if t <= 0 or t >= 1: return
        R = R*(1+grow*t); c, d = math.cos(math.radians(rot)), math.sin(math.radians(rot)); x, y = s.X-cx, s.Y-cy; x, y = x*c+y*d, (-x*d+y*c)/sq; r = np.hypot(x, y)+1e-6; th = np.degrees(np.arctan2(y, x))
        S = 1 if a1 > a0 else -1; L = abs(a1-a0); u = np.mod((th-a0)*S+20, 360)/L-20/L; hd = out(t/dur, 2)*1.02; sp = hd*(1-out(seg(t, .30, 1), 1.6)); kst = ha(np.floor(r/1.7), 3)
        lsp = np.maximum(.02, sp*(1-.45*strands*kst*(.25+t))); q = (hd-u)/lsp; v = (R-r)/(w*R); pr = np.clip(q*7, 0, 1)**.5*np.clip(1-q, 0, 1)**.65*(1-.55*seg(t, .4, 1)); m = (q >= 0) & (q <= 1) & (v >= 0) & (v <= pr) & (v*w*R <= 60)
        gap = (ha(np.floor(r/1.7), 9) < .22*strands) & (q > .35) & (v > pr*.35); s.lay(m & ~gap, 1.04-v/np.maximum(pr, .05)*.62-np.clip(q, 0, 1)*.38+(kst-.5)*.14+white, rp, ol)
    # 깃털: 뿌리(cx,cy)에서 ang 쪽으로 L
    def feather(s, cx, cy, ang, L, W, rp, ol=None, curl=.0, under=False):
        if L < 3: return
        a = math.radians(ang); x, y = s.X-cx, s.Y-cy; l = x*math.cos(a)+y*math.sin(a); w = -x*math.sin(a)+y*math.cos(a)-curl*L*(np.clip(l/L, 0, 1)**2); u = np.clip(l/L, 0, 1); pr = W*np.sin(np.pi*np.clip(u, 0, 1)**.72)**.75
        m = (l >= 0) & (l <= L) & (np.abs(w) <= np.maximum(pr, .55)); cut = (np.mod(l+np.abs(w)*1.2, 7) < 1) & (np.abs(w) > pr*.45) & (u > .3); m &= ~cut
        lv = np.where(np.abs(w) < .6, .95, np.where(w < 0, .74, .46)-np.where(np.mod(l-np.abs(w)*1.3, 3) < 1, .13, 0)-.18*(1-u)); s.lay(m, lv, rp, ol, under=under)
    def rock(s, cx, cy, r, rot, seed, rp, ol=None, sq=1.):
        if r < 1: return
        n = 7; P = [(cx+math.cos(rot+i*2*math.pi/n)*r*(.72+.32*h(i, seed)), cy+math.sin(rot+i*2*math.pi/n)*r*sq*(.72+.32*h(i, seed))) for i in range(n)]; pk = (cx-r*.18, cy-r*.22*sq); m = s.poly(P); lv = np.full(m.shape, .4)
        for i in range(n):
            q = s.poly([pk, P[i], P[(i+1) % n]]); mx, my = (P[i][0]+P[(i+1) % n][0])/2-cx, (P[i][1]+P[(i+1) % n][1])/2-cy; lv[q] = .46-.40*(mx*.5+my*.85)/r+.06*(h(i, seed+4)-.5)
        s.lay(m, lv, rp, ol)
    def spark(s, cx, cy, r, rp, k=1.):
        """네 갈래 반짝임"""
        if r < 1: s.lay(s.ell(cx, cy, .8), .9, rp); return
        x, y = np.abs(s.X-cx), np.abs(s.Y-cy); f = (np.sqrt(x/r)+np.sqrt(y/r)); s.lay(f <= 1, 1.05-f*.55*k, rp)
    def puffs(s, L, rp, ol=None):
        """먼지·구름 덩이: 한 덩어리 외곽선"""
        m = np.zeros((s.hh, s.w), bool)
        for x, y, r in L:
            if r > .8: m |= s.ell(x, y, r, r*.85)
        s.lay(m, .2, rp, ol)
        for x, y, r in sorted(L, key=lambda q: q[1]):
            if r > .8: s.ball(x, y, r, rp, None, .12, .92, .85)
    def ring(s, r, sq, cy, w, rp, lo=.35, hi=1., cx=0, brk=0, seed=0, **kw):
        """바닥 고리 (안쪽이 어둡고 바깥이 밝음), brk: 끊어지는 정도"""
        if r < 1 or w <= .3: return
        x, y = s.X-cx, (s.Y-cy)/sq; q = np.hypot(x, y); v = (r-q)/w; m = (v >= 0) & (v <= 1)
        if brk > 0: th = np.floor((np.arctan2(y, x)+math.pi)*r*.16); m &= ha(th, seed+1) > brk*(.6+.6*v)
        s.lay(m, hi-(hi-lo)*v, rp, **kw)
    def burst(s, t, R, n, rp, cx=0, cy=0, sq=1., rot=0, seed=0, ol=None, core=True, w=.11):
        """폭발 빛살: 길이가 제각각인 바늘"""
        if t <= 0 or t >= 1: return
        r0, r1 = R*out(seg(t, .25, 1), 1.7), R*out(seg(t, 0, .55), 2.6)
        for i in range(n):
            a = rot+(i+.5*(h(i, seed)-.5))/n*2*math.pi; L = .52+.48*h(i, seed+2) if i % 2 else 1; A, B = r0*L, r1*L
            if B-A < 1.5: continue
            ww = max(.7, R*w*(1-t)*(1.15 if i % 2 == 0 else .7)); d = (math.cos(a), math.sin(a)*sq); p = (-math.sin(a), math.cos(a)*sq); M = A+(B-A)*.22
            P = [(cx+d[0]*A, cy+d[1]*A), (cx+d[0]*M+p[0]*ww, cy+d[1]*M+p[1]*ww), (cx+d[0]*B, cy+d[1]*B), (cx+d[0]*M-p[0]*ww, cy+d[1]*M-p[1]*ww)]; rr = np.hypot(s.X-cx, (s.Y-cy)/sq); s.lay(s.poly(P), 1.05-.6*(rr-A)/max(1, B-A), rp, ol)
        if core and t < .42: q = R*.34*(1-t*1.6); rr = np.hypot(s.X-cx, (s.Y-cy)/sq); s.lay(rr <= q, 1.15-.45*rr/max(q, .1), rp, ol)
    # ── 바닥 마법진: 그려지는 비율 pr, 룬 글자와 별 다각형
    def circle(s, R, sq, cy, pr, rp, rot=0, star=(6, 2), runes=18, fade=0, cx=0, seed=0, lv=.72):
        if pr <= 0 or fade >= 1: return
        F = lambda r, a: (cx+r*math.cos(a), cy+r*sq*math.sin(a)); M = np.zeros((s.hh, s.w), bool); B = M.copy()
        arc = lambda r, a, b: [F(r, a+(b-a)*i/72) for i in range(73)]
        B |= s.line(arc(R, rot, rot+2*math.pi*pr), 2); M |= s.line(arc(R*.80, -rot, -rot-2*math.pi*pr)); M |= s.line(arc(R*.76, -rot, -rot-2*math.pi*pr)); M |= s.line(arc(R*.34, rot, rot+2*math.pi*pr))
        for i in range(int(runes*pr)):                 # 룬: 고리 사이 작은 획 셋
            a = rot*.6+i/runes*2*math.pi; da = 2*math.pi/runes*.27
            for j in range(3):
                q = int(h(i*3+j, seed)*6); p = [((.84, -1), (.96, -1)), ((.84, 1), (.96, 1)), ((.84, -1), (.96, 1)), ((.96, -1), (.96, 1)), ((.84, -1), (.84, 1)), ((.90, -1), (.90, 1))][q]; M |= s.line([F(R*p[0][0], a+da*p[0][1]), F(R*p[1][0], a+da*p[1][1])])
        n, st = star; V = [F(R*.76, rot*1.4+i*2*math.pi/n) for i in range(n)]
        for i in range(n):
            f = cl(pr*1.6-.6*i/n)
            if f > 0: A, C = V[i], V[(i+st) % n]; M |= s.line([A, (A[0]+(C[0]-A[0])*f, A[1]+(C[1]-A[1])*f)])
            if pr > .75: B |= s.ell(*V[i], 3, 3*sq) 
        if fade > 0: k = ha(np.floor((s.X+s.Y*2)/3), 5) > fade; M &= k; B &= k
        s.lay(M, lv-.12, rp); s.lay(B, lv+.16, rp)
    def beam(s, cx, base, w, top, t, rp, ol=None, sp=60, lo=.35):
        """빛·불·물 기둥: 세로 결이 위로 흐름"""
        if w < 1: return
        Y = s.Y; f = np.clip((base-Y)/22, 0, 1); ww = w*(1+.55*(1-f)**2.2+.07*np.sin(Y*.16+t*26)+.05*np.sin(Y*.37-t*31)); x = (s.X-cx)/ww; m = (np.abs(x) <= 1) & (Y >= top) & (Y <= base+w*.22*np.sqrt(np.clip(1-x*x, 0, 1)))
        c = np.floor(s.X-cx); st = ha(c, 2)*.5+.5*ha(c*3+np.floor((Y+t*sp*4+ha(c, 7)*40)/13), 4); s.lay(m, 1.1-np.abs(x)**1.6*(.95-lo)-.30*st*np.abs(x)-np.clip((top+26-Y)/26, 0, 1)*.4, rp, ol)
    def cracks(s, R, sq, cy, pr, rp, dark, n=9, seed=0, cx=0, w=1, fade=0):
        """땅 갈라짐: 가지 치는 금, 안쪽이 빛남"""
        D = np.zeros((s.hh, s.w), bool); G = D.copy()
        for i in range(n):
            a = (i+.6*h(i, seed))/n*2*math.pi; L = R*(.6+.4*h(i, seed+1))*out(pr); P = [(cx, cy)]; r = 0; b = a
            while r < L: r += 6; b += (h(int(r)+i*9, seed+3)-.5)*.42; P.append((cx+math.cos(b)*r, cy+math.sin(b)*r*sq))
            if len(P) < 2: continue
            D |= s.line(P, w+2); G |= s.line(P[:max(2, int(len(P)*(1-fade)))], w)
            if len(P) > 4: q = P[len(P)//2]; bb = a+(.7 if i % 2 else -.7); D |= s.line([q, (q[0]+math.cos(bb)*R*.22*out(pr), q[1]+math.sin(bb)*R*.22*sq*out(pr))], w+1)
        s.lay(D, 0, dark)
        if fade < 1: s.lay(G, 1.02-np.hypot(s.X-cx, (s.Y-cy)/sq)/max(R, 1)*.6-fade*.5, rp)
    def flame(s, cx, base, w, H, t, rp, ol=None, seed=0, lean=0):
        """혀가 갈라지는 불꽃 (넋불에도 씀)"""
        if H < 2: return
        y = np.clip((base-s.Y)/H, 0, 1.2); x = s.X-cx-lean*y*H-np.sin(y*5.5-t*15+seed)*w*.32*y; pr = w*np.clip(1-y, 0, 1)**.7*(np.minimum(1, .5+y*4)); f = np.abs(x)/np.maximum(pr, .1); m = (f <= 1) & (y < 1) & (s.Y <= base)
        tg = (np.sin(x*.95+seed*2+np.floor(t*14))*.5+.5)*.22; m &= y < 1-tg*(f < 1); s.lay(m, 1.05-f*.55-y*.42, rp, ol)
    def splash(s, t, R, cx, base, rp, ol=None, n=13, H=1., seed=0, sq=.36):
        """물 왕관: 물줄기가 휘어 솟고 끝에 방울"""
        g = math.sin(math.pi*cl(t*1.02))**.8; s.ring(R*(.45+.6*out(t)), sq, base, max(1, R*.2*(1-t)), rp, .3, .9)
        for i in sorted(range(n), key=lambda i: math.sin(i/n*2*math.pi)):
            a = i/n*2*math.pi; r0 = R*(.42+.34*t); Hh = R*H*(.62+.5*h(i, seed))*g; bx, by = cx+math.cos(a)*r0, base+math.sin(a)*r0*sq; dx = math.cos(a)*R*(.18+.42*t)
            if Hh < 2: continue
            y = (by-s.Y)/Hh; xx = s.X-bx-dx*np.clip(y, 0, 1)**1.6; w = np.where(y < .82, R*.30*np.clip(1-y*1.25, 0, 1)**2.1+R*.035*np.clip(1-y, 0, 1)+1.3, 2.3); m = (y >= -.02) & (y <= 1) & (np.abs(xx) <= w); s.lay(m, .50-.30*xx/np.maximum(w, 1)+.30*y+.16*(np.mod(xx+y*9, 5) < 1)*(w > 4), rp, ol)
            if t > .3: s.drop(bx+dx*1.25, by-Hh*1.12+18*t*t, 1.9+1.4*h(i, 6), rp, ol)
    def drop(s, x, y, r, rp, ol=None): s.ball(x, y, r, rp, ol, .25, 1.1); s.lay(s.ell(x-r*.3, y-r*.35, max(.6, r*.28)), 1, rp)
    def bubble(s, x, y, r, rp):
        if r < 1.5: return
        d = np.hypot(s.X-x, s.Y-y); s.lay((d <= r) & (d > r-1.1), .55+.4*((s.X-x)+(s.Y-y) < 0), rp); s.lay(s.ell(x-r*.38, y-r*.42, max(.7, r*.2)), 1, rp); s.lay((d <= r-1.8) & (d > r-2.9) & (s.X > x+r*.25) & (s.Y > y), .6, rp)
    def note(s, x, y, z, rp, ol=None, two=False, rot=0):
        """음표 (z 크기): 기운 머리·대·꼬리"""
        c, d = math.cos(rot), math.sin(rot); T = lambda a, b: (x+(a*c-b*d)*z, y+(a*d+b*c)*z); m = np.zeros((s.hh, s.w), bool)
        for hx0 in ((-1.1, 1.3) if two else (0,)):
            q = T(hx0, 1); X, Y = s.X-q[0], s.Y-q[1]; aa = rot-.35; u, v = X*math.cos(aa)+Y*math.sin(aa), -X*math.sin(aa)+Y*math.cos(aa); m |= (u/(.85*z))**2+(v/(.6*z))**2 <= 1; m |= s.poly([T(hx0+.5, 1), T(hx0+.8, 1), T(hx0+.8, -2.3), T(hx0+.5, -2.3)])
        if two: m |= s.poly([T(-.6, -2.4), T(2.1, -2.9), T(2.1, -2.0), T(-.6, -1.5)])
        else: m |= s.poly([T(.6, -2.4), T(1.7, -1.3), T(1.75, -.1), T(1.35, -1.0), T(.6, -1.5)])
        s.lay(m, .82-.22*((s.Y-y)/z*.5+(s.X-x)/z*.3), rp, ol)
    def heart(s, x, y, r, rp, ol=None):
        if r < 1.5: return
        u, v = (s.X-x)/r, -(s.Y-y)/r+.15; s.lay((u*u+v*v-.55)**3-u*u*v**3*1.6 <= 0, .72-.35*u*.7+.3*v, rp, ol)
    def skull(s, x, y, r, bone, eye, ol, jaw=0., look=1):
        """옆으로 조금 튼 해골: 이마·광대·눈구멍·코·이"""
        s.lay(s.poly([(x-r*.42, y+r*.5), (x+r*.52, y+r*.5), (x+r*.46, y+r*(1.08+jaw)), (x-r*.3, y+r*(1.08+jaw))]), .42, bone, ol); d = ((s.X-x)*.55+(s.Y-y)*.75)/r
        s.lay(s.ell(x, y-r*.12, r*.92, r*.86) | s.poly([(x-r*.62, y+r*.2), (x+r*.72, y+r*.2), (x+r*.56, y+r*.76), (x-r*.44, y+r*.76)]), .66-d*.5, bone, ol); k = np.array([hx(ol)], np.uint8)
        for sx, g in ((-.36, 1), (.40, -1)):
            X, Y = (s.X-x)/r-sx-.05*look, (s.Y-y)/r-.12; m = ((X/.27)**2+(Y/.29)**2 <= 1) & (Y > -.16+g*X*.55); s.lay(m, 0, k); s.lay((np.abs(X-.03*look) < .10) & (np.abs(Y-.05) < .09), .75, eye)
        s.lay(s.poly([(x+r*.04, y+r*.36), (x+r*.16, y+r*.36), (x+r*.12, y+r*.54), (x+r*.02, y+r*.54)]), 0, k)
        for i in range(5): s.lay(s.line([(x+r*(-.3+i*.18), y+r*.68), (x+r*(-.3+i*.18), y+r*(.92+jaw))]), 0, k)
        if jaw > .1: s.lay(s.poly([(x-r*.34, y+r*.76), (x+r*.46, y+r*.76), (x+r*.42, y+r*(.76+jaw)), (x-r*.3, y+r*(.76+jaw))]), 0, k)
    def wing(s, x, y, side, spread, L, rp, ol=None, n=9):
        """깃 부채 날개: 뒤 긴깃 → 앞 덮깃"""
        for row, (k, ln, w) in enumerate(((n, 1., 4.6), (n-2, .62, 4.2), (n-4, .34, 3.8))):
            for i in range(k):
                u = i/(k-1); a = -90+side*(12+spread*(.14+.86*u)*96); ll = L*ln*(1-.42*u**1.5); s.feather(x+side*u*L*.05, y+u*L*.10, a, ll, w*L/60, rp, ol, side*.10)
    def shaft(s, P, w, rp, ol=None): s.lay(s.line(P, w), .8, rp, ol)
