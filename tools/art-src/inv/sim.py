import random, math
from PIL import Image, ImageDraw
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
items=Image.open(A+'items.png').convert('RGBA'); icons=Image.open(A+'item_icons.png').convert('RGBA')
def item(cx,cy): return items.crop((cx,cy,cx+16,cy+16))
def icon(o): return icons.crop((o*8,32,o*8+8,40))
COL={'WATER':0x55B8FF,'FIRE':0xFF8833,'FLAME':0xFF3311,'FROST':0x99E6FF,'SHOCK':0xFFF566,'DARK':0x8A66CC,'NATURE':0x55DD33,'GOLD':0xFFD54A}
ORD={'WATER':0,'NATURE':2,'FIRE':3,'GOLD':6,'DARK':7,'FLAME':8,'FROST':9,'SHOCK':10}
STRONG={'FLAME','FROST','SHOCK'}
def rgb(c): return ((c>>16)&255,(c>>8)&255,c&255)
def lerp(a,b,p): return tuple(int(a[i]+(b[i]-a[i])*p) for i in range(3))
slots=[('화염 검',item(0,112),['FLAME']),('물+번개 검',item(0,112),['WATER','SHOCK']),('서리 갑옷',item(48,176),['FROST']),('어둠 갑옷',item(48,176),['DARK'])]
S=6; SW=24; GAP=4
W=len(slots)*(SW+GAP)+GAP; H=SW+2*GAP
dt=0.05; N=80
class P: pass
def spawn(sp,x,y):
    p=P(); p.s=sp; p.x=x; p.y=y; p.vx=p.vy=p.ax=p.ay=0; p.size=2 if sp in STRONG else 1.5; p.life=p.left=random.uniform(.6,1); p.w=random.uniform(0,6.28); p.c=COL[sp]
    if sp in('FIRE','FLAME'): p.vx=random.uniform(-1.5,1.5); p.vy=-random.uniform(8,13)
    elif sp=='WATER': p.vy=random.uniform(2,4); p.ay=22; p.size=1.5
    elif sp=='FROST': p.vy=random.uniform(3,5); p.life=p.left=random.uniform(1,1.4)
    elif sp=='SHOCK': p.life=p.left=random.uniform(.2,.4); p.size=2
    elif sp=='DARK': p.vy=-random.uniform(2,4); p.life=p.left=random.uniform(1,1.5); p.size=2
    return p
state=[dict(parts=[],t=random.random()*0.1,phase=0,up=True,alt=False) for _ in slots]
frames=[]
for f in range(N):
    img=Image.new('RGBA',(W,H),(42,36,30,255)); d=ImageDraw.Draw(img)
    for i,(name,spr,sps) in enumerate(slots):
        st=state[i]; ox=GAP+i*(SW+GAP); oy=GAP
        d.rectangle((ox,oy,ox+SW-1,oy+SW-1),fill=(70,60,50,255))
        strong=any(s in STRONG for s in sps); per=0.7 if strong else 1.0
        mn,mx=(0.22,0.75) if strong else (0.15,0.65)
        if st['up']:
            st['phase']+=dt
            if st['phase']>per: st['up']=False; st['phase']=per
        else:
            st['phase']-=dt
            if st['phase']<0: st['up']=True; st['phase']=0; st['alt']=not st['alt'] if len(sps)>1 else False
        v=mn+st['phase']/per*(mx-mn)
        gc=rgb(COL[sps[1] if (len(sps)>1 and st['alt']) else sps[0]])
        px=spr.load(); t=Image.new('RGBA',(16,16)); tp=t.load()
        for y in range(16):
            for x in range(16):
                r,g,b,a=px[x,y]
                if a: tp[x,y]=(int(r*(1-v)+gc[0]*v),int(g*(1-v)+gc[1]*v),int(b*(1-v)+gc[2]*v),a)
        sx,sy=ox+4,oy+4
        img.alpha_composite(t,(sx,sy))
        # emit
        interval=(0.11 if strong else 0.16)*(0.8 if len(sps)>1 else 1)
        st['t']+=dt
        while st['t']>interval:
            st['t']-=interval; st.setdefault('k',0); st['k']+=1
            sp=sps[st['k']%len(sps)]
            st['parts'].append(spawn(sp,sx+random.uniform(0,16),sy+random.uniform(0,16)))
        alive=[]
        for p in st['parts']:
            p.left-=dt
            if p.left<=0: continue
            pr=p.left/p.life
            if p.s in('FROST',): p.w+=.15*20*dt*3; p.vx=math.sin(p.w)*4
            p.vx+=p.ax*dt; p.vy+=p.ay*dt; p.x+=p.vx*dt; p.y+=p.vy*dt
            c=rgb(p.c); size=p.size*pr; a=255
            if p.s in('FIRE','FLAME'): c=lerp(c,(255,238,136),pr)
            if p.s=='FROST': size=p.size*min(1,pr*2)
            if p.s=='SHOCK' and random.random()<.33: a=60
            if p.s=='DARK': size=p.size*(.5+pr*.5); a=int(230*min(1,pr*2))
            if size>=0.5:
                hs=max(.5,size/2)
                lay=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(lay).rectangle((p.x-hs,p.y-hs,p.x+hs-0.01,p.y+hs-0.01),fill=c+(a,))
                if p.s=='DARK': img.alpha_composite(lay)
                else:
                    # additive
                    import numpy as np
                    A1=np.array(img).astype(int); L=np.array(lay).astype(int)
                    al=L[...,3:4]/255; A1[...,:3]=np.clip(A1[...,:3]+L[...,:3]*al,0,255); img=Image.fromarray(A1.astype('uint8')); d=ImageDraw.Draw(img)
            alive.append(p)
        st['parts']=alive
        for k,sp in enumerate(sps):
            img.alpha_composite(icon(ORD[sp]),(ox+1+k*7,oy+SW-9))
    frames.append(img.resize((W*S,H*S),Image.NEAREST).convert('RGB'))
frames[20].save('preview.png')
frames[20:].__getitem__(0).save('inv.gif',save_all=True,append_images=frames[21:],duration=50,loop=0)
