from art import *
T=RAMPS['teal']; Gd=RAMPS['gold']; S=RAMPS['stone']; D=RAMPS['dstone']; M=RAMPS['moss']

def rune_circle():
    im=Image.new('RGBA',(48,48),(0,0,0,0)); px=im.load()
    cx=cy=23.5; r=random.Random(5)
    for y in range(48):
        for x in range(48):
            d=math.hypot(x-cx,y-cy); a=math.atan2(y-cy,x-cx)
            if d>23.2: continue
            if d>22.0: c=D[1]
            elif d>20.6: c=Gd[2] if (y<cy) else Gd[1]
            elif d>19.6: c=D[2]
            elif d>14.6:
                c=S[3] if int(d*1.3+ (a*3))%4 else S[2]
                # 룬 띠: 12방향 작은 표식
                k=(a+math.pi)/(2*math.pi)*12
                if abs(k-round(k))<0.09 and 15.6<d<18.8: c=T[2]
                elif abs(k-round(k)-0.5)<0.06 and 16.5<d<18: c=T[1]
            elif d>13.6: c=Gd[1]
            elif d>12.4: c=D[2]
            elif d>5.6:
                c=S[3] if int(d)%3 else S[2]
                # 여섯 갈래 빛줄기
                k=(a+math.pi)/(2*math.pi)*6
                if abs(k-round(k))<0.05: c=T[1]
            elif d>4.6: c=Gd[2]
            elif d>2.2: c=T[1]
            else: c=T[3]
            if r.random()<0.05 and d>5.6 and d<19: c=M[1]
            px[x,y]=c+(235,)
    # 위 왼쪽 빛, 아래 오른쪽 그늘 살짝
    return im

def gate(active=True):
    c=Canvas(16,32)
    # 바닥 계단
    step=rect(0,28,15,31); c.part(step,'stone',3,seed=1)
    for x in range(0,16): c.put(x,28,S[4])
    step2=rect(2,26,13,27); c.part(step2,'stone',4,seed=2)
    # 차원 문 안쪽 (소용돌이)
    inner=set()
    for y in range(3,26):
        for x in range(3,13):
            if y>=8 or (x-7.5)**2/(4.6**2)+(y-8)**2/(5.2**2)<=1: inner.add((x,y))
    for (x,y) in inner:
        d=abs(x-7.5)/5.0
        t=0 if d>0.8 else (1 if d>0.45 else 2)
        sw=math.sin(y*0.55+x*0.9)
        if sw>0.75 and t<3: t+=1
        if active: c.put(x,y,T[t])
        else: c.put(x,y,[D[0],D[1],(26,40,40)][min(t,2)] if t<3 else (30,52,50))
    if active:
        for (x,y) in ((7,12),(8,13),(8,16),(7,17),(6,20),(9,9),(7,22)): c.put(x,y,T[3])
    else:
        for (x,y) in ((7,14),(8,18),(7,21)): c.put(x,y,T[0])
    # 기둥
    for (x0,sd,b) in ((0,3,4),(12,4,3)):
        p=rect(x0,6,x0+3,26); c.part(p,'stone',b,rough=0.1,seed=sd)
        cap=rect(x0-0 if x0==0 else x0,5,x0+3,6); c.part(cap,'stone',5,seed=sd+5,sep=False)
        for y in range(9,25,4): c.put(x0+1,y,T[1] if active else D[1]); c.put(x0+2,y,Gd[1])
    # 아치
    arch=set()
    for y in range(0,9):
        for x in range(0,16):
            d=((x-7.5)/7.6)**2+((y-8.5)/8.4)**2
            di=((x-7.5)/4.7)**2+((y-8.5)/5.6)**2
            if d<=1 and di>1: arch.add((x,y))
    c.part(arch,'stone',4,rough=0.08,seed=7)
    # 쐐기돌 (금)
    ks=rect(6,0,9,2); c.part(ks,'gold',2,sep=False)
    c.put(7,1,T[2] if active else D[1]); c.put(8,1,T[3] if active else D[2])
    # 아치 룬
    for (x,y) in ((3,3),(12,3),(1,6),(14,6)): c.put(x,y,T[1] if active else D[1])
    moss(c,arch|{p for p in c.px if p[0] in (0,1,2,3,12,13,14,15) and 5<=p[1]<=26},seed=9,amount=0.4)
    return c.img()

rc=rune_circle(); rc.save('sanctuary_rune.png')
ga=gate(True); gd=gate(False)
gt=Image.new('RGBA',(32,32),(0,0,0,0)); gt.alpha_composite(ga,(0,0)); gt.alpha_composite(gd,(16,0))
gt.save('sanctuary_gate.png')
pv=Image.new('RGBA',(48+8+32,48),(60,54,46,255)); pv.alpha_composite(rc); pv.alpha_composite(gt,(56,8))
pv.resize((pv.width*6,pv.height*6),Image.NEAREST).save('props_prev.png')
