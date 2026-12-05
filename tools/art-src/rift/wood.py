from PIL import Image
import math
C = {'K':(46,26,14),'L':(236,198,132),'l':(206,160,98),'m':(170,120,68),'d':(124,82,44),
     'g':(98,62,32),'G':(150,104,58),'t':(214,196,150),'T':(160,140,100),'w':(250,232,190)}
S2=math.sqrt(2); U=(1/S2,-1/S2); N=(1/S2,1/S2); B=(6.0,10.0)
def P(t,n): return (B[0]+U[0]*t+N[0]*n, B[1]+U[1]*t+N[1]*n)
def tn(x,y):
    dx,dy=x-B[0],y-B[1]; return dx*U[0]+dy*U[1], dx*N[0]+dy*N[1]
def inside(poly,x,y):
    c=False
    for i in range(len(poly)):
        (x1,y1),(x2,y2)=poly[i],poly[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
px={}
# 칼날: 폭 일정한 나무 판, 끝은 둥글게 깎음
blade=[P(0.6,-1.15),P(10.4,-1.15),P(11.5,-0.6),P(11.9,0),P(11.5,0.6),P(10.4,1.15),P(0.6,1.15)]
for y in range(16):
    for x in range(16):
        if inside(blade,x+.5,y+.5):
            t,n=tn(x+.5,y+.5)
            c='L' if n<-0.3 else 'm'
            px[(x,y)]=c
# 나뭇결: 날 가운데 결 선 몇 개
for (x,y) in ((8,7),(11,4)):
    if (x,y) in px: px[(x,y)]='d'
for (x,y) in ((13,1),):
    if (x,y) in px: px[(x,y)]='w'
# 칼끝 하이라이트
# 가드: 짙은 나무 가로대 + 나무못
for k,(x,y) in enumerate([(3,8),(4,9),(5,10),(6,11),(7,12)]):
    px[(x,y)]='G' if k<2 else 'g'
px[(5,10)]='T'
# 손잡이: 끈 감은 무늬 (밝은 끈/어두운 끈 번갈아)
for k,(x,y) in enumerate([(4,11),(3,12),(2,13)]): px[(x,y)]='t' if k%2==0 else 'T'
px[(3,11)]='T'; px[(4,12)]='g' if False else px.get((4,12),'T')
# 손잡이 끝 둥근 마개
px[(1,14)]='G'
im=Image.new('RGBA',(16,16),(0,0,0,0))
for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
out=im.copy()
for y in range(16):
    for x in range(16):
        if (x,y) in px: continue
        if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
            out.putpixel((x,y),C['K']+(255,))
out.save('wooden_sword.png'); print(out.getbbox())
w=Image.new('RGBA',(528+272,256))
for i,bgc in enumerate(((60,60,70,255),(200,190,170,255))):
    bg=Image.new('RGBA',(16,16),bgc); bg.alpha_composite(out); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
items=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png').convert('RGBA')
ref=items.crop((0,96,16,112)); bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(ref); w.paste(bg.resize((256,256),Image.NEAREST),(544,0))
w.save('wood_preview.png')
