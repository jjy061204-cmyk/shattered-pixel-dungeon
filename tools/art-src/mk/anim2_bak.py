# 마법 기사 동작 v2: 몸은 그대로 두고(부위를 통째로 옮기지 않음), 머리카락·드레스 끝자락만 1칸씩 산들거리게.
# 마력(에테르 점토·반짝이)은 제자리에서 불꽃처럼 일렁이게: 빛깔이 위로 흘러가며 밝아졌다 어두워지고, 가장자리에 작은 불꽃 혀가 솟았다 사라짐.
# 걷기·날기·쓰러짐은 그림 전체를 한 덩어리로만 움직임 → 잘려서 움직이는 느낌이 없음
import math, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'/home/claude/work/mk'); sys.path.insert(0,'/home/claude/work/chibi')
from parts import REF, A0, SWIRL, SPARKL, F, XX, YY
from anim64 import scroll

BASE=REF.copy()
ENERGY=SWIRL|SPARKL
BODY=A0&~ENERGY
def ramp(y,y0,y1): return np.clip((y-y0)/float(y1-y0),0,1)
# 흔들리는 부위와 세기 (위쪽은 0, 끝으로 갈수록 1칸)
HAIR_L=BODY&(XX<=19)&(YY>=22)&(YY<=37)
HAIR_R=BODY&(XX>=40)&(YY>=20)&(YY<=37)
CAPE=BODY&(XX<=22)&(YY>=40)&(YY<=57)
HEM=BODY&(XX>=22)&(YY>=51)&(YY<=57)
SWAY=[(HAIR_L,lambda y: ramp(y,28,36)),(HAIR_R,lambda y: ramp(y,27,35)),(CAPE,lambda y: ramp(y,45,56)),(HEM,lambda y: ramp(y,52,57))]

# ── 눈 ──
SKIN=tuple(REF[32,33,:3]); LASH=tuple(REF[32,29,:3])
def eyes(img,state):
    if state is None: return img
    out=img.copy()
    if state=='half':
        for x in (30,31): out[32,x,:3]=LASH
    else:
        for x in (30,31): out[32,x,:3]=SKIN; out[33,x,:3]=LASH
        out[33,29,:3]=LASH
    return out

def body_frame(sway=(0,0,0,0),eye=None):
    """몸: 흔들리는 끝자락만 가로로 0~1칸 옮기고, 생긴 빈칸은 바로 옆 색으로 메움"""
    src=eyes(BASE,eye)
    out=np.zeros((F,F,4),np.uint8)
    moved=np.zeros((F,F),bool)
    stay=BODY.copy()
    for (m,_) in SWAY: stay&=~m
    for k,(m,amp) in enumerate(SWAY):
        d=sway[k]
        ys,xs=np.where(m)
        sh=np.round(amp(ys)*d).astype(int)
        nx=xs+sh; ok=(nx>=0)&(nx<F)
        out[ys[ok],nx[ok]]=src[ys[ok],xs[ok]]
    out[stay]=src[stay]          # 움직이지 않는 몸이 항상 위 (끝자락이 얼굴·몸을 덮지 않게)
    al=out[...,3]>0
    # 원래 몸 안쪽인데 비어 버린 칸 → 옆 칸 색으로
    gap=BODY&~al
    if gap.any():
        _,(iy,ix)=ndi.distance_transform_edt(~al,return_indices=True)
        out[gap]=out[iy[gap],ix[gap]]
    return out

# ── 마력: 불꽃처럼 일렁임 ──
EY,EX=np.where(ENERGY)
ECOL=BASE[ENERGY][:,:3].astype(float)
def lighten(c,k):
    c=np.array(c,float)
    return np.clip(c+(255-c)*k if k>0 else c*(1+k),0,255)
TONGUE=[(236,228,255),(196,176,255),(150,128,240)]
def energy(img,t,n=12,boost=0.0,present=None):
    out=img.copy()
    occ=img[...,3]>0
    emask=np.zeros((F,F),bool); emask[EY,EX]=True
    if present is not None: emask&=present
    # 1) 빛깔이 아래에서 위로 흘러가며 밝아졌다 어두워짐
    ph=2*math.pi*t/n
    for (y,x),c in zip(zip(EY,EX),ECOL):
        if not emask[y,x]: continue
        w=math.sin(ph+0.55*y-0.25*x)
        k=0.28*w+boost
        out[y,x,:3]=lighten(c,k).astype(np.uint8); out[y,x,3]=255
    # 2) 가장자리 불꽃 혀: 위가 빈 칸에서 1~2칸 솟았다 사라짐
    for y,x in zip(EY,EX):
        if not emask[y,x]: continue
        if y-1<0 or emask[y-1,x] or occ[y-1,x]: continue
        f=math.sin(2*ph+1.7*x+0.9*y)+0.5*math.sin(ph*3+2.3*x)
        if f>0.55:
            out[y-1,x]=TONGUE[0]+(235,)
            if f>1.05 and y-2>=0 and not occ[y-2,x]: out[y-2,x]=TONGUE[1]+(200,)
    # 3) 가장자리가 가끔 꺼짐 (불꽃이 흔들리듯)
    for y,x in zip(EY,EX):
        if not emask[y,x]: continue
        nb=[(y+dy,x+dx) for dy,dx in ((1,0),(-1,0),(0,1),(0,-1))]
        edge=sum(1 for (a,b) in nb if 0<=a<F and 0<=b<F and emask[a,b])<=2
        if edge and math.sin(ph*2+2.9*x+1.3*y)<-0.85: out[y,x]=0
    return out

def put(img,x,y,c,a=255):
    x,y=int(round(x)),int(round(y))
    if 0<=x<F and 0<=y<F: img[y,x]=tuple(c)+(a,)
ETH=[(196,172,255),(150,130,245),(120,200,255),(255,190,240),(236,232,255)]
DARK_E=(70,50,150)
def star(img,cx,cy,r=1,c=(236,232,255)):
    put(img,cx,cy,c)
    for i in range(1,r+1):
        for dx,dy in ((i,0),(-i,0),(0,i),(0,-i)): put(img,cx+dx,cy+dy,ETH[0] if i==r else c)
def orb(img,cx,cy,r,t=0):
    for y in range(int(cy-r-1),int(cy+r+2)):
        for x in range(int(cx-r-1),int(cx+r+2)):
            d=math.hypot(x-cx,y-cy)
            if d<=r+0.3:
                put(img,x,y,DARK_E if d>r-0.8 else ETH[int((x*3+y*2+t))%4])
    put(img,cx-1,cy-1,(255,255,255))
def arc(img,cx,cy,r,a0,a1,cols,w=2):
    for k in range(w):
        rr=r+k; steps=int(abs(a1-a0)*rr/40)+2
        for i in range(steps+1):
            a=math.radians(a0+(a1-a0)*i/steps); put(img,cx+rr*math.cos(a),cy+rr*math.sin(a),cols[min(k,len(cols)-1)])
def shift(img,dx,dy):
    out=np.zeros_like(img)
    ys,xs=np.where(img[...,3]>0); ny,nx=ys+dy,xs+dx; ok=(ny>=0)&(ny<F)&(nx>=0)&(nx<F)
    out[ny[ok],nx[ok]]=img[ys[ok],xs[ok]]; return out

CHECK=[]
def full(t,n=12,sway=(0,0,0,0),eye=None,boost=0.0,present=None):
    b=body_frame(sway,eye); CHECK.append((b,eye)); return energy(b,t,n,boost,present)

def sway_at(t,n,speed=1.0,amp=1):
    p=2*math.pi*t/n*speed
    return (int(round(amp*math.sin(p-0.3))),int(round(amp*math.sin(p+0.9))),int(round(amp*math.sin(p-1.4))),int(round(amp*math.sin(p-2.2))))

def idle(): return [full(t,12,sway_at(t,12)) for t in range(12)]
def blink(): return [full(6,12,sway_at(6,12),'half'),full(6,12,sway_at(6,12),'closed'),full(7,12,sway_at(7,12),'half')]

def walk():
    out=[]
    bob=[0,-1,-1,0,0,-1,-1,0]
    for t in range(8):
        sw=tuple(-1 if k<2 else v for k,v in enumerate(sway_at(t,8,2)))   # 옆머리는 뒤로 날리고 자락은 빠르게 흔들림
        out.append(shift(full(t,8,sw),0,bob[t]))
    return out

def stop():
    seq=[(-1,-1,1,1),(0,0,1,0),(0,0,-1,0),(0,0,0,0)]
    return [full(t,12,s) for t,s in enumerate(seq)]

def attack():
    # 몸은 그대로 앞으로 1칸 기울어졌다 돌아오고, 마력이 크게 타오르며 빛의 칼날을 휘두름
    out=[]
    lean=[0,0,1,1,1,1,0,0]
    fx=[None,'gather','blade_up','swing','slash','trail','fade',None]
    boost=[0.1,0.25,0.35,0.3,0.45,0.25,0.1,0]
    for i in range(8):
        img=shift(full(i,8,(0,0,-1 if i in (3,4,5) else 0,0),None,boost[i]),lean[i],0)
        f=fx[i]
        if f=='gather':
            for (dx,dy) in ((-3,-2),(2,-4),(4,1)): put(img,48+dx,36+dy,ETH[0])
            orb(img,47,36,1.5,i)
        elif f=='blade_up':
            for k in range(9): put(img,47+k//4,34-k,ETH[k%3]); put(img,48+k//4,34-k,ETH[4] if k>3 else ETH[1])
            star(img,49,24,1)
        elif f=='swing': arc(img,47,45,11,-75,-20,[(236,232,255),(196,172,255),(150,130,245)],2)
        elif f=='slash': arc(img,47,45,11,-60,45,[(255,255,255),(196,172,255),(120,200,255)],3); star(img,56,46,2)
        elif f=='trail':
            arc(img,47,45,12,-10,55,[(196,172,255),(150,130,245)],2)
            for (x,y) in ((57,40),(54,52),(59,47)): put(img,x,y,ETH[2])
        elif f=='fade':
            for (x,y) in ((55,50),(58,44),(52,54)): put(img,x,y,ETH[1])
        out.append(img)
    return out

def shear(img,k):
    out=np.zeros_like(img)
    for y in range(F):
        s=(62-y)//k if k else 0
        if s>0: out[y,s:]=img[y,:F-s]
        else: out[y]=img[y]
    return out
def lying(img,lift=0):
    r=np.rot90(img,k=-1); ys,xs=np.where(r[...,3]>0)
    h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1
    out=np.zeros_like(r); oy=62-h-lift; ox=(F-w)//2
    out[oy:oy+h,ox:ox+w]=r[ys.min():ys.max()+1,xs.min():xs.max()+1]
    return out
def die():
    nobody=np.zeros((F,F),bool)
    b=body_frame((0,0,0,0),'closed')
    fr=[full(0,8,(0,0,0,0),'half',0.3),full(1,8,(1,1,1,0),'closed',-0.2)]
    fr.append(shear(energy(b,2,8,-0.4),8)); fr.append(shear(b,4))
    fr.append(lying(b,3)); fr.append(lying(b,1)); fr.append(lying(b,0))
    l=lying(b,0).copy()
    for (x,y) in ((50,52),(53,49),(47,48)): put(l,x,y,ETH[1])
    fr.append(l)
    return fr

def operate():
    # 몸은 그대로, 마력이 손 앞에서 밝게 일렁임
    out=[]
    for t in range(6):
        img=full(t,6,sway_at(t,6),None,0.2+0.15*(t%2))
        if t%2: star(img,46,36,1)
        out.append(img)
    return out

def fly():
    return [shift(full(t,4,sway_at(t,4,1)),0,[-3,-4,-5,-4][t]) for t in range(4)]

def read():
    out=[]
    for i,(eye,sc) in enumerate([(None,0),(None,1),('half',2),('half',2),(None,2)]):
        img=full(i,5,(0,0,0,0),eye)
        if sc: scroll(img,34,40+sc)
        out.append(img)
    return out

def shape():
    # 마력을 손 앞으로 끌어모아 동그랗게 빚었다가 다시 풀어 놓음 (몸은 그대로)
    out=[]
    keep=[1.0,0.7,0.4,0.15,0,0,0,0.3,0.7,1.0]
    rad=[0,0,2.0,2.8,3.4,3.8,3.4,2.8,1.8,0]
    rng=np.random.RandomState(5); order=rng.permutation(len(EY))
    for i in range(10):
        pres=np.zeros((F,F),bool)
        k=int(len(EY)*keep[i]); sel=order[:k]; pres[EY[sel],EX[sel]]=True
        img=full(i,10,sway_at(i,10),'half' if i in (4,5) else None,0.15,pres)
        if rad[i]>0:
            orb(img,47,42,rad[i],i)
            if i in (5,6): star(img,52,37,1); star(img,42,38,1)
        out.append(img)
    return out

def salute():
    out=[]
    for i in range(10):
        lift=[0,1,2,3,3,3,3,2,1,0][i]
        L=[0,4,8,12,14,14,14,12,8,4][i]
        pres=None
        if 1<=i<=8: pres=np.zeros((F,F),bool)
        img=full(i,10,sway_at(i,10),None,0.2,pres)
        if 1<=i<=8:
            for k in range(L):
                put(img,48,42-k-lift,ETH[4] if k>L-3 else ETH[0]); put(img,49,42-k-lift,ETH[1])
            put(img,47,43-lift,DARK_E); put(img,50,43-lift,DARK_E); put(img,48,43-lift,ETH[3]); put(img,49,43-lift,ETH[3])
            if i in (4,5): star(img,48,42-L-lift-1,2)
        out.append(img)
    return out

LAYOUT=[('idle',idle),('run',walk),('die',die),('attack',attack),('operate',operate),('fly',fly),
        ('read',read),('shape',shape),('salute',salute),('stop',stop),('blink',blink)]

if __name__=='__main__':
    allf=[]; index={}
    for name,fn in LAYOUT:
        fr=fn(); index[name]=list(range(len(allf),len(allf)+len(fr))); allf+=fr
    s=np.zeros((F,F*len(allf),4),np.uint8)
    for i,f in enumerate(allf): s[:,i*F:(i+1)*F]=f
    Image.fromarray(s).save('magic_knight_hd.png'); json.dump(index,open('index.json','w'))
    print({k:(v[0],v[-1]) for k,v in index.items()},'total',len(allf))
    # 검사: 흔들리는 끝자락 말고는 몸이 원본과 똑같은지, 몸에 구멍이 없는지
    still=BODY.copy()
    for (m,_) in SWAY: still&=~m
    bad=[]
    for i,(b,eye) in enumerate(CHECK):
        diff=(b[still].astype(int)!=BASE[still].astype(int)).any(-1)
        if eye is None and diff.sum(): bad.append((i,'body changed',int(diff.sum())))
        miss=(BODY&(b[...,3]==0)).sum()
        if miss: bad.append((i,'holes',int(miss)))
    print('checked',len(CHECK),'body frames; problems:',bad if bad else 'none')
