import sys, random; sys.path.insert(0,'/home/claude/work/gs')
from kit import *
from undine import undine
from salamander import salamander
from gnome import gnome
from sylph import sylph

def dissolve(im, keep, seed, dy=0, tint=None, fade=1.0):
    r=random.Random(seed); out=Image.new('RGBA',(N,N),(0,0,0,0))
    for y in range(N):
        for x in range(N):
            p=im.getpixel((x,y))
            if p[3]==0 or r.random()>keep: continue
            c=p[:3]
            if tint: c=tuple(int(c[i]*(1-tint[3])+tint[i]*tint[3]) for i in range(3))
            ny=y+(r.randint(min(0,dy),max(0,dy)) if dy else 0)
            if 0<=ny<N: out.putpixel((x,ny),c+(int(p[3]*fade),))
    return out

def overlay(im, pts):
    im=im.copy(); return pix(im,pts)

def U():
    f=[undine(0,0,0),undine(0,1,1),undine(-1,1,0),undine(-1,0,-1)]
    f+=[undine(0,1,1,0,0),undine(-1,-1,-1,0,1),undine(0,1,1,0,0),undine(-1,-1,-1,0,1)]
    W=(235,250,255); L=(150,210,255)
    f+=[undine(0,0,0,-1,0), overlay(undine(0,0,0,-2,2),{(26,15):W,(27,14):L,(28,15):W,(27,16):L,(29,13):L,(30,15):W}), undine(0,0,0,0,1)]
    b=undine()
    f+=[dissolve(b,0.8,1,-1,(150,210,255,0.3)),dissolve(b,0.5,2,-3,(210,240,255,0.5),0.8),dissolve(b,0.2,3,-5,(240,250,255,0.7),0.6)]
    return f
def S():
    f=[salamander(0,0,0),salamander(0,0,1),salamander(0,0,0),salamander(0,0,1)]
    f+=[salamander(0,1,1),salamander(-1,0,0),salamander(0,2,1),salamander(-1,0,0)]
    F=(255,246,176); Y=(255,194,56); O=(255,110,24)
    breath={(31,17):F,(31,18):Y,(30,19):O,(31,16):Y}
    f+=[salamander(0,0,0,1,1), overlay(salamander(0,0,1,2,1),{(31,18):F,(31,17):Y,(31,19):O,(30,20):Y}), salamander(0,0,0,1,0)]
    b=salamander()
    f+=[dissolve(b,0.75,4,1,(90,20,8,0.4)),dissolve(b,0.45,5,2,(60,18,8,0.6),0.8),dissolve(b,0.15,6,-3,(255,160,60,0.5),0.7)]
    return f
def G():
    f=[gnome(0,0,0),gnome(0,0,0),gnome(0,0,0,0,1),gnome(0,0,0,0,1)]
    f+=[gnome(0,1,0),gnome(-1,0,0),gnome(0,2,0),gnome(-1,0,0)]
    f+=[gnome(0,0,1,0),gnome(0,0,2,2,1),gnome(0,0,0,1)]
    b=gnome()
    f+=[dissolve(b,0.8,7,2,(120,100,80,0.2)),dissolve(b,0.5,8,4,(110,90,70,0.4),0.9),dissolve(b,0.2,9,6,(100,80,60,0.5),0.7)]
    return f
def Y():
    f=[sylph(0,0,0),sylph(-1,1,1),sylph(-1,2,0),sylph(0,1,-1)]
    f+=[sylph(-1,2,1,1),sylph(0,0,-1,1),sylph(-1,2,1,1),sylph(0,0,-1,1)]
    L=(214,255,236)
    f+=[sylph(0,1,0,1,1),overlay(sylph(0,2,0,2,2),{(28,12):L,(29,11):L,(30,12):L,(29,14):L,(31,13):L}),sylph(0,0,0,1,0)]
    b=sylph()
    f+=[dissolve(b,0.75,10,-2,(230,255,245,0.3)),dissolve(b,0.45,11,-4,(240,255,250,0.5),0.8),dissolve(b,0.15,12,-6,(250,255,252,0.7),0.6)]
    return f
rows=[U(),S(),G(),Y()]
sheet=Image.new('RGBA',(14*N,4*N),(0,0,0,0))
for r,fr in enumerate(rows):
    assert len(fr)==14
    for i,im in enumerate(fr): sheet.paste(im,(i*N,r*N))
sheet.save('/home/claude/work/gs/greater_spirits.png')
preview([im for fr in rows for im in fr],'/home/claude/work/gs/sheet_pv.png',4,14)
