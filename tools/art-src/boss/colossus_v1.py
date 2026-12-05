from eng import *
W=H=48
ST=R['st']; DS=R['ds']; GD=R['gd']; MS=R['ms']; TL=R['tl']
WHITE=(250,255,246)

def core_cols(c):
    return [(TL[0],TL[0],TL[1]),(TL[1],TL[2],TL[2]),(TL[2],TL[3],TL[3]),(TL[2],TL[3],TL[4]),(TL[3],TL[4],TL[5])][c]

def draw(P):
    cv=Cv(W,H)
    bx=P.get('bx',0); by=P.get('by',0); k=P.get('knee',0)
    ty=by+k
    hx,hy=bx+P.get('hdx',0), ty+P.get('hdy',0)
    core=P.get('core',1); eyes=P.get('eyes',2); flow=P.get('flow',0.0)
    phase=P.get('halo',0.0); hdrop=P.get('hdrop',0); hflare=P.get('hflare',False)
    cracks=P.get('crack',0)
    nospill=set()
    lit=core>=1

    # ---- 머리 뒤 룬 바퀴 ----
    if not P.get('nohalo'):
        hcx,hcy=24+hx,9.6+hy+hdrop
        ring=set()
        for y in range(int(hcy-13),int(hcy+13)):
            for x in range(int(hcx-13),int(hcx+13)):
                d=math.hypot(x+0.5-hcx,(y+0.5-hcy))
                if 9.4<=d<=10.9: ring.add((x,y))
        cv.part(ring,'gd',2,grad=2.0,sep=False,rim=False)
        for (x,y) in ring:
            nospill.add((x,y))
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
        hip=(hipx+bx*0.5, 32+ty)
        ank=(hipx+side*0.8+dx, 43.6-lift)
        kx=(hip[0]+ank[0])/2+side*(0.6+k*0.5+lift*0.3); ky=(hip[1]+ank[1])/2+0.4
        b=4 if side<0 else 3
        th=capsule(hip[0],hip[1],kx,ky,4.2,3.6); cv.part(th,'st',b,seed=11+side,grad=1.2)
        sh=capsule(kx,ky,ank[0],ank[1],3.4,3.9); cv.part(sh,'st',b,seed=13+side,grad=1.2)
        kn=poly([(kx-3.0,ky-1.6),(kx+3.0,ky-1.6),(kx+2.4,ky+2.0),(kx,ky+2.8),(kx-2.4,ky+2.0)])
        cv.part(kn,'st',b+2,seed=15+side,grad=1.4)
        for x in range(int(round(kx))-2,int(round(kx))+3): cv.put(x,int(round(ky-1.6)),GD[3] if x<kx else GD[2])
        for x in range(int(round(ank[0]))-3,int(round(ank[0]))+4):
            q=(x,int(round(ank[1]-1.5)))
            if q in sh: cv.put(q[0],q[1],GD[3] if x<ank[0] else GD[1]); nospill.add(q)
        for y in range(int(hip[1])+1,int(ky)-1,2):
            q=(int(round(hip[0]-side*1.5)),y)
            if q in th and y%4==1: cv.put(q[0],q[1],ST[b-1])
        fx=ank[0]; fy=ank[1]
        ft=poly([(fx-4.4,fy-0.6),(fx+4.4,fy-0.6),(fx+5.6,fy+3.6),(fx-5.4,fy+3.6)])
        cv.part(ft,'st',b,seed=17+side,grad=0.8)
        for j in (-2,0,2):
            cv.put(int(round(fx+j*1.6)),int(fy+3.3),ST[2])
        mossify(cv,{p for p in ft if p[1]<=fy+0.5},seed=19+side,amt=0.5,drip=0)
    leg(-1,P.get('lf',0),P.get('ldx',0)); leg(1,P.get('rf',0),P.get('rdx',0))

    # ---- 허리 ----
    pel=poly([(15.5,29),(32.5,29),(32,34),(16,34)]); pel=shift(pel,bx,ty)
    cv.part(pel,'ds',3,seed=21,grad=1.2)
    for x0 in (16.5,22.2,27.9):
        pl=poly([(x0+bx,30+ty),(x0+3.6+bx,30+ty),(x0+3.2+bx,33.2+ty),(x0+0.4+bx,33.2+ty)])
        cv.part(pl,'gd',3,grad=1.4,sep=True)
    tab=poly([(21.2,33),(26.8,33),(26.3,39.6),(24,40.6),(21.7,39.6)]); tab=shift(tab,bx,ty)
    cv.part(tab,'st',5,seed=22,grad=1.4)
    for (x,y,c) in ((24,35,TL[3]),(23,36,TL[2]),(25,36,TL[2]),(24,37,TL[2]),(24,38,TL[1])):
        cv.put(x+bx,y+ty,c,glow=lit)

    # ---- 몸통 ----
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
            if (x,y+1) not in pec: cv.put(x,y,GD[2] if x<24+bx else GD[1]); nospill.add((x,y))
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
    outer=dia(fr); cv.part(outer,'gd',2,grad=1.6,sep=True); nospill|=outer
    inner=dia(fr-1.3); cv.part(inner,'gd',4,grad=1.4,sep=False)
    gr=fr-2.4+op*0.6
    c1,c2,c3=core_cols(core)
    for p in dia(gr):
        d=abs(p[0]-cx0)+abs(p[1]-cy0)
        cv.put(p[0],p[1],c3 if d<=gr*0.34 else (c2 if d<=gr*0.7 else c1),glow=lit)
    if core>=2: cv.put(cx0-1,cy0-1,TL[5] if core>=3 else TL[4],glow=True)
    for (dx,dy) in ((0,-fr-0.5),(fr+0.5,0),(0,fr+0.5),(-fr-0.5,0)):
        q=(int(round(cx0+dx)),int(round(cy0+dy))); cv.put(q[0],q[1],GD[5]); nospill.add(q)
    if op>0:
        for (dx,dy) in ((-1,-1),(1,-1),(1,1),(-1,1)):
            for t in range(8,11):
                cv.put(int(cx0+dx*t),int(cy0+dy*t*0.75),TL[3] if t<10 else TL[2],glow=True)

    # ---- 머리 (어깨 사이로 낮게) ----
    neck=rect(20+hx,13+hy,28+hx,15+hy); cv.part(neck,'ds',2,grad=0)
    gorget=poly([(18.4,14.2),(29.6,14.2),(28.2,16.8),(24,17.6),(19.8,16.8)]); gorget=shift(gorget,bx,ty)
    cv.part(gorget,'gd',2,grad=1.8,sep=True); nospill|=gorget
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
            if p in head: cv.put(p[0],p[1],DS[0] if y==10 else DS[1]); nospill.add(p)
    ecol={0:(DS[2],DS[1]),1:(TL[1],TL[0]),2:(TL[3],TL[1]),3:(TL[4],TL[2]),4:(WHITE,TL[3])}[eyes]
    for (ex0,ex1) in ((20,22),(26,28)):
        for x in range(ex0,ex1+1): cv.put(x+hx,10+hy,ecol[0] if x!=ex0 else ecol[1],glow=eyes>0)
        cv.put(ex0+1+hx,11+hy,ecol[1],glow=eyes>1)
    for x in range(20,29,2):
        cv.put(x+hx,13+hy,ST[3]); cv.put(x+hx,14+hy,ST[4])
    if cracks>=5: crack(cv,head,28+hx,6+hy,4,9)
    band=rect(19+hx,4.6+hy,29+hx,5.6+hy); cv.part(band,'gd',3,grad=0.8,sep=False)
    for (sx,top,w) in ((24,-0.6,1.7),(20.3,2,1.1),(27.7,2,1.1)):
        sp=poly([(sx+0.5+hx,top+hy),(sx+w+0.9+hx,4.8+hy),(sx-w+0.1+hx,4.8+hy)])
        cv.part(sp,'gd',3,grad=1.6,sep=False)
    cv.put(24+hx,0+hy,GD[5]); cv.put(24+hx,4+hy,TL[3],glow=eyes>0)
    mossify(cv,{p for p in head if p[1]<=7+hy and p[0]<22+hx},seed=33,amt=0.5,drip=0.2)

    # ---- 팔 (크고 무거움, 주먹이 땅 가까이) ----
    def arm(side,elb,fist):
        shx=9.5 if side<0 else 38.5
        sh=(shx+bx, 19+ty)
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
                if q in fa: cv.put(q[0],q[1],GD[4] if u*side>2 else GD[3] if u*side>-1 else GD[1]); nospill.add(q)
        bm=(int(math.floor(elb[0]+(wr[0]-elb[0])*0.63)),int(math.floor(elb[1]+(wr[1]-elb[1])*0.63)))
        cv.put(bm[0],bm[1],TL[3],glow=True)
        fm=ell(fist[0],fist[1],5.2,4.8); cv.part(fm,'st',b+1,seed=45+side,grad=1.8)
        # 손가락: 진행 방향 앞쪽에 네 마디
        for j in (-2.4,-0.8,0.8,2.4):
            for t in (1.5,2.8,3.8):
                q=(int(math.floor(fist[0]+nx*j*1.25+ux*t)),int(math.floor(fist[1]+ny*j*1.25+uy*t)))
                if q in fm: cv.put(q[0],q[1],ST[2] if t>3 else (ST[b+2] if t<2 else ST[b]))
            q=(int(math.floor(fist[0]+nx*(j+0.8)*1.25+ux*2.6)),int(math.floor(fist[1]+ny*(j+0.8)*1.25+uy*2.6)))
            if q in fm and j<2: cv.put(q[0],q[1],ST[2])
        q=(int(math.floor(fist[0]-side*3.4)),int(math.floor(fist[1]-1)))
        if q in fm: cv.put(q[0],q[1],ST[3])
        return fm
    la=P.get('la',((5,28),(6.5,39))); ra=P.get('ra',((43,28),(41.5,39)))
    ff=P.get('fistfollow',0.5)
    la=((la[0][0]+bx,la[0][1]+ty),(la[1][0]+bx*0.6,la[1][1]+ty*ff))
    ra=((ra[0][0]+bx,ra[0][1]+ty),(ra[1][0]+bx*0.6,ra[1][1]+ty*ff))
    def pauldrons():
        for (side,sd,b,fl) in ((-1,51,6,0.2),(1,52,5,0.1)):
            cx=9.6 if side<0 else 38.4
            m=lambda x: cx+side*x
            pd=poly([(m(-7.2),14),(m(-4.2),8.6),(m(3.6),8.0),(m(7.6),11.6),(m(8),16),(m(-6),18),(m(-7.8),16.6)]); pd=shift(pd,bx,ty)
            cv.part(pd,'st',b,seed=sd,grad=2.4)
            pd2=poly([(m(-7.6),16.4),(m(7.8),15.2),(m(6.8),20.6),(m(-6.6),21.6)]); pd2=shift(pd2,bx,ty)
            cv.part(pd2,'st',b-1,seed=sd+1,grad=1.4)
            for p in pd2:
                if (p[0],p[1]+1) not in pd2: cv.put(p[0],p[1],GD[2] if (p[0]-bx<cx)==(side<0) else GD[1]); nospill.add(p)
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
    if P.get('arms_behind_pauldron',True):
        arm(-1,*la); arm(1,*ra); pauldrons()
    else:
        pauldrons(); arm(-1,*la); arm(1,*ra)

    for (x,y,c,g) in P.get('fx',[]):
        cv.put(x,y,c,glow=g)
    cv.spill(radius=2.2,amt=0.24,skip=nospill)
    im=cv.img()
    for (x,y,c,a) in P.get('afx',[]):
        if 0<=x<W and 0<=y<H and im.getpixel((x,y))[3]==0: im.putpixel((x,y),c+(a,))
    return im

# ===================== 프레임 =====================
DUST=(160,154,130)
def idle(i):
    br=[0,0,-1,-1,-1,0][i]
    return draw(dict(by=br,core=[1,2,3,3,2,1][i],eyes=[2,2,3,3,2,2][i],halo=i/6,flow=i/6,
                     fistfollow=0.0,vine=[0,0,1,1,0,0][i]))

def walk(i):
    lf=[0,2,4,2,0,0,0,0][i]; rf=[0,0,0,0,0,2,4,2][i]
    by=[1,0,-1,0,1,0,-1,0][i]; bx=[0,1,1,1,0,-1,-1,-1][i]
    ly=[0,0,0,0,0,-2,-3,-2][i]; ry=[0,-2,-3,-2,0,0,0,0][i]
    afx=[]
    if i in (0,4):
        foot=(18,46) if i==4 else (30,46)
        for (dx,dy) in ((-6,0),(-7,-1),(6,0),(7,-1),(-5,-2),(5,-2),(-8,0),(8,0)):
            afx.append((foot[0]+dx,foot[1]+dy,DUST,170))
    return draw(dict(bx=bx,by=by,lf=lf,rf=rf,core=2,eyes=2,halo=i/8,flow=i/8,
                     la=((7,27),(6.5,36+ly)),ra=((41,27),(41.5,36+ry)),fistfollow=1.0,
                     vine=[0,-1,-1,0,0,1,1,0][i],afx=afx))

def punch(i):
    if i==5: return idle(0)
    cfg=[
      dict(bx=-1,core=2,eyes=3,la=((8,26),(10,33)),ra=((43,23),(41,17)),vine=1),
      dict(bx=-2,core=3,eyes=4,la=((9,25),(12,30)),ra=((44,21),(40,13)),vine=2),
      dict(bx=2,core=3,eyes=4,la=((6,27),(6,35)),ra=((40,21),(43,22)),vine=-2),
      dict(bx=2,core=3,eyes=4,la=((6,27),(6,35)),ra=((40,21),(43.5,22)),vine=-2),
      dict(bx=1,core=2,eyes=3,la=((7,27),(7,36)),ra=((42,24),(42,28)),vine=-1),
    ][i]
    fx=[]; afx=[]
    if i==2:
        for y in (19,22,25):
            for x in range(29,36): afx.append((x,y,(230,238,224),150 if x>31 else 70))
    if i==3:
        for (dx,dy,c) in ((3,-5,GD[5]),(4,-2,WHITE),(4,3,GD[4]),(2,-7,GD[3]),(2,6,GD[3]),(4,0,WHITE),(3,5,WHITE)):
            fx.append((44+dx,22+dy,c,True))
    cfg.update(dict(fx=fx,afx=afx,halo=0.1*i,flow=0.2*i,fistfollow=0.0))
    return draw(cfg)

def slam(i):
    if i==7: return idle(0)
    fx=[]; afx=[]
    cfg=[
      dict(by=1,core=2,eyes=3,la=((5,22),(6,26)),ra=((43,22),(42,26))),
      dict(by=-1,core=3,eyes=3,la=((7,10),(13,5)),ra=((41,10),(35,5)),arms_behind_pauldron=False,hflare=True),
      dict(by=-2,core=4,eyes=4,la=((11,7),(19,2)),ra=((37,7),(29,2)),arms_behind_pauldron=False,hflare=True),
      dict(by=2,knee=2,core=4,eyes=4,la=((11,31),(15,40)),ra=((37,31),(33,40)),arms_behind_pauldron=False),
      dict(by=2,knee=3,core=3,eyes=4,la=((11,32),(15,42)),ra=((37,32),(33,42)),arms_behind_pauldron=False),
      dict(by=2,knee=2,core=2,eyes=3,la=((11,32),(15,42)),ra=((37,32),(33,42)),arms_behind_pauldron=False),
      dict(by=1,knee=1,core=2,eyes=2,la=((8,29),(10,38)),ra=((40,29),(38,38))),
    ][i]
    if i==3:
        for x in (12,14,16,32,34,36):
            for y in range(27,34): afx.append((x,y,(220,226,210),100))
    if i==4:
        for (x,y) in ((8,46),(9,45),(10,44),(7,44),(21,46),(22,45),(26,45),(27,46),(38,46),(39,45),(40,44),(41,46),(5,43),(43,43),(12,40),(36,40),(24,44),(4,46),(44,46),(6,41),(42,41)):
            afx.append((x,y,DUST,230))
        for (x,y) in ((3,37),(45,36),(9,35),(39,34),(24,42),(19,44),(29,44)):
            fx.append((x,y,ST[5],False))
        for (x,y) in ((15,47),(16,46),(17,47),(33,47),(32,46),(31,47),(14,46),(34,46)):
            fx.append((x,y,TL[3],True))
    if i==5:
        for (x,y) in ((6,45),(9,43),(41,45),(38,43),(4,41),(44,40),(24,46),(2,44),(46,44)):
            afx.append((x,y,DUST,130))
    cfg.update(dict(fx=fx,afx=afx,halo=0.15*i,flow=0.15*i,fistfollow=0.0))
    return draw(cfg)

def charge(i):
    fx=[]
    r=[12,10,8,6][i]
    for j in range(10):
        a=j/10*2*math.pi+i*0.3
        fx.append((int(round(24+r*math.cos(a))),int(round(21+r*0.8*math.sin(a))),TL[3] if j%2 else TL[4],True))
    return draw(dict(core=4,eyes=4,open=1.0 if i%2==0 else 0.8,la=((5,25),(4,31)),ra=((43,25),(44,31)),
                     hflare=True,halo=i/4*0.5,flow=i/4,fx=fx,vine=[1,0,-1,0][i],fistfollow=0.0))

def fire(i):
    fx=[]
    if i<=1:
        R1=[8,6][i]
        for j in range(12):
            a=j/12*2*math.pi
            for t in range(5,R1+1):
                fx.append((int(round(24+t*math.cos(a))),int(round(21+t*0.85*math.sin(a))),WHITE if t<7 else TL[4],True))
    return draw(dict(by=[1,1,0,0][i],core=[4,4,3,2][i],eyes=[4,4,3,2][i],open=[1.3,1.0,0.5,0][i],
                     la=((5,25),(4,31)) if i<2 else ((6,26),(6,34)),ra=((43,25),(44,31)) if i<2 else ((42,26),(42,34)),
                     hflare=i<2,halo=0.6+i*0.1,flow=0.5,fx=fx,fistfollow=0.0))

def die_frames():
    out=[]
    out.append(draw(dict(core=0,eyes=1,crack=3,leak=True,hdrop=1,halo=0.3,fistfollow=0.0)))
    out.append(draw(dict(core=4,eyes=3,crack=5,leak=True,hdrop=3,halo=0.3,open=0.6,la=((5,25),(4,32)),ra=((43,25),(44,32)),fistfollow=0.0)))
    out.append(draw(dict(core=0,eyes=0,crack=5,hdrop=7,halo=0.3,la=((7,28),(7,38)),ra=((41,28),(41,38)),fistfollow=0.0)))
    out.append(draw(dict(knee=3,core=0,eyes=0,crack=5,nohalo=True,hdy=1,la=((7,30),(8,40)),ra=((41,30),(40,40)),fistfollow=0.0)))
    out.append(draw(dict(knee=6,core=0,eyes=0,crack=5,nohalo=True,hdy=2,hdx=1,la=((8,33),(10,42)),ra=((41,32),(40,42)),fistfollow=0.0)))
    k6=draw(dict(knee=7,core=0,eyes=0,crack=5,nohalo=True,hdy=3,hdx=1,la=((8,34),(11,43)),ra=((41,34),(40,43)),fistfollow=0.0))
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

def build():
    frames=[idle(i) for i in range(6)]+[walk(i) for i in range(8)]+[punch(i) for i in range(6)] \
          +[slam(i) for i in range(8)]+[charge(i) for i in range(4)]+[fire(i) for i in range(4)]+die_frames()
    assert len(frames)==48, len(frames)
    sh=sheet(frames,W,H,16); sh.save('sanctuary_colossus.png')
    preview(sh,4).save('colossus_sheet_prev.png')
    preview(frames[0],8).save('colossus_idle0.png')
    return frames
if __name__=='__main__':
    build()
