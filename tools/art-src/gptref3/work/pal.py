import numpy as np
from PIL import Image
from scipy import ndimage
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def palmap(im, pal, bgmask=None):
    a=np.asarray(im.convert('RGB')).astype(float)
    P=np.array([hexc(p) for p in pal],float)
    w=np.array([0.35,0.45,0.2])
    d=(((a[:,:,None,:]-P[None,None])**2)*w).sum(3)
    idx=d.argmin(2)
    out=P[idx].astype(np.uint8)
    rgba=np.dstack([out,np.full(out.shape[:2],255,np.uint8)])
    if bgmask is not None: rgba[bgmask,3]=0
    return Image.fromarray(rgba,'RGBA'), idx
def bg_from_border(im, thresh=60):
    a=np.asarray(im.convert('RGB')).astype(int)
    lum=a.mean(2)
    sat=a.max(2)-a.min(2)
    cand=(lum<thresh)&(sat<30)
    lab,n=ndimage.label(cand)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    return np.isin(lab,list(border))
def outline(rgba, col=(27,24,30)):
    a=np.array(rgba)
    op=a[:,:,3]>0
    # ensure 1px dark outline outside opaque pixels? Instead darken edge pixels of opaque region bordering transparency
    er=ndimage.binary_erosion(op)
    edge=op&~er
    a[edge,:3]=col
    return Image.fromarray(a,'RGBA')
