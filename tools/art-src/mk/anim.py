# 마법 기사 동작: 받은 그림을 그대로 쓰고, 부위를 나눠 '정수 칸' 이동만으로 움직임 (늘이거나 비틀지 않음)
import math, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'/home/claude/work/mk'); sys.path.insert(0,'/home/claude/work/chibi')
from parts import *
from anim64 import scroll

ORDER=['cape','skirt','hem','legsL','legsR','torso','hairL','hairR','head','sparkL','swirl']
UPPER={'torso','hairL','hairR','head'}
HEADED={'head','hairL','hairR'}
FLOAT={'swirl','sparkL'}          # 몸과 따로 떠다니는 마력 (틈 메우기 대상 아님)
BASE=REF.copy()

# ── 눈: 그림의 칸만 바꿔 감음 ──
SKIN=tuple(REF[32,33,:3]); LASH=tuple(REF[32,29,:3])
def eye_image(img,state):
    if state is None: return img
    out=img.copy()
    if state=='half':
        for x in (30,31): out[32,x,:3]=LASH
    else:
        for x in (30,31): out[32,x,:3]=SKIN; out[33,x,:3]=LASH
        out[33,29,:3]=LASH
    return out
FACE_BOX=(27,29,38,35)

def compose(off,eyes=None,hide=()):
    img_e=eye_image(BASE,eyes)
    out=np.zeros((F,F,4),np.uint8); cover=np.zeros((F,F),bool); body=np.zeros((F,F),bool)
    ga=off.get('all',(0,0)); up=off.get('upper',(0,0)); hd=off.get('headall',(0,0))
    for name in ORDER:
        if name in hide: continue
        dx,dy=off.get(name,(0,0)); dx+=ga[0]; dy+=ga[1]
        if name in UPPER: dx+=up[0]; dy+=up[1]
        if name in HEADED: dx+=hd[0]; dy+=hd[1]
        src=img_e if name=='head' else BASE
        ys,xs=np.where(LAYERS[name]); ny,nx=ys+dy,xs+dx
        ok=(ny>=0)&(ny<F)&(nx>=0)&(nx<F)
        out[ny[ok],nx[ok]]=src[ys[ok],xs[ok]]; cover[ny[ok],nx[ok]]=True
        if name not in FLOAT: body[ny[ok],nx[ok]]=True
    inside=np.zeros_like(body)
    m=A0&~SWIRL&~SPARKL; ys0,xs0=np.where(m); ny0,nx0=ys0+ga[1],xs0+ga[0]
    ok0=(ny0>=0)&(ny0<F)&(nx0>=0)&(nx0<F); inside[ny0[ok0],nx0[ok0]]=True
    closed=ndi.binary_closing(body,np.ones((3,3)),iterations=2)|ndi.binary_fill_holes(body)
    gap=closed&~cover&(inside|ndi.binary_fill_holes(body))
    if gap.any():
        _,(iy,ix)=ndi.distance_transform_edt(~body,return_indices=True)
        out[gap]=out[iy[gap],ix[gap]]
    return out

def put(img,x,y,c,a=255):
    x,y=int(round(x)),int(round(y))
    if 0<=x<F and 0<=y<F: img[y,x]=tuple(c)+(a,)
# 에테르 빛깔 (그림의 마력 색에서)
ETH=[(196,172,255),(150,130,245),(120,200,255),(255,190,240),(236,232,255)]
DARK_E=(70,50,150)
def star(img,cx,cy,r=1,c=(236,232,255)):
    put(img,cx,cy,c)
    for i in range(1,r+1):
        for dx,dy in ((i,0),(-i,0),(0,i),(0,-i)): put(img,cx+dx,cy+dy,ETH[0] if i==r else c)
def orb(img,cx,cy,r,t=0):
    """에테르 점토 덩어리: 여러 빛깔이 섞여 돌고, 가장자리는 어두운 보라"""
    for y in range(int(cy-r-1),int(cy+r+2)):
        for x in range(int(cx-r-1),int(cx+r+2)):
            d=math.hypot(x-cx,y-cy)
            if d<=r+0.3:
                if d>r-0.8: put(img,x,y,DARK_E)
                else: put(img,x,y,ETH[int((x*3+y*2+t))%4])
    put(img,cx-1,cy-1,(255,255,255))

BODY={}
def frame(off,eyes=None,hide=()):
    b=compose(off,eyes,hide); BODY[len(BODY)]=(b,eyes,off,hide); return b

def swirl_float(t,n,amp=1):
    return (int(round(0.6*math.sin(2*math.pi*t/n+0.8))), int(round(amp*math.sin(2*math.pi*t/n))))

# ───────── 동작 ─────────
def idle_off(t):
    n=12
    breath=[0,0,0,0,1,1,1,1,1,0,0,0][t]
    head=[0,0,0,0,0,0,0,0,0,1,0,0][t]
    hair=[0,0,0,0,0,1,1,0,0,0,0,0][t]
    o={'upper':(0,breath),'headall':(0,head),'hairL':(0,hair),'hairR':(0,hair),
       'cape':(int(round(0.8*math.sin(2*math.pi*t/n-1.2))),0),'hem':(int(round(0.7*math.sin(2*math.pi*t/n-2.0))),0),
       'swirl':swirl_float(t,n),'sparkL':(0,int(round(math.sin(2*math.pi*t/n+2.0))))}
    return o
def twinkle(img,t):
    # 오른쪽 위 반짝이가 깜빡이듯 커졌다 작아짐
    if t%6 in (2,3): star(img,49,30,2)
def idle():
    out=[]
    for t in range(12):
        img=frame(idle_off(t)); twinkle(img,t); out.append(img)
    return out
def blink(): return [frame(idle_off(6),'half'),frame(idle_off(6),'closed'),frame(idle_off(7),'half')]

def walk():
    # 작게 통통: 몸 전체가 1칸 오르내리고, 발은 번갈아 1칸만 들림. 가로로 따로 밀리는 부위를 없애 그림이 찢어지지 않게
    bob=[0,-1,-1,0,0,-1,-1,0]
    headlag=[0,0,1,0,0,0,1,0]
    footL=[(0,0),(0,-1),(0,-1),(0,0),(0,0),(0,0),(0,0),(0,0)]
    footR=[(0,0),(0,0),(0,0),(0,0),(0,0),(0,-1),(0,-1),(0,0)]
    cape=[0,0,-1,-1,0,0,-1,-1]
    swirl=[(-1,0),(-1,0),(-1,1),(-1,1),(-1,0),(-1,0),(-1,1),(-1,1)]
    out=[]
    for t in range(8):
        o={'all':(0,bob[t]),'headall':(0,headlag[t]),'cape':(cape[t],0),
           'legsL':footL[t],'legsR':footR[t],'swirl':swirl[t],'sparkL':(-1,[0,1,0,0,0,1,0,0][t])}
        out.append(frame(o))
    return out

def stop():
    seq=[(-1,0,1),(0,1,0),(0,0,0),(0,0,0)]
    out=[]
    for cape,hair,sw in seq:
        out.append(frame({'cape':(cape,0),'hairL':(0,hair),'hairR':(0,hair),'swirl':(sw,0)}))
    return out

def arc(img,cx,cy,r,a0,a1,cols,w=2):
    """초승달 모양 참격: 반지름 r에서 바깥으로 w칸, 바깥쪽일수록 밝게"""
    for k in range(w):
        rr=r+k
        steps=int(abs(a1-a0)*rr/40)+2
        for i in range(steps+1):
            a=math.radians(a0+(a1-a0)*i/steps)
            put(img,cx+rr*math.cos(a),cy+rr*math.sin(a),cols[min(k,len(cols)-1)])

def attack():
    # 에테르 점토가 앞으로 모여 칼날 모양으로 빚어지고, 내려베며 빛의 호를 남김
    specs=[(-1,(1,0),None),(0,(2,-3),'gather'),(0,(3,-5),'blade_up'),(1,(5,-2),'swing'),
           (2,(6,1),'slash'),(1,(4,2),'trail'),(0,(2,1),'fade'),(0,(0,0),None)]
    out=[]
    for i,(lean,sw,fx) in enumerate(specs):
        o={'upper':(lean,0),'swirl':sw,'cape':(-1 if i in (3,4,5) else 0,0),'hem':(-1 if i in (4,5) else 0,0),
           'hairL':(-1 if i in (4,5) else 0,0),'hairR':(-1 if i in (4,5) else 0,0)}
        img=frame(o)
        if fx=='gather':
            for (dx,dy) in ((-3,-2),(2,-4),(4,1)): put(img,48+dx,36+dy,ETH[0])
            orb(img,47,36,1.5,i)
        elif fx=='blade_up':
            for k in range(9): put(img,46+k//4,34-k,ETH[k%3]); put(img,47+k//4,34-k,ETH[4] if k>3 else ETH[1])
            star(img,48,24,1)
        elif fx=='swing':
            arc(img,46,45,11,-75,-20,[(236,232,255),(196,172,255),(150,130,245)],2)
        elif fx=='slash':
            arc(img,46,45,11,-60,45,[(255,255,255),(196,172,255),(120,200,255)],3)
            star(img,55,46,2)
        elif fx=='trail':
            arc(img,46,45,12,-10,55,[(196,172,255),(150,130,245)],2)
            for (x,y) in ((56,40),(53,52),(58,47)): put(img,x,y,ETH[2])
        elif fx=='fade':
            for (x,y) in ((54,50),(57,44),(51,54)): put(img,x,y,ETH[1])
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
    fr=[]
    fr.append(frame({'upper':(-1,0),'swirl':(1,1)},'half'))
    fr.append(frame({'upper':(0,1),'headall':(0,1),'swirl':(1,3),'sparkL':(0,2)},'closed'))
    b=compose({'upper':(0,2),'headall':(0,1)},'closed',hide=('swirl','sparkL')); BODY[len(BODY)]=(b,'closed',None,('swirl',))
    s1=shear(b,8); orb(s1,50,50,1.5); fr.append(s1)
    fr.append(shear(b,4))
    flat=compose({'cape':(0,1)},'closed',hide=('swirl','sparkL')); BODY[len(BODY)]=(flat,'closed',None,('swirl',))
    fr.append(lying(flat,3)); fr.append(lying(flat,1))
    l=lying(flat,0); fr.append(l)
    l2=l.copy()
    for (x,y) in ((50,52),(53,49),(47,48)): put(l2,x,y,ETH[1])
    fr.append(l2)
    return fr

def operate():
    out=[]
    for t in range(6):
        o={'upper':(0,1),'headall':(0,1 if t else 0),'swirl':(-3,[-2,-3,-2,-3,-2,-3][t]),'hairL':(0,1 if t in (1,4) else 0),'hairR':(0,1 if t in (2,5) else 0)}
        img=frame(o)
        if t%2: star(img,44,34,1)
        out.append(img)
    return out

def fly():
    out=[]
    for t in range(4):
        o={'all':(0,[-3,-4,-5,-4][t]),'legsL':(0,-1),'legsR':(0,-1),'cape':([1,0,-1,0][t],0),'hem':([0,1,0,-1][t],0),
           'hairL':(0,[0,1,0,0][t]),'hairR':(0,[0,0,1,0][t]),'swirl':(0,[0,-1,-1,0][t])}
        out.append(frame(o))
    return out

def read():
    out=[]
    specs=[(0,None,0),(1,None,1),(1,'half',2),(1,'half',2),(1,None,2)]
    for hd,eyes,sc in specs:
        img=frame({'headall':(0,hd),'swirl':(-2,-1)},eyes)
        if sc: scroll(img,34,40+sc)
        out.append(img)
    return out

def shape():
    # 고유 대기 1: 에테르 점토를 손 위에 모아 동그랗게 빚었다가, 빛을 내며 다시 풀어 놓음
    out=[]
    pos=[(46,40),(46,42),(47,45),(47,45),(47,45),(47,45),(47,45),(47,45),(46,42),(46,40)]
    for i,(cx,cy) in enumerate(pos):
        hide=('swirl',) if 2<=i<=7 else ()
        o={'swirl':((cx-46)//2,(cy-40)//2) ,'headall':(0,1 if 3<=i<=6 else 0)}
        img=frame(o,'half' if i in (4,5) else None,hide)
        if 2<=i<=7:
            r=[0,0,2.5,3.0,3.5,3.8,3.5,2.8][i]
            orb(img,cx,cy-3,r,i)
            if i in (5,6): star(img,cx+4,cy-7,1); star(img,cx-4,cy-6,1)
        out.append(img)
    return out

def salute():
    # 고유 대기 2: 기사의 경례 - 점토를 곧게 세운 빛의 칼날로 빚어 들어 올렸다 내림
    out=[]
    for i in range(10):
        lift=[0,1,2,3,3,3,3,2,1,0][i]
        hide=('swirl',) if 1<=i<=8 else ()
        img=frame({'upper':(0,0),'headall':(0,0)},None,hide)
        if 1<=i<=8:
            L=[0,4,8,12,14,14,14,12,8,4][i]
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
    Image.fromarray(s).save('magic_knight_hd.png')
    json.dump(index,open('index.json','w'))
    print({k:(v[0],v[-1]) for k,v in index.items()},'total',len(allf))
    # ───── 검사 ─────
    problems=[]
    BASE_HOLES=(ndi.binary_fill_holes(A0)&~A0).sum()
    ref_face=BASE[FACE_BOX[1]:FACE_BOX[3],FACE_BOX[0]:FACE_BOX[2]].astype(int)
    base_h=np.ptp(np.where(A0&~SWIRL&~SPARKL)[0])+1
    for i,(b,eyes,off,hide) in BODY.items():
        body=b.copy()
        al=b[...,3]>0
        holes=(ndi.binary_fill_holes(al)&~al).sum()
        if holes>BASE_HOLES+4: problems.append((i,'holes',int(holes-BASE_HOLES)))
        if eyes is None:
            best=min(np.abs(b[FACE_BOX[1]+dy:FACE_BOX[3]+dy,FACE_BOX[0]+dx:FACE_BOX[2]+dx].astype(int)-ref_face).sum()
                     for dy in range(-6,6) for dx in range(-3,4))
            if best: problems.append((i,'face changed',best))
    print('checked',len(BODY),'body frames; problems:',problems if problems else 'none')
