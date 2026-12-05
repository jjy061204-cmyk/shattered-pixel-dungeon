import math
import numpy as np
from PIL import Image
N=16
def make(phase=0):
    body={}
    cx,cy=8,8.2
    for y in range(N):
        for x in range(N):
            dx,dy=x+0.5-cx,y+0.5-cy
            a=math.atan2(dy,dx)
            r=4.6+0.6*math.sin(3*a+0.7)+0.3*math.cos(5*a)
            # 비스듬히 기운 타원
            u=dx*math.cos(0.5)+dy*math.sin(0.5); v=-dx*math.sin(0.5)+dy*math.cos(0.5)
            if math.hypot(u/1.12,v/0.92)<=r: body[(x,y)]=1
    cols=[(255,182,232),(196,164,255),(124,170,255),(176,232,255),(150,120,240)]
    img=np.zeros((N,N,4),np.uint8)
    for (x,y) in body:
        k=int(((x*1.0+y*0.6)+phase))%5
        img[y,x]=cols[k]+(200,)
    # 외곽선
    for (x,y) in body:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if 0<=q[0]<N and 0<=q[1]<N and q not in body and img[q[1],q[0],3]==0:
                img[q[1],q[0]]=(62,40,118,235)
    # 안쪽 반짝이 (큰 별 하나·작은 빛 둘)
    for (x,y) in [(7,7),(6,7),(8,7),(7,6),(7,8)]: img[y,x]=(255,255,255,255)
    img[10,9]=(255,240,255,255); img[5,10]=(236,248,255,255)
    # 비스듬한 고리: 앞쪽(아래 반)은 덩어리 위에, 뒤쪽은 덩어리 밖에서만
    th=math.radians(-24); A,B=7.4,1.9
    pts={}
    for t in np.linspace(0,2*math.pi,400):
        X=8+A*math.cos(t)*math.cos(th)-B*math.sin(t)*math.sin(th)
        Y=8.4+A*math.cos(t)*math.sin(th)+B*math.sin(t)*math.cos(th)
        pts[(int(round(X)),int(round(Y)))]=math.sin(t)>0
    for (xi,yi),front in pts.items():
        if not (0<=xi<N and 0<=yi<N): continue
        if front: img[yi,xi]=(232,214,255,245)
        elif img[yi,xi,3]==0: img[yi,xi]=(170,146,236,200)
    # 바깥 반짝이
    for (x,y) in [(13,2),(12,2),(14,2),(13,1),(13,3)]: img[y,x]=(236,226,255,255)
    img[13,2]=(214,196,255,230); img[12,13]=(196,176,255,220)
    return img
im=make()
Image.fromarray(im).save('clay_icon.png')
Z=20
pv=Image.new('RGBA',(16*Z*2+10,16*Z),(0,0,0,255))
b=Image.fromarray(im).resize((16*Z,16*Z),Image.NEAREST)
for i,col in enumerate([(84,80,72),(28,28,30)]):
    bg=Image.new('RGBA',b.size,col+(255,)); bg.alpha_composite(b); pv.paste(bg,(i*(16*Z+10),0))
pv.save('clay_icon_pv.png')
