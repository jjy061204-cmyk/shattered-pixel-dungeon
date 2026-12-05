# 고대 성소 도트용 공통 도구: 부위별 마스크 → 재질 램프로 자동 음영 → 외곽선
from PIL import Image
import math, random

RAMPS={
 'stone':[(34,36,32),(58,62,54),(88,92,78),(120,122,102),(156,154,128),(194,188,158)],
 'dstone':[(26,26,24),(42,44,40),(64,66,58),(88,90,80),(112,112,98)],
 'gold':[(84,56,18),(140,96,30),(200,152,52),(244,212,112),(255,240,180)],
 'moss':[(34,58,28),(58,92,40),(92,132,54),(136,172,76)],
 'teal':[(18,84,88),(40,160,160),(120,236,224),(214,255,248)],
 'blade':[(52,62,66),(104,118,120),(168,184,182),(226,238,232),(250,255,252)],
}
OUT=(20,20,18,255)

def shade_part(mask, ramp, base, rough=0.0, seed=0, rim=True):
    """mask: set of (x,y). returns dict (x,y)->rgb. 빛은 왼쪽 위에서."""
    r=random.Random(seed)
    R=RAMPS[ramp]; out={}
    for (x,y) in mask:
        up=(x,y-1) not in mask; lf=(x-1,y) not in mask
        dn=(x,y+1) not in mask; rt=(x+1,y) not in mask
        up2=(x,y-2) not in mask
        t=base
        if up: t+=1
        if up and lf: t+=1
        elif lf and not dn: t+=0
        if dn: t-=1
        if rt and not up: t-=1
        if dn and rt: t-=0
        if not up and up2 and t==base: t+=0
        if rough and r.random()<rough: t+=r.choice((-1,1))
        t=max(0,min(len(R)-1,t))
        out[(x,y)]=R[t]
    return out

class Canvas:
    def __init__(s,w,h):
        s.w=w; s.h=h; s.px={}; s.owner={}
    def part(s, mask, ramp, base, rough=0.0, seed=0, sep=True):
        mask={(x,y) for (x,y) in mask if 0<=x<s.w and 0<=y<s.h}
        cols=shade_part(mask,ramp,base,rough,seed)
        s.n=getattr(s,'n',0)+1; pid=s.n
        R=RAMPS[ramp]
        for p,c in cols.items():
            x,y=p
            if sep:
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    q=(x+dx,y+dy)
                    if q not in mask and q in s.px:
                        c=R[max(0,min(base-2,len(R)-1))]; break
            s.px[p]=c; s.owner[p]=pid
        return mask
    def put(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h:
            if c is None: s.px.pop((x,y),None)
            else: s.px[(x,y)]=c
    def get(s,x,y): return s.px.get((x,y))
    def img(s, outline=True):
        im=Image.new('RGBA',(s.w,s.h),(0,0,0,0))
        for (x,y),c in s.px.items(): im.putpixel((x,y),tuple(c[:3])+((c[3],) if len(c)>3 else (255,)))
        if outline:
            o=im.copy()
            for y in range(s.h):
                for x in range(s.w):
                    if (x,y) in s.px: continue
                    if any((x+dx,y+dy) in s.px and (len(s.px[(x+dx,y+dy)])<4 or s.px[(x+dx,y+dy)][3]==255) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
                        o.putpixel((x,y),OUT)
            im=o
        return im

# 모양 마스크 도우미
def rect(x0,y0,x1,y1):
    return {(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)}
def ell(cx,cy,rx,ry):
    s=set()
    for y in range(int(cy-ry-1),int(cy+ry+2)):
        for x in range(int(cx-rx-1),int(cx+rx+2)):
            if ((x-cx)/max(rx,.01))**2+((y-cy)/max(ry,.01))**2<=1.0: s.add((x,y))
    return s
def poly(pts):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; s=set()
    for y in range(int(min(ys)),int(max(ys))+1):
        for x in range(int(min(xs)),int(max(xs))+1):
            px,py=x+0.5,y+0.5; inside=False; j=len(pts)-1
            for i in range(len(pts)):
                xi,yi=pts[i]; xj,yj=pts[j]
                if ((yi>py)!=(yj>py)) and (px < (xj-xi)*(py-yi)/(yj-yi+1e-9)+xi): inside=not inside
                j=i
            if inside: s.add((x,y))
    return s
def line(x0,y0,x1,y1,w=1):
    s=set(); n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
    for i in range(n+1):
        t=i/max(n,1); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        for dx in range(w):
            for dy in range(w):
                s.add((int(round(x))+dx-(w-1)//2,int(round(y))+dy-(w-1)//2))
    return s

def moss(c, mask, seed=1, amount=0.5, drip=True):
    """윗면에 이끼를 얹음"""
    r=random.Random(seed); R=RAMPS['moss']
    for (x,y) in sorted(mask):
        if (x,y-1) not in mask and r.random()<amount:
            c.put(x,y,R[r.choice((1,2,2,3))])
            if r.random()<0.6 and (x,y+1) in mask: c.put(x,y+1,R[r.choice((0,1,1))])
            if drip and r.random()<0.25 and (x,y+2) in mask: c.put(x,y+2,R[0])

def cracks(c, mask, seed=2, n=2, ramp='stone'):
    r=random.Random(seed); pts=sorted(mask)
    for _ in range(n):
        x,y=r.choice(pts)
        for i in range(r.randint(2,4)):
            if (x,y) in mask: c.put(x,y,RAMPS[ramp][0])
            x+=r.choice((-1,0,1)); y+=1

def sheet(frames,fw,fh,cols=16):
    rows=(len(frames)+cols-1)//cols
    out=Image.new('RGBA',(fw*cols,fh*rows),(0,0,0,0))
    for i,f in enumerate(frames): out.alpha_composite(f,((i%cols)*fw,(i//cols)*fh))
    return out

def crumble(im,p,seed=1):
    r=random.Random(seed); w,h=im.size
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    pix=[(x,y,im.getpixel((x,y))) for y in range(h) for x in range(w) if im.getpixel((x,y))[3]>0]
    for x,y,px in sorted(pix,key=lambda q:-q[1]):
        if r.random()<p*0.8: continue
        fall=p*p*(h-y)*0.95*r.random()+p*2
        ny=min(h-1,int(y+fall)); nx=x+int((r.random()-0.5)*p*5)
        while 0<=nx<w and ny>0 and out.getpixel((nx,ny))[3]>0: ny-=1
        if 0<=nx<w and 0<=ny<h:
            c=px
            if p>0.3 and px[0]+px[1]+px[2]<200: c=(px[0],px[1],px[2],px[3])
            out.putpixel((nx,ny),c)
    return out

def preview(im, scale=6, bg=(52,58,50,255)):
    b=Image.new('RGBA',im.size,bg); b.alpha_composite(im)
    return b.resize((im.width*scale,im.height*scale),Image.NEAREST)
