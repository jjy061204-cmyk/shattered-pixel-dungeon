import importlib, sys, numpy as np
from PIL import Image, ImageDraw
import art3 as art2

from render import render
img = render(art2.C, art2.COL)
Image.fromarray(img).save('base64_v3.png')
ys, xs = np.where(img[..., 3] > 0); print(xs.min(), xs.max(), ys.min(), ys.max())
src=Image.open('/mnt/user-data/uploads/c9d51cf9-image.png').convert('RGBA')
a=np.array(src); yy,xx=np.where(a[...,3]>40); src=src.crop((xx.min(),yy.min(),xx.max()+1,yy.max()+1))
H=342; g=src.resize((int(src.width*H/src.height),H),Image.LANCZOS)
v=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0,0,64,64)).resize((384,384),Image.NEAREST)
t=Image.fromarray(img).resize((384,384),Image.NEAREST)
out=Image.new('RGBA',(384*3+60,404),(226,226,232,255))
out.alpha_composite(g,(20+(384-g.width)//2,42)); out.alpha_composite(v,(404,10)); out.alpha_composite(t,(808,10))
out.save('cmp_v3.png')
# 작게 (게임 크기 근처)
sm=Image.new('RGBA',(300,110),(60,56,52,255))
for i,im in enumerate([Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0,0,64,64)), Image.fromarray(img)]):
    sm.alpha_composite(im.resize((80,80),Image.LANCZOS),(20+i*100,15))
sm.resize((600,220),Image.NEAREST).save('cmp_v2_small.png')
