# GPT 그림을 '밑그림'으로 삼아 원작식 1픽셀 도트로 옮기는 도구
# 1) GPT 원본 해상도에서 재질(나무·붉은 천·뼈·어둠…)을 나눔
# 2) 재질 경계를 부드럽게 해서 칸 크기로 줄임 → GPT 덩어리 계단이 사라지고 1픽셀 선이 됨
# 3) 재질마다 원작식 3~4단 색 사다리로 칠함 (GPT 명암 위치를 그대로 따름)
# 4) 외곽선은 원작처럼 어두운 1픽셀
import numpy as np
from PIL import Image
from scipy import ndimage
SRC={k:np.asarray(Image.open('/home/claude/work/gptref3/gpt_in/%s.png'%k).convert('RGB')).astype(float) for k in ('arena','gnoll_tiles','crystal')}
def hx(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
def hsvarr(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=a.max(-1); mn=a.min(-1); d=mx-mn+1e-6
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    return h, (mx-mn), mx, a.mean(-1)
LSM=1.4
SHADE='shape'
CSIG={}
CW={}
def trace(src, box, W, H, classify, ramps, sigma=None, outline='#1a100c', bg_keep=None,
          enclosed_dark='dark', levels=None, inner_lines=True, keep_mask=None, min_island=2, shade=None, csig=None, cw=None):
    global SHADE, CSIG, CW
    _s=(SHADE,CSIG,CW)
    if shade: SHADE=shade
    if csig is not None: CSIG=csig
    if cw is not None: CW=cw
    try:
        return _trace(src, box, W, H, classify, ramps, sigma, outline, levels, inner_lines, keep_mask, min_island)
    finally:
        SHADE,CSIG,CW=_s
def _trace(src, box, W, H, classify, ramps, sigma, outline, levels, inner_lines, keep_mask, min_island):
    x0,y0,x1,y1=box
    a=SRC[src][y0:y1,x0:x1]
    lab=classify(a)                       # 0 = 배경, 1.. = 재질 번호
    n=max(lab.max()+1, max(ramps)+1)
    sx=(x1-x0)/W; sy=(y1-y0)/H
    sg=sigma if sigma is not None else 0.45*max(sx,sy)
    L=a.mean(-1)
    P=[]; LL=[]
    for m in range(n):
        msk=(lab==m).astype(float)
        p=ndimage.gaussian_filter(msk,sg*CSIG.get(m,1.0))*CW.get(m,1.0)
        P.append(p)
        if m>0:
            num=ndimage.gaussian_filter(L*msk,sg*LSM); den=ndimage.gaussian_filter(msk,sg*LSM)+1e-6
            LL.append(num/den)
        else: LL.append(None)
    # 칸 중심에서 표본
    ys=((np.arange(H)+0.5)*sy).astype(int).clip(0,y1-y0-1); xs=((np.arange(W)+0.5)*sx).astype(int).clip(0,x1-x0-1)
    Pt=np.stack([p[np.ix_(ys,xs)] for p in P],0)
    out=Pt.argmax(0)
    if keep_mask is not None:
        km=keep_mask(H,W)
        alt=Pt[1:].argmax(0)+1
        out=np.where(km&(out==0),alt,out)
    # 섬 같은 한 칸 정리 (두 번)
    for _ in range(2):
        o=out.copy()
        for y in range(H):
            for x in range(W):
                nb=[out[yy,xx] for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=yy<H and 0<=xx<W]
                if out[y,x] not in nb:
                    vals,cnt=np.unique(nb,return_counts=True); o[y,x]=vals[cnt.argmax()]
        out=o
    # 작은 조각 지우기
    obj=out>0
    lb,k=ndimage.label(obj)
    for i in range(1,k+1):
        if (lb==i).sum()<min_island: out[lb==i]=0
    # 명암 단계
    img=np.zeros((H,W,4),np.uint8)
    for m in range(1,n):
        sel=out==m
        if not sel.any(): continue
        Lm=LL[m][np.ix_(ys,xs)]
        ramp=[hx(c) for c in ramps[m]]
        k=len(ramp)
        vals=Lm[sel]
        if levels and m in levels: qs=levels[m]
        else: qs=np.percentile(vals,np.linspace(0,100,k+1)[1:-1]) if len(vals)>k else [vals.mean()]*(k-1)
        lv=np.digitize(Lm,qs)
        if (SHADE.get(m,'shape') if isinstance(SHADE,dict) else SHADE)=='shape' and k>=3:
            # 원작식: 기본은 가운데 색, 위·왼쪽 가장자리는 밝게, 아래·오른쪽은 어둡게, GPT의 큰 명암만 반영
            base=np.full((H,W),k-2 if k>=4 else 1)
            lo=np.percentile(vals,22); hi=np.percentile(vals,90)
            base[Lm<lo]-=1
            base[Lm>hi]+=1
            for y in range(H):
                for x in range(W):
                    if out[y,x]!=m: continue
                    up=y==0 or out[y-1,x]!=m; lf=x==0 or out[y,x-1]!=m
                    dn=y==H-1 or out[y+1,x]!=m; rt=x==W-1 or out[y,x+1]!=m
                    if up or lf: base[y,x]+=1
                    if dn or rt: base[y,x]-=1
            lv=base.clip(0,k-1)
        for _ in range(2):
            lv2=lv.copy()
            for y in range(H):
                for x in range(W):
                    if out[y,x]!=m: continue
                    nb=[lv[yy,xx] for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=yy<H and 0<=xx<W and out[yy,xx]==m]
                    if nb and lv[y,x] not in nb:
                        v,c=np.unique(nb,return_counts=True); lv2[y,x]=v[c.argmax()]
            lv=lv2
        # 경계 쪽 한 단계 어둡게 (원작식 테두리 그늘)
        if inner_lines:
            for y in range(H):
                for x in range(W):
                    if out[y,x]!=m: continue
                    for yy,xx in ((y+1,x),(y,x+1)):
                        if 0<=yy<H and 0<=xx<W and out[yy,xx]!=m and out[yy,xx]!=0:
                            lv[y,x]=0
        cols=np.array(ramp)[lv.clip(0,k-1)]
        img[sel,:3]=cols[sel]; img[sel,3]=255
    if outline:
        op=img[...,3]>0
        ring=ndimage.binary_dilation(op)&~op
        img[ring,:3]=hx(outline); img[ring,3]=255
    return Image.fromarray(img,'RGBA'), out
