# 마법 기사 공격 이펙트: 캐릭터와 떨어진 대상 칸에 그려지는 반투명한 에테르 초승달 참격 (6장, 48x48)
import math
import numpy as np
from PIL import Image
S=48
COLS=[(255,130,228),(176,128,255),(104,146,255),(96,214,255)]
def crescent(sweep, alpha, thick=1.0, sparks=(), fade=0.0):
    img=np.zeros((S,S,4),np.uint8)
    cx,cy,R=17,24,18; ox,oy,r=10,24,16
    a0=-70; a1=-70+140*sweep
    for y in range(S):
        for x in range(S):
            d1=math.hypot(x-cx,y-cy); d2=math.hypot(x-ox,y-oy)
            if d1<=R and d2>r*thick:
                ang=math.degrees(math.atan2(y-cy,x-cx))
                if not (a0<=ang<=a1): continue
                # 바깥쪽일수록 밝고, 칼끝 쪽은 옅어짐
                edge=(d1-(R-3))/3.0
                t=(ang-a0)/140.0
                c=COLS[min(3,int(t*4))]
                w=0.08+0.40*max(0,min(1,edge))
                col=tuple(int(c[i]*(1-w)+255*w) for i in range(3))
                a=alpha*(0.55+0.45*max(0,min(1,edge)))*(1-0.5*max(0,(ang-a1+25)/25) if sweep<1 else 1)
                a*=1-fade
                if a>8: img[y,x]=col+(int(a),)
    for (x,y,r) in sparks:
        for i in range(-r,r+1):
            for (px,py) in ((x+i,y),(x,y+i)):
                if 0<=px<S and 0<=py<S:
                    v=255 if i==0 else 200
                    img[py,px]=(236,232,255,int(v*(1-fade*0.6)))
    return img
frames=[crescent(0.35,190),crescent(0.75,215),crescent(1.0,225,sparks=[(35,10,2)]),
        crescent(1.0,200,1.03,sparks=[(37,8,1),(33,40,2)],fade=0.15),
        crescent(1.0,150,1.07,sparks=[(39,6,1),(35,42,1),(41,26,1)],fade=0.4),
        crescent(1.0,95,1.12,sparks=[(41,4,0),(37,44,1),(43,25,0)],fade=0.65)]
fx=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/hero_fx.png').convert('RGBA')
out=Image.new('RGBA',(288,192),(0,0,0,0)); out.paste(fx,(0,0))
for i,f in enumerate(frames): out.paste(Image.fromarray(f),(i*48,144))
out.save('/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/hero_fx.png')
c=out.crop((0,144,288,192)).resize((288*3,48*3),Image.NEAREST); bg=Image.new('RGBA',c.size,(52,50,48,255)); bg.alpha_composite(c); bg.save('fx_ether_pv.png')
