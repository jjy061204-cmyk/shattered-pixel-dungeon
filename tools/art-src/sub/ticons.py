from PIL import Image
import math
BLK=(0,0,0)
def outline(px):
    out=dict(px)
    for (x,y) in list(px):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if 0<=q[0]<16 and 0<=q[1]<16 and q not in px: out[q]=BLK
    return out
def render(px,bg,extra=None):
    im=Image.new('RGBA',(16,16),bg+(255,))
    for p,c in outline(px).items(): im.putpixel(p,c+(255,))
    for p,c in (extra or {}).items(): im.putpixel(p,c+(255,))
    return im
def disc(px,cx,cy,r,c,shade=None,hi=None):
    for y in range(16):
        for x in range(16):
            d=math.hypot(x-cx,y-cy)
            if d<=r:
                px[(x,y)]=shade if (shade and d>r-1 and (x-cx)+(y-cy)>0) else c
    if hi: px[(int(round(cx-r*0.45)),int(round(cy-r*0.45)))]=hi
def ring(px,cx,cy,r,c,w=0.6):
    for y in range(16):
        for x in range(16):
            if abs(math.hypot(x-cx,y-cy)-r)<=w: px[(x,y)]=c
def rect(px,x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): px[(x,y)]=c
def orb(px,cx,cy,col,hi,dk,r=1.6):
    disc(px,cx,cy,r,col,dk,hi)
GREEN=(70,200,110); GHI=(210,255,220); GDK=(30,120,60)
BLUE=(80,170,255); BHI=(225,245,255); BDK=(30,90,190)
ORA=(255,130,50); OHI=(255,240,170); ODK=(190,60,20)
icons=[]
# 1 정령의 식사: 접시 위 빵 + 초록 정령
px={}; disc(px,6.5,7,5.2,(236,226,196),(190,176,140)); disc(px,6.5,7,3,(196,128,60),(150,90,40),(236,170,100))
orb(px,12,12,GREEN,GHI,GDK,2.0); icons.append(render(px,(40,96,60)))
# 2 정령의 직감: 돋보기 + 정령 구슬
px={}; orb(px,6,6,GREEN,GHI,GDK,2.2); ring(px,6,6,4.2,(220,220,230),0.55)
for i in range(4): px[(9+i,9+i)]=(150,100,60); px[(10+i,9+i)]=(110,70,40)
icons.append(render(px,(44,70,110)))
# 3 촉매 감응: 퍼져 나가는 물결 + 잎사귀 정령
px={}; ring(px,7.5,7.5,6.2,(120,230,200),0.5); ring(px,7.5,7.5,3.8,(160,245,215),0.5); orb(px,7.5,7.5,GREEN,GHI,GDK,1.6)
icons.append(render(px,(30,80,80)))
# 4 정령의 보호막: 방패 + 잎
px={}
for y in range(2,15):
    w = 6 if y<9 else 6-(y-8)
    for x in range(8-w,8+w): px[(x,y)]=(200,205,220) if x<8 else (160,165,185)
orb(px,7.5,7.5,GREEN,GHI,GDK,2.0); icons.append(render(px,(50,90,60)))
# 5 정령의 잔치: 접시 + 하트
px={}; disc(px,6.5,7,5.2,(236,226,196),(190,176,140)); disc(px,6.5,7,3,(196,128,60),(150,90,40),(236,170,100))
for (x,y) in [(11,11),(12,11),(14,11),(15,11),(11,12),(12,12),(13,12),(14,12),(15,12),(12,13),(13,13),(14,13),(13,14)]:
    if x<16: px[(x-1,y)]=(240,60,80)
icons.append(render(px,(110,50,60)))
# 6 원소 감응: 둥근 물약 + 불·얼음
px={}; rect(px,6,1,9,4,(180,180,200)); disc(px,7.5,9.5,5,(200,220,235),(150,170,190))
for y in range(7,14):
    for x in range(3,13):
        if (x,y) in px and math.hypot(x-7.5,y-9.5)<=4.2: px[(x,y)]= ORA if x<8 else BLUE
px[(5,9)]=OHI; px[(10,9)]=BHI; icons.append(render(px,(80,50,90)))
# 7 정령 문자: 두루마리 + 구슬
px={}; rect(px,2,4,13,12,(232,214,160)); rect(px,1,3,2,13,(196,170,110)); rect(px,13,3,14,13,(196,170,110))
for x in range(4,8): px[(x,6)]=(140,110,70); px[(x,8)]=(140,110,70); px[(x,10)]=(140,110,70)
orb(px,10.5,8,(208,119,255),(245,225,255),(130,60,190),1.8); icons.append(render(px,(110,90,50)))
# 8 정령 공명: 가운데 큰 구슬 + 양옆 작은 구슬과 물결
px={}; orb(px,7.5,7.5,GREEN,GHI,GDK,2.6); orb(px,2.5,8,BLUE,BHI,BDK,1.4); orb(px,12.5,8,ORA,OHI,ODK,1.4)
icons.append(render(px,(40,60,90),{(5,4):(200,255,220),(10,4):(200,255,220),(5,11):(200,255,220),(10,11):(200,255,220)}))
# 9 정령 해방: 빛이 터져 나가는 구슬
px={}
for a in range(0,360,45):
    for r in (4.5,5.5,6.5):
        x=int(round(7.5+r*math.cos(math.radians(a)))); y=int(round(7.5+r*math.sin(math.radians(a))))
        px[(x,y)]=(255,240,150)
orb(px,7.5,7.5,GREEN,GHI,GDK,2.8); icons.append(render(px,(70,60,40)))
S=8
pv=Image.new('RGBA',(len(icons)*(16*S+6),16*S),(30,30,30,255))
for i,im in enumerate(icons): pv.paste(im.resize((16*S,16*S),Image.NEAREST),(i*(16*S+6),0))
pv.save('/home/claude/work/sub/talents_pv.png')
for i,im in enumerate(icons): im.save('/home/claude/work/sub/talent_%d.png'%i)
