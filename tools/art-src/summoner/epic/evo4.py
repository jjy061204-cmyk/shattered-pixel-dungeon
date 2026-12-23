# 진화형 4성 16종 (12-23): 자세표 → sprites/summons/<이름>.png 36장 (build4와 같은 차례)   python3 evo4.py write [이름…]
import sys, build4
from build4 import *
import evo4a, evo4b
def pick(d, **k): d = dict(d); d.update(k); return d
U = (0, .3, .7, 1, 1, 1, .9, .6, .3, 0)       # 특별 대기의 세기

def slime(fx, die, sw=None, S=None, extra=lambda i, n: {}):
    # 원작 슬라임처럼: 늘었다 눌렸다, 뛰어올라 덮침
    I = [pick(extra(i, 6), sx=1-.018*sn(i/6), sy=1+.03*sn(i/6), jig=sn(i/6), hy=-.6*sn(i/6), blink=i == 5) for i in range(6)]
    R = []
    for i, (x, y, b) in enumerate(((1.06, .9, 0), (1.1, .84, 0), (.96, 1.06, -2), (.93, 1.1, -6), (.94, 1.08, -8), (.97, 1.03, -5), (1.04, .94, 0), (1.09, .87, 0))): R.append(pick(extra(i, 8), sx=x, sy=y, by=b, jig=b*.3, hy=b*.18))
    A = [pick(extra(0, 6), sx=1.1, sy=.84), pick(extra(1, 6), sx=.92, sy=1.13, by=-7, lean=-5, hy=-2), pick(extra(2, 6), sx=.94, sy=1.1, by=-11, lean=9, hy=-2, mw=1),
         pick(extra(3, 6), sx=1.16, sy=.78, lean=3, hy=1, mw=1, gl=1, fx=sw or [('st', 82, 60, 9), ('st', 4, 62, 6)]), pick(extra(4, 6), sx=1.1, sy=.86, mw=.8, gl=.6, fx=[('st', 86, 54, 5)]), pick(extra(5, 6), sx=.98, sy=1.03)]
    S = S or [pick(extra(i, 10), sx=1+.05*u, sy=1-.05*u+.03*sn(i/2.5)*u, gl=u, jig=2*sn(i/3)*u, hy=-3*u*abs(sn(i/4)), hr=6*sn(i/5)*u, mw=.5+.5*u, blink=i == 1) for i, u in enumerate(U)]
    return dict(I=I, R=R, A=A, S=S, fx=FX(*fx), die=die, piv=(42, 70))
def quad(fx, die, sw, bite=1, howl=1, S=None):
    I = [dict(by=(0, 0, .5, 1, 1, .5)[i], hy=(0, 0, 0, 1, 1, 0)[i], hs=sn(i/6), ta=2*sn(i/6), wa=3*sn(i/6), gl=.4+.4*sn(i/6), blink=i == 4) for i in range(6)]
    R = [pick(quad_run(i/8, 7, 5, 1.7), hs=-1.5+1.5*sn(i/8), ta=-3+3*sn(i/8), wa=-6+10*sn(i/8), er=8) for i in range(8)]
    A = [dict(lean=-4, by=1, hy=1, f0y=-2), dict(lean=-11, by=-1, hr=-6, f0=8, f0y=-11, f1=5, f1y=-6, bk=3*bite, hs=2, wa=-14), dict(lean=0, by=-1, hx=4, hr=2, f0=12, f0y=-7, bk=5*bite, hs=-2, wa=8, fx=[('sw',)+sw+(-80, 0)]),
         dict(lean=6, by=1, hx=6, hr=6, f0=11, f1=4, bk=1*bite, hs=-3, wa=14, gl=1, fx=[('sw',)+sw+(-40, 50), ('st', sw[0]+sw[3]-3, sw[1]+6, 7)]), dict(lean=5, by=1, hx=4, hr=4, f0=8, f1=2, bk=.6*bite, hs=-1, wa=8, fx=[('st', sw[0]+sw[3]-3, sw[1]+6, 4)]), dict(lean=1, hx=1, f0=4)]
    S = S or [dict(lean=-3*u*howl, hr=-20*u*howl, hy=-1.5*u, bk=3.4*u*bite if 2 < i < 8 else 0, hs=2*sn(i/3)*u, ta=4*sn(i/4), wa=-18*u, gl=u, blink=(2 < i < 8) and howl > .9) for i, u in enumerate(U)]
    return dict(I=I, R=R, A=A, S=S, fx=FX(*fx), die=die, piv=(42, 70))
def biped(fx, die, sw, S, lunge=0, extra=lambda i, n: {}):
    I = [pick(extra(i, 6), by=(0, 0, .5, 1, 1, .5)[i], hy=(0, 0, 0, .8, .8, 0)[i], cs=1.4*sn(i/6), hs=1.4*sn(i/6), fl=1.6*sn(i/3), gl=.3+.3*sn(i/6), wa=3*sn(i/6), ta=2*sn(i/6), ax=1.2*sn(i/6), er=.8*sn(i/6), blink=i == 4) for i in range(6)]
    R = []
    for i in range(8):
        t = i/8; s = sn(t)
        R.append(pick(extra(i, 8), by=-abs(s)*1.6+.8, f0=2+s*6, f1=-1-s*6, f0y=-max(0, cs(t))*4, f1y=-max(0, -cs(t))*4, lean=4, cs=4+2*s, hs=-2+s, ax=4+s*4, la=-s*14, fl=-3+2*sn(t*2), wa=-6+8*s, ta=-3+3*s, er=2*s, gl=.3))
    A = [dict(ax=-14, lean=-4, cs=-1, fl=2), dict(ax=-32, aw=-12, lean=-9, cs=-3, by=-1, hr=-4, fl=4, gl=.6, la=10, wa=-12), dict(ax=10, aw=16, lean=5, cs=4, fl=-5, la=-10, bk=2, gl=1, wa=10, fx=[('sw',)+sw+(-122, -30)]),
         dict(ax=30, aw=30, lean=11, by=1.5, cs=7, fl=-6, f0=6, la=-20, bk=3, gl=1, wa=16, er=3, fx=[('sw',)+sw+(-70, 24), ('st', sw[0]+sw[3], sw[1]+4, 8)]), dict(ax=28, aw=26, lean=9, by=1.5, cs=5, fl=-3, f0=6, la=-14, bk=1, gl=.6, wa=10, fx=[('st', sw[0]+sw[3], sw[1]+4, 5)]), dict(ax=10, aw=8, lean=3, cs=2)]
    A = [pick(extra(i, 6), **a) for i, a in enumerate(A)]
    return dict(I=I, R=R, A=A, S=S, fx=FX(*fx), die=die, piv=(40, 70))
def raise_staff(k=1, **more):        # 무기를 치켜들고 빛냄
    return [dict(ax=-9*u*k, by=-1*u, hr=-6*u, hy=-1*u, gl=1.4*u, fl=2.4*sn(i/2.5), cs=2*sn(i/5), hs=2*sn(i/4), er=-3*u, bk=3*u if 2 < i < 8 else 0, la=16*u, wa=-16*u, ta=5*sn(i/5), blink=i == 1, **{a: f(i, u) for a, f in more.items()}) for i, u in enumerate(U)]
def floaty(fx, die, S, atk):
    I = [dict(by=-3+1.5*sn(i/6), wa=7*sn(i/6), hs=1.4*sn(i/6), sk=1.2*sn(i/6), fl=1.4*sn(i/6+.25), gl=.3+.3*sn(i/6), la=3*sn(i/6), blink=i == 4) for i in range(6)]
    R = [dict(by=-4+2*sn(i/8), wa=14*sn(i/8*2), lean=7, hs=-2+1.5*sn(i/8), sk=-3+sn(i/8), fl=1.8*sn(i/8), la=14, a1=8, a0=8, gl=.4) for i in range(8)]
    return dict(I=I, R=R, A=atk, S=S, fx=FX(*fx), die=die, piv=(42, 66), hover=1)

def P_king(): return slime(('#128a26', '#a4ff94', '#ffffff'), ('#58e85c', '#f0ffe4', '#f4c84c'))
def P_glac(): return slime(('#165cba', '#84c8f8', '#ffffff'), ('#84c8f8', '#ffffff', '#2a8ae6'))
def P_volc(): return slime(('#c83408', '#ffa428', '#fff4a8'), ('#ffa428', '#fff4a8', '#ee5218'), extra=lambda i, n: dict(fl=2*sn(i/n), gl=.3+.3*sn(i/n)))
def P_abys(): return slime(('#4a0c70', '#d050f0', '#ffd8ff'), ('#d050f0', '#ffd8ff', '#5a4490'), extra=lambda i, n: dict(tn=2*math.pi*i/n, tw=i % 3, mw=.5+.15*sn(i/n)))
def P_fen(): return quad(('#1864b4', '#a8f8ff', '#ffffff'), ('#b4d4f0', '#ffffff', '#5a6cac'), (78, 42, 12, 25))
def P_moon():
    d = quad(('#5c4cc0', '#d4ecff', '#ffffff'), ('#c0b4ff', '#ffffff', '#ffe88a'), (76, 30, 12, 26), bite=0)
    d['S'] = [dict(by=0, lean=-2*u, hr=-12*u, hy=-1*u, hs=2*sn(i/2.5)*u, ta=4*sn(i/5), er=-6*u, blink=2 < i < 8, sp=[(74+i % 2, -2+i % 3), (84, 14+i), (46, 2+i), (30-i, 20-i)][:4] if 2 < i < 8 else []) for i, u in enumerate(U)]
    return d
def P_mtn():
    d = quad(('#345026', '#e8f4b4', '#ffffff'), ('#b0c874', '#ffffff', '#726454'), (88, 44, 10, 20), howl=.5)
    for i, r in enumerate(d['R']):
        for k in ('h0', 'h1', 'f0', 'f1'): r[k] *= .5; r[k+'y'] *= .55
        r['lean'] *= .4; r['by'] *= .6
    for a in d['A']:
        a['lean'] = a.get('lean', 0)*.45; a['f0'] = a.get('f0', 0)*.5; a['f0y'] = a.get('f0y', 0)*.6
    return d
def P_bas(): return quad(('#5c2c88', '#f498ff', '#ffffff'), ('#94d484', '#ffffff', '#b478dc'), (74, 26, 12, 26))
def P_gob(): return biped(('#1c7c20', '#c4ff84', '#ffffff'), ('#c4ff84', '#ffffff', '#f4c84c'), (60, 38, 22, 42), raise_staff())
def P_mush(): return biped(('#0c7470', '#b0ffe0', '#ffffff'), ('#ff9cc4', '#ffffff', '#5cecc0'), (58, 40, 22, 40), raise_staff())
def P_kob(): return biped(('#c03808', '#ffd458', '#ffffff'), ('#ffa468', '#fff4a8', '#c4402a'), (56, 38, 26, 48), raise_staff())
def P_frog():
    d = biped(('#a02c58', '#ffbcd0', '#ffffff'), ('#b0f088', '#ffffff', '#f4c84c'), (62, 40, 20, 38), raise_staff(gl=None) if 0 else [dict(by=-.6*u, hy=-1*u, gl=u*(.75+.25*sn(i/2)), cs=1.5*sn(i/5), blink=3 <= i <= 6, ax=2*sn(i/5)) for i, u in enumerate(U)])
    for f in d['I']+d['R']+d['A']: f['gl'] = 0
    for i, f in enumerate(d['I']): f['gl'] = max(0, sn(i/6))*.22
    # 공격: 홀을 뒤로 젖히고 혀를 날름
    d['A'] = [dict(ax=-8, lean=-4, hy=1), dict(ax=-16, lean=-7, by=1, hy=1, cs=-2), dict(ax=-6, lean=4, tg=14, cs=3), dict(ax=-4, lean=6, tg=27, cs=5, fx=[('st', 96, 32, 8)]), dict(ax=-4, lean=5, tg=17, cs=3, fx=[('st', 96, 32, 4)]), dict(lean=2)]
    for i, r in enumerate(d['R']): r['by'] = (1, 2, -3, -7, -8, -5, 0, 1)[i]; r['f0'] = (0, 2, 3, 4, 5, 6, 3, 1)[i]; r['f1'] = r['f0']-3; r['f0y'] = r['f1y'] = min(0, r['by']*.8)
    return d
def P_queen():
    sp = lambda i: [(6+i, 20-i), (74-i, 8+i), (20, 58-2*i), (66, 56-i)]
    atk = [dict(by=-3, ax=-12, wa=-6), dict(by=-4, ax=-26, wa=-14, lean=-4, gl=.6, hy=-1), dict(by=-4, ax=14, wa=8, lean=4, gl=1, sing=1, fx=[('st', 82, 24, 9)]), dict(by=-3, ax=26, wa=14, lean=6, gl=1.4, sing=1, sk=-3, hs=-2, fx=[('st', 88, 32, 12), ('st', 78, 16, 5)]), dict(by=-3, ax=20, wa=8, lean=4, gl=.8, sk=-2, fx=[('st', 90, 34, 7)]), dict(by=-3, ax=6)]
    S = [dict(by=-3-1.5*u, wa=-10*u+5*sn(i/2.5)*u, ax=-8*u, la=40*u, hs=2*sn(i/5), sk=1.5*sn(i/5), gl=1.2*u, blink=2 < i < 7, hr=3*sn(i/10), sp=sp(i) if 1 < i < 9 else []) for i, u in enumerate(U)]
    return floaty(('#8c4cd4', '#ffc8dc', '#ffffff'), ('#ffc8dc', '#ffffff', '#74dcf8'), S, atk)
def P_earth():
    atk = [dict(by=-3, hdx=-6, hdy=-4, lean=-4), dict(by=-4, hdx=-12, hdy=-14, lean=-9, gl=.6, a1=-14), dict(by=-3, hdx=8, hdy=-10, lean=5, gl=1, fx=[('sw', 66, 38, 14, 28, -90, 0)]), dict(by=-1, hdx=14, hdy=4, lean=10, gl=1.4, a1=8, fx=[('st', 92, 58, 11)], peb=[(84, 40, 0), (76, 60, 1), (94, 36, 2)]), dict(by=-1, hdx=12, hdy=4, lean=8, gl=.8, peb=[(86, 32, 1), (74, 54, 0)], fx=[('st', 92, 58, 6)]), dict(by=-2, hdx=4, lean=3)]
    S = [dict(by=-3-2*u, fl=-3*u, a1=-8*u, a0=8*u, gl=1.4*u, hs=2*sn(i/5), blink=i == 1, peb=[(10+i, 60-i*5, 2), (66-i, 62-i*5, 1), (80, 66-i*6, 2), (38, 72-i*2, 1)] if 1 < i < 9 else []) for i, u in enumerate(U)]
    return floaty(('#a44c08', '#ffe07c', '#ffffff'), ('#ffe07c', '#ffffff', '#b88a58'), S, atk)
def P_tree():
    d = biped(('#1c682c', '#b0e47c', '#ffffff'), ('#b0e47c', '#ffffff', '#ff98c0'), (58, 40, 22, 42), [dict(by=0, ax=-12*u, la=12*u, hs=2.4*sn(i/4), gl=u, bk=2.4*u if 2 < i < 8 else 0, sp=[((8+17*j+i*2) % 80, 6+(i*6+j*13) % 58) for j in range(6)] if 0 < i < 9 else []) for i, u in enumerate(U)])
    for r in d['R']:
        for k in ('f0', 'f1'): r[k] *= .55; r[k+'y'] *= .6
        r['ax'] = r['ax']*1.4; r['lean'] = 2
    for i, a in enumerate(d['A']): a['ax'] = (-14, -34, 24, 58, 52, 18)[i]; a['lean'] = a.get('lean', 0)*.6; a.pop('aw', None)
    return d
def P_fly():
    atk = [dict(by=-3, lean=-5, wa=-10), dict(by=-5, lean=-14, wa=-20, gl=.8), dict(by=-4, lean=-22, wa=14, gl=1.2, fx=[('st', 4, 66, 6)]), dict(by=-3, lean=8, wa=20, gl=1.6, hr=4, fx=[('st', 86, 34, 11), ('st', 78, 48, 5)]), dict(by=-3, lean=5, wa=6, gl=.9, fx=[('st', 90, 34, 6)]), dict(by=-3, lean=2)]
    S = [dict(by=-3-2*u, wa=14*sn(i/2.5)*u, hs=2*sn(i/4), gl=1.5*u, hr=-8*u, sp=[(4+i, 44-i*3), (24, 74-i*2), (70+i, 60-i*3), (50-i, 74-i)] if 1 < i < 9 else []) for i, u in enumerate(U)]
    return floaty(('#0c7470', '#a8ffd8', '#ffffff'), ('#a8ffd8', '#ffffff', '#e0b8ff'), S, atk)
POSES = dict(slime_king=P_king, slime_glacier=P_glac, slime_volcano=P_volc, slime_abyss=P_abys, fenrir=P_fen, moon_rabbit=P_moon, mountain_turtle=P_mtn, basilisk=P_bas, goblin_king=P_gob, mush_lord=P_mush, dragon_kobold=P_kob, frog_king=P_frog,
             fairy_queen=P_queen, earth_lord=P_earth, elder_treant=P_tree, aurora_fly=P_fly)
build4.EVO.update(evo4a.SP); build4.EVO.update(evo4b.SP); build4.ALL.update(POSES)
if __name__ == '__main__':
    a = sys.argv[1:]; w = 'write' in a; a = [x for x in a if x != 'write']
    print(build4.main(a or list(POSES), write=w))
