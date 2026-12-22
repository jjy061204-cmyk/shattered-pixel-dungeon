# 사람 모습 4성의 공용 부위 (얼굴·머리카락·날개)
from eng4 import *
SKIN = ramp('#4a1c26','#96525a','#c98476','#f0b89c','#fdd8bc','#ffecd8','#fffaf2')
def face(c, x, y, eye, hair_dark, lash='#3a1420', blush='#f29a8c', mouth='#b4504c', closed=False, sing=False):
    P = {'L': hx(lash), 'D': hx(eye[0]), 'I': hx(eye[1]), 'W': (255, 255, 255), 'B': hx(blush), 'm': hx(mouth), 'M': hx('#7a2030'), 'b': hx(hair_dark)}
    if closed: g = ['.bb...bb.', '.........', '.........', '.........', 'LLL...LLL', 'B.......B', '....m....']
    else: g = ['.bb...bb.', 'LLLL..LLL', 'LWD...WDL', '.DI...DI.', '.II...II.', 'B.......B', '....m....']
    if sing: g = g[:5] + ['B..MM...B', '...mm....']
    c.stamp(x, y, g, P)
def wing(c, sx, sy, ex, ey, wx, wy, a0, a1, prim, sec, ms, mc, tip, n=8, m=6, wd=2.0, lb=0.0, lnk=(1.0, .72), sang=None):
    # 어깨 s → 팔꿈치 e → 손목 w. 첫째날개깃은 손목에서 a0(바깥 위)~a1(아래)로 부챗살, 둘째날개깃은 팔뚝을 따라
    for i in range(m):                                     # 둘째날개깃 (몸 쪽부터)
        t = i/(m-1); bx = ex*(1-t)+wx*t if t > .25 else sx*(1-t*4)*.5 + ex*(1-(1-t*4)*.5); by = ey*(1-t)+wy*t if t > .25 else sy*(1-t*4)*.5 + ey*(1-(1-t*4)*.5)
        c.feather(bx, by, (sang if sang is not None else a1)*(1-t*.5)+a1*t*.5, sec*(0.85+.2*t), wd*1.05, ms, tip=tip, lb=lb+.06, shadow=.08)
    for i in range(n):                                     # 첫째날개깃 (아래에서 위로)
        t = i/(n-1); a = a1*(1-t)+a0*t
        c.feather(wx, wy, a, prim*(lnk[1]*(1-t)+lnk[0]*t)*(1-.10*(t > .9)), wd, ms, tip=tip, curve=0.0, lb=lb+.04, shadow=.10)
    for i in range(n+m-3):                                 # 덮깃 두 줄
        t = i/(n+m-4)
        if t < .5: bx, by = sx+(ex-sx)*t*2, sy+(ey-sy)*t*2
        else: bx, by = ex+(wx-ex)*(t-.5)*2, ey+(wy-ey)*(t-.5)*2
        a = (sang if sang is not None else a1)*(1-t)+(a0*.45+a1*.55)*t
        c.feather(bx, by, a, sec*.56, wd*1.15, mc, lb=lb+.12, shaft=False, shadow=.12)
    c.limb([(sx, sy, wd*1.25), (ex, ey, wd*1.1), (wx, wy, wd*.95)], mc, R=wd*1.2, lb=lb+.10, pat=scallop(2.6, .2, 90), shadow=.24)

def wing2(c, bone, fan, ms, mc, tip, n=11, wd=2.6, lb=0.0, rows=((.60, .06), (.36, .16)), cov=None):
    # 뼈대 bone = [(x,y) 어깨, 팔꿈치, 손목]. fan = [(t, 각도, 길이)] 를 이어 깃을 한 줄로 고르게 펼침 (손목 끝 깃부터 몸 쪽으로)
    P = cr(bone, closed=False, n=12)
    def at(t):
        k = min(len(P)-1.001, max(0, t*(len(P)-1))); i = int(k); f = k-i
        return P[i][0]*(1-f)+P[i+1][0]*f, P[i][1]*(1-f)+P[i+1][1]*f
    def F(t):
        for (a, b) in zip(fan[:-1], fan[1:]):
            if a[0] <= t <= b[0]:
                f = (t-a[0])/(b[0]-a[0]); return a[1]*(1-f)+b[1]*f, a[2]*(1-f)+b[2]*f
        return fan[-1][1:]
    for i in range(n):                          # 큰 깃: 바깥(1.35)에서 몸 쪽(0)으로 덮어 감
        t = 1.35*(1-i/(n-1)); x, y = at(min(1, t)); a, l = F(min(t, fan[-1][0]))
        c.feather(x, y, a, l, wd, ms, tip=tip, lb=lb+.07, shadow=.06)
    for row, (k, dl) in enumerate(rows):   # 덮깃 두 줄
        m = cov or max(4, n-2-row)
        for i in range(m):
            t = 1.2*(1-i/(m-1)); x, y = at(min(1, t)); a, l = F(min(t, fan[-1][0]))
            c.feather(x, y, a, l*k, wd*1.12, mc, lb=lb+dl, shaft=False, shadow=.14)
    c.limb([(x, y, wd*(1.15-.25*i/2)) for i, (x, y) in enumerate(bone)], mc, R=wd*1.2, lb=lb+.24, shadow=.2)
