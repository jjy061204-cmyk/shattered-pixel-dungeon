from px import *
W,H=16,18
def soldier(leg=0, bob=0, sword='rest', glow=False):
    g=G(W,H)
    y0=bob
    # 다리
    la=leg; ra=-leg
    g.rect(5,13+y0,6,16+min(0,la),'m'); g.rect(4,17+min(0,la)-0+0,6,17,'d') if False else None
    g.rect(5,13+y0,6,17,'m'); g.rect(9,13+y0,10,17,'m')
    if leg>0: g.rect(5,16,6,17,None); g.rect(4,16,5,17,'d')      # 왼발 뒤로
    if leg<0: g.rect(9,16,10,17,None); g.rect(10,16,11,17,'d')    # 오른발 앞으로
    g.rect(4,17,6,17,'d') if leg<=0 else None
    g.rect(9,17,11,17,'d') if leg>=0 else None
    # 몸통
    g.rect(4,7+y0,11,12+y0,'m')
    g.rect(3,7+y0,12,8+y0,'m')           # 어깨
    g.put(7,9+y0,'C' if glow else 'c'); g.put(8,9+y0,'c'); g.put(7,10+y0,'c'); g.put(8,10+y0,'C' if glow else 'c')
    # 머리 + 투구 볏
    g.rect(5,2+y0,10,6+y0,'m'); g.rect(7,1+y0,8,1+y0,'s'); g.rect(6,0+y0,9,0+y0,'s') if False else None
    g.put(7,1+y0,'s'); g.put(8,1+y0,'s'); g.put(8,0+y0,'s')
    g.rect(6,4+y0,9,4+y0,'D'); g.put(6,4+y0,'C' if glow else 'c'); g.put(9,4+y0,'C' if glow else 'c')
    g.shade(base=('m',))
    # 방패 (왼쪽)
    g.ell(3,10+y0,2.2,3,'s'); g.ell(3,10+y0,1.2,2,'d'); g.put(3,10+y0,'v')
    # 오른팔 + 검
    g.rect(12,8+y0,13,11+y0,'m'); g.put(13,11+y0,'d')
    if sword=='rest':
        for y in range(3,11): g.put(14,y+y0,'S')
        g.put(14,2+y0,'s'); g.rect(13,11+y0,15,11+y0,'d')
    elif sword=='up':
        for y in range(0,8): g.put(14,y+y0,'S')
        g.rect(13,8+y0,15,8+y0,'d'); g.rect(12,5+y0,13,8+y0,'m')
    elif sword=='over':
        for i in range(8): g.put(10+i,2+y0,'S')
        g.rect(12,8+y0,13,4+y0,'m'); g.rect(11,3+y0,11,5+y0,'d')
    elif sword=='thrust':
        for i in range(6): g.put(13+i*0.5,10+y0+i*0.3,'S') if False else None
        for x in range(13,16): g.put(x,10+y0,'S')
        g.rect(12,9+y0,12,11+y0,'d')
    return g.img()
def warden(leg=0,bob=0,fist='rest',glow=False):
    g=G(W,H); y0=bob
    # 다리 (짧고 굵게)
    g.rect(4,14,6,17,'m'); g.rect(9,14,11,17,'m')
    if leg>0: g.rect(4,16,6,17,None); g.rect(3,16,5,17,'m')
    if leg<0: g.rect(9,16,11,17,None); g.rect(10,16,12,17,'m')
    # 몸통 (위가 넓은 사다리꼴)
    g.rect(4,6+y0,11,7+y0,'m'); g.rect(4,8+y0,11,11+y0,'m'); g.rect(5,12+y0,10,13+y0,'m')
    # 머리 (어깨 사이에 묻힘)
    g.rect(6,2+y0,9,5+y0,'m'); g.rect(6,4+y0,9,4+y0,'D'); g.put(6,4+y0,'C' if glow else 'c'); g.put(9,4+y0,'C' if glow else 'c')
    # 가슴 룬 핵
    g.ell(7.5,9.5+y0,1.6,1.6,'D'); g.rect(7,9+y0,8,10+y0,'v'); g.put(7,9+y0,'V' if glow else 'v')
    g.shade(base=('m',))
    # 팔 (몸통과 1칸 띄움) + 큰 주먹
    g.rect(1,6+y0,2,10+y0,'m'); g.rect(1,11+y0,3,14+y0,'s'); g.rect(1,14+y0,3,14+y0,'d')
    if fist=='rest':
        g.rect(13,6+y0,14,10+y0,'m'); g.rect(12,11+y0,14,14+y0,'s'); g.rect(12,14+y0,14,14+y0,'d')
    elif fist=='up':
        g.rect(13,4+y0,14,8+y0,'m'); g.rect(12,1+y0,14,4+y0,'s'); g.put(13,1+y0,'S')
    elif fist=='slam':
        g.rect(13,7+y0,14,11+y0,'m'); g.rect(12,14,14,16,'s'); g.rect(12,16,14,16,'d')
    return g.img()
def sentinel(bob=0,orb=0,flare=False):
    g=G(W,H); yc=7+bob
    for y in range(1,14):
        r=5-abs(y+bob-yc-0)*0.8
        if r<=0: continue
        g.rect(8-r,y+bob,7+r,y+bob,'m')
    g.shade(base=('m',))
    # 눈 룬
    g.ell(7.5,yc,2.2,1.6,'D'); g.ell(7.5,yc,1.3,0.9,'c'); g.put(7,yc,'C'); g.put(8,yc,'C')
    if flare:
        g.put(7,yc-2,'C'); g.put(8,yc+2,'C'); g.put(5,yc,'c'); g.put(10,yc,'c')
    for x,y in ((7,3+bob),(8,11+bob)): g.put(x,y,'v')
    # 떠 있는 돌 조각
    ox=[(0,0),(1,-1),(0,-2),(-1,-1)][orb%4]
    g.rect(1+ox[0],9+bob+ox[1],2+ox[0],10+bob+ox[1],'s')
    g.rect(13-ox[0],9+bob-ox[1],14-ox[0],10+bob-ox[1],'s')
    im=g.img()
    # 아래 은은한 빛
    for x in range(5,11):
        a=60 if x in (5,10) else 110
        if im.getpixel((x,16))[3]==0: im.putpixel((x,16),(120,232,255,a))
    return im
frames={}
s=[soldier(), soldier(glow=True), soldier(leg=1,bob=0), soldier(leg=0,bob=-1), soldier(leg=-1,bob=0), soldier(leg=0,bob=-1),
   soldier(sword='up'), soldier(sword='over',glow=True), soldier(sword='thrust',glow=True)]
s+=[crumble(s[0],p,3) for p in (0.2,0.4,0.6,0.8,1.0)]
w=[warden(), warden(glow=True), warden(leg=1), warden(bob=-1), warden(leg=-1), warden(bob=-1),
   warden(fist='up'), warden(fist='up',glow=True), warden(fist='slam',glow=True)]
w+=[crumble(w[0],p,5) for p in (0.2,0.4,0.6,0.8,1.0)]
t=[sentinel(0,0), sentinel(1,1), sentinel(0,0), sentinel(-1,1), sentinel(0,2), sentinel(1,3),
   sentinel(0,0,True), sentinel(-1,1,True), sentinel(0,2,True)]
t+=[crumble(t[0],p,7) for p in (0.2,0.4,0.6,0.8,1.0)]
out=Image.new('RGBA',(16*16,18*3),(0,0,0,0))
for r,fr in enumerate((s,w,t)):
    for i,f in enumerate(fr): out.alpha_composite(f,(i*16,r*18))
out.save('sanctuary_golems.png')
bg=Image.new('RGBA',out.size,(70,60,96,255)); bg.alpha_composite(out)
bg.crop((0,0,14*16,54)).resize((14*16*5,54*5),Image.NEAREST).save('golems_prev.png')
