from PIL import Image
PAL={
 'K':(28,24,40),          # 외곽선
 'S':(226,224,236),'s':(192,188,206),'m':(152,148,166),'d':(110,106,126),'D':(76,72,92),
 'c':(120,232,255),'C':(220,255,255),'v':(160,110,250),'V':(214,180,255),
 'g':(236,206,96),
}
class G:
    def __init__(s,w,h): s.w=w;s.h=h;s.p={}
    def put(s,x,y,c):
        x=int(round(x));y=int(round(y))
        if 0<=x<s.w and 0<=y<s.h:
            if c is None: s.p.pop((x,y),None)
            else: s.p[(x,y)]=c
    def rect(s,x0,y0,x1,y1,c):
        for y in range(int(y0),int(y1)+1):
            for x in range(int(x0),int(x1)+1): s.put(x,y,c)
    def ell(s,cx,cy,rx,ry,c):
        for y in range(int(cy-ry-1),int(cy+ry+2)):
            for x in range(int(cx-rx-1),int(cx+rx+2)):
                if ((x-cx)/max(rx,.01))**2+((y-cy)/max(ry,.01))**2<=1.0: s.put(x,y,c)
    def shade(s,top='S',lt='s',dk='d',base=('m',)):
        # 위쪽 가장자리 밝게, 아래쪽 어둡게 (base 색만)
        q=dict(s.p)
        for (x,y),c in q.items():
            if c not in base: continue
            if (x,y-1) not in q: s.p[(x,y)]=lt
            elif (x,y+1) not in q or (x+1,y) not in q: s.p[(x,y)]=dk
    def img(s,outline=True,alpha=255):
        im=Image.new('RGBA',(s.w,s.h),(0,0,0,0))
        for (x,y),c in s.p.items(): im.putpixel((x,y),PAL[c]+(alpha,))
        if outline:
            o=im.copy()
            for y in range(s.h):
                for x in range(s.w):
                    if (x,y) in s.p: continue
                    if any((x+dx,y+dy) in s.p for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
                        o.putpixel((x,y),PAL['K']+(alpha,))
            im=o
        return im
def sheet(frames,fw,fh,cols=16):
    rows=(len(frames)+cols-1)//cols
    out=Image.new('RGBA',(fw*cols,fh*rows),(0,0,0,0))
    for i,f in enumerate(frames): out.alpha_composite(f,((i%cols)*fw,(i//cols)*fh))
    return out
def crumble(im,p,seed=1):
    # 아래로 무너져 내리는 석상 (p:0~1)
    import random
    r=random.Random(seed); w,h=im.size
    out=Image.new('RGBA',(w,h),(0,0,0,0))
    for y in range(h):
        for x in range(w):
            px=im.getpixel((x,y))
            if px[3]==0: continue
            if r.random()<p*0.85: continue
            ny=min(h-1,int(y+p*p*(h-y)*0.9*r.random()+p*3))
            nx=x+int((r.random()-0.5)*p*4)
            if 0<=nx<w and out.getpixel((nx,ny))[3]==0: out.putpixel((nx,ny),px)
    return out
