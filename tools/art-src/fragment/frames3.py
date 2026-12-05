# 요그제바 분체 기사 2판: 기괴한 목각인형(마리오네트) 동작, 170여 프레임 (64x64)
#  - 위쪽 줄 묶음에 매달린 몸: 머리·두 손목·두 무릎에 줄, 팔다리는 늘어져 흔들리고 발끝은 처짐
#  - 줄에 끌려 올라가듯 툭툭 끊기는 동작(멈춤 → 확 꺾임 → 떨림), 사람이 못 꺾는 각도로 꺾이는 머리
#  - 돌진은 1판 그대로 (줄만 함께)
from knight3 import *
import frames as F
from PIL import Image
import math, random

arc_fx,speed_lines,ring_fx,sparks=F.arc_fx,F.speed_lines,F.ring_fx,F.sparks
glitch,rift_line,hidden_fr,shatter=F.glitch,F.rift_line,F.hidden,F.shatter
SC=F.SC
STR=95

def M(**kw):
    d=dict(ph=0.0,eye=2,thrust=1,halo=0.0,fins=0.0,visor=2,str=STR)
    d.update(kw); return d

# ── 매달린 기본 자세 ──
HANG=dict(by=0.0,knee=1.0,toe_f=0.55,toe_b=0.5,E2=(44.8,27.0),H2=(44.6,33.6),sa=1.52,blade=20,
          E1=(21.6,27.0),H1=(21.4,33.6),ht=0.28,hdy=0.5,hdx=0.3,lean=0.04,swing=0.0,eye=2,visor=1,
          fin_spread=-0.1)

def mix(a,b,t):
    """두 자세 사이 (숫자·좌표만 섞고 나머지는 b를 따름)"""
    out=dict(b)
    for k,v in a.items():
        if k not in b: out[k]=v; continue
        w=b[k]
        if isinstance(v,(int,float)) and isinstance(w,(int,float)) and not isinstance(v,bool):
            out[k]=v+(w-v)*t
        elif isinstance(v,tuple) and isinstance(w,tuple) and len(v)==len(w):
            out[k]=tuple(v[i]+(w[i]-v[i])*t for i in range(len(v)))
    return out

def P_(base,**kw):
    d=dict(base); d.update(kw); return d

def jit(p,seed,amt=0.5):
    """떨림: 몸·손·머리가 미세하게 덜덜"""
    rr=random.Random(seed); q=dict(p)
    q['bx']=q.get('bx',0)+rr.uniform(-amt,amt)
    q['by']=q.get('by',0)+rr.uniform(-amt*0.6,amt*0.6)
    q['ht']=q.get('ht',0)+rr.uniform(-0.06,0.06)*amt*2
    if 'H2' in q: q['H2']=(q['H2'][0]+rr.uniform(-amt,amt),q['H2'][1]+rr.uniform(-amt,amt))
    q['str_ph']=rr.random()
    return q

def R(p,**kw): return draw(M(**P_(p,**kw)))

# ═════════ 대기 (24) : 매달린 채 흔들리고 머리가 툭 꺾임 ═════════
def idle(i):
    t=i/24.0; w=2*math.pi*t
    p=dict(HANG)
    p['swing']=0.05*math.sin(w)
    p['by']=0.9*math.sin(2*w)
    p['H2']=(44.6+0.9*math.sin(w-0.9),33.6+0.3*math.sin(2*w-0.6))
    p['E2']=(44.8+0.4*math.sin(w-0.6),27.0)
    p['H1']=(21.4+0.8*math.sin(w-1.1),33.6+0.3*math.sin(2*w-0.9))
    p['sa']=1.52+0.09*math.sin(w-1.3)
    p['toe_f']=0.55+0.14*math.sin(w-1.0); p['toe_b']=0.5+0.14*math.sin(w-1.4)
    p['ra']=(0.6*math.sin(w-0.8),0); p['la']=(0.6*math.sin(w-1.2),0)
    ht=0.28+0.05*math.sin(w-0.5)
    tw={14:-0.42,15:-0.47,16:-0.08,17:0.36}
    if i in tw: ht=tw[i]
    p['ht']=ht
    p['look']={6:1,7:1,8:1,19:-1,20:-1}.get(i,0)
    p['eye']=3 if i in (0,1,2,12,13,14,15) else 2
    p['visor']=3 if i in (14,15) else 1
    p['fins']=t; p['halo']=t*0.25; p['ph']=t; p['str_ph']=t
    p['thrust']=1+(i%2)
    if i in (14,15): p['bx']=0.6 if i==14 else -0.4
    return R(p)

# ═════════ 돌진 (6) : 1판 그대로 + 줄 ═════════
def dash(i):
    S=dict(str=STR,str_ph=i/6.0)
    if i==0:
        return draw(M(by=1,knee=1,lean=-0.06,thrust=0,fin_spread=0.25,eye=3,hdy=1,sa=1.4,
                      H2=(45.6,31.6),E2=(44.4,25.6),sway=-0.6,**S))
    if i==1:
        return draw(M(by=-1,lean=0.38,thrust=3,boost=2,fin_spread=0.7,eye=3,visor=3,blade_back=True,sa=2.55,blade=20,
                      H2=(44.6,31),E2=(45.6,25),sway=-1.6,rk=(-1,1),ra=(-2,1),lk=(-1,1),la=(-2,1),
                      afx=speed_lines(11,14,50,18,n=6,length=(4,9)),**S))
    if i in (2,3):
        return draw(M(by=-1 if i==2 else 0,lean=0.58,thrust=3,boost=3,fin_spread=1.0,fins=0.25*i,eye=4,visor=4,
                      blade_back=True,sa=2.7,blade=20,H2=(44,31),E2=(45.2,25),sway=-2.2,
                      rk=(-2,1),ra=(-3,1),lk=(-2,1),la=(-3,1),halo=0.1*i,
                      afx=speed_lines(20+i,8,54,22,n=14,length=(6,16)),**S))
    if i==4:
        return draw(M(by=0,lean=-0.28,thrust=4,boost=0,fin_spread=0.45,eye=3,visor=3,sa=0.7,blade=21,
                      H2=(47.4,31),E2=(45.8,25.2),sway=1.8,rk=(1,0),ra=(2,0),
                      fx=sparks(31,40,58,4,6,(WHITE,CY[4],EN[4])),
                      afx=speed_lines(41,20,48,18,n=5,length=(3,7),alpha=90),**S))
    return draw(M(by=1,lean=-0.08,thrust=2,fin_spread=0.15,eye=3,sa=0.95,sway=0.8,knee=1,
                  fx=sparks(52,38,59,3,2,(CY[4],EN[3])),**S))

# ═════════ 베기 (11 + 거둠 7) : 손목 줄이 툭툭 끌어올림 → 젖힌 채 떨림 → 확 베기 → 팔이 진자처럼 늘어져 흔들림 ═════════
WIND=dict(HANG,E2=(46.6,18.6),H2=(43.6,11.6),sa=-2.15,blade=13,arm_up=True,hdx=-1,lean=-0.18,by=-1,ht=-0.25,
          eye=4,visor=4,fin_spread=0.6,halo=0.08,sway=-1.4,boost=1,knee=0.0,toe_f=0.35,toe_b=0.3,str_hi=0.4)
def slash(i):
    if i==0:   # 머리가 먼저 툭 돌아 노려봄
        return R(HANG,ht=-0.12,look=1,eye=3,visor=3,bx=0.6)
    if i==1:
        return R(jit(P_(HANG,ht=-0.18,look=1,eye=3,visor=3),11,0.4))
    if i==2:   # 손목 줄이 확 당김: 손이 팔꿈치보다 먼저 올라가고 칼은 아래로 덜렁
        return R(HANG,ht=-0.18,look=1,eye=3,visor=3,H2=(46.8,24.2),E2=(47.0,28.4),sa=1.85,blade=19,str_hi=0.5,lean=-0.06)
    if i==3:
        return R(jit(P_(HANG,ht=-0.2,look=1,eye=3,visor=3,H2=(46.8,24.6),E2=(47.0,28.6),sa=1.95,blade=19,str_hi=0.5),13,0.35))
    if i==4:   # 한 번 더 당김
        return R(HANG,ht=-0.22,look=1,eye=3,visor=3,H2=(46.0,17.4),E2=(48.0,23.2),sa=2.25,blade=17,arm_up=True,str_hi=0.6,lean=-0.1,by=-0.5)
    if i==5:   # 칼끝이 위로 홱 뒤집혀 젖힌 자세로
        return R(WIND)
    if i in (6,7):   # 젖힌 채 덜덜 떨며 버팀
        return R(jit(WIND,20+i,0.55),fx=sparks(23+i,37,2,2,2,(WHITE,EN[5])))
    if i==8:   # 확 벰
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.85,-0.35,th=2.2)
        return R(HANG,by=0,eye=4,visor=4,lean=0.18,hdx=0.5,ht=-0.05,sa=-0.25,blade=13,E2=(47.6,20.2),H2=(51.6,19.6),
                 fin_spread=0.5,sway=1.2,boost=2,fx=fx,afx=afx,knee=0.5,str_hi=0.3)
    if i==9:
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.2,1.0,th=2.4)
        fx2,afx2=arc_fx(SC[0],SC[1],17.5,-1.85,-1.2,th=1.2,core=EN[3],mid=EN[2])
        return R(HANG,by=1,eye=3,visor=3,lean=0.26,hdx=1,ht=0.15,sa=1.15,blade=20,E2=(48.6,25.2),H2=(50.4,30.6),
                 fin_spread=0.35,sway=2.0,boost=1,knee=1,swing=0.03,fx=fx,afx=afx+[(x,y,EN[2],110) for (x,y,c,g) in fx2]+afx2)
    if i==10:  # 끝까지 휘둘러 몸이 앞으로 쏠림
        fx,afx=arc_fx(SC[0],SC[1],17.5,0.2,1.75,th=1.6,core=EN[5],mid=EN[3])
        return R(HANG,by=1,eye=3,lean=0.22,hdx=1,ht=0.45,sa=1.95,blade=19,knee=1.5,E2=(46.6,27.2),H2=(45.6,33.4),
                 fin_spread=0.2,sway=1.6,swing=0.07,fx=fx+sparks(55,52,44,4,4),afx=afx)
    return None

def slash_recover(i):
    # 팔이 진자처럼 뒤로 넘어갔다 돌아옴, 머리는 앞으로 덜렁
    seq=[dict(H2=(43.2,35.0),E2=(45.4,29.0),sa=2.3,swing=0.06,ht=0.55,lean=0.12,by=1,knee=1.4),
         dict(H2=(47.8,33.8),E2=(46.0,27.4),sa=1.2,swing=-0.04,ht=0.22,lean=0.02,by=0.5),
         dict(H2=(43.8,34.4),E2=(44.8,27.6),sa=1.75,swing=0.035,ht=0.4,by=0.2),
         dict(H2=(46.2,33.8),E2=(45.0,27.2),sa=1.38,swing=-0.02,ht=0.24),
         dict(H2=(44.2,33.7),E2=(44.8,27.0),sa=1.6,swing=0.012,ht=0.33),
         dict(H2=(45.0,33.6),E2=(44.8,27.0),sa=1.48,swing=-0.005,ht=0.27),
         dict()]
    p=P_(HANG,**seq[i]); p['str_ph']=i/7.0; p['eye']=3 if i<2 else 2
    return R(p)

# ═════════ 시공 화살 조준 (8 + 반복 4) : 머리를 옆으로 90도 꺾고, 팔을 세 번에 나눠 툭툭 들어 올림 ═════════
AIMP=dict(HANG,E2=(47.4,21.4),H2=(52.6,21.6),blade=0,charge=1,ht=-0.95,hdx=-0.4,hdy=0.8,lean=-0.06,eye=3,visor=3,
          fin_spread=0.3,toe_f=0.5,toe_b=0.45)
def aim(i):
    if i==0:
        return R(HANG,ht=-0.85,hdx=-0.3,hdy=0.8,eye=3,visor=3,bx=-0.5)
    if i==1:
        return R(jit(P_(HANG,ht=-0.95,hdx=-0.4,hdy=0.8,eye=3,visor=3),31,0.4))
    if i==2:   # 1단: 칼이 줄어들며 팔이 툭
        return R(HANG,ht=-0.95,hdx=-0.4,hdy=0.8,eye=3,visor=3,H2=(47.6,29.0),E2=(46.4,25.6),blade=13,sa=1.25,str_hi=0.5,
                 fx=sparks(33,52,40,3,3,(EN[4],WHITE)))
    if i==3:
        return R(jit(P_(HANG,ht=-0.95,hdx=-0.4,hdy=0.8,eye=3,visor=3,H2=(47.6,29.2),E2=(46.4,25.8),blade=12,sa=1.3),34,0.35))
    if i==4:   # 2단
        return R(HANG,ht=-0.97,hdx=-0.4,hdy=0.8,eye=3,visor=3,H2=(50.4,25.4),E2=(47.2,23.2),blade=6,sa=0.6,str_hi=0.5,lean=-0.03,
                 fx=sparks(35,56,28,3,3,(EN[4],WHITE)))
    if i==5:
        return R(jit(P_(HANG,ht=-0.97,hdx=-0.4,hdy=0.8,eye=3,visor=3,H2=(50.4,25.6),E2=(47.2,23.4),blade=5,sa=0.6),36,0.35))
    if i==6:   # 3단: 지나치게 올라갔다가
        return R(AIMP,H2=(53.6,20.4),E2=(47.6,20.8),str_hi=0.6,charge=1)
    return R(AIMP)

def aim_loop(i):
    p=jit(AIMP,40+i,0.3)
    p['charge']=2+(i%2); p['eye']=4 if i%2==0 else 3; p['visor']=4 if i%2==0 else 3
    p['ht']=-0.95+[0,0.06,-0.04,0.05][i]
    p['fins']=0.1*i; p['halo']=0.03*i; p['thrust']=2; p['ph']=0.5*i
    k=i%2
    p['afx']=ring_fx(55,21.6,6.5-k*1.5,5.5-k*1.2,EN[3],120,gap=0.45,seed=7+i)
    return R(p)

# ═════════ 발사 (9) : 섬광 → 반동으로 몸이 줄에 매달린 채 뒤로 흔들림 → 팔이 툭 떨어짐 → 칼이 다시 맺힘 ═════════
def fire(i):
    if i==0:
        fl=[]
        for a in range(0,360,45):
            r=math.radians(a)
            for d in range(2,6 if a%90==0 else 4):
                fl.append((int(56+math.cos(r)*d+0.5),int(21.6+math.sin(r)*d+0.5),WHITE if d<3 else EN[4],True))
        for x in range(57,64): fl.append((x,22,WHITE,True)); fl.append((x,21,EN[5],True))
        return R(AIMP,eye=5,visor=4,E2=(46.8,21.6),H2=(51.8,21.8),lean=-0.16,hdx=-0.9,charge=3,fin_spread=0.5,fx=fl,boost=1)
    if i==1:
        sm=ring_fx(56,22,3.5,3.0,EN[2],150,gap=0.3,seed=3)+ring_fx(56,22,5.5,4.5,EN[1],90,gap=0.5,seed=4)
        return R(AIMP,eye=4,E2=(46,22.2),H2=(50.0,23.0),lean=-0.22,swing=-0.07,hdx=-1,ht=-0.7,charge=1,afx=sm)
    if i==2:   # 팔이 툭 떨어짐
        return R(HANG,blade=0,E2=(46.4,25.4),H2=(48.0,30.6),swing=-0.06,ht=-0.45,lean=-0.1,eye=3,
                 afx=ring_fx(57,23,6.5,5.5,EN[1],60,gap=0.6,seed=5))
    if i==3:
        return R(HANG,blade=0,E2=(44.8,27.0),H2=(45.2,33.8),swing=0.045,ht=0.1,lean=0.02,eye=3)
    if i==4:   # 칼날이 지직거리며 다시 맺힘
        return R(HANG,blade=8,sa=1.6,swing=-0.03,ht=0.3,fx=sparks(81,46,40,3,3,(EN[4],WHITE)))
    if i==5:
        return R(HANG,blade=15,sa=1.55,swing=0.02,ht=0.22)
    if i==6:
        return R(HANG,blade=20,sa=1.5,swing=-0.01,ht=0.3)
    if i==7:
        return R(HANG,swing=0.005,ht=0.27)
    return R(HANG)

# ═════════ 시간의 원 (14) : 두 손목이 줄에 끌려 십자로 벌어지고 머리가 뒤로 젖혀짐, 다리는 대롱대롱 ═════════
CASTP=dict(HANG,H2=(50.8,14.6),E2=(48.4,21.0),H1=(16.2,14.8),E1=(18.8,21.2),sa=-1.62,blade=14,arm_up=True,
           by=-3,knee=2.0,toe_f=0.95,toe_b=0.9,ht=-0.55,hdy=-0.4,hdx=-0.3,eye=4,visor=4,str_hi=1.0,
           halo_r=11.2,halo_b=2,fin_spread=0.85,thrust=2)
def cast(i):
    if i==0:
        return R(HANG,H2=(47.6,22.4),E2=(46.4,27.6),H1=(19.2,22.4),E1=(20.6,27.6),sa=1.95,by=-1,ht=0.42,str_hi=0.6,eye=3)
    if i==1:
        return R(CASTP,halo_r=10.4,halo_b=1)
    if i==2:
        return R(jit(CASTP,51,0.45),halo_r=10.8)
    if 3<=i<=8:
        k=i-3
        p=jit(CASTP,60+k,0.3)
        p['by']=-3+[0,-0.5,0,0.4,0,-0.4][k]
        p['ht']=-0.55+[0,-0.06,0.03,-0.04,0.05,0][k]
        p['halo']=0.25*k; p['halo_r']=11.4+0.4*(k%2); p['fins']=0.2*k; p['ph']=0.5*k
        p['eye']=4 if k%2 else 3
        ground=ring_fx(33,58,12+k%2,2.6,EN[3] if k%2 else CY[3],150,gap=0.25,seed=90+k)
        return R(p,afx=ground,fx=sparks(100+k,45,2,3,2,(WHITE,CY[4])))
    # 줄이 풀리며 팔이 떨어지고 흔들림
    seq=[dict(H2=(48.0,24.0),E2=(47.0,27.4),H1=(18.6,24.0),E1=(19.8,27.4),sa=1.6,blade=20,by=-1,ht=0.1,str_hi=0.2),
         dict(H2=(45.4,33.8),E2=(45.0,27.2),H1=(21.0,33.8),E1=(21.4,27.2),sa=1.5,by=0.6,ht=0.5,swing=0.04,knee=1.6),
         dict(H2=(44.0,33.4),H1=(22.2,33.4),sa=1.62,by=0.2,ht=0.2,swing=-0.03),
         dict(H2=(45.0,33.7),H1=(21.0,33.7),sa=1.47,ht=0.33,swing=0.015),
         dict()]
    return R(P_(HANG,**seq[i-9]))

# ═════════ 발판 붕괴: 들어 올림 (6) · 버팀 (4) · 내리꽂음 (10) ═════════
UPP=dict(HANG,by=-6,knee=1.0,toe_f=1.0,toe_b=0.95,E2=(46.4,20.6),H2=(44.2,13.2),sa=-1.95,blade=13,arm_up=True,
         H1=(20.8,22.0),E1=(21.6,26.6),ht=0.55,hdy=0.8,eye=4,visor=4,str_hi=0.9,fin_spread=0.9,thrust=3,shadow_w=-2)
def slam_up(i):
    if i==0:   # 머리를 떨구고 살짝 가라앉음 (예비 동작)
        return R(HANG,by=1.5,knee=2.2,ht=0.65,hdy=1.2,eye=3)
    if i==1:   # 줄이 확 끌어올림
        return R(UPP,by=-4,str_hi=1.0,fx=sparks(110,33,4,6,4,(WHITE,EN[5])))
    if i==2:
        return R(UPP,by=-7)
    if i==3:
        return R(UPP,by=-5.4)
    if i==4:
        return R(UPP,by=-6.3)
    return R(UPP,ht=0.75)

def slam_hold(i):
    p=jit(UPP,120+i,0.35)
    p['by']=-6+[0,-0.5,0,0.5][i]; p['swing']=[0.02,0,-0.02,0][i]
    p['ht']=0.75+[0,0.05,-0.04,0.03][i]
    p['toe_f']=1.0+0.1*math.sin(i*1.6); p['fins']=0.3*i
    p['eye']=4 if i%2 else 3
    return R(p,fx=sparks(124+i,36,2,4,2,(WHITE,EN[4])))

def slam_down(i):
    if i==0:   # 줄이 풀려 떨어짐: 팔다리는 위로 들림
        return R(UPP,by=-3,str=40,H2=(44.6,10.6),E2=(46.6,18.6),toe_f=0.2,toe_b=0.15,knee=-1,lk=(0,-2),rk=(0,-2),ht=0.35,
                 afx=[(x,y,EN[3],120) for x in (46,47) for y in range(12,26)])
    if i==1:
        sm=[(x,y,EN[3],140) for x in (46,47,48) for y in range(16,34)]
        return R(HANG,by=1,eye=4,visor=4,lean=0.12,sa=math.pi/2,blade=19,E2=(47.2,26),H2=(47.4,32.4),arm_up=False,
                 fin_spread=0.5,thrust=0,knee=0,boost=2,afx=sm,str=40,ht=0.2,toe_f=0.3)
    if i==2:   # 꽂힘
        fx=sparks(141,47,55,3,6,(WHITE,WHITE,EN[5]))
        crack=[]; rr=random.Random(5)
        for d in (-1,1):
            x,y=47,56
            for _ in range(9):
                x+=d*rr.choice((1,2)); y+=rr.choice((0,0,1,-1)); y=max(54,min(60,y))
                crack.append((x,y,EN[4],True))
        return R(HANG,by=2.5,eye=3,visor=3,lean=0.12,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),fin_spread=0.2,
                 thrust=0,knee=3,ht=0.75,hdy=1.4,str=40,fx=fx+crack,
                 afx=ring_fx(47,57,9,2.2,EN[4],220,seed=6)+ring_fx(47,57,6,1.6,WHITE,200,seed=7))
    if i==3:   # 줄 풀린 인형처럼 구겨짐
        return R(HANG,by=3.5,eye=3,lean=0.14,sa=math.pi/2,blade=20,E2=(47,27.6),H2=(47.2,34.4),thrust=0,knee=3.6,
                 ht=0.9,hdy=1.8,str=32,H1=(22.2,35.4),
                 afx=ring_fx(46,57,15,3.2,EN[3],150,gap=0.2,seed=8)+ring_fx(46,57,11,2.6,EN[2],110,gap=0.3,seed=9),
                 fx=sparks(151,47,55,6,3,(EN[4],CY[4])))
    if i==4:
        return R(HANG,by=3.6,eye=2,lean=0.14,sa=math.pi/2,blade=20,E2=(47,27.6),H2=(47.2,34.4),thrust=0,knee=3.6,
                 ht=0.95,hdy=1.8,str=32,H1=(22.2,35.4),afx=ring_fx(45,57,19,3.8,EN[2],70,gap=0.5,seed=10))
    if i==5:   # 줄이 다시 홱 당김: 머리부터 들림
        return R(HANG,by=1.2,eye=3,lean=0.06,sa=1.4,blade=20,E2=(46,26.8),H2=(46.6,32.4),thrust=1,knee=1.8,ht=0.0,hdy=0.4,str_hi=0.8)
    if i==6:
        return R(HANG,by=-1.0,eye=3,swing=-0.03,ht=0.42,knee=0.6,str_hi=0.4,H2=(45.8,32.6))
    if i==7:
        return R(HANG,by=0.6,swing=0.025,ht=0.2)
    if i==8:
        return R(HANG,by=-0.2,swing=-0.01,ht=0.32)
    return R(HANG)

# ═════════ 분노 (16): 벽을 부수기 전, 경련하듯 사방으로 꺾임 → 머리가 한 바퀴 돎 → 웅크려 힘을 모음 ═════════
def rage(i):
    hot=dict(str_hi=1.0,eye=5,visor=4,fin_spread=1.0,halo_b=2)
    if i==0:
        return R(HANG,ht=-1.1,lean=-0.3,H2=(40.2,26.4),E2=(47.2,23.0),sa=2.6,H1=(27.4,20.2),E1=(23.2,24.6),bx=-1,**hot)
    if i==1:
        return R(jit(P_(HANG,ht=-1.12,lean=-0.3,H2=(40.2,26.4),E2=(47.2,23.0),sa=2.6,H1=(27.4,20.2),E1=(23.2,24.6),**hot),201,0.7))
    if i==2:
        return R(HANG,ht=1.0,lean=0.3,H2=(50.6,15.8),E2=(47.8,22.2),sa=-1.2,blade=16,arm_up=True,H1=(19.2,34.6),E1=(20.4,28.0),bx=1,**hot)
    if i==3:
        return R(jit(P_(HANG,ht=1.05,lean=0.3,H2=(50.6,15.8),E2=(47.8,22.2),sa=-1.2,blade=16,arm_up=True,H1=(19.2,34.6),E1=(20.4,28.0),**hot),203,0.7))
    if i==4:   # 뒤로 활처럼 휨, 팔다리가 쫙 벌어짐
        return R(HANG,ht=-0.7,hdy=-0.6,lean=-0.35,by=-2,H2=(52.6,22.2),E2=(48.6,22.0),sa=0.2,blade=16,H1=(14.2,22.4),E1=(18.4,22.4),
                 rk=(2,0),ra=(3,-1),lk=(-2,0),la=(-3,-1),toe_f=0.9,toe_b=0.9,**hot)
    if i==5:
        return R(jit(P_(HANG,ht=-0.72,hdy=-0.6,lean=-0.35,by=-2,H2=(52.6,22.2),E2=(48.6,22.0),sa=0.2,blade=16,H1=(14.2,22.4),E1=(18.4,22.4),
                 rk=(2,0),ra=(3,-1),lk=(-2,0),la=(-3,-1),toe_f=0.9,toe_b=0.9,**hot),205,0.8),fx=sparks(206,33,21,6,6,(WHITE,EY[4])))
    if i==6:
        return R(HANG,ht=1.35,swing=0.09,lean=0.1,**hot)
    if i==7:
        return R(HANG,ht=-1.35,swing=-0.09,lean=-0.1,**hot)
    if i==8:   # 머리가 사람이 못 꺾는 각도로 이쪽저쪽 홱홱
        return R(HANG,ht=1.5,hdx=1.4,hdy=0.6,swing=0.05,lean=0.12,H2=(47.4,28.6),sa=1.0,**hot)
    if i==9:
        return R(HANG,ht=-1.5,hdx=-1.4,hdy=0.6,swing=-0.05,lean=-0.12,H2=(43.2,34.6),sa=1.9,**hot)
    if i==10:
        return R(jit(P_(HANG,ht=1.25,hdx=1.0,hdy=0.4,lean=0.2,swing=0.02,**hot),210,0.8))
    if i==11:  # 툭, 제자리 → 웅크림
        return R(HANG,ht=0.0,by=2,knee=3,lean=0.25,sa=0.6,blade=20,H2=(47.6,31.2),E2=(45.6,26.0),eye=4,visor=4,str_hi=0.8,fin_spread=0.6)
    if i==12:
        return R(HANG,ht=-0.05,by=2.5,knee=3.2,lean=0.3,sa=0.55,blade=21,H2=(47.8,31.4),E2=(45.6,26.2),eye=5,visor=4,str_hi=1.0,
                 boost=2,thrust=3,fin_spread=0.9,fx=sparks(212,33,40,8,6,(WHITE,EN[5],CY[4])))
    if i in (13,14):
        return R(jit(P_(HANG,ht=-0.05,by=2.5,knee=3.2,lean=0.32,sa=0.55,blade=21,H2=(47.8,31.4),E2=(45.6,26.2),eye=5,visor=4,str_hi=1.0,
                 boost=3,thrust=3,fin_spread=1.0),213+i,0.6),fx=sparks(215+i,33,40,9,5,(WHITE,EN[5],CY[4])))
    return R(HANG,ht=0.0,by=1.5,knee=2.6,lean=0.42,sa=0.4,blade=21,H2=(48.6,30.4),E2=(46,25.6),eye=5,visor=4,str_hi=1.0,
             boost=3,thrust=4,fin_spread=1.0)

# ═════════ 움찔 (6): 맞으면 머리가 뒤로 꺾이고 팔이 퍼덕임 ═════════
def flinch(i):
    seq=[dict(ht=-0.6,lean=-0.2,swing=-0.05,H2=(48.2,30.2),H1=(18.4,30.4),sa=1.1,eye=4,bx=-0.6),
         dict(ht=-0.72,lean=-0.22,swing=-0.06,H2=(48.6,29.6),H1=(18.0,30.0),sa=1.0,eye=4,bx=0.4),
         dict(ht=0.55,lean=0.06,swing=0.04,H2=(43.4,34.0),H1=(22.6,34.0),sa=1.8,eye=3),
         dict(ht=0.15,swing=-0.02,H2=(46.0,33.4),H1=(20.6,33.4),sa=1.4),
         dict(ht=0.34,swing=0.008),
         dict()]
    return R(P_(HANG,**seq[i]))

# ═════════ 줄이 풀려 축 늘어짐 (6) → 시공 왜곡 (7) / 숨음 (4) / 다시 끌려 올라옴 (4) ═════════
LIMP=dict(HANG,str=30,by=4.0,knee=3.0,ht=0.95,hdy=1.6,hdx=0.6,H2=(44.6,35.0),E2=(44.8,28.2),sa=1.62,H1=(21.4,35.0),E1=(21.6,28.2),
          toe_f=1.05,toe_b=1.0,lean=0.1,eye=2,visor=0,fin_spread=-0.3,fin_drop=1.5,thrust=0)
def limp(i):
    seq=[dict(by=1.2,knee=2.0,ht=0.7,hdy=1.0,str=45),
         dict(by=3.0,knee=2.8,ht=0.9),
         dict(by=4.2,swing=0.03),
         dict(by=4.0,swing=-0.02,ht=1.0),
         dict(by=2.4,ht=0.6,str=60,eye=3),   # 움찔 들렸다가
         dict()]
    return R(P_(LIMP,**seq[i]))

def warp(i):
    base=limp(5)
    if i<=3:
        g=glitch(base,[0.12,0.3,0.55,0.8][i],seed=200+i)
        if i==3: g.alpha_composite(rift_line(30,1.6,bright=0.8,seed=3))
        return g
    if i==4: return rift_line(34,3.2,seed=4)
    if i==5: return rift_line(16,2.2,seed=5)
    im=rift_line(5,1.2,eye=False,seed=6)
    for (x,y) in ((33,28),(33,40),(27,34),(39,34),(29,30),(37,38)): im.putpixel((x,y),WHITE+(220,))
    return im

def rise(i):
    seq=[P_(LIMP),
         P_(HANG,by=0.8,knee=1.6,ht=0.0,str_hi=0.9,eye=3,visor=3),
         P_(HANG,by=-1.4,ht=0.45,swing=0.03,str_hi=0.5),
         P_(HANG,by=0.3,ht=0.22,swing=-0.015)]
    return R(seq[i])

# ═════════ 쓰러짐 (26): 줄이 하나씩 끊어짐 → 매달린 곳이 없어 무너져 내림 → 구겨진 채 꿈틀 → 조각나 틈으로 ═════════
def tilt_image(im,deg,pivot=(33,58),dy=0):
    r=im.rotate(-deg,resample=Image.NEAREST,center=pivot,translate=(0,dy))
    return r

def die_frames():
    fr=[]
    fr.append(R(HANG,eye=5,visor=4,ht=-0.8,lean=-0.25,hdx=-1,swing=-0.05,fx=sparks(400,33,21,6,6,(WHITE,EY[4])),eyecrack=[(1,-1)]))
    fr.append(R(HANG,eye=4,visor=3,ht=-0.6,lean=-0.15,by=1,knee=1.6,swing=0.03,eyecrack=[(1,-1),(-1,1)]))
    # 머리 줄이 끊김
    fr.append(R(HANG,eye=4,visor=1,ht=1.1,hdy=2.0,by=1,knee=1.6,cut={'head':0.0},eyecrack=[(1,-1),(-1,1)]))
    fr.append(R(HANG,eye=3,visor=0,ht=1.28,hdy=2.4,by=1.2,knee=1.6,cut={'head':0.5},swing=0.02,eyecrack=[(1,-1),(-1,1),(2,0)]))
    # 앞 손목 줄
    cut={'head':None,'hand_f':0.0}
    fr.append(R(HANG,eye=3,visor=0,ht=1.3,hdy=2.4,by=1.4,knee=1.8,cut=cut,H2=(44.4,35.4),E2=(44.8,28.4),sa=1.62,blade=10,
                fx=sparks(404,50,40,4,4,(EN[4],WHITE)),eyecrack=[(1,-1),(-1,1),(2,0)]))
    cut={'head':None,'hand_f':0.6}
    fr.append(R(HANG,eye=3,visor=0,ht=1.3,hdy=2.4,by=1.6,knee=1.8,cut=cut,H2=(44.6,35.6),E2=(44.8,28.4),blade=0,
                fx=sparks(405,47,44,5,6,(EN[4],EN[3],WHITE)),eyecrack=[(1,-1),(-1,1),(2,0)],halo_b=0))
    # 뒤 손목 줄
    cut={'head':None,'hand_f':None,'hand_b':0.0}
    fr.append(R(HANG,eye=3,visor=0,ht=1.32,hdy=2.5,by=1.8,knee=2.0,cut=cut,H2=(44.6,35.6),E2=(44.8,28.4),blade=0,
                H1=(21.8,35.6),E1=(21.8,28.4),eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1)],halo_b=0))
    cut={'head':None,'hand_f':None,'hand_b':0.6}
    fr.append(R(HANG,eye=2,visor=0,ht=1.32,hdy=2.6,by=2.4,knee=2.4,cut=cut,H2=(44.6,36.0),E2=(44.8,28.8),blade=0,
                H1=(21.8,36.0),E1=(21.8,28.8),eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1)],halo_b=0,thrust=0,swing=-0.02))
    # 무릎 줄 둘이 끊기며 떨어짐
    cut={'head':None,'hand_f':None,'hand_b':None,'knee_f':0.0,'knee_b':0.0}
    fr.append(R(HANG,eye=2,visor=0,ht=1.35,hdy=2.6,by=3.6,knee=3.0,cut=cut,H2=(44.6,36.4),E2=(44.8,29.2),blade=0,
                H1=(21.8,36.4),E1=(21.8,29.2),eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1)],nohalo=True,thrust=0,fin_drop=2))
    allcut={'head':None,'hand_f':None,'hand_b':None,'knee_f':None,'knee_b':None}
    SL=dict(HANG,eye=2,visor=0,ht=1.4,hdy=3.0,by=6.0,knee=4.0,cut=allcut,H2=(45.0,39.0),E2=(45.0,31.6),blade=0,
            H1=(22.4,39.0),E1=(22.0,31.6),eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1)],nohalo=True,thrust=0,
            fin_drop=4,fin_spread=-0.6,toe_f=1.2,toe_b=1.1,lean=0.2,noshadow=False)
    # 떨어짐 → 앞으로 고꾸라짐
    fr.append(R(SL,by=5.0,fin_drop=3))
    k=R(SL)
    fr.append(tilt_image(k,14,dy=1))
    heap=tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=1),22,dy=2)
    fr.append(heap)
    # 구겨진 채 팔 하나가 꿈틀
    tw=tilt_image(R(SL,by=6.4,ht=1.3,fin_drop=6,eye=3,H2=(48.6,33.6),E2=(46.4,29.6)),22,dy=2)
    fr.append(tw)
    fr.append(tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=1),22,dy=2))
    heap2=tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=0,eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1),(1,1),(-1,-1),(2,1)]),22,dy=2)
    fr.append(heap2)
    # 조각나며 틈으로
    for j,p in enumerate((0.12,0.3,0.5,0.75)):
        s=shatter(heap2,p,seed=500+j,cx=33,cy=40)
        if j>=1: s=glitch(s,0.2*j,seed=520+j)
        s.alpha_composite(rift_line(8+j*8,1+j*0.7,cx=33,cy=44,eye=j<3,bright=0.6+0.1*j,seed=530+j))
        fr.append(s)
    fr.append(rift_line(40,3.6,cy=44,seed=540))
    fl=rift_line(44,5,cy=44,eye=False,bright=1,seed=541)
    for y in range(64):
        for x in range(64):
            c=fl.getpixel((x,y))
            if c[3]>0: fl.putpixel((x,y),WHITE+(c[3],))
    fr.append(fl)
    fr.append(rift_line(22,2.4,cy=44,eye=False,seed=542))
    fr.append(rift_line(10,1.4,cy=44,eye=False,seed=543))
    rr=random.Random(543)
    for n,(cnt,dmin,dmax,al) in enumerate(((26,4,14,220),(16,8,18,170),(9,10,24,120))):
        im=Image.new('RGBA',(64,64),(0,0,0,0))
        for _ in range(cnt):
            a=rr.random()*2*math.pi; d=dmin+rr.random()*(dmax-dmin)
            x=int(33+math.cos(a)*d); y=int(44+math.sin(a)*d*0.6-n*2)
            if 0<=x<64 and 0<=y<64: im.putpixel((x,y),rr.choice((WHITE,EN[4],EN[3],CY[4]))+(al,))
        fr.append(im)
    return fr

# ═════════ 묶음 ═════════
def seq(f,n): return [f(i) for i in range(n)]

def sections():
    S=[]
    S.append(('idle',seq(idle,24)))
    S.append(('dash',seq(dash,6)))
    S.append(('slash',[slash(i) for i in range(11)]))
    S.append(('slash_rec',seq(slash_recover,7)))
    S.append(('aim',seq(aim,8)))
    S.append(('aim_loop',seq(aim_loop,4)))
    S.append(('fire',seq(fire,9)))
    S.append(('cast',seq(cast,14)))
    S.append(('slam_up',seq(slam_up,6)))
    S.append(('slam_hold',seq(slam_hold,4)))
    S.append(('slam_down',seq(slam_down,10)))
    S.append(('rage',seq(rage,16)))
    S.append(('flinch',seq(flinch,6)))
    S.append(('limp',seq(limp,6)))
    S.append(('warp',seq(warp,7)))
    S.append(('hidden',seq(hidden_fr,4)))
    S.append(('rise',seq(rise,4)))
    S.append(('die',die_frames()))
    return S

def build():
    S=sections()
    frames=[]; index={}
    for name,fr in S:
        index[name]=(len(frames),len(fr))
        frames+=fr
    rows=(len(frames)+15)//16
    sheet(frames,W,H,16).save('yog_fragment2.png')
    with open('index.txt','w') as f:
        for k,(a,n) in index.items(): f.write(f'{k} {a} {n}\n')
    return frames,index

if __name__=='__main__':
    fr,idx=build()
    print(len(fr)); print(idx)
