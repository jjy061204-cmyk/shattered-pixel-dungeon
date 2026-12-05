import sys, math
sys.argv=['x']
exec(open('/home/claude/work/sub/ticons.py').read().split("icons=[]")[0])
from PIL import Image

PINK=(255,182,232); MAG=(214,150,236); VIO=(196,164,255); LAV=(150,120,240)
SKY=(124,170,255); TEAL=(96,190,236); WHT=(250,244,255); DKV=(62,40,118)
STEEL=(225,230,242); STD=(150,158,180); GOLD=(255,214,96); GDK2=(200,150,40)
SW=[PINK,MAG,VIO,SKY,TEAL,LAV]

def clay(px,cx,cy,r,phase=0.0):
    """여러 빛깔이 소용돌이치는 에테르 점토 덩어리"""
    for y in range(16):
        for x in range(16):
            d=math.hypot(x-cx,y-cy)
            if d<=r:
                a=math.atan2(y-cy,x-cx)
                k=int(((a/(2*math.pi))*len(SW)+d*0.9+phase))%len(SW)
                c=SW[k]
                if d<=r*0.35: c=WHT
                elif d>r-0.9 and (x-cx)+(y-cy)>0: c=LAV if c not in (LAV,) else DKV
                px[(x,y)]=c
    px[(int(round(cx-r*0.45)),int(round(cy-r*0.5)))]=WHT

def sword(px,pts,blade=STEEL,edge=STD):
    for i,(x,y) in enumerate(pts):
        px[(x,y)]=blade
def spark(px,x,y,c=WHT):
    for p in [(x,y),(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
        if 0<=p[0]<16 and 0<=p[1]<16: px[p]=c

icons=[]
# 1 마력 식사: 고기 + 점토
px={}; disc(px,6.5,7,5.2,(236,226,196),(190,176,140)); disc(px,6.5,7,3,(196,128,60),(150,90,40),(236,170,100))
clay(px,11.5,11.5,2.6)
icons.append(render(px,(70,50,96)))
# 2 무기 감식: 대각선 검 + 오른쪽 아래 돋보기
px={}
for i in range(9): px[(4+i,11-i)]=STEEL; px[(5+i,11-i)]=STD
px[(13,2)]=STEEL
for (x,y) in [(2,9),(3,10),(4,11),(5,12),(6,13)]: px[(x,y)]=GOLD
px[(3,12)]=(140,90,50); px[(2,13)]=(140,90,50); px[(1,14)]=GOLD
ring(px,10,10,2.8,VIO,0.55)
for p in [(10,10),(9,10),(10,9),(11,10),(10,11),(9,9),(11,11),(9,11),(11,9)]: px[p]=(215,235,255)
px[(9,9)]=WHT
px[(12,12)]=(150,100,60); px[(13,13)]=(150,100,60); px[(14,14)]=(110,70,40)
icons.append(render(px,(44,60,110)))
# 3 능숙한 손놀림: 점토가 검으로 빚어지는 중 (점토 -> 휘는 화살표 -> 칼날)
px={}
clay(px,4.5,11,3.0)
for y in range(2,9): px[(11,y)]=STEEL; px[(12,y)]=STD
px[(11,1)]=STEEL; rect(px,9,9,14,9,GOLD); px[(11,10)]=(140,90,50); px[(12,10)]=(140,90,50); px[(11,11)]=(140,90,50)
for (x,y) in [(3,6),(4,4),(5,3),(6,2),(7,2),(8,3)]: px[(x,y)]=(255,240,170)
px[(8,4)]=(255,240,170); px[(9,4)]=(255,240,170)
icons.append(render(px,(60,48,96)))
# 4 에테르 막: 반투명 막(겹고리) + 방패
px={}
ring(px,7.5,7.5,6.6,VIO,0.5); ring(px,7.5,7.5,5.4,(210,190,255),0.4)
for y in range(4,13):
    w = 3 if y<9 else 3-(y-8)*0.8
    for x in range(16):
        if abs(x-7.5)<=w: px[(x,y)]= STEEL if x<8 else STD
clay(px,7.5,7.2,1.6)
icons.append(render(px,(40,40,90)))
# 5 무기 흡수: 거꾸로 꽂혀 녹아드는 검 + 아래 점토
px={}
px[(7,0)]=GOLD; px[(8,0)]=GOLD
px[(7,1)]=(140,90,50); px[(8,1)]=(110,70,40)
rect(px,4,2,11,2,GOLD); px[(4,3)]=GDK2; px[(11,3)]=GDK2
for y in range(3,8): px[(7,y)]=STEEL; px[(8,y)]=STD
for (x,y,c) in [(7,8,VIO),(8,8,PINK),(6,9,SKY),(9,9,MAG)]: px[(x,y)]=c
clay(px,7.5,12,3.2)
icons.append(render(px,(80,50,90)))
# 6 주문 응집: 두루마리 + 점토
px={}; rect(px,2,4,13,12,(232,214,160)); rect(px,1,3,2,13,(196,170,110)); rect(px,13,3,14,13,(196,170,110))
for x in range(4,8): px[(x,6)]=(140,110,70); px[(x,8)]=(140,110,70); px[(x,10)]=(140,110,70)
clay(px,10.5,8,2.4)
icons.append(render(px,(100,80,60)))
# 7 형태 적응: 도끼와 검이 맞바뀌는 고리 화살표
px={}
for y in range(2,10): px[(4,y)]=STEEL; px[(5,y)]=STD
rect(px,2,10,7,10,GOLD); px[(4,11)]=(140,90,50); px[(5,11)]=(140,90,50)
for y in range(6,15): px[(11,y)]=(160,110,60)
for (x,y) in [(12,5),(13,5),(14,6),(14,7),(14,8),(13,9),(12,9),(12,6),(13,6),(13,7),(12,7),(13,8),(12,8)]: px[(x,y)]=STEEL
px[(14,9)]=STD; px[(14,5)]=STD
for (x,y) in [(6,1),(7,0),(8,0),(9,1)]: px[(x,y)]=PINK
px[(9,2)]=PINK; px[(10,1)]=PINK
for (x,y) in [(6,14),(7,15),(8,15),(9,14)]: px[(x,y)]=TEAL
px[(5,13)]=TEAL; px[(6,13)]=TEAL
icons.append(render(px,(50,70,96)))
# 8 빛나는 점토: 점토 + 빛살
px={}
for a in range(0,360,45):
    for r in (4.6,5.6,6.6):
        x=int(round(7.5+r*math.cos(math.radians(a)))); y=int(round(7.5+r*math.sin(math.radians(a))))
        px[(x,y)]=(255,240,170) if r<6 else (255,250,220)
clay(px,7.5,7.5,3.3)
icons.append(render(px,(60,50,80)))
# 9 기사의 경례: 곧게 세운 빛의 칼날 + 손잡이
px={}
for y in range(1,11):
    px[(7,y)]=(240,236,255); px[(8,y)]=(200,190,255)
px[(7,0)]=WHT
for y in range(2,10):
    px[(6,y)]=(170,150,250) if y%2 else (230,200,255)
    px[(9,y)]=(150,200,250) if y%2 else (255,190,235)
rect(px,4,11,11,11,GOLD); px[(4,12)]=GDK2; px[(11,12)]=GDK2
px[(7,12)]=(140,90,50); px[(8,12)]=(140,90,50); px[(7,13)]=(140,90,50); px[(8,13)]=(110,70,40)
clay(px,7.5,14.3,1.2)
icons.append(render(px,(70,60,40)))
# 10 에테르 단련: 위로 쌓이는 갈매기 표시 + 점토
px={}
clay(px,7.5,11.5,3.0)
for k,(yy,c) in enumerate([(6,VIO),(3,PINK),(0,WHT)]):
    for i in range(5):
        px[(7-i,yy+i//1 if False else yy+ i)]=c if i<4 else c
    for i in range(4):
        px[(3+i,yy+3-i)]=c; px[(8+i,yy+i)]=c
for k in list(px):
    if k[1]<0: del px[k]
icons.append(render(px,(44,44,90)))
# 11 가벼운 형상: 깃털 + 작은 점토
px={}
for i in range(11):
    x=3+i; y=13-i
    px[(x,y)]=(240,240,250)
    if i>1:
        for w in (1,2):
            if i+w<11: px[(x-w,y-w+1)]=(220,225,245) if w==1 else (180,190,225)
            if i>2: px[(x+w-1,y+w)]=(200,205,235)
px[(2,14)]=(150,150,170); px[(1,15)]=(150,150,170)
clay(px,11.5,11.5,2.3)
icons.append(render(px,(50,70,96)))

S=8
pv=Image.new('RGBA',(len(icons)*(16*S+6),16*S),(30,30,30,255))
for i,im in enumerate(icons): pv.paste(im.resize((16*S,16*S),Image.NEAREST),(i*(16*S+6),0))
pv.save('/home/claude/work/mk/mk_talents_pv.png')
for i,im in enumerate(icons): im.save('/home/claude/work/mk/mkt_%d.png'%i)
print(len(icons))
