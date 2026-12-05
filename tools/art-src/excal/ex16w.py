from PIL import Image
S=16
C={'L':(252,246,176),'l':(244,222,110),'m':(232,186,49),'s':(196,140,40),'d':(160,90,20),'D':(120,46,12),
   'b':(60,120,240),'B':(170,215,255),'n':(28,40,110),'N':(60,84,176),'w':(255,255,255)}
def dt(x,y): return x+y, x-y
def build():
    px={}
    for y in range(S):
        for x in range(S):
            d,t=dt(x,y); c=None
            # 칼날 (대검처럼 1.5배 넓게): t -2..12, 줄 d 13..17
            if -3<=t<=13 and 13<=d<=17:
                w = 2 if t<=9 else (1 if t<=11 else 0)      # 끝으로 갈수록 좁아짐
                if abs(d-15)<=w:
                    c={13:'L',14:'l',15:'m',16:'s',17:'d'}[d]
                    if d==15 and -1<=t<=9: c='s'          # 가운데 홈
                    if d==16 and -1<=t<=9: c='m'
                    if t>=12: c='l'
            # 크로스가드: t -4..-3, d 10..20, 양 끝은 칼날 쪽으로 휘어 오름
            if c is None:
                lift = 2 if d in (9,21) else (1 if d in (10,20) else 0)
                if 9<=d<=21 and -5+lift<=t<=-4+lift:
                    c='l' if t==-4+lift else 'm'
                    if d in (9,21): c='s'
            # 손잡이: t -10..-5, d 15..16 (파란 가죽 + 금 고리)
            if c is None and -10<=t<=-6 and 15<=d<=16:
                c='m' if t in (-7,-8) else ('N' if d==15 else 'n')
            # 손잡이 끝: t -13..-11
            if c is None and -13<=t<=-11 and 14<=d<=16:
                c='b' if (d==15 and t==-12) or (d==16 and t==-11) else ('l' if d==14 else 's')
            if c: px[(x,y)]=c
    # 가드 가운데 보석
    for (x,y) in list(px):
        d,t=dt(x,y)
        if t in (-5,-4) and d in (15,16): px[(x,y)]='b' if d==16 else 'B'
    # 칼끝 반짝임
    for (x,y) in list(px):
        d,t=dt(x,y)
        if d==13 and t in (2,6): px[(x,y)]='w'
    return px
def render(px,name):
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
    o=im.copy()
    for y in range(S):
        for x in range(S):
            if (x,y) in px: continue
            if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): o.putpixel((x,y),(0,0,0,255))
    o.save(name); print(name, o.getbbox()); return o
px=build(); ex=render(px,'excw.png')
C.update({'g4':(210,202,174),'g3':(178,168,138),'g2':(142,130,102),'g1':(106,96,76),'g0':(72,64,52),
          'c':(136,142,156),'C':(214,220,232),'r':(200,40,36),'y':(246,226,150)})
DULL={'L':'g4','l':'g3','m':'g2','s':'g1','d':'g0','D':'g0','w':'g3','b':'g1','B':'g2','n':'g0','N':'g1'}
sp={k:DULL[v] for k,v in px.items()}
# 사슬 두 줄: 칼날을 가로지르는 t 고정 선 (d 12..18)
for tc in (2,8):
    for d in range(11,20):
        for tt in (tc,tc+1):
            if (d+tt)%2==0:
                x=(d+tt)//2; y=(d-tt)//2
                if 0<=x<S and 0<=y<S: sp[(x,y)]='C' if (d//1)%2==0 else 'c'
# 붉은 부적 (가드 바로 위)
for (x,y) in list(sp):
    d,t=dt(x,y)
    if -2<=t<=0 and 14<=d<=16 and False: sp[(x,y)]='y' if (d==15 and t==-1) else 'r'
sealed=render(sp,'excw_sealed.png')
gs=Image.open('gs.png')
w=Image.new('RGBA',(272*3,256),(0,0,0,0))
for i,s in enumerate((ex,sealed,gs)):
    bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(s); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
w.save('previeww.png')
