from PIL import Image
S=24
C={'L':(252,246,176),'l':(242,226,120),'m':(232,186,49),'s':(196,146,52),'d':(170,100,22),'D':(120,46,12),
   'b':(60,110,230),'B':(160,210,255),'n':(28,40,110),'N':(58,80,170),'w':(255,255,255)}
D0=23; T0=-9
def dt(x,y): return (x+y)-D0, (x-y)-T0
px={}
for y in range(S):
    for x in range(S):
        d,t=dt(x,y)
        c=None
        # 칼날: t 3..30, 폭 d -2..1 (끝 3칸은 좁아짐)
        if 3<=t<=27:
            lo,hi=-2,1
            if t>=25: lo,hi=-1,0
            if t==27: lo,hi=-1,-1
            if lo<=d<=hi:
                c={-2:'L',-1:'l',0:'s' if 5<=t<=22 else 'm',1:'d'}[d]
                if t>=25 and d==-1: c='L'
        # 크로스가드: t 1..2 두 줄, d -7..6, 양끝은 칼날 쪽으로 휘어 오름
        if c is None:
            ad=abs(d+0.5)
            lift=0 if ad<4.5 else (1 if ad<6 else 2)
            if 1+lift<=t<=2+lift and ad<=7:
                c='l' if t==2+lift else 'm'
                if ad>=6: c='s' if t==1+lift else 'm'
        # 손잡이: t -9..0, d -1..0, 금 고리 3개
        if c is None and -7<=t<=0 and -1<=d<=0:
            if t in (-1,-4,-7) : c='m' if d==-1 else 's'
            else: c='N' if d==-1 else 'n'
        # 손잡이 끝: t -12..-10, 금 테 + 파란 보석
        if c is None and -11<=t<=-8 and -2<=d<=1:
            if (t in (-11,-8)) and d in (-2,1): pass
            else:
                c='b' if (-10<=t<=-9 and -1<=d<=0) else ('l' if d<0 else 's')
        if c: px[(x,y)]=c
# 가드 가운데 파란 보석 (칼날 아래)
for (x,y) in px:
    pass
gem=[(x,y) for (x,y) in px if dt(x,y)[1] in (1,2) and dt(x,y)[0] in (-1,0)]
for p in gem: px[p]='b'
if gem: px[min(gem)]='B'
# 칼날 반짝임
for (x,y),c in list(px.items()):
    d,t=dt(x,y)
    if d==-2 and t in (11,19): px[(x,y)]='w'
def render(px,name):
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    for (x,y),c in px.items():
        if 0<=x<S and 0<=y<S: im.putpixel((x,y),C[c]+(255,))
    o=im.copy()
    for y in range(S):
        for x in range(S):
            if (x,y) in px: continue
            if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): o.putpixel((x,y),(0,0,0,255))
    o.save(name); return o
ex=render(px,'excalibur.png')
# 봉인
C.update({'g4':(206,198,170),'g3':(176,166,136),'g2':(140,128,100),'g1':(104,94,74),'g0':(70,62,50),
          'c':(140,146,158),'C':(214,220,230),'r':(196,40,36),'R':(240,96,74),'y':(244,224,150)})
DULL={'L':'g4','l':'g3','m':'g2','s':'g1','d':'g0','D':'g0','w':'g3','b':'g1','B':'g2','n':'g0','N':'g1'}
sp={k:DULL[v] for k,v in px.items()}
# 사슬 두 줄 (칼날을 가로지름: t 고정, d 변화)
for tc in (9,18):
    for d in range(-5,5):
        for (x,y) in [((tc+T0+d+D0)//2, (d+D0-(tc+T0))//2)]:
            if ((tc+T0)+(d+D0))%2==0 and 0<=x<S and 0<=y<S:
                sp[(x,y)]='C' if d%2==0 else 'c'
        # 짝이 안 맞는 칸은 옆 t 로 채움
        for tt in (tc+1,):
            if ((tt+T0)+(d+D0))%2==0:
                x=((tt+T0)+(d+D0))//2; y=((d+D0)-(tt+T0))//2
                if 0<=x<S and 0<=y<S: sp[(x,y)]='C' if d%2==0 else 'c'
# 붉은 봉인 부적 (가드 바로 위)
for (x,y) in list(sp):
    d,t=dt(x,y)
    if 4<=t<=7 and -2<=d<=1: sp[(x,y)]='r' if not (t==5 and d in (-1,0)) else 'y'
sealed=render(sp,'excalibur_sealed.png')
w=Image.new('RGBA',(296*2+272,288),(0,0,0,0))
for i,s in enumerate((ex,sealed)):
    bg=Image.new('RGBA',(S,S),(60,60,70,255)); bg.alpha_composite(s); w.paste(bg.resize((288,288),Image.NEAREST),(i*296,0))
gs=Image.open('gs.png'); bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(gs); w.paste(bg.resize((256,256),Image.NEAREST),(592,0))
w.save('preview.png')
