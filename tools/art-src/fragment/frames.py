# 요그제바 분체 기사: 동작 프레임 전체 (69프레임, 64x64)
from knight2 import *
from PIL import Image
import math, random

def M(**kw):
    d=dict(ph=0.0,eye=2,thrust=1,halo=0.0,fins=0.0,visor=2)
    d.update(kw); return d

# ---------- 효과 도우미 ----------
def arc_fx(cx,cy,r,a0,a1,th=2.0,core=WHITE,mid=EN[4],out=EN[2],alpha=200,steps=90):
    """휘두른 칼끝이 그린 초승달 잔상. 앞쪽(a1)이 가장 밝고 두꺼움"""
    fx=[];afx=[]
    seen=set()
    for i in range(steps+1):
        t=i/steps; a=a0+(a1-a0)*t
        w=th*(0.25+0.75*t)
        for k in range(-3,4):
            rr=r+k*0.5
            if abs(k*0.5)>w: continue
            x=int(math.floor(cx+rr*math.cos(a)+0.5)); y=int(math.floor(cy+rr*math.sin(a)+0.5))
            if (x,y) in seen: continue
            seen.add((x,y))
            if abs(k*0.5)<w*0.35 and t>0.35: fx.append((x,y,core,True))
            elif t>0.2: fx.append((x,y,mid,True))
            else: afx.append((x,y,out,int(alpha*t*2)))
    return fx,afx

def speed_lines(seed,y0,y1,x1,n=9,length=(6,14),col=EN[3],alpha=150):
    rr=random.Random(seed); afx=[]
    for _ in range(n):
        y=rr.randint(y0,y1); L=rr.randint(*length); xe=x1-rr.randint(0,6)
        for x in range(xe-L,xe):
            a=int(alpha*(x-(xe-L))/L)
            afx.append((x,y,col if rr.random()<0.8 else CY[3],max(30,a)))
    return afx

def ring_fx(cx,cy,rx,ry,col,alpha,gap=0.0,seed=0):
    rr=random.Random(seed); out=[]
    for k in range(int(2*math.pi*max(rx,ry)*1.4)):
        a=k/(2*math.pi*max(rx,ry)*1.4)*2*math.pi
        if gap and rr.random()<gap: continue
        out.append((int(math.floor(cx+rx*math.cos(a)+0.5)),int(math.floor(cy+ry*math.sin(a)+0.5)),col,alpha))
    return out

def sparks(seed,cx,cy,r,n,cols=(WHITE,EN[4],CY[4])):
    rr=random.Random(seed); out=[]
    for _ in range(n):
        a=rr.random()*2*math.pi; d=rr.random()*r
        out.append((int(cx+math.cos(a)*d),int(cy+math.sin(a)*d),rr.choice(cols),True))
    return out

# ---------- 대기 (8) ----------
def idle(i):
    t=i/8
    by=round(math.sin(t*2*math.pi)*1.2)
    return draw(M(by=by,ph=t,fins=t,halo=t*0.25,eye=3 if i in (0,1,4,5) else 2,
                  thrust=1+(i%2),sway=math.sin(t*2*math.pi)*0.8,look=0 if i<6 else 1,
                  hdy=1 if by>0 and i%4==2 else 0,
                  sa=1.08+math.sin(t*2*math.pi)*0.04,
                  H2=(46.4,32.4+math.sin(t*2*math.pi)*0.4)))

# ---------- 돌진 (6): 웅크림 → 앞으로 기울며 분사 → 잔상 → 급제동 ----------
def dash(i):
    if i==0:
        return draw(M(by=1,knee=1,lean=-0.06,thrust=0,fin_spread=0.25,eye=3,hdy=1,sa=1.4,
                      H2=(45.6,31.6),E2=(44.4,25.6),sway=-0.6))
    if i==1:
        return draw(M(by=-1,lean=0.38,thrust=3,boost=2,fin_spread=0.7,eye=3,visor=3,blade_back=True,sa=2.55,blade=20,
                      H2=(44.6,31),E2=(45.6,25),sway=-1.6,rk=(-1,1),ra=(-2,1),lk=(-1,1),la=(-2,1),
                      afx=speed_lines(11,14,50,18,n=6,length=(4,9))))
    if i in (2,3):
        return draw(M(by=-1 if i==2 else 0,lean=0.58,thrust=3,boost=3,fin_spread=1.0,fins=0.25*i,eye=4,visor=4,
                      blade_back=True,sa=2.7,blade=20,H2=(44,31),E2=(45.2,25),sway=-2.2,
                      rk=(-2,1),ra=(-3,1),lk=(-2,1),la=(-3,1),halo=0.1*i,
                      afx=speed_lines(20+i,8,54,22,n=14,length=(6,16))))
    if i==4:
        return draw(M(by=0,lean=-0.28,thrust=4,boost=0,fin_spread=0.45,eye=3,visor=3,sa=0.7,blade=21,
                      H2=(47.4,31),E2=(45.8,25.2),sway=1.8,rk=(1,0),ra=(2,0),
                      fx=sparks(31,40,58,4,6,(WHITE,CY[4],EN[4])),
                      afx=speed_lines(41,20,48,18,n=5,length=(3,7),alpha=90)))
    return draw(M(by=1,lean=-0.08,thrust=2,fin_spread=0.15,eye=3,sa=0.95,sway=0.8,knee=1,
                  fx=sparks(52,38,59,3,2,(CY[4],EN[3]))))

# ---------- 칼 베기 (9): 준비 → 크게 젖힘 → 초승달 베기 → 끝까지 휘두름 → 거둠 ----------
SC=(41.5,21.5)
def slash(i):
    if i==0:
        return draw(M(by=1,knee=1,eye=3,sa=1.3,H2=(45.8,31.8),E2=(44.8,25.8),lean=-0.04,fin_spread=0.15))
    if i==1:
        return draw(M(by=0,eye=3,visor=3,lean=-0.1,hdx=-0.5,arm_up=True,sa=-1.6,blade=13,
                      E2=(47.2,22),H2=(46.4,15),fin_spread=0.4,halo=0.05,sway=-0.8,knee=-1))
    if i==2:
        return draw(M(by=-1,eye=4,visor=4,lean=-0.18,hdx=-1,arm_up=True,sa=-2.15,blade=13,
                      E2=(46.6,18.6),H2=(43.6,11.6),fin_spread=0.6,halo=0.08,sway=-1.4,boost=1,knee=-1,
                      fx=sparks(23,37,2,2,2,(WHITE,EN[5]))))
    if i==3:
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.85,-0.35,th=2.2)
        return draw(M(by=0,eye=4,visor=4,lean=0.18,hdx=0.5,sa=-0.25,blade=13,
                      E2=(47.6,20.2),H2=(51.6,19.6),fin_spread=0.5,sway=1.2,boost=2,fx=fx,afx=afx))
    if i==4:
        fx,afx=arc_fx(SC[0],SC[1],17.5,-1.2,1.0,th=2.4)
        fx2,afx2=arc_fx(SC[0],SC[1],17.5,-1.85,-1.2,th=1.2,core=EN[3],mid=EN[2])
        return draw(M(by=1,eye=3,visor=3,lean=0.26,hdx=1,sa=1.15,blade=20,
                      E2=(48.6,25.2),H2=(50.4,30.6),fin_spread=0.35,sway=2.0,boost=1,knee=1,
                      fx=fx,afx=afx+[(x,y,EN[2],110) for (x,y,c,g) in fx2]+afx2))
    if i==5:
        fx,afx=arc_fx(SC[0],SC[1],17.5,0.2,1.75,th=1.6,core=EN[5],mid=EN[3])
        return draw(M(by=1,eye=3,lean=0.22,hdx=1,sa=1.95,blade=19,knee=1,
                      E2=(46.6,27.2),H2=(45.6,33.4),fin_spread=0.2,sway=1.6,
                      fx=fx+sparks(55,52,44,4,4),afx=afx))
    if i==6:
        return draw(M(by=1,eye=3,lean=0.16,hdx=0.5,sa=1.95,blade=19,knee=1,
                      E2=(46.6,27.2),H2=(45.6,33.4),sway=1.0,fx=sparks(66,48,48,5,3,(EN[4],CY[3]))))
    if i==7:
        return draw(M(by=0,eye=2,lean=0.06,sa=1.5,blade=20,E2=(45.8,26.6),H2=(46,32.8),sway=0.4))
    return draw(M(by=0,eye=2,sa=1.15,E2=(45.2,26.2),H2=(46.4,32.4)))

# ---------- 시공 화살 조준 (4): 칼을 거두고 주먹 포구를 앞으로 ----------
def aim(i):
    if i==0:
        return draw(M(eye=3,visor=3,sa=0.1,blade=9,E2=(46.6,23.4),H2=(50.6,25.0),lean=-0.04,fin_spread=0.2))
    if i==1:
        return draw(M(eye=3,visor=3,sa=0.0,blade=0,E2=(47.4,21.4),H2=(52.6,21.6),lean=-0.06,charge=1,fin_spread=0.3))
    k=i-2
    return draw(M(eye=4 if k==0 else 3,visor=4 if k==0 else 3,blade=0,E2=(47.4,21.4),H2=(52.6,21.6),lean=-0.06,
                  charge=2+k,fin_spread=0.35+0.05*k,fins=0.15*k,halo=0.03*k,by=k-1 if False else 0,
                  thrust=2,ph=0.5*k,
                  afx=[(x,y,c,a) for (x,y,c,a) in ring_fx(55,21.6,6.5-k*1.5,5.5-k*1.2,EN[3],120,gap=0.45,seed=7+k)]))

# ---------- 발사 (4): 포구 섬광 → 반동 → 다시 칼을 뽑음 ----------
def fire(i):
    if i==0:
        fl=[]
        for a in range(0,360,45):
            r=math.radians(a)
            for d in range(2,6 if a%90==0 else 4):
                fl.append((int(56+math.cos(r)*d+0.5),int(21.6+math.sin(r)*d+0.5),WHITE if d<3 else EN[4],True))
        for x in range(57,64): fl.append((x,22,WHITE,True)); fl.append((x,21,EN[5],True))
        return draw(M(eye=5,visor=4,blade=0,E2=(46.8,21.6),H2=(51.8,21.8),lean=-0.16,hdx=-0.5,charge=3,
                      fin_spread=0.5,fx=fl,boost=1))
    if i==1:
        sm=ring_fx(56,22,3.5,3.0,EN[2],150,gap=0.3,seed=3)+ring_fx(56,22,5.5,4.5,EN[1],90,gap=0.5,seed=4)
        return draw(M(eye=4,visor=3,blade=0,E2=(46,22.2),H2=(50.4,22.6),lean=-0.22,hdx=-1,charge=1,
                      fin_spread=0.35,by=0,sway=-1,afx=sm))
    if i==2:
        return draw(M(eye=3,blade=0,E2=(46.4,23.4),H2=(50.4,24.4),lean=-0.1,fin_spread=0.2,
                      afx=ring_fx(57,23,6.5,5.5,EN[1],60,gap=0.6,seed=5)))
    return draw(M(eye=2,sa=0.9,blade=12,E2=(45.8,25.4),H2=(48.2,30.2),lean=-0.02,
                  fx=sparks(81,52,36,3,3,(EN[4],WHITE))))

# ---------- 시간의 원 그리기 (6): 칼을 하늘로, 시계 고리가 커지고 바늘이 돎 ----------
def cast(i):
    if i==0:
        return draw(M(eye=3,visor=3,sa=-1.75,blade=14,arm_up=True,E2=(46.6,22.6),H2=(45.2,15.6),fin_spread=0.4,halo=0.0,
                      halo_r=10.2,by=-1))
    k=i-1
    ground=ring_fx(33,58,12+k%2,2.6,EN[3] if k%2 else CY[3],150,gap=0.25,seed=90+k)
    if i==1:
        return draw(M(eye=4,visor=4,sa=-1.62,blade=14,arm_up=True,E2=(46.2,20.8),H2=(44.8,13.6),fin_spread=0.8,halo=0.0,
                      halo_r=11,halo_b=2,by=-2,thrust=2,afx=ground))
    return draw(M(eye=4 if k%2 else 3,visor=4,sa=-1.62,blade=14,arm_up=True,E2=(46.2,20.8),H2=(44.8,13.6),
                  fin_spread=0.85+0.05*(k%2),fins=0.25*k,halo=0.25*k,halo_r=11.4+0.4*(k%2),halo_b=2,
                  by=-2+(1 if k==2 else 0),thrust=2+(k%2),ph=0.5*k,
                  fx=sparks(100+k,45,2,3,2,(WHITE,CY[4])),afx=ground))

# ---------- 발판 붕괴 (7): 솟구침 → 정점에서 버팀(예고) → 내리꽂음 → 충격파 ----------
def slam(i):
    if i==0:
        return draw(M(by=-2,eye=3,visor=3,sa=-1.9,blade=15,arm_up=True,E2=(46.4,21.6),H2=(43.6,14.6),fin_spread=0.6,thrust=3,boost=1,knee=-1))
    if i in (1,2):
        k=i-1
        return draw(M(by=-4,eye=4,visor=4,sa=-1.95,blade=13+k,arm_up=True,E2=(45.6,19.6),H2=(42.4,12.6),fin_spread=0.9,
                      thrust=3+k,boost=1,fins=0.3*k,halo=0.05*k,knee=-1,shadow_w=-2,
                      fx=sparks(120+k,36,2,4,2,(WHITE,EN[4]))))
    if i==3:
        sm=[(x,y,EN[3],140) for x in (46,47,48) for y in range(16,34)]
        return draw(M(by=1,eye=4,visor=4,lean=0.12,sa=math.pi/2,blade=19,E2=(47.2,26),H2=(47.4,32.4),
                      fin_spread=0.5,thrust=0,knee=1,boost=2,afx=sm))
    if i==4:
        fx=sparks(141,47,55,3,6,(WHITE,WHITE,EN[5]))
        crack=[]
        rr=random.Random(5)
        for d in (-1,1):
            x,y=47,56
            for _ in range(9):
                x+=d*rr.choice((1,2)); y+=rr.choice((0,0,1,-1)); y=max(54,min(60,y))
                crack.append((x,y,EN[4],True))
        return draw(M(by=2,eye=3,visor=3,lean=0.1,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),
                      fin_spread=0.2,thrust=0,knee=2,fx=fx+crack,
                      afx=ring_fx(47,57,9,2.2,EN[4],220,seed=6)+ring_fx(47,57,6,1.6,WHITE,200,seed=7)))
    if i==5:
        return draw(M(by=2,eye=3,lean=0.08,sa=math.pi/2,blade=20,E2=(47,27),H2=(47.2,34),thrust=0,knee=2,
                      afx=ring_fx(46,57,15,3.2,EN[3],150,gap=0.2,seed=8)+ring_fx(46,57,11,2.6,EN[2],110,gap=0.3,seed=9),
                      fx=sparks(151,47,55,6,3,(EN[4],CY[4]))))
    return draw(M(by=1,eye=2,sa=1.3,blade=20,E2=(45.6,26.4),H2=(46.4,32.6),thrust=1,knee=1,
                  afx=ring_fx(45,57,19,3.8,EN[2],70,gap=0.5,seed=10)))

# ---------- 시공 왜곡(사라짐) (7) : 몸이 조각나 가로 틈으로 빨려 듦 ----------
def glitch(im,p,seed):
    """p 0~1: 가로 조각 밀림 + 색 갈라짐 + 위아래로 눌림 + 투명해짐"""
    rr=random.Random(seed); w,h=im.size
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    cy=34
    sq=max(0.02,1-p**1.4*1.0)          # 세로 눌림
    rows={}
    y=0
    while y<h:
        hgt=rr.randint(1,4); off=int(round((rr.random()-0.5)*2*(1+p*12)))*(1 if rr.random()<0.3+p*0.7 else 0)
        for k in range(hgt): rows[y+k]=off
        y+=hgt
    for y in range(h):
        for x in range(w):
            c=im.getpixel((x,y))
            if c[3]==0: continue
            ny=int(round(cy+(y-cy)*sq)); nx=x+rows.get(y,0)
            if not (0<=nx<w and 0<=ny<h): continue
            if rr.random()<p*0.35: continue
            a=int(c[3]*(1-p*0.45))
            cc=c[:3]
            if p>0.3 and rr.random()<p*0.5: cc=EN[rr.randint(2,5)]
            out.putpixel((nx,ny),cc+(a,))
    # 색 갈라짐 (붉은빛·하늘빛 가장자리)
    if p>0:
        base=out.copy()
        d=1+int(p*3)
        for y in range(h):
            for x in range(w):
                c=base.getpixel((x,y))
                if c[3]==0: continue
                for (dx,col) in ((-d,(255,60,90)),(d,CY[3])):
                    q=(x+dx,y)
                    if 0<=q[0]<w and base.getpixel(q)[3]==0 and out.getpixel(q)[3]==0:
                        out.putpixel(q,col+(int(90+p*80),))
    return out

def rift_line(width,height,cx=33,cy=34,eye=True,bright=1.0,seed=0):
    im=Image.new('RGBA',(64,64),(0,0,0,0))
    rr=random.Random(seed)
    for x in range(int(cx-width/2),int(cx+width/2)+1):
        t=max(0.0,1-abs(x-cx)/(width/2+0.01))
        hh=max(0,height*t**0.7)
        for y in range(int(cy-hh),int(cy+hh)+1):
            d=abs(y-cy)/(hh+0.5)
            c=WHITE if d<0.3 and t>0.5 else (EN[5] if d<0.5 else (EN[3] if d<0.8 else EN[1]))
            if 0<=x<64 and 0<=y<64: im.putpixel((x,y),c+(int(255*min(1,bright*(0.7+0.3*t))),))
    if eye and width>4:
        for (dx,dy,c) in ((0,0,EY[5]),(-1,0,EY[4]),(1,0,EY[4]),(0,-1,EY[3]),(0,1,EY[3])):
            im.putpixel((cx+dx,cy+dy),c+(255,))
        im.putpixel((cx,cy),(20,2,6,255))
    for _ in range(int(width/3)):
        x=int(cx+(rr.random()-0.5)*width*1.4); y=int(cy+(rr.random()-0.5)*8)
        if 0<=x<64 and 0<=y<64 and im.getpixel((x,y))[3]==0: im.putpixel((x,y),rr.choice((EN[4],CY[4],WHITE))+(200,))
    return im

def warp(i):
    base=idle(0)
    if i<=3:
        g=glitch(base,[0.12,0.3,0.55,0.8][i],seed=200+i)
        if i==3: g.alpha_composite(rift_line(30,1.6,bright=0.8,seed=3))
        return g
    if i==4: return rift_line(34,3.2,seed=4)
    if i==5: return rift_line(16,2.2,seed=5)
    im=rift_line(5,1.2,eye=False,seed=6)
    for (x,y) in ((33,28),(33,40),(27,34),(39,34),(29,30),(37,38)): im.putpixel((x,y),WHITE+(220,))
    return im

# ---------- 숨음 (4): 허공의 세로 틈 사이로 눈만 엿봄 ----------
def hidden(i):
    im=Image.new('RGBA',(64,64),(0,0,0,0))
    cx,cy=33,30
    open_=[2,3,3,2][i]
    for y in range(cy-9,cy+10):
        t=1-abs(y-cy)/9.5
        hw=max(0,round(open_*t**0.8))
        for x in range(cx-hw-1,cx+hw+2):
            d=abs(x-cx)/(hw+1.01)
            c=(EN[4] if d>0.75 else (EN[1] if d>0.4 else (30,8,52)))
            im.putpixel((x,y),c+(int(170+60*t),))
    if open_>=2:
        for (dx,dy,c) in ((0,0,EY[4] if i%2 else EY[5]),(0,-1,EY[3]),(0,1,EY[3])):
            im.putpixel((cx+dx,cy+dy),c+(255,))
        if open_>=3: im.putpixel((cx-1,cy),EY[2]+(255,)); im.putpixel((cx+1,cy),EY[2]+(255,))
    rr=random.Random(300+i)
    for _ in range(6):
        x=cx+rr.randint(-6,6); y=cy+rr.randint(-12,12)
        if im.getpixel((x,y))[3]==0: im.putpixel((x,y),rr.choice((EN[3],EN[4],CY[3]))+(160,))
    return im

# ---------- 쓰러짐 (14) ----------
def shatter(im,p,seed,cx=33,cy=30):
    """장갑판이 덩어리째 바깥으로 튕겨 나가며 꺼짐"""
    rr=random.Random(seed); w,h=im.size
    chunks={}
    for y in range(h):
        for x in range(w):
            c=im.getpixel((x,y))
            if c[3]==0: continue
            chunks.setdefault((x//4,y//4),[]).append((x,y,c))
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    for (kx,ky),pts in chunks.items():
        r2=random.Random(seed*1000+kx*97+ky)
        dx=kx*4+2-cx; dy=ky*4+2-cy; d=math.hypot(dx,dy)+0.01
        sp=(4+r2.random()*10)*p
        ox=dx/d*sp+(r2.random()-0.5)*3*p; oy=dy/d*sp+(r2.random()-0.5)*3*p+p*p*10
        if r2.random()<p*0.7: continue
        for (x,y,c) in pts:
            nx,ny=int(round(x+ox)),int(round(y+oy))
            if 0<=nx<w and 0<=ny<h:
                k=1-p*0.5
                out.putpixel((nx,ny),(int(c[0]*k),int(c[1]*k),int(c[2]*k+p*30),int(c[3]*(1-p*0.4))))
    return out

def die_frames():
    fr=[]
    # 0 맞고 휘청: 눈이 번쩍
    fr.append(draw(M(eye=5,visor=4,lean=-0.22,hdx=-1,hdy=0,sa=0.6,blade=21,E2=(44.6,25),H2=(47.6,30),
                     fin_spread=-0.2,eyecrack=[(1,-1)],sway=-2,fx=sparks(400,33,21,6,6,(WHITE,EY[4])))))
    # 1 무릎이 꺾임, 칼이 깜빡
    fr.append(draw(M(eye=4,visor=1,lean=-0.12,by=1,knee=1,hdx=-1,hdy=1,sa=0.9,blade=15,E2=(44.6,26),H2=(47,31.4),
                     fin_spread=-0.3,fin_drop=1,eyecrack=[(1,-1),(-1,1),(2,0)],thrust=0,halo_b=0)))
    # 2 추진기가 꺼지며 가라앉음
    fr.append(draw(M(eye=3,visor=0,lean=0.08,by=3,knee=1,hdx=0,hdy=1,sa=1.6,blade=10,E2=(44.6,27.4),H2=(46,33.6),
                     fin_spread=-0.4,fin_drop=2,eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1)],thrust=0,halo_b=0,halo=0.3,
                     fx=sparks(402,47,40,3,3,(EN[3],EN[4])))))
    # 3 칼이 부서지고 시계 고리가 사라짐
    sh=sparks(403,52,42,6,8,(EN[4],WHITE,EN[3]))
    fr.append(draw(M(eye=3,visor=0,lean=0.12,by=4,knee=2,hdy=2,rk=(1,0),ra=(-1,0),sa=1.9,blade=4,E2=(44,28.6),H2=(45,35),
                     fin_spread=-0.5,fin_drop=3.5,eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1)],thrust=0,nohalo=True,
                     fx=sh,noshadow=False)))
    # 4 주저앉음: 날개가 떨어짐
    k4=draw(M(eye=2,visor=0,lean=0.16,by=5,knee=3,hdy=3,rk=(2,0),ra=(-2,-1),lk=(1,1),la=(-2,-1),sa=2.2,blade=0,E2=(43.6,30),H2=(44,36),
              fin_spread=-0.6,fin_drop=6,eyecrack=[(1,-1),(-1,1),(2,0),(-2,-1),(0,1),(1,1)],thrust=0,nohalo=True))
    fr.append(k4)
    # 5-8 장갑이 튕겨 나가며 몸이 조각남 + 왜곡
    for j,p in enumerate((0.12,0.3,0.5,0.75)):
        s=shatter(k4,p,seed=500+j,cx=33,cy=30)
        if j>=1: s=glitch(s,0.2*j,seed=520+j)
        # 가운데 갈라진 틈이 커짐
        s.alpha_composite(rift_line(8+j*8,1+j*0.7,cx=33,cy=29+8,eye=j<3,bright=0.6+0.1*j,seed=530+j))
        fr.append(s)
    # 9 틈만 남음
    fr.append(rift_line(40,3.6,cy=37,seed=540))
    # 10 하얗게 번쩍
    f=rift_line(44,5,cy=37,eye=False,bright=1,seed=541)
    for y in range(64):
        for x in range(64):
            c=f.getpixel((x,y))
            if c[3]>0: f.putpixel((x,y),WHITE+(c[3],))
    fr.append(f)
    # 11 틈이 점으로
    fr.append(rift_line(10,1.4,cy=37,eye=False,seed=542))
    # 12 점이 흩어짐
    im=Image.new('RGBA',(64,64),(0,0,0,0))
    rr=random.Random(543)
    for _ in range(26):
        a=rr.random()*2*math.pi; d=4+rr.random()*14
        x=int(33+math.cos(a)*d); y=int(37+math.sin(a)*d*0.6)
        if 0<=x<64 and 0<=y<64: im.putpixel((x,y),rr.choice((WHITE,EN[4],EN[3],CY[4]))+(220,))
    fr.append(im)
    # 13 마지막 빛 몇 점
    im=Image.new('RGBA',(64,64),(0,0,0,0))
    for _ in range(9):
        a=rr.random()*2*math.pi; d=10+rr.random()*14
        x=int(33+math.cos(a)*d); y=int(36+math.sin(a)*d*0.6-4)
        if 0<=x<64 and 0<=y<64: im.putpixel((x,y),rr.choice((EN[3],EN[2],CY[3]))+(140,))
    fr.append(im)
    return fr

SECTIONS=[('대기',idle,8),('돌진',dash,6),('베기',slash,9),('조준',aim,4),('발사',fire,4),
          ('시간의 원',cast,6),('발판 붕괴',slam,7),('시공 왜곡',warp,7),('숨음',hidden,4)]

def build():
    frames=[]
    for _,f,n in SECTIONS: frames+=[f(i) for i in range(n)]
    frames+=die_frames()
    assert len(frames)==69,len(frames)
    sheet(frames,W,H,16).save('yog_fragment.png')
    return frames

if __name__=='__main__':
    fr=build()
    print(len(fr))
