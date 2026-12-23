# 4성 정밀판: 자세표 → sprites/summons/<이름>.png (12칸 x 3줄 = 36장)
#  0-5 대기 · 6-13 걷기 · 14-19 공격 · 20-25 쓰러짐(빛이 되어 흩어짐) · 26-35 특별 대기   (SummonSprite.Epic과 맞출 것)
import os, sys, math, importlib, json
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eng4 import *
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
sn = lambda t: math.sin(2*math.pi*t)
cs = lambda t: math.cos(2*math.pi*t)

# ── 휘두른 자국 (딱딱한 색 두 겹)
def swoosh(c, cx, cy, r0, r1, a0, a1, thin=.25):
    n = 18
    for k, f0 in enumerate((0, .45, .8)):
        P = []; Q = []
        for i in range(n+1):
            t = i/n; a = math.radians(a0+(a1-a0)*t); w = (thin+(1-thin)*t)
            ro = r1; ri = r1-(r1-r0)*w*(1-f0*.75)
            P.append((cx+ro*math.cos(a), cy+ro*math.sin(a))); Q.append((cx+ri*math.cos(a), cy+ri*math.sin(a)))
        cut = int(n*(0 if k == 0 else .3 if k == 1 else .6))
        c.poly(P[cut:]+Q[cut:][::-1], 'fx%d' % k, smooth=False, flat=.5, line=False, shadow=0, glow=True)
def star(c, x, y, r, col='fx2'):
    c.poly([(x, y-r, 's'), (x+r*.16, y-r*.16, 's'), (x+r, y, 's'), (x+r*.16, y+r*.16, 's'), (x, y+r, 's'), (x-r*.16, y+r*.16, 's'), (x-r, y, 's'), (x-r*.16, y-r*.16, 's')], col, smooth=False, flat=.5, line=False, shadow=0, glow=True)
def FX(*c): return {('fx%d' % i): [hx(x)]*7 for i, x in enumerate(c)}

# ── 쓰러짐: 기울며 가라앉다가 빛 알갱이로 흩어짐
def dissolve(a, k, cols, seed):
    rng = np.random.RandomState(seed); H, W = a.shape[:2]
    noise_ = rng.rand(H, W); ys = np.linspace(1, 0, H)[:, None]
    gone = noise_*.65 + (1-ys)*.35 < k*1.05
    out = a.copy(); on = a[..., 3] > 0
    edge = on & ~gone & (noise_*.65 + (1-ys)*.35 < k*1.05+.10)
    out[edge, :3] = cols[0]
    out[on & gone] = 0
    for y, x in zip(*np.where(on & gone)):
        if rng.rand() < .10*(1.2-k):
            yy = y - int(rng.rand()*k*22) - 1; xx = x + int((rng.rand()-.5)*6)
            if 0 <= yy < H and 0 <= xx < W and out[yy, xx, 3] == 0: out[yy, xx] = tuple(cols[int(rng.rand()*3)]) + (255,)
    return out

def quad_run(t, amp=7, lift=5, by=1.6):
    # 네 발 달리기: 앞다리·뒷다리가 엇갈림
    def L(ph): return sn(t+ph)*amp, -max(0, cs(t+ph))*lift
    d = {}
    for k, ph in (('h0', .0), ('h1', .14), ('f0', .5), ('f1', .64)):
        f, y = L(ph); d[k] = f; d[k+'y'] = y; d[k+'k'] = -f*.25 + (2 if y < -1 else 0)
    d['by'] = sn(t*2)*by; d['lean'] = sn(t)*2.4; d['hy'] = -sn(t*2)*.8
    return d

def minotaur():
    I = [dict(by=(0, .5, 1, 1, .5, 0)[i], hy=(0, 0, .5, 1, .5, 0)[i], tl=sn(i/6)*2, rg=.12*sn(i/6), cl=sn(i/6)*1.5) for i in range(6)]
    R = []
    for i in range(8):
        t = i/8; s = sn(t)
        R.append(dict(by=-abs(s)*1.6+.8, f0=3+s*6, f1=-1-s*6, k0=3+s*3, k1=-2-s*3, fy0=-max(0, cs(t))*4, fy1=-max(0, -cs(t))*4, lean=4, arm=s*16, ax=-6+s*4, tl=-3+s*3, cl=-s*7, hy=abs(s)*.8))
    fx = FX('#c83c34', '#ffb050', '#fff8d8')
    A = [dict(ax=-22, lean=-4, arm=10, by=1), dict(ax=-34, aw=-24, axy=-9, lean=-8, arm=22, by=1, hr=-4, rg=.2),
         dict(ax=8, aw=20, lean=6, arm=-8, by=1, axx=0, fx=[('sw', 46, 40, 24, 46, -118, -18)]),
         dict(ax=34, aw=30, lean=13, arm=-18, by=2.5, f0=6, fx=[('sw', 46, 42, 26, 46, -60, 34), ('st', 86, 66, 8)]),
         dict(ax=34, aw=30, lean=12, arm=-16, by=2.5, f0=6, fx=[('st', 86, 66, 5)]), dict(ax=14, aw=10, lean=5, arm=-6, by=1.5)]
    S = []                              # 도끼 자루로 땅을 찍고 콧김
    for i, (y, h, r) in enumerate(((0, 0, 0), (-3, -1, .1), (-6, -2, .2), (-6, -2, .3), (0, 1, .3), (0, 1, .25), (0, 0, .2), (0, 0, .1), (0, 0, 0), (0, 0, 0))):
        S.append(dict(axy=y, hr=h*2, hy=max(0, h), by=1 if i in (4, 5) else 0, rg=r, tl=sn(i/5)*3, fx=[('st', 70, 74, 7)] if i == 4 else [('st', 70, 74, 4)] if i == 5 else []))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#ffb050', '#fff8d8', '#e05018'), piv=(37, 76))

def harpy():
    fl = lambda t: -14*sn(t)
    I = [dict(by=-2+1.6*sn(i/6+.25), wa=10*sn(i/6), ta=3*sn(i/6), hs=sn(i/6), l0=3*sn(i/6), l1=-2*sn(i/6), blink=i == 4) for i in range(6)]
    R = [dict(by=-3+2.2*sn(i/8+.25), wa=20*sn(i/8), lean=8, l0=14, l1=18, ta=14, hs=2, hr=-4) for i in range(8)]
    fx = FX('#e0665c', '#ffd0a8', '#ffffff')
    A = [dict(wa=-16, lean=-6, by=-3), dict(wa=-26, lean=-10, by=-5, hs=-1), dict(wa=14, lean=8, by=-3, l0=-16, l1=-12, fx=[('sw', 48, 42, 30, 40, -70, 10)]),
         dict(wa=34, lean=12, by=-1, l0=-30, l1=-24, hs=2, fx=[('sw', 48, 42, 32, 45, -40, 48)]), dict(wa=28, lean=8, by=-1, l0=-18, l1=-14, hs=1), dict(wa=10, lean=3, by=-2)]
    S = []                              # 날개를 접어 몸을 감쌌다가 활짝 펼침
    for i, w in enumerate((8, 22, 38, 44, 44, 30, -10, -20, -12, 0)):
        S.append(dict(wa=w, by=-2+(.8 if w > 30 else -1.5 if w < 0 else 0), blink=w >= 38, hs=1 if w < 0 else 0, fx=[('st', 18, 18, 5), ('st', 80, 14, 4)] if i == 7 else []))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#ffb4b4', '#fff0cc', '#e0665c'), piv=(48, 70), hover=1)

def siren():
    N = lambda t: [(int(66+6*sn(t)), int(22-14*t), 0), (int(58+5*sn(t+.4)), int(16-10*((t+.5) % 1)), 1)]
    I = [dict(by=round(sn(i/6)*.5+.3), hs=1.6*sn(i/6), sk=sn(i/6), arm=2*sn(i/6), pl=round(sn(i/3)), str=(i % 4), blink=i == 5) for i in range(6)]
    R = [dict(by=-1+1.2*sn(i/8), lean=5, hs=2*sn(i/8)-1, sk=-3+2*sn(i/8), arm=6*sn(i/8), pl=0) for i in range(8)]
    fx = FX('#3a2c9c', '#8260d8', '#b8f8fc')
    A = [dict(arm=14, hr=-3, by=0, str=0), dict(arm=30, hr=-6, lean=-3, by=-1, str=1, sing=1),
         dict(arm=-34, sing=1, lean=3, str=2, sk=2, note=[(66, 14, 2), (60, 8, 0)], fx=[('ring', 62, 42, 7)]),
         dict(arm=-46, sing=1, lean=5, str=3, sk=3, hs=2, note=[(70, 8, 0), (62, 2, 1)], fx=[('ring', 64, 42, 12)]),
         dict(arm=-30, sing=1, lean=3, str=1, sk=2, hs=1, note=[(74, 3, 2)], fx=[('ring', 65, 42, 16)]), dict(arm=-8, str=0)]
    S = [dict(by=round(.4*sn(i/5)), hr=3*sn(i/10), sing=i in (2, 3, 4, 6, 7, 8), blink=1, str=i % 4, pl=round(sn(i/2.5)), hs=2*sn(i/5), arm=8*sn(i/10), sk=sn(i/5),
              note=N(i/10) if 1 < i < 9 else []) for i in range(10)]
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#b8f8fc', '#e0d4ff', '#4cd4be'), piv=(36, 70))

def mermaid():
    I = [dict(by=-1+1.2*sn(i/6), tail=5*sn(i/6), hs=1.4*sn(i/6+.2), arm=3*sn(i/6), blink=i == 4) for i in range(6)]
    R = [dict(by=-1+1.6*sn(i/8), tail=13*sn(i/8), lean=7, hs=2*sn(i/8), arm=10*sn(i/8), tr=4) for i in range(8)]
    fx = FX('#1e6cb4', '#74d0f4', '#ffffff')
    A = [dict(aa=8, tr=10, lean=-6, tail=-10, by=-1), dict(aa=16, tr=34, tx=-6, ty=-4, lean=-10, tail=-18, by=-2),
         dict(aa=-10, tr=72, tx=-6, ty=0, lean=8, tail=10, by=-1, hs=1), dict(aa=-14, tr=78, tx=1, ty=-1, lean=10, tail=18, by=0, hs=2, fx=[('st', 97, 44, 7)]),
         dict(aa=-10, tr=74, tx=-3, ty=0, lean=8, tail=10, hs=1, fx=[('st', 97, 44, 4)]), dict(aa=0, tr=26, lean=2, tail=0)]
    S = [dict(by=-1+1.2*sn(i/10), tail=16*sn(i/5), arm=-24*sn(i/20), hs=1.5*sn(i/5), blink=i in (3, 4, 5), hr=2*sn(i/10),
              bub=[(int(28+2*sn(i/3)), int(46-i*4), 0), (int(22+2*sn(i/4)), int(54-i*4), 1), (int(74+2*sn(i/3)), int(60-i*4), 1)] if 0 < i < 9 else []) for i in range(10)]
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#bcf0ff', '#ffffff', '#38a0dc'), piv=(46, 70), hover=1)

def griffin():
    I = [dict(by=(0, 0, .6, 1, 1, .5)[i], wa=3*sn(i/6), ta=2*sn(i/6), hy=(0, 0, 0, 1, 1, 0)[i]) for i in range(6)]
    R = []
    for i in range(8):
        d = quad_run(i/8, 6.5, 5, 1.6); d.update(wa=-10+16*sn(i/8), ta=-4+3*sn(i/8)); R.append(d)
    fx = FX('#bc6e22', '#ffe08c', '#ffffff')
    A = [dict(lean=-6, by=0, wa=8, f0=6, f0y=-3), dict(lean=-15, by=-1, wa=-16, f0=11, f0y=-15, f1=6, f1y=-7, hr=6, bk=2),
         dict(lean=-8, by=-1, wa=-24, f0=16, f0y=-14, f1=6, f1y=-5, bk=3, fx=[('sw', 66, 50, 14, 27, -90, 10)]),
         dict(lean=4, by=1, wa=10, f0=15, f0y=-3, f1=3, bk=2, hr=-4, fx=[('sw', 66, 52, 14, 28, -40, 62)]), dict(lean=3, by=1, wa=8, f0=11, hy=1), dict(lean=0, wa=3, f0=7)]
    S = []                              # 날개를 치켜 올리며 울음
    for i in range(10):
        u = (0, .3, .7, 1, 1, 1, .9, .6, .3, 0)[i]
        S.append(dict(wa=-20*u+(5*sn(i/2.5) if 2 < i < 7 else 0), hr=-14*u, hy=-1*u, bk=3*u if 2 < i < 7 else 0, by=0, lean=-3*u, ta=-4*u))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#ffe08c', '#ffffff', '#e09a3c'), piv=(50, 86))

def unicorn():
    I = [dict(by=(0, 0, .5, 1, 1, .5)[i], hy=(0, 0, 0, 1, 1, 0)[i], hs=2*sn(i/6), ta=2.4*sn(i/6), blink=i == 4) for i in range(6)]
    R = []
    for i in range(8):
        d = quad_run(i/8, 7, 5.5, 1.8); d.update(hs=-3+3*sn(i/8), ta=-9+3*sn(i/8), hr=3); R.append(d)
    fx = FX('#f48cc8', '#ffe8fc', '#ffffff')
    A = [dict(lean=-5, hr=-8, by=0, f0y=-3), dict(lean=-12, hr=-10, by=-1, f0=8, f0y=-13, f0ky=-3, f1=7, f1y=-8, hs=3, ta=4, fx=[('st', 72, 6, 5)]),
         dict(lean=0, hr=16, by=1, hs=-5, ta=-6, fx=[('st', 85, 27, 9)]), dict(lean=6, hr=24, by=2, hs=-8, ta=-9, f0=8, fx=[('st', 87, 41, 11)]),
         dict(lean=5, hr=20, by=2, hs=-5, ta=-6, f0=8, fx=[('st', 86, 37, 6)]), dict(lean=1, hr=6, by=1, hs=-2)]
    S = []                              # 앞발을 들고 뿔을 빛냄
    for i in range(10):
        u = (0, .3, .7, 1, 1, 1, .9, .6, .2, 0)[i]
        S.append(dict(lean=-9*u, hr=-4*u, f0=5+4*u, f0y=-13*u, f0k=3+4*u, f0ky=-3*u, f1=3*u, f1y=-4*u, hs=4*u*sn(i/5), ta=4*u,
                      sp=[(int(66-3*u), 0+i % 3, 0), (int(76+i % 2), 14+i, 1), (46-i, 6+i, 1), (84, 22-i, 2)] if 2 < i < 8 else [], fx=[]))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#ffb8dc', '#ffffff', '#b0ecff'), piv=(43, 76))

def dullahan():
    E = lambda t: [(int(34+3*sn(t)), int(22-14*(t % 1))), (int(56+3*sn(t+.3)), int(20-14*((t+.45) % 1)))]
    I = [dict(by=(0, 0, .5, 1, 1, .5)[i], fl=2.4*sn(i/3), fh=1.5*sn(i/6), cs=1.5*sn(i/6), gl=.1*sn(i/6), em=E(i/6)) for i in range(6)]
    R = []
    for i in range(8):
        t = i/8; s = sn(t)
        R.append(dict(by=-abs(s)*1.4+.7, f0=2+s*6, f1=-1-s*6, f0y=-max(0, cs(t))*4, f1y=-max(0, -cs(t))*4, lean=5, cs=6+2*s, ra=6+s*3, sw=8, fl=-6+2*sn(t*2), fh=-1, em=[(30-i, 14+i % 3)]))
    fx = FX('#0a7064', '#30dcac', '#e8fff4')
    A = [dict(ra=-16, sw=-14, lean=-4, cs=-1), dict(ra=-34, sw=-44, lean=-9, cs=-3, fh=3, fl=3), dict(ra=6, sw=34, lean=5, cs=5, fl=-5, fx=[('sw', 52, 42, 24, 45, -128, -30)]),
         dict(ra=34, sw=62, lean=10, by=1.5, cs=8, fl=-7, f0=6, fx=[('sw', 52, 44, 26, 46, -70, 36)]), dict(ra=34, sw=60, lean=9, by=1.5, cs=6, fl=-4, f0=6), dict(ra=12, sw=20, lean=3, cs=2)]
    S = []                              # 투구를 들어 올려 눈빛을 밝힘
    for i in range(10):
        u = (0, .3, .7, 1, 1, 1, 1, .6, .3, 0)[i]
        S.append(dict(hdy=-9*u, hdr=-10*u, fh=5*u, fl=3*sn(i/3), gl=.2*u, cs=2*sn(i/5), em=E(i/5)))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#80fcc8', '#e8fff4', '#14a488'), piv=(46, 76))

def golem():
    I = [dict(by=(0, 0, .5, 1, 1, .5)[i], fl=1.5*sn(i/6+.25), gl=1 if i in (2, 3) else 0, hy=(0, 0, 0, 1, 1, 0)[i]) for i in range(6)]
    R = []
    for i in range(8):
        t = i/8; s = sn(t)
        R.append(dict(by=-abs(s)*1.8+.9, lean=3*s, f0=1+s*4, f1=-1-s*4, f0y=-max(0, cs(t))*5, f1y=-max(0, -cs(t))*5, a0=-s*14, a1=-s*14, fl=1.2*sn(t*2), peb=[(24, 72, 0), (64, 73, 1)] if i in (2, 6) else []))
    fx = FX('#1498c4', '#90f4ff', '#ffffff')
    A = [dict(a0=-60, lean=-4, gl=1), dict(a0=-132, w0=-18, lean=-9, gl=1, by=-1, hr=-4), dict(a0=-84, w0=6, lean=6, gl=1, by=1, fx=[('sw', 68, 34, 26, 40, -100, -14)]),
         dict(a0=-34, w0=4, lean=12, gl=1, by=3, f0=5, hy=1, fx=[('st', 90, 68, 9)], peb=[(76, 62, 0), (96, 58, 1), (84, 52, 2)]), dict(a0=-32, w0=4, lean=11, by=3, f0=5, gl=1, peb=[(72, 54, 1), (99, 50, 0), (88, 44, 2)]), dict(a0=-14, lean=4, by=1)]
    S = []                              # 온몸의 룬이 차오르며 바위가 떠오름
    for i in range(10):
        u = (0, .3, .7, 1, 1, 1, 1, .6, .3, 0)[i]
        S.append(dict(fl=-5*u, a0=-10*u, a1=10*u, gl=1 if u > .5 else 0, hy=-2*u, blink=i == 1,
                      peb=[(16+i, 66-i*5, 2), (70-i, 70-i*5, 1), (88, 72-i*6, 2), (42, 74-i*2, 1)] if 1 < i < 9 else []))
    return dict(I=I, R=R, A=A, S=S, fx=fx, die=('#90f4ff', '#e0ffff', '#8e9aa8'), piv=(48, 75))

ALL = dict(minotaur=minotaur, harpy=harpy, siren=siren, mermaid=mermaid, griffin=griffin, unicorn=unicorn, dullahan=dullahan, monolith_golem=golem)
MOD = dict(monolith_golem='golem')
PAD = 10
EVO = {}
def one(a):
    name, i, p, meta = a
    if name in EVO: M0, draw = EVO[name]              # 진화형 4성 (evo4.py가 채움)
    else: m = importlib.import_module(MOD.get(name, name)); M0, draw = m.M, m.draw
    M = dict(M0); M.update(meta['fx'])
    lean = p.pop('_tilt', 0); dk = p.pop('_die', None); fxs = p.pop('fx', [])
    c = draw(p)
    c.T = getattr(c, 'fx0', np.eye(3))
    for f in fxs:
        if f[0] == 'sw': swoosh(c, *f[1:7])
        elif f[0] == 'st': star(c, f[1], f[2], f[3])
        elif f[0] == 'ring':
            for r, k in ((f[3], 1), (f[3]-1.6, 2)):
                P = [(f[1]+(r+.8)*math.cos(t), f[2]+(r+.8)*1.25*math.sin(t)) for t in np.linspace(-1.2, 1.2, 14)]
                Q = [(f[1]+(r-.1)*math.cos(t), f[2]+(r-.1)*1.25*math.sin(t)) for t in np.linspace(1.2, -1.2, 14)]
                c.poly(P+Q, 'fx%d' % k, smooth=False, flat=.5, line=False, shadow=0, glow=True)
    out = c.render(M)
    if fxs:      # 휘두른 자국은 몸 위에 반투명하고 짙게 (summoner/tone.py)
        import sys as _s; _s.path.insert(0, os.path.join(HERE, '..')); import tone
        c0 = draw(p); c0.T = getattr(c0, 'fx0', np.eye(3)); base = c0.render(M); cols = [meta['fx']['fx%d' % j][0] for j in range(3)]
        m = np.zeros(out.shape[:2], bool)
        for q in cols: m |= (out[..., :3] == np.array(q)[:3]).all(2) & (out[..., 3] > 0)
        m &= ~((out == base).all(2)); l = np.where(m[..., None], out, 0).astype(np.uint8); out = np.where(m[..., None], base, out).astype(np.uint8); out = tone.over(out, tone.soft(l, cols[0][:3]))
    if dk is not None and dk > 0: out = dissolve(out, dk, [hx(x) for x in meta['die']], 7+i)
    return name, i, out
def tasks(name):
    d = ALL[name](); fr = d['I'] + d['R'] + d['A']
    base = dict(d['A'][0]); base.pop('fx', None); base.pop('note', None)
    for j in range(6):
        q = dict(by=(1, 2, 3, 4, 5, 6)[j]*(.8 if not d.get('hover') else 1.2), lean=(-4, -8, -11, -13, -14, -15)[j], hy=(0, 1, 2, 2, 2, 2)[j], hr=(4, 8, 12, 14, 14, 14)[j], blink=1, _die=(0, 0, .22, .45, .68, .88)[j])
        if name == 'griffin' or name == 'unicorn': q['lean'] = -q['lean']*.5; q['hy'] = 2*(j > 0); q['hr'] = min(20, j*8)
        if name == 'harpy': q['wa'] = 10+j*7
        fr.append(q)
    fr += d['S']
    assert len(fr) == 36, (name, len(fr))
    return [(name, i, dict(p), d) for i, p in enumerate(fr)]
def main(names, write=True, prev='/home/claude/work/epic'):
    os.makedirs(prev, exist_ok=True)
    T = [t for n in names for t in tasks(n)]
    with Pool(2) as P: R = P.map(one, T, chunksize=4)
    info = {}
    for n in names:
        F = [r[2] for r in sorted([r for r in R if r[0] == n], key=lambda r: r[1])]
        A = np.stack([f[..., 3] > 0 for f in F]); H, W = F[0].shape[:2]
        # 테두리 잘림 확인
        for i in range(36):
            e = [s for s, v in (('위', A[i, 0].any()), ('왼', A[i, :, 0].any()), ('오른', A[i, :, -1].any())) if v]
            if e and i not in range(20, 26): print(n, i, '가장자리 닿음', e)
        idle = A[:6].any(0); ys, xs = np.where(idle); ix0, ix1, iy0, iy1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        al = A[:, :iy1+1].any(0); ys, xs = np.where(al); cx = (ix0+ix1)/2
        hw = int(math.ceil(max(cx-xs.min(), xs.max()+1-cx))); x0 = int(round(cx-hw)); w = hw*2; y0 = ys.min(); y1 = iy1
        if n in EVO and ALL[n]().get('hover'): y1 = max(iy1, np.where(A[[i for i in range(36) if not 20 <= i < 26]].any(0))[0].max()+1)   # 떠 있는 종: 아래로 처지는 장면까지
        h = y1-y0
        sh = np.zeros((h*3, w*12, 4), np.uint8)
        for i, f in enumerate(F):
            for yy in range(h):
                for xx in range(w):
                    X = x0+xx
                    if 0 <= X < W and f[y0+yy, X, 3]: sh[(i//12)*h+yy, (i % 12)*w+xx] = f[y0+yy, X]
        info[n] = (int(w), int(h), int(ix1-ix0), int(iy1-iy0))
        if write: Image.fromarray(sh).save(os.path.join(OUT, n+'.png'))
        Image.fromarray(sh).save(os.path.join(prev, 'sheet_%s.png' % n)); print(n, info[n], sh.shape)
        # GIF: 대기 → 걷기 → 공격 → 대기 → 특별 → 쓰러짐
        seq = [(i, 160) for i in range(6)] + [(6+i, 70) for i in range(8)]*2 + [(14+i, 65) for i in range(6)] + [(i, 160) for i in range(3)] + [(26+i, 110) for i in range(10)] + [(20+i, 90) for i in range(6)]
        ims = [big(sh[(i//12)*h:(i//12+1)*h, (i % 12)*w:(i % 12+1)*w], 4).convert('RGB') for i, _ in seq]
        ims[0].save(os.path.join(prev, 'an_%s.gif' % n), save_all=True, append_images=ims[1:], duration=[d for _, d in seq], loop=0)
    if write:                               # SummonSprite.Epic 칸 크기 (칸 w·h, 몸 w·h)를 자바에 맞춤
        import re
        jp = os.path.join(OUT, '..', '..', '..', 'java', 'com', 'shatteredpixel', 'shatteredpixeldungeon', 'sprites', 'SummonSprite.java')
        j = open(jp).read()
        for n, v in info.items():
            j, k = re.subn(r'("sprites/summons/%s\.png", )\d+, \d+, \d+, \d+' % n, r'\g<1>%d, %d, %d, %d' % v, j)
            if k != 1: print('자바 칸 크기를 못 찾음', n)
        open(jp, 'w').write(j)
    p = os.path.join(prev, 'info.json'); old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(info); json.dump(old, open(p, 'w'))
if __name__ == '__main__':
    main([a for a in sys.argv[1:] if a in ALL] or ['minotaur'], write='write' in sys.argv)      # 나머지 일곱은 gem_epics/gem.py
