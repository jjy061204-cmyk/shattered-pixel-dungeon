# 요그제바 분체: 시공의 힘으로 투사된 요그제바의 일면 - 날렵한 기동 로봇 같은 거대한 기사
# 64x64 칸, 오른쪽을 봄(3/4). 성소 수호 거상(colossus.py)과 같은 도트 엔진(eng.py)
from eng import *
import math, random

R['vm']=[(12,8,22),(22,14,38),(34,22,56),(48,32,78),(66,46,104),(88,64,134),(114,90,164),(146,124,196),(186,170,226)]
R['sv']=[(40,38,56),(66,64,88),(98,98,124),(138,138,166),(180,182,206),(222,226,242),(248,250,255)]
R['ar']=[(44,40,66),(70,64,100),(104,98,140),(144,138,180),(184,180,214),(214,212,236),(238,238,250),(252,252,255)]
R['en']=[(40,12,78),(76,28,146),(120,56,212),(168,104,255),(214,160,255),(246,226,255)]
R['cy']=[(14,50,76),(28,96,136),(56,156,198),(106,212,240),(168,240,255),(230,252,255)]
R['ey']=[(56,6,10),(112,18,16),(178,40,22),(232,92,32),(255,168,68),(255,236,168)]
VM,SV,EN,CY,EY=R['vm'],R['sv'],R['en'],R['cy'],R['ey']
WHITE=(250,248,255)
W=H=64
SHADOW=(10,6,20)

def rot(p,c,a):
    s,co=math.sin(a),math.cos(a); x,y=p[0]-c[0],p[1]-c[1]
    return (c[0]+x*co-y*s, c[1]+x*s+y*co)

def blade_mask(h,a,L,w0=1.6,w1=0.4):
    """손잡이 끝 h에서 각도 a로 뻗은 칼날 (가늘어짐)"""
    tip=(h[0]+math.cos(a)*L, h[1]+math.sin(a)*L)
    return capsule(h[0],h[1],tip[0],tip[1],w0,w1), tip

def fin_mask(c,a,L,w):
    p=[(c[0]+math.cos(a)*L/2,c[1]+math.sin(a)*L/2),(c[0]+math.cos(a+math.pi/2)*w,c[1]+math.sin(a+math.pi/2)*w),
       (c[0]-math.cos(a)*L/2,c[1]-math.sin(a)*L/2),(c[0]-math.cos(a+math.pi/2)*w*0.7,c[1]-math.sin(a+math.pi/2)*w*0.7)]
    return poly(p)

def draw(P):
    cv=Cv(W,H)
    by=P.get('by',0); bx=P.get('bx',0)
    lean=P.get('lean',0.0)
    eye=P.get('eye',2); thrust=P.get('thrust',1); ph=P.get('ph',0.0)
    kb=P.get('knee',0)        # 무릎 굽힘
    def XF(p):
        x,y=p
        return (int(math.floor(x+lean*(54-y)/40.0+0.5)), int(math.floor(y+0.5)))
    cv.xf=XF
    T=lambda x,y:(x+bx,y+by)

    # ---- 땅 그림자 (떠 있음) ----
    if not P.get('noshadow'):
        cv.xf=None
        sh=ell(33+bx*0.5,59.5,10-abs(by)*0.4,1.6)
        for q in sh:
            if 0<=q[0]<W and 0<=q[1]<H: cv.px[q]=SHADOW+(110,)
        cv.xf=XF

    # ---- 시계 고리 (머리 뒤 후광: 눈금 12개, 바늘 둘) ----
    hc=T(31.5+P.get('hdx',0),12.5+P.get('hdy',0))
    hr=P.get('halo_r',10.5); hp=P.get('halo',0.0); hb=P.get('halo_b',1)
    if not P.get('nohalo'):
        ring=set()
        for y in range(int(hc[1]-hr-2),int(hc[1]+hr+2)):
            for x in range(int(hc[0]-hr-2),int(hc[0]+hr+2)):
                d=math.hypot(x+0.5-hc[0],y+0.5-hc[1]); a=math.atan2(y+0.5-hc[1],x+0.5-hc[0])
                gap=(math.sin(3*(a+hp*2*math.pi))>0.82)
                if hr-0.5<=d<=hr+0.5 and not gap: ring.add((x,y))
        for q in ring: cv.put(q[0],q[1],EN[2+hb] if q[1]<hc[1] else EN[1+hb],glow=hb>0)
        for i in range(12):
            a=i/12*2*math.pi-math.pi/2+hp*0.5
            for t in ((hr+1.3,),(hr+2.0,)) if i%3==0 else ((hr+1.3,),):
                cv.put(int(math.floor(hc[0]+t[0]*math.cos(a))),int(math.floor(hc[1]+t[0]*math.sin(a))),EN[4] if i%3==0 else EN[3],glow=True)
        for (ln,sp,c) in ((hr-2.5,1.0,EN[3]),(hr-4.5,1/12,EN[4])):
            a=hp*2*math.pi*sp*6-math.pi/2
            for t in range(3,int(ln)):
                q=(int(math.floor(hc[0]+t*math.cos(a))),int(math.floor(hc[1]+t*math.sin(a))))
                cv.put(q[0],q[1],c,glow=True)

    # ---- 등 뒤 시공 날개 넷 (요그제바의 힘의 가지) ----
    fp=P.get('fins',0.0); fs=P.get('fin_spread',0.0)
    for n,(cx,cy,a,L) in enumerate(((19,16,-2.20,17),(47,15,-0.95,17),(17,30,-2.75,12),(49,29,-0.40,12))):
        bob=1.2*math.sin(2*math.pi*fp+n*1.7)
        sgn=-1 if cx<33 else 1
        c=T(cx+sgn*fs*1.5,cy+bob-fs*(1 if n<2 else -0.5))
        aa=a+sgn*fs*0.12*(1 if n<2 else -1)
        m=fin_mask(c,aa,L,2.6)
        cv.part(m,'vm',3 if n<2 else 2,grad=1.4,seed=40+n)
        # 가운데 빛줄
        for t in range(-int(L/2)+2,int(L/2)-1):
            q=(c[0]+math.cos(aa)*t, c[1]+math.sin(aa)*t)
            cv.put(int(math.floor(q[0]+0.5)),int(math.floor(q[1]+0.5)),EN[3] if (t+n)%4 else EN[4],glow=True)
        tipq=(c[0]-math.cos(aa)*L/2*0.92, c[1]-math.sin(aa)*L/2*0.92) if cx<33 else (c[0]+math.cos(aa)*L/2*0.92, c[1]+math.sin(aa)*L/2*0.92)

    # ---- 뒤쪽 팔 (팔뚝 포신) : 어깨 S1, 팔꿈치 E1, 손 H1 ----
    S1=T(24,22); E1=T(*P.get('E1',(21.5,29))); H1=T(*P.get('H1',(22.5,35)))
    ua=capsule(S1[0],S1[1],E1[0],E1[1],2.2,2.0); cv.part(ua,'vm',2,grad=1.0,seed=51)
    # 포신 팔뚝: 팔꿈치에서 손까지 두툼한 상자 + 앞으로 포구
    ang=math.atan2(H1[1]-E1[1],H1[0]-E1[0])
    fa=capsule(E1[0],E1[1],H1[0],H1[1],2.6,3.0); cv.part(fa,'vm',3,grad=1.2,seed=52)
    rail=capsule(E1[0]+math.cos(ang)*1.5,E1[1]+math.sin(ang)*1.5,H1[0],H1[1],1.0,1.1); cv.part(rail,'sv',3,grad=1.2,sep=False,seed=53)
    mz=(H1[0]+math.cos(ang)*2.6,H1[1]+math.sin(ang)*2.6)
    barrel=capsule(H1[0],H1[1],mz[0],mz[1],1.4,1.4); cv.part(barrel,'sv',2,grad=0.8,seed=54)
    mc=P.get('muzzle',1)
    cv.put(int(math.floor(mz[0]+0.5)),int(math.floor(mz[1]+0.5)),EN[2+mc] if mc<4 else WHITE,glow=True)
    # 포신 옆 빛줄
    for t in (0.3,0.55,0.8):
        q=(E1[0]+(H1[0]-E1[0])*t+math.sin(ang)*1.6, E1[1]+(H1[1]-E1[1])*t-math.cos(ang)*1.6)
        cv.put(int(math.floor(q[0]+0.5)),int(math.floor(q[1]+0.5)),CY[3],glow=True)

    # ---- 뒤쪽 어깨 받이 ----
    pb=poly([T(17.5,18.5),T(25.5,17),T(27,22.5),T(22,26),T(17,23.5)])
    cv.part(pb,'vm',3,grad=1.6,seed=55)
    sp=poly([T(18,18.8),T(15.5,14.5),T(21,17.6)]); cv.part(sp,'sv',3,grad=1.2,seed=56)
    for x in range(int(T(18,0)[0]),int(T(25,0)[0])): cv.put(x,int(T(0,19)[1]),SV[4])
    cv.put(*T(20,23),c=EN[3],glow=True); cv.put(*T(21,23),c=EN[2],glow=True)

    # ---- 다리 ----
    def leg(hip,knee,ank,toe_dx,b,seed):
        th=capsule(hip[0],hip[1],knee[0],knee[1],2.8,2.3); cv.part(th,'vm',b,grad=1.2,seed=seed)
        sh=poly([(knee[0]-2.4,knee[1]),(knee[0]+2.6,knee[1]),(ank[0]+1.8,ank[1]),(ank[0]-1.6,ank[1])])
        cv.part(sh,'vm',b+1,grad=1.6,seed=seed+1)
        # 정강이 은빛 판
        plate=poly([(knee[0]+0.4,knee[1]+1.2),(knee[0]+2.3,knee[1]+1.0),(ank[0]+1.5,ank[1]-1.2),(ank[0]+0.2,ank[1]-1.0)])
        cv.part(plate,'sv',2+(b>=3),grad=1.6,sep=False,seed=seed+2)
        # 무릎 가시 (앞으로)
        kn=poly([(knee[0]-1.5,knee[1]-1.8),(knee[0]+2.2,knee[1]-1.5),(knee[0]+4.2,knee[1]+0.3),(knee[0]+1.5,knee[1]+2.0),(knee[0]-1.2,knee[1]+1.4)])
        cv.part(kn,'sv',3,grad=1.4,seed=seed+3)
        cv.put(int(knee[0]+0.5),int(knee[1]),EN[3],glow=True)
        # 뾰족한 쇠신 (앞코가 오른쪽)
        ft=poly([(ank[0]-2.2,ank[1]-0.5),(ank[0]+2.2,ank[1]-0.8),(ank[0]+4.5+toe_dx,ank[1]+1.6),(ank[0]+2,ank[1]+2.4),(ank[0]-2.4,ank[1]+2.2)])
        cv.part(ft,'vm',b+1,grad=1.0,seed=seed+4)
        for x in range(int(ank[0]-1),int(ank[0]+3)): cv.put(x,int(ank[1]-0.6),SV[3])
        return ank
    cv.xf=XF
    lk=P.get('lk',(0,0)); rk=P.get('rk',(0,0)); la=P.get('la',(0,0)); ra=P.get('ra',(0,0))
    a_back=leg(T(30,39),T(28.5+lk[0],46+lk[1]+kb),T(27.5+la[0],52+la[1]+kb*0.3),0,2,60)
    a_front=leg(T(36,39),T(37.5+rk[0],45.5+rk[1]+kb),T(38+ra[0],51.5+ra[1]+kb*0.3),1,3,70)
    # 쇠신 아래 추진 불꽃
    for (a,k) in ((a_back,0),(a_front,1)):
        cv.xf=XF
        n=thrust+(1 if (k+int(ph*8))%2 else 0)
        for j in range(n+1):
            y=a[1]+2.6+j
            c=WHITE if j==0 else (CY[4] if j==1 else (EN[3] if j==2 else EN[2]))
            cv.put(int(a[0]+0.5),int(y),c,glow=True)
            if j<n-1: cv.put(int(a[0]+1.5),int(y),EN[2],glow=True)

    # ---- 허리·도련 (기사의 허리 갑옷) ----
    abd=poly([T(29,30.5),T(37.5,30.5),T(36.5,36.4),T(30,36.4)]); cv.part(abd,'vm',2,grad=1.0,seed=80)
    for y in (32,34):
        for x in range(int(T(30,0)[0]),int(T(37,0)[0])): cv.put(x,int(T(0,y)[1]),VM[1])
    belt=poly([T(27.5,36),T(39.5,36),T(39.5,38.4),T(27.5,38.4)]); cv.part(belt,'sv',3,grad=1.2,seed=81)
    cv.put(*T(33,37),c=EY[3],glow=True); cv.put(*T(34,37),c=EY[4],glow=True)
    sway=P.get('sway',0.0)
    rib=poly([T(32,38.2),T(34.6,38.2),T(35.6+sway,46),T(33.6+sway*1.3,47.5),T(31.4+sway,45.5)])
    for q in rib: cv.put(q[0],q[1],EN[2] if (q[1]+q[0])%3 else EN[3],glow=True)
    tl=poly([T(26.5,38),T(31.5,38.2),T(30,45),T(25.2,43.6)]); cv.part(tl,'vm',3,grad=1.6,seed=82)
    tr=poly([T(35.5,38.2),T(40.6,38),T(42.2,43.8),T(37.4,45)]); cv.part(tr,'vm',4,grad=1.6,seed=83)
    for (x0,x1,y) in ((26.8,31,39),(35.8,40.4,39)):
        for x in range(int(T(x0,0)[0]),int(T(x1,0)[0])+1): cv.put(x,int(T(0,y)[1]),SV[4])

    # ---- 몸통 ----
    tor=poly([T(24.5,18.6),T(42,18.6),T(41,24.5),T(37.6,31.2),T(29,31.2),T(25.6,24.5)]); cv.part(tor,'vm',4,grad=2.0,seed=90)
    # 가슴 위 은빛 테두리, 갈비뼈 같은 판 홈
    for x in range(int(T(25.5,0)[0]),int(T(41.5,0)[0])): cv.put(x,int(T(0,19)[1]),SV[4] if x<T(33,0)[0] else SV[3])
    for (y,x0,x1) in ((27.5,28.5,31),(29,30,31.5),(27.5,35.5,38),(29,35,36.6)):
        for x in range(int(T(x0,0)[0]),int(T(x1,0)[0])+1): cv.put(x,int(T(0,y)[1]),VM[2])
    # 가슴 빛줄 (요그제바의 눈에서 뻗은 회로)
    for (x,y) in ((27,21),(28,22),(29,23),(38,21),(37,22),(36.5,23),(33,30),(33,29)):
        cv.put(*T(x,y),c=EN[3],glow=True)
    # 요그제바의 눈 (가슴 핵)
    ec=T(33,24.6)
    er=ell(ec[0],ec[1],4.0,3.0); cv.part(er,'sv',3,grad=1.2,seed=91)
    sc=ell(ec[0],ec[1],3.0,2.1)
    for q in sc: cv.put(q[0],q[1],VM[0])
    ir=ell(ec[0]+P.get('look',0)*0.6,ec[1],1.9,1.7)
    for q in ir:
        d=math.hypot(q[0]+0.5-ec[0],q[1]+0.5-ec[1])
        cv.put(q[0],q[1],EY[min(5,1+eye)] if d<1.0 else EY[min(5,eye)],glow=eye>=2)
    px_=int(math.floor(ec[0]+P.get('look',0)*0.6+0.5))
    if eye>0:
        for dy in (-1,0,1): cv.put(px_,int(math.floor(ec[1]+0.5))+dy,(20,4,8))
        cv.put(px_-1,int(math.floor(ec[1]-0.5)),EY[5] if eye>=3 else EY[4],glow=True)
    if P.get('eyecrack'):
        for (dx,dy) in ((-2,-1),(-1,0),(1,1),(2,1),(0,-2)): cv.put(int(ec[0]+dx),int(ec[1]+dy),WHITE,glow=True)

    # ---- 머리 (V자 뿔 투구, 눈가리개 틈) ----
    hx,hy=P.get('hdx',0),P.get('hdy',0)
    hdT=lambda x,y:T(x+hx,y+hy)
    neck=rect(*hdT(31,16.5),*hdT(35,19)); cv.part(neck,'vm',1,grad=0.4,seed=95)
    helm=poly([hdT(29,9.2),hdT(36.5,8.8),hdT(38.2,12),hdT(37.6,16.2),hdT(34.5,18),hdT(30,17.2),hdT(28.6,13)])
    cv.part(helm,'vm',4,grad=2.2,seed=96)
    # 뺨·턱 은빛
    chin=poly([hdT(34,14.8),hdT(38,14.2),hdT(37.4,16.4),hdT(34.6,17.6)]); cv.part(chin,'sv',3,grad=1.2,seed=97)
    # V 뿔 (금빛 대신 은빛·보랏빛)
    v1=poly([hdT(32.2,10),hdT(33.6,10.4),hdT(28.5,3.2),hdT(27.6,3.6)]); cv.part(v1,'sv',4,grad=1.6,seed=98,sep=False)
    v2=poly([hdT(33.2,10.4),hdT(34.6,10),hdT(41.5,4.2),hdT(41.4,5.2)]); cv.part(v2,'sv',4,grad=1.6,seed=99,sep=False)
    cv.put(*hdT(33,10.2),c=EY[4],glow=True)
    # 눈가리개 틈
    vis=P.get('visor',2)
    for x in range(int(hdT(32.5,0)[0]),int(hdT(38,0)[0])+1):
        cv.put(x,int(hdT(0,13)[1]),(CY[2+vis] if vis<4 else WHITE) if x>hdT(34,0)[0] else CY[1+vis//2],glow=vis>0)
    # 귀 쪽 감지기
    cv.put(*hdT(30,13),c=EN[3],glow=True); cv.put(*hdT(30,14),c=EN[2],glow=True)

    # ---- 앞쪽 팔 + 칼 ----
    S2=T(42,21.5); E2=T(*P.get('E2',(45,29))); H2=T(*P.get('H2',(46.5,35)))
    sa=P.get('sa',1.05); bl=P.get('blade',22)
    behind=P.get('blade_behind',False)
    def blade():
        if bl<=0: return
        bm,tip=blade_mask(H2,sa,bl,1.7,0.5)
        # 빛 번짐 (반투명)
        glow=set()
        for (x,y) in bm:
            for dx in (-1,0,1):
                for dy in (-1,0,1): glow.add((x+dx,y+dy))
        glow-=bm
        cv.xf=XF
        for q in glow:
            f=cv.fin(q)
            if cv.inb(f) and f not in cv.px: cv.px[f]=EN[2]+(120,)
        for q in bm:
            t=((q[0]+0.5-H2[0])*math.cos(sa)+(q[1]+0.5-H2[1])*math.sin(sa))/bl
            d=abs(-(q[0]+0.5-H2[0])*math.sin(sa)+(q[1]+0.5-H2[1])*math.cos(sa))
            c=WHITE if d<0.55 else (EN[5] if d<1.0 else EN[3])
            if t>0.85: c=EN[4] if d<0.8 else EN[3]
            cv.put(q[0],q[1],c,glow=True)
        # 날밑 (은빛 가로대)
        g=capsule(H2[0]+math.cos(sa+math.pi/2)*2.6+math.cos(sa)*1.2,H2[1]+math.sin(sa+math.pi/2)*2.6+math.sin(sa)*1.2,
                  H2[0]-math.cos(sa+math.pi/2)*2.6+math.cos(sa)*1.2,H2[1]-math.sin(sa+math.pi/2)*2.6+math.sin(sa)*1.2,0.8,0.8)
        cv.part(g,'sv',4,grad=1.0,sep=False,seed=101)
        cv.put(int(H2[0]+math.cos(sa)*1.2+0.5),int(H2[1]+math.sin(sa)*1.2+0.5),EY[4],glow=True)
    if behind: blade()
    ua2=capsule(S2[0],S2[1],E2[0],E2[1],2.3,2.1); cv.part(ua2,'vm',4,grad=1.2,seed=102)
    fa2=capsule(E2[0],E2[1],H2[0],H2[1],2.4,2.9); cv.part(fa2,'vm',5,grad=1.4,seed=103)
    gp=capsule(E2[0]+(H2[0]-E2[0])*0.45,E2[1]+(H2[1]-E2[1])*0.45,H2[0],H2[1],1.3,1.6); cv.part(gp,'sv',3,grad=1.2,sep=False,seed=104)
    fist=ell(H2[0],H2[1],2.2,2.0); cv.part(fist,'vm',4,grad=1.0,seed=105)
    if not behind: blade()
    # 앞쪽 어깨 받이 (크고 날카로움)
    pf=poly([T(38.5,17.2),T(47,16.4),T(49.6,20.5),T(47.5,25.5),T(41,24.4),T(38.4,21)])
    cv.part(pf,'vm',5,grad=1.8,seed=106)
    spf=poly([T(44,16.8),T(49.5,11.5),T(48,17.2)]); cv.part(spf,'sv',4,grad=1.2,seed=107)
    for x in range(int(T(39,0)[0]),int(T(47.5,0)[0])): cv.put(x,int(T(0,17.4)[1]),SV[5] if x<T(44,0)[0] else SV[4])
    for (x,y) in ((44,22),(45,22),(46,21.8)): cv.put(*T(x,y),c=EN[3],glow=True)
    # 어깨 뒤 추진구 (빛)
    if P.get('boost',0):
        for j in range(P['boost']+2):
            cv.put(*T(38.2-j,17.8+j*0.3),c=WHITE if j==0 else EN[4-min(2,j//2)],glow=True)

    # ---- 덧그림 효과 ----
    for (x,y,c,g) in P.get('fx',[]): cv.put(x,y,c,glow=g)
    cv.xf=None
    cv.spill(radius=2.4,amt=0.32,col=EN[3])
    im=cv.img()
    for (x,y,c,a) in P.get('afx',[]):
        if 0<=x<W and 0<=y<H and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

if __name__=='__main__':
    im=draw(dict(ph=0.0,eye=3,thrust=1,halo=0.1,fins=0.0))
    preview(im,8,(36,30,48,255)).save('knight_idle0.png')
    print('ok')
