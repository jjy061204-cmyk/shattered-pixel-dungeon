# 요그제바 분체: 시공의 힘으로 투사된 요그제바의 일면 - 날렵한 기동 로봇 같은 거대한 기사
# knight3: 기괴한 목각인형(마리오네트) 동작용 - 줄(머리·두 손목·두 무릎), 구체 관절, 머리 꺾기, 발끝 늘어짐, 매달린 흔들림
# 64x64 칸, 오른쪽을 봄(3/4). 성소 수호 거상(colossus.py)과 같은 도트 엔진(eng.py)
#  밝은 장갑판(ar) + 어두운 뼈대(vm) + 보랏빛 에너지(en) + 하늘빛(cy) + 가슴의 요그제바 눈(ey)
from eng import *
import math, random

R['vm']=[(10,6,20),(20,12,34),(30,20,50),(44,30,70),(60,42,94),(80,58,122),(104,80,152),(134,110,184),(170,150,214)]
R['ar']=[(42,38,64),(66,60,96),(96,90,132),(132,126,170),(170,166,204),(204,202,230),(230,230,246),(248,248,255)]
R['sv']=[(40,38,56),(66,64,88),(98,98,124),(138,138,166),(180,182,206),(222,226,242),(248,250,255)]
R['en']=[(40,12,78),(76,28,146),(120,56,212),(168,104,255),(214,160,255),(246,226,255)]
R['cy']=[(14,50,76),(28,96,136),(56,156,198),(106,212,240),(168,240,255),(230,252,255)]
R['ey']=[(56,6,10),(112,18,16),(178,40,22),(232,92,32),(255,168,68),(255,236,168)]
VM,AR,SV,EN,CY,EY=R['vm'],R['ar'],R['sv'],R['en'],R['cy'],R['ey']
WHITE=(250,248,255)
W=H=64
SHADOW=(10,6,20)

def fin_mask(c,a,L,w,back=0.55):
    ca,sa=math.cos(a),math.sin(a); cp,sp=math.cos(a+math.pi/2),math.sin(a+math.pi/2)
    return poly([(c[0]+ca*L*0.6,c[1]+sa*L*0.6),(c[0]+cp*w,c[1]+sp*w),(c[0]-ca*L*0.4,c[1]-sa*L*0.4),(c[0]-cp*w*back,c[1]-sp*w*back)])

STRINGS=('head','hand_f','hand_b','knee_f','knee_b')

def blend(im,x,y,c,a):
    if not (0<=x<W and 0<=y<H) or a<=0: return
    o=im.getpixel((x,y))
    if o[3]==0:
        im.putpixel((x,y),c+(int(a),)); return
    k=a/255.0*0.38
    im.putpixel((x,y),(int(o[0]*(1-k)+c[0]*k),int(o[1]*(1-k)+c[1]*k),int(o[2]*(1-k)+c[2]*k),max(o[3],int(a))))

def draw_strings(im,A,P):
    """마리오네트 줄: 위쪽 줄 묶음에서 머리·두 손목·두 무릎으로. 위로 갈수록 옅어짐"""
    base=P.get('str',95)*1.35
    if base<=0: return
    hi=P.get('str_hi',0.0); ph=P.get('str_ph',0.0); bar=P.get('bar',0.0)
    cut=P.get('cut',{})
    for n,name in enumerate(STRINGS):
        if name not in A: continue
        ax,ay=A[name]
        tx=33+(ax-33)*0.5+bar
        y0=0
        if name in cut:
            s=cut[name]
            if s is None: continue
            # 끊긴 줄: 위쪽 토막은 말려 올라가고, 고정점에는 짧은 꼬리만
            yb=max(0,(ay-6)*(1-s))
            steps=int(yb)+1
            for i in range(steps):
                y=i; t=y/max(1.0,ay)
                x=tx+(ax-tx)*t
                a=base*min(1.0,y/14.0)*(1-s*0.6)
                blend(im,int(math.floor(x+0.5)),y,EN[3],a)
            if s<0.01:
                for (dx,dy) in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                    blend(im,int(tx+(ax-tx)*(yb/max(1,ay)))+dx,int(yb)+dy,WHITE if (dx,dy)==(0,0) else EN[4],230)
            for k in range(4):
                blend(im,int(math.floor(ax+0.5+(k*0.4 if n%2 else -k*0.4))),int(math.floor(ay+0.5))-k+(1 if s>0.5 else 0),EN[3],int(base*1.4))
            continue
        L=max(1,int(ay))
        for y in range(0,L+1):
            t=y/float(L)
            x=tx+(ax-tx)*t
            a=(base+hi*70)*min(1.0,y/12.0)
            c=(196,150,255) if hi<0.5 else (230,200,255)
            blend(im,int(math.floor(x+0.5)),y,c,min(235,a))
        # 줄을 타고 흐르는 반짝임
        for k in range(2):
            t=(ph+n*0.23+k*0.5)%1.0
            y=int(L*(0.25+0.75*t)); x=tx+(ax-tx)*(y/float(L))
            blend(im,int(math.floor(x+0.5)),y,EN[5] if hi<0.5 else WHITE,min(255,(base+60+hi*120)*min(1.0,y/16.0)))
        # 고정 고리
        blend(im,int(math.floor(ax+0.5)),int(math.floor(ay+0.5)),EN[4],170+int(hi*80) if hi<1 else 250)

def draw(P):
    cv=Cv(W,H)
    by=P.get('by',0); bx=P.get('bx',0)
    lean=P.get('lean',0.0); swing=P.get('swing',0.0)
    eye=P.get('eye',2); thrust=P.get('thrust',1); ph=P.get('ph',0.0)
    def XF(p):
        x,y=p
        return (int(math.floor(x+lean*(52-y)*0.28+swing*(y+24)*0.28+0.5)), int(math.floor(y+0.5)))
    cv.xf=XF
    T=lambda x,y:(x+bx,y+by)
    ANCH={}
    def put(p,c,g=False): cv.put(p[0],p[1],c,glow=g)
    def hline(x0,x1,y,c,g=False):
        for x in range(int(math.floor(x0+0.5)),int(math.floor(x1+0.5))+1): cv.put(x,int(math.floor(y+0.5)),c,glow=g)

    # ---- 땅 그림자 (떠 있음) ----
    if not P.get('noshadow'):
        cv.xf=None
        for q in ell(33+bx*0.6,59.6,9.5+P.get('shadow_w',0)-max(0,-by)*0.5,1.5):
            if 0<=q[0]<W and 0<=q[1]<H: cv.px[q]=SHADOW+(100,)
        cv.xf=XF

    # ---- 시계 고리 (머리 뒤): 가는 고리 + 눈금 12 + 분침 ----
    hc=T(33+P.get('hdx',0),11+P.get('hdy',0))
    hr=P.get('halo_r',9.6); hp=P.get('halo',0.0); hb=P.get('halo_b',1)
    if not P.get('nohalo'):
        cv.xf=XF
        for y in range(int(hc[1]-hr-3),int(hc[1]+hr+3)):
            for x in range(int(hc[0]-hr-3),int(hc[0]+hr+3)):
                d=math.hypot(x+0.5-hc[0],y+0.5-hc[1])
                if abs(d-hr)<=0.5:
                    a=math.atan2(y+0.5-hc[1],x+0.5-hc[0])+hp*2*math.pi
                    if math.sin(6*a)>-0.55:
                        f=cv.fin((x,y))
                        if cv.inb(f) and f not in cv.px: cv.px[f]=(EN[2+hb] if y<hc[1] else EN[1+hb])+(200,)
        for i in range(12):
            a=i/12*2*math.pi-math.pi/2+hp*2*math.pi*0.25
            r1=hr+1.4 if i%3==0 else hr+1.0
            q=(int(math.floor(hc[0]+r1*math.cos(a))),int(math.floor(hc[1]+r1*math.sin(a))))
            cv.put(q[0],q[1],EN[4] if i%3==0 else EN[3],glow=True)
        a=hp*2*math.pi-math.pi/2
        for t in range(int(hr*0.55),int(hr-1.2)):
            cv.put(int(math.floor(hc[0]+t*math.cos(a))),int(math.floor(hc[1]+t*math.sin(a))),EN[4],glow=True)

    # ---- 등 뒤 시공 날개 넷 (요그제바의 힘의 가지): 몸에서 떨어져 떠 있음 ----
    fp=P.get('fins',0.0); fs=P.get('fin_spread',0.0)
    for n,(cx,cy,a,L,wd) in enumerate(() if P.get('nofins') else ((17.5,9,-2.35,15,2.6),(48.5,8,-0.80,15,2.6),(15.5,25,2.70,11,2.1),(51,23.5,0.42,11,2.1))):
        bob=1.0*math.sin(2*math.pi*fp+n*1.7)
        sgn=-1 if cx<33 else 1
        up=1 if n<2 else -1
        c=T(cx+sgn*fs*1.6,cy+bob-up*fs*0.8+P.get('fin_drop',0)*(1.0+0.4*n))
        aa=a+sgn*up*fs*0.10
        m=fin_mask(c,aa,L,wd)
        cv.part(m,'vm',3 if n<2 else 2,grad=1.2,seed=40+n)
        # 앞날 (밝은 장갑) : 날개 위쪽 모서리
        ca,sa_=math.cos(aa),math.sin(aa)
        for t in range(-int(L*0.35),int(L*0.55)):
            q=(c[0]+ca*t+math.cos(aa+math.pi/2)*(-up*sgn*0.0), c[1]+sa_*t)
        # 가운데 빛줄
        for t in range(-int(L*0.3),int(L*0.5)):
            q=(int(math.floor(c[0]+ca*t+0.5)),int(math.floor(c[1]+sa_*t+0.5)))
            f=cv.fin(q)
            if f in cv.px: cv.put(q[0],q[1],EN[3] if (t+n)%5 else EN[5],glow=True)
        # 끝의 빛 점
        tip=(int(math.floor(c[0]+ca*L*0.55+0.5)),int(math.floor(c[1]+sa_*L*0.55+0.5)))
        cv.put(tip[0],tip[1],CY[4],glow=True)

    # ---- 칼 (에너지 검) 정의 ----
    S2=T(42.6,19.2); E2=T(*P.get('E2',(45.2,26.2))); H2=T(*P.get('H2',(46.4,32.4)))
    sa=P.get('sa',1.08); bl=P.get('blade',22)
    def blade():
        if bl<=0: return
        tip=(H2[0]+math.cos(sa)*bl,H2[1]+math.sin(sa)*bl)
        bm=capsule(H2[0],H2[1],tip[0],tip[1],1.6,0.4)
        cv.xf=XF
        glow=set()
        for (x,y) in bm:
            for dx in (-1,0,1):
                for dy in (-1,0,1): glow.add((x+dx,y+dy))
        for q in glow-bm:
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=EN[2]+(130,)
        for q in bm:
            t=((q[0]+0.5-H2[0])*math.cos(sa)+(q[1]+0.5-H2[1])*math.sin(sa))/bl
            d=abs(-(q[0]+0.5-H2[0])*math.sin(sa)+(q[1]+0.5-H2[1])*math.cos(sa))
            c=WHITE if d<0.55 else (EN[5] if d<1.0 else EN[3])
            if t>0.88: c=EN[4]
            cv.put(q[0],q[1],c,glow=True)
        pa=sa+math.pi/2
        g0=(H2[0]+math.cos(sa)*1.4,H2[1]+math.sin(sa)*1.4)
        g=capsule(g0[0]+math.cos(pa)*2.8,g0[1]+math.sin(pa)*2.8,g0[0]-math.cos(pa)*2.8,g0[1]-math.sin(pa)*2.8,0.8,0.8)
        cv.part(g,'ar',5,grad=1.0,sep=False,seed=101)
        put((int(g0[0]+0.5),int(g0[1]+0.5)),EY[4],True)
        pm=(H2[0]-math.cos(sa)*2.2,H2[1]-math.sin(sa)*2.2)
        put((int(pm[0]+0.5),int(pm[1]+0.5)),AR[5])
    if P.get('blade_back'): blade()

    # ---- 뒤쪽 팔: 팔뚝 포신 ----
    S1=T(23.5,19.5); E1=T(*P.get('E1',(21.2,26.5))); H1=T(*P.get('H1',(22.2,32.6)))
    ua=capsule(S1[0],S1[1],E1[0],E1[1],1.9,1.7); cv.part(ua,'vm',2,grad=1.0,seed=51)
    ang=math.atan2(H1[1]-E1[1],H1[0]-E1[0])
    fa=capsule(E1[0],E1[1],H1[0],H1[1],2.4,2.6); cv.part(fa,'ar',3,grad=1.2,seed=52)
    ej1=ell(E1[0],E1[1],1.5,1.4); cv.part(ej1,'vm',2,grad=0.5,seed=58,sep=False)
    put((int(math.floor(E1[0]-0.6+0.5)),int(math.floor(E1[1]-0.7+0.5))),AR[4])
    ANCH['hand_b']=(H1[0]-math.cos(ang)*0.8,H1[1]-math.sin(ang)*0.8-1.0)
    mz=(H1[0]+math.cos(ang)*3.2,H1[1]+math.sin(ang)*3.2)
    barrel=capsule(H1[0]-math.cos(ang)*0.5,H1[1]-math.sin(ang)*0.5,mz[0],mz[1],1.3,1.3); cv.part(barrel,'vm',2,grad=0.6,seed=54)
    mc=P.get('muzzle',1)
    put((int(math.floor(mz[0]+0.5)),int(math.floor(mz[1]+0.5))),EN[min(5,2+mc)] if mc<4 else WHITE,True)
    for t in (0.25,0.5,0.75):
        q=(E1[0]+(H1[0]-E1[0])*t+math.sin(ang)*1.8, E1[1]+(H1[1]-E1[1])*t-math.cos(ang)*1.8)
        put((int(math.floor(q[0]+0.5)),int(math.floor(q[1]+0.5))),CY[3] if mc<3 else CY[5],True)

    # ---- 뒤쪽 어깨 받이 ----
    pb=poly([T(17.2,15.8),T(25.6,14.6),T(27.2,19.6),T(22.6,23.2),T(17,20.6)]); cv.part(pb,'ar',3,grad=1.8,seed=55)
    pbu=poly([T(18,20.2),T(22.6,22.6),T(26.4,19.6),T(26.8,21),T(22.6,24.2),T(17.6,21.6)]); cv.part(pbu,'vm',2,grad=0.6,seed=57,sep=False)
    sp=poly([T(18.4,16.2),T(15.2,11.4),T(21.4,15.4)]); cv.part(sp,'ar',4,grad=1.4,seed=56)
    put(T(21,19),EN[3],True); put(T(22,19),EN[4],True)

    # ---- 다리 ----
    def leg(hip,knee,ank,b,seed,front,toe_a=0.0):
        def rf(pts):
            c_,s_=math.cos(toe_a),math.sin(toe_a)
            return [(ank[0]+(x-ank[0])*c_-(y-ank[1])*s_, ank[1]+(x-ank[0])*s_+(y-ank[1])*c_) for (x,y) in pts]
        th=capsule(hip[0],hip[1],knee[0],knee[1],2.0,1.6); cv.part(th,'vm',b,grad=1.0,seed=seed)
        tp=poly([(hip[0]+0.2,hip[1]+0.8),(hip[0]+2.2,hip[1]+1.2),(knee[0]+1.8,knee[1]-2.0),(knee[0]+0.2,knee[1]-2.2)])
        cv.part(tp,'ar',b+1,grad=1.4,seed=seed+5,sep=False)
        kj=ell(knee[0]+0.2,knee[1],1.7,1.5); cv.part(kj,'vm',1,grad=0.3,seed=seed+7,sep=False)
        sh=poly([(knee[0]-1.6,knee[1]+0.8),(knee[0]+2.2,knee[1]+0.6),(knee[0]+2.5,knee[1]+3.0),(ank[0]+1.6,ank[1]-0.4),(ank[0]-1.3,ank[1]-0.2)])
        cv.part(sh,'ar',b+2,grad=1.8,seed=seed+1)
        my=knee[1]+(ank[1]-knee[1])*0.55
        for x in range(int(knee[0]+(ank[0]-knee[0])*0.55-1),int(knee[0]+(ank[0]-knee[0])*0.55+2)):
            q=(x,int(my))
            if q in sh: cv.put(q[0],q[1],AR[2])
        # 정강이 홈과 빛줄
        for t in (0.35,0.65):
            q=(knee[0]+(ank[0]-knee[0])*t+0.8,knee[1]+(ank[1]-knee[1])*t)
            put((int(q[0]),int(q[1])),EN[3],True)
        kn=poly([(knee[0]-1.6,knee[1]-1.6),(knee[0]+2.0,knee[1]-1.8),(knee[0]+4.6,knee[1]+0.6),(knee[0]+1.4,knee[1]+2.0),(knee[0]-1.4,knee[1]+1.2)])
        cv.part(kn,'ar',b+3,grad=1.6,seed=seed+3)
        ft=poly(rf([(ank[0]-2.0,ank[1]-0.6),(ank[0]+2.0,ank[1]-0.8),(ank[0]+5.2,ank[1]+1.4),(ank[0]+2.2,ank[1]+2.4),(ank[0]-2.2,ank[1]+2.0)]))
        cv.part(ft,'vm',b+1,grad=1.0,seed=seed+4)
        toe=poly(rf([(ank[0]+1.6,ank[1]-0.4),(ank[0]+5.2,ank[1]+1.4),(ank[0]+2.6,ank[1]+1.0)])); cv.part(toe,'ar',b+2,grad=1.0,seed=seed+6,sep=False)
        # 무릎 뒤 구체 관절 (목각인형)
        bj=ell(knee[0]-1.5,knee[1]+0.4,1.3,1.2); cv.part(bj,'vm',2,grad=0.5,seed=seed+8,sep=False)
        put((int(math.floor(knee[0]-2.0+0.5)),int(math.floor(knee[1]-0.2+0.5))),AR[4])
        ANCH['knee_b' if not front else 'knee_f']=(knee[0]+0.6,knee[1]-1.6)
        return ank
    kb=P.get('knee',0)
    lk=P.get('lk',(0,0)); rk=P.get('rk',(0,0)); la=P.get('la',(0,0)); ra=P.get('ra',(0,0))
    a_back=leg(T(30,33.6),T(29+lk[0],42+lk[1]+kb),T(28+la[0],50+la[1]+kb*0.4),2,60,False,P.get('toe_b',0.0))
    a_front=leg(T(36,33.6),T(37.8+rk[0],41.5+rk[1]+kb),T(38.6+ra[0],49.4+ra[1]+kb*0.4),3,70,True,P.get('toe_f',0.0))
    for (a,k) in ((a_back,0),(a_front,1)):
        n=thrust+(1 if (k+int(ph*8))%2 else 0)
        for j in range(n+1):
            y=a[1]+2.6+j
            c=WHITE if j==0 else (CY[4] if j==1 else (EN[4] if j==2 else EN[3]))
            put((int(a[0]+0.5),int(y)),c,True)
            if 0<j<n: put((int(a[0]+1.5),int(y)),EN[2],True)

    # ---- 허리·도련 ----
    abd=poly([T(29.4,26.2),T(37,26.2),T(36.2,31.2),T(30.2,31.2)]); cv.part(abd,'vm',2,grad=0.8,seed=80)
    for y in (27.6,29.4):
        hline(T(30.2,0)[0],T(36,0)[0],T(0,y)[1],AR[3])
    belt=poly([T(28,30.8),T(38.6,30.8),T(38.4,33),T(28.2,33)]); cv.part(belt,'ar',4,grad=1.4,seed=81)
    put(T(33,31.8),EY[3],True); put(T(34,31.8),EY[4],True)
    sway=P.get('sway',0.0)
    rib=poly([T(31.8,32.8),T(34.4,32.8),T(35.4+sway,41),T(33.4+sway*1.3,42.6),T(31.2+sway,40.5)])
    for q in rib:
        f=cv.fin(q)
        if cv.inb(f): cv.px[f]=(EN[2] if (q[1]+q[0])%3 else EN[3])+(215,)
    tl=poly([T(26.6,32.6),T(31,32.8),T(29.8,38.4),T(25.6,37.2)]); cv.part(tl,'ar',3,grad=1.8,seed=82)
    tr=poly([T(35.4,32.8),T(40.2,32.6),T(41.6,37.4),T(37.2,38.6)]); cv.part(tr,'ar',4,grad=1.8,seed=83)
    put(T(28,35),EN[3],True); put(T(39,35),EN[3],True)

    # ---- 몸통 (밝은 가슴판 + 가운데 요그제바의 눈) ----
    frame=poly([T(25.4,16.6),T(41.2,16.6),T(40.4,22),T(37.4,27),T(29.2,27),T(26.2,22)]); cv.part(frame,'vm',3,grad=1.2,seed=89)
    chest=poly([T(25.8,16.8),T(40.8,16.8),T(40.2,21.4),T(36.6,25.2),T(33.2,23.6),T(29.8,25.2),T(26.4,21.4)])
    cv.part(chest,'ar',5,grad=2.0,seed=90)
    hline(T(26.4,0)[0],T(40.2,0)[0],T(0,17.2)[1],AR[7])
    # V자 판 홈 (어깨에서 눈으로)
    for (x,y) in ((27.2,18.6),(28.2,19.6),(29.0,20.6),(39.4,18.6),(38.4,19.6),(37.6,20.6),(30,24.2),(36.6,24.2)): put(T(x,y),AR[2])
    for (x,y) in ((27.6,21.4),(28.6,22.4),(38.8,21.4),(37.8,22.4)): put(T(x,y),EN[3],True)
    ec=T(33.3,20.8)
    er=ell(ec[0],ec[1],4.0,3.1); cv.part(er,'vm',1,grad=0.4,seed=91,sep=False)
    for q in ell(ec[0],ec[1],3.2,2.3): cv.put(q[0],q[1],(58,10,24))
    for (dx,dy) in ((-2.6,-0.6),(2.4,0.6),(-2.2,1.0)):
        cv.put(int(math.floor(ec[0]+dx+0.5)),int(math.floor(ec[1]+dy+0.5)),(120,20,30))
    lk_=P.get('look',0)
    ir=ell(ec[0]+lk_*0.8,ec[1],2.1,1.9)
    for q in ir:
        d=math.hypot(q[0]+0.5-ec[0]-lk_*0.8,q[1]+0.5-ec[1])
        cv.put(q[0],q[1],EY[min(5,1+eye)] if d<1.0 else EY[max(0,min(5,eye))],glow=eye>=2)
    if eye>0:
        px_=int(math.floor(ec[0]+lk_*0.8+0.5)); py_=int(math.floor(ec[1]+0.5))
        for dy in (-1,0): cv.put(px_,py_+dy,(14,2,6))
        cv.put(px_-1,py_-1,EY[5] if eye>=3 else EY[4],glow=True)
    for (dx,dy) in P.get('eyecrack',[]):
        cv.put(int(ec[0]+dx),int(ec[1]+dy),WHITE,glow=True)

    # ---- 머리: 날렵한 투구 + 큰 V자 뿔 + 눈가리개 틈 ----
    hx,hy=P.get('hdx',0),P.get('hdy',0)
    hta=P.get('ht',0.0)
    def hT(x,y):
        px_,py_=33.4,15.6
        dx,dy=x-px_,y-py_
        c_,s_=math.cos(hta),math.sin(hta)
        return T(px_+dx*c_-dy*s_+hx, py_+dx*s_+dy*c_+hy)
    neck=poly([hT(31,14.5),hT(35.4,14.5),hT(35,17.2),hT(31.4,17.2)]); cv.part(neck,'vm',1,grad=0.4,seed=95)
    helm=poly([hT(29.4,7.6),hT(36,7.0),hT(37.9,9.8),hT(37.6,13.4),hT(34.8,15.4),hT(30.4,14.8),hT(29,11)])
    cv.part(helm,'ar',5,grad=2.4,seed=96)
    mask=poly([hT(32.6,10.6),hT(38.1,10.2),hT(37.6,13.6),hT(35,15.2),hT(32.2,14.2)]); cv.part(mask,'vm',2,grad=0.8,seed=97)
    chin=poly([hT(34.6,13.6),hT(37.6,13.2),hT(36.8,14.8),hT(35,15.6)]); cv.part(chin,'ar',4,grad=1.0,seed=94,sep=False)
    vis=P.get('visor',2)
    for k in range(0,10):
        t=k/9.0
        q=hT(33.6+(38-33.6)*t,11.8)
        c=(WHITE if vis>=4 else CY[min(5,1+vis)]) if t>=0.32 else CY[max(0,vis)]
        cv.put(int(math.floor(q[0]+0.5)),int(math.floor(q[1]+0.5)),c,glow=vis>0)
    # V 뿔
    v1=poly([hT(32.0,8.2),hT(34.0,9.2),hT(27.4,1.4),hT(26.0,1.4)]); cv.part(v1,'sv',5,grad=1.8,seed=98)
    v2=poly([hT(33.0,9.2),hT(35.0,8.2),hT(43.2,1.6),hT(43.0,3.0)]); cv.part(v2,'sv',5,grad=1.8,seed=99)
    put(hT(33.4,8.6),EY[4],True)
    put(hT(30.2,11.6),EN[4],True); put(hT(30.2,12.6),EN[3],True)
    ANCH['head']=hT(33.2,7.4)

    # ---- 앞쪽 팔 + 칼 ----
    def pauldron():
        pf=poly([T(38.4,14.2),T(47.6,13.4),T(50.4,17.6),T(48.4,22.6),T(41.6,21.6),T(38.2,17.8)]); cv.part(pf,'ar',5,grad=2.0,seed=106)
        pfu=poly([T(41.6,21.6),T(48.4,22.6),T(47.6,23.8),T(41.4,22.8)]); cv.part(pfu,'vm',2,grad=0.4,seed=108,sep=False)
        spf=poly([T(44.2,13.8),T(50.8,8.4),T(48.6,14.2)]); cv.part(spf,'ar',5,grad=1.4,seed=107)
        hline(T(39,0)[0],T(47.2,0)[0],T(0,14.4)[1],AR[7])
        for (x,y) in ((44,19.5),(45,19.5),(46,19.3)): put(T(x,y),EN[3],True)
    if P.get('arm_up'): pauldron()
    behind=P.get('blade_behind',False)
    if behind and not P.get('blade_back'): blade()
    ua2=capsule(S2[0],S2[1],E2[0],E2[1],2.0,1.8); cv.part(ua2,'vm',3,grad=1.2,seed=102)
    fa2=capsule(E2[0],E2[1],H2[0],H2[1],2.2,2.7); cv.part(fa2,'ar',5,grad=1.6,seed=103)
    put(((E2[0]+H2[0])/2+1,(E2[1]+H2[1])/2),EN[3],True)
    ej2=ell(E2[0],E2[1],1.6,1.5); cv.part(ej2,'vm',3,grad=0.6,seed=109,sep=False)
    put((int(math.floor(E2[0]-0.6+0.5)),int(math.floor(E2[1]-0.8+0.5))),AR[5])
    fist=ell(H2[0],H2[1],2.0,1.9); cv.part(fist,'vm',3,grad=1.0,seed=105)
    fang=math.atan2(H2[1]-E2[1],H2[0]-E2[0])
    ANCH['hand_f']=(H2[0]-math.cos(fang)*1.2,H2[1]-math.sin(fang)*1.2-1.2)
    if not behind and not P.get('blade_back'): blade()
    # 주먹 포구: 칼을 거두면 손등의 포구가 열림
    ch=P.get('charge',0)
    if ch:
        fa_=math.atan2(H2[1]-E2[1],H2[0]-E2[0])
        mz2=(H2[0]+math.cos(fa_)*2.4,H2[1]+math.sin(fa_)*2.4)
        cv.put(int(mz2[0]+0.5),int(mz2[1]+0.5),WHITE if ch>=2 else EN[4],glow=True)
        rr_=1.2+ch*1.1
        cv.xf=XF
        for k in range(14):
            a=k/14*2*math.pi+ch*0.4
            q=(int(math.floor(mz2[0]+rr_*math.cos(a)+0.5)),int(math.floor(mz2[1]+rr_*0.9*math.sin(a)+0.5)))
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=(EN[4] if k%2 else CY[4])+(230,); cv.glow.add(f)
    if not P.get('arm_up'): pauldron()
    boost=P.get('boost',0)
    if boost:
        for j in range(boost+2):
            put(T(37.6-j,15.2+j*0.25),WHITE if j==0 else EN[max(2,4-j//2)],True)
            put(T(16.8-j*0.6,17.4+j*0.2),WHITE if j==0 else EN[max(2,4-j//2)],True)

    anch_final={k:XF(v) for k,v in ANCH.items()}
    cv.xf=None
    for (x,y,c,g) in P.get('fx',[]): cv.put(x,y,c,glow=g)
    cv.spill(radius=1.6,amt=0.22,col=EN[3])
    im=cv.img()
    draw_strings(im,anch_final,P)
    for (x,y,c,a) in P.get('afx',[]):
        if 0<=x<W and 0<=y<H and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

if __name__=='__main__':
    im=draw(dict(ph=0.0,eye=3,thrust=1,halo=0.1,fins=0.0))
    preview(im,8,(36,30,48,255)).save('knight_idle0.png')
    print('ok')
