import sys; sys.path.insert(0,'.')
from gx import *
from scipy import ndimage
def keep_obj(sat=28,bright=150,also=None):
    def f(a):
        mx,s=hsv(a); k=(s>=sat)|(mx>=bright)
        if also is not None: k|=also(a)
        return k
    return f
def fill(img):
    a=np.array(img); op=a[:,:,3]>0
    f=ndimage.binary_fill_holes(op)&~op
    # 구멍은 원래 GPT 색으로 채움 → 다시 뽑아서 덮어씀
    return a,f
def extract_filled(src,box,W,H,keepfn,n=16,outline='out',extra_keep=None,close=0):
    a=resample(G[src],box,W,H)
    k=keepfn(a)
    if close: k=ndimage.binary_closing(k,iterations=close)|k
    k=ndimage.binary_fill_holes(k)
    if extra_keep is not None: k|=extra_keep(a.shape)
    rgba=quantize(a,~k,n); rgba=clean(rgba,3)
    if outline=='out': rgba=add_outline(rgba)
    elif outline=='edge': rgba=darken_edge(rgba)
    return Image.fromarray(rgba,'RGBA')

A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
# ── 놀 투기장 ──
def arena():
    out=Image.new('RGBA',(256,256),(0,0,0,0))
    K=keep_obj(28)
    for bx,box,broken in ((0,(124,65,368,305),False),(112,(480,66,718,305),True)):
        t=extract_filled('arena',box,81,80,K)
        t=fit(t,112,80,'c','t')
        if broken:
            a=np.array(t); a[0:32,32:80]=0; t=Image.fromarray(a)
        out.paste(t.crop((0,16,112,80)),(bx,0)); out.paste(t.crop((0,0,112,16)),(bx,64))
    # 소환진: 붉은 선만
    red=lambda a:(a[:,:,0]-a[:,:,1]>28)&(a[:,:,0]>70)
    c=extract('arena',(481,394,717,625),81,80,keep=red,outline=None,minsize=1)
    out.paste(fit(c,112,80,'c','c'),(0,80))
    # 해골 기둥 둘
    for k,(x0,x1) in enumerate(((124,246),(246,368))):
        p=extract_filled('arena',(x0,703,x1,906),19,32,K)
        p=p.crop((1,0,17,32)) if k==0 else p.crop((2,0,18,32))
        out.paste(p,(112+16*k,80))
    # 입구 아치 (80x60, 벽 위 층)
    ar=extract_filled('arena',(811,394,1063,628),80,60,K)
    out.paste(ar,(144,80))  # 144,80 ~ 224,140 (해골 기둥 아래 겹치지 않게 128행 소품은 아래로 옮김)
    # 작은 소품 7개
    cents=[507,575,650,743,832,905,970]
    for i,cx in enumerate(cents):
        if i in (2,5): p=extract('arena',(cx-40,778,cx+40,866),13,15,keep=red,outline=None,minsize=1)
        else: p=extract_filled('arena',(cx-40,778,cx+40,866),13,15,keep_obj(30,140))
        out.paste(fit(p,16,16,'c','c'),(112+16*i,144))
    # 내려가는 곳 (80x64): 해골·천·기둥 + 입 안 계단은 통째로 살림
    def mouth(shape):
        H,W=shape[:2]; m=np.zeros((H,W),bool); m[int(H*0.32):int(H*0.98),int(W*0.24):int(W*0.77)]=True; return m
    ex=extract_filled('arena',(124,393,368,625),76,64,K,extra_keep=mouth)
    out.paste(fit(ex,80,64,'c','t'),(0,160))
    return out
if __name__=='__main__':
    arena().save('gnoll_arena_gpt.png')

def tile(sheet,i): return sheet.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(sheet,i,im): sheet.paste(im,(i%16*16,i//16*16))
def gnoll_tiles():
    SH=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_gnoll_empire.png').convert('RGBA')
    # 일단 원래(GPT 이전) 시트에서 시작
    import subprocess, io
    raw=subprocess.run(['git','-C','/home/claude/shattered-pixel-dungeon','show','HEAD~1:core/src/main/assets/environment/tiles_gnoll_empire.png'],capture_output=True).stdout
    SH=Image.open(io.BytesIO(raw)).convert('RGBA')
    # B10 가죽·뼈 벽: GPT 칸을 그대로 (불투명 벽)
    b10=extract('gnoll_tiles',(1096,97,1202,221),16,16,bg=False,outline=None,n=20)
    b10m=b10.transpose(Image.FLIP_LEFT_RIGHT)
    for i in (92,93,94,95,50): put(SH,i,b10)
    for i in (108,109,110,111,54): put(SH,i,b10m)
    # 고철 더미 C6/C7 (16x32): 금속은 회색이라 밝기로 가림
    bright=lambda a: hsv(a)[0]>=88
    floor=tile(SH,0)
    for box,(lo,up,flat) in (((736,397,840,568),(130,242,74)),((886,397,1006,568),(131,243,75))):
        o=extract_filled('gnoll_tiles',box,16,30,keep_obj(30,150,also=lambda a:hsv(a)[0]>=70),close=2)
        o=fit(o,16,32,'c','b')
        l=floor.copy(); l.alpha_composite(o.crop((0,16,16,32))); put(SH,lo,l); put(SH,up,o.crop((0,0,16,16)))
        f=floor.copy(); f.alpha_composite(o.resize((12,24),Image.NEAREST).crop((0,8,12,24)),(2,0)); put(SH,flat,f)
    return SH
def crystal_tiles():
    import subprocess, io
    raw=subprocess.run(['git','-C','/home/claude/shattered-pixel-dungeon','show','HEAD~1:core/src/main/assets/environment/tiles_crystal_vein.png'],capture_output=True).stdout
    SH=Image.open(io.BytesIO(raw)).convert('RGBA')
    floor=tile(SH,0)
    blue=lambda a:((a[:,:,2]-a[:,:,0]>30)&(a[:,:,2]>80))|((a[:,:,2]>170)&(a[:,:,1]>150))
    green=lambda a:((a[:,:,1]-a[:,:,0]>25)&(a[:,:,1]>80))|blue(a)
    def shift(im, to):
        # 푸른 결정의 밝기 단계를 그대로 두고 초록·붉은 색으로 바꿈
        a=np.array(im).astype(float)
        op=a[:,:,3]>0; rgb=a[:,:,:3]
        isb=op&(rgb[:,:,2]>rgb[:,:,0]+15)
        L=rgb.max(2)/255.0
        if to=='green': tgt=np.stack([L*0.45*255,L*255,L*0.55*255],2)
        else: tgt=np.stack([L*255,L*0.52*255,L*0.28*255],2)
        rgb[isb]=tgt[isb]
        a[:,:,:3]=rgb; return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
    pil=extract('crystal',(1046,85,1166,211),16,16,keep=blue,outline='out',minsize=2)
    var=[pil, pil.transpose(Image.FLIP_LEFT_RIGHT)]
    for k,color in enumerate(('blue','green','red')):
        for v in (0,1):
            im=var[v] if color=='blue' else shift(var[v],color)
            l=floor.copy(); l.alpha_composite(im); put(SH,132+2*k+v,l)
            if v==0: put(SH,76+k,l)
        put(SH,244+k,Image.new('RGBA',(16,16),(0,0,0,0)))
    # 덤불·짓밟힌 덤불
    for i,box in ((122,(705,85,822,211)),(125,(875,85,990,211)),(123,(202,85,323,211)),(126,(372,85,491,211))):
        im=extract('crystal',box,16,16,keep=blue,outline='out',minsize=1)
        l=floor.copy(); l.alpha_composite(im); put(SH,i,l); put(SH,i+112,Image.new('RGBA',(16,16),(0,0,0,0)))
    put(SH,66,tile(SH,122)); put(SH,69,tile(SH,125)); put(SH,67,tile(SH,123)); put(SH,70,tile(SH,126))
    # 수정 석상: GPT 방 예시의 석상
    st=extract_filled('crystal',(930,508,1022,626),16,22,lambda a:(hsv(a)[0]>=88)|blue(a))
    st=fit(st,16,32,'c','b')
    l=floor.copy(); l.alpha_composite(st.crop((0,16,16,32))); put(SH,129,l); put(SH,73,l); put(SH,241,st.crop((0,0,16,16)))
    return SH
if __name__=='__main__' and len(sys.argv)>1:
    gnoll_tiles().save('tiles_gnoll_empire_gpt.png'); crystal_tiles().save('tiles_crystal_vein_gpt.png')
