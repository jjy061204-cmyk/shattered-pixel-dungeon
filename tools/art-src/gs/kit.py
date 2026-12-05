from PIL import Image
import math
N=32
class C:
    def __init__(s): s.m={}   # (x,y) -> material name
    def put(s,x,y,mat):
        x=int(x); y=int(y)
        if 0<=x<N and 0<=y<N: s.m[(x,y)]=mat
    def ell(s,cx,cy,rx,ry,mat,clip=None):
        for y in range(N):
            for x in range(N):
                if ((x+0.5-cx)/rx)**2+((y+0.5-cy)/ry)**2<=1 and (clip is None or clip(x,y)): s.m[(x,y)]=mat
    def poly(s,pts,mat):
        for y in range(N):
            yc=y+0.5; xs=[]
            for i in range(len(pts)):
                (x1,y1),(x2,y2)=pts[i],pts[(i+1)%len(pts)]
                if (y1<=yc<y2) or (y2<=yc<y1):
                    xs.append(x1+(yc-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]):
                for x in range(N):
                    if a<=x+0.5<=b: s.m[(x,y)]=mat
    def line(s,pts,mat,w=1):
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
            n=int(max(abs(x2-x1),abs(y2-y1))*2)+1
            for i in range(n+1):
                t=i/n; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
                for dx in range(w):
                    for dy in range(w): s.put(x+dx-(w-1)/2,y+dy-(w-1)/2,mat)
    def erase(s,pred):
        s.m={k:v for k,v in s.m.items() if not pred(*k)}
    def shifted(s,dx,dy,pred=None):
        o=C()
        for (x,y),v in s.m.items():
            if pred is None or pred(x,y,v): o.put(x+dx,y+dy,v)
            else: o.put(x,y,v)
        return o

def shade_render(c, pal, outline, nolight=(), alpha=None, flat=()):
    # pal: mat -> (dark, base, light[, hi])
    im=Image.new('RGBA',(N,N),(0,0,0,0))
    m=c.m
    for (x,y),mat in m.items():
        if mat in flat or mat not in pal or len(pal[mat])==1:
            col=pal[mat][0] if isinstance(pal[mat],tuple) and len(pal[mat])==1 else pal[mat] if not isinstance(pal[mat][0],tuple) else pal[mat][1]
        else:
            d,b,l=pal[mat][:3]
            up=m.get((x,y-1))!=mat; lf=m.get((x-1,y))!=mat
            dn=m.get((x,y+1))!=mat; rt=m.get((x+1,y))!=mat
            col=b
            if mat not in nolight and (up or lf) and not (dn or rt): col=l
            elif (dn or rt) and not (up or lf): col=d
            elif dn and rt: col=d
        a=255 if not alpha or mat not in alpha else alpha[mat]
        im.putpixel((x,y),tuple(col)+(a,))
    # 바깥 외곽선
    for (x,y),mat in list(m.items()):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if 0<=q[0]<N and 0<=q[1]<N and q not in m:
                oc=outline(mat) if callable(outline) else outline
                if oc: im.putpixel(q,tuple(oc)+(255 if not alpha or mat not in alpha else min(255,alpha[mat]+40),))
    return im

def pix(im, pts):
    for (x,y),c in pts.items():
        if 0<=x<N and 0<=y<N: im.putpixel((x,y),tuple(c)+((255,) if len(c)==3 else ()))
    return im

def preview(frames, path, S=6, cols=None):
    cols=cols or len(frames)
    rows=(len(frames)+cols-1)//cols
    pv=Image.new('RGBA',(cols*N*S,rows*N*S),(48,48,56,255))
    for i,f in enumerate(frames):
        b=f.resize((N*S,N*S),Image.NEAREST); pv.paste(b,((i%cols)*N*S,(i//cols)*N*S),b)
    pv.save(path)
