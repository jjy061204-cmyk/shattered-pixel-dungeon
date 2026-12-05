import random
exec(open('/home/claude/work/sub/spirits.py').read())

def sub(px, pred, dx=0, dy=0):
    out={}
    moved={}
    for (x,y),c in px.items():
        if pred(x,y,c): moved[(x+dx,y+dy)]=c
        else: out[(x,y)]=c
    out.update(moved); return out
def shift(px,dx,dy): return {(x+dx,y+dy):c for (x,y),c in px.items()}
def recolor(px, pred, fn): return {(x,y):(fn(c) if pred(x,y,c) else c) for (x,y),c in px.items()}
def dissolve(px, keep, seed, fall=0, tint=None):
    r=random.Random(seed); out={}
    for (x,y),c in sorted(px.items()):
        if r.random()<keep:
            if tint: c=tuple(int(c[i]*(1-tint[3])+tint[i]*tint[3]) for i in range(3))+(c[3],)
            out[(x, y + (r.randint(0,fall) if fall else 0))]=c
    return out
def add(px, pts):
    px=dict(px); px.update(pts); return px

def undine():
    b=parse(UNDINE,UPAL); L=UPAL['L']+(255,); W=UPAL['W']+(255,)
    tail=lambda x,y,c: y>=12
    fr=[]
    for i,(dy,tx) in enumerate([(0,0),(0,1),(-1,1),(-1,0)]):      # 대기: 살짝 떠오르며 꼬리 물결
        fr.append(shift(sub(b,tail,tx,0),0,dy))
    for i,(dy,tx,lx) in enumerate([(0,-1,0),(-1,1,1),(0,-1,0),(-1,1,1)]):   # 이동
        fr.append(shift(sub(b,tail,tx,0),lx,dy))
    a1=shift(b,1,0); a2=add(shift(b,2,0),{(14,6):L,(15,5):W,(15,7):L,(14,8):W})
    fr+= [a1,a2,shift(b,1,0)]                                       # 공격: 물줄기
    fr+= [dissolve(b,0.75,1,1,(130,200,255,0.3)),dissolve(b,0.45,2,2,(220,245,255,0.5)),dissolve(b,0.15,3,3,(240,250,255,0.7))]
    return fr

def salamander():
    b=parse(SALAMANDER,SPAL); Y=SPAL['Y']+(255,); F=SPAL['F']+(255,); A=SPAL['A']+(255,)
    flame=lambda x,y,c: c in (Y,F) and y<=5
    swap=lambda c: F if c==Y else (Y if c==F else c)
    legs=lambda x,y,c: y>=11
    fr=[]
    for i in range(4):
        f=b if i%2==0 else recolor(b,flame,swap)
        if i>=2: f=sub(f,lambda x,y,c: y<=4 and c in (Y,F),0,-1)
        fr.append(f)
    for i in range(4):                                               # 이동: 다리 번갈아
        f=sub(b,lambda x,y,c: y>=11 and x in (4,5,10,11),(1 if i%2 else -1),0)
        f=shift(f,0,-1 if i%2 else 0)
        fr.append(recolor(f,flame,swap) if i%2 else f)
    a2=add(shift(b,2,0),{(15,7):F,(15,8):Y,(14,6):Y})
    fr+= [shift(b,1,0),a2,shift(b,1,0)]                              # 공격: 불꽃 숨결
    fr+= [dissolve(b,0.7,4,1,(80,20,10,0.4)),dissolve(b,0.4,5,2,(60,20,10,0.6)),dissolve(b,0.12,6,3,(40,20,10,0.7))]
    return fr

def gnome():
    b=parse(GNOME,GPAL); K=GPAL['K']+(255,); S=GPAL['S']+(255,)
    feet=lambda x,y,c: y>=14
    fr=[b, b, shift(b,0,0), recolor(b,lambda x,y,c:c==K,lambda c:S)]  # 대기: 깜빡임
    fr[1]=sub(b,lambda x,y,c: y<=6,0,1) if False else b
    fr[2]=sub(sub(b,lambda x,y,c: y<=5,0,1),lambda x,y,c:False)        # 숨 쉬듯 모자가 내려앉음
    for i in range(4):                                               # 이동: 뒤뚱뒤뚱
        f=sub(b,lambda x,y,c: y>=14 and x<8,0,-1 if i%2==0 else 0)
        f=sub(f,lambda x,y,c: y>=14 and x>=8,0,-1 if i%2==1 else 0)
        fr.append(shift(f,(1 if i%2 else -1)*0,0))
    fr+= [shift(b,1,0),sub(shift(b,2,0),lambda x,y,c: y<=6,1,1),shift(b,1,0)]   # 공격: 모자로 박치기
    fr+= [dissolve(b,0.8,7,1),dissolve(b,0.5,8,3,(90,70,50,0.3)),dissolve(b,0.2,9,5,(80,60,40,0.5))]
    return fr

def sylph():
    b=parse(SYLPH,YPAL,{'w':190})
    wing=lambda x,y,c: x<=7 and c[:3] in (YPAL['w'],YPAL['T']) and not (x>=7 and y>=6)
    up=sub(b,wing,0,-1); down=sub(b,wing,0,1)
    fr=[shift(b,0,0),shift(up,0,-1),shift(b,0,-1),shift(down,0,0)]
    fr+=[shift(up,1,-1),shift(down,1,0),shift(up,1,-1),shift(down,1,0)]
    W=YPAL['w']+(255,)
    fr+= [shift(up,1,0),add(shift(down,2,0),{(15,4):W,(14,5):W,(15,6):W}),shift(b,1,0)]
    fr+= [dissolve(b,0.7,10,0,(230,255,245,0.3)),shift(dissolve(b,0.4,11,0,(240,255,250,0.5)),0,-1),shift(dissolve(b,0.12,12,0,(250,255,252,0.7)),0,-2)]
    return fr

rows=[undine(),salamander(),gnome(),sylph()]
sheet=Image.new('RGBA',(14*16,4*16),(0,0,0,0))
for r,frs in enumerate(rows):
    assert len(frs)==14,(r,len(frs))
    for i,f in enumerate(frs):
        sheet.paste(draw(f),(i*16,r*16))
sheet.save('/home/claude/work/sub/greater_spirits.png')
S=6
pv=Image.new('RGBA',(14*16*S,4*16*S),(45,45,50,255))
big=sheet.resize((14*16*S,4*16*S),Image.NEAREST); pv.paste(big,(0,0),big)
pv.save('/home/claude/work/sub/sheet_pv.png')
