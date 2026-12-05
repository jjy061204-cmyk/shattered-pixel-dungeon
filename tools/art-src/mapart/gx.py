# GPT 그림에서 직접 뽑기: 칸 크기로 줄이기 → 배경 지우기 → 색 수 줄이기 → 외곽선
import numpy as np
from PIL import Image
from scipy import ndimage
G={k:Image.open('/home/claude/work/gptref3/gpt_in/%s.png'%k).convert('RGB') for k in ('arena','gnoll_tiles','crystal')}
def resample(img, box, W, H, frac=0.45):
    a=np.asarray(img).astype(float)
    x0,y0,x1,y1=box; bw=(x1-x0)/W; bh=(y1-y0)/H
    out=np.zeros((H,W,3))
    for j in range(H):
        for i in range(W):
            cx=x0+(i+0.5)*bw; cy=y0+(j+0.5)*bh
            rx=max(0.5,bw*frac/2); ry=max(0.5,bh*frac/2)
            blk=a[int(round(cy-ry)):int(round(cy+ry))+1, int(round(cx-rx)):int(round(cx+rx))+1].reshape(-1,3)
            out[j,i]=np.median(blk,axis=0)
    return out
def hsv(a):
    mx=a.max(2); mn=a.min(2); return mx, mx-mn
def border_bg(a, tol=34, k=8, extra=None):
    # 가장자리 둘레 색을 배경 색으로 보고, 그와 비슷하면서 가장자리와 이어진 픽셀을 배경으로
    H,W,_=a.shape
    ring=np.concatenate([a[0],a[-1],a[:,0],a[:,-1],a[1],a[-2],a[:,1],a[:,-2]])
    # 간단한 k-means
    rng=np.random.default_rng(0); C=ring[rng.choice(len(ring),k,replace=False)]
    for _ in range(12):
        d=((ring[:,None]-C[None])**2).sum(2); lab=d.argmin(1)
        for c in range(k):
            if (lab==c).any(): C[c]=ring[lab==c].mean(0)
    d=np.sqrt(((a[:,:,None]-C[None,None])**2).sum(3)).min(2)
    cand=d<tol
    if extra is not None: cand|=extra(a)
    lab,n=ndimage.label(cand)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    return np.isin(lab,list(edge))
def quantize(a, mask, n=16):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    q=im.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    out=np.dstack([np.asarray(q),np.where(mask,0,255).astype(np.uint8)])
    return out
def clean(rgba, minsize=3):
    op=rgba[:,:,3]>0
    lab,n=ndimage.label(op)
    sizes=ndimage.sum(op,lab,range(1,n+1))
    for i,s in enumerate(sizes):
        if s<minsize: rgba[lab==i+1,3]=0
    # 배경 속 1칸짜리 구멍 메우기
    holes=ndimage.binary_fill_holes(rgba[:,:,3]>0)&(rgba[:,:,3]==0)
    lab,n=ndimage.label(holes)
    for i in range(1,n+1):
        m=lab==i
        if m.sum()<=2:
            ys,xs=np.where(m)
            for y,x in zip(ys,xs):
                nb=[rgba[yy,xx,:3] for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=yy<rgba.shape[0] and 0<=xx<rgba.shape[1] and rgba[yy,xx,3]]
                if nb: rgba[y,x,:3]=nb[0]; rgba[y,x,3]=255
    return rgba
def add_outline(rgba, col=(28,18,14)):
    op=rgba[:,:,3]>0
    ring=ndimage.binary_dilation(op)&~op
    out=rgba.copy(); out[ring,:3]=col; out[ring,3]=255
    return out
def darken_edge(rgba, col=(28,18,14)):
    # 바깥 외곽선 대신 가장자리 픽셀을 어둡게 (크기를 넘지 않게)
    op=rgba[:,:,3]>0
    edge=op&~ndimage.binary_erosion(op)
    lum=rgba[:,:,:3].mean(2)
    out=rgba.copy()
    m=edge&(lum>60)
    out[m,:3]=col
    return out
def extract(src, box, W, H, tol=34, n=16, extra=None, keep=None, outline='edge', minsize=3, bg=True):
    a=resample(G[src],box,W,H)
    if keep is not None: mask=~keep(a)
    elif bg: mask=border_bg(a,tol,extra=extra)
    else: mask=np.zeros(a.shape[:2],bool)
    rgba=quantize(a,mask,n)
    rgba=clean(rgba,minsize)
    if outline=='edge': rgba=darken_edge(rgba)
    elif outline=='out': rgba=add_outline(rgba)
    return Image.fromarray(rgba,'RGBA')
def fit(im, W, H, ax='c', ay='b'):
    out=Image.new('RGBA',(W,H),(0,0,0,0))
    x=(W-im.width)//2 if ax=='c' else (0 if ax=='l' else W-im.width)
    y=H-im.height if ay=='b' else ((H-im.height)//2 if ay=='c' else 0)
    out.alpha_composite(im,(x,y)); return out
