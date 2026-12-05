from PIL import Image
import numpy as np
im=np.array(Image.open('small.png').convert('RGBA')).astype(float)
x0,y0,x1,y1=400,430,830,930
reg=im[y0:y1,x0:x1]
g3=reg[...,:3]
gx=np.abs(np.diff(g3,axis=1)).sum(-1).sum(0)
gy=np.abs(np.diff(g3,axis=0)).sum(-1).sum(1)
def fit(g,prange):
    res=[]
    for p in prange:
        for o in np.arange(0,p,0.2):
            pos=np.round(o+np.arange(0,len(g)/p)*p).astype(int)-1; pos=pos[(pos>=0)&(pos<len(g))]
            mask=np.zeros(len(g),bool); mask[pos]=True; m2=mask|np.roll(mask,1)
            res.append((g[m2].mean()/g[~m2].mean(),round(p,2),round(o,2)))
    res.sort(reverse=True); return res[0]
def down(px,ox,py,oy):
    H,W=reg.shape[:2]; nx=int((W-ox)/px); ny=int((H-oy)/py)
    out=np.zeros((ny,nx,4),np.uint8)
    for j in range(ny):
        for i in range(nx):
            a=int(round(ox+i*px)); b=int(round(ox+(i+1)*px)); c=int(round(oy+j*py)); d=int(round(oy+(j+1)*py))
            cell=reg[c+2:d-2,a+2:b-2].reshape(-1,4)
            out[j,i]=np.median(cell,axis=0)
    return out
tiles=[]
for p in [9.0,9.2,9.4,9.6,9.8,10.0]:
    bx=fit(gx,np.arange(p-0.1,p+0.11,0.02)); by=fit(gy,np.arange(p-0.1,p+0.11,0.02))
    o=down(bx[1],bx[2],by[1],by[2]); print(p,bx,by,o.shape)
    np.save('nat_%.1f.npy'%p,o)
    tiles.append(Image.fromarray(o).resize((o.shape[1]*8,o.shape[0]*8),Image.NEAREST))
W=sum(t.width for t in tiles)+10*len(tiles); H=max(t.height for t in tiles)
bg=Image.new('RGBA',(W,H),(255,255,255,255)); x=0
for t in tiles: bg.alpha_composite(t,(x,0)); x+=t.width+10
bg.save('cands.png')
