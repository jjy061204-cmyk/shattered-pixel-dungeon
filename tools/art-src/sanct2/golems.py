from art import *
W,H=20,20
T=RAMPS['teal']; Gd=RAMPS['gold']; S=RAMPS['stone']; D=RAMPS['dstone']; M=RAMPS['moss']; B=RAMPS['blade']

def sword(c, hx, hy, ang, length=8, glow=False):
    """손잡이 위치(hx,hy)에서 ang(도, 0=오른쪽, -90=위) 방향으로 칼날"""
    a=math.radians(ang); dx,dy=math.cos(a),math.sin(a)
    # 손잡이(칼날 반대쪽)
    pm=line(hx-dx*2,hy-dy*2,hx,hy,1)
    c.part(pm,'gold',2,sep=False)
    # 가드: 칼날과 직각
    px,py=-dy,dx
    gd=line(hx+dx-px*1.6,hy+dy-py*1.6,hx+dx+px*1.6,hy+dy+py*1.6,1)
    c.part(gd,'gold',3,sep=False)
    bl=line(hx+dx*2,hy+dy*2,hx+dx*(length+1),hy+dy*(length+1),1)
    bl2=line(hx+dx*2+px*0.7,hy+dy*2+py*0.7,hx+dx*(length)+px*0.7,hy+dy*(length)+py*0.7,1)
    blade=bl|bl2
    c.part(blade,'blade',2,sep=False)
    # 칼날 가운데 홈은 청록 룬빛
    mid=line(hx+dx*3,hy+dy*3,hx+dx*(length-1),hy+dy*(length-1),1)
    for p in mid:
        if p in blade and (p[0]+p[1])%2==0: c.put(p[0],p[1],T[2] if glow else T[1])
    tip=(int(round(hx+dx*(length+1))),int(round(hy+dy*(length+1))))
    c.put(*tip,B[4])
    # 폼멜 보석
    c.put(int(round(hx-dx*2)),int(round(hy-dy*2)),T[2])

def soldier(leg=0, bob=0, pose='rest', glow=False):
    c=Canvas(W,H); y=bob
    # 뒷다리
    bl=rect(6+min(leg,0),14,8+min(leg,0),18)|rect(5+min(leg,0),18,8+min(leg,0),19)
    if leg>0: bl=rect(6,14,8,17)|rect(5,17,8,18)
    c.part(bl,'stone',2,seed=1)
    # 방패 팔 (뒤)
    # 몸통
    torso=poly([(6,7+y),(15,7+y),(14,13+y),(7,13+y)])
    c.part(torso,'stone',3,rough=0.12,seed=3)
    cracks(c,torso,seed=4,n=1)
    # 허리띠
    belt=rect(6,13+y,13,14+y)
    c.part(belt,'dstone',2)
    c.put(9,13+y,Gd[3]); c.put(10,13+y,Gd[2]); c.put(9,14+y,Gd[1]); c.put(10,14+y,Gd[2])
    # 가슴 문장: 금 마름모 + 청록 룬
    for (dx,dy,col) in ((11,8,Gd[3]),(10,9,Gd[2]),(12,9,Gd[2]),(11,10,T[3] if glow else T[2]),(10,11,Gd[1]),(12,11,Gd[1]),(11,12,Gd[1]),(11,9,T[1]),(11,11,T[1]),(9,10,Gd[1]),(13,10,Gd[1])):
        c.put(dx,dy+y,col)
    # 머리 (투구)
    head=ell(10.5,4+y,2.6,2.8)|rect(8,5+y,13,6+y)
    c.part(head,'stone',3,seed=5)
    # 투구 볏 (금)
    crest=line(8,1+y,12,1+y)|{(10,0+y),(11,0+y)}
    c.part(crest,'gold',2,sep=False)
    # 눈 틈 (오른쪽을 봄)
    for xx in range(9,14): c.put(xx,4+y,D[0])
    c.put(11,4+y,T[3] if glow else T[2]); c.put(13,4+y,T[2] if glow else T[1])
    # 볼가리개
    c.put(9,6+y,S[1]); c.put(12,6+y,S[1])
    # 앞다리
    fl=rect(10+max(leg,0),14,12+max(leg,0),18)|rect(10+max(leg,0),18,13+max(leg,0),19)
    if leg<0: fl=rect(10,14,12,17)|rect(10,17,13,18)
    c.part(fl,'stone',3,seed=6)
    c.put(11+max(leg,0),15,Gd[1])   # 무릎 금장식
    # 방패 (뒤쪽 팔, 몸 왼편)
    sh=ell(4.2,11+y,2.7,3.7)
    c.part(sh,'stone',3,seed=7)
    ring={p for p in sh if ((p[0]-4.2)/1.7)**2+((p[1]-11-y)/2.7)**2>1.0}
    for p in ring:
        if p in sh: c.put(p[0],p[1],Gd[2] if p[1]<11+y else Gd[1])
    # 방패 가운데 룬 눈
    c.put(4,11+y,T[3] if glow else T[2]); c.put(4,10+y,T[1]); c.put(4,12+y,T[0])
    moss(c,{p for p in sh if p[1]<=8+y},seed=8,amount=0.6,drip=False)
    # 어깨 (앞)
    pl=ell(13.5,8+y,2.3,1.8)
    c.part(pl,'stone',4,seed=9)
    moss(c,pl,seed=10,amount=0.7)
    # 앞팔 + 검
    def hand(hx,hy):
        h=rect(hx,hy,hx+1,hy+1); c.part(h,'stone',4,seed=40)
    if pose=='rest':
        arm=line(15,9+y,16,11+y,2); c.part(arm,'stone',2,seed=41)
        sword(c,17,12+y,-82,8,glow); hand(16,11+y)
    elif pose=='up':
        arm=line(15,8+y,14,5+y,2); c.part(arm,'stone',2,seed=41)
        sword(c,14,4+y,-140,7,glow); hand(13,4+y)
    elif pose=='swing':
        arm=line(15,9+y,17,9+y,2); c.part(arm,'stone',2,seed=41)
        sword(c,18,9+y,-8,8,glow); hand(17,8+y)
    elif pose=='low':
        arm=line(15,9+y,16,11+y,2); c.part(arm,'stone',2,seed=41)
        sword(c,17,12+y,40,7,glow); hand(16,11+y)
    return c.img()

def warden(leg=0, bob=0, pose='rest', glow=False):
    c=Canvas(W,H); y=bob
    # 다리 (짧고 굵은 기둥)
    l1=rect(5+min(leg,0),14,8+min(leg,0),19) if leg<=0 else rect(5,14,8,18)|rect(4,18,7,18)
    l2=rect(11+max(leg,0),14,14+max(leg,0),19) if leg>=0 else rect(11,14,14,18)
    c.part(l1,'stone',2,seed=11); c.part(l2,'stone',3,seed=12)
    # 몸통: 넓은 바위 덩어리
    torso=poly([(4,7+y),(16,7+y),(15,11+y),(13,14+y),(7,14+y),(5,11+y)])
    c.part(torso,'stone',3,rough=0.15,seed=13)
    cracks(c,torso,seed=14,n=2)
    # 가슴 룬 핵 (금 마름모 테 + 청록)
    for p in poly([(10,7.5+y),(13,10.5+y),(10,13.5+y),(7,10.5+y)]): c.put(p[0],p[1],Gd[1])
    for p in poly([(10,8.5+y),(12,10.5+y),(10,12.5+y),(8,10.5+y)]): c.put(p[0],p[1],Gd[3] if p[1]<10+y else Gd[2])
    for p in poly([(10,9.2+y),(11.3,10.5+y),(10,11.8+y),(8.7,10.5+y)]): c.put(p[0],p[1],T[3] if glow else T[2])
    c.put(10,10+y,T[3])
    # 어깨 바위 (이끼)
    for (cx,sd) in ((5,30),(15,31)):
        pl=ell(cx,7+y,2.6,1.8); c.part(pl,'stone',4,rough=0.1,seed=sd)
        moss(c,pl,seed=sd+5,amount=0.85)
    # 머리: 어깨 사이에 묻힌 돌, 무거운 눈썹
    head=ell(10.5,4+y,2.5,2.3)
    c.part(head,'stone',3,seed=16)
    for xx in range(9,14): c.put(xx,3+y,S[4])
    c.put(11,4+y,T[3] if glow else T[2]); c.put(12,4+y,T[2] if glow else T[1]); c.put(9,4+y,D[1]); c.put(10,4+y,D[1])
    c.put(10,2+y,Gd[2]); c.put(11,2+y,Gd[3])
    # 팔: 큰 주먹 (금 팔찌)
    def arm(x0,y0,x1,y1,fx,fy,base,seed):
        a=line(x0,y0,x1,y1,3); c.part(a,'dstone',base-1,seed=seed)
        f=ell(fx,fy,2.7,2.4); c.part(f,'stone',base,rough=0.1,seed=seed+1)
        c.put(int(fx)-1,int(fy),S[1]); c.put(int(fx)+1,int(fy),S[1])
        # 팔찌
        bx,by=int(round((x1*2+fx)/3)),int(round((y1*2+fy)/3))
        for dx in (-1,0,1): c.put(bx+dx,by,Gd[2] if dx<1 else Gd[1])
        return f
    if pose=='rest':
        arm(4,8+y,3,11+y,3,14+y,3,20); f=arm(16,8+y,17,11+y,16,14+y,4,22)
    elif pose=='up':
        arm(4,8+y,3,11+y,3,14+y,3,20); f=arm(16,7+y,16,4+y,16,2+y,4,22)
    elif pose=='slam':
        arm(4,8+y,3,11+y,3,14+y,3,20); f=arm(16,9+y,17,13,17,16,4,22)
    return c.img()

def sentinel(bob=0, orb=0, flare=False):
    c=Canvas(W,H); yc=8+bob
    # 마름모 석판
    body=poly([(10,0+bob),(16,yc),(10,16+bob),(4,yc)])
    c.part(body,'stone',3,rough=0.12,seed=31)
    cracks(c,body,seed=32,n=1)
    # 금 테두리 안쪽 선
    inner=poly([(10,2+bob),(14,yc),(10,14+bob),(6,yc)])
    edge={p for p in inner if any((p[0]+dx,p[1]+dy) not in inner for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))}
    for p in edge: c.put(p[0],p[1],Gd[2] if p[1]<yc else Gd[1])
    # 룬 눈
    eye=ell(10,yc,2.2,1.4)
    for p in eye: c.put(p[0],p[1],D[0])
    for p in ell(10,yc,1.3,0.8): c.put(p[0],p[1],T[2])
    c.put(10,yc,T[3]); c.put(11,yc,T[3] if flare else T[2])
    if flare:
        for p in ((10,yc-3),(10,yc+3),(7,yc),(13,yc)): c.put(p[0],p[1],T[3])
    # 위아래 룬 새김
    c.put(10,4+bob,T[1]); c.put(10,12+bob,T[1]); c.put(9,5+bob,Gd[3])
    moss(c,{p for p in body if p[1]<=3+bob},seed=33,amount=0.5,drip=False)
    # 떠다니는 돌 조각 둘
    ox=[(0,0),(1,-1),(0,-2),(-1,-1)][orb%4]
    for (cx,cy,sg) in ((2,yc+2,1),(17,yc+2,-1)):
        sh=rect(cx+ox[0]*sg,cy+ox[1],cx+1+ox[0]*sg,cy+1+ox[1])
        c.part(sh,'stone',4,seed=34,sep=False)
        c.put(cx+ox[0]*sg,cy+ox[1],Gd[3] if sg>0 else S[5])
    im=c.img()
    # 아래 은은한 청록 빛
    for x in range(7,14):
        a=70 if x in (7,13) else 130
        if im.getpixel((x,18))[3]==0: im.putpixel((x,18),T[1]+(a,))
        if x in range(9,12) and im.getpixel((x,19))[3]==0: im.putpixel((x,19),T[0]+(70,))
    return im

def build():
    s=[soldier(), soldier(glow=True), soldier(leg=1), soldier(bob=-1), soldier(leg=-1), soldier(bob=-1),
       soldier(pose='up'), soldier(pose='swing',glow=True), soldier(pose='low',glow=True)]
    s+=[crumble(s[0],p,3) for p in (0.2,0.4,0.6,0.8,1.0)]
    w=[warden(), warden(glow=True), warden(leg=1), warden(bob=-1), warden(leg=-1), warden(bob=-1),
       warden(pose='up'), warden(pose='up',glow=True), warden(pose='slam',glow=True)]
    w+=[crumble(w[0],p,5) for p in (0.2,0.4,0.6,0.8,1.0)]
    t=[sentinel(0,0), sentinel(1,1), sentinel(0,0), sentinel(-1,1), sentinel(0,2), sentinel(1,3),
       sentinel(0,0,True), sentinel(-1,1,True), sentinel(0,2,True)]
    t+=[crumble(t[0],p,7) for p in (0.2,0.4,0.6,0.8,1.0)]
    out=Image.new('RGBA',(W*16,H*3),(0,0,0,0))
    for r,fr in enumerate((s,w,t)):
        for i,f in enumerate(fr): out.alpha_composite(f,(i*W,r*H))
    out.save('sanctuary_golems.png')
    preview(out.crop((0,0,W*14,H*3)),6).save('golems_prev.png')
    preview(out.crop((0,0,W*9,H*3)),8).save('golems_prev_big.png')
build()
