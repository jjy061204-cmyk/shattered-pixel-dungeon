# 놀 대족장 그림 (16x18 칸 18개): 머리는 원작 무장 브루트 머리를 바탕으로, 몸·망토·드릴 도끼는 새로 그림
from PIL import Image
import math
SP='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
W,H=24,20
OX,OY=4,2
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
OUT=hx('1c1009')

brute=Image.open(SP+'brute.png').convert('RGBA')
HEADMAP={'919191':'ecc361','6f6f6f':'c08e33','525252':'d8382a','303030':'8a1c14','4a4a4a':'8b5f1e'}
def head(frame=0):
    f=brute.crop((frame*12,16,frame*12+12,16+8)).copy(); p=f.load()
    for y in range(8):
        for x in range(12):
            c=p[x,y]
            if c[3]>0:
                k='%02x%02x%02x'%c[:3]
                if k in HEADMAP: p[x,y]=hx(HEADMAP[k])
    return f

class C:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.p=s.im.load()
    def set(s,x,y,c):
        x=int(round(x))+OX; y=int(round(y))+OY
        if 0<=x<W and 0<=y<H: s.p[x,y]=hx(c) if isinstance(c,str) else c
    def rect(s,x0,y0,x1,y1,c):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1): s.set(x,y,c)
    def ell(s,cx,cy,rx,ry,c):
        for x in range(-OX,W-OX):
            for y in range(-OY,H-OY):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: s.set(x,y,c)
    def line(s,x0,y0,x1,y1,c,th=1):
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for i in range(n):
            t=i/max(1,n-1); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
            s.set(x,y,c)
            if th>1: s.set(x+ (1 if abs(y1-y0)>=abs(x1-x0) else 0), y+(1 if abs(x1-x0)>abs(y1-y0) else 0), c)
    def paste(s,img,ox,oy):
        s.im.alpha_composite(img,(ox+OX,oy+OY)); s.p=s.im.load()
    def outline(s):
        o=Image.new('RGBA',(W,H),(0,0,0,0)); q=o.load(); p=s.p
        for x in range(W):
            for y in range(H):
                if p[x,y][3]==0:
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        xx,yy=x+dx,y+dy
                        if 0<=xx<W and 0<=yy<H and p[xx,yy][3]>0 and p[xx,yy][:3]!=OUT[:3] and p[xx,yy][:3]!=(0x15,0x15,0x15) and p[xx,yy][:3]!=(0x20,0x05,0x01):
                            q[x,y]=OUT; break
        o.alpha_composite(s.im); return o

Y,y_,o_='#ecc361','#c08e33','#8b5f1e'
G,m_,n_='#a29c90','#6e6a62','#45423d'
FUR,FURD='#be7350','#8e3419'
RED,REDD='#c0352c','#7a1c16'
STL,STM,STD='#e4e6ee','#9aa0aa','#5a606a'
WOOD='#6b4220'

def weapon(c, hx_, hy_, ang, spin=0, blade=True):
    # 손(hx,hy)에서 ang(도) 방향으로 자루, 끝에 드릴 원뿔과 도끼날
    a=math.radians(ang); dx,dy=math.cos(a),-math.sin(a)
    L=5
    # 자루 (손 뒤로 1칸, 앞으로 L칸)
    c.line(hx_-dx*1,hy_-dy*1,hx_+dx*L,hy_+dy*L,WOOD)
    px_,py_=-dy,dx
    # 드릴 이음쇠 (노란 금속 고리, 3칸 폭)
    tx,ty=hx_+dx*(L+1),hy_+dy*(L+1)
    for k in (-1,0,1): c.set(tx+px_*k,ty+py_*k,y_ if k else Y)
    # 드릴 원뿔 (4칸: 3,3,1,1 폭) 나선 무늬는 spin으로 돎
    for i in range(1,5):
        cx,cy=tx+dx*i,ty+dy*i
        w=[1,1,0,0][i-1]
        c.set(cx,cy,[STL,STM,STD][(i+spin)%3])
        if w:
            c.set(cx+px_,cy+py_,[STM,STD,STL][(i+spin)%3])
            c.set(cx-px_,cy-py_,[STD,STL,STM][(i+spin)%3])
    if blade:
        # 도끼날: 자루 위쪽 한편으로 넓게
        bx,by=hx_+dx*(L-1),hy_+dy*(L-1)
        for k in (1,2,3):
            for j in (0,1,2):
                if k==3 and j==1: continue
                c.set(bx-px_*k+dx*j,by-py_*k+dy*j,G if (k==1 or j==0) else m_)

def body(c, bob=0, legs=0, cape_wave=0, arm=None):
    oy=bob
    # 망토 (뒤)
    for yy in range(8+oy,17):
        c.rect(3,yy,5,yy,RED if yy%3 else REDD)
    c.set(3+cape_wave,16,REDD); c.set(2,15,REDD)
    # 다리
    lpos={0:((6,14),(9,14)),1:((5,14),(10,14)),2:((6,14),(9,14)),3:((7,14),(8,14))}[legs%4]
    for (lx,ly) in lpos:
        c.rect(lx,ly,lx+1,16,m_); c.set(lx,ly,G)
        c.rect(lx,17,lx+1,17,n_)
    # 몸통: DM 가슴판
    c.rect(5,8+oy,11,13,y_)
    c.rect(6,9+oy,10,11,Y)
    c.set(8,10+oy,o_)                 # 가운데 리벳
    c.hline=None
    c.rect(5,12,11,12,m_)             # 배 띠
    c.rect(5,13,11,13,'#4a2c15')      # 허리띠
    c.set(8,13,'#f0d070')             # 버클
    # 어깨 장갑
    c.ell(5,8.5+oy,1.6,1.3,Y); c.ell(11.5,8.5+oy,1.7,1.3,Y)
    c.set(5,9+oy,o_); c.set(12,9+oy,o_)

def frame(kind, i=0):
    c=C()
    hframe=0; hdy=0; hdx=2
    bob=0; legs=0; cape=0
    handx,handy,ang,spin,blade=15,11,90,0,True
    if kind=='idle':
        hdy = i; bob=0
    elif kind=='run':
        legs=i; bob=0; hdy=(1 if i in (1,3) else 0); cape=(i%2)
        handx,handy,ang=15,11+hdy,85
    elif kind=='attack':
        if i==0: handx,handy,ang=12,7,125     # 치켜듦
        if i==1: handx,handy,ang=14,9,15      # 앞으로 휘두름
        if i==2: handx,handy,ang=14,11,-35    # 내려침
    elif kind=='throw':
        if i==0: handx,handy,ang=11,6,100
        if i==1: handx,handy,ang=13,9,20
    elif kind=='rev':
        handx,handy,ang,spin=14,10,0,i
    elif kind=='roar':
        hdy=-1 if i==1 else 0; hdx=1
        handx,handy,ang=15,9,95
    head_img=head(hframe)
    body(c,bob,legs,cape)
    c.paste(head_img,hdx,hdy)
    # 앞팔과 무기 (머리 위에 그려 잘 보이게)
    if kind!='die':
        c.line(12,9+bob,handx,handy,FUR); c.set(handx,handy,FURD)
        if not (kind=='throw' and i==1):
            weapon(c,handx,handy,ang,spin,blade)
        if kind=='throw' and i==0:
            # 손에 든 투창 (머리 위로)
            c.line(6,2,16,-1,WOOD); c.set(17,-2,STL); c.set(16,-2,STM); c.set(17,-1,STM)
    if kind=='roar':
        c.set(13,5,'#1c1009'); c.set(12,6,'#d84a3a')   # 벌린 입
    return c.outline()

def die(i):
    c=C()
    if i==0:
        # 무릎 꿇음
        f=frame('idle',0)
        g=Image.new('RGBA',(W,H),(0,0,0,0)); g.alpha_composite(f.crop((0,0,W,15)),(0,3)); return g
    if i==1:
        f=frame('idle',0).rotate(-35,resample=Image.NEAREST,center=(8,16))
        return f
    f=frame('idle',0).rotate(-90,resample=Image.NEAREST,center=(8,12))
    g=Image.new('RGBA',(W,H),(0,0,0,0)); g.alpha_composite(f,(0,3)); return g

frames=[frame('idle',0),frame('idle',1),
        frame('attack',0),frame('attack',1),frame('attack',2),
        frame('throw',0),frame('throw',1),
        frame('run',0),frame('run',1),frame('run',2),frame('run',3),
        frame('rev',0),frame('rev',1),
        frame('roar',0),frame('roar',1),
        die(0),die(1),die(2)]
sheet=Image.new('RGBA',(W*len(frames),H),(0,0,0,0))
for k,f in enumerate(frames): sheet.paste(f,(k*W,0))
sheet.save(SP+'gnoll_warlord.png')
S=5
prev=Image.new('RGBA',(9*W*S+20,2*H*S+20),(58,46,38,255))
S=5
for k,f in enumerate(frames):
    prev.alpha_composite(f.resize((W*S,H*S),Image.NEAREST),(10+(k%9)*W*S,10+(k//9)*H*S))
prev.save('/home/claude/work/ge/prev_warlord.png'); print('ok',sheet.size)
