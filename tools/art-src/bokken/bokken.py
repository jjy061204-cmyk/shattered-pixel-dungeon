from PIL import Image
import math
C={'K':(44,26,16),'w':(252,232,186),'L':(234,200,144),'m':(208,164,104),'d':(164,114,66),
   'G':(70,44,30),'g':(116,78,48),'h':(52,38,44),'H':(176,150,120)}
px={}
def axis(t):
    x=6.2+t*7.9; y=9.6-t*8.3
    bend=math.sin(math.pi*t)*1.3
    return x - bend*0.7, y - bend*0.7
for k in range(500):
    t=k/499
    x,y=axis(t)
    w = 0.95 if t<0.88 else 0.95*(1-(t-0.88)/0.12*0.6)
    for oy in (-1,0,1):
        for ox in (-1,0,1):
            X,Y=int(math.floor(x+ox*0.5)),int(math.floor(y+oy*0.5))
            dx,dy=X+0.5-x,Y+0.5-y
            n=(dx+dy)/math.sqrt(2)
            if math.hypot(dx,dy)<=w and 0<=X<16 and 0<=Y<16:
                c='L' if n< -0.3 else ('m' if n<0.3 else 'd')
                if (X,Y) not in px or c=='L': px[(X,Y)]=c
for (x,y),c in list(px.items()):
    if c=='L' and (x-1,y) not in px and (x,y-1) not in px: px[(x,y)]='w'
# 둥근 날밑: 칼날에 수직인 납작한 원판 (어두운 나무, 밝은 테)
cx,cy=5.0,10.6
for y in range(16):
    for x in range(16):
        dx,dy=x+0.5-cx,y+0.5-cy
        a=(dx+dy)/math.sqrt(2); b=(dx-dy)/math.sqrt(2)
        if (a/2.3)**2+(b/1.05)**2<=1:
            px[(x,y)]='g' if b< -0.2 else 'G'
# 긴 손잡이: 끈을 엇갈려 감은 무늬
grip=[(4,12),(3,12),(3,13),(2,13),(2,14),(1,14)]
for i,(x,y) in enumerate(grip): px[(x,y)]='H' if i%3==0 else 'h'
im=Image.new('RGBA',(16,16),(0,0,0,0))
for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
out=im.copy()
for y in range(16):
    for x in range(16):
        if (x,y) in px: continue
        if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
            out.putpixel((x,y),C['K']+(255,))
out.save('bokken.png')
w=Image.new('RGBA',(528,256))
for i,bgc in enumerate(((60,60,70,255),(200,190,170,255))):
    bg=Image.new('RGBA',(16,16),bgc); bg.alpha_composite(out); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
w.save('preview.png'); print(out.getbbox())
