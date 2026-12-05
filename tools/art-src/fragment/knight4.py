# 요그제바 분체 기사 · 128x128 정밀 도트판 (게임 안 크기는 64x64 그대로, 그림 단위만 절반으로 세밀하게)
#  - 자세·좌표는 64 기준(논리 좌표)으로 그대로 쓰고, 모양은 2배 해상도에서 찍음
#  - 2배 해상도에서만 생기는 잔디테일: 1px 이음선·리벳·통풍구·날개 잎맥·시계 고리 안쪽 고리·시침·
#    눈의 홍채 고리와 실핏줄·가는 줄(마리오네트)·고정 고리·가늘게 끝이 모이는 분사 불꽃
import eng
from eng import R, OUT, Cv, preview
import math, random
from PIL import Image

S=2
W=H=64
WS,HS=W*S,H*S

R['vm']=[(10,6,20),(20,12,34),(30,20,50),(44,30,70),(60,42,94),(80,58,122),(104,80,152),(134,110,184),(170,150,214)]
R['ar']=[(42,38,64),(66,60,96),(96,90,132),(132,126,170),(170,166,204),(204,202,230),(230,230,246),(248,248,255)]
R['sv']=[(40,38,56),(66,64,88),(98,98,124),(138,138,166),(180,182,206),(222,226,242),(248,250,255)]
R['en']=[(40,12,78),(76,28,146),(120,56,212),(168,104,255),(214,160,255),(246,226,255)]
R['cy']=[(14,50,76),(28,96,136),(56,156,198),(106,212,240),(168,240,255),(230,252,255)]
R['ey']=[(56,6,10),(112,18,16),(178,40,22),(232,92,32),(255,168,68),(255,236,168)]
VM,AR,SV,EN,CY,EY=R['vm'],R['ar'],R['sv'],R['en'],R['cy'],R['ey']
WHITE=(250,248,255)
SHADOW=(10,6,20)

# ── 논리 좌표 → 2배 해상도 모양 ──
def capsule(x0,y0,x1,y1,r0,r1=None):
    return eng.capsule(x0*S,y0*S,x1*S,y1*S,r0*S,(r0 if r1 is None else r1)*S)
def ell(cx,cy,rx,ry): return eng.ell(cx*S,cy*S,rx*S,ry*S)
def poly(pts): return eng.poly([(x*S,y*S) for (x,y) in pts])

# 베벨 음영을 2배 해상도에 맞춤: 테두리 밝기·그늘 폭을 64판과 같은 굵기(2px)로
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
        tone=int(math.floor(v))
        tone=max(0,min(len(ramp)-1,tone))
        c=ramp[tone]
        if sep:
            for q in ((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1)):
                if q not in mask and q in s.px and s.mat.get(q)!=pid:
                    c=ramp[max(0,min(tone,base)-2)]; break
        s.px[p]=c; s.mat[p]=pid
        s.glow.discard(p)
    return mask
Cv.part=_part_s

def fin_mask(c,a,L,w,back=0.55):
    ca,sa=math.cos(a),math.sin(a); cp,sp=math.cos(a+math.pi/2),math.sin(a+math.pi/2)
    return poly([(c[0]+ca*L*0.6,c[1]+sa*L*0.6),(c[0]+cp*w,c[1]+sp*w),(c[0]-ca*L*0.4,c[1]-sa*L*0.4),(c[0]-cp*w*back,c[1]-sp*w*back)])

def hp(v): return int(math.floor(v*S+0.5))

def fast_spill(cv,radius,amt,col):
    """빛 번짐 (가까운 빛 점까지 거리로)"""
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

STRINGS=('head','hand_f','hand_b','knee_f','knee_b')

def blend(im,x,y,c,a,over=0.38):
    if not (0<=x<WS and 0<=y<HS) or a<=0: return
    o=im.getpixel((x,y))
    if o[3]==0:
        im.putpixel((x,y),c+(int(min(255,a)),)); return
    k=min(1.0,a/255.0)*over
    im.putpixel((x,y),(int(o[0]*(1-k)+c[0]*k),int(o[1]*(1-k)+c[1]*k),int(o[2]*(1-k)+c[2]*k),max(o[3],int(min(255,a)))))

def draw_strings(im,A,P):
    """마리오네트 줄 (2배 해상도에서 1px): 위쪽 줄 묶음 → 머리·두 손목·두 무릎. 위로 갈수록 옅어짐"""
    base=P.get('str',95)*1.5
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
                for (dx,dy) in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2),(1,1),(-1,-1)):
                    blend(im,bx_+dx,by_+dy,WHITE if abs(dx)+abs(dy)<=1 else EN[4],235,over=0.9)
            # 고정점에 남은 짧은 꼬리 (늘어져 흔들림)
            for k in range(7):
                blend(im,int(math.floor(ax+0.5+(k*0.35 if n%2 else -k*0.35))),int(math.floor(ay+0.5))-k+(2 if s>0.5 else 0),EN[3],int(base*1.3),over=0.7)
            continue
        L=max(1,int(ay))
        c=(196,150,255) if hi<0.5 else (230,200,255)
        for y in range(0,L+1):
            t=y/float(L); x=tx+(ax-tx)*t
            a=(base+hi*70)*min(1.0,y/(12.0*S))
            blend(im,int(math.floor(x+0.5)),y,c,min(235,a))
        # 줄을 타고 흐르는 반짝임 (2px)
        for k in range(2):
            t=(ph+n*0.23+k*0.5)%1.0
            y=int(L*(0.25+0.75*t)); x=tx+(ax-tx)*(y/float(L))
            for dy in (0,1):
                blend(im,int(math.floor(x+0.5)),y+dy,EN[5] if hi<0.5 else WHITE,min(255,(base+60+hi*120)*min(1.0,y/(16.0*S))))
        # 고정 고리 (작은 고리 + 매듭)
        cx_,cy_=int(math.floor(ax+0.5)),int(math.floor(ay+0.5))
        ring_a=170+int(min(1,hi)*80)
        for (dx,dy) in ((-1,0),(1,0),(0,-1),(0,1)):
            blend(im,cx_+dx,cy_+dy,EN[4],ring_a,over=0.8)
        blend(im,cx_,cy_,(40,20,70),200,over=0.8)

def draw(P):
    cv=Cv(WS,HS)
    by=P.get('by',0); bx=P.get('bx',0)
    lean=P.get('lean',0.0); swing=P.get('swing',0.0)
    eye=P.get('eye',2); thrust=P.get('thrust',1); ph=P.get('ph',0.0)
    def XF(p):
        x,y=p
        return (int(math.floor(x+lean*(52*S-y)*0.28+swing*(y+24*S)*0.28+0.5)), int(math.floor(y+0.5)))
    cv.xf=XF
    T=lambda x,y:(x+bx,y+by)
    ANCH={}
    def dot(p,c,g=False):
        """논리 1칸짜리 강조점 (2x2)"""
        x0,y0=hp(p[0]-0.5),hp(p[1]-0.5)
        for dy in range(S):
            for dx in range(S): cv.put(x0+dx,y0+dy,c,glow=g)
    def fput(p,c,g=False):
        """2배 해상도 1px"""
        cv.put(hp(p[0]),hp(p[1]),c,glow=g)
    def fline(p0,p1,c,g=False,only=None):
        x0,y0,x1,y1=p0[0]*S,p0[1]*S,p1[0]*S,p1[1]*S
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for i in range(n+1):
            t=i/max(1,n)
            q=(int(math.floor(x0+(x1-x0)*t+0.5)),int(math.floor(y0+(y1-y0)*t+0.5)))
            if only is not None and q not in only: continue
            cv.put(q[0],q[1],c,glow=g)
    def hline(x0,x1,y,c,g=False,only=None): fline((x0,y),(x1,y),c,g,only)
    def rivet(p,on=None):
        q=(hp(p[0]),hp(p[1]))
        if on is not None and q not in on: return
        cv.put(q[0],q[1],VM[2]); cv.put(q[0]-1,q[1]-1,AR[6])

    # ── 땅 그림자 ──
    if not P.get('noshadow'):
        cv.xf=None
        for q in ell(33+bx*0.6,59.6,9.5+P.get('shadow_w',0)-max(0,-by)*0.5,1.5):
            if 0<=q[0]<WS and 0<=q[1]<HS: cv.px[q]=SHADOW+(100,)
        cv.xf=XF

    # ── 시계 고리 (머리 뒤): 바깥 고리 + 안쪽 가는 고리 + 눈금 12 + 분침·시침 ──
    hc=T(33+P.get('hdx',0),11+P.get('hdy',0))
    hr=P.get('halo_r',9.6); hpz=P.get('halo',0.0); hb=P.get('halo_b',1)
    if not P.get('nohalo'):
        cx,cy=hc[0]*S,hc[1]*S; RR=hr*S
        for y in range(int(cy-RR-6),int(cy+RR+7)):
            for x in range(int(cx-RR-6),int(cx+RR+7)):
                d=math.hypot(x+0.5-cx,y+0.5-cy)
                a=math.atan2(y+0.5-cy,x+0.5-cx)+hpz*2*math.pi
                if abs(d-RR)<=0.75:
                    if math.sin(6*a)>-0.55:
                        f=cv.fin((x,y))
                        if cv.inb(f) and f not in cv.px: cv.px[f]=(EN[2+hb] if y<cy else EN[1+hb])+(205,)
                elif abs(d-(RR-2.6))<=0.5:
                    if math.sin(12*a+1.0)>-0.2:
                        f=cv.fin((x,y))
                        if cv.inb(f) and f not in cv.px: cv.px[f]=EN[1+hb]+(120,)
        for i in range(12):
            a=i/12*2*math.pi-math.pi/2+hpz*2*math.pi*0.25
            if i%3==0:
                for rr_ in (RR+1.6,RR+2.6,RR+3.6):
                    cv.put(int(math.floor(cx+rr_*math.cos(a))),int(math.floor(cy+rr_*math.sin(a))),EN[4],glow=True)
            else:
                for rr_ in (RR+1.6,RR+2.4):
                    cv.put(int(math.floor(cx+rr_*math.cos(a))),int(math.floor(cy+rr_*math.sin(a))),EN[3],glow=True)
        a=hpz*2*math.pi-math.pi/2
        t=RR*0.5
        while t<RR-2.4:
            cv.put(int(math.floor(cx+t*math.cos(a))),int(math.floor(cy+t*math.sin(a))),EN[4],glow=True); t+=0.5
        a2=hpz*2*math.pi/12*3-math.pi/2+0.9
        t=RR*0.5
        while t<RR*0.78:
            cv.put(int(math.floor(cx+t*math.cos(a2))),int(math.floor(cy+t*math.sin(a2))),EN[3],glow=True); t+=0.5

    # ── 등 뒤 시공 날개 넷 (요그제바의 힘의 가지) ──
    fp=P.get('fins',0.0); fs=P.get('fin_spread',0.0)
    for n,(fcx,fcy,a,L,wd) in enumerate(() if P.get('nofins') else ((17.5,9,-2.35,15,2.6),(48.5,8,-0.80,15,2.6),(15.5,25,2.70,11,2.1),(51,23.5,0.42,11,2.1))):
        bob=1.0*math.sin(2*math.pi*fp+n*1.7)
        sgn=-1 if fcx<33 else 1
        up=1 if n<2 else -1
        c=T(fcx+sgn*fs*1.6,fcy+bob-up*fs*0.8+P.get('fin_drop',0)*(1.0+0.4*n))
        aa=a+sgn*up*fs*0.10
        m=fin_mask(c,aa,L,wd)
        mm=cv.part(m,'vm',3 if n<2 else 2,grad=1.2,seed=40+n)
        ca,sa_=math.cos(aa),math.sin(aa)
        # 가운데 빛줄 + 잎맥
        t=-L*0.3
        while t<L*0.5:
            q=(c[0]+ca*t,c[1]+sa_*t)
            hq=(hp(q[0]),hp(q[1])); f=cv.fin(hq)
            if f in cv.px: cv.put(hq[0],hq[1],EN[3] if (int(t*2)+n)%9 else EN[5],glow=True)
            t+=0.5
        for k,tt in enumerate((-0.15,0.1,0.32)):
            o=(c[0]+ca*L*tt,c[1]+sa_*L*tt)
            for side in (1,-1):
                pa=aa+side*0.9
                for j in range(1,int(wd*S*0.8)):
                    q=(hp(o[0])+int(math.cos(pa)*j*0.9+0.5*side),hp(o[1])+int(math.sin(pa)*j*0.9))
                    f=cv.fin(q)
                    if f in cv.px and f in mm: cv.put(q[0],q[1],EN[2],glow=False)
        tip=(c[0]+ca*L*0.55,c[1]+sa_*L*0.55)
        dot(tip,CY[4],True)

    # ── 칼 (에너지 검) ──
    S2=T(42.6,19.2); E2=T(*P.get('E2',(45.2,26.2))); H2=T(*P.get('H2',(46.4,32.4)))
    sa=P.get('sa',1.08); bl=P.get('blade',22)
    def blade():
        if bl<=0: return
        tip=(H2[0]+math.cos(sa)*bl,H2[1]+math.sin(sa)*bl)
        bm=capsule(H2[0],H2[1],tip[0],tip[1],1.6,0.4)
        cv.xf=XF
        glow=set()
        for (x,y) in bm:
            for dx in range(-2,3):
                for dy in range(-2,3):
                    if dx*dx+dy*dy<=5: glow.add((x+dx,y+dy))
        for q in glow-bm:
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=EN[2]+(120,)
        hx,hy=H2[0]*S,H2[1]*S; blS=bl*S
        for q in bm:
            t=((q[0]+0.5-hx)*math.cos(sa)+(q[1]+0.5-hy)*math.sin(sa))/blS
            d=abs(-(q[0]+0.5-hx)*math.sin(sa)+(q[1]+0.5-hy)*math.cos(sa))
            col=WHITE if d<0.5*S else (EN[5] if d<0.95*S else (EN[4] if d<1.25*S else EN[3]))
            if t>0.88: col=EN[4] if d<0.8*S else EN[3]
            # 칼날을 따라 흐르는 시공 무늬
            if 0.15<t<0.85 and d>=0.95*S and int(t*40+ph*8)%5==0: col=CY[4]
            cv.put(q[0],q[1],col,glow=True)
        pa=sa+math.pi/2
        g0=(H2[0]+math.cos(sa)*1.4,H2[1]+math.sin(sa)*1.4)
        g=capsule(g0[0]+math.cos(pa)*2.8,g0[1]+math.sin(pa)*2.8,g0[0]-math.cos(pa)*2.8,g0[1]-math.sin(pa)*2.8,0.8,0.8)
        cv.part(g,'ar',5,grad=1.0,sep=False,seed=101)
        dot(g0,EY[4],True)
        for side in (1,-1):
            fput((g0[0]+math.cos(pa)*2.4*side,g0[1]+math.sin(pa)*2.4*side),EN[4],True)
        pm=(H2[0]-math.cos(sa)*2.2,H2[1]-math.sin(sa)*2.2)
        dot(pm,AR[5])
    if P.get('blade_back'): blade()

    # ── 뒤쪽 팔: 팔뚝 포신 ──
    S1=T(23.5,19.5); E1=T(*P.get('E1',(21.2,26.5))); H1=T(*P.get('H1',(22.2,32.6)))
    ua=capsule(S1[0],S1[1],E1[0],E1[1],1.9,1.7); cv.part(ua,'vm',2,grad=1.0,seed=51)
    ang=math.atan2(H1[1]-E1[1],H1[0]-E1[0])
    fa=capsule(E1[0],E1[1],H1[0],H1[1],2.4,2.6); fam=cv.part(fa,'ar',3,grad=1.2,seed=52)
    # 팔뚝 마디 이음선
    for tt in (0.35,0.7):
        m_=(E1[0]+(H1[0]-E1[0])*tt,E1[1]+(H1[1]-E1[1])*tt)
        pa=ang+math.pi/2
        fline((m_[0]-math.cos(pa)*2.6,m_[1]-math.sin(pa)*2.6),(m_[0]+math.cos(pa)*2.6,m_[1]+math.sin(pa)*2.6),AR[1],only=None)
    ej1=ell(E1[0],E1[1],1.5,1.4); cv.part(ej1,'vm',2,grad=0.5,seed=58,sep=False)
    fput((E1[0]-0.6,E1[1]-0.7),AR[4]); fput((E1[0]-0.4,E1[1]-0.7),AR[5])
    ANCH['hand_b']=(H1[0]-math.cos(ang)*0.8,H1[1]-math.sin(ang)*0.8-1.0)
    mz=(H1[0]+math.cos(ang)*3.2,H1[1]+math.sin(ang)*3.2)
    barrel=capsule(H1[0]-math.cos(ang)*0.5,H1[1]-math.sin(ang)*0.5,mz[0],mz[1],1.3,1.3); cv.part(barrel,'vm',2,grad=0.6,seed=54)
    mc=P.get('muzzle',1)
    dot(mz,EN[min(5,2+mc)] if mc<4 else WHITE,True)
    for tt in (0.25,0.5,0.75):
        q=(E1[0]+(H1[0]-E1[0])*tt+math.sin(ang)*1.8, E1[1]+(H1[1]-E1[1])*tt-math.cos(ang)*1.8)
        fput(q,CY[3] if mc<3 else CY[5],True); fput((q[0]+0.5,q[1]),CY[2],True)

    # ── 뒤쪽 어깨 받이 ──
    pb=poly([T(17.2,15.8),T(25.6,14.6),T(27.2,19.6),T(22.6,23.2),T(17,20.6)]); pbm=cv.part(pb,'ar',3,grad=1.8,seed=55)
    pbu=poly([T(18,20.2),T(22.6,22.6),T(26.4,19.6),T(26.8,21),T(22.6,24.2),T(17.6,21.6)]); cv.part(pbu,'vm',2,grad=0.6,seed=57,sep=False)
    sp_=poly([T(18.4,16.2),T(15.2,11.4),T(21.4,15.4)]); cv.part(sp_,'ar',4,grad=1.4,seed=56)
    fline(T(18.0,17.6),T(25.8,16.4),AR[1])
    rivet(T(19.2,19.2)); rivet(T(24.6,18.0))
    dot(T(21,19.4),EN[3],True); fput(T(22.2,19.4),EN[4],True); fput(T(22.7,19.4),EN[4],True)

    # ── 다리 ──
    def leg(hip,knee,ank,b,seed,front,toe_a=0.0):
        def rf(pts):
            c_,s_=math.cos(toe_a),math.sin(toe_a)
            return [(ank[0]+(x-ank[0])*c_-(y-ank[1])*s_, ank[1]+(x-ank[0])*s_+(y-ank[1])*c_) for (x,y) in pts]
        th=capsule(hip[0],hip[1],knee[0],knee[1],2.0,1.6); cv.part(th,'vm',b,grad=1.0,seed=seed)
        tp=poly([(hip[0]+0.2,hip[1]+0.8),(hip[0]+2.2,hip[1]+1.2),(knee[0]+1.8,knee[1]-2.0),(knee[0]+0.2,knee[1]-2.2)])
        cv.part(tp,'ar',b+1,grad=1.4,seed=seed+5,sep=False)
        kj=ell(knee[0]+0.2,knee[1],1.7,1.5); cv.part(kj,'vm',1,grad=0.3,seed=seed+7,sep=False)
        sh=poly([(knee[0]-1.6,knee[1]+0.8),(knee[0]+2.2,knee[1]+0.6),(knee[0]+2.5,knee[1]+3.0),(ank[0]+1.6,ank[1]-0.4),(ank[0]-1.3,ank[1]-0.2)])
        shm=cv.part(sh,'ar',b+2,grad=1.8,seed=seed+1)
        # 정강이 판 이음선 · 통풍구 · 빛줄
        my=knee[1]+(ank[1]-knee[1])*0.55; mx=knee[0]+(ank[0]-knee[0])*0.55
        fline((mx-1.4,my),(mx+1.9,my-0.2),AR[2],only=None)
        for k in range(3):
            fput((mx+0.2+k*0.5,my+1.2),VM[2])
        for tt in (0.3,0.62):
            q=(knee[0]+(ank[0]-knee[0])*tt+0.8,knee[1]+(ank[1]-knee[1])*tt)
            fput(q,EN[3],True); fput((q[0],q[1]+0.5),EN[4],True)
        kn=poly([(knee[0]-1.6,knee[1]-1.6),(knee[0]+2.0,knee[1]-1.8),(knee[0]+4.6,knee[1]+0.6),(knee[0]+1.4,knee[1]+2.0),(knee[0]-1.4,knee[1]+1.2)])
        cv.part(kn,'ar',b+3,grad=1.6,seed=seed+3)
        rivet((knee[0]+0.4,knee[1]-0.2))
        ft=poly(rf([(ank[0]-2.0,ank[1]-0.6),(ank[0]+2.0,ank[1]-0.8),(ank[0]+5.2,ank[1]+1.4),(ank[0]+2.2,ank[1]+2.4),(ank[0]-2.2,ank[1]+2.0)]))
        cv.part(ft,'vm',b+1,grad=1.0,seed=seed+4)
        toe=poly(rf([(ank[0]+1.6,ank[1]-0.4),(ank[0]+5.2,ank[1]+1.4),(ank[0]+2.6,ank[1]+1.0)])); cv.part(toe,'ar',b+2,grad=1.0,seed=seed+6,sep=False)
        bj=ell(knee[0]-1.5,knee[1]+0.4,1.3,1.2); cv.part(bj,'vm',2,grad=0.5,seed=seed+8,sep=False)
        fput((knee[0]-2.0,knee[1]-0.2),AR[4]); fput((knee[0]-1.6,knee[1]-0.2),AR[5])
        ANCH['knee_b' if not front else 'knee_f']=(knee[0]+0.6,knee[1]-1.6)
        return ank
    kb=P.get('knee',0)
    lk=P.get('lk',(0,0)); rk=P.get('rk',(0,0)); la=P.get('la',(0,0)); ra=P.get('ra',(0,0))
    a_back=leg(T(30,33.6),T(29+lk[0],42+lk[1]+kb),T(28+la[0],50+la[1]+kb*0.4),2,60,False,P.get('toe_b',0.0))
    a_front=leg(T(36,33.6),T(37.8+rk[0],41.5+rk[1]+kb),T(38.6+ra[0],49.4+ra[1]+kb*0.4),3,70,True,P.get('toe_f',0.0))
    # 발밑 분사: 끝으로 갈수록 가늘어짐
    for (a,k) in ((a_back,0),(a_front,1)):
        n=thrust+(1 if (k+int(ph*8))%2 else 0)
        if n<=0: continue
        Lf=(n+1)*S+1
        x0=(a[0]+0.5)*S; y0=(a[1]+2.6)*S
        for j in range(Lf):
            t=j/float(Lf)
            wdt=max(1,int(round((1-t)*1.6*S)))
            col=WHITE if t<0.18 else (CY[4] if t<0.42 else (EN[4] if t<0.7 else EN[3]))
            for dx in range(-(wdt//2),wdt-(wdt//2)):
                cv.put(int(x0)+dx,int(y0)+j,col,glow=True)

    # ── 허리·도련 ──
    abd=poly([T(29.4,26.2),T(37,26.2),T(36.2,31.2),T(30.2,31.2)]); cv.part(abd,'vm',2,grad=0.8,seed=80)
    for y in (27.4,28.6,29.8):
        hline(T(30.0,0)[0],T(36.2,0)[0],T(0,y)[1],AR[3] if y!=28.6 else VM[1])
    belt=poly([T(28,30.8),T(38.6,30.8),T(38.4,33),T(28.2,33)]); beltm=cv.part(belt,'ar',4,grad=1.4,seed=81)
    hline(T(28.4,0)[0],T(38.2,0)[0],T(0,31.2)[1],AR[6])
    dot(T(33,31.8),EY[3],True); dot(T(34,31.8),EY[4],True)
    rivet(T(29.4,32.0)); rivet(T(37.4,32.0))
    sway=P.get('sway',0.0)
    rib=poly([T(31.8,32.8),T(34.4,32.8),T(35.4+sway,41),T(33.4+sway*1.3,42.6),T(31.2+sway,40.5)])
    for q in rib:
        f=cv.fin(q)
        if cv.inb(f): cv.px[f]=(EN[2] if (q[1]+q[0])%5<3 else EN[3])+(215,)
    tl=poly([T(26.6,32.6),T(31,32.8),T(29.8,38.4),T(25.6,37.2)]); cv.part(tl,'ar',3,grad=1.8,seed=82)
    tr=poly([T(35.4,32.8),T(40.2,32.6),T(41.6,37.4),T(37.2,38.6)]); cv.part(tr,'ar',4,grad=1.8,seed=83)
    fline(T(26.4,34.6),T(30.6,34.8),AR[1]); fline(T(35.6,34.8),T(40.6,34.6),AR[2])
    dot(T(28,35.8),EN[3],True); dot(T(39,35.8),EN[3],True)

    # ── 몸통 (밝은 가슴판 + 가운데 요그제바의 눈) ──
    frame=poly([T(25.4,16.6),T(41.2,16.6),T(40.4,22),T(37.4,27),T(29.2,27),T(26.2,22)]); cv.part(frame,'vm',3,grad=1.2,seed=89)
    chest=poly([T(25.8,16.8),T(40.8,16.8),T(40.2,21.4),T(36.6,25.2),T(33.2,23.6),T(29.8,25.2),T(26.4,21.4)])
    chm=cv.part(chest,'ar',5,grad=2.0,seed=90)
    hline(T(26.4,0)[0],T(40.2,0)[0],T(0,17.2)[1],AR[7])
    hline(T(26.8,0)[0],T(39.8,0)[0],T(0,17.9)[1],AR[5],only=chm)
    # V자 판 홈 (어깨에서 눈으로) + 빛줄
    fline(T(27.0,18.4),T(29.4,20.9),AR[2],only=chm); fline(T(39.6,18.4),T(37.2,20.9),AR[2],only=chm)
    fline(T(27.4,21.2),T(29.0,22.8),EN[3],True); fline(T(39.0,21.2),T(37.4,22.8),EN[3],True)
    fline(T(29.6,24.2),T(30.6,24.2),AR[2]); fline(T(36.0,24.2),T(37.0,24.2),AR[2])
    rivet(T(26.8,18.2),chm); rivet(T(39.8,18.2),chm); rivet(T(28.2,23.0),chm); rivet(T(38.4,23.0),chm)
    ec=T(33.3,20.8)
    er=ell(ec[0],ec[1],4.0,3.1); cv.part(er,'vm',1,grad=0.4,seed=91,sep=False)
    for q in ell(ec[0],ec[1],3.2,2.3): cv.put(q[0],q[1],(58,10,24))
    # 실핏줄
    for (a0,a1) in (((-3.0,-0.6),(-1.9,-0.2)),((2.8,0.6),(1.8,0.3)),((-2.6,1.1),(-1.7,0.6)),((0.6,-2.1),(0.3,-1.6)),((2.4,-0.9),(1.7,-0.5))):
        fline((ec[0]+a0[0],ec[1]+a0[1]),(ec[0]+a1[0],ec[1]+a1[1]),(130,22,34))
    lk_=P.get('look',0)
    icx,icy=ec[0]+lk_*0.8,ec[1]
    for q in ell(icx,icy,2.1,1.9):
        d=math.hypot((q[0]+0.5)/S-icx,(q[1]+0.5)/S-icy)
        col=EY[min(5,1+eye)] if d<1.0 else EY[max(0,min(5,eye))]
        if d>1.65: col=EY[max(0,min(5,eye)-1)]
        cv.put(q[0],q[1],col,glow=eye>=2)
    if eye>0:
        px_=hp(icx);
        for yy in range(hp(icy-1.3),hp(icy+0.9)):
            cv.put(px_,yy,(14,2,6))
            if hp(icy-0.6)<=yy<=hp(icy+0.2): cv.put(px_-1,yy,(30,4,10))
        cv.put(hp(icx-0.9),hp(icy-0.9),EY[5] if eye>=3 else EY[4],glow=True)
        cv.put(hp(icx-0.9)+1,hp(icy-0.9),EY[5] if eye>=3 else EY[4],glow=True)
        cv.put(hp(icx+0.8),hp(icy+0.6),EY[4],glow=True)
    for (dx,dy) in P.get('eyecrack',[]):
        fline((ec[0]+dx*0.5,ec[1]+dy*0.5),(ec[0]+dx,ec[1]+dy),WHITE,True)

    # ── 머리: 날렵한 투구 + 큰 V자 뿔 + 눈가리개 틈 ──
    hx,hy=P.get('hdx',0),P.get('hdy',0)
    hta=P.get('ht',0.0)
    def hT(x,y):
        px0,py0=33.4,15.6
        dx,dy=x-px0,y-py0
        c_,s_=math.cos(hta),math.sin(hta)
        return T(px0+dx*c_-dy*s_+hx, py0+dx*s_+dy*c_+hy)
    neck=poly([hT(31,14.5),hT(35.4,14.5),hT(35,17.2),hT(31.4,17.2)]); cv.part(neck,'vm',1,grad=0.4,seed=95)
    fline(hT(31.4,15.6),hT(35.0,15.6),VM[3]); fline(hT(31.6,16.5),hT(34.8,16.5),VM[3])
    helm=poly([hT(29.4,7.6),hT(36,7.0),hT(37.9,9.8),hT(37.6,13.4),hT(34.8,15.4),hT(30.4,14.8),hT(29,11)])
    hm=cv.part(helm,'ar',5,grad=2.4,seed=96)
    fline(hT(30.0,8.4),hT(35.6,7.8),AR[7],only=hm)
    fline(hT(31.0,10.2),hT(30.4,13.8),AR[3],only=hm)
    mask=poly([hT(32.6,10.6),hT(38.1,10.2),hT(37.6,13.6),hT(35,15.2),hT(32.2,14.2)]); cv.part(mask,'vm',2,grad=0.8,seed=97)
    chin=poly([hT(34.6,13.6),hT(37.6,13.2),hT(36.8,14.8),hT(35,15.6)]); cv.part(chin,'ar',4,grad=1.0,seed=94,sep=False)
    # 뺨 통풍구 셋
    for k in range(3):
        fline(hT(33.4+k*0.7,13.2),hT(33.6+k*0.7,14.2),VM[0])
    vis=P.get('visor',2)
    n_=int(10*S)
    for k in range(n_+1):
        t=k/float(n_)
        q=hT(33.6+(38-33.6)*t,11.8)
        col=(WHITE if vis>=4 else CY[min(5,1+vis)]) if t>=0.32 else CY[max(0,vis)]
        cv.put(hp(q[0]),hp(q[1]),col,glow=vis>0)
        q2=hT(33.6+(38-33.6)*t,12.3)
        if t>0.2: cv.put(hp(q2[0]),hp(q2[1]),CY[max(0,min(5,vis-1))] if vis>0 else VM[1],glow=vis>1)
    v1=poly([hT(32.0,8.2),hT(34.0,9.2),hT(27.4,1.4),hT(26.0,1.4)]); v1m=cv.part(v1,'sv',5,grad=1.8,seed=98)
    v2=poly([hT(33.0,9.2),hT(35.0,8.2),hT(43.2,1.6),hT(43.0,3.0)]); v2m=cv.part(v2,'sv',5,grad=1.8,seed=99)
    fline(hT(32.6,8.4),hT(27.2,2.0),SV[6],only=v1m); fline(hT(34.2,8.6),hT(42.6,2.2),SV[6],only=v2m)
    dot(hT(33.4,8.6),EY[4],True)
    dot(hT(30.2,11.6),EN[4],True); fput(hT(30.2,12.6),EN[3],True); fput(hT(30.2,13.1),EN[2],True)
    ANCH['head']=hT(33.2,7.4)

    # ── 앞쪽 팔 + 칼 ──
    def pauldron():
        pf=poly([T(38.4,14.2),T(47.6,13.4),T(50.4,17.6),T(48.4,22.6),T(41.6,21.6),T(38.2,17.8)]); pfm=cv.part(pf,'ar',5,grad=2.0,seed=106)
        pfu=poly([T(41.6,21.6),T(48.4,22.6),T(47.6,23.8),T(41.4,22.8)]); cv.part(pfu,'vm',2,grad=0.4,seed=108,sep=False)
        spf=poly([T(44.2,13.8),T(50.8,8.4),T(48.6,14.2)]); cv.part(spf,'ar',5,grad=1.4,seed=107)
        hline(T(39,0)[0],T(47.2,0)[0],T(0,14.4)[1],AR[7])
        fline(T(39.0,17.4),T(49.6,17.0),AR[3],only=pfm); fline(T(39.4,19.6),T(49.0,19.8),AR[3],only=pfm)
        rivet(T(40.2,15.6),pfm); rivet(T(46.8,15.2),pfm); rivet(T(41.0,20.6),pfm)
        fline(T(43.8,19.5),T(46.4,19.3),EN[3],True); fput(T(46.8,19.3),EN[5],True)
    if P.get('arm_up'): pauldron()
    behind=P.get('blade_behind',False)
    if behind and not P.get('blade_back'): blade()
    ua2=capsule(S2[0],S2[1],E2[0],E2[1],2.0,1.8); cv.part(ua2,'vm',3,grad=1.2,seed=102)
    fa2=capsule(E2[0],E2[1],H2[0],H2[1],2.2,2.7); fa2m=cv.part(fa2,'ar',5,grad=1.6,seed=103)
    fang=math.atan2(H2[1]-E2[1],H2[0]-E2[0])
    for tt in (0.38,0.72):
        m_=(E2[0]+(H2[0]-E2[0])*tt,E2[1]+(H2[1]-E2[1])*tt); pa=fang+math.pi/2
        fline((m_[0]-math.cos(pa)*2.5,m_[1]-math.sin(pa)*2.5),(m_[0]+math.cos(pa)*2.5,m_[1]+math.sin(pa)*2.5),AR[2],only=fa2m)
    mid=((E2[0]+H2[0])/2+1,(E2[1]+H2[1])/2)
    fput(mid,EN[3],True); fput((mid[0],mid[1]+0.5),EN[4],True)
    ej2=ell(E2[0],E2[1],1.6,1.5); cv.part(ej2,'vm',3,grad=0.6,seed=109,sep=False)
    fput((E2[0]-0.6,E2[1]-0.8),AR[5]); fput((E2[0]-0.1,E2[1]-0.8),AR[6])
    fist=ell(H2[0],H2[1],2.0,1.9); fm=cv.part(fist,'vm',3,grad=1.0,seed=105)
    for k in range(3):
        fput((H2[0]-0.8+k*0.8,H2[1]-0.9),VM[5])
    ANCH['hand_f']=(H2[0]-math.cos(fang)*1.2,H2[1]-math.sin(fang)*1.2-1.2)
    if not behind and not P.get('blade_back'): blade()
    ch=P.get('charge',0)
    if ch:
        mz2=(H2[0]+math.cos(fang)*2.4,H2[1]+math.sin(fang)*2.4)
        dot(mz2,WHITE if ch>=2 else EN[4],True)
        rr_=(1.2+ch*1.1)*S
        cv.xf=XF
        for k in range(28):
            a=k/28*2*math.pi+ch*0.4
            q=(int(math.floor(mz2[0]*S+rr_*math.cos(a)+0.5)),int(math.floor(mz2[1]*S+rr_*0.9*math.sin(a)+0.5)))
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=(EN[4] if k%2 else CY[4])+(230,); cv.glow.add(f)
    if not P.get('arm_up'): pauldron()
    boost=P.get('boost',0)
    if boost:
        for side,(p0,dirx,diry) in enumerate((((37.6,15.2),-1,0.25),((16.8,17.4),-0.6,0.2))):
            Lb=(boost+2)
            t=0.0
            while t<Lb:
                q=T(p0[0]+dirx*t,p0[1]+diry*t)
                col=WHITE if t<0.8 else (EN[5] if t<1.6 else (EN[4] if t<Lb*0.7 else EN[3]))
                fput(q,col,True)
                if t<Lb*0.5: fput((q[0],q[1]+0.5),EN[3],True)
                t+=0.5

    anch_final={k:XF((v[0]*S,v[1]*S)) for k,v in ANCH.items()}
    cv.xf=None
    for (x,y,c,g) in P.get('fx',[]):
        for dy in range(S):
            for dx in range(S): cv.put(x*S+dx,y*S+dy,c,glow=g)
    for (x,y,c,g) in P.get('fxh',[]): cv.put(x,y,c,glow=g)
    fast_spill(cv,1.6*S,0.22,EN[3])
    im=cv.img()
    draw_strings(im,anch_final,P)
    for (x,y,c,a) in P.get('afx',[]):
        for dy in range(S):
            for dx in range(S):
                X,Y=x*S+dx,y*S+dy
                if 0<=X<WS and 0<=Y<HS and im.getpixel((X,Y))[3]==0: im.putpixel((X,Y),c+(a,))
    for (x,y,c,a) in P.get('afxh',[]):
        if 0<=x<WS and 0<=y<HS and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

if __name__=='__main__':
    import time
    t=time.time()
    im=draw(dict(ph=0.0,eye=3,thrust=1,halo=0.1,fins=0.0,ht=0.28,hdy=0.5,E2=(44.8,27.0),H2=(44.6,33.6),sa=1.52,
                 E1=(21.6,27.0),H1=(21.4,33.6),toe_f=0.55,toe_b=0.5,knee=1.0,str=95))
    print(time.time()-t)
    preview(im,4,(36,30,48,255)).save('k4.png')
