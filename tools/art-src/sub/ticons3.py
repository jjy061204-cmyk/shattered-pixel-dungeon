import sys
sys.argv=['x']
exec(open('/home/claude/work/sub/ticons.py').read().split("icons=[]")[0])
icons=[]
YEL=(255,214,96); YDK=(200,150,40); GREY=(190,195,210); GRD=(130,135,150)
RED=(240,60,80); RDK=(170,30,50)
PUR=(190,120,255); PDK=(110,60,190)
# 1 원소 숙련: 네 원소 구슬 + 가운데 별
px={}
orb(px,7.5,3,BLUE,BHI,BDK,1.6); orb(px,12,7.5,ORA,OHI,ODK,1.6); orb(px,7.5,12,(214,160,80),(255,225,150),(130,85,40),1.6); orb(px,3,7.5,GREEN,GHI,GDK,1.6)
for p in [(7,7),(8,8),(7,8),(8,7)]: px[p]=(255,255,230)
icons.append(render(px,(60,50,90)))
# 2 정령의 유대: 맞물린 금고리 두 개 + 초록 구슬
px={}; ring(px,5.5,8,3.2,YEL,0.6); ring(px,10.5,8,3.2,YDK,0.6); orb(px,8,8,GREEN,GHI,GDK,1.5)
icons.append(render(px,(50,80,60)))
# 3 쌍정령 조화: 겹친 물·불 구슬
px={}; disc(px,6,8,3.6,BLUE,BDK,BHI); disc(px,10,8,3.6,ORA,ODK,OHI)
for y in range(16):
    for x in range(16):
        if math.hypot(x-6,y-8)<=3.6 and math.hypot(x-10,y-8)<=3.6: px[(x,y)]=(240,200,255)
icons.append(render(px,(70,40,80)))
# 4 정령 전이: 대각선 검 + 초록 정령 탄 줄기
px={}
for x in range(6,13): px[(x,15-x)]=(236,240,248); px[(x,16-x)]=(150,160,180)
for (x,y) in [(3,8),(4,9),(5,10),(6,11),(7,12)]: px[(x,y)]=YEL
px[(3,13)]=(140,90,50); px[(2,14)]=YEL
for i,(x,y) in enumerate([(1,2),(2,3),(3,4),(4,5)]): px[(x,y)]=(120,230,140)
orb(px,6,6,GREEN,GHI,GDK,1.5)
icons.append(render(px,(40,70,90)))
# 5 정령 정착: 닻 + 구슬
px={}
for y in range(4,13): px[(7,y)]=GREY; px[(8,y)]=GRD
for x in range(5,11): px[(x,5)]=GREY
for x,y in [(3,10),(4,11),(5,12),(6,12),(9,12),(10,12),(11,11),(12,10),(3,9),(12,9)]: px[(x,y)]=GREY
ring(px,7.5,2.5,1.6,GREY,0.5)
orb(px,12,4,GREEN,GHI,GDK,1.6)
icons.append(render(px,(40,60,80)))
# 6 상급 정령의 활력: 하트 + 물빛 구슬
px={}
H=["..##...##..",".####.####.","###########","###########","###########",".#########.","..#######..","...#####...","....###....",".....#....."]
for y,r in enumerate(H):
    for x,ch in enumerate(r):
        if ch=='#': px[(x+2,y+3)]= RDK if (x>=6 and y>=3) else ((255,140,150) if (x,y) in [(2,1),(1,2),(2,2)] else RED)
orb(px,12,12,BLUE,BHI,BDK,2.0)
icons.append(render(px,(80,40,50)))
# 7 정령계의 문: 돌 아치 + 보랏빛 소용돌이
px={}
for y in range(4,15):
    for x in range(3,13):
        inside = (x-7.5)**2/16 + (y-7)**2/16 <= 1 or y>=7
        if 3<=x<=12 and inside: px[(x,y)]=GREY
for y in range(5,15):
    for x in range(5,11):
        if (x-7.5)**2/6.5 + (y-7.5)**2/9 <= 1 or (y>=8 and 5<=x<=10): px[(x,y)]=PUR
px[(7,8)]=(240,220,255); px[(8,9)]=(240,220,255); px[(6,10)]=PDK; px[(9,7)]=PDK
icons.append(render(px,(30,40,60)))
# 8 영혼 연결: 구슬 + 돌아오는 화살표 고리
px={}; ring(px,7.5,7.5,5.5,(160,240,210),0.55)
for p in [(13,6),(12,5),(11,6),(14,7)]: px[p]=(160,240,210)
orb(px,7.5,7.5,GREEN,GHI,GDK,2.2)
icons.append(render(px,(40,70,70)))
S=8
pv=Image.new('RGBA',(len(icons)*(16*S+6),16*S),(30,30,30,255))
for i,im in enumerate(icons): pv.paste(im.resize((16*S,16*S),Image.NEAREST),(i*(16*S+6),0))
pv.save('/home/claude/work/sub/talents3_pv.png')
for i,im in enumerate(icons): im.save('/home/claude/work/sub/t3_%d.png'%i)
