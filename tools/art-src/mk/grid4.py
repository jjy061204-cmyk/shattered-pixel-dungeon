from PIL import Image
import numpy as np
im=np.array(Image.open('small.png').convert('RGBA')).astype(float)
x0,y0,x1,y1=400,430,830,930
reg=im[y0:y1,x0:x1,:3]
gx=np.abs(np.diff(reg,axis=1)).sum(-1).sum(0)
gy=np.abs(np.diff(reg,axis=0)).sum(-1).sum(1)
def fit(g,prange):
    res=[]
    for p in prange:
        for o in np.arange(0,p,0.2):
            pos=np.round(o+np.arange(0,len(g)/p)*p).astype(int)-1; pos=pos[(pos>=0)&(pos<len(g))]
            mask=np.zeros(len(g),bool); mask[pos]=True
            # 경계 근처(±1)도 경계로 봄
            m2=mask|np.roll(mask,1)
            r=g[m2].mean()/g[~m2].mean()
            res.append((r,round(p,2),round(o,2)))
    res.sort(reverse=True); return res[:5]
print(fit(gx,np.arange(6,14,0.02))); print(fit(gy,np.arange(6,14,0.02)))
