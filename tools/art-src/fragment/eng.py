# 보스 전용 정밀 도트 엔진: 부위 마스크 → 베벨 음영 + 디더 → 질감 → 빛 번짐 → 외곽선
from PIL import Image
import math, random

R={
 'st':[(24,26,23),(38,41,36),(54,58,50),(72,77,66),(94,98,83),(118,121,101),(146,147,123),(178,176,148),(206,202,172)],
 'ds':[(18,19,17),(30,32,28),(44,47,41),(60,63,55),(78,81,70),(98,100,86)],
 'gd':[(66,42,14),(108,72,22),(156,112,36),(206,160,60),(240,206,110),(255,240,184)],
 'ms':[(26,46,24),(40,70,32),(62,100,42),(92,136,56),(132,172,76),(176,206,110)],
 'cl':[(8,26,32),(12,40,46),(18,58,62),(28,80,82),(44,106,104)],
 'tl':[(12,58,62),(22,104,108),(44,168,166),(110,232,220),(196,255,246),(244,255,252)],
}
OUT=(14,14,12)
BAYER=[[0.0,0.5],[0.75,0.25]]

def capsule(x0,y0,x1,y1,r0,r1=None):
    if r1 is None: r1=r0
    s=set(); m=max(r0,r1)+1
    for y in range(int(min(y0,y1)-m),int(max(y0,y1)+m)+1):
        for x in range(int(min(x0,x1)-m),int(max(x0,x1)+m)+1):
            px,py=x+0.5,y+0.5
            dx,dy=x1-x0,y1-y0; L2=dx*dx+dy*dy
            t=0 if L2==0 else max(0,min(1,((px-x0)*dx+(py-y0)*dy)/L2))
            cx,cy=x0+dx*t,y0+dy*t; r=r0+(r1-r0)*t
            if (px-cx)**2+(py-cy)**2<=r*r: s.add((x,y))
    return s
def ell(cx,cy,rx,ry):
    s=set()
    for y in range(int(cy-ry-1),int(cy+ry+2)):
        for x in range(int(cx-rx-1),int(cx+rx+2)):
            if ((x+0.5-cx)/max(rx,.01))**2+((y+0.5-cy)/max(ry,.01))**2<=1.0: s.add((x,y))
    return s
def poly(pts):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; s=set()
    for y in range(int(min(ys))-1,int(max(ys))+2):
        for x in range(int(min(xs))-1,int(max(xs))+2):
            px,py=x+0.5,y+0.5; inside=False; j=len(pts)-1
            for i in range(len(pts)):
                xi,yi=pts[i]; xj,yj=pts[j]
                if ((yi>py)!=(yj>py)) and (px<(xj-xi)*(py-yi)/(yj-yi+1e-9)+xi): inside=not inside
                j=i
            if inside: s.add((x,y))
    return s
def rect(x0,y0,x1,y1): return {(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)}
def line(x0,y0,x1,y1):
    s=set(); n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
    for i in range(n+1):
        t=i/max(n,1); s.add((int(round(x0+(x1-x0)*t)),int(round(y0+(y1-y0)*t))))
    return s
def shift(m,dx,dy): return {(x+dx,y+dy) for (x,y) in m}

class OImg:
    """칸(0,0)~(w,h) 바깥까지 그릴 수 있는 그림 (12-28: 높이 든 칼·날개 끝이 칸 가장자리에서 잘리던 것)
       좌표는 칸 기준 그대로라 음수도 됨. 테두리는 X0·Y0·X1·Y1"""
    X0,Y0,X1,Y1=0,0,192,192
    def __init__(s,im=None): s.im=im or Image.new('RGBA',(s.X1-s.X0,s.Y1-s.Y0),(0,0,0,0)); s.p=s.im.load(); s.size=s.im.size
    def load(s): return s
    def __getitem__(s,q): return s.p[q[0]-s.X0,q[1]-s.Y0]
    def __setitem__(s,q,c): s.p[q[0]-s.X0,q[1]-s.Y0]=c
    def getpixel(s,q): return s[q]
    def putpixel(s,q,c): s[q]=c
    def copy(s): return OImg(s.im.copy())
    def alpha_composite(s,o): s.im.alpha_composite(o.im); s.p=s.im.load()
class Cv:
    def __init__(s,w,h):
        s.w=w;s.h=h;s.px={};s.mat={};s.glow=set();s.n=0;s.xf=None;s.nosp=set();s.off=(0,0)
    def fin(s,p):
        if s.xf: p=s.xf(p)
        return (int(p[0])+s.off[0],int(p[1])+s.off[1])
    def inb(s,p): return OImg.X0<=p[0]<OImg.X1 and OImg.Y0<=p[1]<OImg.Y1
    def part(s,mask,ram,base,grad=1.0,sep=True,rough=0.0,seed=0,rim=True,top=None,bot=None):
        """베벨 음영. top/bot: 부위의 세로 범위(그라데이션용)"""
        mask={s.fin(p) for p in mask}
        mask={p for p in mask if s.inb(p)}
        if not mask: return mask
        rr=random.Random(seed); ramp=R[ram]
        ys=[p[1] for p in mask]; t0=top if top is not None else min(ys); t1=bot if bot is not None else max(ys)
        def dist(p,dx,dy,cap=3):
            x,y=p
            for k in range(1,cap+1):
                if (x+dx*k,y+dy*k) not in mask: return k
            return cap+1
        s.n+=1; pid=s.n
        for p in mask:
            du,dd,dl,dr=dist(p,0,-1),dist(p,0,1),dist(p,-1,0),dist(p,1,0)
            L=0.0
            if rim:
                if du==1: L+=2 if dl<=3 else 1.4
                elif du==2: L+=0.7
                if dl==1: L+=0.9
                if dd==1: L-=1.8
                elif dd==2: L-=0.7
                if dr==1: L-=1.0
                elif dr==2: L-=0.3
            g=(0.5-(p[1]-t0)/max(1,(t1-t0)))*grad
            v=base+L+g
            if rough and rr.random()<rough: v+=rr.choice((-1,1))*0.8
            v+=(BAYER[p[1]%2][p[0]%2]-0.375)*0.55
            tone=int(math.floor(v))
            tone=max(0,min(len(ramp)-1,tone))
            c=ramp[tone]
            if sep:
                for q in ((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1)):
                    if q not in mask and q in s.px and s.mat.get(q)!=pid:
                        c=ramp[max(0,min(tone,base)-2)]; break
            s.px[p]=c; s.mat[p]=pid
            s.glow.discard(p)
        return mask
    def put(s,x,y,c,glow=False):
        p=s.fin((int(x),int(y)))
        if not s.inb(p): return
        if c is None: s.px.pop(p,None); s.glow.discard(p); return
        s.px[p]=c
        if glow: s.glow.add(p)
        else: s.glow.discard(p)
    def fill(s,mask,c,glow=False):
        for p in mask: s.put(p[0],p[1],c,glow)
    def spill(s,radius=2.6,amt=0.35,col=None,skip=None):
        col=col or R['tl'][2]
        g=list(s.glow); new={}
        for p,c in s.px.items():
            if p in s.glow: continue
            if skip and p in skip: continue
            best=99
            for q in g:
                d=(p[0]-q[0])**2+(p[1]-q[1])**2
                if d<best: best=d
            if best<=radius*radius:
                k=amt*(1-math.sqrt(best)/(radius+0.5))
                new[p]=tuple(int(c[i]*(1-k)+col[i]*k) for i in range(3))
        s.px.update(new)
    def img(s,outline=True):
        im=OImg()
        for (x,y),c in s.px.items():
            im.putpixel((x,y),tuple(c[:3])+((c[3],) if len(c)>3 else (255,)))
        if outline:
            o=im.copy()
            for y in range(OImg.Y0,OImg.Y1):
                for x in range(OImg.X0,OImg.X1):
                    if (x,y) in s.px: continue
                    n=[(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
                    if any(q in s.px and (len(s.px[q])<4 or s.px[q][3]==255) for q in n):
                        o.putpixel((x,y),OUT+(255,))
            im=o
        return im

def mossify(cv, mask, seed, amt=0.6, drip=0.3, flowers=0.0):
    rr=random.Random(seed); M=R['ms']
    for (x,y) in sorted(mask):
        if (x,y-1) in mask: continue
        if rr.random()>amt: continue
        cv.put(x,y,M[rr.choice((2,3,3,4))])
        if (x,y+1) in mask and rr.random()<0.75: cv.put(x,y+1,M[rr.choice((1,2,2))])
        if rr.random()<drip:
            yy=y+2
            while (x,yy) in mask and rr.random()<0.6:
                cv.put(x,yy,M[rr.choice((0,1))]); yy+=1
        if rr.random()<0.35 and (x,y-1) not in mask: cv.put(x,y-1,M[rr.choice((3,4,5))])
        if flowers and rr.random()<flowers: cv.put(x,y-1,R['gd'][4])

def crack(cv, mask, x, y, n, seed, ram='st'):
    rr=random.Random(seed)
    for i in range(n):
        if (x,y) in mask:
            cv.put(x,y,R[ram][1])
            if (x+1,y) in mask and rr.random()<0.5: cv.put(x+1,y,R[ram][5])
        x+=rr.choice((-1,0,0,1)); y+=1

def crumble(im,p,seed=1,keep_glow=True):
    rr=random.Random(seed); w,h=im.size
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    pix=[(x,y,im.getpixel((x,y))) for y in range(h) for x in range(w) if im.getpixel((x,y))[3]>0]
    for x,y,px in sorted(pix,key=lambda q:-q[1]):
        if rr.random()<p*0.78: continue
        fall=p*p*(h-y)*0.95*rr.random()+p*3
        ny=min(h-1,int(y+fall)); nx=x+int(round((rr.random()-0.5)*p*7))
        while 0<=nx<w and ny>0 and out.getpixel((nx,ny))[3]>0: ny-=1
        if 0<=nx<w and 0<=ny<h:
            c=px
            # 빛 꺼짐
            if c[2]>c[0]+40 and c[1]>c[0]+40: c=(int(c[0]*0.5+30),int(c[1]*0.55+20),int(c[2]*0.55+20),c[3])
            out.putpixel((nx,ny),c)
    return out

def sheet(frames,fw,fh,cols=16):
    rows=(len(frames)+cols-1)//cols
    out=Image.new('RGBA',(fw*cols,fh*rows),(0,0,0,0))
    for i,f in enumerate(frames): out.alpha_composite(f,((i%cols)*fw,(i//cols)*fh))
    return out
def preview(im,scale=6,bg=(44,48,40,255)):
    b=Image.new('RGBA',im.size,bg); b.alpha_composite(im)
    return b.resize((im.width*scale,im.height*scale),Image.NEAREST)


def collapse(im,p,seed=1,cs=3):
    """덩어리들이 무너져 내려 낮은 돌무더기가 됨 (p: 0~1)"""
    rr=random.Random(seed); w,h=im.size
    chunks={}
    for y in range(h):
        for x in range(w):
            c=im.getpixel((x,y))
            if c[3]==0: continue
            chunks.setdefault((x//cs,y//cs),[]).append((x,y,c))
    keys=sorted(chunks,key=lambda k:(-k[1],rr.random()))
    ncol=w//cs+1
    stack=[0]*ncol                       # 칸 수로 쌓인 높이
    cx=w/(2*cs)
    def cap(c):                          # 무더기 모양: 가운데가 높은 언덕
        d=abs(c+0.5-cx)/(w/(2*cs))
        return max(0,int(round(5.2*(1-d*d))))
    plan={}
    for kx,ky in keys:
        best=None
        for c in range(max(0,kx-3),min(ncol,kx+4)):
            if stack[c]<cap(c):
                sc=stack[c]+abs(c-kx)*0.7+rr.random()*0.3
                if best is None or sc<best[0]: best=(sc,c)
        if best is None:
            plan[(kx,ky)]=None; continue
        c=best[1]; plan[(kx,ky)]=(c,stack[c]); stack[c]+=1
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    for (kx,ky),pts in sorted(chunks.items(),key=lambda kv:kv[0][1]):
        tgt=plan[(kx,ky)]
        delay=(1-ky*cs/h)*0.25+rr.random()*0.15
        t=max(0.0,min(1.0,(p-delay)/max(0.01,1-delay)))
        e2=t*t*(3-2*t)
        if tgt is None:
            if t>0.55: continue
            fx,fy=kx*cs+rr.choice((-4,4)),h-cs
        else:
            fx,fy=tgt[0]*cs,h-cs*(tgt[1]+1)
        dx=(fx-kx*cs)*e2; dy=(fy-ky*cs)*e2
        dark=1-0.22*e2
        for (x,y,c) in pts:
            nx,ny=int(round(x+dx)),int(round(y+dy))
            if not (0<=nx<w and 0<=ny<h): continue
            cc=c
            if c[2]>c[0]+40 and c[1]>c[0]+40 and e2>0.15: cc=(int(c[0]*0.45+26),int(c[1]*0.5+22),int(c[2]*0.5+20),c[3])
            cc=(int(cc[0]*dark),int(cc[1]*dark),int(cc[2]*dark),cc[3])
            out.putpixel((nx,ny),cc)
    return out

def ik(a,b,l1,l2,side):
    """두 마디 관절: a(어깨/골반)→b(주먹/발목), 관절은 side(-1 왼쪽, +1 오른쪽) 바깥으로 굽음"""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 0.01
    if d>=l1+l2-0.05:
        t=l1/(l1+l2); return (a[0]+dx*t,a[1]+dy*t)
    d=max(d,abs(l1-l2)+0.05)
    x=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-x*x))
    ux,uy=dx/d,dy/d; mx,my=a[0]+ux*x,a[1]+uy*x
    c1=(mx-uy*h,my+ux*h); c2=(mx+uy*h,my-ux*h)
    return c1 if (c1[0]-c2[0])*side>0 else c2
