from PIL import Image
import numpy as np, sys
im=np.array(Image.open('small.png').convert('RGBA')).astype(float)
x0,y0,x1,y1=400,430,830,930
reg=im[y0:y1,x0:x1,:3]
H,W=reg.shape[:2]
S=np.zeros((H+1,W+1,3)); S[1:,1:]=reg.cumsum(0).cumsum(1)
Q=np.zeros((H+1,W+1,3)); Q[1:,1:]=(reg**2).cumsum(0).cumsum(1)
def boxsum(T,a,b,c,d):  # rows a..b, cols c..d (exclusive end) arrays
    return T[b[:,None],d[None,:]]-T[a[:,None],d[None,:]]-T[b[:,None],c[None,:]]+T[a[:,None],c[None,:]]
def cost(px,py,ox,oy,m=1):
    xs=np.round(ox+np.arange(0,(W-ox)/px)*px).astype(int); ys=np.round(oy+np.arange(0,(H-oy)/py)*py).astype(int)
    xs=xs[xs+int(px)<=W]; ys=ys[ys+int(py)<=H]
    c=xs+m; d=np.minimum(W,np.round(xs+px).astype(int)-m); a=ys+m; b=np.minimum(H,np.round(ys+py).astype(int)-m)
    n=((b-a)[:,None]*(d-c)[None,:])[...,None]
    s=boxsum(S,a,b,c,d); q=boxsum(Q,a,b,c,d)
    var=np.maximum(0,q/n-(s/n)**2)
    return np.sqrt(var).sum(-1).mean()
best=[]
for px in np.arange(7.0,13.0,0.05):
    for ox in np.arange(0,px,1.0):
        best.append((cost(px,px,ox,0),round(px,2),ox))
best.sort(); print('square',best[:4])
best=[]
for px in np.arange(8.0,12.5,0.05):
  for py in np.arange(8.0,12.5,0.05):
    best.append((min(cost(px,py,ox,oy) for ox in np.arange(0,px,2.0) for oy in np.arange(0,py,2.0)),round(px,2),round(py,2)))
best.sort(); print(best[:6])
