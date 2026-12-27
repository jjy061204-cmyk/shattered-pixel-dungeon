# 요그제바 분체 · 3판 동작 (192x192 정밀 도트, 173프레임)
#  12-28: 칸(192) 밖으로 나가는 칼·날개도 그려 촘촘히 묶음 — python3 frames5.py [write] → sprites/yog_fragment.png + YogFrames.java
#  - 평소 동작은 자연스러운 기체 움직임: 떠서 천천히 오르내리며 날개가 숨 쉬듯 펼쳐졌다 접힘
#  - 목각인형 움직임(위에서 내려온 줄)은 등장(줄에 끌려 일어남)·몸부림(50%)·쓰러짐(줄이 끊어짐)에만
#  - 돌진은 1판 그대로
import knight5 as K
import eng
from knight5 import WHITE, EN, CY, EY, VM, AR, S, WS, HS
from PIL import Image
import math, random, os, sys
STR=95
SC=(41.5,21.5)

def arc_fx(cx,cy,r,a0,a1,th=2.0,core=WHITE,mid=EN[4],out=EN[2],alpha=200,steps=220):
    fx=[];afx=[];seen=set()
    for i in range(steps+1):
        t=i/steps; a=a0+(a1-a0)*t
        w=th*(0.25+0.75*t)*S
        km=int(w*2)+1
        for k in range(-km,km+1):
            rr=r*S+k*0.5
            if abs(k*0.5)>w: continue
            x=int(math.floor(cx*S+rr*math.cos(a)+0.5)); y=int(math.floor(cy*S+rr*math.sin(a)+0.5))
            if (x,y) in seen: continue
            seen.add((x,y))
            if abs(k*0.5)<w*0.3 and t>0.35: fx.append((x,y,core,True))
            elif t>0.2: fx.append((x,y,mid,True))
            else: afx.append((x,y,out,int(alpha*t*2)))
    return fx,afx

def speed_lines(seed,y0,y1,x1,n=9,length=(6,14),col=EN[3],alpha=150):
    rr=random.Random(seed); afx=[]
    for _ in range(n*2):
        y=rr.randint(y0*S,y1*S); L=rr.randint(length[0]*S,length[1]*S); xe=x1*S-rr.randint(0,6*S)
        cc=col if rr.random()<0.8 else CY[3]
        for x in range(xe-L,xe):
            a=int(alpha*(x-(xe-L))/L)
            afx.append((x,y,cc,max(30,a)))
    return afx

def ring_fx(cx,cy,rx,ry,col,alpha,gap=0.0,seed=0):
    rr=random.Random(seed); out=[]
    n=int(2*math.pi*max(rx,ry)*S*1.4)
    for k in range(n):
        a=k/n*2*math.pi
        if gap and rr.random()<gap: continue
        out.append((int(math.floor(cx*S+rx*S*math.cos(a)+0.5)),int(math.floor(cy*S+ry*S*math.sin(a)+0.5)),col,alpha))
    return out

def sparks(seed,cx,cy,r,n,cols=(WHITE,EN[4],CY[4])):
    rr=random.Random(seed); out=[]
    for _ in range(n):
        a=rr.random()*2*math.pi; d=rr.random()*r*S
        x=int(cx*S+math.cos(a)*d); y=int(cy*S+math.sin(a)*d); c=rr.choice(cols)
        out.append((x,y,c,True))
        if rr.random()<0.45:
            for (dx,dy) in ((1,0),(-1,0),(0,1),(0,-1)): out.append((x+dx,y+dy,EN[4] if c==WHITE else c,True))
    return out

def up(lst):
    """64 기준 효과 점 → 128 (2x2)"""
    out=[]
    for e in lst:
        x,y=e[0],e[1]
        for dy in range(S):
            for dx in range(S): out.append((x*S+dx,y*S+dy)+tuple(e[2:]))
    return out

def glitch(im,p,seed):
    rr=random.Random(seed); w,h=WS,HS
    out=eng.OImg()
    cy=34*S
    sq=max(0.02,1-p**1.4)
    rows={}; y=0
    while y<h:
        hgt=rr.randint(1,6); off=int(round((rr.random()-0.5)*2*(1+p*12)*S))*(1 if rr.random()<0.3+p*0.7 else 0)
        for k in range(hgt): rows[y+k]=off
        y+=hgt
    src_=im.load(); dst=out.load()
    for y in range(eng.OImg.Y0,eng.OImg.Y1):
        for x in range(eng.OImg.X0,eng.OImg.X1):
            c=src_[x,y]
            if c[3]==0: continue
            ny=int(round(cy+(y-cy)*sq)); nx=x+rows.get(y,0)
            if not (eng.OImg.X0<=nx<eng.OImg.X1 and eng.OImg.Y0<=ny<eng.OImg.Y1): continue
            if rr.random()<p*0.35: continue
            a=int(c[3]*(1-p*0.45)); cc=c[:3]
            if p>0.3 and rr.random()<p*0.5: cc=EN[rr.randint(2,5)]
            dst[nx,ny]=cc+(a,)
    if p>0:
        base=out.copy(); bl=base.load()
        d=(1+int(p*3))*S
        for y in range(eng.OImg.Y0,eng.OImg.Y1):
            for x in range(eng.OImg.X0,eng.OImg.X1):
                if bl[x,y][3]==0: continue
                for (dx,col) in ((-d,(255,60,90)),(d,CY[3])):
                    qx=x+dx
                    if eng.OImg.X0<=qx<eng.OImg.X1 and bl[qx,y][3]==0 and dst[qx,y][3]==0:
                        dst[qx,y]=col+(int(90+p*80),)
    return out

def rift_line(width,height,cx=33,cy=34,eye=True,bright=1.0,seed=0):
    im=eng.OImg(); px=im.load()
    rr=random.Random(seed)
    CX,CY_=cx*S,cy*S; hw=width/2*S
    for x in range(int(CX-hw),int(CX+hw)+1):
        t=max(0.0,1-abs(x-CX)/(hw+0.01))
        hh=max(0,height*S*t**0.7)
        for y in range(int(CY_-hh),int(CY_+hh)+1):
            d=abs(y-CY_)/(hh+0.5)
            c=WHITE if d<0.3 and t>0.5 else (EN[5] if d<0.5 else (EN[3] if d<0.8 else EN[1]))
            if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1: px[x,y]=c+(int(255*min(1,bright*(0.7+0.3*t))),)
    if eye and width>4:
        for dy in range(-2,3):
            for dx in range(-2,3):
                if dx*dx+dy*dy>5: continue
                c=EY[5] if dx*dx+dy*dy<=1 else (EY[4] if dx*dx+dy*dy<=2 else EY[3])
                px[CX+dx,CY_+dy]=c+(255,)
        px[CX,CY_-1]=(20,2,6,255); px[CX,CY_]=(20,2,6,255); px[CX,CY_+1]=(20,2,6,255)
    for _ in range(int(width/3*S)):
        x=int(CX+(rr.random()-0.5)*width*1.4*S); y=int(CY_+(rr.random()-0.5)*8*S)
        if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1 and px[x,y][3]==0: px[x,y]=rr.choice((EN[4],CY[4],WHITE))+(200,)
    return im

def hidden_fr(i):
    im=eng.OImg(); px=im.load()
    cx,cy=33*S,30*S
    open_=[2,3,3,2][i]*S
    for y in range(cy-9*S,cy+10*S):
        t=max(0.0,1-abs(y-cy)/(9.5*S))
        hw=max(0,round(open_*t**0.8))
        for x in range(cx-hw-2,cx+hw+3):
            d=abs(x-cx)/(hw+2.01)
            c=(EN[4] if d>0.8 else (EN[2] if d>0.62 else (EN[1] if d>0.4 else (30,8,52))))
            px[x,y]=c+(int(170+60*t),)
    if open_>=2*S:
        r=2 if open_>=3*S else 1
        for dy in range(-r-1,r+2):
            for dx in range(-r,r+1):
                if dx*dx/(r*r+0.3)+dy*dy/((r+1)**2+0.3)>1: continue
                c=(EY[4] if i%2 else EY[5]) if dx*dx+dy*dy<=1 else EY[3]
                px[cx+dx,cy+dy]=c+(255,)
        px[cx,cy-1]=(20,2,6,255); px[cx,cy]=(20,2,6,255)
    rr=random.Random(300+i)
    for _ in range(12):
        x=cx+rr.randint(-6*S,6*S); y=cy+rr.randint(-12*S,12*S)
        if px[x,y][3]==0: px[x,y]=rr.choice((EN[3],EN[4],CY[3]))+(160,)
    return im

def shatter(im,p,seed,cx=33,cy=30):
    rr=random.Random(seed); src_=im.load()
    chunks={}
    cs=4*S
    for y in range(eng.OImg.Y0,eng.OImg.Y1):
        for x in range(eng.OImg.X0,eng.OImg.X1):
            c=src_[x,y]
            if c[3]==0: continue
            chunks.setdefault((x//cs,y//cs),[]).append((x,y,c))
    out=eng.OImg(); dst=out.load()
    for (kx,ky),pts in chunks.items():
        r2=random.Random(seed*1000+kx*97+ky)
        dx=kx*cs+cs/2-cx*S; dy=ky*cs+cs/2-cy*S; d=math.hypot(dx,dy)+0.01
        sp=(4+r2.random()*10)*p*S
        ox=dx/d*sp+(r2.random()-0.5)*3*p*S; oy=dy/d*sp+(r2.random()-0.5)*3*p*S+p*p*10*S
        if r2.random()<p*0.7: continue
        for (x,y,c) in pts:
            nx,ny=int(round(x+ox)),int(round(y+oy))
            if eng.OImg.X0<=nx<eng.OImg.X1 and eng.OImg.Y0<=ny<eng.OImg.Y1:
                k=1-p*0.5
                dst[nx,ny]=(int(c[0]*k),int(c[1]*k),int(c[2]*k+p*30),int(c[3]*(1-p*0.4)))
    return out

def draw(p):
    return K.draw(p)

def M(**kw):
    d=dict(ph=0.0,eye=2,thrust=1,halo=0.0,fins=0.0,visor=2,str=0)
    d.update(kw)
    #효과 목록은 모두 정밀 좌표
    if 'fx' in d: d['fxh']=d.pop('fx')
    if 'afx' in d: d['afxh']=d.pop('afx')
    return d


def crackh(crack):
    """64 기준 균열 점 → 128 가는 균열 (이웃 점 잇기)"""
    out=[]
    for i in range(len(crack)-1):
        x0,y0=crack[i][0]*S,crack[i][1]*S; x1,y1=crack[i+1][0]*S,crack[i+1][1]*S
        if abs(x1-x0)>3*S: continue
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for k in range(n+1):
            t=k/max(1,n); out.append((int(x0+(x1-x0)*t),int(y0+(y1-y0)*t),EN[4],True))
    return out
# ── 매달린 기본 자세 ──
HANG=dict(by=0.0,knee=1.0,toe_f=0.55,toe_b=0.5,E2=(44.8,27.0),H2=(44.6,33.6),sa=1.52,blade=20,
          E1=(21.6,27.0),H1=(21.4,33.6),ht=0.28,hdy=0.5,hdx=0.3,lean=0.04,swing=0.0,eye=2,visor=1,
          fin_spread=-0.1)

def blendp(a,b,t):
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

# ═════════ 평소 자세 (기체) ═════════
BASE=dict(by=0.0,knee=0.5,toe_f=0.15,toe_b=0.1,E2=(45.4,26.4),H2=(46.8,32.0),sa=1.2,blade=22,
          E1=(21.4,26.6),H1=(22.6,32.2),ht=0.0,hdx=0.0,hdy=0.0,lean=0.0,swing=0.0,eye=2,visor=2,
          fin_spread=0.3,str=0)

def ease(t): return t*t*(3-2*t)

def idle(i):
    t=i/24.0; w=2*math.pi*t
    p=dict(BASE)
    p['by']=1.0*math.sin(w)
    p['fin_spread']=0.3+0.16*math.sin(w-0.6)
    p['H2']=(46.8,32.0+0.4*math.sin(w-0.7)); p['E2']=(45.4,26.4+0.25*math.sin(w-0.5))
    p['sa']=1.2+0.035*math.sin(w-0.9)
    p['H1']=(22.6,32.2+0.35*math.sin(w-0.6)); p['E1']=(21.4,26.6+0.2*math.sin(w-0.4))
    p['toe_f']=0.15+0.06*math.sin(w-1.0); p['toe_b']=0.1+0.06*math.sin(w-1.2)
    p['sway']=0.8*math.sin(w-1.1)
    p['ht']=0.03*math.sin(w-0.4)
    p['look']=1 if 8<=i<=12 else (-1 if 18<=i<=20 else 0)
    p['eye']=3 if i in (0,1,2,3,12,13) else 2
    p['fins']=t; p['halo']=t*0.25; p['ph']=t; p['orbit']=t
    p['thrust']=1+(i%2)
    return R(p)

# ═════════ 베기 (11 + 거둠 7) ═════════
WIND=dict(BASE,E2=(46.6,18.6),H2=(43.6,11.6),sa=-2.15,blade=13,arm_up=True,hdx=-1,lean=-0.18,by=-1,ht=-0.08,
          eye=4,visor=4,fin_spread=0.85,halo=0.08,sway=-1.4,boost=1,knee=0.0)
FOLLOW=dict(BASE,by=1,eye=3,lean=0.22,hdx=1,ht=0.12,sa=1.95,blade=19,knee=1.4,E2=(46.6,27.2),H2=(45.6,33.4),
            fin_spread=0.15,sway=1.6)
def slash(i):
    if i==0:
        return R(BASE,by=0.6,knee=1.2,sa=1.3,H2=(45.8,31.8),E2=(44.8,25.8),lean=-0.04,fin_spread=0.4,eye=3,look=1)
    if i==1:   # 살짝 가라앉으며 힘을 모음
        return R(BASE,by=1.2,knee=1.8,sa=1.45,H2=(45.2,31.4),E2=(44.6,25.6),lean=-0.08,fin_spread=0.5,eye=3,look=1,sway=-0.6)
    if i==2:   # 칼을 들어 올림
        return R(BASE,by=-0.2,E2=(46.8,21.6),H2=(45.8,16.2),sa=-1.62,blade=15,arm_up=True,lean=-0.12,hdx=-0.5,
                 fin_spread=0.65,eye=3,visor=3,knee=0.2,sway=-1.0)
    if i==3:
        return R(WIND)
    if i==4:   # 젖힌 채 버팀 (날개가 활짝)
        return R(WIND,by=-1.3,fin_spread=1.0,wing_glow=0.4,fx=sparks(24,37,2,2,3,(WHITE,EN[5])))
    if i==5:
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.85,-0.35,th=2.2)
        return R(BASE,by=0,eye=4,visor=4,lean=0.18,hdx=0.5,sa=-0.25,blade=13,E2=(47.6,20.2),H2=(51.6,19.6),
                 fin_spread=0.6,sway=1.2,boost=2,fx=fx,afx=afx,knee=0.3)
    if i==6:
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.2,1.0,th=2.4)
        fx2,afx2=arc_fx(SC[0],SC[1],17.5,-1.85,-1.2,th=1.2,core=EN[3],mid=EN[2])
        return R(BASE,by=1,eye=3,visor=3,lean=0.26,hdx=1,sa=1.15,blade=20,E2=(48.6,25.2),H2=(50.4,30.6),
                 fin_spread=0.4,sway=2.0,boost=1,knee=1,fx=fx,afx=afx+[(x,y,EN[2],110) for (x,y,c,g) in fx2]+afx2)
    if i==7:
        fx,afx=arc_fx(SC[0],SC[1],17.5,0.2,1.75,th=1.6,core=EN[5],mid=EN[3])
        return R(FOLLOW,fx=fx+sparks(55,52,44,4,4),afx=afx)
    if i==8:
        return R(FOLLOW,by=1.2,fin_spread=0.05,fx=sparks(66,48,48,5,3,(EN[4],CY[3])))
    if i==9:
        return R(FOLLOW,by=1.0,fin_spread=0.1)
    return R(FOLLOW,by=0.9,fin_spread=0.15)

def slash_recover(i):
    t=ease((i+1)/7.0)
    p=blendp(FOLLOW,BASE,t)
    p['by']=FOLLOW['by']*(1-t)+0.4*math.sin(t*math.pi)
    p['orbit']=i/7.0; p['fins']=i/7.0
    return R(p)

# ═════════ 시공 화살 조준 (8 + 유지 4) ═════════
AIMP=dict(BASE,E2=(47.4,21.4),H2=(52.6,21.6),blade=0,charge=1,ht=-0.12,hdx=-0.2,lean=-0.06,eye=3,visor=3,
          fin_spread=0.6,toe_f=0.2,toe_b=0.15)
def aim(i):
    t=ease(min(1.0,(i+1)/7.0))
    p=blendp(BASE,AIMP,t)
    p['blade']=max(0,int(22*(1-t*1.25)))
    p['sa']=1.2*(1-t)+0.0*t
    p['charge']=1 if t>0.85 else 0
    p['look']=1
    p['orbit']=i/8.0; p['fins']=i/8.0
    if i in (3,4): p['fx']=sparks(33+i,49+i,28-i,3,3,(EN[4],WHITE))
    if i==7: p['H2']=(52.8,21.4)
    return R(p)

def aim_loop(i):
    p=dict(AIMP)
    p['charge']=2+(i%2); p['eye']=4 if i%2==0 else 3; p['visor']=4 if i%2==0 else 3
    p['by']=0.3*math.sin(i*math.pi/2); p['bx']=[0,0.2,0,-0.2][i]
    p['fins']=0.1*i; p['halo']=0.03*i; p['thrust']=2; p['ph']=0.5*i; p['orbit']=0.1*i
    p['wing_glow']=0.3+0.2*(i%2)
    k=i%2
    p['afx']=ring_fx(55,21.6,6.5-k*1.5,5.5-k*1.2,EN[3],120,gap=0.45,seed=7+i)
    return R(p)

# ═════════ 발사 (9) ═════════
def fire(i):
    if i==0:
        fl=[]
        for a in range(0,360,45):
            r=math.radians(a)
            for d in range(2,6 if a%90==0 else 4):
                fl.append((int(56+math.cos(r)*d+0.5),int(21.6+math.sin(r)*d+0.5),WHITE if d<3 else EN[4],True))
        for x in range(57,64): fl.append((x,22,WHITE,True)); fl.append((x,21,EN[5],True))
        return R(AIMP,eye=5,visor=4,E2=(46.8,21.6),H2=(51.8,21.8),lean=-0.16,hdx=-0.6,charge=3,fin_spread=0.9,
                 fx=up(fl),boost=1,wing_glow=0.8)
    if i==1:   # 반동: 몸이 뒤로 밀리고 날개가 확 펼쳐짐
        sm=ring_fx(56,22,3.5,3.0,EN[2],150,gap=0.3,seed=3)+ring_fx(56,22,5.5,4.5,EN[1],90,gap=0.5,seed=4)
        return R(AIMP,eye=4,E2=(46,22.2),H2=(50.0,23.0),lean=-0.22,bx=-0.8,by=-0.4,hdx=-0.8,charge=1,
                 fin_spread=1.0,afx=sm,boost=2)
    seq=[0.18,0.36,0.55,0.72,0.86,0.95,1.0]
    t=ease(seq[i-2])
    start=dict(AIMP,E2=(46.2,22.6),H2=(50.2,23.6),lean=-0.16,bx=-0.5,fin_spread=0.8,charge=0)
    p=blendp(start,BASE,t)
    p['blade']=int(22*t)
    p['sa']=1.2
    if i==3: p['fx']=sparks(81,49,34,3,3,(EN[4],WHITE))
    p['orbit']=i/9.0
    return R(p)

# ═════════ 시간의 원 (14) ═════════
CASTP=dict(BASE,E2=(46.2,20.8),H2=(44.8,13.6),sa=-1.62,blade=16,arm_up=True,by=-2,eye=4,visor=4,
           halo_r=10.6,halo_b=2,fin_spread=1.25,thrust=2,wing_glow=0.5,ht=-0.06,
           E1=(20.6,24.6),H1=(19.8,29.8))
def cast(i):
    if i<3:
        t=ease((i+1)/3.0)
        p=blendp(BASE,CASTP,t)
        p['blade']=int(22+(16-22)*t)
        if i<2: p['arm_up']=t>0.5
        p['halo_r']=8.4+(10.6-8.4)*t
        return R(p)
    if i<=9:
        k=i-3
        p=dict(CASTP)
        p['by']=-2+0.4*math.sin(k*math.pi/3)
        p['halo']=0.25*k; p['halo_r']=10.8+0.4*(k%2); p['fins']=0.2*k; p['ph']=0.5*k; p['orbit']=0.15*k
        p['eye']=4 if k%2 else 3
        p['wing_glow']=0.5+0.3*(k%2)
        ground=ring_fx(33,58,12+k%2,2.6,EN[3] if k%2 else CY[3],150,gap=0.25,seed=90+k)
        return R(p,afx=ground,fx=sparks(100+k,45,2,3,2,(WHITE,CY[4])))
    t=ease((i-9)/4.0)
    p=blendp(CASTP,BASE,t)
    p['arm_up']=t<0.5
    p['blade']=int(16+6*t)
    p['halo_r']=10.6+(8.4-10.6)*t
    return R(p)

# ═════════ 솟구침 (6) · 버팀 (4) · 내리꽂음 (10) ═════════
UPP=dict(BASE,by=-6,knee=0.6,toe_f=0.6,toe_b=0.55,E2=(46.4,20.6),H2=(44.2,13.2),sa=-1.95,blade=14,arm_up=True,
         ht=-0.05,eye=4,visor=4,fin_spread=1.2,thrust=3,boost=2,shadow_w=-2,wing_glow=0.4)
def slam_up(i):
    if i==0:   # 웅크림
        return R(BASE,by=1.6,knee=2.0,lean=0.06,eye=3,fin_spread=0.1,sway=-0.8)
    if i==1:
        return R(BASE,by=2.0,knee=2.4,lean=0.08,eye=4,fin_spread=-0.1,boost=1,sway=-1.0)
    seq=[0.35,0.7,0.92,1.0]
    t=ease(seq[i-2])
    p=blendp(dict(BASE,by=2.0,knee=2.4),UPP,t)
    p['arm_up']=t>0.4
    if i==2: p['afx']=speed_lines(110,30,56,40,n=5,length=(4,9),col=EN[3])
    if i==5: p['by']=-6.4
    return R(p)

def slam_hold(i):
    p=dict(UPP)
    p['by']=-6+[0,-0.4,0,0.4][i]
    p['fin_spread']=1.2+[0,0.15,0,-0.1][i]; p['fins']=0.25*i; p['orbit']=0.2*i
    p['eye']=4 if i%2 else 3
    return R(p,fx=sparks(124+i,36,2,4,2,(WHITE,EN[4])))

def slam_down(i):
    if i==0:   # 내리꽂으며 떨어짐: 날개를 접음
        sm=[(x,y,EN[3],130) for x in range(46*S//1-2,46*S//1+3) for y in range(14*S,30*S)]
        return R(BASE,by=-2,eye=4,visor=4,lean=0.1,sa=math.pi/2,blade=18,E2=(47.2,24.6),H2=(47.4,30.4),
                 fin_spread=-0.3,thrust=0,boost=3,knee=0,afx=sm)
    if i==1:
        sm=[(x,y,EN[3] if x!=47*S else EN[4],140) for x in range(46*S-3,46*S+4) for y in range(16*S,34*S)]
        return R(BASE,by=1,eye=4,visor=4,lean=0.12,sa=math.pi/2,blade=19,E2=(47.2,26),H2=(47.4,32.4),
                 fin_spread=-0.4,thrust=0,boost=2,knee=0.5,afx=sm)
    if i==2:
        fx=sparks(141,47,55,3,6,(WHITE,WHITE,EN[5]))
        crack=[]; rr=random.Random(5)
        for d in (-1,1):
            x,y=47,56
            for _ in range(9):
                x+=d*rr.choice((1,2)); y+=rr.choice((0,0,1,-1)); y=max(54,min(60,y))
                crack.append((x,y,EN[4],True))
        return R(BASE,by=2.4,eye=3,visor=3,lean=0.1,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),fin_spread=0.9,
                 thrust=0,knee=2.6,wing_glow=0.6,fx=fx+crackh(crack),
                 afx=ring_fx(47,57,9,2.2,EN[4],220,seed=6)+ring_fx(47,57,6,1.6,WHITE,200,seed=7))
    if i==3:
        return R(BASE,by=2.6,eye=3,lean=0.08,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),thrust=0,knee=2.8,fin_spread=1.0,
                 afx=ring_fx(46,57,15,3.2,EN[3],150,gap=0.2,seed=8)+ring_fx(46,57,11,2.6,EN[2],110,gap=0.3,seed=9),
                 fx=sparks(151,47,55,6,3,(EN[4],CY[4])))
    if i==4:
        return R(BASE,by=2.5,eye=2,lean=0.07,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),thrust=0,knee=2.7,fin_spread=0.8,
                 afx=ring_fx(45,57,19,3.8,EN[2],70,gap=0.5,seed=10))
    seq=[0.25,0.5,0.72,0.9,1.0]
    t=ease(seq[i-5])
    start=dict(BASE,by=2.4,lean=0.06,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),knee=2.6,fin_spread=0.7,thrust=0)
    p=blendp(start,BASE,t)
    p['thrust']=1 if t>0.3 else 0
    return R(p)

# ═════════ 움찔 (6) ═════════
def flinch(i):
    seq=[dict(lean=-0.16,by=-0.6,bx=-0.6,ht=-0.18,fin_spread=0.75,H2=(47.6,31.0),H1=(21.6,31.6),eye=4,wing_glow=0.5),
         dict(lean=-0.12,by=-0.4,bx=-0.4,ht=-0.12,fin_spread=0.6,H2=(47.4,31.4),eye=3,wing_glow=0.3),
         dict(lean=-0.05,by=-0.1,bx=-0.1,ht=-0.04,fin_spread=0.45),
         dict(lean=0.02,by=0.2,fin_spread=0.32),
         dict(lean=0.005,by=0.1,fin_spread=0.3),
         dict()]
    return R(P_(BASE,**seq[i]))

# ═════════ 몸이 허공 조각으로 풀림 (6) → 시공 왜곡 (7) / 숨음 (4) / 줄에 끌려 일어남 (5, 등장) ═════════
SLUMP=dict(BASE,by=3.0,knee=2.6,ht=0.55,hdy=1.2,H2=(45.0,34.0),E2=(45.0,27.6),sa=1.55,H1=(21.8,34.2),E1=(21.6,27.8),
           toe_f=0.8,toe_b=0.75,lean=0.08,eye=1,visor=0,fin_spread=-0.4,fin_drop=1.2,thrust=0)
def dissolve(i):
    t=(i+1)/6.0
    p=blendp(BASE,SLUMP,ease(min(1.0,t*1.6)))
    p['voidmul']=[1.6,3,5,7.5,10,13][i]
    p['wing_a']=1.0-0.12*i
    p['orbit']=0.12*i
    if i>=3: p['blade']=max(0,int(20-(i-2)*7))
    return R(p,fx=sparks(160+i,33,30,10+i*2,4+i*2,(EN[4],CY[4],WHITE)))

def rise(i):
    seq=[P_(SLUMP,str=40,voidmul=1.4),
         P_(SLUMP,by=2.0,str=95,str_hi=1.0,ht=0.2,voidmul=1.1),
         P_(BASE,by=-1.4,ht=-0.1,str=80,str_hi=0.6,fin_spread=0.7,wing_glow=0.5,eye=4,visor=4),
         P_(BASE,by=0.4,ht=0.04,str=45,fin_spread=0.45,eye=3,visor=3),
         P_(BASE,by=0.1,str=15,fin_spread=0.32)]
    return R(seq[i])


def dash(i):
    S=dict(str=0,orbit=i/6.0)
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

def rage(i):
    hot=dict(str_hi=1.0,wing_glow=0.6,eye=5,visor=4,fin_spread=1.0,halo_b=2)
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

def warp(i):
    base=dissolve(5)
    if i<=3:
        g=glitch(base,[0.12,0.3,0.55,0.8][i],seed=200+i)
        if i==3: g.alpha_composite(rift_line(30,1.6,bright=0.8,seed=3))
        return g
    if i==4: return rift_line(34,3.2,seed=4)
    if i==5: return rift_line(16,2.2,seed=5)
    im=rift_line(5,1.2,eye=False,seed=6)
    for (x,y) in ((33,28),(33,40),(27,34),(39,34),(29,30),(37,38)): im.putpixel((x*S,y*S),WHITE+(220,)); im.putpixel((x*S+1,y*S),EN[4]+(180,))
    return im

def tilt_image(im,deg,pivot=(33,58),dy=0,dx=-3):
    return eng.OImg(im.im.rotate(-deg,resample=Image.NEAREST,center=(pivot[0]*S-eng.OImg.X0,pivot[1]*S-eng.OImg.Y0),translate=(dx*S,dy*S)))

def die_frames():
    fr=[]
    #맞는 순간 감춰져 있던 줄이 드러남
    fr.append(R(HANG,eye=5,visor=4,ht=-0.8,lean=-0.25,hdx=-1,swing=-0.05,str=130,str_hi=1.0,wing_glow=0.8,fx=sparks(400,33,21,6,6,(WHITE,EY[4])),eyecrack=[(1,-1)]))
    fr.append(R(HANG,eye=4,visor=3,ht=-0.6,lean=-0.15,by=1,knee=1.6,swing=0.03,str=115,str_hi=0.6,eyecrack=[(1,-1),(-1,1)]))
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
    SL=dict(HANG,eye=2,visor=0,ht=1.4,hdy=3.0,by=6.0,knee=4.0,cut=allcut,wing_a=0.35,H2=(45.0,39.0),E2=(45.0,31.6),blade=0,
            H1=(22.4,39.0),E1=(22.0,31.6),eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1)],nohalo=True,thrust=0,
            fin_drop=4,fin_spread=-0.6,toe_f=1.2,toe_b=1.1,lean=0.2,noshadow=False)
    # 떨어짐 → 앞으로 고꾸라짐
    fr.append(R(SL,by=5.0,fin_drop=3))
    k=R(SL)
    fr.append(tilt_image(k,11,dy=1,dx=-2))
    heap=tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=1),17,dy=2)
    fr.append(heap)
    # 구겨진 채 팔 하나가 꿈틀
    tw=tilt_image(R(SL,by=6.4,ht=1.3,fin_drop=6,eye=3,H2=(48.6,33.6),E2=(46.4,29.6)),17,dy=2)
    fr.append(tw)
    fr.append(tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=1),17,dy=2))
    heap2=tilt_image(R(SL,by=6.4,ht=1.5,fin_drop=6,eye=0,eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1),(1,1),(-1,-1),(2,1)]),17,dy=2)
    fr.append(heap2)
    # 조각나며 틈으로
    for j,p in enumerate((0.12,0.3,0.5,0.75)):
        s=shatter(heap2,p,seed=500+j,cx=33,cy=40)
        if j>=1: s=glitch(s,0.2*j,seed=520+j)
        s.alpha_composite(rift_line(8+j*8,1+j*0.7,cx=33,cy=44,eye=j<3,bright=0.6+0.1*j,seed=530+j))
        fr.append(s)
    fr.append(rift_line(40,3.6,cy=44,seed=540))
    fl=rift_line(44,5,cy=44,eye=False,bright=1,seed=541)
    fp_=fl.load()
    for y in range(eng.OImg.Y0,eng.OImg.Y1):
        for x in range(eng.OImg.X0,eng.OImg.X1):
            c=fp_[x,y]
            if c[3]>0: fp_[x,y]=WHITE+(c[3],)
    fr.append(fl)
    fr.append(rift_line(22,2.4,cy=44,eye=False,seed=542))
    fr.append(rift_line(10,1.4,cy=44,eye=False,seed=543))
    rr=random.Random(543)
    for n,(cnt,dmin,dmax,al) in enumerate(((26,4,14,220),(16,8,18,170),(9,10,24,120))):
        im=eng.OImg()
        for _ in range(cnt*2):
            a=rr.random()*2*math.pi; d=(dmin+rr.random()*(dmax-dmin))*S
            x=int(33*S+math.cos(a)*d); y=int(44*S+math.sin(a)*d*0.6-n*2*S)
            c=rr.choice((WHITE,EN[4],EN[3],CY[4]))
            if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1: im.putpixel((x,y),c+(al,))
            if rr.random()<0.3 and eng.OImg.X0<=x+1<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1: im.putpixel((x+1,y),EN[3]+(al//2,))
        fr.append(im)
    return fr

# ═════════ 묶음 ═════════

def seq(f,n): return [f(i) for i in range(n)]

def sections():
    S_=[]
    S_.append(('idle',seq(idle,24)))
    S_.append(('dash',seq(dash,6)))
    S_.append(('slash',seq(slash,11)))
    S_.append(('slash_rec',seq(slash_recover,7)))
    S_.append(('aim',seq(aim,8)))
    S_.append(('aim_loop',seq(aim_loop,4)))
    S_.append(('fire',seq(fire,9)))
    S_.append(('cast',seq(cast,14)))
    S_.append(('slam_up',seq(slam_up,6)))
    S_.append(('slam_hold',seq(slam_hold,4)))
    S_.append(('slam_down',seq(slam_down,10)))
    S_.append(('rage',seq(rage,16)))
    S_.append(('flinch',seq(flinch,6)))
    S_.append(('dissolve',seq(dissolve,6)))
    S_.append(('warp',seq(warp,7)))
    S_.append(('hidden',seq(hidden_fr,4)))
    S_.append(('rise',seq(rise,5)))
    S_.append(('die',die_frames()))
    return S_

ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','core','src','main')
def pack(frames,W_=2048):
    """장마다 빈 둘레를 잘라 촘촘히 채움 → (한 장 그림, [(x,y,w,h,ox,oy)]) — ox·oy는 192칸 안에서의 자리(칸 밖이면 음수)"""
    cut=[]
    for i,o in enumerate(frames):
        b=o.im.getbbox() or (0,0,1,1); cut.append((i,o.im.crop(b),b[0]+eng.OImg.X0,b[1]+eng.OImg.Y0))
    pos={}; x=y=row=0
    for i,im,ox,oy in sorted(cut,key=lambda q:-q[1].height):
        if x+im.width>W_: x=0; y+=row+1; row=0
        pos[i]=(x,y); x+=im.width+1; row=max(row,im.height)
    out=Image.new('RGBA',(W_,y+row),(0,0,0,0)); T=[]
    for i,im,ox,oy in cut: out.paste(im,pos[i]); T.append(pos[i]+im.size+(ox,oy))
    return out,T
JAVA='''/*
 * Mirror Pixel Dungeon: 요그제바 분체(큰 기사) 그림 173장의 자리
 *  tools/art-src/fragment/frames5.py write 가 만드는 파일 - 직접 고치지 말 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

//장마다 { 그림 속 x, y, 너비, 높이, 192칸 안에서의 x, y }. 높이 든 칼·날개 끝은 칸 밖(음수)까지 나감
class YogFrames {
	static final short[][] F = {
%s
	};
}
'''
def build(write=False):
    frames=[]; index={}
    for name,fr in sections():
        index[name]=(len(frames),len(fr)); frames+=fr
    im,T=pack(frames)
    if write:
        im.save(os.path.join(ROOT,'assets','sprites','yog_fragment.png'))
        open(os.path.join(ROOT,'java','com','shatteredpixel','shatteredpixeldungeon','sprites','YogFrames.java'),'w',encoding='utf8').write(JAVA%'\n'.join('\t\t{ '+', '.join(map(str,t))+' },' for t in T))
    return frames,index,im,T

if __name__=='__main__':
    if len(sys.argv)>2:
        fn=globals()[sys.argv[1]]; im=fn(int(sys.argv[2])); K.preview(im.im,3,(36,30,48,255)).save('one.png')
    else:
        fr,idx,im,T=build('write' in sys.argv); print(len(fr),im.size); print(idx)
        m=[min(t[4] for t in T),min(t[5] for t in T),max(t[4]+t[2] for t in T),max(t[5]+t[3] for t in T)]; print('자리 범위',m,'도화지',eng.OImg.X0,eng.OImg.Y0,eng.OImg.X1,eng.OImg.Y1)
