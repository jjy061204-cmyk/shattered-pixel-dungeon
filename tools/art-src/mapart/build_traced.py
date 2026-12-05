import sys, io, subprocess; sys.path.insert(0,'.')
from trace import *
ENV='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
WOOD=['#2e1c10','#4e3220','#6e4a2c','#946a40','#b88c58']
WSH=['#24160c','#3a2414']
RED=['#4a0a10','#6e1420','#902230','#b03a40']
BONE=['#7c6a5c','#a8958a','#cfbfae','#efe6d2']
DARK=['#140c0a','#241814']
METAL=['#34343c','#55555e','#7c7c86','#a8a8b2','#d2d2da']
STONE=['#2a2628','#3e383a','#57504f','#726a66','#8e8580']
ORANGE=['#7a3c14','#a85a20','#d08030','#f0b050']
HIDE=['#6e5038','#96704c','#bc946a','#dcb88a']
def base_cls(a, metal=False, stone_mask=None, hide=False, orange=False, dark_frac=0.42, fill_dark=0):
    h,s,mx,l=hsvarr(a)
    lab=np.zeros(a.shape[:2],int)
    red=(s>40)&((h<15)|(h>330))&(a[...,0]>70)
    wood=(s>=24)&(h>=15)&(h<55)&~red
    warm=(a[...,0]-a[...,2])>14
    bone=(mx>=150)&(s<70)&~red&(warm if metal else True)
    lab[wood]=1; lab[red]=2; lab[bone]=3
    lab[wood&(mx<92)]=5
    if hide: lab[wood&(mx>=150)&(s<110)]=8
    if orange: lab[(s>=70)&(h>=18)&(h<48)&(mx>=150)]=9
    if metal: lab[(s<34)&(mx>=88)&~(bone&warm)&(lab==0)]=7
    dark=mx<62
    objm=(lab>0).astype(float); frac=ndimage.gaussian_filter(objm,4)
    lab[dark&(lab==0)&(frac>dark_frac)]=4
    if fill_dark:
        om=ndimage.binary_closing(lab>0,iterations=fill_dark)
        om=ndimage.binary_fill_holes(om)
        lab[om&(lab==0)]=4
    if stone_mask is not None:
        sm=stone_mask(a.shape[:2])
        lab[sm&(lab==0)&(mx>=40)]=6
        lab[sm&(lab==0)]=4
    return lab
R={1:WOOD,2:RED,3:BONE,4:DARK,5:WSH,6:STONE,7:METAL,8:HIDE,9:ORANGE}
CS={4:0.55,5:0.6,2:0.9}; CWT={4:1.25,5:1.1}
def T(src,box,W,H,**kw):
    cls=kw.pop('cls',lambda a:base_cls(a))
    return trace(src,box,W,H,cls,R,csig=kw.pop('csig',CS),cw=kw.pop('cw',CWT),**kw)[0]
def fit(im,W,H,ax='c',ay='b'):
    o=Image.new('RGBA',(W,H),(0,0,0,0))
    x=(W-im.width)//2 if ax=='c' else 0; y=H-im.height if ay=='b' else ((H-im.height)//2 if ay=='c' else 0)
    o.alpha_composite(im,(x,y)); return o
def old(path):
    raw=subprocess.run(['git','-C','/home/claude/shattered-pixel-dungeon','show','0157d14~1:core/src/main/assets/environment/'+path],capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGBA')
def tile(S,i): return S.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(S,i,im): S.paste(im,(i%16*16,i//16*16))

def arena():
    out=Image.new('RGBA',(256,256),(0,0,0,0))
    for bx,box,broken in ((0,(124,65,368,305),False),(112,(480,66,718,305),True)):
        t=fit(T('arena',box,81,80),112,80,'c','t')
        if broken:
            a=np.array(t); a[0:32,32:80]=0; t=Image.fromarray(a)
        out.paste(t.crop((0,16,112,80)),(bx,0)); out.paste(t.crop((0,0,112,16)),(bx,64))
    # 소환진: 붉은 선만, 바닥에 칠한 것이라 외곽선 없음
    redonly=lambda a:np.where((a[...,0]-a[...,1]>28)&(a[...,0]>70),2,0)
    c=trace('arena',(481,394,717,625),81,80,redonly,{2:['#4a1010','#6e1a18','#8a2a22']},outline=None,
            shade='lum',csig={2:0.5},cw={},min_island=1,inner_lines=False)[0]
    out.paste(fit(c,112,80,'c','c'),(0,80))
    for k,(x0,x1) in enumerate(((124,246),(246,368))):
        p=T('arena',(x0,703,x1,906),19,32)
        out.paste(p.crop((1,0,17,32)) if k==0 else p.crop((2,0,18,32)),(112+16*k,80))
    out.paste(T('arena',(811,394,1063,628),80,60),(144,80))
    cents=[507,575,650,743,832,905,970]
    for i,cx in enumerate(cents):
        box=(cx-40,778,cx+40,866)
        if i in (2,5):
            p=trace('arena',box,13,15,redonly,{2:['#4a1010','#6e1a18','#8a2a22']},outline=None,shade='lum',csig={2:0.5},cw={},min_island=1,inner_lines=False)[0]
        else:
            p=T('arena',box,13,15,cls=lambda a:base_cls(a,metal=True))
        out.paste(fit(p,16,16,'c','c'),(112+16*i,144))
    def mouth(shape):
        H,W=shape; m=np.zeros((H,W),bool); m[int(H*0.34):int(H*0.99),int(W*0.27):int(W*0.74)]=True; return m
    ex=T('arena',(124,393,368,625),76,64,cls=lambda a:base_cls(a,stone_mask=mouth),shade={6:'lum'})
    out.paste(fit(ex,80,64,'c','t'),(0,160))
    return out

def scrap_cls(a):
    h,s,mx,l=hsvarr(a)
    flat=(np.abs(mx-33)<7)&(s<12)
    lb,k=ndimage.label(flat)
    edge=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]])))-{0}
    bg=np.isin(lb,list(edge))
    bg=ndimage.binary_opening(bg,iterations=2)|(bg&ndimage.binary_erosion(bg))
    lab=np.full(a.shape[:2],4)
    lab[(s<36)&(mx>=50)]=7
    lab[(s>=24)&(h>=10)&(h<55)&(mx>=60)]=1
    lab[(s>=70)&(h>=18)&(h<48)&(mx>=140)]=9
    lab[bg]=0
    # 아주 아래 줄(바닥 돌)은 버림
    lab[-8:,:]=0
    return lab
def gnoll_tiles():
    S=old('tiles_gnoll_empire.png')
    # B10: 벽 칸 전체 (불투명) — 돌·나무·뼈·가죽
    def wallcls(a):
        lab=base_cls(a,hide=True,dark_frac=0.0)
        h,s,mx,l=hsvarr(a); lab[lab==0]=6; lab[(lab==5)|(lab==4)]=1; return lab
    # 원작 책장 칸의 나무 틀(윗단·옆·아랫단)은 그대로, 칸 안쪽만 GPT B10의 가죽·뼈로 채움
    def inner(W,H,flip=False):
        def b10cls(a):
            h,s,mx,l=hsvarr(a); lab=np.ones(a.shape[:2],int); lab[mx>=135]=3; lab[(s>50)&((h<15)|(h>330))&(a[...,0]>80)]=2; return lab
        im=trace('gnoll_tiles',(1100,132,1200,222),W,H,b10cls,{**R,1:['#2a180c','#3e2614','#563820','#7a5232']},outline=None,csig={3:0.6},cw={3:1.3},min_island=1,shade={1:'lum',3:'shape'})[0]
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    for i in (92,93,94,95,108,109,110,111):
        t=tile(S,i); t.paste(inner(14,10,i>=108),(1,5)); put(S,i,t)
    for i,fl in ((50,False),(54,True)):
        t=tile(S,i); t.paste(inner(14,14,fl),(1,1)); put(S,i,t)
    floor=tile(S,0)
    for box,(lo,up,flat) in (((736,397,840,568),(130,242,74)),((886,397,1006,568),(131,243,75))):
        o=T('gnoll_tiles',box,15,29,cls=scrap_cls,shade={7:'lum',1:'lum'})
        o=fit(o,16,32,'c','b')
        l=floor.copy(); l.alpha_composite(o.crop((0,16,16,32))); put(S,lo,l); put(S,up,o.crop((0,0,16,16)))
        o2=T('gnoll_tiles',box,11,16,cls=scrap_cls,shade={7:'lum',1:'lum'})
        f=floor.copy(); f.alpha_composite(fit(o2,16,16,'c','c')); put(S,flat,f)
    return S

BLUE=['#16204a','#24408e','#3a6ad0','#6aaaf4','#bfe6ff']
GREEN=['#0e2e1a','#1d6632','#33a04e','#62d886','#cfffd8']
REDC=['#3a1010','#862414','#d0502a','#ff9a56','#ffe6c8']
CSTONE=['#2a2628','#45403c','#625b55','#85796f','#a2968a']
def crystal_tiles():
    S=old('tiles_crystal_vein.png'); floor=tile(S,0)
    def ccls(a,stone=False):
        h,s,mx,l=hsvarr(a)
        lab=np.zeros(a.shape[:2],int)
        blue=((a[...,2]-a[...,0]>30)&(a[...,2]>80))|((a[...,2]>170)&(a[...,1]>150))
        lab[blue]=1
        if stone: lab[(mx>=88)&(s<40)&~blue]=6
        return lab
    for k,ramp in enumerate((BLUE,GREEN,REDC)):
        im=trace('crystal',(1046,85,1166,211),16,16,ccls,{1:ramp},outline=ramp[0],shade='lum',csig={},cw={})[0]
        for v,img in enumerate((im,im.transpose(Image.FLIP_LEFT_RIGHT))):
            l=floor.copy(); l.alpha_composite(img); put(S,132+2*k+v,l)
            if v==0: put(S,76+k,l)
        put(S,244+k,Image.new('RGBA',(16,16),(0,0,0,0)))
    for i,box in ((122,(722,108,822,208)),(125,(705,108,805,208)),(123,(875,85,990,211)),(126,(202,85,323,211))):
        im=trace('crystal',box,16,16,ccls,{1:BLUE},outline=BLUE[0],shade='lum',csig={1:0.6},cw={},min_island=1)[0]
        if i==125: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        l=floor.copy(); l.alpha_composite(im); put(S,i,l); put(S,i+112,Image.new('RGBA',(16,16),(0,0,0,0)))
    put(S,66,tile(S,122)); put(S,69,tile(S,125)); put(S,67,tile(S,123)); put(S,70,tile(S,126))
    st=trace('crystal',(930,508,1022,626),16,22,lambda a:ccls(a,True),{1:BLUE,6:CSTONE},outline='#14121a',csig={},cw={})[0]
    st=fit(st,16,32,'c','b')
    l=floor.copy(); l.alpha_composite(st.crop((0,16,16,32))); put(S,129,l); put(S,73,l); put(S,241,st.crop((0,0,16,16)))
    return S
if __name__=='__main__':
    arena().save('gnoll_arena_tr.png'); gnoll_tiles().save('tiles_gnoll_empire_tr.png'); crystal_tiles().save('tiles_crystal_vein_tr.png')
