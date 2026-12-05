# 대 정령사의 완드: 24x24 HD, 8프레임 (꽃잎 무지갯빛이 돌며 일렁임)
from PIL import Image
import math, colorsys
S=24; F=8
OUT=(0x26,0x18,0x12)
WOOD=[(0x70,0x46,0x26),(0x96,0x64,0x34),(0xb8,0x80,0x46),(0xd8,0xa8,0x6a)]
LEAF=[(0x24,0x7c,0x3e),(0x4c,0xa8,0x3a),(0x7c,0xd0,0x58),(0xb4,0xf0,0x8a)]
GOLD=[(0xb0,0x70,0x10),(0xf0,0xb0,0x30),(0xff,0xe0,0x70),(0xff,0xfa,0xd0)]
CX,CY=15.0,8.0   # 꽃 가운데
def hsl(h,l,s=0.85):
    r,g,b=colorsys.hls_to_rgb(h%1.0,l,s); return (round(r*255),round(g*255),round(b*255))
def staff(px):
    # 굵기 2 대각선 지팡이: (2,21) → (12,11)
    for t in range(0,11):
        x,y=2+t,21-t
        px[(x,y)]=WOOD[1]; px[(x+1,y)]=WOOD[2]
        if t%3==0: px[(x+1,y)]=WOOD[3]
        if t%4==2: px[(x,y)]=WOOD[0]
    # 아래 끝 뿌리 장식
    px[(1,22)]=WOOD[0]; px[(2,22)]=WOOD[1]
    # 덩굴: 지팡이를 감아 오름
    for t,(dx,dy) in enumerate([(-1,0),(0,1),(1,1),(2,0)]*3):
        x,y=3+t,20-t
        px[(x+dx,y+dy)]=LEAF[1] if t%2 else LEAF[2]
    # 잎사귀 둘 (꽃받침)
    for (x,y),c in [((9,12),2),((8,13),1),((10,12),3),((8,12),1),((7,13),0),
                    ((13,15),2),((14,15),1),((14,14),3),((15,15),1),((13,16),0)]:
        px[(x,y)]=LEAF[c]
NP=6
def petals():
    # (층, 번호, 가운데 x, y, 반지름 방향 각, 긴 반지름, 짧은 반지름)
    out=[]
    for k in range(NP):
        a=-math.pi/2+k*2*math.pi/NP
        out.append(('o',k,CX+4.1*math.cos(a),CY+4.1*math.sin(a),a,3.1,2.15))
    for k in range(NP):
        a=-math.pi/2+math.pi/NP+k*2*math.pi/NP
        out.append(('i',k,CX+2.3*math.cos(a),CY+2.3*math.sin(a),a,1.55,1.15))
    return out
PET=petals()
def petal_of(x,y):
    px_,py_=x+0.5,y+0.5
    if math.hypot(px_-CX,py_-CY)<1.95: return ('c',0,0,0,0)
    hit=None
    for (layer,k,cx,cy,a,ra,rb) in PET:
        dx,dy=px_-cx,py_-cy
        u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a)
        e=(u/ra)**2+(v/rb)**2
        if e<=1.0: hit=(layer,k,u/ra,e,v/rb)   #나중 꽃잎이 위에 겹침
    return hit
def flower(px,f):
    ph=f/F
    ids={}
    for y in range(S):
        for x in range(S):
            p=petal_of(x,y)
            if p: ids[(x,y)]=p
    for (x,y),(layer,k,u,e,vv) in ids.items():
        if layer=='c':
            d=math.hypot(x+0.5-CX,y+0.5-CY)
            px[(x,y)]=GOLD[3] if (x+0.5<CX and y+0.5<CY and d<1.3) else GOLD[2] if d<1.3 else GOLD[1] if d<1.7 else GOLD[0]; continue
        hue=k/NP+(0.5/NP if layer=='i' else 0)+ph
        if layer=='o':
            l=0.72-0.24*max(0,u)
            if e>0.62: l-=0.10
            if -0.2<u<0.45 and vv<-0.15 and e<0.55: l+=0.14   #꽃잎 결의 빛
        else:
            l=0.84-0.10*max(0,u)
            if e>0.6: l-=0.10
        #다른 꽃잎과 맞닿은 테는 진하게
        for ox,oy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=ids.get((x+ox,y+oy))
            if q and q[0]!='c' and (q[0],q[1])!=(layer,k) and not (layer=='o' and q[0]=='i'):
                l-=0.24; break
        sat=0.95 if layer=='o' else 0.65
        px[(x,y)]=hsl(round(hue*NP*4)/(NP*4), max(0.28,min(0.9,l)), sat)
def outline(px):
    out={}
    for (x,y) in px:
        for ox,oy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+ox,y+oy)
            if q not in px and 0<=q[0]<S and 0<=q[1]<S: out[q]=OUT
    px.update(out)
frames=[]
for f in range(F):
    px={}
    staff(px); flower(px,f)
    outline(px)
    im=Image.new('RGBA',(S,S))
    for (x,y),c in px.items():
        if 0<=x<S and 0<=y<S: im.putpixel((x,y),c+(255,))
    # 반짝임: 프레임마다 다른 꽃잎 끝에 흰 빛 한 점
    a=2*math.pi*(f/F)
    sx,sy=int(CX+5.2*math.cos(a)), int(CY+5.2*math.sin(a))
    if im.getpixel((sx,sy))[3] and im.getpixel((sx,sy))[:3]!=OUT: im.putpixel((sx,sy),(255,255,255,255))
    frames.append(im)
strip=Image.new('RGBA',(S*F,S))
for i,im in enumerate(frames): strip.paste(im,(i*S,0))
strip.save('/home/claude/work/grandwand/frames.png')
pv=Image.new('RGBA',(F*(S+4),S),(60,60,70,255))
for i,im in enumerate(frames): pv.alpha_composite(im,(i*(S+4),0))
pv.resize((pv.width*6,pv.height*6),Image.NEAREST).save('/tmp/grand.png')
# 16x16 칸에 그려졌을 때 크기 비교
small=Image.new('RGBA',(80,32),(60,60,70,255))
small.alpha_composite(frames[0].resize((16,16),Image.LANCZOS),(4,8))
it=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png').convert('RGBA')
small.alpha_composite(it.crop((8*16,33*16,9*16,34*16)),(28,8))
small.alpha_composite(frames[0],(48,4))
small.resize((small.width*6,small.height*6),Image.NEAREST).save('/tmp/grand_cmp.png')
