import numpy as np
from PIL import Image
F=64
REF=np.array(Image.open('/home/claude/work/mk/base64.png').convert('RGBA'))
A0=REF[...,3]>0
YY,XX=np.mgrid[0:F,0:F]
SWIRL=A0&(((XX>=46)&(YY>=26)&(YY<=36))|((XX>=42)&(YY>=37)&(YY<=56)))
SPARKL=A0&(XX<=15)&(YY>=36)&(YY<=48)
rest=A0&~SWIRL&~SPARKL
HAIRL=rest&(XX<=19)&(YY>=20)&(YY<=36)
HAIRR=rest&(XX>=41)&(YY>=18)&(YY<=36)
HEAD=rest&(YY<=36)&~HAIRL&~HAIRR
TORSO=rest&(YY>=37)&(YY<=45)&(XX>=22)
CAPE=rest&(YY>=37)&(YY<=57)&(XX<=21)
SKIRT=rest&(YY>=46)&(YY<=51)&~CAPE
HEM=rest&(YY>=52)&(YY<=57)&~CAPE
LEGSL=rest&(YY>=58)&(XX<=31)
LEGSR=rest&(YY>=58)&(XX>=32)
LAYERS={'cape':CAPE,'skirt':SKIRT,'hem':HEM,'legsL':LEGSL,'legsR':LEGSR,'torso':TORSO,
        'hairL':HAIRL,'hairR':HAIRR,'head':HEAD,'sparkL':SPARKL,'swirl':SWIRL}
tot=sum(m.sum() for m in LAYERS.values())
print('assigned',tot,'of',A0.sum())
over=sum(m.astype(int) for m in LAYERS.values()); print('overlap',(over>1).sum(),'missing',((over==0)&A0).sum())
if __name__=='__main__':
    cols={'cape':(255,120,120),'skirt':(255,200,80),'hem':(200,255,80),'legsL':(80,255,120),'legsR':(80,255,255),
          'torso':(80,140,255),'hairL':(200,80,255),'hairR':(255,80,200),'head':(240,240,240),'sparkL':(255,255,0),'swirl':(0,255,200)}
    out=np.zeros((F,F,4),np.uint8)
    for k,m in LAYERS.items(): out[m]=cols[k]+(255,)
    miss=(over==0)&A0; out[miss]=(255,0,0,255)
    im=Image.fromarray(out).resize((512,512),Image.NEAREST); b=Image.open('/home/claude/work/mk/base64.png').resize((512,512),Image.NEAREST)
    o=Image.new('RGBA',(1034,512),(40,40,50,255)); o.alpha_composite(b,(0,0)); o.alpha_composite(im,(522,0)); o.save('/home/claude/work/mk/parts.png')
