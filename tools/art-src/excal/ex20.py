from PIL import Image
S=20
C={'L':(252,246,176),'l':(244,222,110),'m':(232,186,49),'s':(196,140,40),'d':(160,90,20),
   'b':(60,120,240),'B':(120,170,250),'n':(28,40,110),'N':(56,82,176),'w':(255,255,255)}
A=19
def dt(x,y): return x+y, x-y
def build():
    px={}
    for y in range(S):
        for x in range(S):
            d,t=dt(x,y); c=None; o=d-A
            # 칼날: 대검처럼 넓게 (5줄), 끝으로 좁아짐
            if -4<=t<=16 and abs(o)<=2:
                w = 2 if t<=12 else (1 if t<=14 else 0)
                if abs(o)<=w:
                    c={-2:'L',-1:'l',0:'m',1:'s',2:'d'}[o]
                    if o==0 and -2<=t<=12: c='s'      # 가운데 홈
                    if o==1 and -2<=t<=12: c='m'
                    if t>=15: c='l'
            # 크로스가드: 날개처럼 양끝이 칼날 쪽으로 휘어 오름
            if c is None:
                ao=abs(o+0.5)
                lift = 2 if ao>=7 else (1 if ao>=5.5 else 0)
                if ao<=8 and -7+lift<=t<=-6+lift:
                    c='l' if t==-6+lift else 'm'
                    if ao>=7: c='s' if t==-7+lift else 'm'
            # 손잡이: 가드 밑 금 고리(t -8) → 가죽 감개(t -13..-9, 비스듬한 줄무늬) → 금 고리(t -14)
            if c is None and -12<=t<=-8 and -1<=o<=0:
                if t in (-8,-12): c='l' if o==-1 else 's'
                else:
                    band = ((t + o) % 3 == 0)
                    c = ('B' if band else 'N') if o==-1 else ('N' if band else 'n')
            # 손잡이 끝: 둥근 금 장식 + 파란 보석
            if c is None and -16<=t<=-13 and -2<=o<=1:
                corner = (t in (-16,-13)) and o in (-2,1)
                if not corner:
                    if t in (-15,-14) and o in (-1,0): c='b' if (t,o)!=(-14,-1) else 'B'
                    else: c='l' if o<0 or t==-13 else ('s' if t>-16 else 'd')
            if c: px[(x,y)]=c
    for (x,y) in list(px):
        d,t=dt(x,y); o=d-A
        if t in (-7,-6) and o in (-1,0): px[(x,y)]='b' if o==0 else 'B'
        if o==-2 and t in (2,8): px[(x,y)]='w'
    return px
def render(px,name):
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
    o=im.copy()
    for y in range(S):
        for x in range(S):
            if (x,y) in px: continue
            if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): o.putpixel((x,y),(0,0,0,255))
    o.save(name); print(name,o.getbbox()); return o
px=build(); ex=render(px,'exc20.png')
C.update({'g4':(210,202,174),'g3':(178,168,138),'g2':(142,130,102),'g1':(106,96,76),'g0':(72,64,52),
          'c':(136,142,156),'C':(214,220,232)})
DULL={'L':'g4','l':'g3','m':'g2','s':'g1','d':'g0','w':'g3','b':'g1','B':'g2','n':'g0','N':'g1'}
sp={k:DULL[v] for k,v in px.items()}
# 사슬 두 줄
for tc in (1,9):
    for o in range(-4,5):
        for tt in (tc,tc+1):
            d=A+o
            if (d+tt)%2==0:
                x=(d+tt)//2; y=(d-tt)//2
                if 0<=x<S and 0<=y<S: sp[(x,y)]='C' if o%2==0 else 'c'
sealed=render(sp,'exc20_sealed.png')
gs=Image.open('gs.png')
w=Image.new('RGBA',(272*3,256),(0,0,0,0))
for i,s in enumerate((ex,sealed)):
    bg=Image.new('RGBA',(S,S),(60,60,70,255)); bg.alpha_composite(s); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(gs); w.paste(bg.resize((256,256),Image.NEAREST),(544,0))
w.save('preview20.png')
