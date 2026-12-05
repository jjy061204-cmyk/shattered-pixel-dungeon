from eng import *
W=H=64
OX,OY=8,14
ST=R['st']; DS=R['ds']; GD=R['gd']; MS=R['ms']; TL=R['tl']
WHITE=(250,255,246)

def core_cols(c):
    return [(TL[0],TL[0],TL[1]),(TL[1],TL[2],TL[2]),(TL[2],TL[3],TL[3]),(TL[2],TL[3],TL[4]),(TL[3],TL[4],TL[5])][c]

def draw(P):
    cv=Cv(W,H); cv.off=(OX,OY)
    bx=P.get('bx',0); by=P.get('by',0); k=P.get('knee',0)
    ty=by+k
    hx,hy=bx+P.get('hdx',0), ty+P.get('hdy',0)
    core=P.get('core',1); eyes=P.get('eyes',2); flow=P.get('flow',0.0)
    phase=P.get('halo',0.0); hdrop=P.get('hdrop',0); hflare=P.get('hflare',False)
    cracks=P.get('crack',0)
    nospill=cv.nosp
    lit=core>=1
    lean=P.get('lean',0); tilt=P.get('tilt',0)
    def XF(p):
        x,y=p
        return (int(x+round(lean*(30+ty-y)/22.0)), int(y+round(tilt*(x-24-bx)/14.0)))
    def XFf(p):
        x,y=p
        return (x+lean*(30+ty-y)/22.0, y+tilt*(x-24-bx)/14.0)
    def NS(p): nospill.add(cv.fin(p))
    def NSM(m):
        for p in m: NS(p)
    cv.xf=XF

    # ---- 등 뒤에 떠 있는 룬 비석 넷 ----
    if not P.get('nohalo'):
        cv.xf=None
        mph=P.get('mono',phase)
        for n,(mx,mcy,hh,hw,b) in enumerate(((-2.5,5,7.5,2.3,5),(50.5,5,7.5,2.3,4),(-4.5,23,5.5,1.9,4),(52.5,23,5.5,1.9,3))):
            bob=round(1.3*math.sin(2*math.pi*mph+n*1.9))
            mx=mx+bx*0.5+P.get('monodx',0)*(1 if n%2 else -1); cy_=mcy+bob+hdrop*(1.5+n*0.4)+P.get('monody',0)
            mm=poly([(mx+0.5,cy_-hh),(mx+0.5+hw,cy_-hh+3.2),(mx+0.5+hw,cy_+hh-3.2),(mx+0.5,cy_+hh),(mx+0.5-hw,cy_+hh-3.2),(mx+0.5-hw,cy_-hh+3.2)])
            cv.part(mm,'st',b,grad=2.2,seed=70+n)
            for (x,y) in mm:
                if y<cy_-hh+2: cv.put(x,y,GD[3] if x<=mx else GD[2]); NS((x,y))
            for y in range(int(cy_-hh+4),int(cy_+hh-3)):
                cv.put(int(mx),y,(TL[3] if (y+n)%3==0 else TL[2]) if lit else TL[0],glow=lit and hdrop==0)
            mossify(cv,mm,seed=80+n,amt=0.5,drip=0.2)
        cv.xf=XF
    # ---- 머리 뒤 룬 바퀴 (겹고리 + 햇살 가시) ----
    if not P.get('nohalo'):
        hcx,hcy=24+hx,9.6+hy+hdrop
        outer=set()
        for y in range(int(hcy-17),int(hcy+17)):
            for x in range(int(hcx-17),int(hcx+17)):
                d=math.hypot(x+0.5-hcx,(y+0.5-hcy))
                if 13.0<=d<=14.0: outer.add((x,y))
        cv.part(outer,'gd',2,grad=2.0,sep=False,rim=False)
        for q in outer: NS(q)
        for i in range(12):
            a=(-phase*1.5+i)/12*2*math.pi
            cv.put(int(math.floor(hcx+13.5*math.cos(a))),int(math.floor(hcy+13.5*math.sin(a))),WHITE if hflare else TL[2],glow=hdrop==0)
        for i in range(8):
            a=(phase+i+0.5)/8*2*math.pi
            for t in (11.4,12.3):
                q=(int(math.floor(hcx+t*math.cos(a))),int(math.floor(hcy+t*math.sin(a))))
                cv.put(q[0],q[1],GD[2]); NS(q)
        for adeg,ln in ((-90,5.5),(-52,4),(-128,4),(-18,3.2),(-162,3.2)):
            a=math.radians(adeg); px_,py_=-math.sin(a),math.cos(a)
            sp=poly([(hcx+(14)*math.cos(a)+px_*1.5,hcy+14*math.sin(a)+py_*1.5),(hcx+14*math.cos(a)-px_*1.5,hcy+14*math.sin(a)-py_*1.5),(hcx+(14+ln)*math.cos(a),hcy+(14+ln)*math.sin(a))])
            cv.part(sp,'gd',3,grad=1.6,sep=False)
            for q in sp: NS(q)
        hcx,hcy=24+hx,9.6+hy+hdrop
        ring=set()
        for y in range(int(hcy-13),int(hcy+13)):
            for x in range(int(hcx-13),int(hcx+13)):
                d=math.hypot(x+0.5-hcx,(y+0.5-hcy))
                if 9.4<=d<=10.9: ring.add((x,y))
        cv.part(ring,'gd',2,grad=2.0,sep=False,rim=False)
        for (x,y) in ring:
            NS((x,y))
            d=math.hypot(x+0.5-hcx,y+0.5-hcy)
            if d>10.4: cv.put(x,y,GD[1])
            elif d<9.9 and y<hcy: cv.put(x,y,GD[3])
        for i in range(8):
            a=(phase+i)/8*2*math.pi-math.pi/2
            x=int(math.floor(hcx+10.1*math.cos(a))); y=int(math.floor(hcy+10.1*math.sin(a)))
            cv.put(x,y,WHITE if hflare else (TL[3] if i%2==0 else TL[2]),glow=hdrop==0)

    # ---- 다리 (짧고 굵음) ----
    def leg(side,lift,dx):
        hipx=18.5 if side<0 else 29.5
        hip=(hipx+bx, 32+ty)
        ank=(hipx+side*0.8+dx, 43.6-lift)
        kx,ky=ik(hip,ank,5.9,5.9,side)
        b=4 if side<0 else 3
        th=capsule(hip[0],hip[1],kx,ky,4.2,3.6); cv.part(th,'st',b,seed=11+side,grad=1.2)
        sh=capsule(kx,ky,ank[0],ank[1],3.4,3.9); cv.part(sh,'st',b,seed=13+side,grad=1.2)
        plate=capsule(kx,ky+1.5,ank[0],ank[1]-2,2.0,2.5); cv.part(plate,'st',b+1,seed=14+side,grad=1.6,sep=False)
        cv.put(int((kx+ank[0])/2),int((ky+ank[1])/2+1),TL[2],glow=lit); cv.put(int((kx+ank[0])/2),int((ky+ank[1])/2+2),TL[1],glow=lit)
        kn=poly([(kx-3.0,ky-1.6),(kx+3.0,ky-1.6),(kx+2.4,ky+2.0),(kx,ky+2.8),(kx-2.4,ky+2.0)])
        cv.part(kn,'st',b+2,seed=15+side,grad=1.4)
        for x in range(int(round(kx))-2,int(round(kx))+3): cv.put(x,int(round(ky-1.6)),GD[3] if x<kx else GD[2])
        for x in range(int(round(ank[0]))-3,int(round(ank[0]))+4):
            q=(x,int(round(ank[1]-1.5)))
            if q in sh: cv.put(q[0],q[1],GD[3] if x<ank[0] else GD[1]); NS(q)
        for y in range(int(hip[1])+1,int(ky)-1,2):
            q=(int(round(hip[0]-side*1.5)),y)
            if q in th and y%4==1: cv.put(q[0],q[1],ST[b-1])
        fx=ank[0]; fy=ank[1]
        ft=poly([(fx-4.4,fy-0.6),(fx+4.4,fy-0.6),(fx+5.6,fy+3.6),(fx-5.4,fy+3.6)])
        cv.part(ft,'st',b,seed=17+side,grad=0.8)
        for j in (-2,0,2):
            cv.put(int(round(fx+j*1.6)),int(fy+3.3),ST[2])
        mossify(cv,{p for p in ft if p[1]<=fy+0.5},seed=19+side,amt=0.5,drip=0)
    cv.xf=None
    leg(-1,P.get('lf',0),P.get('ldx',0)); leg(1,P.get('rf',0),P.get('rdx',0))

    # ---- 허리 ----
    pel=poly([(15.5,29),(32.5,29),(32,34),(16,34)]); pel=shift(pel,bx,ty)
    cv.part(pel,'ds',3,seed=21,grad=1.2)
    for x0 in (16.5,22.2,27.9):
        pl=poly([(x0+bx,30+ty),(x0+3.6+bx,30+ty),(x0+3.2+bx,33.2+ty),(x0+0.4+bx,33.2+ty)])
        cv.part(pl,'gd',3,grad=1.4,sep=True)
    sw=P.get('vine',0)*0.7
    tb=min(45.0,44+ty); tm=min(44.0,40+ty)
    tab=poly([(20.3+bx,32.6+ty),(27.7+bx,32.6+ty),(28+bx*0.5+sw,tm),(24+bx*0.5+sw*1.4,tb),(20+bx*0.5+sw,tm)])
    cv.part(tab,'cl',2,grad=1.6,seed=22)
    for (x,y) in tab:
        if (x,y+1) not in tab or (x-1,y) not in tab and y>34+ty or (x+1,y) not in tab and y>34+ty: cv.put(x,y,GD[2] if x<24+bx else GD[1]); NS((x,y))
    ex,ey=int(24+bx*0.7+sw*0.5),int(min(36.5+ty,tm-3))
    for (dx,dy,c) in ((0,-1,TL[2]),(-1,0,TL[2]),(1,0,TL[2]),(0,1,TL[2]),(0,0,TL[4]),(0,2,GD[3])):
        cv.put(ex+dx,ey+dy,c,glow=lit and c!=GD[3])

    # ---- 몸통 ----
    cv.xf=XF
    tor=poly([(10,14),(38,14),(36.5,20),(33.2,29.6),(14.8,29.6),(11.5,20)]); tor=shift(tor,bx,ty)
    cv.part(tor,'st',4,seed=23,grad=2.2)
    # 배: 가로 석판 세 줄 (오목하게 어둡고 윗선 밝게)
    for n,(y0,x0,x1) in enumerate(((25.0,15.8,32.2),(27.4,16.6,31.4))):
        seg=poly([(x0,y0),(x1,y0),(x1-0.3,y0+2.3),(x0+0.3,y0+2.3)]); seg=shift(seg,bx,ty)
        cv.part(seg,'st',5-n,seed=26+n,grad=0.8)
    # 가슴판 두 장
    for (pts,sd,b) in (([(11.5,14.4),(21.6,15),(20.6,22.6),(15,23.4),(12.6,19)],24,6),
                       ([(26.4,15),(36.5,14.4),(35.4,19),(33,23.4),(27.4,22.6)],25,5)):
        pec=poly(pts); pec=shift(pec,bx,ty)
        cv.part(pec,'st',b,seed=sd,grad=1.6)
        for (x,y) in pec:
            if (x,y+1) not in pec: cv.put(x,y,GD[2] if x<24+bx else GD[1]); NS((x,y))
    for (x,y) in ((13,16),(20,16),(28,16),(35,16),(15,22),(33,22)): cv.put(x+bx,y+ty,GD[4])
    CR=[(14,16,5,1),(34,17,5,2),(18,23,3,3),(30,24,4,4),(20,15,3,5)]
    for i in range(min(cracks,len(CR))):
        x,y,n,sd=CR[i]; crack(cv,tor,x+bx,y+ty,n,sd)
        if P.get('leak'):
            for (px,py) in line(x+bx,y+ty,x+bx,y+ty+n-1):
                if (px,py) in tor: cv.put(px,py,TL[2],glow=True)

    # ---- 가슴 핵 + 회로 ----
    cx0,cy0=24+bx,21+ty
    for path in ([(cx0-6,cy0),(cx0-8,cy0+2),(cx0-8,cy0+5)],[(cx0+6,cy0),(cx0+8,cy0+2),(cx0+8,cy0+5)]):
        seen=[]
        for a,b2 in zip(path,path[1:]):
            for q in sorted(line(a[0],a[1],b2[0],b2[1]),key=lambda q:abs(q[0]-a[0])+abs(q[1]-a[1])):
                if q not in seen: seen.append(q)
        for j2,q in enumerate(seen):
            s_=j2/max(1,len(seen)-1); d=min(abs(s_-flow),abs(s_-flow+1),abs(s_-flow-1))
            cv.put(q[0],q[1],(TL[3] if d<0.2 else TL[1]) if lit else TL[0],glow=lit)
    op=P.get('open',0)
    fr=5.6+op*1.5
    def dia(r): return poly([(cx0+0.5,cy0+0.5-r),(cx0+0.5+r,cy0+0.5),(cx0+0.5,cy0+0.5+r),(cx0+0.5-r,cy0+0.5)])
    outer=dia(fr); cv.part(outer,'gd',2,grad=1.6,sep=True); NSM(outer)
    inner=dia(fr-1.3); cv.part(inner,'gd',4,grad=1.4,sep=False)
    gr=fr-2.4+op*0.6
    c1,c2,c3=core_cols(core)
    for p in dia(gr):
        d=abs(p[0]-cx0)+abs(p[1]-cy0)
        cv.put(p[0],p[1],c3 if d<=gr*0.34 else (c2 if d<=gr*0.7 else c1),glow=lit)
    if core>=2: cv.put(cx0-1,cy0-1,TL[5] if core>=3 else TL[4],glow=True)
    for (dx,dy) in ((0,-fr-0.5),(fr+0.5,0),(0,fr+0.5),(-fr-0.5,0)):
        q=(int(round(cx0+dx)),int(round(cy0+dy))); cv.put(q[0],q[1],GD[5]); NS(q)
    if op>0:
        for (dx,dy) in ((-1,-1),(1,-1),(1,1),(-1,1)):
            for t in range(8,11):
                cv.put(int(cx0+dx*t),int(cy0+dy*t*0.75),TL[3] if t<10 else TL[2],glow=True)

    # ---- 머리 (어깨 사이로 낮게) ----
    neck=rect(20+hx,13+hy,28+hx,15+hy); cv.part(neck,'ds',2,grad=0)
    gorget=poly([(18.4,14.2),(29.6,14.2),(28.2,16.8),(24,17.6),(19.8,16.8)]); gorget=shift(gorget,bx,ty)
    cv.part(gorget,'gd',2,grad=1.8,sep=True); NSM(gorget)
    for x in (21,24,27): cv.put(x+bx,15+ty,GD[4])
    head=poly([(19,5.6),(29,5.6),(30.6,9.4),(29.8,15),(18.2,15),(17.4,9.4)]); head=shift(head,hx,hy)
    cv.part(head,'st',5,seed=31,grad=2.0)
    for y in range(6,9): cv.put(24+hx,y+hy,ST[8] if y<8 else ST[7])
    for x in range(18,31):
        p=(x+hx,9+hy)
        if p in head: cv.put(p[0],p[1],ST[7] if x<24 else ST[6])
    for x in range(18,31):
        for y in (10,11):
            p=(x+hx,y+hy)
            if p in head: cv.put(p[0],p[1],DS[0] if y==10 else DS[1]); NS(p)
    ecol={0:(DS[2],DS[1]),1:(TL[1],TL[0]),2:(TL[3],TL[1]),3:(TL[4],TL[2]),4:(WHITE,TL[3])}[eyes]
    lk=P.get('look',0)
    for (ex0,ex1) in ((20+lk,22+lk),(26+lk,28+lk)):
        for x in range(ex0,ex1+1): cv.put(x+hx,10+hy,ecol[0] if x!=ex0 else ecol[1],glow=eyes>0)
        cv.put(ex0+1+hx,11+hy,ecol[1],glow=eyes>1)
    for x in range(20,29,2):
        cv.put(x+hx,13+hy,ST[3]); cv.put(x+hx,14+hy,ST[4])
    if cracks>=5: crack(cv,head,28+hx,6+hy,4,9)
    band=rect(19+hx,4.6+hy,29+hx,5.6+hy); cv.part(band,'gd',3,grad=0.8,sep=False)
    for (sx,top,w) in ((24,-0.6,1.7),(20.3,2,1.1),(27.7,2,1.1)):
        sp=poly([(sx+0.5+hx,top+hy),(sx+w+0.9+hx,4.8+hy),(sx-w+0.1+hx,4.8+hy)])
        cv.part(sp,'gd',3,grad=1.6,sep=False)
    for sd in (-1,1):
        fin=poly([(24.5+sd*5.0+hx,6.2+hy),(24.5+sd*6.8+hx,4.2+hy),(24.5+sd*10+hx,-0.5+hy),(24.5+sd*7.6+hx,6.6+hy)])
        cv.part(fin,'gd',3,grad=1.8,sep=False)
        for q in fin: NS(q)
    cv.put(24+hx,0+hy,GD[5]); cv.put(24+hx,4+hy,TL[3],glow=eyes>0)
    mossify(cv,{p for p in head if p[1]<=7+hy and p[0]<22+hx},seed=33,amt=0.5,drip=0.2)

    # ---- 팔 (크고 무거움, 주먹이 땅 가까이) ----
    def arm(side,fist,elb=None):
        shx=9.5 if side<0 else 38.5
        sh=XFf((shx+bx, 19+ty))
        if elb is None: elb=ik(sh,fist,10.0,11.5,side*P.get('bendL' if side<0 else 'bendR',1))
        b=5 if side<0 else 4
        ua=capsule(sh[0],sh[1],elb[0],elb[1],4.0,3.4); cv.part(ua,'st',b,seed=41+side,grad=1.4)
        ej=ell(elb[0],elb[1],2.6,2.6); cv.part(ej,'ds',3,grad=0)
        dx,dy=fist[0]-elb[0],fist[1]-elb[1]; L=math.hypot(dx,dy) or 1
        ux,uy=dx/L,dy/L; nx,ny=-uy,ux
        wr=(fist[0]-ux*3.4, fist[1]-uy*3.4)
        fa=capsule(elb[0],elb[1],wr[0],wr[1],3.3,4.2); cv.part(fa,'st',b,seed=43+side,grad=1.4)
        for t in (0.55,0.7):
            px=elb[0]+(wr[0]-elb[0])*t; py=elb[1]+(wr[1]-elb[1])*t
            for u in range(-6,7):
                q=(int(math.floor(px+nx*u*0.75)),int(math.floor(py+ny*u*0.75)))
                if q in fa: cv.put(q[0],q[1],GD[4] if u*side>2 else GD[3] if u*side>-1 else GD[1]); NS(q)
        bm=(int(math.floor(elb[0]+(wr[0]-elb[0])*0.63)),int(math.floor(elb[1]+(wr[1]-elb[1])*0.63)))
        cv.put(bm[0],bm[1],TL[3],glow=True)
        fm=ell(fist[0],fist[1],5.2,4.8); cv.part(fm,'st',b+1,seed=45+side,grad=1.8)
        # 손가락: 진행 방향 앞쪽에 네 마디
        for j in (-2.4,-0.8,0.8,2.4):
            for t in (1.5,2.8,3.8):
                q=(int(math.floor(fist[0]+nx*j*1.25+ux*t)),int(math.floor(fist[1]+ny*j*1.25+uy*t)))
                if q in fm:
                    cv.put(q[0],q[1],ST[2] if t>3 else ((GD[4] if abs(j)<1 else GD[3]) if t<2 else ST[b]))
                    if t<2: NS(q)
            q=(int(math.floor(fist[0]+nx*(j+0.8)*1.25+ux*2.6)),int(math.floor(fist[1]+ny*(j+0.8)*1.25+uy*2.6)))
            if q in fm and j<2: cv.put(q[0],q[1],ST[2])
        q=(int(math.floor(fist[0]-side*3.4)),int(math.floor(fist[1]-1)))
        if q in fm: cv.put(q[0],q[1],ST[3])
        return fm
    Lf=P.get('L',(6.5,39)); Rf=P.get('R',(41.5,39))
    def rock(front):
        rk=P.get('rock')
        if not rk or bool(rk[3] if len(rk)>3 else True)!=front: return
        cv.xf=None
        rm=ell(rk[0],rk[1],rk[2],rk[2]*0.86)
        rm-={(int(rk[0]-rk[2]+1),int(rk[1]-rk[2]*0.86)),(int(rk[0]+rk[2]-2),int(rk[1]+rk[2]*0.86-1))}
        cv.part(rm,'st',5,rough=0.12,seed=91,grad=2.6)
        crack(cv,rm,int(rk[0]-1),int(rk[1]-rk[2]*0.5),int(rk[2]),92)
        crack(cv,rm,int(rk[0]+2),int(rk[1]),int(rk[2]*0.6),93)
        mossify(cv,rm,seed=94,amt=0.35,drip=0.1)
    def pauldrons():
        for (side,sd,b,fl) in ((-1,51,6,0.2),(1,52,5,0.1)):
            cx=9.6 if side<0 else 38.4
            m=lambda x: cx+side*x
            pd=poly([(m(-7.2),14),(m(-4.2),8.6),(m(3.6),8.0),(m(7.6),11.6),(m(8),16),(m(-6),18),(m(-7.8),16.6)]); pd=shift(pd,bx,ty)
            cv.part(pd,'st',b,seed=sd,grad=2.4)
            horn=poly([(m(1.5),9.2),(m(6.2),11.5),(m(9.2),1.5)]); horn=shift(horn,bx,ty)
            cv.part(horn,'st',b+1,seed=sd+3,grad=2.0)
            for q in horn:
                if q[1]<=4+ty: cv.put(q[0],q[1],GD[4] if q[1]<=2+ty else GD[3]); NS(q)
            pd2=poly([(m(-7.6),16.4),(m(7.8),15.2),(m(6.8),20.6),(m(-6.6),21.6)]); pd2=shift(pd2,bx,ty)
            cv.part(pd2,'st',b-1,seed=sd+1,grad=1.4)
            for p in pd2:
                if (p[0],p[1]+1) not in pd2: cv.put(p[0],p[1],GD[2] if (p[0]-bx<cx)==(side<0) else GD[1]); NS(p)
            gx,gy=int(round(cx+side*0.5+bx)),int(round(12+ty))
            for (ddx,ddy,c) in ((0,0,TL[3]),(-1,0,TL[1]),(1,0,TL[1]),(0,-1,TL[2]),(0,1,TL[2]),(-2,1,TL[0]),(2,1,TL[0]),(-1,-2,TL[0]),(1,-2,TL[0])):
                cv.put(gx+ddx,gy+ddy,c,glow=lit or c==TL[0])
            for (ddx,ddy) in ((-2,-1),(2,-1),(-1,2),(1,2)):
                if (gx+ddx,gy+ddy) in pd: cv.put(gx+ddx,gy+ddy,ST[2])
            mossify(cv,pd,seed=sd+7,amt=0.92,drip=0.4,flowers=fl)
        vs=P.get('vine',0)
        for (vx,ln) in ((4,9),(7,12),(11,7)):
            for j2 in range(ln):
                x=vx+bx+int(round(vs*j2/ln)); y=21+ty+j2
                cv.put(x,y,MS[1] if j2%3 else MS[2])
                if j2%3==1: cv.put(x+1,y,MS[3])
                if j2==ln-1: cv.put(x,y+1,MS[4])
    rock(False)
    if P.get('arms_behind_pauldron',True):
        cv.xf=None; arm(-1,Lf,P.get('Lel')); arm(1,Rf,P.get('Rel')); cv.xf=XF; pauldrons()
    else:
        cv.xf=XF; pauldrons(); cv.xf=None; arm(-1,Lf,P.get('Lel')); arm(1,Rf,P.get('Rel'))
    cv.xf=None
    rock(True)

    for (x,y,c,g) in P.get('fx',[]):
        cv.put(x,y,c,glow=g)
    cv.spill(radius=2.2,amt=0.24,skip=nospill)
    im=cv.img()
    for (x,y,c,a) in P.get('afx',[]):
        x+=OX; y+=OY
        if 0<=x<W and 0<=y<H and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

# ===================== 프레임 =====================
DUST=(160,154,130)
SIN=lambda i,n,ph=0.0: math.sin(2*math.pi*(i-ph)/n)
def rnd(v): return int(round(v))

def idle(i):
    # 숨쉬기: 가슴이 먼저 오르고, 머리와 팔이 한 박자 늦게 따라옴. 몸무게가 살짝 옮겨 감
    br=[0,0,-1,-1,-1,-1,0,0]; b=br[i]; bp=br[(i-1)%8]
    sway=[0,0,0,1,1,1,0,0][i]
    return draw(dict(by=b,hdy=bp-b,lean=sway*0.9,core=[1,1,2,3,3,2,2,1][i],eyes=[2,2,2,3,3,3,2,2][i],
                     halo=i/8,flow=i/8,vine=[0,0,0,1,1,1,0,0][(i-1)%8],
                     L=(6.5+sway*0.5,39+bp),R=(41.5+sway*0.5,39+bp)))

def walk(i):
    # 무거운 걸음: 진행 방향으로 살짝 숙인 채 한 발씩 낮게 떼었다 쿵 디딤. 몸통·팔은 흔들지 않음
    lf=[0,1,2,0,0,0,0,0][i]; rf=[0,0,0,0,0,1,2,0][i]
    by=[0,0,0,1,0,0,0,1][i]; pb=[1,0,0,0,1,0,0,0][i]
    afx=[]
    if i in (3,7):
        foot=(19,46) if i==3 else (30,46)
        for (dx,dy) in ((-6,0),(-7,-1),(6,0),(7,-1)): afx.append((foot[0]+dx,foot[1]+dy,DUST,170))
    return draw(dict(by=by,lf=lf,rf=rf,lean=1,core=2,eyes=2,halo=i/8,flow=i/8,hdy=pb-by if by==0 else 0,
                     L=(6.5,39+pb),R=(41.5,39+pb),vine=-1,afx=afx))

def arc(p0,p1,bulge,n=10):
    out=[]
    for j in range(n+1):
        t=j/n; x=p0[0]+(p1[0]-p0[0])*t; y=p0[1]+(p1[1]-p0[1])*t
        dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L=math.hypot(dx,dy) or 1
        k=math.sin(math.pi*t)*bulge
        out.append((rnd(x-dy/L*k),rnd(y+dx/L*k),t))
    return out

def punch(i):
    # 몸을 틀어 뒤로 젖혔다가(예비 동작) 큰 호를 그리며 내려찍고, 반동으로 눌렸다가 일어남
    cfg=[
      dict(bx=-1,lean=-2,tilt=-1.5,knee=1,R=(43,14),L=(11,31),eyes=3,core=2,vine=1),
      dict(bx=-2,lean=-3,tilt=-2.2,knee=2,R=(42,9.5),L=(13,29),eyes=4,core=3,vine=2,hdx=-1),
      dict(bx=1,lean=1,tilt=1,knee=1,R=(42.5,23),L=(7,34),eyes=4,core=3,vine=0),
      dict(bx=2,lean=3,tilt=2.6,knee=3,R=(39,39.5),L=(4.5,28),eyes=4,core=4,vine=-2,hdx=1),
      dict(bx=2,lean=3,tilt=2.6,knee=4,R=(39,40.5),L=(5,29),eyes=4,core=3,vine=-3,hdx=1,hdy=1),
      dict(bx=1,lean=1.5,tilt=1,knee=2,R=(41,39),L=(6,35),eyes=3,core=2,vine=-1),
      dict(by=-1,lean=0,R=(41.5,38),L=(6.5,38),eyes=2,core=2,vine=1),
    ][i]
    fx=[]; afx=[]
    if i==2:
        for (x,y,t) in arc((45,8),(46,20),-3): afx.append((x,y,(236,242,226),rnd(60+150*t)))
        for (x,y,t) in arc((47,10),(47,19),-2): afx.append((x,y,(236,242,226),rnd(40+90*t)))
    if i==3:
        for (x,y,t) in arc((46,22),(45,36),-2): afx.append((x,y,(236,242,226),rnd(50+140*t)))
        for (dx,dy,c) in ((6,-3,GD[5]),(7,0,WHITE),(6,3,GD[4]),(-6,2,WHITE),(-7,-1,GD[4]),(0,6,WHITE),(4,5,GD[5]),(-4,5,GD[3])):
            fx.append((39+dx,40+dy,c,True))
    if i==4:
        for (dx,dy) in ((8,2),(9,0),(-8,3),(-9,1),(7,-3),(-7,-2),(3,6),(-3,6)): afx.append((39+dx,41+dy,DUST,200))
        for (dx,dy) in ((6,-6),(-6,-5),(9,-3)): fx.append((39+dx,41+dy,ST[5],False))
    if i==5:
        for (dx,dy) in ((9,1),(-9,2),(7,-5),(-7,-4)): afx.append((40+dx,41+dy,DUST,110))
    cfg.update(dict(fx=fx,afx=afx,halo=0.12*i,flow=0.2*i))
    return draw(cfg)

def lift(i):
    # 바닥의 돌을 움켜쥐고 뽑아 머리 위로 들어 올림
    cfg=[
      dict(knee=4,hdy=1,L=(17,41.5),R=(31,41.5),eyes=3,core=2,lean=0.5,vine=1),
      dict(knee=5,hdy=2,L=(18,42),R=(30,42),eyes=3,core=3,rock=(24,43,3.6,True),vine=1),
      dict(knee=2,by=0,hdy=0,lean=-1,L=(15.5,30),R=(32.5,30),eyes=4,core=3,rock=(24,29.5,6.2,True),vine=-1),
      dict(knee=3,lean=-1,L=(15,8.5),R=(33,8.5),Lel=(6,13.5),Rel=(42,13.5),eyes=4,core=4,rock=(24,5.8,6.2,False),hflare=True,vine=-2,
           arms_behind_pauldron=False),
    ][i]
    fx=[]; afx=[]
    if i==1:
        for (x,y) in ((14,46),(15,45),(33,45),(34,46),(21,46),(27,46),(12,47),(36,47)): fx.append((x,y,TL[3],True))
        for (x,y) in ((11,44),(37,44),(9,46),(39,46)): afx.append((x,y,DUST,200))
    if i==2:
        for (x,y) in ((20,38),(28,39),(23,41),(17,42),(31,42),(25,44)): fx.append((x,y,ST[4],False))
        for (x,y) in ((22,45),(26,45),(24,46)): afx.append((x,y,DUST,160))
    cfg.update(dict(fx=fx,afx=afx,halo=0.1*i,flow=0.2*i))
    return draw(cfg)

def hold(i):
    d=[0,1][i]
    return draw(dict(knee=3+d,lean=-1-d*0.6,L=(15,8.5+d),R=(33,8.5+d),Lel=(6,13.5+d),Rel=(42,13.5+d),eyes=4,core=[4,3][i],
                     rock=(24-d*0.5,5.8+d,6.2,False),hflare=True,vine=-2+d,halo=0.5+i*0.06,flow=0.5*i,
                     arms_behind_pauldron=False))

def throw(i):
    cfg=[
      dict(lean=-3,tilt=-1,knee=3,L=(12.5,9.5),R=(30.5,8.5),Lel=(4.5,14.5),Rel=(40,13),rock=(21.5,6,6.2,False),eyes=4,core=4,vine=-3,
           arms_behind_pauldron=False,hdx=-1),
      dict(bx=2,lean=3,tilt=1.5,knee=2,L=(20,17),R=(38.5,15),eyes=4,core=4,vine=2,hdx=1,arms_behind_pauldron=False),
      dict(bx=2,lean=3,tilt=2,knee=3,L=(17,35),R=(38,37),eyes=3,core=3,vine=3,hdx=1,hdy=1,arms_behind_pauldron=False),
      dict(bx=1,lean=1,knee=1,L=(8,38.5),R=(41,39),eyes=2,core=2,vine=1),
    ][i]
    afx=[]
    if i==1:
        for off in (0,3,6):
            for (x,y,t) in arc((20+off,2),(40+off*0.4,8+off),-4,14): afx.append((x,y,(236,242,226),rnd(40+150*t)))
    cfg.update(dict(afx=afx,halo=0.6+0.1*i,flow=0.25*i))
    return draw(cfg)

def charge(i):
    # 가슴을 내밀고 두 팔을 벌려 버티며 핵에 빛을 모음 (잔떨림)
    fx=[]
    r=[13,10.5,8,6][i]
    for j in range(10):
        a=j/10*2*math.pi+i*0.45
        fx.append((rnd(24+r*math.cos(a)),rnd(21+r*0.8*math.sin(a)),TL[3] if j%2 else TL[4],True))
        if i<3: fx.append((rnd(24+(r+2)*math.cos(a)),rnd(21+(r+2)*0.8*math.sin(a)),TL[1],True))
    jit=[0,1,0,-1][i]
    return draw(dict(by=-1,bx=jit*0,lean=-1+jit*0.5,knee=[1,1,0,0][i],core=4,eyes=4,open=[0.6,0.8,1.0,1.2][i],
                     L=(5.5,29-jit),R=(42.5,29+jit),hflare=True,halo=i/4*0.5,flow=i/4,fx=fx,vine=jit))

def fire(i):
    # 발사 반동으로 윗몸이 뒤로 밀렸다가 돌아옴
    fx=[]
    if i<=1:
        R1=[9,7][i]
        for j in range(12):
            a=j/12*2*math.pi
            for t in range(5,R1+1):
                fx.append((rnd(24+t*math.cos(a)),rnd(21+t*0.85*math.sin(a)),WHITE if t<7 else TL[4],True))
    return draw(dict(by=[1,1,0,0][i],knee=[1,2,1,0][i],lean=[-2,-3,-1.5,0][i],core=[4,4,3,2][i],eyes=[4,4,3,2][i],
                     open=[1.4,1.1,0.5,0][i],hdy=[0,-1,0,0][i],
                     L=[(4.5,27),(5,26),(6,33),(6.5,38)][i],R=[(43.5,27),(43,26),(42,33),(41.5,38)][i],
                     hflare=i<2,halo=0.6+i*0.1,flow=0.5,fx=fx,vine=[2,3,1,0][i]))

def sparks(seed,n):
    rr=random.Random(seed); out=[]
    for _ in range(n):
        a=rr.random()*2*math.pi; r=rr.uniform(5,12)
        out.append((rnd(24+r*math.cos(a)),rnd(26+r*0.8*math.sin(a)),rr.choice((WHITE,TL[4],TL[3],GD[5])),True))
    return out

def stagger(i):
    # 되돌아온 광선에 핵이 과부하: 뒤로 젖혀졌다가 무릎을 꿇음
    cfg=[
      dict(lean=-3.5,tilt=-1,by=-1,hdy=-1,hdx=-1,L=(4.5,24),R=(43.5,22),core=4,eyes=4,open=1.4,hflare=True,vine=3,fx=sparks(1,10)),
      dict(lean=1,knee=4,hdy=2,L=(9,40),R=(39,40.5),core=3,eyes=2,open=1.0,hdrop=2,vine=-2,fx=sparks(2,6)),
    ][i]
    cfg.update(dict(halo=0.2*i))
    return draw(cfg)

def stun(i):
    return draw(dict(knee=6,lean=[1.5,1.5,2,1.5][i],tilt=[1,1,1.4,1][i],hdy=3,hdx=[0,0,1,0][i],L=(10.5,42.5),R=(38,43),
                     core=[4,1,3,0][i],eyes=[1,0,1,0][i],open=1.0,hdrop=4,halo=0.3,flow=i/4,vine=[0,1,0,-1][i],
                     crack=1,leak=i%2==0,fx=sparks(10+i,[5,2,4,1][i])))

def die_frames():
    out=[]
    base=dict(knee=6,lean=1.5,tilt=1,hdy=3,L=(10.5,42.5),R=(38,43),halo=0.3)
    def d(**kw):
        c=dict(base); c.update(kw); return draw(c)
    out.append(d(core=1,eyes=1,crack=3,leak=True,hdrop=4,open=1.0))
    out.append(d(core=4,eyes=3,crack=5,leak=True,hdrop=5,open=1.4,fx=sparks(31,10),lean=0.5))
    out.append(d(core=0,eyes=0,crack=5,hdrop=9))
    out.append(d(core=0,eyes=0,crack=5,nohalo=True,knee=7,hdy=4,lean=2.5,tilt=2))
    out.append(d(core=0,eyes=0,crack=5,nohalo=True,knee=8,hdy=5,hdx=1,lean=3.5,tilt=3,L=(11,43),R=(37,43.5)))
    k6=d(core=0,eyes=0,crack=5,nohalo=True,knee=8,hdy=6,hdx=1,lean=4,tilt=3.5,L=(11,43.5),R=(37,43.5))
    out.append(k6)
    for j,p in enumerate((0.15,0.3,0.48,0.66,0.84,1.0)):
        c=collapse(k6,p,seed=77)
        if p<0.7:
            rr=random.Random(j)
            for _ in range(6-int(p*7)):
                x,y=rr.randint(14,34),rr.randint(8,38)
                if c.getpixel((x,y))[3]==0: c.putpixel((x,y),TL[3]+(210,))
        out.append(c)
    return out

SECTIONS=[('대기',idle,8),('걷기',walk,8),('내려찍기',punch,7),('바위 뽑기',lift,4),('바위 들기',hold,2),('바위 던지기',throw,4),
          ('룬 광선 충전',charge,4),('발사',fire,4),('과부하',stagger,2),('기절',stun,4)]
def build():
    frames=[]
    for _,f,n in SECTIONS: frames+=[f(i) for i in range(n)]
    frames+=die_frames()
    assert len(frames)==59, len(frames)
    sh=sheet(frames,W,H,16); sh.save('sanctuary_colossus.png')
    return frames
if __name__=='__main__':
    build()
