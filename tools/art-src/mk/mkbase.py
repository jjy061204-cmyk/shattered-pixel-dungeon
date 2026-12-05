import numpy as np
from PIL import Image
from scipy import ndimage as ndi
a=np.load('nat2.npy').astype(int)
rgb=a[...,:3]; al=a[...,3]
bg=al<128
# 흰 배경과 이어진 아주 밝은 회색 칸 제거
for it in range(2):
    near=ndi.binary_dilation(bg)&~bg
    light=(rgb.min(-1)>215)&((rgb.max(-1)-rgb.min(-1))<35)
    bg|=near&light
out=np.zeros((a.shape[0],a.shape[1],4),np.uint8); out[...,:3]=rgb; out[...,3]=np.where(bg,0,255)
ys,xs=np.where(~bg); print('size',xs.max()-xs.min()+1, ys.max()-ys.min()+1)
fig=out[ys.min():ys.max()+1, xs.min():xs.max()+1]
F=np.zeros((64,64,4),np.uint8); h,w=fig.shape[:2]
ox=(64-w)//2; oy=63-h
F[oy:oy+h,ox:ox+w]=fig
Image.fromarray(F).save('base64.png')
b=Image.fromarray(F).resize((512,512),Image.NEAREST); bgc=Image.new('RGBA',b.size,(61,59,72,255)); bgc.alpha_composite(b)
s=Image.open('small.png').convert('RGBA').crop((400,430,830,930)).resize((440,512))
o=Image.new('RGBA',(bgc.width+s.width+10,512),(255,255,255,255)); o.alpha_composite(s,(0,0)); o.paste(bgc,(s.width+10,0)); o.save('cmp_base.png')
print('offset',ox,oy)
