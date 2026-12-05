from PIL import Image
import math
def outline(px, bg):
    out=dict(px)
    for (x,y) in list(px):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if 0<=q[0]<16 and 0<=q[1]<16 and q not in px: out[q]=(0,0,0)
    return out
def icon(px,bg):
    im=Image.new('RGBA',(16,16),bg+(255,))
    for (x,y),c in outline(px,bg).items(): im.putpixel((x,y),c+(255,))
    return im
def disc(px,cx,cy,r,col,hi,dk):
    for y in range(16):
        for x in range(16):
            d=math.hypot(x-cx,y-cy)
            if d<=r:
                c=col
                if d>r-0.8 and (x-cx)+(y-cy)>0: c=dk
                px[(x,y)]=c
    px[(int(round(cx-r/2)),int(round(cy-r/2)))]=hi
# 정령 부여사: 대각선 검 + 물·불 정령 구슬
px={}
for x in range(6,13):
    y=15-x
    px[(x,y)]=(236,240,248); px[(x,y+1)]=(150,160,180)
px[(13,2)]=(236,240,248)
for i,(x,y) in enumerate([(3,8),(4,9),(5,10),(6,11),(7,12)]): px[(x,y)]=(255,214,96) if i!=2 else (214,150,40)
px[(4,12)]=(140,90,50); px[(3,13)]=(110,70,40); px[(2,14)]=(255,214,96)
def orb(px,cx,cy,c,h,d):
    for y in range(16):
        for x in range(16):
            dx,dy=abs(x-cx),abs(y-cy)
            if dx<=1.5 and dy<=1.5 and dx+dy<2.5:
                px[(x,y)]= d if (x-cx)+(y-cy)>=1.5 else c
    px[(int(cx-0.5),int(cy-0.5))]=h
orb(px,3.5,4.5,(80,170,255),(220,245,255),(30,90,190))
orb(px,11.5,11.5,(255,130,50),(255,240,170),(200,60,20))
a=icon(px,(22,70,78))
for p in [(8,2),(1,9),(14,7)]: a.putpixel(p,(255,250,200,255))
# 정령 계약자: 마법진 + 네 원소 구슬
px={}
for t in range(0,360,4):
    x=int(round(7.5+5.0*math.cos(math.radians(t)))); y=int(round(7.5+5.0*math.sin(math.radians(t))))
    px[(x,y)]=(196,168,255)
for (cx,cy,c,h,d) in [(7.5,2.5,(80,170,255),(220,245,255),(30,90,190)),(12.5,7.5,(255,110,50),(255,235,160),(190,50,20)),
                     (7.5,12.5,(214,160,80),(255,225,150),(130,85,40)),(2.5,7.5,(110,220,140),(220,255,225),(40,150,80))]:
    for y in range(16):
        for x in range(16):
            dx,dy=abs(x-cx),abs(y-cy)
            if dx<=1.5 and dy<=1.5 and dx+dy<2.5: px[(x,y)]= d if (x-cx)+(y-cy)>=1.5 else c
    px[(int(cx-0.5),int(cy-0.5))]=h
for p,c in [((7,7),(255,255,255)),((8,8),(255,255,255)),((7,8),(240,220,255)),((8,7),(240,220,255)),((6,7),(200,170,255)),((9,8),(200,170,255)),((7,6),(200,170,255)),((8,9),(200,170,255))]:
    px[p]=c
b=icon(px,(44,24,76))
b.save('/home/claude/work/sub/icon_contractor.png'); a.save('/home/claude/work/sub/icon_enchanter.png')
s=10; pv=Image.new('RGBA',(16*s*2+s,16*s),(30,30,30,255))
pv.paste(a.resize((160,160),Image.NEAREST),(0,0)); pv.paste(b.resize((160,160),Image.NEAREST),(170,0)); pv.save('/home/claude/work/sub/icons_pv.png')
