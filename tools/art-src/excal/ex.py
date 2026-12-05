from PIL import Image
import math
S=24
S2=math.sqrt(2); U=(1/S2,-1/S2); N=(1/S2,1/S2); B=(7.0,16.0)
GOLD={'L':(250,244,170),'l':(242,226,120),'m':(232,186,49),'s':(190,140,50),'d':(160,90,20),'D':(110,40,10)}
BLUE={'b':(60,110,230),'B':(150,200,255),'n':(28,40,110),'N':(54,74,160)}
C={**GOLD,**BLUE,'w':(255,255,255),'K':(0,0,0)}
def tn(x,y):
    dx,dy=x-B[0],y-B[1]; return dx*U[0]+dy*U[1], dx*N[0]+dy*N[1]
px={}
for y in range(S):
    for x in range(S):
        t,n=tn(x+.5,y+.5)
        c=None
        # 칼날 (2배 길이)
        if 1.2<=t<=20.6:
            w=1.95 if t<17.5 else 1.95*(20.6-t)/3.1
            if abs(n)<=w+0.05:
                if abs(n)<0.55 and 2.5<t<16.5: c='s'           # 홈
                elif n<-0.9: c='L' if n<-1.4 else 'l'
                elif n>0.95: c='d'
                else: c='m'
        # 크로스가드 (양끝이 칼날 쪽으로 휘어 올라간 날개 모양)
        if c is None and abs(n)<=5.6:
            lift=max(0,(abs(n)-3.0))*0.55
            if -0.9+lift<=t<=0.8+lift*1.25:
                c='m' if t>0 else 's'
                if abs(n)>5.0: c='d'
                if t>0.3+lift and abs(n)<5: c='l'
        # 손잡이 (파란 가죽 + 금 고리)
        if c is None and -6.2<=t<-0.9 and abs(n)<=1.15:
            ring = int((-t)*1.0) % 2 == 0 and (-t)%2.0<0.8
            c = 's' if ring else ('N' if n<0 else 'n')
        # 손잡이 끝 (금 + 보석)
        if c is None and math.hypot(t+7.4,n)<=1.75:
            c='m' if math.hypot(t+7.4,n)>0.9 else 'b'
        if c: px[(x,y)]=c
# 가드 가운데 보석
gx,gy=B
for (x,y) in [(int(gx),int(gy)),(int(gx)-1,int(gy)),(int(gx),int(gy)-1)]:
    if (x,y) in px: px[(x,y)]='b'
px[(int(gx)-1,int(gy)-1)]='B'
# 칼날 반짝임과 홈 속 문양
for (x,y) in [(20,3),(13,10)]:
    if (x,y) in px: px[(x,y)]='w'
def render(px,out_name):
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
    o=im.copy()
    for y in range(S):
        for x in range(S):
            if (x,y) in px: continue
            if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): o.putpixel((x,y),(0,0,0,255))
    o.save(out_name); return o
ex=render(px,'excalibur.png')
# 봉인된 엑스칼리버: 빛바랜 색 + 쇠사슬 두 줄 + 붉은 봉인 부적
sp={}
DULL={'L':'g4','l':'g3','m':'g2','s':'g1','d':'g0','D':'g0','w':'g3','b':'g1','B':'g2','n':'g0','N':'g1'}
C.update({'g4':(206,198,170),'g3':(176,166,136),'g2':(140,128,100),'g1':(104,94,74),'g0':(70,62,50),
          'c':(150,156,166),'C':(206,212,222),'r':(196,40,36),'R':(240,90,70),'y':(240,220,160)})
for k,v in px.items(): sp[k]=DULL[v]
# 사슬: 칼날을 가로지르는 두 줄 (N 방향 직선)
for t0 in (6.0,12.5):
    for i in range(-7,8):
        n=i*0.75
        x=B[0]+U[0]*t0+N[0]*n; y=B[1]+U[1]*t0+N[1]*n
        X,Y=int(x),int(y)
        if 0<=X<S and 0<=Y<S: sp[(X,Y)]='C' if i%2==0 else 'c'
# 부적 (가드 위 칼날에 붙은 붉은 종이)
for t in (2.6,3.4,4.2):
    for n in (-0.6,0.4):
        X=int(B[0]+U[0]*t+N[0]*n); Y=int(B[1]+U[1]*t+N[1]*n); sp[(X,Y)]='r'
X=int(B[0]+U[0]*3.4); Y=int(B[1]+U[1]*3.4); sp[(X,Y)]='y'
sealed=render(sp,'excalibur_sealed.png')
w=Image.new('RGBA',(24*12*2+16+16*16,24*12),(0,0,0,0))
for i,s in enumerate((ex,sealed)):
    bg=Image.new('RGBA',(S,S),(60,60,70,255)); bg.alpha_composite(s); w.paste(bg.resize((288,288),Image.NEAREST),(i*296,0))
gs=Image.open('gs.png'); bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(gs); w.paste(bg.resize((256,256),Image.NEAREST),(592,0))
w.save('preview.png')
