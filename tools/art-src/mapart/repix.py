# GPT 밑그림 → 게임 픽셀: 색 단계(ramp)에 맞추고, 덩어리마다 1픽셀 빛·그림자, 1픽셀 외곽선
import numpy as np
from PIL import Image
from scipy import ndimage
import sys; sys.path.insert(0,'.')
from gx import resample, G, hsv
def hx(h): h=h.lstrip('#'); return [int(h[i:i+2],16) for i in (0,2,4)]
RAMPS={
 'wood':['#2a180e','#3a2414','#563820','#7a5232','#9c7048','#c09060'],
 'red':['#3a0a0e','#5a0713','#7a1424','#942030','#b83a40','#d86060'],
 'bone':['#4a3c34','#6e5a50','#9b8379','#cfbdae','#efe9d1'],
 'stone':['#2e2a2c','#4a4448','#615b5d','#7d7068','#9a8e86','#b8aca2'],
 'metal':['#24242a','#3c3c44','#6a6a74','#9a9aa4','#c4c4cc'],
 'gold':['#4a3000','#876100','#c8a020','#f0d060'],
 'fire':['#a02010','#e05020','#f09030','#ffd060','#fff0a0'],
 'hide':['#5a4030','#7e6048','#b08565','#d8a77a','#efc8a0'],
 'dark':['#120a08','#1c100a'],
}
def build(ramps):
    cols=[];idx=[]
    for name in ramps:
        for l,c in enumerate(RAMPS[name]): cols.append(hx(c)); idx.append((name,l))
    return np.array(cols,float),idx
def lab(a):
    a=a/255.0
    r,g,b=a[...,0],a[...,1],a[...,2]
    Y=0.3*r+0.55*g+0.15*b
    return np.stack([Y*2.2,(r-g)*1.0,(b-(r+g)/2)*1.0],-1)
def mapramp(a, ramps):
    C,idx=build(ramps)
    d=((lab(a)[:,:,None,:]-lab(C)[None,None])**2).sum(3)
    k=d.argmin(2)
    return k,C,idx
def modefilt(k, mask, it=1):
    H,W=k.shape
    for _ in range(it):
        out=k.copy()
        for y in range(1,H-1):
            for x in range(1,W-1):
                if not mask[y,x]: continue
                win=k[y-1:y+2,x-1:x+2][mask[y-1:y+2,x-1:x+2]]
                v,c=np.unique(win,return_counts=True)
                if c.max()>=5: out[y,x]=v[c.argmax()]
        k=out
    return k
def repixel(a, mask, ramps=('wood','red','bone','stone','metal','gold','fire','hide','dark'), shade=True, outline=True, ol='#1c100a', minblk=3, blur=0.7, mode=1):
    if blur: a=np.stack([ndimage.gaussian_filter(a[:,:,c],blur) for c in range(3)],-1)
    k,C,idx=mapramp(a,ramps)
    if mode: k=modefilt(k,mask,mode)
    H,W=k.shape
    name=np.array([idx[i][0] for i in k.ravel()]).reshape(H,W)
    lvl=np.array([idx[i][1] for i in k.ravel()]).reshape(H,W)
    op=mask.copy()
    out_l=lvl.copy()
    if shade:
        for y in range(H):
            for x in range(W):
                if not op[y,x] or name[y,x]=='dark': continue
                n=name[y,x]; L=lvl[y,x]; top=len(RAMPS[n])-1
                same=lambda yy,xx: 0<=yy<H and 0<=xx<W and op[yy,xx] and name[yy,xx]==n
                # 덩어리가 작으면(얇은 선) 그대로
                blk=sum(same(y+dy,x+dx) for dy in (-1,0,1) for dx in (-1,0,1))
                if blk<minblk+3: continue
                if not same(y-1,x) or not same(y,x-1): out_l[y,x]=min(top,L+1)
                elif not same(y+1,x) or not same(y,x+1): out_l[y,x]=max(0,L-1)
    rgba=np.zeros((H,W,4),np.uint8)
    for y in range(H):
        for x in range(W):
            if op[y,x]:
                rgba[y,x,:3]=hx(RAMPS[name[y,x]][out_l[y,x]]); rgba[y,x,3]=255
    if outline:
        ring=ndimage.binary_dilation(op)&~op
        rgba[ring,:3]=hx(ol); rgba[ring,3]=255
    return Image.fromarray(rgba,'RGBA')
def gpt(src,box,W,H): return resample(G[src],box,W,H,frac=0.5)
def keep_obj(a,sat=28,bright=150,also=None):
    mx,s=hsv(a); k=(s>=sat)|(mx>=bright)
    if also is not None: k|=also(a)
    k=ndimage.binary_fill_holes(k)
    # 1칸짜리 잡티 지우기
    lab_,n=ndimage.label(k); sz=ndimage.sum(k,lab_,range(1,n+1))
    for i,s_ in enumerate(sz):
        if s_<4: k[lab_==i+1]=False
    return k
