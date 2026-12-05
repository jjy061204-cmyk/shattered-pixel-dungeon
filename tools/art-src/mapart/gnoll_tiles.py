import sys; sys.path.insert(0,'.')
from px import *
from gnoll_arena import PAL, A
import numpy as np
PAL=dict(PAL, a='#8a4a1a', A2='#c87a30', N='#c4c4cc')
PAL['g']='#c87a30'; PAL['G']='#e8a050'
SH=Image.open(A+'tiles_gnoll_empire.png').convert('RGBA')
def t(i): return SH.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(i,im): SH.paste(im,(i%16*16,i//16*16))

def rack(base, y0, y1, alt=False):
    c=Canvas(16,16,PAL); c.a=np.array(base)
    c.rect(1,y0,14,y1,'K')
    c.hline(1,14,y0,'k')
    hx0,hx1=(3,10) if not alt else (5,12)
    for y in range(y0+1,y1):
        for x in range(hx0,hx1+1):
            edge = x in (hx0,hx1) or y in (y0+1,y1-1)
            q='h' if edge else 'i'
            if (x==hx0+1 and y>y0+1 and y<y1-1) or (y==y0+2 and hx0<x<hx1): q='I' if not edge else q
            c.px(x,y,q)
    # 가죽 모서리를 깎고 무늬 두 줄
    for (x,y) in [(hx0,y0+1),(hx1,y0+1),(hx0,y1-1),(hx1,y1-1)]: c.px(x,y,'K')
    for y in range(y0+3,y1-1,3):
        for x in range(hx0+2,hx1-1): c.px(x,y,'h')
    # 끈
    c.px(hx0-1,y0+1,'h'); c.px(hx1+1,y0+1,'h'); c.px(hx0-1,y1-1,'h'); c.px(hx1+1,y1-1,'h')
    # 뼈 (세로)
    bx=12 if not alt else 2
    c.vline(bx,y0+2,y1-2,'B'); c.vline(bx+1,y0+2,y1-2,'b')
    c.px(bx,y0+1,'H'); c.px(bx+1,y0+1,'B'); c.px(bx,y1-1,'B'); c.px(bx+1,y1-1,'b')
    c.px(bx-1 if not alt else bx+2,y0+1,'B'); c.px(bx-1 if not alt else bx+2,y1-1,'b')
    if alt:
        # 붉은 천 조각
        for y in range(y0+1,y0+6): c.px(14,y,'R'); 
    else:
        # 송곳니 목걸이
        for k,y in enumerate(range(y0+2,y1-1,2)): c.px(1,y,'B' if k%2==0 else 'b')
        c.vline(1,y0+1,y0+1,'h')
    return c.img()

for i in (92,93,94,95): put(i, rack(t(i),5,14))
for i in (108,109,110,111): put(i, rack(t(i),5,14,alt=True))
put(50, rack(t(50),1,14)); put(54, rack(t(54),1,14,alt=True))
# 선반 사이 가로대(나무) 다시 한 줄: 일어선 칸은 10행, 평면 칸은 7행 → 가죽 뒤로 보이게
def shelf_bar(i,y,x0=1,x1=14):
    im=t(i); a=np.array(im)
    for x in range(x0,x1+1):
        if tuple(a[y,x][:3]) in [(0x2a,0x18,0x0e),(0x1c,0x10,0x0a)]: a[y,x]=(0x56,0x38,0x20,255)
    put(i,Image.fromarray(a))
for i in (92,93,94,95,108,109,110,111): shelf_bar(i,10)
for i in (50,54): shelf_bar(i,7)

SCRAP1='''
................
................
................
.........kk.....
........knMk....
.......knMk.....
.......kMk......
...kkkkkMkk.....
..kaggggkMMk....
.kagGkkgakMk....
.kgGk..kgkkkkk..
.kgk....gkMnNk..
.kgk....gkMMnk..
.kagk..kgakmMk..
..kagggggakmmkk.
.kkkaaaakkkkMnMk
kmnnNkkkMnNnkMmk
kmMMnMkmMMMnnkmk
kmMmmMkkmMMMmmk.
.kmmmkMnkmmmmk..
..kkkkmMmkkkkk..
......kkkk......
'''
SCRAP2='''
................
................
................
....kkkkkkkk....
...knNNNnnMMk...
..knNkkkkkkMmk..
..knk.gGgg.kmk..
..kMk.GggG.kmk..
..kMk.gggG.kmk..
..kMkkkkkkkkmk..
..kMMnnMMMMMmk..
..kkkmMMMMmmkk..
...kkkkkkkkkk...
..kaak.kkk.kMnk.
.kagak.kgk.kMMk.
kkkkkkkkkkkkkmk.
kmnNnMkMnNnMkkkk
kmMMMMkmMMMnMkMk
.kmmmmkkmmMMkmMk
..kkkkkkkkkkkkk.
................
................
'''
def obj(g, floor):
    src=grid_img(g,PAL)
    full=Image.new('RGBA',(16,32),(0,0,0,0)); full.alpha_composite(src,(0,10))
    lo=floor.copy(); lo.alpha_composite(full.crop((0,16,16,32)))
    return lo, full.crop((0,0,16,16))
fl=t(0)
for g,(li,ui) in ((SCRAP1,(130,242)),(SCRAP2,(131,243))):
    lo,up=obj(g,fl); put(li,lo); put(ui,up)
# 평면 보기(74/75): 더미를 아래로 눌러 한 칸에
for g,i in ((SCRAP1,74),(SCRAP2,75)):
    src=grid_img(g,PAL)
    im=t(0).copy(); im.alpha_composite(src.crop((0,6,16,22)))
    put(i,im)
SH.save('/home/claude/work/mapart/tiles_gnoll_empire_new.png')
s=Image.new('RGBA',(18*12,34),(30,30,36,255))
for k,i in enumerate([92,93,108,109,50,54,74,75]): s.alpha_composite(SH.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16)),(k*18,0))
for k,(l,u) in enumerate(((130,242),(131,243))):
    s.alpha_composite(SH.crop((u%16*16,u//16*16,u%16*16+16,u//16*16+16)),(150+k*18,0))
    s.alpha_composite(SH.crop((l%16*16,l//16*16,l%16*16+16,l//16*16+16)),(150+k*18,16))
s.resize((s.width*6,s.height*6),Image.NEAREST).save('/tmp/gtnew.png')
