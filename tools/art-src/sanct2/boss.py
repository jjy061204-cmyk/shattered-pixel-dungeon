from art import *
W,H=32,32
T=RAMPS['teal']; Gd=RAMPS['gold']; S=RAMPS['stone']; D=RAMPS['dstone']; M=RAMPS['moss']

def plants(c, pts, seed):
    r=random.Random(seed)
    for (x,y) in pts:
        if r.random()<0.5: c.put(x,y-1,M[3])
        if r.random()<0.2: c.put(x,y-1,Gd[3])

def colossus(leg=0, bob=0, pose='rest', glow=False):
    c=Canvas(W,H); y=bob
    # 다리 (기둥)
    l1=rect(9,23,13,30-(1 if leg>0 else 0))|rect(8,30-(1 if leg>0 else 0),13,31-(1 if leg>0 else 0))
    l2=rect(18,23,22,30-(1 if leg<0 else 0))|rect(18,30-(1 if leg<0 else 0),23,31-(1 if leg<0 else 0))
    c.part(l1,'stone',2,rough=0.1,seed=1); c.part(l2,'stone',3,rough=0.1,seed=2)
    for (x0,yy) in ((9,26-(1 if leg>0 else 0)),(18,26-(1 if leg<0 else 0))):
        for xx in range(x0,x0+5): c.put(xx,yy,Gd[2] if xx<x0+3 else Gd[1])
    # 골반
    pel=rect(9,20+y,22,23+y); c.part(pel,'dstone',2,seed=3)
    for xx in range(10,22,3): c.put(xx,21+y,Gd[1])
    # 몸통
    torso=poly([(6,9+y),(26,9+y),(24,16+y),(22,21+y),(10,21+y),(8,16+y)])
    c.part(torso,'stone',3,rough=0.14,seed=4)
    cracks(c,torso,seed=5,n=3)
    # 가슴 핵: 금 마름모 테 + 청록 룬 핵 + 퍼지는 룬선
    cx,cy=16,14+y
    for p in poly([(cx,cy-4.5),(cx+4.5,cy),(cx,cy+4.5),(cx-4.5,cy)]): c.put(p[0],p[1],Gd[1])
    for p in poly([(cx,cy-3.5),(cx+3.5,cy),(cx,cy+3.5),(cx-3.5,cy)]): c.put(p[0],p[1],Gd[3] if p[1]<cy else Gd[2])
    for p in poly([(cx,cy-2.4),(cx+2.4,cy),(cx,cy+2.4),(cx-2.4,cy)]): c.put(p[0],p[1],T[2] if glow else T[1])
    for p in poly([(cx,cy-1.3),(cx+1.3,cy),(cx,cy+1.3),(cx-1.3,cy)]): c.put(p[0],p[1],T[3] if glow else T[2])
    c.put(cx,cy,T[3])
    for (dx,dy) in ((-6,-2),(-7,-1),(6,-2),(7,-1),(-5,4),(5,4),(-3,6),(3,6)):
        c.put(cx+dx,cy+dy,T[2] if glow else T[1])
    # 머리 + 왕관 볏
    head=ell(16,6+y,3.6,3.2)|rect(13,6+y,19,8+y)
    c.part(head,'stone',3,seed=6)
    for xx in range(13,20): c.put(xx,5+y,D[0])
    c.put(17,5+y,T[3] if glow else T[2]); c.put(18,5+y,T[3] if glow else T[2]); c.put(14,5+y,T[1]); c.put(15,5+y,T[2] if glow else T[1])
    c.put(16,8+y,S[1]); c.put(15,8+y,S[1]); c.put(17,8+y,S[1])
    crown={(13,2+y),(13,1+y),(16,2+y),(16,1+y),(16,0+y),(19,2+y),(19,1+y)}|line(13,3+y,19,3+y)
    c.part(crown,'gold',2,sep=False)
    c.put(16,1+y,T[2]); c.put(16,0+y,Gd[4])
    # 어깨 바위 (이끼와 작은 풀)
    for (sx,sd,b) in ((6,7,3),(26,8,4)):
        sh=ell(sx,10+y,4.2,3.2); c.part(sh,'stone',b,rough=0.12,seed=sd)
        moss(c,sh,seed=sd+10,amount=0.9)
        plants(c,[p for p in sh if (p[0],p[1]-1) not in sh],sd+20)
    # 팔 + 주먹
    def arm(x0,y0,x1,y1,fx,fy,b,seed):
        a=line(x0,y0,x1,y1,4); c.part(a,'stone',b-1,rough=0.1,seed=seed)
        bx,by=int(round(x0+(x1-x0)*0.75)),int(round(y0+(y1-y0)*0.75))
        for dx in range(-2,2): c.put(bx+dx,by,Gd[2] if dx<0 else Gd[1])
        f=ell(fx,fy,3.6,3.2); c.part(f,'stone',b,rough=0.12,seed=seed+1)
        for dx in (-1,1): c.put(int(fx)+dx,int(fy),S[1])
        c.put(int(fx),int(fy)-1,T[1])
    if pose=='rest':
        arm(5,12+y,4,19+y,4,23+y,3,30); arm(27,12+y,28,19+y,28,23+y,4,32)
    elif pose=='up':
        arm(5,11+y,4,6+y,5,3+y,3,30); arm(27,11+y,28,6+y,27,3+y,4,32)
    elif pose=='slam':
        arm(5,12+y,5,22,6,27,3,30); arm(27,12+y,27,22,26,27,4,32)
    return c.img()

def build():
    f=[colossus(), colossus(glow=True), colossus(leg=1), colossus(bob=1), colossus(leg=-1), colossus(bob=1),
       colossus(pose='up'), colossus(pose='up',glow=True,bob=-1), colossus(pose='slam',glow=True,bob=1)]
    f+=[crumble(f[0],p,9) for p in (0.15,0.35,0.55,0.75,1.0)]
    out=sheet(f,W,H,16)
    out.save('sanctuary_colossus.png')
    preview(out.crop((0,0,W*9,H)),6).save('boss_prev.png')
build()
