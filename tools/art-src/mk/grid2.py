from PIL import Image
import numpy as np
im=np.array(Image.open('small.png').convert('RGBA')).astype(float)
x0,y0,x1,y1=400,430,830,930
reg=im[y0:y1,x0:x1]
gx=np.abs(np.diff(reg[...,:3],axis=1)).sum(-1).sum(0)   # 경계 i ~ 열 i와 i+1 사이
gy=np.abs(np.diff(reg[...,:3],axis=0)).sum(-1).sum(1)
def fit(g,prange):
    best=None
    for p in prange:
        for o in np.arange(0,p,0.25):
            pos=np.round(o+np.arange(0,len(g)/p)*p-1).astype(int); pos=pos[(pos>=0)&(pos<len(g))]
            s=g[pos].mean()
            if best is None or s>best[0]: best=(s,p,o)
    return best
bx=fit(gx,np.arange(8.5,10.8,0.01)); by=fit(gy,np.arange(8.5,11.0,0.01))
print(bx,by)
_,px,ox=bx; _,py,oy=by
H,W=reg.shape[:2]; nx=int((W-ox)/px); ny=int((H-oy)/py)
out=np.zeros((ny,nx,4),np.uint8); var=0
for j in range(ny):
    for i in range(nx):
        a=int(round(ox+i*px)); b=int(round(ox+(i+1)*px)); c=int(round(oy+j*py)); d=int(round(oy+(j+1)*py))
        cell=reg[c+2:d-2,a+2:b-2].reshape(-1,4)
        out[j,i]=np.median(cell,axis=0); var+=cell[:,:3].std(0).sum()
print('mean cell std', var/(nx*ny), out.shape)
np.save('native.npy',out)
Image.fromarray(out).save('native.png')
Image.fromarray(out).resize((nx*12,ny*12),Image.NEAREST).save('native_big.png')
