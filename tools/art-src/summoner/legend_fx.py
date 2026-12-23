# 5성 전설 8명 전용 공격 이펙트 (12-24, 2판: 마법·활은 검격 호를 쓰지 않음, 검격은 작게, 안쪽·연기·안개·방패는 반투명 — 사용자 요청) — 5성 도트와 같은 굵기(게임에서 0.5배), 128x128칸 14장 x 4줄 + 투사체 64x32 6장
#  effects/legend/<이름>.png  줄: 0 휘두르기1 · 1 휘두르기2(지팡이·활은 쏘는 순간) · 2 명중 · 3 네 번째 공격 마무리
#  effects/legend/bolt.png    투사체 (줄 차례 ORDER)
#  좌표: 칸 가운데 = 맞는 적, 오른쪽을 보고 때림 → 때리는 쪽은 x=-32 (한 칸 = 32도트). 쏘는 순간 줄은 칸 가운데 = 쏘는 사람
#  python3 legend_fx.py write | python3 legend_fx.py 확인.png [이름…]
import math, os, sys
import numpy as np, tone
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'effects', 'legend')
ORDER = ['astrea', 'lunaris', 'elysia', 'garon', 'silphina', 'barkan', 'kael', 'freya']; FR = 14; D = math.pi/180
def rp(*c): return np.array([(int(q[:2], 16), int(q[2:4], 16), int(q[4:], 16)) for q in c], np.uint8)
BLUE = rp('14205a', '2848a8', '4878e0', '78b0ff', 'b0dcff', 'e4f6ff', 'ffffff'); GOLD = rp('5a3008', 'a86414', 'e0a028', 'ffcc48', 'ffe68c', 'fffad4', 'ffffff')
AMB = rp('8a4010', 'c86818', 'f89830', 'ffb84c', 'ffd484', 'ffe8b8', 'fff4dc')
VIO = rp('1c0c48', '44209c', '7440d8', 'a474ff', 'd0b0ff', 'f0e0ff', 'ffffff'); NEB = rp('140a38', '2c1670', '5028a4', '8440d0', 'd060e0', 'ff98e0', 'ffe0f8')
HOLY = rp('8a5c28', 'c89040', 'f0c060', 'ffe090', 'fff2c4', 'fffcec', 'ffffff'); FEA = rp('8c7488', 'b8a4b4', 'dccfd6', 'f2e8e6', 'fff8f0', 'ffffff', 'ffffff')
FIRE = rp('2c0410', '80101c', 'c82820', 'f05c28', 'ff9c3c', 'ffdc78', 'fff8dc'); ROCK = rp('1a1216', '382c30', '5c4c4c', '8a7464', 'bca488', 'e4d4b4', 'fff4dc')
WIND = rp('083820', '10704c', '28a868', '60dc90', 'a4f8b8', 'dcffdc', 'ffffff'); LEAF = rp('0c3010', '1c6420', '409830', '78c840', 'b8ec60', 'ecffa8', 'ffffff'); WOOD = rp('2c1808', '64381c', '9c6430', 'd09c58', 'f0d090', 'fff4d0', 'ffffff')
STEEL = rp('101c48', '283c88', '4868c0', '7ca0e8', 'b4d0ff', 'e4f0ff', 'ffffff'); SHAD = rp('0c0618', '28143c', '4c2870', '7c44ac', 'b078e8', 'e0b8ff', 'ffffff')
RED = rp('30040c', '8c0c28', 'd42044', 'ff5068', 'ff98a0', 'ffd8d8', 'ffffff'); ICE = rp('0c2c60', '1c5ca8', '3c98dc', '74ccf8', 'b0ecff', 'e4fcff', 'ffffff'); METAL = rp('181c30', '3c4460', '6c7898', 'a4b0cc', 'd4dcec', 'f4f8ff', 'ffffff')
BAY = np.array([[0, 2], [3, 1]])/4-.375
def hs(i, s=0): return ((int(i)*73856093) ^ (int(s)*19349663+0x5bd1)) % 9973/9973
def seg(t, a, b): return min(1., max(0., (t-a)/(b-a)))
def eo(t, p=2.4): return 1-(1-t)**p
def lat(ix, iy, s): return ((ix.astype(np.int64)*374761393+iy.astype(np.int64)*668265263+s*974711) ^ 0x2545F491) % 10007/10007
def n2(x, y, s=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x-ix, y-iy; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
    return (lat(ix, iy, s)*(1-fx)+lat(ix+1, iy, s)*fx)*(1-fy)+(lat(ix, iy+1, s)*(1-fx)+lat(ix+1, iy+1, s)*fx)*fy
class C:
    def __init__(s, w=128, h=128, q=1):      # q=2: 같은 그림을 두 배 굵은 도트로
        s.w, s.h = w, h; s.a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; s.q = q; s.X, s.Y = (xx+.5-w/2)*q, (yy+.5-h/2)*q; s.B = BAY[yy % 2, xx % 2]; s.al = 1.
    def mix(s, m, col, al):
        """반투명 겹치기: 밑그림 위에 col을 al만큼"""
        A = np.broadcast_to(np.asarray(al, float), m.shape)[m][:, None]; B = s.a[m, 3:4]/255.; O = A+B*(1-A); s.a[m, :3] = np.round((col*A+s.a[m, :3]*B*(1-A))/np.maximum(O, 1e-6)); s.a[m, 3] = np.round(O[:, 0]*255)
    def lay(s, m, v, R, ol=False, di=.8, al=None):
        """m 자리에 밝기 v(0~1)를 빛깔 사다리 R 일곱 단으로. ol: 가장 짙은 단 외곽선"""
        if not m.any(): return
        if ol:
            q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= ~m
            s.mix(q, R[0 if s.al >= .7 and al is None else 1].astype(float), s.al if al is None else float(np.max(np.where(m, al, 0)))*.8)
        k = np.clip(np.floor(1+np.broadcast_to(v, m.shape)*5.99+s.B*di), 1, 6).astype(int); A = np.broadcast_to(np.asarray(s.al if al is None else al, float), m.shape)
        if (R is HOLY or R is GOLD) and A[m].max() < .7: R = AMB; A = np.minimum(A+.08, .69)      # 금빛은 바닥과 섞이면 올리브색이 되어 호박빛으로
        # 비치는 칸은 흰빛·먹빛이 바닥과 섞여 탁해지지 않게 가운데 단의 맑은 빛깔만, 채도를 올려서 (연기·먼지는 그대로)
        thin = (A < .7) & (R is not SHAD) & (R is not ROCK); col = R[np.where(thin, 2+np.round((k-1)*.4).astype(int), k)[m]].astype(float); g = col.mean(1, keepdims=True); vivid = np.clip(g*1.04+(col-g)*1.55, 0, 255); s.mix(m, np.where(thin[m][:, None], vivid, col), A)
    def loc(s, x, y, ang): dx, dy = s.X-x, s.Y-y; c, n = math.cos(ang), math.sin(ang); return dx*c+dy*n, -dx*n+dy*c
    # ── 칼바람
    def slash(s, x, y, R, head, L, w, ramp, rot=0, sq=1., d=1, er=0., seed=0, gain=0., ol=True, sharp=.10, thin=0.):
        """초승달 칼바람: head(각도)가 앞, 뒤로 L만큼 꼬리. 바깥 날이 희고 안쪽·꼬리로 짙어지며 결을 따라 갈라짐"""
        u, v = s.loc(x, y, rot); v = v/sq; r = np.hypot(u, v); a = np.arctan2(v, u); q = np.mod((head-a)*d, 2*math.pi); p = q/max(L, .01)
        pr = np.where(p < sharp, np.sqrt(np.clip(p/sharp, 0, 1)), np.clip((1-p)/(1-sharp), 0, 1)**.8); W = np.maximum(w*pr, .01); e = (R-r)/W
        st = n2(r*.62+seed*7, q*1.6, seed); fine = n2(r*1.3+seed*3, q*.9, seed+5)
        m = (p <= 1) & (e >= 0) & (e <= 1-.62*st*np.clip(p*1.3, 0, 1)) & (W > .8)
        if er > 0: m &= (fine*.75+(1-p)*.45) > er*1.25
        v = 1.06+gain-.95*np.clip(e, 0, 1)**.75-.42*p-.30*(fine > .62)*np.clip(p*2, 0, 1)*(e > .18); s.lay(m, v, ramp, ol, al=None if thin <= 0 else np.where((e < .30) & (p < .72), 1., np.where(e < .62, 1-thin*.65, 1-thin)))
    def cut(s, x, y, ang, L, w, ramp, t, ol=True):
        """한 줄 베인 자국: 뻗고 → 벌어지고 → 가늘어지며 사라짐"""
        u, v = s.loc(x, y, ang); k = eo(seg(t, 0, .3)); tail = eo(seg(t, .45, 1), 1.6); a, b = -L+2*L*tail*.55, -L+2*L*k; W = w*(seg(t, 0, .25)*.6+.4)*(1-seg(t, .4, 1))**.8
        if W < .3 or b-a < 2: return
        q = np.clip((u-a)/(b-a), 0, 1); pr = np.maximum(np.sin(math.pi*q**.8), 0)**.8*W; m = (u >= a) & (u <= b) & (np.abs(v) <= pr+.15+.6*(s.q-1)); s.lay(m, 1.05-.75*(np.abs(v)/np.maximum(pr, .4))**1.3-.1*(v > 0), ramp, ol)
    def streak(s, x, y, ang, r0, r1, w, ramp, v0=1., v1=.35, ol=False):
        """가운데에서 바깥으로 뻗는 빛살 (안쪽이 굵고 끝이 뾰족)"""
        if r1-r0 < 5: return
        u, v = s.loc(x, y, ang); q = np.clip((u-r0)/(r1-r0), 0, 1); m = (u >= r0) & (u <= r1) & (np.abs(v) <= w*np.minimum(1, q*4+(.3 if r0 < 4 else .05))*(1-q)**.8*1.1+.1+.6*(s.q-1)); s.lay(m, v0+(v1-v0)*q, ramp, ol)
    # ── 빛
    def glint(s, x, y, r, ramp=GOLD, rot=0, asp=1., ol=False):
        if r < .8: return
        u, v = s.loc(x, y, rot); n = np.sqrt(np.abs(u)/r)+np.sqrt(np.abs(v)/(r*asp)); s.lay(n <= 1, 1.15-.75*n, ramp, ol)
    def orb(s, x, y, r, ramp, ol=True, lo=.25):
        if r < .7: return
        d = np.hypot(s.X-x, s.Y-y)/r; h = np.hypot(s.X-x+r*.3, s.Y-y+r*.35)/r; s.lay(d <= 1, np.clip(1.15-h*(1-lo), 0, 1), ramp, ol)
    def ring(s, x, y, R, w, ramp, sq=1., er=0., seed=0, rot=0, v=1., ol=False, a0=0, a1=7):
        if R < 1 or w < .3: return
        if s.q > 1: w = max(w, s.q*1.15)
        u, q = s.loc(x, y, rot); q = q/sq; r = np.hypot(u, q); a = np.mod(np.arctan2(q, u)-a0, 2*math.pi); e = (R-r)/w; m = (e >= 0) & (e <= 1) & (a <= a1)
        if er > 0: m &= n2(np.cos(a)*4+seed*9, np.sin(a)*4+r*.25, seed) > er
        s.lay(m, v-.6*e, ramp, ol)
    def burst(s, x, y, R, n, ramp, rot=0, seed=0, inner=.36, v=1., ol=True, hole=0.):
        """들쭉날쭉한 충격 별"""
        if R < 2: return
        dx, dy = s.X-x, s.Y-y; r = np.hypot(dx, dy); a = np.mod(np.arctan2(dy, dx)-rot, 2*math.pi)/(2*math.pi)*n; i = np.floor(a); f = np.abs(a-i-.5)*2; le = np.array([.45+.35*hs(k, seed) if k % 2 else 1-.34*hs(k, seed+2) for k in range(n)])[np.clip(i, 0, n-1).astype(int)]
        lim = R*(inner+(le-inner)*(1-f)**1.6); m = (r <= lim) & (r >= R*hole); s.lay(m, v+.1-.85*(r/np.maximum(lim, .1))**1.4*(.5+.5*r/R), ramp, ol)
    def star(s, x, y, R, ramp=GOLD, rot=-90*D, inner=.46, ol=True, dim=0):
        """다섯 모 별: 모서리마다 밝은 면과 어두운 면"""
        if R < 1.6: s.glint(x, y, max(1, R), ramp); return
        dx, dy = s.X-x, s.Y-y; r = np.hypot(dx, dy); a = np.mod(np.arctan2(dy, dx)-rot, 2*math.pi/5); h = math.pi/5; f = np.where(a < h, a, 2*h-a)
        lim = R*inner*math.sin(h)/(np.sin(f)*(1-inner*math.cos(h))+inner*math.sin(h)*np.cos(f)); m = r <= lim; s.lay(m, np.where(a < h, .62, .92)-dim+.25*(r < R*.25), ramp, ol, .3)
    def moon(s, x, y, R, ramp, rot=0, k=.42, ol=True):
        u, v = s.loc(x, y, rot); m = (np.hypot(u, v) <= R) & (np.hypot(u-R*k, v) > R*.82); s.lay(m, 1.0-.55*(u+R)/(R*1.4)+.12*(n2(s.X*.35, s.Y*.35, 4) > .6), ramp, ol)
    # ── 조각
    def shard(s, x, y, ang, L, W, ramp, pk=.32, ol=True, dim=0.):
        """수정 조각: 밝은 면 / 어두운 면 / 가운데 능선. (x,y)가 밑동"""
        if L < 2: return
        u, v = s.loc(x, y, ang); q = u/L; pr = np.where(q < pk, .35+.65*q/pk, (1-q)/(1-pk))*W; m = (q >= 0) & (q <= 1) & (np.abs(v) <= pr+.1); lit = -1 if math.cos(ang) >= 0 else 1
        s.lay(m, np.where(v*lit > 0, .80, .36)+.2*q-dim+.3*(np.abs(v) < .6)+.18*(np.abs(v)*1. > pr-1.1)*(v*lit > 0), ramp, ol, .35)
    def feather(s, x, y, ang, L, ramp=FEA, ol=True, bend=.12, wd=.20):
        if L < 3: return
        u, v = s.loc(x, y, ang); v = v+bend*(u*(L-u))/L; q = u/L; pr = L*wd*np.maximum(np.sin(math.pi*np.clip(q, 0, 1)**.7), 0)**.7; m = (q >= 0) & (q <= 1) & (np.abs(v) <= pr) & ~((np.mod(u-np.abs(v), 5) < .9) & (np.abs(v) > pr*.55)); s.lay(m, np.where(v < 0, .85, .5)-.35*(np.abs(v) < .5)+.1*q, ramp, ol, .3)
    def leaf(s, x, y, ang, L, ramp=LEAF, ol=True):
        if L < 2: return
        u, v = s.loc(x, y, ang); q = u/L+.5; pr = L*.27*np.maximum(np.sin(math.pi*np.clip(q, 0, 1)), 0)**.8; m = (q >= 0) & (q <= 1) & (np.abs(v) <= pr); s.lay(m, np.where(v < 0, .8, .45)-.3*(np.abs(v) < .5), ramp, ol, .3)
    def rock(s, x, y, r, seed=0, rot=0, ramp=ROCK, glow=None):
        if r < 1: return
        dx, dy = s.X-x, s.Y-y; a = np.mod(np.arctan2(dy, dx)-rot, 2*math.pi)/(2*math.pi)*6; i = np.floor(a).astype(int) % 6; f = a-np.floor(a); le = np.array([.58+.5*hs(k, seed) for k in range(6)]); lim = r*(le[i]*(1-f)+le[(i+1) % 6]*f)
        th = (i+.5)/6*2*math.pi+rot; s.lay(np.hypot(dx, dy) <= lim, .5-.38*(np.cos(th)*.6+np.sin(th)*.8)+.12*(np.hypot(dx+r*.2, dy+r*.3) < r*.3), ramp, True, .3)
        if glow is not None and r > 3: s.lay((np.hypot(dx, dy) <= lim*.8) & (np.abs(np.sin(a*2.1+seed)*2+dy*.5) < .5), .75, glow)
    def puff(s, x, y, r, ramp, er=0., seed=0, ol=False, hi=.75):
        if r < 1: return
        dx, dy = s.X-x, s.Y-y; k = n2(s.X*.22+seed*5, s.Y*.22, seed); d = np.hypot(dx, dy)/(r*(.78+.35*k)); m = d <= 1
        if er > 0: m &= n2(s.X*.33+seed, s.Y*.33+seed*3, seed+7) > er
        s.lay(m, hi*(.62-.42*(dx*.6+dy*.8)/r)+.12*(k > .55), ramp, ol)
    def tongue(s, x, y, h, w, ramp, ph=0.):
        """불길 한 갈래: 밑이 넓고 끝이 휘며 뾰족"""
        if h < 2: return
        q = (y-s.Y)/h; cx = x+np.sin(q*3.1+ph)*w*.55*np.clip(q, 0, 1); pr = w*np.clip(1-q, 0, 1)**.75*np.clip(.55+q*2, 0, 1); d = np.abs(s.X-cx)/np.maximum(pr, .3); m = (q >= 0) & (q <= 1) & (d <= 1); s.lay(m, 1.05-.55*d-.55*q, ramp, True)
    def poly(s, P, w, ramp, v=.9, ol=False, taper=True):
        """꺾인 줄 (금·번개·별자리)"""
        m = np.zeros((s.h, s.w), bool); n = len(P)-1
        for i in range(n):
            (x0, y0), (x1, y1) = P[i], P[i+1]; dx, dy = x1-x0, y1-y0; L = max(1e-6, dx*dx+dy*dy); q = np.clip(((s.X-x0)*dx+(s.Y-y0)*dy)/L, 0, 1); m |= np.hypot(s.X-x0-q*dx, s.Y-y0-q*dy) <= np.maximum(.55*s.q, w/2*(1-(i+q)/n*(.85 if taper else 0)))
        s.lay(m, v, ramp, ol)
    def flake(s, x, y, R, ramp=ICE, rot=0, ol=True):
        """눈꽃: 여섯 가지와 곁가지"""
        if R < 2.2: s.glint(x, y, max(1, R), ramp); return
        m = np.zeros((s.h, s.w), bool)
        for k in range(6):
            u, v = s.loc(x, y, rot+k*60*D); m |= (u >= 0) & (u <= R) & (np.abs(v) <= .6*s.q)
            for f, l in ((.5, .34), (.76, .22)):
                w = np.abs(v); e = (u-R*f)-w*.62; m |= (np.abs(e) <= .7*s.q) & (w <= R*l) & (u > 0)
        s.lay(m, 1.0-.35*np.hypot(s.X-x, s.Y-y)/R, ramp, ol and R >= 9, .3)
    def bits(s, t, n, R, fn, seed=0, grav=0., x=0, y=0, sp=(0, 360), r0=.12, life=(.55, 1.)):
        """n개를 흩뿌림: fn(x, y, 각도, 남은 크기 1→0, i)"""
        for i in range(n):
            lf = life[0]+(life[1]-life[0])*hs(i, seed+3); q = (t-.13*hs(i, seed+9))/lf
            if not 0 < q < 1: continue
            a = (sp[0]+(sp[1]-sp[0])*((i+.75*hs(i, seed))/n))*D; r = R*(r0+(1-r0)*eo(q)*(.5+.55*hs(i, seed+1))); fn(x+math.cos(a)*r, y+math.sin(a)*r+grav*q*q*R, a, min(1, (1-q)*2.2), i)
def crackpts(a, L, seed, n=6, sq=.5, y=14):
    P = [(0, y)]; x0 = 0; r = 0
    for k in range(1, n+1): r = L*k/n; b = a+(hs(k, seed)-.5)*.75; P.append((math.cos(b)*r, y+math.sin(b)*r*sq))
    return P
S45 = 45*D
# ───────────────────────── 아스트레아: 검성 — 푸른 빛의 얇고 빠른 검격, 금빛 섬광
def as_a(c, t, d=1, sq=.92):
    # 짧고 날카로운 검격: 날 끝만 또렷하고 안쪽은 비침
    k = eo(seg(t, 0, .40), 1.7); h = (-105+165*k)*D; er = seg(t, .40, .95); P = lambda R, a: (-28+R*math.cos(a), R*sq*math.sin(a)*d)
    c.slash(-28, 0, 38, h*d, min(k*2.8, 2.2)+.01, 12, BLUE, 0, sq, d, er, 1, .02, True, .10, .62); c.slash(-28, 0, 29, (h-10*D)*d, min(k*2, 1.5)+.01, 3, GOLD, 0, sq, d, er*1.1, 3, 0, False)
    for i in range(6):
        a = (-85+i*26)*D; q = seg(t, .08+i*.045, .5+i*.06)
        if 0 < q < 1: x, y = P(40+7*eo(q), a); c.glint(x, y, 3.8*math.sin(math.pi*q)*(1 if i % 3 else 1.5), GOLD if i % 2 else BLUE)
    if t < .45: x, y = P(36, h); c.glint(x, y, 10*(1-t*1.5), BLUE, 0, 1, True)
def as_b(c, t): as_a(c, t, -1, .72)
def as_hit(c, t):
    c.al = .55; c.ring(0, 0, 8+20*eo(t), 4*(1-t), BLUE, 1, max(0, t-.3)*1.2, 2); c.al = 1.
    for i in range(8): r0 = 6+30*eo(seg(t, .1, 1)); c.streak(0, 0, (i*45+12)*D, r0, r0+16*(1-t), 1.7, BLUE if i % 2 else GOLD)
    c.cut(0, 0, -38*D, 29, 4.2, BLUE, t); c.cut(0, 0, 40*D, 19, 2.2, GOLD, seg(t, .08, 1)); c.glint(0, 0, 16*(1-seg(t, .1, .7)), GOLD, 0, 1, True)
    c.bits(t, 10, 40, lambda x, y, a, s, i: c.shard(x, y, a, 7*s, 1.7*s, BLUE if i % 3 else GOLD), 4)
def as_fin(c, t):
    # 세 번 베고(엇갈린 초승달) 마지막에 빛의 검이 내리꽂힘
    for i, (r, d, x, y) in enumerate(((-28, 1, -10, 5), (180+28, -1, 10, 5), (0, 1, -22, 0))):
        q = seg(t, i*.09, i*.09+.46)
        if 0 < q < 1: k = eo(seg(q, 0, .5), 1.6); h = (-115+200*k)*D*d; c.slash(x, y, 37, h, min(k*3.2, 2.5)+.01, 11, BLUE if i != 1 else GOLD, r*D, .8, d, seg(q, .45, 1), i+2, 0, True, .10, .6)
    q = seg(t, .34, 1)
    if q > 0:
        fall = eo(seg(q, 0, .2), 1.4); fade = seg(q, .6, 1); tip = -70+90*fall; W = 7.2
        c.al = .6; c.ring(0, 18, 50*eo(seg(q, .15, .9)), 8*(1-q), BLUE, .36, fade*.9, 5, 0, 1, True); c.al = 1.; c.ring(0, 18, 36*eo(seg(q, .2, .9)), 4*(1-q), GOLD, .36, fade*.8, 6)
        if q > .14:
            for i in range(14): c.streak(0, 14, (i*360/14+8)*D, 8+26*eo(seg(q, .14, .8)), 8+26*eo(seg(q, .14, .8))+22*(1-seg(q, .14, .8)), 2.2, BLUE if i % 2 else GOLD)
            for i in range(10): a = (-165+i*16)*D; r = 12+44*eo(seg(q, .14, .9)); c.shard(math.cos(a)*r, 14+math.sin(a)*r+30*seg(q, .14, .9)**2, a+q*3, 11*(1-seg(q, .5, 1)), 2.6, BLUE if i % 3 else GOLD)
        u, v = c.X, c.Y; g = tip-52; ds = n2(u*.3, v*.3, 3) > fade*1.02; au = np.abs(u)
        m = (v <= tip) & (v >= g) & (au <= np.minimum(W, (tip-v)*.42+.3)) & ds; c.lay(m, np.where(u < 0, .92, .52)-.10*(tip-v)/52+.2*(au > W-1.6)*(u < 0), BLUE, True, .4); c.lay(m & (au < 1.4) & (v < tip-9), .12, BLUE); c.lay(m & (np.abs(au-2) < .55) & (v < tip-10), .98, BLUE)     # 날과 홈
        for k in range(3): c.lay(ds & m & (np.abs(au+np.abs(v-(g+12+k*10))-2.4) < .8), .75, GOLD)       # 홈에 새긴 마름모
        w = 17-7*np.clip((g-v)/6, -1, 1)**2; c.lay(ds & (v <= g+3+(au > 9)*3) & (v >= g-3+(au > 9)*2) & (au <= 17), .85-.4*(v > g), GOLD, True); c.lay(ds & (v < g-3) & (v > g-13) & (au <= 2), .4+.4*(np.mod(v+u, 3) < 1.5), GOLD, True); c.lay(ds & (np.hypot(u, v-g) <= 3.6), .9-.12*np.hypot(u+1, v-g+1), BLUE, True)
        if q > .12: c.glint(0, 16, 38*(1-seg(q, .14, .62)), GOLD, 0, .6, True)
# ───────────────────────── 루나리스: 별의 마녀 — 금빛 별, 보랏빛 성운, 별자리
CON = [(-34, -8), (-17, -24), (3, -16), (20, -29), (37, -10), (22, 8), (28, 28), (0, 18), (-22, 26)]
def lu_a(c, t):
    k = eo(seg(t, 0, .7), 1.8); f = seg(t, .55, 1); x0 = -18; c.al = .5
    for i in range(9): a = (-34+i*8.5)*D; r = (12+34*hs(i, 2))*k; c.puff(x0+math.cos(a)*r, -2+math.sin(a)*r, (6+9*k)*(1-f*.4)*(.7+.4*hs(i, 3)), NEB, seg(t, .3, 1)*.95, i, False, .85)
    c.ring(x0+2, -4, 15*eo(seg(t, 0, .35)), 2, VIO, 1.5, f, 2); c.al = 1.; c.star(x0, -4, 9*math.sin(math.pi*seg(t, -.15, .7)), GOLD, t*7)
    for i in range(7):   # 별들이 앞으로 흩뿌려짐
        q = seg(t, .04+i*.045, .62+i*.05); a = (-30+i*10)*D; r = 10+(34+12*hs(i, 5))*eo(q)
        if 0 < q < 1: c.star(x0+math.cos(a)*r, -3+math.sin(a)*r+5*q*q, (3.2+3*hs(i, 1))*math.sin(math.pi*min(1, q*.9+.12)), GOLD, (q*200+i*40)*D); c.glint(x0+math.cos(a+.1)*r*.6, -3+math.sin(a+.1)*r*.6, 3.4*(1-q), VIO)
def lu_b(c, t):
    # 쏘는 순간: 지팡이 끝의 별 마법진
    k = eo(seg(t, 0, .4)); f = seg(t, .55, 1); x, y = 17, -6; c.al = .4; c.lay(np.hypot(c.X-x, c.Y-y) <= 20*k*(1-f), .35, NEB); c.al = 1.; c.ring(x, y, 22*k, 2, VIO, 1, f, 1); c.ring(x, y, 16*k, 1.3, VIO, 1, f, 2, 0, .7)
    if f < .8:
        for i in range(5): a = (-90+i*72+t*140)*D; b = a+144*D; c.poly([(x+15*k*math.cos(a), y+15*k*math.sin(a)), (x+15*k*math.cos(b), y+15*k*math.sin(b))], 1, VIO, .7-f*.4, False, False); c.glint(x+22*k*math.cos(a), y+22*k*math.sin(a), 5*(1-f), GOLD)
    c.star(x, y, 9*math.sin(math.pi*min(1, t*1.1)), GOLD, t*6); c.bits(t, 7, 34, lambda px, py, a, s, i: c.glint(px, py, 4*s, GOLD if i % 2 else VIO), 3, 0, x, y)
def nebula(c, t, R, n=9, seed=0, x=0, y=0, al=.62):
    c.al = al
    for i in range(n): a = i/n*2*math.pi+hs(i, seed); r = R*eo(t)*(.35+.5*hs(i, seed+1)); c.puff(x+math.cos(a)*r, y+math.sin(a)*r*.85, R*.36*(1-.5*t)*(.7+.5*hs(i, seed+2)), NEB, seg(t, .25, 1)*.95, i+seed, False, .8)
    c.al = 1.
def lu_hit(c, t):
    if t < .85: nebula(c, t/.85, 30, 9)
    f = seg(t, .6, 1); k = seg(t, .08, .5); N = int(len(CON)*k+.99)
    if f < .9 and k > 0:
        P = [(x*.92, y*.92) for x, y in CON]
        for i in range(max(0, N-1)): c.poly([P[i], P[i+1]], 1, VIO, .85-f*.5, False, False)
        for i in range(N): c.star(*P[i], (3.4+2.4*(i % 3 == 0))*(1-f), GOLD, -90*D+i)
    c.burst(0, 0, 25*eo(seg(t, 0, .25))*(1-seg(t, .2, .55)), 10, VIO, .3, 3); c.star(0, 0, 21*eo(seg(t, 0, .2))*(1-seg(t, .35, .8)), GOLD, -90*D+t*1.4); c.bits(t, 9, 48, lambda x, y, a, s, i: c.star(x, y, 4.2*s, GOLD, a+t*5) if i % 2 else c.glint(x, y, 5*s, VIO), 6, .15)
def lu_fin(c, t):
    # 초승달이 감싸 돌고, 별똥별 셋이 떨어져 터짐
    q = seg(t, 0, .7); f = seg(t, .55, .95)
    if q < 1: nebula(c, seg(t, .1, 1), 46, 12, 5)
    if f < 1: a = (-200+250*eo(seg(t, 0, .6), 1.7))*D; R = 38*eo(seg(t, 0, .25))*(1-f*.5); c.ring(0, 2, 50*eo(seg(t, 0, .5)), 2, VIO, 1, f, 3); c.al = .92; c.moon(0, 2, R*.9, GOLD, a+math.pi, .42); c.al = 1.
    for i, (x, y) in enumerate(((-24, 12), (22, 20), (2, 2))):
        s = seg(t, .14+i*.12, .34+i*.12); e = seg(t, .34+i*.12, .72+i*.12)
        if 0 < s < 1: d = 80*(1-s); px, py = x+d*.55, y-d; [c.streak(px, py, -61*D+z*.09, 2, 44-abs(z)*12, 3.2-abs(z), VIO if z else GOLD, .95, .2) for z in (-1, 1, 0)]; c.star(px, py, 8, GOLD, s*12)
        if 0 < e < 1: c.ring(x, y, 4+20*eo(e), 3*(1-e), GOLD, .8, e*.7, i); c.burst(x, y, 24*eo(seg(e, 0, .3))*(1-seg(e, .3, .9)), 10, GOLD if i != 1 else VIO, i, i); c.bits(e, 6, 26, lambda px, py, a, z, k: c.star(px, py, 4*z, GOLD, a), i+8, .3, x, y)
# ───────────────────────── 엘리시아: 성녀 — 빛의 십자, 후광, 흩날리는 깃털
def cross(c, x, y, r, w, ramp=HOLY, ol=True, er=0, dim=0.):
    if r < 2: return
    u, v = c.X-x, c.Y-y; arm = lambda p, q, L: (np.abs(q) <= L) & (np.abs(p) <= w*(.55+.6*(np.abs(q)/L)**2.2)); m = arm(u, v+r*-.12, r) & (v >= -r) | arm(v+r*.18, u, r*.66)
    if er > 0: m &= n2(c.X*.3, c.Y*.3, 9) > er
    c.lay(m, 1.05-.5*np.minimum(np.abs(u), np.abs(v+r*.18))/w-.25*np.hypot(u, v)/r-dim-.2*(dim > 0)*(u > w*.2), ramp, ol)
def el_a(c, t):
    k = eo(seg(t, 0, .7), 1.8); f = seg(t, .5, 1); x0 = -20; c.al = .5
    for i in range(3):   # 앞으로 밀려 나가는 빛의 고리 (비침)
        q = seg(t, i*.13, .62+i*.18)
        if 0 < q < 1: c.ring(x0+6+30*eo(q), -3, 8+10*eo(q), 4.5*(1-q), HOLY, 2.0, q*.7, i, 0, 1, True)
    c.al = 1.
    for i in range(7): a = (-42+i*14)*D; r = 8+20*k; c.streak(x0, -4, a, r, r+(16+10*(i % 2))*(1-t), 1.9, HOLY, .95, .25)
    cross(c, x0, -5, 13*math.sin(math.pi*seg(t, -.15, .75)), 2.4)
    c.bits(t, 7, 50, lambda x, y, a, s, i: c.feather(x, y, a+.8+t*2, 10*s), 5, .08, x0, -3, (-48, 48))
def el_b(c, t):
    k = eo(seg(t, 0, .4)); f = seg(t, .55, 1); x, y = 15, -8
    for i in range(12): c.streak(x, y, (i*30+t*40)*D, 12*k, (24 if i % 2 else 18)*k*(1-f*.7), 1.5, HOLY, .9, .3)
    c.ring(x, y, 15*k, 2.6, HOLY, 1, f, 1, 0, 1, True); cross(c, x, y, 12*math.sin(math.pi*min(1, t*1.08)), 2.2); c.bits(t, 5, 34, lambda px, py, a, s, i: c.feather(px, py, a+.8, 9*s), 5, .1, x, y)
def el_hit(c, t):
    f = seg(t, .55, 1); k = eo(seg(t, 0, .3))
    for i in range(16): c.streak(0, 0, (i*22.5+6)*D, 13+12*t, (44 if i % 4 == 0 else 34 if i % 2 == 0 else 26)*k*(1-f*.6), 1.9*(1-f), HOLY, .8, .2)
    c.al = .35; c.lay(np.hypot(c.X, c.Y) <= 24*k*(1-f), .8-.6*np.hypot(c.X, c.Y)/24, GOLD); c.al = 1.; c.ring(0, 0, 24*k+7*t, 3.4*(1-f), HOLY, 1, f*.9, 3, 0, 1, True); cross(c, 0, 0, 25*k*(1-f*.5), 4.2*(1-f)+.4, HOLY, True, f*.8); c.glint(0, -3, 15*(1-seg(t, .1, .6)), HOLY)
    c.bits(t, 9, 50, lambda x, y, a, s, i: c.feather(x, y, a+.9+t*2, 12*s), 7, -.12)
def wing(c, x, y, sg, k, f):
    """펼친 날개: 위로 길게 뻗는 칼깃 → 아래로 갈수록 짧은 깃, 그 위에 덮깃 두 겹"""
    for n, L0, L1, a0, a1, bx, by, rm in ((9, 58, 24, -66, 34, 15, -5, FEA), (7, 33, 16, -72, 26, 9, -4, FEA), (5, 17, 10, -78, 20, 5, -3, HOLY)):
        for i in reversed(range(n)):
            q = i/(n-1); a = ((a0+(a1-a0)*q)*k-88*(1-k))*D; L = (L0+(L1-L0)*q**.8)*k*(1-f*.3); px, py = x+sg*bx*(1-q*.55), y+by+q*13; c.feather(px, py, a if sg > 0 else math.pi-a, L, rm, True, .16*sg, .13 if L0 > 40 else .16)
def el_fin(c, t):
    f = seg(t, .7, 1); k = eo(seg(t, 0, .35)); q = seg(t, .18, 1)
    if q > 0:   # 빛기둥
        W = 21*eo(seg(q, 0, .25))*(1-seg(q, .5, 1))**.8; u = np.abs(c.X+np.sin(c.Y*.16+t*16)*1.4); m = (u <= W) & (c.Y <= 24) & (n2(c.X*.5, c.Y*.12+t*6, 2) > seg(q, .5, 1)*.9); c.lay(m, 1.0-.75*(u/max(W, .1))**1.5-.12*(n2(c.X*.45, c.Y*.1+t*9, 3) > .6), HOLY, True, al=np.where(u < W*.4, .69, .5))
    c.al = .92-.4*f
    if f < .85: wing(c, 0, 0, 1, k*.88, f); wing(c, 0, 0, -1, k*.88, f)
    c.al = 1.
    c.ring(0, 25, 44*eo(seg(q, 0, .7)), 4*(1-q), HOLY, .34, f*.9, 4); c.ring(0, -34, 14*k, 3, GOLD, .38, f, 6, 0, 1, True); cross(c, 0, 0, 27*eo(seg(t, .1, .35))*(1-f*.6), 4.4*(1-f)+.4, GOLD, True, f*.8, .22); c.glint(0, -4, 34*math.sin(math.pi*seg(t, .22, .6)), HOLY)
    c.bits(seg(t, .2, 1), 12, 60, lambda x, y, a, s, i: c.feather(x, y, a+1+t*2.5, 12*s), 11, -.1)
# ───────────────────────── 가론: 용살자 — 무겁고 두꺼운 불꽃 대검, 바위와 불티
def ember(c, ramp=FIRE): return lambda x, y, a, s, i: c.shard(x, y, a, 7*s, 1.7*s, ramp, .4, False) if i % 3 else c.orb(x, y, 1.9*s, ramp, False)
def ga_a(c, t, d=1, sq=.95):
    k = seg(t, .04, .46)**1.35; h = (-112+175*k)*D; er = seg(t, .46, 1); X0 = -29
    c.slash(X0, 0, 43, h*d, min(k*3.2, 2.3)+.01, 21, FIRE, 0, sq, d, er, 5, -.04, True, .07, .55); c.slash(X0, 0, 41, h*d, min(k*2.4, 1.6)+.01, 5, METAL, 0, sq, d, er*1.3, 8, .05, False, .06)
    for i in range(5):   # 칼끝에서 날리는 불길
        a = (-85+i*34)*D; q = seg(t, .12+i*.06, .6+i*.06)
        if 0 < q < 1: r = 40+7*q; c.tongue(X0+r*math.cos(a), r*sq*math.sin(a)*d+4, 12*math.sin(math.pi*q), 3.4, FIRE, i+t*9)
    c.bits(seg(t, .12, 1), 10, 56, ember(c), 3, .1, X0, 0, (-90*d if d > 0 else -72, 72 if d > 0 else 90))
def ga_b(c, t): ga_a(c, t, -1, .6)
def ga_hit(c, t):
    for i in range(7): a = (i*51+20)*D; r = 25*eo(t); c.al = .6; c.puff(math.cos(a)*r, 8+math.sin(a)*r*.6, 11*(1-t*.4), ROCK, seg(t, .15, 1)*.95, i, False, .75); c.al = 1.
    c.al = .55; c.ring(0, 0, 10+26*eo(t), 6*(1-t), FIRE, .9, seg(t, .3, 1)*.8, 2); c.al = 1.; c.burst(0, 0, 34*eo(seg(t, 0, .22))*(1-seg(t, .28, .85)), 13, FIRE, .2, 5, .34); c.burst(0, 0, 18*eo(seg(t, 0, .2))*(1-seg(t, .2, .6)), 9, GOLD, .5, 7, .4, 1, False)
    c.cut(0, 0, 62*D, 32, 5.6, FIRE, t); c.bits(t, 9, 52, lambda x, y, a, s, i: c.rock(x, y, (3+3.4*hs(i, 4))*s, i, a+t*5), 9, .45); c.bits(t, 12, 58, ember(c), 12, .1)
def ga_fin(c, t):
    # 위에서 내려찍기 → 바닥이 갈라지며 용암이 솟고 바위가 튐
    s = seg(t, 0, .26); q = seg(t, .22, 1); f = seg(t, .72, 1)
    if q > 0:
        for i in range(8): L = 48*eo(seg(q, 0, .35))*(.7+.3*hs(i, 1)); P = crackpts(i*45*D+.2, L, i, 6, .48, 18); c.poly(P, 8*(1-f*.8), FIRE, .02); c.poly(P, 4.5*(1-f), FIRE, .85-f*.5)
        c.al = .6; c.ring(0, 18, 50*eo(seg(q, 0, .7)), 8*(1-q), ROCK, .42, f*.9+.1, 3); c.al = 1.
        for i in sorted(range(9), key=lambda i: math.sin(i*40*D)): a = i*40*D; z = math.sin(math.pi*seg(q, .02+hs(i, 6)*.08, .72+hs(i, 7)*.22)); c.tongue(math.cos(a)*26, 20+math.sin(a)*11, 34*z*(.7+.4*hs(i, 5)), 7.5, FIRE, i+t*12)
    if s > 0 and t < .62: k = s**1.5; c.slash(-22, 6, 46, (-145+195*k)*D, min(k*3.2, 2.4)+.01, 23, FIRE, 0, 1.0, 1, seg(t, .28, .62), 6, 0, True, .06, .55); c.slash(-22, 6, 44, (-145+195*k)*D, min(k*2.4, 1.7)+.01, 6, METAL, 0, 1, 1, seg(t, .28, .55), 8, .05, False, .05)
    if q > 0:
        c.burst(0, 12, 40*eo(seg(q, 0, .16))*(1-seg(q, .2, .62)), 15, FIRE, .1, 3, .34); c.burst(0, 12, 22*eo(seg(q, 0, .16))*(1-seg(q, .16, .5)), 10, GOLD, .4, 4, .4, 1, False)
        c.bits(q, 13, 66, lambda x, y, a, z, i: c.rock(x, y-30*math.sin(math.pi*min(1, q*1.2)), (3.5+5*hs(i, 4))*min(1, z*1.4), i, a+q*7, ROCK, FIRE), 2, .5, 0, 14, (-170, -10)); c.bits(q, 14, 66, ember(c), 21, -.1, 0, 10)
# ───────────────────────── 실피나: 바람 궁수 — 가는 화살, 바람 고리, 나뭇잎
def gust(c, x, y, r, rot, k, seed=0, er=0, w=4): c.slash(x, y, r, (-60+300*k)*D, 3.6, w, WIND, rot, .42, 1, er, seed, -.05, True, .05)
def arrow(c, x, y, ang, L=34, ol=True):
    ux, uy = math.cos(ang), math.sin(ang); c.poly([(x-ux*L, y-uy*L), (x-ux*5, y-uy*5)], 2, WOOD, .62, ol, False); c.shard(x-ux*7, y-uy*7, ang, 9, 3, METAL, .25, ol)
    for g in (-1, 1): [c.poly([(x-ux*(L-k*3), y-uy*(L-k*3)), (x-ux*(L+4-k*3)-uy*g*4, y-uy*(L+4-k*3)+ux*g*4)], 1.4, WIND, .8, False, False) for k in range(3)]
def si_a(c, t):
    c.al = .6
    for i in range(3): q = seg(t, i*.10, .62+i*.13); c.ring(-20+i*13+6*q, -2, (7+i*3)*eo(q)+2, 3.4*(1-q), WIND, 2.0, q*.7, i, 0, 1, True) if 0 < q < 1 else None
    for i, y in enumerate((-9, -5, 4, 8)): r = (6+22*hs(i, 2))*eo(t); c.streak(-24, y-2, (y*.7)*D, r, r+(22+16*hs(i, 4))*(1-t), 1.7, WIND, .95, .3)
    c.al = 1.; q = seg(t, .02, .42)
    if q < 1: arrow(c, -6+40*eo(q), -2, 0, 26)
    c.glint(-14, -2, 14*(1-seg(t, 0, .4)), WIND, 0, 1.4); c.bits(seg(t, .05, 1), 8, 52, lambda x, y, a, s, i: c.leaf(x, y, a+t*6+i, 7*s), 4, .1, -22, 0, (-55, 55))
def si_b(c, t):
    f = seg(t, .4, 1); c.al = .65
    for i in range(3): q = seg(t, i*.1, .65+i*.12); c.ring(12+i*13, 0, (9+i*3.5)*eo(q)+2, 2.8*(1-q), WIND, 2.1, q*.7, i, 0, 1, True) if 0 < q < 1 else None
    for i, y in enumerate((-7, -3, 0, 3, 7)): r = (12+14*hs(i, 2))*eo(t)+4; c.streak(6-6*hs(i, 6), y, 0, r, r+(20+18*hs(i, 4))*(1-t), 1.7, WIND, .95, .3)
    c.al = 1.; c.glint(14, 0, 16*(1-seg(t, 0, .5)), WIND, 0, 1.3); c.bits(t, 6, 40, lambda x, y, a, s, i: c.leaf(x, y, a+t*5, 7*s), 2, .1, 8, 0, (-60, 60))
def si_hit(c, t):
    c.al = .6
    for i in range(3): q = seg(t, i*.09, .6+i*.13); c.ring(-8+i*10, 0, (14+i*3)*eo(q), 3.6*(1-q), WIND, 1.9, q*.75, i+3, 12*D*i, 1, True) if 0 < q < 1 else None
    for i in range(7): y = (i-3)*5.5; r = -46+70*eo(seg(t, hs(i, 3)*.25, .8+.2*hs(i, 5)))-14*hs(i, 8); c.streak(0, y, 0, r, r+(26+30*hs(i, 4))*(1-t), 1.8 if i != 3 else 3.2, WIND, .95, .25)
    c.al = 1.
    if t < .62: arrow(c, -10+22*eo(seg(t, 0, .25)), 0, 0, 36)
    c.burst(6, 0, 25*eo(seg(t, 0, .2))*(1-seg(t, .2, .65)), 9, WIND, .1, 6); c.bits(t, 11, 54, lambda x, y, a, s, i: c.leaf(x, y, a+t*6+i, (7+4*hs(i, 1))*s), 8, .18)
def si_fin(c, t):
    # 회오리 속으로 화살 다섯이 차례로 꽂힘
    f = seg(t, .7, 1); up = eo(seg(t, 0, .3))
    c.al = .55
    for i in range(7): y = 24-i*9*up; r = (11+i*4.4)*up; a = t*15+i*.8; c.slash(math.sin(t*9+i*.7)*3, y, r, a, 4.4, 5.5, WIND, 0, .34, 1, f+.02*i, i, -.02*i, True, .05)
    c.al = 1.
    for i in range(5):
        x, y = (-24, 4, 20, -8, 12)[i], (12, 20, 8, 4, 14)[i]; s = seg(t, .12+i*.09, .24+i*.09); e = seg(t, .24+i*.09, .62+i*.09); an = (62+i*4)*D
        if s > 0 and t < .9: d = 74*(1-s); arrow(c, x-math.cos(an)*d, y-math.sin(an)*d, an, 30); (c.streak(x-math.cos(an)*d, y-math.sin(an)*d, an+math.pi, 30, 62, 2, WIND, .9, .2) if s < 1 else None)
        if 0 < e < 1: c.ring(x, y, 3+16*eo(e), 2.6*(1-e), WIND, .45, e*.6, i); c.burst(x, y, 15*(1-e), 8, WIND, i, i)
    c.bits(t, 15, 64, lambda x, y, a, s, i: c.leaf(x, y, a+t*8+i, (8+4*hs(i, 1))*s), 13, 0)
# ───────────────────────── 바르칸: 철벽 기사 — 방패의 충격파, 금빛 십자
def shield(c, x, y, h, a=1., er=0., sx=1.):
    """문장 방패: 금테·푸른 바탕·금 십자"""
    if h < 5: return
    u, v = (c.X-x)/sx/h, (c.Y-y)/h; lim = np.where(v < .05, .72, .72*np.sqrt(np.clip(1-((v-.05)/.95)**2, 0, 1))); top = -.82-.13*np.cos(np.clip(u, -.72, .72)*4.3)*.6; m = (np.abs(u) <= lim) & (v >= top) & (v <= 1)
    if er > 0: m &= n2(c.X*.28, c.Y*.28, 4) > er
    ed = np.minimum(np.minimum(lim-np.abs(u), v-top), (1-v)*.8); c.lay(m, .27-.22*u-.14*v+.30*((u+v*.8 > -.62) & (u+v*.8 < -.36)), STEEL, True); c.lay(m & (ed < .15), .66-.42*(u*.6+v*.7), GOLD); c.lay(m & (ed >= .15) & (ed < .15+1.2/h), 0, STEEL); cr = (np.abs(u) < .12) | (np.abs(v+.14) < .12); c.lay(m & (ed >= .24) & cr, .72-.34*((u > .02) & (np.abs(v+.14) >= .12) | (v > -.12) & (np.abs(u) >= .12)), GOLD); c.lay(m & (ed >= .24) & (np.hypot(u, v+.14) < .16), .95, GOLD)
def wave(c, x, y, R, w, ramp, er=0, seed=0, sp=1.05, v=0): c.slash(x, y, R, sp, 2*sp, w, ramp, 0, 1.0, 1, er, seed, v, True, .45)
def ba_a(c, t):
    f = seg(t, .4, 1); k = eo(seg(t, 0, .5)); c.al = .65
    for i in range(3): q = seg(t, i*.09, .62+i*.13); wave(c, -38+i*5, 0, 23+25*eo(q)-i*3, (8-i*2)*(1-q*.7), STEEL if i != 1 else GOLD, seg(q, .45, 1), i, .95-i*.1) if 0 < q < 1 else None
    c.al = .8
    if t < .6: shield(c, -26+16*k, 0, 21, 1, seg(t, .3, .6), .55)
    c.al = 1.
    for i in range(6): y = (i-2.5)*7; r = -24+50*eo(seg(t, .05+.2*hs(i, 2), .8+.2*hs(i, 3))); c.streak(0, y, 0, r, r+(16+18*hs(i, 4))*(1-t), 1.8, STEEL, .9, .2)
def ba_b(c, t):
    # 방패 올려치기: 짧은 호와 비치는 방패
    k = eo(seg(t, 0, .5), 1.6); h = (65-145*k)*D; er = seg(t, .42, .95); c.slash(-28, 3, 38, h, min(k*2.6, 1.8)+.01, 13, STEEL, 0, 1, -1, er, 4, 0, True, .2, .65); c.slash(-28, 3, 29, h, min(k*2, 1.3)+.01, 3.5, GOLD, 0, 1, -1, er, 5, 0, False)
    if t < .55: c.al = .85; shield(c, -28+30*math.cos(h), 3+30*math.sin(h), 14, 1, seg(t, .3, .55), .8); c.al = 1.
def ba_hit(c, t):
    f = seg(t, .5, 1); k = eo(seg(t, 0, .3)); c.ring(0, 0, 12+32*eo(t), 5*(1-t), STEEL, 1, f*.8, 3, 0, 1, True)
    for i in range(12): c.streak(0, 0, (i*30+15)*D, 16+24*eo(t), 16+24*eo(t)+15*(1-t), 1.9, GOLD if i % 2 else STEEL)
    c.al = .72; shield(c, 0, 0, 25*k+4*t, 1, f*.95); c.al = 1.; c.glint(-6, -9, 26*(1-seg(t, .08, .5)), GOLD, S45*.3); c.bits(t, 10, 50, lambda x, y, a, s, i: c.shard(x, y, a+t*4, 6*s, 2*s, METAL if i % 2 else GOLD), 5, .3)
def ba_fin(c, t):
    # 큰 방패가 내려와 땅을 찍고 십자 빛이 퍼짐
    s = eo(seg(t, 0, .24), 1.5); q = seg(t, .22, 1); f = seg(t, .66, 1)
    if q > 0:
        c.ring(0, 26, 50*eo(seg(q, 0, .75)), 7*(1-q), STEEL, .36, f*.8, 2, 0, 1, True); c.ring(0, 26, 42*eo(seg(q, 0, .8)), 4*(1-q), GOLD, .36, f*.8, 4); [c.puff((i-3.5)*15*eo(q), 28-3*hs(i, 1), 10*(1-q*.4), STEEL, seg(q, .1, 1)*.95, i, False, .85) for i in range(8)]
        for i in range(4): c.streak(0, -2, i*90*D, 20, 20+34*eo(seg(q, 0, .25))*(1-f), 5*(1-f), GOLD, 1.0, .35, True)
        for i in range(8): c.streak(0, -2, (i*45+22.5)*D, 26+20*q, 26+20*q+22*(1-q), 2, STEEL, .9, .2)
    c.al = .8; shield(c, 0, 0-70*(1-s), 34+3*math.sin(math.pi*seg(q, 0, .2)), 1, f*.95)
    c.al = 1.
    if q > 0: c.glint(-8, -13, 32*(1-seg(q, .02, .5)), GOLD, .2, 1, True); c.bits(q, 12, 64, lambda x, y, a, z, i: c.rock(x, y, (2.6+3*hs(i, 4))*z, i, a+q*5, STEEL) if i % 2 else c.shard(x, y, a, 8*z, 2*z, GOLD), 4, .45, 0, 14, (-175, -5))
# ───────────────────────── 카엘: 그림자 암살자 — 쌍단검의 가는 붉은 날, 보랏빛 연기
def smoke(c, t, R, n=8, seed=0, x=0, y=0):
    c.al = .55; [c.puff(x+math.cos(i/n*6.283+hs(i, seed))*R*eo(t)*(.4+.5*hs(i, seed+1)), y+math.sin(i/n*6.283+hs(i, seed))*R*.8*eo(t)*(.4+.5*hs(i, seed+1))-6*t, R*.36*(1-.4*t)*(.7+.5*hs(i, seed+2)), SHAD, seg(t, .2, 1)*.95, i+seed, False, .55) for i in range(n)]; c.al = 1.
def ka_a(c, t):
    smoke(c, t, 22, 5, 1, -32, 6)
    for j, (r0, d, R) in enumerate(((-1, 1, 38), (1, -1, 34))):
        q = seg(t, j*.13, .8+j*.2)
        if 0 < q < 1: k = eo(seg(q, 0, .4), 1.6); h = (-95+160*k)*D*d; er = seg(q, .4, 1); c.slash(-28, 0, R, h, min(k*3, 2.2)+.01, 7, SHAD, 0, .72, d, er, j+2, .05, True, .10, .6); c.slash(-28, 0, R+2, h, min(k*2.6, 1.9)+.01, 2.8, RED, 0, .72, d, er, j+6, .1, False); (c.glint(-28+R*math.cos(h), R*.72*math.sin(h), 9*(1-q), RED) if q < .5 else None)
def ka_b(c, t):
    smoke(c, t, 20, 5, 4, -30, 4)
    for j, y in enumerate((-9, 5, -2)): q = seg(t, j*.13, .55+j*.2); c.cut(-4, y*.8, (j-1)*7*D, 27, 3.2 if j < 2 else 4.2, SHAD if j != 2 else RED, q) if 0 < q < 1 else None; (c.glint(-4+25*eo(seg(q, 0, .3)), y*.8, 12*(1-q), RED) if 0 < q < .8 else None)
def ka_hit(c, t):
    smoke(c, t, 28, 8, 2)
    for j, a in enumerate((-48, 46)): q = seg(t, j*.1, .85+j*.15); c.cut(0, 0, a*D, 29, 4.6, SHAD, q); c.cut(0, 0, a*D, 26, 2.4, RED, q, False)
    c.glint(0, 0, 18*(1-seg(t, .1, .6)), RED); c.bits(seg(t, .08, 1), 12, 48, lambda x, y, a, s, i: c.shard(x, y, a, 8*s, 1.8*s, RED if i % 3 else SHAD), 3, .22)
def ka_fin(c, t):
    # 연기 속 붉은 두 눈 → 여섯 번의 베기 → 큰 X
    smoke(c, seg(t, 0, .9), 46, 13, 7); e = seg(t, .02, .5)
    if 0 < e < 1:
        for g in (-1, 1): u, v = c.loc(g*9, -14, g*16*D); w = 6.5*math.sin(math.pi*e); m = (np.abs(u) <= 7) & (np.abs(v) <= w*.5*np.sqrt(np.clip(1-(u/7)**2, 0, 1))); c.lay(m, 1.0-.6*np.abs(u)/7, RED, True)
    for i, (x, y, a) in enumerate(((-8, -12, 18), (10, 8, -28), (-4, 14, 8), (6, -6, 72), (-12, 2, -64), (12, -16, 38))): q = seg(t, .10+i*.065, .46+i*.065); c.cut(x*.8, y*.8, a*D, 33, 3.2, SHAD if i % 2 else RED, q) if 0 < q < 1 else None
    q = seg(t, .52, 1)
    if q > 0: [(c.cut(0, 0, a*D, 42, 7, SHAD, q), c.cut(0, 0, a*D, 38, 3.6, RED, q, False)) for a in (-46, 44)]; c.glint(0, 0, 25*(1-seg(q, .05, .7)), RED, S45, 1, True); c.bits(q, 14, 62, lambda x, y, a, s, i: c.shard(x, y, a, 9*s, 2*s, RED if i % 3 else SHAD), 9, .2)
# ───────────────────────── 프레야: 얼음 여왕 — 수정 꽃, 눈꽃, 서리 안개
def mist(c, t, R, n=7, seed=0, y=0):
    c.al = .5; [c.puff(math.cos(i/n*6.283)*R*eo(t)*(.5+.4*hs(i, seed)), y+math.sin(i/n*6.283)*R*.6*eo(t)*(.5+.4*hs(i, seed)), R*.34*(1-.4*t), ICE, seg(t, .1, 1)*.98, i+seed, False, .8) for i in range(n)]; c.al = 1.
def fr_a(c, t):
    # 찬 숨결이 앞으로 퍼지고, 그 밑으로 얼음 가시가 적 쪽으로 차례로 솟음
    k = eo(seg(t, 0, .8), 1.7); x0 = -20; c.al = .48
    for i in range(9): a = (-26+i*6.5)*D; r = (12+36*hs(i, 2))*k; c.puff(x0+math.cos(a)*r, -2+math.sin(a)*r, (5+9*k)*(.7+.4*hs(i, 3)), ICE, seg(t, .25, 1)*.97, i, False, .9)
    c.al = 1.; c.flake(x0, -5, 11*math.sin(math.pi*seg(t, -.15, .65)), ICE, t*2)
    for i in range(6):
        q = seg(t, .08+i*.07, .62+i*.07); g = eo(seg(q, 0, .35), 3)*(1-seg(q, .7, 1)); x = -17+i*7; H = 13+i*2.6
        if 0 < q < 1: [c.shard(x+j*4, 13+abs(j)*2, (-90+j*24)*D, H*g*(1 if j == 0 else .6), 3.6 if j == 0 else 2.6, ICE, .3) for j in (-1, 1, 0)]
    c.bits(seg(t, .1, 1), 7, 54, lambda x, y, a, s, i: c.flake(x, y, 4.5*s, ICE, a+t*2), 6, .1, x0, -3, (-45, 45))
def fr_b(c, t):
    k = eo(seg(t, 0, .4)); f = seg(t, .55, 1); x, y = 17, -8; mist(c, t, 26, 6, 3); c.al = .35; c.lay(np.hypot(c.X-x, c.Y-y) <= 22*k*(1-f), .55, ICE); c.al = 1.; c.ring(x, y, 23*k, 1.8, ICE, 1, f, 1); c.flake(x, y, 20*k*(1-f), ICE, t*1.4); c.glint(x, y, 15*math.sin(math.pi*t), ICE); c.bits(t, 7, 38, lambda px, py, a, s, i: c.glint(px, py, 4.4*s, ICE), 2, 0, x, y)
def bloom(c, t, R, n, W, seed=0, rot=0, y=0, sq=1., dim=0.):
    g = eo(seg(t, 0, .3)); b = seg(t, .6, 1)
    for i in sorted(range(n), key=lambda i: math.sin(rot+i/n*6.283)): a = rot+i/n*6.283; r0 = R*.1+R*.75*eo(b); L = R*g*(.8+.25*hs(i, seed))*(1-b); c.shard(math.cos(a)*r0, y+math.sin(a)*r0*sq, math.atan2(math.sin(a)*sq, math.cos(a)), L, W*(1-b*.5), ICE, .4, True, dim)
def fr_hit(c, t):
    mist(c, t, 32, 7, 1); c.al = .9; c.ring(0, 0, 10+30*eo(t), 2.6*(1-t), ICE, 1, seg(t, .4, 1), 4); bloom(c, seg(t, .06, 1), 34, 6, 6.2, 2, 30*D, 0, 1, .16); bloom(c, t, 28, 6, 6, 3, 0); c.al = 1.; c.flake(0, 0, 13*eo(seg(t, 0, .2))*(1-seg(t, .5, .8)), ICE, .5); c.glint(0, 0, 21*(1-seg(t, .1, .5)), ICE); c.bits(seg(t, .3, 1), 10, 54, lambda x, y, a, s, i: c.flake(x, y, 5*s, ICE, a) if i % 2 else c.shard(x, y, a+t*4, 7*s, 2*s, ICE), 5, .2)
def fr_fin(c, t):
    # 바닥에 서리 원이 번지고 수정이 겹겹이 솟았다가 한꺼번에 깨짐
    b = seg(t, .66, 1); c.ring(0, 20, 58*eo(seg(t, 0, .4)), 3, ICE, .42, b, 2); mist(c, seg(t, .05, 1), 60, 9, 6, 20)
    for k in range(6):
        a = k*60*D; R = 54*eo(seg(t, 0, .35))
        if b < .7: c.poly([(0, 20), (math.cos(a)*R, 20+math.sin(a)*R*.42)], 1.2, ICE, .9-b, False, False); [c.poly([(math.cos(a)*R*z, 20+math.sin(a)*R*.42*z), (math.cos(a+g*.32)*R*(z+.2), 20+math.sin(a+g*.32)*R*.42*(z+.2))], 1, ICE, .8-b, False, False) for z in (.45, .7) for g in (-1, 1)]
    L = [(math.sin(i/11*6.283+.2), math.cos(i/11*6.283+.2), 34, .5, i) for i in range(11)]+[(math.sin(i/6*6.283)*.45, math.cos(i/6*6.283)*.45, 50, .28, i+20) for i in range(6)]+[(.5, 0, 72, 0, 40)]
    for sy, cx, H, ln, i in sorted(L):
        g = eo(seg(t, .10+.10*(1-abs(cx))+.08*hs(i, 1), .36+.10*(1-abs(cx))+.08*hs(i, 1)), 3); h = H*g*(.8+.3*hs(i, 2)); X, Y = cx*36, 20+sy*13; a = -90*D+cx*ln*1.5
        c.al = 1. if i == 40 else .9
        if b <= 0: c.shard(X, Y, a, h, 8.5 if i == 40 else 5.6, ICE, .3)
        elif b < .95: [c.shard(X+(cx*30+(z-1)*9)*b, Y-h*(.15+.3*z)-(10*b-34*b*b), a+(z-1)*b*2.5, h*.36*(1-b), 4.6*(1-b), ICE, .4) for z in range(3)]
    c.al = 1.; c.glint(0, -14, 34*math.sin(math.pi*seg(t, .3, .62)), ICE, 0, 1.2); c.bits(seg(t, .3, 1), 12, 64, lambda x, y, a, s, i: c.flake(x, y, (4+4*hs(i, 3))*s, ICE, a+t*2), 9, .05)
FX = {'astrea': (as_a, as_b, as_hit, as_fin), 'lunaris': (lu_a, lu_b, lu_hit, lu_fin), 'elysia': (el_a, el_b, el_hit, el_fin), 'garon': (ga_a, ga_b, ga_hit, ga_fin), 'silphina': (si_a, si_b, si_hit, si_fin), 'barkan': (ba_a, ba_b, ba_hit, ba_fin), 'kael': (ka_a, ka_b, ka_hit, ka_fin), 'freya': (fr_a, fr_b, fr_hit, fr_fin)}
# ───────────────────────── 투사체 (오른쪽으로 날아감, 머리는 x=+14)
def tail(c, f, ramp, w, L=42, seed=0, ol=True):
    q = (14-c.X)/L; wob = np.sin(c.X*.32+f*1.05)*2.2*np.clip(q, 0, 1); pr = w*np.clip(1-q, 0, 1)**.9; v = np.abs(c.Y-wob); m = (q >= 0) & (q <= 1) & (v <= pr) & (n2(c.X*.22+f*1.6, c.Y*.8, seed) > np.clip(q*1.1-.25, 0, 1)); c.lay(m, 1.0-.45*v/np.maximum(pr, .3)-.7*q, ramp, ol)
def bolt(n, f):
    c = C(64, 32); p = f/6
    if n == 'lunaris': tail(c, f, NEB, 8); tail(c, f+2, VIO, 4, 34, 3, False); [c.star(-24+((i*11+f*-4) % 34), math.sin(i*2.4)*8, 2.6, GOLD, i+p*6) for i in range(3)]; c.star(14, 0, 10.5, GOLD, p*72*D)
    elif n == 'elysia':
        tail(c, f, HOLY, 6); [c.feather(4, g*3, math.pi-g*(28+9*math.sin(p*6.283))*D, 19, FEA, True, .1*g) for g in (-1, 1)]; [c.feather(3, g*3, math.pi-g*(50+9*math.sin(p*6.283))*D, 13, FEA, True, .1*g) for g in (-1, 1)]; c.orb(14, 0, 8, HOLY, True, .5); cross(c, 14, 0, 7.5, 1.7, GOLD, False, 0, .62)
    elif n == 'silphina':
        for i in range(3): x = 6-i*13; c.ring(x, 0, 4.5+i*1.6+math.sin(p*6.283+i), 1.6, WIND, 2.0, 0, i, 0, .9-i*.2, False, (p*6.283+i), 4.4)
        tail(c, f, WIND, 2.4, 44, 2, False); arrow(c, 28, 0, 0, 34)
    elif n == 'kael':
        tail(c, f, SHAD, 7); a = p*2*math.pi
        c.ring(14, 0, 11, 1.8, RED, 1, 0, 1, 0, .8, False, a+.4, 2.0); c.ring(14, 0, 11, 1.8, RED, 1, 0, 1, 0, .8, False, a+3.54, 2.0); ux, uy = math.cos(a), math.sin(a); c.shard(14-ux*2, -uy*2, a, 13, 3.2, METAL, .2); c.poly([(14-ux*3-uy*4, -uy*3+ux*4), (14-ux*3+uy*4, -uy*3-ux*4)], 2, GOLD, .7, True, False); c.poly([(14-ux*4, -uy*4), (14-ux*10, -uy*10)], 2.6, SHAD, .5, True, False)
    elif n == 'freya':
        tail(c, f, ICE, 5, 46, 1, False)      # 나란히 나는 수정 창 셋과 서리 가루
        for x, y, L, W, g in ((-20, -9, 21, 2.8, 8), (-15, 9, 19, 2.8, -8), (-10, 0, 40, 5.4, 0)): c.shard(x+1.5*math.sin(p*6.283+y), y, g*D, L, W, ICE, .24)
        for i in range(4): c.glint(-26+((i*13-f*5) % 40), math.sin(i*2.1+1)*10, 3.6, ICE)
        c.glint(24, 0, 6+2*math.sin(p*6.283), ICE)
    else:
        rm = {'astrea': BLUE, 'garon': FIRE, 'barkan': STEEL}[n]
        for i, y in enumerate((-9, -4, 0, 4, 9)): c.streak(10-abs(y)*.6, y, math.pi, 4, 24+12*hs(i, f)+(6 if y == 0 else 0), 2.2 if y else 3.2, rm, .9, .1)
        if n == 'barkan': shield(c, 14, 0, 14, 1, 0, .8)
        else: c.slash(4, 0, 20, 80*D, 160*D, 12 if n == 'garon' else 9, rm, 0, .74, 1, 0, 2+f, .05, True, .5); c.slash(4, 0, 12, 60*D, 120*D, 3, GOLD, 0, .8, 1, 0, 3, 0, False, .5)
    return Image.fromarray(c.a)
def frame(n, row, i): c = C(); FX[n][row](c, (i+.5)/FR); return Image.fromarray(c.a)
def sheet(n):
    im = Image.new('RGBA', (128*FR, 128*4)); [im.paste(frame(n, r, i), (i*128, r*128)) for r in range(4) for i in range(FR)]; return im
if __name__ == '__main__':
    if sys.argv[1] == 'write':
        os.makedirs(OUT, exist_ok=True); b = Image.new('RGBA', (64*6, 32*8))
        for j, n in enumerate(ORDER): tone.sheet(sheet(n), 128, 128).save(os.path.join(OUT, n+'.png')); [b.paste(bolt(n, f), (f*64, j*32)) for f in range(6)]
        tone.sheet(b, 64, 32).save(os.path.join(OUT, 'bolt.png'))
    else:
        L = sys.argv[2:] or ORDER; fr = (1, 3, 5, 7, 9, 11); im = Image.new('RGBA', (len(fr)*256+260, len(L)*4*256), (62, 58, 70, 255))
        for j, n in enumerate(L):
            for r in range(4):
                for k, f in enumerate(fr): im.alpha_composite(frame(n, r, f).resize((256, 256), 0), (k*256, (j*4+r)*256))
            for f in range(3): im.alpha_composite(bolt(n, f*2).resize((256, 128), 0), (len(fr)*256, j*1024+f*140))
        im.convert('RGB').save(sys.argv[1])
