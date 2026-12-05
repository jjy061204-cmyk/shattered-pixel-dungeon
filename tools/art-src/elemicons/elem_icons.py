import sys, math
sys.path.insert(0, '/home/claude/work/mkicons')
import numpy as np
from PIL import Image
from draw_icons import Icon

K=(14,18,24); W=(255,255,255)
b=(60,140,240); B=(170,225,255)
g=(60,190,90); G=(190,255,180)
r=(240,90,40); R=(255,220,120)
n=(170,115,60); N=(235,200,140)
Y=(255,214,96); y=(196,140,40); o=(140,90,30)
w=(150,100,55); d=(96,62,34)
p=(200,120,255)
SP=[(b,B),(g,G),(r,R),(n,N)]
BG_AB=(22,66,70)
BG1=(28,56,84); BG2=(34,74,48); BG3=(84,58,30)

def orb(ic, x, yq, c, big=True):
    y=yq
    dk, lt = c
    pts=[(x,y),(x+1,y),(x,y+1),(x+1,y+1)] if big else [(x,y)]
    for q in pts: ic.p(*q, dk)
    ic.p(x, y, lt)
    if big:
        for (qx,qy) in [(x-1,y),(x-1,y+1),(x+2,y),(x+2,y+1),(x,y-1),(x+1,y-1),(x,y+2),(x+1,y+2)]:
            if ic.isbg(qx,qy): ic.p(qx,qy,K)
    else:
        for (qx,qy) in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if ic.isbg(qx,qy): ic.p(qx,qy,K)

def line(ic, x0,y0,x1,y1,col,every=1):
    N_=max(abs(x1-x0),abs(y1-y0))
    for i in range(N_+1):
        if i%every: continue
        x=round(x0+(x1-x0)*i/N_); y=round(y0+(y1-y0)*i/N_)
        if ic.isbg(x,y): ic.p(x,y,col)

def ring(ic, cx, cy, rad, col):
    for a in range(0,360,8):
        x=round(cx+math.cos(math.radians(a))*rad); y=round(cy+math.sin(math.radians(a))*rad)
        ic.p(x,y,col)

def crown(ic, X0, Y0, gems=True):
    rows=[
    "K.K..K..K.K",
    "KYK.KYK.KYK",
    "KYYKYYYKYYK",
    "KYYYYYYYYYK",
    "KYrYbYgYnYK",
    "KyyyyyyyyyK",
    "KKKKKKKKKKK"]
    pal={"K":K,"Y":Y,"y":y,"r":r,"b":b,"g":g,"n":n}
    if not gems: pal.update({'r':Y,'b':Y,'g':Y,'n':Y})
    ic.grid(rows,pal,X0,Y0)

def hourglass(ic, X0, Y0, sand=g):
    rows=[
    "KKKKKKK",
    "KwwwwwK",
    ".KSSSK.",
    ".KsSsK.",
    "..KsK..",
    "..KsK..",
    ".K.s.K.",
    ".KsssK.",
    "KwwwwwK",
    "KKKKKKK"]
    ic.grid(rows,{'K':K,'w':w,'S':W,'s':sand},X0,Y0)

icons={}; tal={}

# 148 spirit volley: four element orbs fanning in from the left, trails converging on a target
ic=Icon(BG_AB)
tx,ty=12,8
ring(ic,tx,ty,2.6,(255,90,90)); ic.p(tx,ty,(255,200,200))
for (sx,sy),c in zip([(2,2),(1,6),(1,10),(3,13)],SP):
    line(ic,sx+1,sy,tx-2,ty,c[1],every=2)
for (sx,sy),c in zip([(2,2),(1,6),(1,10),(3,13)],SP):
    orb(ic,sx,sy,c)
# small sparks near the target
for (x,yy) in [(9,5),(9,11),(14,4)]: ic.p(x,yy,W)
icons[148]=ic

# 149 spirit surge: wand with an overflowing burst at its tip, energy rising
ic=Icon(BG_AB)
for i in range(9):
    x=2+i; yy=14-i
    ic.p(x,yy,w); ic.p(x+1,yy,d)
ic.p(1,15,d)
# burst at tip
cx,cy=11,4
for a in range(0,360,45):
    L=3 if a%90==0 else 2
    for k in range(1,L+1):
        ic.p(round(cx+math.cos(math.radians(a))*k), round(cy+math.sin(math.radians(a))*k), G if k<L else g)
ic.p(cx,cy,W)
for (x,yy),c in zip([(14,1),(7,2),(14,8),(5,6)],SP): ic.p(x,yy,c[1])
# rising chevrons
for (x,yy) in [(3,8),(12,11)]:
    ic.p(x,yy,G); ic.p(x-1,yy+1,g); ic.p(x+1,yy+1,g)
icons[149]=ic

# 150 spirit king: jewelled crown above four elemental lights
ic=Icon(BG_AB)
crown(ic,2,3)
for (x,c) in zip([3,6,9,12],SP):
    ic.p(x,12,c[1]); ic.p(x,13,c[0])
for x in range(2,14): 
    if ic.isbg(x,11): ic.p(x,11,(40,100,100))
ic.p(7,1,W); ic.p(7,0,Y)
icons[150]=ic

def T(bg): return Icon(bg)

# 325 spirit legion: a host of orbs
ic=T(BG1)
pos=[(2,2),(7,1),(12,3),(1,7),(6,6),(11,8),(3,12),(8,11),(13,13)]
for i,(x,yy) in enumerate(pos): orb(ic,x,yy,SP[i%4])
tal[325]=ic
# 326 spirit chain: orb strikes one target then leaps to the next
ic=T(BG1)
ring(ic,5,10,2.2,(255,90,90)); ic.p(5,10,(255,200,200))
ring(ic,12,4,2.2,(255,90,90)); ic.p(12,4,(255,200,200))
line(ic,1,14,4,11,B); 
for (x,yy) in [(7,8),(8,7),(9,7),(10,6)]: ic.p(x,yy,B)
orb(ic,1,13,SP[0],big=False)
ic.p(10,5,W)
tal[326]=ic
# 327 spirit bind: target wrapped by roots, slowed
ic=T(BG1)
ring(ic,8,7,4,(255,90,90)); ic.p(8,7,(255,200,200))
for (x,yy) in [(3,13),(4,12),(5,11),(6,10),(7,9),(12,13),(11,12),(10,11),(9,10),(8,13),(8,12),(8,11),(8,10)]:
    ic.p(x,yy,g)
for (x,yy) in [(2,13),(13,13),(7,14),(9,14)]: ic.p(x,yy,(30,110,50))
for (x,yy) in [(4,10),(12,10)]: ic.p(x,yy,G)
tal[327]=ic
# 328 overflowing energy: hourglass full of spirit light
ic=T(BG2)
hourglass(ic,4,3)
for (x,yy) in [(2,2),(13,4),(12,12),(2,11)]: ic.p(x,yy,G)
tal[328]=ic
# 329 full resonance: centre orb with both side orbs linked by waves
ic=T(BG2)
orb(ic,7,7,SP[1]); orb(ic,2,7,SP[0]); orb(ic,12,7,SP[2])
for x in (5,6,10,11):
    ic.p(x,5,G); ic.p(x,10,G)
ring(ic,7.5,7.5,6.5,(60,150,80))
tal[329]=ic
# 330 spirit frenzy: a struck foe (red x) feeding energy upward
ic=T(BG2)
for i in range(5):
    ic.p(2+i,9+i,(230,60,60)); ic.p(6-i,9+i,(230,60,60))
# up arrow
for yy in range(3,12): ic.p(11,yy,G)
for k in range(1,4): ic.p(11-k,3+k,G); ic.p(11+k,3+k,G)
ic.p(11,2,W)
orb(ic,3,2,SP[1],big=False)
tal[330]=ic
# 331 royal majesty: crown radiating light
ic=T(BG3)
crown(ic,2,6,gems=True)
for (x,yy) in [(7,1),(7,2),(3,2),(4,3),(11,2),(10,3),(1,5),(14,5)]: ic.p(x,yy,Y)
ic.p(7,0,W)
tal[331]=ic
# 332 long reign: crown upon an hourglass
ic=T(BG3)
hourglass(ic,4,6,sand=Y)
ic.grid(["K.K.K","KYKYK","KYYYK","KKKKK"],{'K':K,'Y':Y},5,1)
tal[332]=ic
# 333 royal aegis: shield bearing a crown
ic=T(BG3)
sh=[
"..KKKKKKKKKK..",
".KBBBBBBBBBbK.",
".KBWBBBBBBBbK.",
".KBBBBBBBBBbK.",
".KBBBBBBBBBbK.",
".KBBBBBBBBBbK.",
"..KBBBBBBBbK..",
"..KBBBBBBBbK..",
"...KBBBBBbK...",
"....KBBBbK....",
".....KBbK.....",
"......KK......"]
ic.grid(sh,{'K':K,'B':(120,200,210),'b':(60,130,150),'W':W},1,2)
ic.grid(["K.K.K","KYKYK","KYYYK","KyyyK","KKKKK"],{'K':K,'Y':Y,'y':y},5,5)
tal[333]=ic

if __name__=='__main__':
    root=sys.argv[1]
    hi=Image.open(root+'/interfaces/hero_icons.png').convert('RGBA'); hw=hi.width//16
    for idx,ic in icons.items():
        hi.paste(Image.fromarray(ic.a,'RGBA'),((idx%hw)*16,(idx//hw)*16))
    hi.save(root+'/interfaces/hero_icons.png')
    ti=Image.open(root+'/interfaces/talent_icons.png').convert('RGBA')
    for idx,ic in tal.items():
        ti.paste(Image.fromarray(ic.a,'RGBA'),((idx%32)*16,(idx//32)*16))
    ti.save(root+'/interfaces/talent_icons.png')
    allic=[icons[k] for k in sorted(icons)]+[tal[k] for k in sorted(tal)]
    pv=Image.new('RGBA',(len(allic)*17*6,16*6),(60,60,70,255))
    for i,ic in enumerate(allic):
        pv.alpha_composite(Image.fromarray(ic.a,'RGBA').resize((96,96),Image.NEAREST),(i*17*6,0))
    pv.save('/home/claude/work/elemicons/preview.png'); print('ok')
