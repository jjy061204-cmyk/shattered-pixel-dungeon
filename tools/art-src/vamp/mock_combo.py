# 생명선 3연격 확인 GIF: BloodSwordFX의 시간표·축·뒤집기·크기를 그대로 흉내 냄 (50장/초)
import numpy as np, math
from PIL import Image
import os
SH=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','core','src','main','assets')+'/'
tex=Image.open(SH+'effects/blood_sword.png').convert('RGBA')
vamp=Image.open(SH+'sprites/vampire_hd.png').convert('RGBA')
W,H=128,80; K=4
SW_DT,SW_T,A0,A1,SW_E=0.018,0.2,-120,115,2.5
TH_DT,TH_W0,TH_S,TH_X0,TH_LEN,TH_AXIS=0.018,0.07,0.06,12,41,8
SW_DELAY,TH_DELAY,SC=0.15,0.1,1.1
def hero(fr): return vamp.crop((fr*64,0,fr*64+64,64)).resize((20,20),Image.LANCZOS)
def place(base, crop, origin, ang, sx, sy, wx, wy, alpha=1.0, flipv=False, add=False):
    if flipv: crop=crop.transpose(Image.FLIP_TOP_BOTTOM); origin=(origin[0], crop.size[1]-origin[1])
    w,h=crop.size
    nw,nh=max(1,int(round(w*sx*4))),max(1,int(round(h*sy*4)))
    c=crop.resize((nw,nh),Image.NEAREST)
    ox,oy=origin[0]*sx*4, origin[1]*sy*4
    S=int(2*max(nw,nh)+8); big=Image.new('RGBA',(S,S)); big.paste(c,(int(S/2-ox),int(S/2-oy)))
    big=big.rotate(-ang, resample=Image.NEAREST, center=(S/2,S/2))
    big=big.resize((S//4,S//4),Image.BOX)
    a=np.array(big).astype(float); x0,y0=int(round(wx-S/8)),int(round(wy-S/8))
    hh,ww=a.shape[:2]
    X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+ww),min(H,y0+hh)
    if X1<=X0 or Y1<=Y0: return
    sub=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=sub[...,3:4]/255.*alpha
    if add: base[Y0:Y1,X0:X1,:3]=np.minimum(255,base[Y0:Y1,X0:X1,:3]+sub[...,:3]*al)   # 빛 섞기
    else: base[Y0:Y1,X0:X1,:3]=base[Y0:Y1,X0:X1,:3]*(1-al)+sub[...,:3]*al   # 보통 겹치기
def sweep_pass(rel, mirror):
    th=-rel if mirror else rel
    if th<A0 or th>A1: return 0.14
    k=(th-A0)/(A1-A0); return SW_T*(1-(1-k)**(1/SW_E))
def thrust_reach(d):
    x=TH_AXIS+d/SC; q=max(0,min(1,(x-TH_X0)/TH_LEN)); s=1-math.sqrt(1-q); return TH_W0+TH_S*s
hc=(48,40)
mobs={'target':(64,40),'beyond1':(80,40),'beyond2':(96,40),'side_up':(64,24),'side_down':(64,56),'behind':(32,24)}
stained={}   # 핏빛 낙인이 찍힌 때 (맞은 순간부터 3턴 — 확인 GIF에서는 끝까지)
events=[]
for k,step in enumerate((0,1,2)):
    t0=k*0.55
    a=0.0; right=True; side=1
    events.append(('hero',t0))
    if step==2:
        events.append(('thrust',t0+TH_DELAY,a))
        tt=TH_DELAY+thrust_reach(16)
        events.append(('cut',t0+tt,64+6,40,a,1.1))
        events.append(('impact',t0+tt,'target'))
        events.append(('impact',t0+TH_DELAY+thrust_reach(32),'beyond1'))
        events.append(('impact',t0+TH_DELAY+thrust_reach(48),'beyond2'))
    else:
        mirror = (not right) if step==0 else right
        events.append(('sweep',t0+SW_DELAY,a,mirror))
        tt=SW_DELAY+sweep_pass(0,mirror)
        events.append(('cut',t0+tt,64,40,a+55*side if step==0 else a-50*side,1.0))
        events.append(('impact',t0+tt,'target'))
        # 12-21: 베기는 대상의 양옆만 (오른쪽 대상이면 오른쪽 위·오른쪽 아래), 뒤쪽 적은 안 맞음
        for side in ('side_up','side_down'):
            bx,by=mobs[side]; rel=math.degrees(math.atan2(by-hc[1],bx-hc[0]))
            events.append(('impact',t0+SW_DELAY+sweep_pass(rel,mirror),side))
frames=[]
T=1.75; dt=0.02
for i in range(int(T/dt)):
    t=i*dt
    bg=Image.new('RGB',(W,H),(46,42,52))
    for tx in range(0,W,16):
        for ty in range(0,H,16):
            if (tx//16+ty//16)%2: bg.paste((53,49,60),(tx,ty,tx+16,ty+16))
    bg=bg.convert('RGBA')
    for e in events:
        if e[0]=='impact' and e[1]<=t and e[2] not in stained: stained[e[2]]=e[1]
    for n,(mx,my) in mobs.items():
        col=(96,128,92)
        if n in stained and t>=stained[n]+0.33:   # 피해는 공격 동작 끝에 들어가고 그때 물듦
            ph=0.5+0.5*math.sin(t*4); st=0.36+0.1*ph
            col=tuple(int(c*(1-st)+k*255*st) for c,k in zip(col,(0.78,0.03,0.08)))
        bg.paste(col+(255,),(mx-5,my-6,mx+5,my+6))
    hf=0
    for e in events:
        if e[0]=='hero' and e[1]<=t<e[1]+0.333: hf=22+min(5,int((t-e[1])*18))
    bg.alpha_composite(hero(hf), (hc[0]-10,hc[1]-12))
    base=np.array(bg).astype(float)
    for e in events:
        kind=e[0]
        if kind=='sweep':
            u=t-e[1]
            if u<0: continue
            f=int(u/SW_DT)
            if f>=20: continue
            place(base, tex.crop((f*64,16,f*64+64,80)),(18,32),e[2],SC,SC,hc[0]+3,hc[1],1.0,e[3])
            place(base, tex.crop((f*64,208,f*64+64,272)),(18,32),e[2],SC,SC,hc[0]+3,hc[1],1.0,e[3],add=True)   # 5판 빛 겹
        elif kind=='ring':
            u=t-e[1]
            if u<0: continue
            f=int(u/0.02)
            if f>=12: continue
            place(base, tex.crop((f*64,144,f*64+64,208)),(32,32),0,1,1,hc[0],hc[1])
        elif kind=='thrust':
            u=t-e[1]
            if u<0: continue
            f=int(u/TH_DT)
            if f>=22: continue
            place(base, tex.crop((f*80,80,f*80+80,112)),(8,16),e[2],SC,SC,hc[0],hc[1])
        elif kind=='cut':
            u=t-e[1]
            if u<0 or u>=0.3: continue
            size=e[5]
            if u<0.05: sx,sy,al=size*u/0.05,size,1
            else:
                p=(u-0.05)/0.25; sx,sy,al=size*(1+0.08*p),size*(1-0.7*p),1-p
            r=math.radians(e[4])
            wx=e[2]-math.cos(r)*24*size; wy=e[3]-math.sin(r)*24*size
            place(base, tex.crop((32,0,80,6)),(0,3),e[4],max(0.02,sx),max(0.05,sy),wx,wy,al)
        elif kind=='impact':
            u=t-e[1]
            if u<0: continue
            f=int(u/0.03)
            if f>=8: continue
            mx,my=mobs[e[2]]
            place(base, tex.crop((f*32,112,f*32+32,144)),(16,16),0,0.8,0.8,mx,my)
    frames.append(Image.fromarray(base.astype(np.uint8)).convert('RGB').resize((W*K,H*K),Image.NEAREST))
pal=Image.new('RGB',(W*K,H*K*3))
for j,fi in enumerate((12,40,62)): pal.paste(frames[fi],(0,j*H*K))
pal=pal.quantize(255)
out=[f.quantize(palette=pal) for f in frames]
out[0].save('생명선_3연격_7판.gif',save_all=True,append_images=out[1:],duration=20,loop=0)
# 확인용 한 장: 1타·2타·3타에서 고른 장면들
picks=[8,10,12,14,17,36,38,40,42,45,63,64,66,68,72]
sheet=Image.new('RGB',(W*2*5,H*2*3))
for j,fi in enumerate(picks):
    sheet.paste(frames[fi].resize((W*2,H*2),Image.NEAREST),((j%5)*W*2,(j//5)*H*2))
sheet.save('lifeline3_sheet.png')
print(len(frames))
sel=list(range(7,17))+list(range(57,67))
sh=Image.new('RGB',(W*2*5,H*2*4))
for j,fi in enumerate(sel):
    sh.paste(frames[fi].resize((W*2,H*2),Image.NEAREST),((j%5)*W*2,(j//5)*H*2))
sh.save('consec.png')
