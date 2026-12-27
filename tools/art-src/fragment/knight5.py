# 요그제바 분체 · 3판: 차원 조각으로 이루어진 모빌슈트풍 기사 (192x192 정밀 도트, 게임 안 크기는 64x64)
#  - 좌표·자세는 64 기준(논리 좌표), 모양은 3배 해상도에서 찍음 (영웅 정밀 도트와 같은 밀도)
#  - 조형(특정 기체를 베끼지 않은 독자 디자인): 작은 머리 + 높은 V자 뿔, 넓은 가슴(흡기구 둘 + 가운데 요그제바의 눈),
#    큰 상자형 어깨 장갑, 잘록한 배·허리띠·앞치마 장갑(앞 둘 + 옆 둘), 큰 무릎 장갑·두꺼운 종아리·각진 발,
#    뒤 팔의 방패, 앞 팔의 에너지 검(검을 거두면 주먹 포구), 등의 백팩 추진기 둘
#  - 재질: 장갑판마다 차원 조각으로 갈라져 있음 (조각 사이 균열 이음매에서 빛이 새고, 일부 조각은 별빛 허공이 비침)
#  - 날개: 백팩에서 부채꼴로 크게 펼쳐진 반투명 수정 날개 (깃마다 결·앞날의 빛·흐르는 빛·안에서 반짝이는 별)
#  - 몸 주위를 떠도는 차원 파편, 머리 뒤의 옅은 시계 고리
#  - 마리오네트 줄은 str>0 일 때만 (등장·몸부림·쓰러짐)
import eng
from eng import R, OUT, Cv, preview
import math, random
from PIL import Image

S=3
W=H=64
WS,HS=W*S,H*S
eng.OImg.X0,eng.OImg.Y0,eng.OImg.X1,eng.OImg.Y1=-8*S,-26*S,WS+14*S,HS+8*S

R['vm']=[(10,6,20),(20,12,34),(30,20,50),(44,30,70),(60,42,94),(80,58,122),(104,80,152),(134,110,184),(170,150,214)]
R['ar']=[(46,40,70),(70,64,102),(100,94,138),(136,130,176),(174,170,208),(206,204,232),(230,230,246),(248,248,255)]
R['sv']=[(40,38,56),(66,64,88),(98,98,124),(138,138,166),(180,182,206),(222,226,242),(248,250,255)]
R['en']=[(40,12,78),(76,28,146),(120,56,212),(168,104,255),(214,160,255),(246,226,255)]
R['cy']=[(14,50,76),(28,96,136),(56,156,198),(106,212,240),(168,240,255),(230,252,255)]
R['ey']=[(56,6,10),(112,18,16),(178,40,22),(232,92,32),(255,168,68),(255,236,168)]
VM,AR,SV,EN,CY,EY=R['vm'],R['ar'],R['sv'],R['en'],R['cy'],R['ey']
WHITE=(250,248,255)
SHADOW=(10,6,20)
VOID=[(12,6,30),(20,10,46),(30,16,64),(44,24,90)]

def capsule(x0,y0,x1,y1,r0,r1=None):
    return eng.capsule(x0*S,y0*S,x1*S,y1*S,r0*S,(r0 if r1 is None else r1)*S)
def ell(cx,cy,rx,ry): return eng.ell(cx*S,cy*S,rx*S,ry*S)
def poly(pts): return eng.poly([(x*S,y*S) for (x,y) in pts])
def hp(v): return int(math.floor(v*S+0.5))
def mix(a,b,k): return tuple(int(a[i]*(1-k)+b[i]*k) for i in range(3))

def hsh(*v):
    h=2166136261
    for x in v:
        h=((h ^ (int(x) & 0xffffffff))*16777619) & 0xffffffff
    h^=h>>13; h=(h*1274126177)&0xffffffff; h^=h>>16
    return (h & 0xffff)/65535.0

# 베벨 음영 (3배 해상도에서 테두리 밝기·그늘을 64판 굵기로)
def _part_s(s,mask,ram,base,grad=1.0,sep=True,rough=0.0,seed=0,rim=True,top=None,bot=None):
    mask={s.fin(p) for p in mask}
    mask={p for p in mask if s.inb(p)}
    if not mask: return mask
    rr=random.Random(seed); ramp=R[ram]
    ys=[p[1] for p in mask]; t0=top if top is not None else min(ys); t1=bot if bot is not None else max(ys)
    def dist(p,dx,dy,cap=3*S):
        x,y=p
        for k in range(1,cap+1):
            if (x+dx*k,y+dy*k) not in mask: return (k+S-1)//S
        return 4
    s.n+=1; pid=s.n
    for p in mask:
        du,dd,dl,dr=dist(p,0,-1),dist(p,0,1),dist(p,-1,0),dist(p,1,0)
        L=0.0
        if rim:
            if du==1: L+=2 if dl<=3 else 1.4
            elif du==2: L+=0.7
            if dl==1: L+=0.9
            if dd==1: L-=1.8
            elif dd==2: L-=0.7
            if dr==1: L-=1.0
            elif dr==2: L-=0.3
        g=(0.5-(p[1]-t0)/max(1,(t1-t0)))*grad
        v=base+L+g
        if rough and rr.random()<rough: v+=rr.choice((-1,1))*0.8
        v+=(eng.BAYER[p[1]%2][p[0]%2]-0.375)*0.55
        tone=int(math.floor(v)); tone=max(0,min(len(ramp)-1,tone))
        c=ramp[tone]
        if sep:
            for q in ((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1)):
                if q not in mask and q in s.px and s.mat.get(q)!=pid:
                    c=ramp[max(0,min(tone,base)-2)]; break
        s.px[p]=c; s.mat[p]=pid
        s.glow.discard(p)
    return mask
Cv.part=_part_s

def fast_spill(cv,radius,amt,col):
    r=int(math.ceil(radius)); best={}
    for (gx,gy) in cv.glow:
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                d=dx*dx+dy*dy
                if d>radius*radius: continue
                q=(gx+dx,gy+dy)
                if q in cv.px and q not in cv.glow:
                    if d<best.get(q,99999): best[q]=d
    for q,d in best.items():
        c=cv.px[q]
        k=amt*(1-math.sqrt(d)/(radius+0.5))
        nc=tuple(int(c[i]*(1-k)+col[i]*k) for i in range(3))
        cv.px[q]=nc+((c[3],) if len(c)>3 else ())

# ── 차원 조각 재질: 장갑판을 가로지르는 몇 줄의 금으로 큰 조각을 나눔 (금 사이로 허공의 빛이 샘) ──
#  조각 무늬는 부위의 기준점·방향에 붙어 함께 움직임
def fracture(cv,finmap,m,origin,ang,seed,n=None,void=0.08,glowseam=0.5,tint=True):
    if not m: return
    ca,sa=math.cos(-ang),math.sin(-ang)
    loc={}
    for f in m:
        p=finmap.get(f)
        if p is None: continue
        lx=p[0]/S-origin[0]; ly=p[1]/S-origin[1]
        loc[f]=(lx*ca-ly*sa, lx*sa+ly*ca)
    if not loc: return
    xs=[v[0] for v in loc.values()]; ys=[v[1] for v in loc.values()]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    area=len(loc)/(S*S)
    if n is None: n=max(1,min(3,int(area/26)+1))
    lines=[]
    for i in range(n):
        ax=x0+(x1-x0)*(0.25+0.5*hsh(seed,i,1)); ay=y0+(y1-y0)*(0.25+0.5*hsh(seed,i,2))
        th=math.pi*hsh(seed,i,3)
        lines.append((ax,ay,math.cos(th),math.sin(th),i))
    for f,(lx,ly) in loc.items():
        if f not in cv.px: continue
        sig=0; seam=None
        for (ax,ay,ux,uy,i) in lines:
            # 금은 살짝 지그재그
            along=(lx-ax)*ux+(ly-ay)*uy
            d=(lx-ax)*(-uy)+(ly-ay)*ux + 0.22*math.sin(along*2.7+seed+i)
            if abs(d)<0.34: seam=(i,along,abs(d))
            if d>0: sig|=1<<i
        c=cv.px[f]
        if seam is not None:
            i,along,dd=seam
            if hsh(seed,i,int(along*1.5),5)<glowseam:
                cv.px[f]=EN[4] if dd<0.17 else EN[2]; cv.glow.add(f)
            else:
                cv.px[f]=VOID[1] if dd<0.17 else mix(c,(30,14,58),0.7)
            continue
        h=hsh(seed,sig,7)
        if h<void:
            k=hsh(f[0]//2,f[1]//2,seed,9)
            col=VOID[1] if k<0.55 else VOID[2]
            if hsh(f[0],f[1],seed,11)<0.04:
                col=random.Random(f[0]*7+f[1]).choice((WHITE,EN[5],CY[4])); cv.glow.add(f)
            elif k>0.93: col=VOID[3]
            cv.px[f]=col
            continue
        if not tint: continue
        if h<void+0.16: cv.px[f]=mix(c,EN[2],0.22)
        elif h<void+0.28: cv.px[f]=mix(c,CY[2],0.16)
        elif h<void+0.42: cv.px[f]=mix(c,WHITE,0.1)

STRINGS=('head','hand_f','hand_b','knee_f','knee_b')

def blend(im,x,y,c,a,over=0.38):
    if not (eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1) or a<=0: return
    o=im.getpixel((x,y))
    if o[3]==0:
        im.putpixel((x,y),c+(int(min(255,a)),)); return
    k=min(1.0,a/255.0)*over
    im.putpixel((x,y),(int(o[0]*(1-k)+c[0]*k),int(o[1]*(1-k)+c[1]*k),int(o[2]*(1-k)+c[2]*k),max(o[3],int(min(255,a)))))

def draw_strings(im,A,P):
    base=P.get('str',0)*1.5
    if base<=0: return
    hi=P.get('str_hi',0.0); ph=P.get('str_ph',0.0); bar=P.get('bar',0.0)
    cut=P.get('cut',{})
    for n,name in enumerate(STRINGS):
        if name not in A: continue
        ax,ay=A[name]
        tx=33*S+(ax-33*S)*0.5+bar*S
        if name in cut:
            s=cut[name]
            if s is None: continue
            yb=max(0,(ay-6*S)*(1-s))
            for y in range(int(yb)+1):
                t=y/max(1.0,ay); x=tx+(ax-tx)*t
                a=base*min(1.0,y/(14.0*S))*(1-s*0.6)
                blend(im,int(math.floor(x+0.5)),y,EN[3],a)
            if s<0.01:
                bx_=int(tx+(ax-tx)*(yb/max(1,ay))); by_=int(yb)
                for dy in range(-3,4):
                    for dx in range(-3,4):
                        if dx*dx+dy*dy<=9:
                            blend(im,bx_+dx,by_+dy,WHITE if dx*dx+dy*dy<=2 else EN[4],235,over=0.9)
            for k in range(10):
                blend(im,int(math.floor(ax+0.5+(k*0.35 if n%2 else -k*0.35))),int(math.floor(ay+0.5))-k+(3 if s>0.5 else 0),EN[3],int(base*1.3),over=0.7)
            continue
        L=max(1,int(ay))
        c=(196,150,255) if hi<0.5 else (230,200,255)
        for y in range(0,L+1):
            t=y/float(L); x=tx+(ax-tx)*t
            a=(base+hi*70)*min(1.0,y/(12.0*S))
            blend(im,int(math.floor(x+0.5)),y,c,min(235,a))
        for k in range(2):
            t=(ph+n*0.23+k*0.5)%1.0
            y=int(L*(0.25+0.75*t)); x=tx+(ax-tx)*(y/float(L))
            for dy in (0,1,2):
                blend(im,int(math.floor(x+0.5)),y+dy,EN[5] if hi<0.5 else WHITE,min(255,(base+60+hi*120)*min(1.0,y/(16.0*S))))
        cx_,cy_=int(math.floor(ax+0.5)),int(math.floor(ay+0.5))
        for (dx,dy) in ((-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0),(0,-2),(0,2)):
            blend(im,cx_+dx,cy_+dy,EN[4],200,over=0.8)
        blend(im,cx_,cy_,(40,20,70),220,over=0.8)

# ── 반투명 수정 날개 (따로 그린 뒤 몸 뒤에 깖) ──
def _feather(layer,root,ang,L,w,curve,P,k,side):
    px=layer.load()
    ux,uy=math.cos(ang),math.sin(ang)
    vx,vy=-uy,ux
    LS,WS_=L*S,w*S
    glow=P.get('wing_glow',0.0); am=P.get('wing_a',1.0)
    ph=P.get('fins',0.0)
    xs=[];ys=[]
    for t in (0,0.5,1):
        for s_ in (-1,1):
            xs.append(root[0]+ux*LS*t+vx*WS_*s_*1.5); ys.append(root[1]+uy*LS*t+vy*WS_*s_*1.5)
    x0,x1=int(min(xs))-3,int(max(xs))+3; y0,y1=int(min(ys))-3,int(max(ys))+3
    for y in range(max(eng.OImg.Y0,y0),min(eng.OImg.Y1,y1+1)):
        for x in range(max(eng.OImg.X0,x0),min(eng.OImg.X1,x1+1)):
            dx,dy=x+0.5-root[0],y+0.5-root[1]
            a_=dx*ux+dy*uy; b_=dx*vx+dy*vy
            t=a_/LS
            if t<0 or t>1: continue
            prof=math.sin(math.pi*min(1.0,t*1.15))**0.7*(1-t)**0.35
            cen=curve*WS_*math.sin(math.pi*t)
            half=WS_*prof
            u=(b_-cen)/max(0.01,half)
            if abs(u)>1: continue
            if t<0.45: col=mix(EN[2],EN[3],t/0.45)
            elif t<0.8: col=mix(EN[3],EN[4],(t-0.45)/0.35)
            else: col=mix(EN[4],CY[4],(t-0.8)/0.2)
            alpha=(195-75*t)*am
            if abs(u)<0.1:
                col=mix(col,EN[5],0.55); alpha=min(255,alpha+70)
            else:
                vein=(t*L*1.6+abs(u)*1.1+k*0.37)%1.0
                if vein<0.09: col=mix(col,EN[4],0.6); alpha=min(255,alpha+45)
            edge=u*side
            if edge>0.82:
                col=mix(EN[5],WHITE,0.4) if t>0.15 else EN[4]; alpha=min(255,215*am+20)
            elif edge<-0.86:
                col=EN[3]; alpha=min(255,alpha+40)
            wave=(t*3.0-ph*2.0-k*0.21)%1.0
            if wave<0.08 and abs(u)<0.8: col=mix(col,WHITE,0.35); alpha=min(255,alpha+40)
            if glow>0: col=mix(col,WHITE,0.18*glow); alpha=min(255,alpha*(1+0.35*glow))
            if hsh(x,y,k,31)<0.012:
                col=WHITE; alpha=255
            alpha=max(0,min(255,alpha))
            o=px[x,y]
            if o[3]==0:
                px[x,y]=col+(int(alpha),)
            else:
                aa=alpha/255.0
                na=min(255,int(o[3]+alpha*(1-o[3]/255.0)))
                px[x,y]=(int(o[0]*(1-aa)+col[0]*aa),int(o[1]*(1-aa)+col[1]*aa),int(o[2]*(1-aa)+col[2]*aa),na)

#깃: (기본 각도°(왼쪽 날개 기준), 길이, 폭, 휨) ─ 바깥 깃일수록 길고 위로 솟음
FEATHERS=[(-200,19,2.6,0.12),(-184,25,3.1,0.16),(-166,27,3.3,0.18),(-147,24,3.1,0.16),(-127,18,2.6,0.12)]

def wing_aura(layer,P):
    """날개 둘레의 옅은 빛무리 (2px)"""
    src=layer.copy(); sp=src.load(); px=layer.load()
    for y in range(eng.OImg.Y0,eng.OImg.Y1):
        for x in range(eng.OImg.X0,eng.OImg.X1):
            if sp[x,y][3]!=0: continue
            best=0
            for (dx,dy,w) in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(2,0,0.5),(-2,0,0.5),(0,2,0.5),(0,-2,0.5)):
                qx,qy=x+dx,y+dy
                if eng.OImg.X0<=qx<eng.OImg.X1 and eng.OImg.Y0<=qy<eng.OImg.Y1 and sp[qx,qy][3]>60: best=max(best,w)
            if best>0: px[x,y]=EN[3]+(int(70*best*P.get('wing_a',1.0)),)

def draw_wings(layer,roots,P):
    if P.get('nofins'): return
    sp=P.get('fin_spread',0.0); ph=P.get('fins',0.0); dr=P.get('fin_drop',0.0)
    for side,root in ((-1,roots[0]),(1,roots[1])):
        for k in (0,4,1,3,2):
            a0,L,w,cv_=FEATHERS[k]
            # 펼침: 바깥(아래쪽) 깃일수록 더 벌어짐, 처짐: 아래로 늘어짐, 물결: 깃마다 늦게 따라옴
            open_=sp*(4+(4-k)*3)
            deg=a0-open_+dr*9+3.0*math.sin(2*math.pi*ph-k*0.55)
            if side>0: deg=-180-deg
            ang=math.radians(deg)
            Lk=L*(1+0.05*sp)*(1-0.12*max(0,dr))
            _feather(layer,root,ang,Lk,w,cv_*(-side),P,k+(0 if side<0 else 10),side)
    px=layer.load()
    for root in roots:
        for dy in range(-5,6):
            for dx in range(-5,6):
                d=dx*dx+dy*dy
                if d>25: continue
                x,y=int(root[0])+dx,int(root[1])+dy
                if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1:
                    px[x,y]=(EN[5] if d<=3 else (EN[4] if d<=10 else EN[3]))+(255,)

def draw_halo(layer,hc,P):
    if P.get('nohalo'): return
    px=layer.load()
    hr=P.get('halo_r',8.4); hpz=P.get('halo',0.0); hb=P.get('halo_b',1)
    cx,cy=hc[0]*S,hc[1]*S; RR=hr*S
    for y in range(max(eng.OImg.Y0,int(cy-RR-8)),min(eng.OImg.Y1,int(cy+RR+9))):
        for x in range(max(eng.OImg.X0,int(cx-RR-8)),min(eng.OImg.X1,int(cx+RR+9))):
            d=math.hypot(x+0.5-cx,y+0.5-cy)
            a=math.atan2(y+0.5-cy,x+0.5-cx)+hpz*2*math.pi
            col=None
            if abs(d-RR)<=0.9 and math.sin(6*a)>-0.55: col=(EN[2+hb] if y<cy else EN[1+hb]); al=150
            elif abs(d-(RR-3.2))<=0.55 and math.sin(12*a+1.0)>-0.2: col=EN[1+hb]; al=95
            if col is None: continue
            o=px[x,y]
            if o[3]<al: px[x,y]=col+(al,)
    for i in range(12):
        a=i/12*2*math.pi-math.pi/2+hpz*2*math.pi*0.25
        for rr_ in ((RR+2,RR+3.2,RR+4.4,RR+5.6) if i%3==0 else (RR+2,RR+3.2)):
            x,y=int(math.floor(cx+rr_*math.cos(a))),int(math.floor(cy+rr_*math.sin(a)))
            if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1: px[x,y]=(EN[4] if i%3==0 else EN[3])+(200,)
    for (ang_,ln) in ((hpz*2*math.pi-math.pi/2,0.86),(hpz*2*math.pi/12*3-math.pi/2+0.9,0.6)):
        t=RR*0.25
        while t<RR*ln:
            x,y=int(math.floor(cx+t*math.cos(ang_))),int(math.floor(cy+t*math.sin(ang_)))
            if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1: px[x,y]=EN[4]+(190,)
            t+=0.5

def draw(P):
    P=dict(P)
    for k_ in ('eye','visor','thrust','boost','charge','halo_b'):
        if k_ in P: P[k_]=int(round(P[k_]))
    if 'arm_up' in P: P['arm_up']=bool(P['arm_up'])
    cv=Cv(WS,HS)
    by=P.get('by',0); bx=P.get('bx',0)
    lean=P.get('lean',0.0); swing=P.get('swing',0.0)
    eye=P.get('eye',2); thrust=P.get('thrust',1); ph=P.get('ph',0.0)
    def XF(p):
        x,y=p
        return (int(math.floor(x+lean*(52*S-y)*0.28+swing*(y+24*S)*0.28+0.5)), int(math.floor(y+0.5)))
    cv.xf=XF
    T=lambda x,y:(x+bx,y+by)
    BO=(bx,by)
    ANCH={}
    def fput(p,c,g=False): cv.put(hp(p[0]),hp(p[1]),c,glow=g)
    def pip(p,c,g=False,r=1):
        x0,y0=hp(p[0]),hp(p[1])
        for dy in range(-r+1,r):
            for dx in range(-r+1,r): cv.put(x0+dx,y0+dy,c,glow=g)
        if r==1: cv.put(x0,y0,c,glow=g)
    def fline(p0,p1,c,g=False,only=None,w=1):
        x0,y0,x1,y1=p0[0]*S,p0[1]*S,p1[0]*S,p1[1]*S
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for i in range(n+1):
            t=i/max(1,n)
            q=(int(math.floor(x0+(x1-x0)*t+0.5)),int(math.floor(y0+(y1-y0)*t+0.5)))
            for k in range(w):
                qq=(q[0],q[1]+k)
                if only is not None and cv.fin(qq) not in only: continue
                cv.put(qq[0],qq[1],c,glow=g)
    def rivet(p,on=None):
        q=(hp(p[0]),hp(p[1]))
        if on is not None and cv.fin(q) not in on: return
        cv.put(q[0],q[1],VM[2]); cv.put(q[0]+1,q[1],VM[3]); cv.put(q[0],q[1]-1,AR[6]); cv.put(q[0]-1,q[1]-1,AR[7])
    def mpart(mask,ram,base,grad=1.2,seed=0,origin=None,ang=0.0,n=None,g=None,void=0.08,glowseam=0.5,sep=True,rim=True,tint=True):
        finmap={}
        for p in mask:
            f=cv.fin(p)
            if cv.inb(f): finmap[f]=p
        m=cv.part(mask,ram,base,grad=grad,sep=sep,seed=seed,rim=rim)
        if origin is not None:
            fracture(cv,finmap,m,origin,ang,seed,n=n,void=void*P.get('voidmul',1.0),glowseam=glowseam,tint=tint)
        return m

    # ── 땅 그림자 ──
    if not P.get('noshadow'):
        cv.xf=None
        for q in ell(33+bx*0.6,59.6,10.5+P.get('shadow_w',0)-max(0,-by)*0.5,1.6):
            if eng.OImg.X0<=q[0]<eng.OImg.X1 and eng.OImg.Y0<=q[1]<eng.OImg.Y1: cv.px[q]=SHADOW+(100,)
        cv.xf=XF

    # ── 떠도는 차원 파편 ──
    orb=P.get('orbit',ph)
    SH=[(20.5,30,1.4),(47.5,31,1.5),(24.5,45,1.1),(43.5,44.5,1.2),(15.5,23,1.0),(51.5,24,1.1),(29.5,4.5,0.9),(39.5,5.5,0.8)]
    def shard(k,front):
        if P.get('noshards'): return
        if (k%2==1)!=front: return
        x,y,r=SH[k]
        a=2*math.pi*orb+k*1.9
        c=T(x+math.cos(a)*0.9,y+math.sin(a*1.3)*0.8)
        rot=a*0.7+k
        pts=[(c[0]+math.cos(rot+j*2.2)*r*(1.0 if j%2==0 else 0.7),c[1]+math.sin(rot+j*2.2)*r*(1.0 if j%2==0 else 0.7)) for j in range(3)]
        m=mpart(poly(pts),'ar',4 if front else 3,grad=1.0,seed=300+k,origin=None,sep=False)
        if k%3==0:
            for f in m:
                if f in cv.px and hsh(f[0],f[1],k)<0.5: cv.px[f]=VOID[2]
        fput(pts[0],EN[4],True)
    for k in range(len(SH)): shard(k,False)

    # ── 등의 백팩 (추진기 둘) ──
    pack=poly([T(26.8,12.8),T(39.8,12.2),T(40.4,17.0),T(26.4,17.4)]); mpart(pack,'vm',3,grad=0.8,seed=20)
    boost=P.get('boost',0)
    for (q0,q1,q2,q3,mo) in (((22.4,11.2),(25.4,10.8),(25.8,14.6),(22.8,15.0),(23.9,11.0)),((41.4,10.4),(44.4,10.0),(44.6,14.0),(41.8,14.4),(42.9,10.2))):
        nz=poly([T(*q0),T(*q1),T(*q2),T(*q3)]); mpart(nz,'vm',4,grad=1.2,seed=21)
        fline(T(q0[0]+0.3,q0[1]+1.4),T(q1[0]-0.3,q1[1]+1.4),VM[6])
        mouth=ell(*T(*mo),1.6,0.6)
        for q in mouth: cv.put(q[0],q[1],(24,12,44))
        if boost:
            mx_,my_=T(*mo)
            Lb=(boost+1.5)*2.2
            t=0.0
            while t<Lb:
                ww=max(1,int((1-t/Lb)*1.4*S))
                xq,yq=hp(mx_-t*0.55),hp(my_-t*0.85)
                col=WHITE if t<1.0 else (CY[4] if t<2.4 else (EN[4] if t<Lb*0.7 else EN[3]))
                for dx in range(-(ww//2),ww-(ww//2)): cv.put(xq+dx,yq,col,glow=True)
                t+=1.0/S

    # ── 칼 (에너지 검) ──
    S2=T(43.0,19.6); E2=T(*P.get('E2',(45.2,26.2))); H2=T(*P.get('H2',(46.4,32.4)))
    sa=P.get('sa',1.08); bl=P.get('blade',22)
    def blade():
        if bl<=0: return
        tip=(H2[0]+math.cos(sa)*bl,H2[1]+math.sin(sa)*bl)
        bm=capsule(H2[0],H2[1],tip[0],tip[1],1.6,0.35)
        cv.xf=XF
        gl=set()
        for (x,y) in bm:
            for dx in range(-3,4):
                for dy in range(-3,4):
                    if dx*dx+dy*dy<=9: gl.add((x+dx,y+dy))
        for q in gl-bm:
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=EN[2]+(110,)
        hx,hy=H2[0]*S,H2[1]*S; blS=bl*S
        for q in bm:
            t=((q[0]+0.5-hx)*math.cos(sa)+(q[1]+0.5-hy)*math.sin(sa))/blS
            d=abs(-(q[0]+0.5-hx)*math.sin(sa)+(q[1]+0.5-hy)*math.cos(sa))
            col=WHITE if d<0.45*S else (EN[5] if d<0.9*S else (EN[4] if d<1.2*S else EN[3]))
            if t>0.9: col=EN[4] if d<0.8*S else EN[3]
            if 0.12<t<0.88 and d>=0.9*S and int(t*60+ph*10)%6==0: col=CY[4]
            cv.put(q[0],q[1],col,glow=True)
        pa=sa+math.pi/2
        g0=(H2[0]+math.cos(sa)*1.5,H2[1]+math.sin(sa)*1.5)
        g=capsule(g0[0]+math.cos(pa)*2.6,g0[1]+math.sin(pa)*2.6,g0[0]-math.cos(pa)*2.6,g0[1]-math.sin(pa)*2.6,0.75,0.75)
        mpart(g,'ar',5,grad=1.0,sep=False,seed=101)
        pip(g0,EY[4],True,2)
        for side in (1,-1):
            fput((g0[0]+math.cos(pa)*2.3*side,g0[1]+math.sin(pa)*2.3*side),EN[4],True)
    if P.get('blade_back'): blade()

    # ── 뒤 팔 + 방패 ──
    S1=T(23.6,19.6); E1=T(*P.get('E1',(21.2,26.5))); H1=T(*P.get('H1',(22.2,32.6)))
    ua=capsule(S1[0],S1[1],E1[0],E1[1],1.9,1.7); mpart(ua,'vm',2,grad=1.0,seed=51)
    ang=math.atan2(H1[1]-E1[1],H1[0]-E1[0])
    fa=capsule(E1[0],E1[1],H1[0],H1[1],2.3,2.5); mpart(fa,'ar',3,grad=1.2,seed=52,origin=E1,ang=ang,n=1)
    ej1=ell(E1[0],E1[1],1.5,1.4); mpart(ej1,'vm',2,grad=0.5,seed=58,sep=False)
    fput((E1[0]-0.6,E1[1]-0.6),AR[5])
    fist1=ell(H1[0],H1[1],1.8,1.7); mpart(fist1,'vm',3,grad=1.0,seed=59)
    ANCH['hand_b']=(H1[0]-math.cos(ang)*0.8,H1[1]-math.sin(ang)*0.8-1.0)
    if not P.get('noshield'):
        ux,uy=math.cos(ang),math.sin(ang); vx,vy=-uy,ux
        c=(E1[0]+(H1[0]-E1[0])*0.55-vx*1.2,E1[1]+(H1[1]-E1[1])*0.55-vy*1.2)
        def sp_(a,b): return (c[0]+ux*a+vx*b,c[1]+uy*a+vy*b)
        shp=[sp_(-6.0,-1.4),sp_(-2.6,-3.2),sp_(5.2,-2.8),sp_(8.4,0.0),sp_(5.2,2.8),sp_(-2.6,3.2),sp_(-6.0,1.4)]
        sm=mpart(poly(shp),'ar',4,grad=1.4,seed=60,origin=c,ang=ang,n=2,void=0.1)
        fline(sp_(-5.4,0),sp_(7.6,0),AR[2],only=sm)
        crys=poly([sp_(-1.6,0),sp_(1.2,-1.4),sp_(4.2,0),sp_(1.2,1.4)])
        for q in crys:
            f=cv.fin(q)
            if f in sm: cv.put(q[0],q[1],EN[3] if (q[0]+q[1])%5 else EN[5],glow=True)
        rivet(sp_(-4.2,-1.6),sm); rivet(sp_(-4.2,1.6),sm)

    # ── 뒤 어깨 장갑 ──
    pb=poly([T(16.4,15.0),T(25.6,13.8),T(27.6,18.8),T(23.4,23.4),T(16.6,21.0)])
    pbm=mpart(pb,'ar',3,grad=1.8,seed=55,origin=BO,n=2)
    spk=poly([T(18.2,15.4),T(14.6,10.2),T(21.4,14.8)]); mpart(spk,'ar',4,grad=1.4,seed=56)
    fline(T(17.2,17.6),T(26.4,16.2),AR[1],only=pbm)
    for k in range(3): fline(T(18.4+k*1.4,19.4),T(18.0+k*1.4,21.2),VM[1],only=pbm)

    # ── 다리 ──
    def leg(hip,knee,ank,b,seed,front,toe_a=0.0):
        def rf(pts):
            c_,s_=math.cos(toe_a),math.sin(toe_a)
            return [(ank[0]+(x-ank[0])*c_-(y-ank[1])*s_, ank[1]+(x-ank[0])*s_+(y-ank[1])*c_) for (x,y) in pts]
        th=capsule(hip[0],hip[1],knee[0],knee[1],2.1,1.8); mpart(th,'vm',b,grad=1.0,seed=seed)
        tp=poly([(hip[0]+0.0,hip[1]+1.4),(hip[0]+2.5,hip[1]+1.6),(knee[0]+2.3,knee[1]-2.0),(knee[0]-0.1,knee[1]-2.3)])
        lang=math.atan2(knee[1]-hip[1],knee[0]-hip[0])
        mpart(tp,'ar',b+1,grad=1.4,seed=seed+5,origin=hip,ang=lang,n=1,sep=False)
        sh=poly([(knee[0]-2.0,knee[1]+0.8),(knee[0]+2.4,knee[1]+0.6),(knee[0]+3.0,knee[1]+3.4),(ank[0]+2.2,ank[1]-0.7),(ank[0]-1.7,ank[1]-0.5),(knee[0]-3.0,knee[1]+4.2)])
        sang=math.atan2(ank[1]-knee[1],ank[0]-knee[0])
        shm=mpart(sh,'ar',b+2,grad=1.8,seed=seed+1,origin=knee,ang=sang,n=2)
        mx=knee[0]+(ank[0]-knee[0])*0.45-1.6; my=knee[1]+(ank[1]-knee[1])*0.45
        for k in range(3):
            fline((mx+0.0,my+k*0.9),(mx+1.3,my+k*0.9-0.1),VM[1],only=shm)
        fline((mx+0.1,my+2.8),(mx+1.2,my+2.7),EN[3],True)
        fline((knee[0]-1.0,knee[1]+5.6),(knee[0]+2.4,knee[1]+5.2),AR[2],only=shm)
        kn=poly([(knee[0]-1.9,knee[1]-2.0),(knee[0]+2.2,knee[1]-2.5),(knee[0]+4.6,knee[1]+0.0),(knee[0]+2.5,knee[1]+2.5),(knee[0]-1.3,knee[1]+1.9)])
        knm=mpart(kn,'ar',b+3,grad=1.6,seed=seed+3,origin=knee,n=1,void=0.0)
        rivet((knee[0]+0.5,knee[1]-0.4),knm)
        aj=ell(ank[0],ank[1]-0.4,1.3,1.1); mpart(aj,'vm',2,grad=0.4,seed=seed+9,sep=False)
        ft=poly(rf([(ank[0]-2.4,ank[1]-0.6),(ank[0]+2.2,ank[1]-0.9),(ank[0]+5.8,ank[1]+1.3),(ank[0]+2.4,ank[1]+2.5),(ank[0]-2.7,ank[1]+2.2)]))
        mpart(ft,'vm',b+1,grad=1.0,seed=seed+4)
        toe=poly(rf([(ank[0]+1.4,ank[1]-0.5),(ank[0]+5.8,ank[1]+1.3),(ank[0]+2.6,ank[1]+1.0)])); mpart(toe,'ar',b+2,grad=1.0,seed=seed+6,sep=False)
        heel=poly(rf([(ank[0]-2.3,ank[1]+0.6),(ank[0]-3.8,ank[1]+2.4),(ank[0]-1.6,ank[1]+2.0)])); mpart(heel,'ar',b+1,grad=0.8,seed=seed+7,sep=False)
        ANCH['knee_b' if not front else 'knee_f']=(knee[0]+0.6,knee[1]-1.8)
        return ank
    kb=P.get('knee',0)
    lk=P.get('lk',(0,0)); rk=P.get('rk',(0,0)); la=P.get('la',(0,0)); ra=P.get('ra',(0,0))
    a_back=leg(T(30.4,33.8),T(29.2+lk[0],42.4+lk[1]+kb),T(28.0+la[0],50.4+la[1]+kb*0.4),2,60,False,P.get('toe_b',0.0))
    a_front=leg(T(36.4,33.8),T(37.9+rk[0],41.9+rk[1]+kb),T(38.7+ra[0],49.8+ra[1]+kb*0.4),3,70,True,P.get('toe_f',0.0))
    for (a,k) in ((a_back,0),(a_front,1)):
        n=thrust+(1 if (k+int(ph*8))%2 else 0)
        if n<=0: continue
        Lf=(n+1)*S+2
        x0=(a[0]+0.3)*S; y0=(a[1]+2.8)*S
        for j in range(Lf):
            t=j/float(Lf)
            wdt=max(1,int(round((1-t)*1.5*S)))
            col=WHITE if t<0.16 else (CY[4] if t<0.4 else (EN[4] if t<0.7 else EN[3]))
            for dx in range(-(wdt//2),wdt-(wdt//2)):
                cv.put(int(x0)+dx,int(y0)+j,col,glow=True)

    # ── 배·허리띠·앞치마 장갑 ──
    abd=poly([T(29.6,25.6),T(37.0,25.6),T(36.4,30.8),T(30.2,30.8)]); abm=mpart(abd,'vm',2,grad=0.8,seed=80)
    for y in (26.9,28.2,29.5):
        fline(T(30.0,y),T(36.6,y),VM[5] if y!=28.2 else VM[1],only=abm)
    fline(T(33.3,25.8),T(33.3,30.6),VM[1],only=abm)
    belt=poly([T(28.0,30.4),T(38.8,30.4),T(38.6,32.6),T(28.2,32.6)]); beltm=mpart(belt,'ar',4,grad=1.4,seed=81,origin=BO,n=1,void=0.0)
    fline(T(28.4,30.8),T(38.4,30.8),AR[6],only=beltm)
    gem=ell(*T(33.4,31.5),1.0,0.8)
    for q in gem: cv.put(q[0],q[1],EY[4] if (q[1]%3) else EY[3],glow=True)
    sway=P.get('sway',0.0)*0.4
    for (pts,base_,sd) in (([(25.8,32.0),(29.4,32.2),(28.8+sway,37.6),(25.0+sway,36.6)],3,82),
                           ([(37.8,32.2),(41.2,32.0),(42.0+sway,36.6),(38.4+sway,37.6)],4,83),
                           ([(29.6,32.2),(33.0,32.2),(32.6+sway,38.8),(30.0+sway,38.0)],4,84),
                           ([(33.8,32.2),(37.4,32.2),(37.0+sway,38.0),(34.2+sway,38.8)],5,85)):
        mm=mpart(poly([T(*q) for q in pts]),'ar',base_,grad=1.8,seed=sd,origin=BO,n=1)
        p0,p1=T(*pts[0]),T(*pts[1])
        fline((p0[0]+0.4,p0[1]+1.0),(p1[0]-0.4,p1[1]+1.0),AR[2],only=mm)
    fline(T(31.2,35.2),T(32.0,35.2),EN[3],True); fline(T(35.0,35.2),T(35.8,35.2),EN[3],True)

    # ── 가슴 (흡기구 둘 + 요그제바의 눈) ──
    collar=poly([T(29.0,14.6),T(37.8,14.2),T(38.6,16.6),T(28.4,17.0)]); mpart(collar,'vm',3,grad=1.0,seed=88)
    frame=poly([T(25.4,16.2),T(41.6,15.8),T(41.2,21.2),T(38.8,26.2),T(28.0,26.4),T(25.8,21.4)]); mpart(frame,'vm',3,grad=1.2,seed=89)
    chest=poly([T(25.8,16.4),T(41.2,16.0),T(40.8,21.0),T(38.4,25.8),T(28.4,26.0),T(26.2,21.2)])
    chm=mpart(chest,'ar',5,grad=2.0,seed=90,origin=BO,n=3,void=0.12)
    fline(T(26.4,16.8),T(40.8,16.4),AR[7],only=chm)
    fline(T(26.8,17.6),T(40.4,17.2),AR[5],only=chm)
    for (vp,sd) in (([(26.8,21.4),(30.6,21.8),(30.2,25.0),(28.4,25.2)],91),([(36.4,21.8),(40.4,21.2),(38.8,25.0),(36.8,25.0)],92)):
        vt=poly([T(*q) for q in vp]); vm_=mpart(vt,'vm',1,grad=0.6,seed=sd,sep=False)
        x0=min(q[0] for q in vp); x1=max(q[0] for q in vp)
        for k,y in enumerate((22.3,23.2,24.1)):
            fline(T(x0+0.4,y),T(x1-0.4,y-0.1),AR[3] if k!=1 else AR[4],only=vm_)
    rivet(T(27.0,18.4),chm); rivet(T(40.2,18.2),chm)
    hexp=poly([T(30.2,20.4),T(31.5,17.9),T(35.1,17.9),T(36.4,20.4),T(35.1,22.9),T(31.5,22.9)]); mpart(hexp,'vm',2,grad=0.6,seed=93,sep=False)
    low=poly([T(31.4,23.2),T(35.2,23.2),T(34.4,25.6),T(32.2,25.6)]); mpart(low,'ar',4,grad=1.0,seed=94)
    ec=T(33.3,20.4)
    for q in ell(ec[0],ec[1],2.8,2.0): cv.put(q[0],q[1],(58,10,24))
    for (a0,a1) in (((-2.6,-0.5),(-1.7,-0.2)),((2.5,0.5),(1.6,0.3)),((-2.3,0.9),(-1.5,0.5)),((0.5,-1.8),(0.3,-1.4)),((2.2,-0.8),(1.6,-0.5))):
        fline((ec[0]+a0[0],ec[1]+a0[1]),(ec[0]+a1[0],ec[1]+a1[1]),(130,22,34))
    lk_=P.get('look',0)
    icx,icy=ec[0]+lk_*0.7,ec[1]
    for q in ell(icx,icy,1.8,1.6):
        d=math.hypot((q[0]+0.5)/S-icx,(q[1]+0.5)/S-icy)
        col=EY[min(5,1+eye)] if d<0.85 else EY[max(0,min(5,eye))]
        if d>1.4: col=EY[max(0,min(5,eye)-1)]
        cv.put(q[0],q[1],col,glow=eye>=2)
    if eye>0:
        px_=hp(icx)
        for yy in range(hp(icy-1.2),hp(icy+0.9)):
            cv.put(px_,yy,(14,2,6))
            if hp(icy-0.6)<=yy<=hp(icy+0.3): cv.put(px_-1,yy,(30,4,10)); cv.put(px_+1,yy,(30,4,10))
        for (dx,dy) in ((0,0),(1,0),(0,1)):
            cv.put(hp(icx-0.8)+dx,hp(icy-0.8)+dy,EY[5] if eye>=3 else EY[4],glow=True)
        cv.put(hp(icx+0.7),hp(icy+0.5),EY[4],glow=True)
    for (dx,dy) in P.get('eyecrack',[]):
        fline((ec[0]+dx*0.5,ec[1]+dy*0.5),(ec[0]+dx,ec[1]+dy),WHITE,True)

    # ── 머리: 작은 투구 + 높은 V자 뿔 + 이마 감지기 + 눈가리개 ──
    hx,hy=P.get('hdx',0),P.get('hdy',0)
    hta=P.get('ht',0.0)
    def hT(x,y):
        px0,py0=33.4,15.2
        dx,dy=(x-px0)*1.18,(y-py0)*1.18
        c_,s_=math.cos(hta),math.sin(hta)
        return T(px0+dx*c_-dy*s_+hx, py0+dx*s_+dy*c_+hy)
    HO=(hT(33.4,10.5)[0]-33.4,hT(33.4,10.5)[1]-10.5)
    neck=poly([hT(31.4,13.6),hT(35.4,13.6),hT(35.0,16.6),hT(31.8,16.6)]); nm=mpart(neck,'vm',1,grad=0.4,seed=95)
    fline(hT(31.6,14.6),hT(35.0,14.6),VM[3],only=nm); fline(hT(31.8,15.6),hT(34.8,15.6),VM[3],only=nm)
    ear=ell(*hT(30.3,11.4),1.2,1.4); mpart(ear,'vm',3,grad=0.8,seed=99,sep=False)
    helm=poly([hT(30.2,8.0),hT(36.4,7.4),hT(37.8,9.6),hT(37.6,12.6),hT(35.4,14.4),hT(31.0,14.0),hT(29.8,11.2)])
    hm=mpart(helm,'ar',6,grad=2.0,seed=96,origin=HO,ang=hta,n=1,void=0.0)
    fline(hT(30.6,8.6),hT(36.0,8.0),AR[7],only=hm)
    mask=poly([hT(33.6,10.6),hT(38.0,10.3),hT(37.6,12.4),hT(35.4,13.6),hT(33.4,12.8)]); mpart(mask,'vm',3,grad=0.8,seed=97)
    chin=poly([hT(34.8,13.0),hT(37.6,12.6),hT(36.8,14.2),hT(35.2,14.8)]); mpart(chin,'ar',4,grad=1.0,seed=98,sep=False)
    for k in range(3):
        fline(hT(34.0+k*0.6,12.5),hT(34.2+k*0.6,13.3),VM[0])
    vis=P.get('visor',2)
    n_=int(10*S)
    for k in range(n_+1):
        t=k/float(n_)
        q=hT(33.8+(38.0-33.8)*t,11.3)
        col=(WHITE if vis>=4 else CY[min(5,1+vis)]) if t>=0.3 else CY[max(0,vis)]
        cv.put(hp(q[0]),hp(q[1]),col,glow=vis>0)
        q2=hT(33.8+(38.0-33.8)*t,11.75)
        if t>0.15: cv.put(hp(q2[0]),hp(q2[1]),CY[max(0,min(5,vis))] if vis>0 else VM[1],glow=vis>1)
    fh=poly([hT(32.0,7.2),hT(35.6,6.8),hT(35.8,8.6),hT(32.4,8.9)]); mpart(fh,'ar',6,grad=1.0,seed=100)
    # 머리 장식: 기계 V자 뿔 대신, 투구에서 뒤로 비스듬히 자라난 차원 수정 셋 (길이·각이 제각각)
    for (b0,b1,mid,tip,base_,sd) in (((31.0,8.7),(32.4,8.1),(28.6,6.0),(26.8,4.4),2,104),
                                      ((32.4,8.0),(34.2,7.6),(30.6,4.4),(29.0,0.9),3,102),
                                      ((34.4,7.7),(35.6,8.1),(36.2,5.4),(36.0,3.2),2,103)):
        cm=mpart(poly([hT(*b0),hT(*mid),hT(*tip),hT(mid[0]+1.1,mid[1]+0.5),hT(*b1)]),'en',base_,grad=1.6,seed=sd,sep=False)
        fline(hT(*b0),hT(*mid),EN[5],True,only=cm); fline(hT(*mid),hT(*tip),WHITE,True,only=cm)
        fline(hT((b0[0]+b1[0])/2,(b0[1]+b1[1])/2+0.2),hT(mid[0]+0.5,mid[1]+0.3),EN[1],only=cm)
        pip(hT(*tip),EN[5],True,1)
    pip(hT(33.9,7.9),EY[4],True,2); fput(hT(33.6,7.6),EY[5],True)
    fput(hT(30.3,11.4),EN[4],True); fput(hT(30.3,12.0),EN[3],True)
    ANCH['head']=hT(33.2,6.8)

    # ── 앞 팔 + 어깨 장갑 ──
    def pauldron():
        pf=poly([T(38.2,13.6),T(47.0,12.6),T(50.8,15.0),T(50.6,19.8),T(48.4,23.4),T(41.8,22.6),T(38.0,18.6)])
        pfm=mpart(pf,'ar',5,grad=2.0,seed=106,origin=BO,n=2,void=0.14)
        pfu=poly([T(41.8,22.6),T(48.4,23.4),T(47.6,24.6),T(41.6,23.8)]); mpart(pfu,'vm',2,grad=0.4,seed=108,sep=False)
        spf=poly([T(44.0,13.0),T(50.4,7.8),T(48.6,13.4)]); mpart(spf,'ar',5,grad=1.4,seed=107)
        fline(T(38.8,14.0),T(47.0,13.0),AR[7],only=pfm)
        fline(T(38.8,17.6),T(50.2,17.0),AR[3],only=pfm)
        for k in range(3): fline(T(46.6+k*1.2,18.6),T(46.4+k*1.2,21.6),VM[1],only=pfm)
        rivet(T(40.2,15.4),pfm); rivet(T(47.4,14.6),pfm); rivet(T(41.0,21.2),pfm)
        fline(T(41.6,19.6),T(44.6,19.4),EN[3],True); fput(T(44.9,19.4),EN[5],True)
    if P.get('arm_up'): pauldron()
    behind=P.get('blade_behind',False)
    if behind and not P.get('blade_back'): blade()
    ua2=capsule(S2[0],S2[1],E2[0],E2[1],2.0,1.8); mpart(ua2,'vm',3,grad=1.2,seed=110)
    fang=math.atan2(H2[1]-E2[1],H2[0]-E2[0])
    fa2=capsule(E2[0],E2[1],H2[0],H2[1],2.3,2.9); fa2m=mpart(fa2,'ar',5,grad=1.6,seed=111,origin=E2,ang=fang,n=1)
    pa=fang+math.pi/2
    for tt in (0.4,0.75):
        m_=(E2[0]+(H2[0]-E2[0])*tt,E2[1]+(H2[1]-E2[1])*tt)
        fline((m_[0]-math.cos(pa)*2.6,m_[1]-math.sin(pa)*2.6),(m_[0]+math.cos(pa)*2.6,m_[1]+math.sin(pa)*2.6),AR[2],only=fa2m)
    mid=((E2[0]+H2[0])/2+math.cos(pa)*1.4,(E2[1]+H2[1])/2+math.sin(pa)*1.4)
    pip(mid,EN[3],True,2)
    ej2=ell(E2[0],E2[1],1.6,1.5); mpart(ej2,'vm',3,grad=0.6,seed=112,sep=False)
    fput((E2[0]-0.6,E2[1]-0.7),AR[6])
    fist=ell(H2[0],H2[1],2.0,1.9); mpart(fist,'vm',3,grad=1.0,seed=113)
    for k in range(4): fput((H2[0]-1.0+k*0.66,H2[1]-1.0),VM[6])
    ANCH['hand_f']=(H2[0]-math.cos(fang)*1.2,H2[1]-math.sin(fang)*1.2-1.2)
    if not behind and not P.get('blade_back'): blade()
    ch=P.get('charge',0)
    if ch:
        mz2=(H2[0]+math.cos(fang)*2.4,H2[1]+math.sin(fang)*2.4)
        pip(mz2,WHITE if ch>=2 else EN[4],True,2)
        rr_=(1.2+ch*1.1)*S
        cv.xf=XF
        for k in range(40):
            a=k/40*2*math.pi+ch*0.4
            q=(int(math.floor(mz2[0]*S+rr_*math.cos(a)+0.5)),int(math.floor(mz2[1]*S+rr_*0.9*math.sin(a)+0.5)))
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=(EN[4] if k%2 else CY[4])+(230,); cv.glow.add(f)
    if not P.get('arm_up'): pauldron()

    for k in range(len(SH)): shard(k,True)

    rl=T(27.6,14.6); rr2=T(39.4,13.8)
    roots=(XF((rl[0]*S,rl[1]*S)),XF((rr2[0]*S,rr2[1]*S)))
    hcp=T(33.4+P.get('hdx',0),10.6+P.get('hdy',0))
    hcx=XF((hcp[0]*S,hcp[1]*S)); hc=(hcx[0]/S,hcx[1]/S)
    anch_final={k:XF((v[0]*S,v[1]*S)) for k,v in ANCH.items()}
    cv.xf=None
    for (x,y,c,g) in P.get('fxh',[]): cv.put(x,y,c,glow=g)
    fast_spill(cv,1.6*S,0.2,EN[3])
    body=cv.img()
    layer=eng.OImg()
    draw_halo(layer,hc,P)
    draw_wings(layer,roots,P)
    if not P.get('nofins'): wing_aura(layer,P)
    layer.alpha_composite(body)
    im=layer
    draw_strings(im,anch_final,P)
    for (x,y,c,a) in P.get('afxh',[]):
        if eng.OImg.X0<=x<eng.OImg.X1 and eng.OImg.Y0<=y<eng.OImg.Y1 and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

if __name__=='__main__':
    import time
    t=time.time()
    im=draw(dict(ph=0.0,eye=3,thrust=1,halo=0.1,fins=0.0,sa=1.25,blade=22))
    print(time.time()-t)
    preview(im,3,(36,30,48,255)).save('k5.png')
