import numpy as np
from PIL import Image
def resample(img, box, W, H, frac=0.5):
    a=np.asarray(img.convert('RGB')).astype(float)
    x0,y0,x1,y1=box
    out=np.zeros((H,W,3))
    bw=(x1-x0)/W; bh=(y1-y0)/H
    for j in range(H):
        for i in range(W):
            cx=x0+(i+0.5)*bw; cy=y0+(j+0.5)*bh
            rx=max(1,bw*frac/2); ry=max(1,bh*frac/2)
            blk=a[int(cy-ry):int(cy+ry)+1, int(cx-rx):int(cx+rx)+1].reshape(-1,3)
            out[j,i]=np.median(blk,axis=0)
    return Image.fromarray(out.clip(0,255).astype(np.uint8),'RGB')
def big(im,k): return im.resize((im.width*k,im.height*k),Image.NEAREST)
