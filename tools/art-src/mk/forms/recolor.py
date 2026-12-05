import json, math, colorsys
import numpy as np
from PIL import Image
ITEMS='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'
forms=json.load(open('/home/claude/work/mk/forms/forms.json'))
src=np.array(Image.open('/home/claude/work/mk/forms/items_orig.png').convert('RGBA'))
# 에테르 점토 빛깔 (점토 아이콘에서 따옴)
SW=[(255,182,232),(214,150,236),(196,164,255),(124,170,255),(96,190,236),(150,120,240)]
OUT=(62,40,118); DEEP=(96,66,176); WHITE=(250,244,255)
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def sw(h):
    h%=len(SW); i=int(h); f=h-i
    return lerp(SW[i],SW[(i+1)%len(SW)],f)
def cell(idx):
    x=(idx%16)*16; y=(idx//16)*16
    return src[y:y+16,x:x+16].copy()
def recolor(c,seed):
    out=np.zeros_like(c)
    a=c[...,3]>0
    rgb=c[...,:3].astype(float)
    lum=rgb@np.array([0.3,0.59,0.11])
    from scipy import ndimage as ndi
    edge=a&~ndi.binary_erosion(a,np.ones((3,3)),border_value=0)
    opq=c[...,3]==255
    darkline=a&((lum<32)|(edge&(lum<75)))
    if (opq&(lum<32)).sum()>0.5*opq.sum():   # 몸통이 검은 무기(암살자의 칼날): 검은 칸도 몸통으로
        darkline=a&~opq
    darkline|=a&~opq
    inner=a&~darkline
    if inner.any():
        lo,hi=np.percentile(lum[inner],3),np.percentile(lum[inner],97)
    else: lo,hi=0,255
    for y in range(16):
        for x in range(16):
            if not a[y,x]: continue
            r,g,b=rgb[y,x]
            if darkline[y,x]:
                out[y,x]=OUT+(int(c[y,x,3]),); continue
            L=(lum[y,x]-lo)/max(1,hi-lo); L=min(1,max(0,L))**0.75
            h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
            warm = s>0.18 and (h<0.14 or h>0.9) and r>b+25   # 나무 손잡이·가죽
            base=sw(x*0.28+y*0.30+seed)   # 대각선으로 흐르는 무지갯빛
            if warm:
                col=lerp(DEEP,lerp(base,(150,120,240),0.55),L*0.8)
            else:
                if L<0.35: col=lerp(lerp(base,DEEP,0.45),base,L/0.35)
                elif L<0.8: col=base
                else: col=lerp(base,WHITE,(L-0.8)/0.2*0.85)
            out[y,x]=tuple(int(v) for v in col)+(int(c[y,x,3]),)
    return out
if __name__=='__main__':
    res=[]
    for k,f in enumerate(forms):
        o=cell(f['idx']); r=recolor(o,k*0.37)
        res.append((o,r))
    S=5
    pv=Image.new('RGBA',(len(res)*(16*S+4),2*16*S+4),(58,52,48,255))
    for i,(o,r) in enumerate(res):
        pv.alpha_composite(Image.fromarray(o).resize((16*S,16*S),Image.NEAREST),(i*(16*S+4),0))
        pv.alpha_composite(Image.fromarray(r).resize((16*S,16*S),Image.NEAREST),(i*(16*S+4),16*S+4))
    # 두 줄로
    w=pv.size[0]//2
    pv2=Image.new('RGBA',(w+90,pv.size[1]*2+8),(58,52,48,255))
    pv2.alpha_composite(pv.crop((0,0,w+84,pv.size[1])),(0,0)); pv2.alpha_composite(pv.crop((w+84,0,pv.size[0],pv.size[1])),(0,pv.size[1]+8))
    pv2.save('/home/claude/work/mk/forms/pv.png')
    np.save('/home/claude/work/mk/forms/res.npy',np.array([r for _,r in res]))
