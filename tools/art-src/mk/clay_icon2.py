import math
import numpy as np
from PIL import Image
N=16
O=(62,40,118)
def blob_mask():
    m=np.zeros((N,N),bool)
    for y in range(N):
        for x in range(N):
            dx,dy=x+0.5-8,y+0.5-8
            a=math.atan2(dy,dx)
            r=4.4+0.5*math.sin(3*a+0.7)+0.25*math.cos(5*a)
            u=dx*math.cos(0.5)+dy*math.sin(0.5); v=-dx*math.sin(0.5)+dy*math.cos(0.5)
            m[y,x]=math.hypot(u/1.15,v/0.95)<=r
    return m
def ring_pts():
    th=math.radians(-22); A,B=7.2,2.1
    res={}
    for t in np.linspace(0,2*math.pi,720):
        X=8+A*math.cos(t)*math.cos(th)-B*math.sin(t)*math.sin(th)
        Y=8.6+A*math.cos(t)*math.sin(th)+B*math.sin(t)*math.cos(th)
        p=(int(math.floor(X)),int(math.floor(Y)))
        res.setdefault(p,math.sin(t)>0)
    return res
m=blob_mask()
img=np.zeros((N,N,4),np.uint8)
cols=[(255,182,232),(214,150,236),(196,164,255),(124,170,255),(96,190,236),(150,120,240)]
for y in range(N):
    for x in range(N):
        if m[y,x]:
            k=int((x*0.8+y*0.55))%6
            img[y,x]=cols[k]+(205,)
for y in range(N):
    for x in range(N):
        if not m[y,x] and any(0<=x+dx<N and 0<=y+dy<N and m[y+dy,x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
            img[y,x]=O+(235,)
for (x,y) in [(7,7),(6,7),(8,7),(7,6),(7,8)]: img[y,x]=(255,255,255,255)
img[10,9]=(255,236,255,255); img[5,10]=(236,248,255,255)
rp=ring_pts()
for (x,y),front in rp.items():
    if not (0<=x<N and 0<=y<N): continue
    if front: img[y,x]=(250,244,255,250)
    elif img[y,x,3]==0: img[y,x]=(168,144,236,190)
for (x,y) in [(13,1),(12,2),(13,2),(14,2),(13,3)]: img[y,x]=(240,232,255,255)
img[13,1]=(214,196,255,220)
Image.fromarray(img).save('clay_icon.png')
Z=20
pv=Image.new('RGBA',(16*Z*2+10,16*Z),(0,0,0,255))
b=Image.fromarray(img).resize((16*Z,16*Z),Image.NEAREST)
for i,col in enumerate([(84,80,72),(28,28,30)]):
    bg=Image.new('RGBA',b.size,col+(255,)); bg.alpha_composite(b); pv.paste(bg,(i*(16*Z+10),0))
pv.save('clay_icon_pv.png')
print(sorted(rp.items())[:5], len(rp))
