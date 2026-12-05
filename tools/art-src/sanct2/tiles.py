from art import *
import colorsys
SRC='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
city=Image.open(SRC+'tiles_city.png').convert('RGBA')
out=city.copy()
def tile(im,i): return im.crop(((i%16)*16,(i//16)*16,(i%16)*16+16,(i//16)*16+16))
def paste(i,t): out.paste(t,((i%16)*16,(i//16)*16))

S=RAMPS['stone']; Gd=RAMPS['gold']; T=RAMPS['teal']; M=RAMPS['moss']; D=RAMPS['dstone']
# 바닥: 따뜻한 회갈색 판석
F=[(30,27,24),(50,45,39),(66,60,51),(80,73,62),(94,86,73),(110,101,85)]
BRZ=[(18,34,30),(28,52,46),(40,76,64),(58,104,86),(86,138,112),(128,176,146)]

def lum(c): return 0.3*c[0]+0.59*c[1]+0.11*c[2]

# ---------- 바닥 판석 ----------
def flagstone(seed, hsplit, vsplits, deco=False):
    r=random.Random(seed)
    im=Image.new('RGBA',(16,16))
    # 블록 id
    def block(x,y):
        row=0
        for i,h in enumerate(hsplit):
            if y>h: row=i+1
        vs=vsplits[row]; col=0
        for i,v in enumerate(vs):
            if x>v: col=i+1
        return (row,col)
    grout=set()
    for y in range(16):
        for x in range(16):
            if y in hsplit or x in vsplits[block(x,y)[0]]: grout.add((x,y))
    tone={}
    for y in range(16):
        for x in range(16):
            b=block(x,y)
            if b not in tone: tone[b]=r.choice((2,3,3,3,4))
    for y in range(16):
        for x in range(16):
            if (x,y) in grout:
                c=F[0] if r.random()<0.8 else F[1]
            else:
                t=tone[block(x,y)]
                if (x,y-1) in grout or y==0 and 15 in hsplit: t+=1
                if (x,y+1) in grout: t-=1
                if (x+1,y) in grout: t-=0 if r.random()<0.5 else 1
                if r.random()<0.10: t+=r.choice((-1,1))
                c=F[max(1,min(5,t))]
            im.putpixel((x,y),c+(255,))
    # 금
    for _ in range(1):
        x,y=r.randint(2,13),r.randint(2,13)
        for i in range(3):
            if (x,y) not in grout: im.putpixel((x,y),F[1]+(255,))
            x+=r.choice((-1,0,1)); y+=1
            if y>15: break
    # 줄눈 이끼
    for (x,y) in grout:
        if r.random()<0.10: im.putpixel((x,y),M[r.choice((0,1))]+(255,))
    if deco:
        # 이끼 덩어리 + 희미한 룬 새김
        cx,cy=r.randint(4,10),r.randint(4,10)
        for (x,y) in ell(cx,cy,2.6,1.8):
            if 0<=x<16 and 0<=y<16 and r.random()<0.85:
                im.putpixel((x,y),M[r.choice((1,1,2,2,3))]+(255,))
        for (x,y) in ((cx+4,cy+3),(cx+5,cy+3),(cx-3,cy+3)):
            if 0<=x<16 and 0<=y<16: im.putpixel((x,y),F[5]+(255,))
        for (x,y) in ((cx+4,cy+4),(cx+5,cy+4),(cx-3,cy+4)):
            if 0<=x<16 and 0<=y<16: im.putpixel((x,y),F[0]+(255,))
    return im

floor0=flagstone(1,[7,15],[[8],[3,12],[8]])
floor6=flagstone(2,[5,15],[[5,12],[9],[5,12]])
floor12=flagstone(3,[9,15],[[2,10],[6,14],[2,10]])
paste(0,floor0); paste(6,floor6); paste(12,floor12)
paste(1,flagstone(1,[7,15],[[8],[3,12],[8]],deco=True))
paste(7,flagstone(2,[5,15],[[5,12],[9],[5,12]],deco=True))

# ---------- 특수 바닥: 청록 모자이크 + 금 격자 ----------
def mosaic(alt=False):
    im=Image.new('RGBA',(16,16))
    base=[(22,46,44),(30,62,58),(40,82,76),(56,110,100)]
    r=random.Random(7 if alt else 8)
    for y in range(16):
        for x in range(16):
            if x==0 or y==0: c=Gd[1] if (x+y)%4 else Gd[2]
            elif x==15 or y==15: c=F[1]
            else:
                d=abs(x-7.5)+abs(y-7.5)
                if 5.5<d<6.6: c=Gd[2] if (x+y)%2 else Gd[1]
                elif d<=2.0: c=T[2] if d<1.2 else T[1]
                elif 3.0<d<4.2: c=base[3] if (x*3+y)%5 else base[2]
                else: c=base[1] if (x+y)%2 else base[2]
                if r.random()<0.07: c=F[2]   # 닳아서 빠진 조각
            im.putpixel((x,y),c+(255,))
    im.putpixel((7,7),T[3]+(255,)); im.putpixel((8,8),T[3]+(255,))
    if alt:
        for (x,y) in ((3,12),(4,12),(12,3),(12,4)): im.putpixel((x,y),M[2]+(255,))
    return im
paste(4,mosaic()); paste(10,mosaic(True))

# ---------- 일반 재색칠 ----------
oldfloor=tile(city,0)
def is_slate(c):
    r,g,b=c[:3]
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
    return 0.53<h<0.70 and s>0.12 and v<0.40
def ramp_by_lum(ramp, c, lo=40, hi=230):
    t=(lum(c)-lo)/(hi-lo); t=max(0,min(0.999,t))
    return ramp[int(t*len(ramp))]
def recolor_px(c, x, y, mode='generic'):
    r,g,b,a=c
    if a==0: return c
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); hd=h*360
    if is_slate(c):
        # 원래 바닥 대비 밝기 비율을 새 바닥에 적용
        ref=oldfloor.getpixel((x,y)); nf=floor0.getpixel((x,y))
        k=lum(c)/max(1,lum(ref)); k=min(1.3,k)
        return (int(nf[0]*k),int(nf[1]*k),int(nf[2]*k),a)
    if v<0.13: return c
    if mode=='floorish':
        return ramp_by_lum(F,c,20,200)+(a,)
    if 70<=hd<=170 and s>0.2:
        return ramp_by_lum(M,c,30,200)+(a,)
    if 160<hd<=200 and s>0.2:
        return ramp_by_lum(T,c,40,230)+(a,)
    if s<0.12 and v>0.85:
        return (238,230,188,a)          # 흰 꽃 → 연한 금빛
    if 20<=hd<=65 and s>0.55 and v>0.55:
        return ramp_by_lum(Gd,c,90,240)+(a,)   # 등불·금속 → 금
    if (hd<=50 or hd>=340) and s>=0.30 and v<0.62:
        return ramp_by_lum(BRZ,c,25,150)+(a,)  # 나무 → 녹청 청동
    if (hd<=60 or hd>=300) and s<0.45:
        return ramp_by_lum(S,c,60,215)+(a,)     # 베이지 돌 → 이끼 낀 회녹 돌
    if 200<hd<300:
        return ramp_by_lum(S,c,40,215)+(a,)
    return ramp_by_lum(S,c,40,215)+(a,)

done=set([0,1,4,6,7,10,12])
SHELF=set([50,54]+list(range(92,96))+list(range(108,112))+list(range(176,192))+list(range(200,204)))
TAB=[(70,72,62),(104,106,90),(138,138,116),(170,168,140)]
def shelf_px(c):
    r,g,b,a=c
    if a==0: return c
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); hd=h*360
    if v<0.13: return c
    if (hd<=50 or hd>=340) and s>=0.30 and v<0.62:
        return ramp_by_lum(D,c,25,150)+(a,)     # 선반 나무 → 어두운 돌
    if (hd<=60 or hd>=300) and s<0.45:
        return ramp_by_lum(S,c,60,215)+(a,)
    # 책 → 돌 서판 (가끔 금·청록 글자)
    k=(r*7+g*3+b)%11
    if k==0: return Gd[2]+(a,)
    if k==1: return T[1]+(a,)
    return ramp_by_lum(TAB,c,30,200)+(a,)
for i in range(256):
    if i in done: continue
    t=tile(city,i)
    mode='floorish' if 32<=i<=47 or 24<=i<=28 else 'generic'
    for y in range(16):
        for x in range(16):
            px_=t.getpixel((x,y))
            t.putpixel((x,y),shelf_px(px_) if i in SHELF else recolor_px(px_,x,y,mode))
    paste(i,t)

# ---------- 벽 앞면: 이끼와 금 ----------
WALL_FACES=list(range(80,92))+list(range(96,108))+[48,52]
def wall_moss(i,seed):
    t=tile(out,i); r=random.Random(seed)
    for x in range(16):
        # 위쪽 테두리 근처 이끼
        for y in range(0,6):
            c=t.getpixel((x,y))
            if c[3]==0 or lum(c)<30: continue
            above=t.getpixel((x,y-1)) if y>0 else (0,0,0,0)
            if (y==0 or above[3]==0 or lum(above)<30 or y in (3,4)) and r.random()<0.45:
                t.putpixel((x,y),M[r.choice((1,2,2,3))]+(255,))
                yy=y+1
                while yy<16 and r.random()<0.45:
                    cc=t.getpixel((x,yy))
                    if cc[3]==0 or lum(cc)<30: break
                    t.putpixel((x,yy),M[r.choice((0,1))]+(255,)); yy+=1
    # 잔금
    for _ in range(r.randint(0,2)):
        x,y=r.randint(1,14),r.randint(6,12)
        for k in range(r.randint(2,4)):
            if not (0<=x<16 and 0<=y<16): break
            c=t.getpixel((x,y))
            if c[3] and lum(c)>30: t.putpixel((x,y),S[1]+(255,))
            x+=r.choice((-1,0,1)); y+=1
            if y>15: break
    paste(i,t)
for k,i in enumerate(WALL_FACES): wall_moss(i,100+k)
# 벽 윗면 테두리 (내부 벽, 처마)에 가끔 이끼
for i in list(range(144,192))+list(range(192,204)):
    t=tile(out,i); r=random.Random(i)
    for y in range(16):
        for x in range(16):
            c=t.getpixel((x,y))
            if c[3] and lum(c)>90 and r.random()<0.07:
                t.putpixel((x,y),M[r.choice((1,2))]+(255,))
    paste(i,t)

# ---------- 룬이 새겨진 벽 (WALL_DECO) ----------
GLYPHS=[
 ["..#..",
  ".#.#.",
  "#.#.#",
  "..#..",
  ".#.#.",
  "#...#"],
 ["#####",
  "..#..",
  ".###.",
  "#.#.#",
  "..#..",
  ".#.#."],
]
def rune_wall(dst, src, gi, y0):
    t=tile(out,src).copy()
    g=GLYPHS[gi]; x0=5
    for yy,row in enumerate(g):
        for xx,ch in enumerate(row):
            if ch=='#':
                t.putpixel((x0+xx,y0+yy),T[2]+(255,))
                for dx,dy in ((1,1),):
                    px,py=x0+xx+dx,y0+yy+dy
                    if 0<=px<16 and 0<=py<16 and not (0<=xx+dx<5 and 0<=yy+dy<6 and g[yy+dy][xx+dx]=='#'):
                        t.putpixel((px,py),D[0]+(255,))
    # 위쪽 빛 번짐
    for xx in range(5):
        px=x0+xx; py=y0-1
        if g[0][xx]=='#': t.putpixel((px,py),T[0]+(255,))
    paste(dst,t)
for k,(d,s) in enumerate(((84,80),(85,81),(86,82),(87,83),(100,96),(101,97),(102,98),(103,99))):
    rune_wall(d,s,k%2,7)
rune_wall(49,48,0,5); rune_wall(53,52,1,5)
# 처마 deco (196-199)는 일반 처마와 같게
for d,s in ((196,192),(197,193),(198,194),(199,195)): paste(d,tile(out,s))

# ---------- 석상: 칼을 짚은 두건 쓴 수호상 (16x24) ----------
def guardian(sp=False):
    c=Canvas(16,26)
    # 받침
    base=rect(2,22,13,25); c.part(base,'stone',3,seed=1)
    for x in range(2,14): c.put(x,22,Gd[2] if sp and x%2 else S[4])
    if sp:
        for x in range(3,13): c.put(x,24,Gd[1])
    # 다리 + 로브 자락
    robe=poly([(4,12),(12,12),(13,22),(3,22)])
    c.part(robe,'stone',4,rough=0.1,seed=2)
    for y in range(15,22): c.put(8,y,S[2])
    for y in range(16,22,2): c.put(5,y,S[3]); c.put(11,y,S[3])
    # 몸통
    body=poly([(3.5,7),(12.5,7),(11.5,13),(4.5,13)])
    c.part(body,'stone',4,rough=0.1,seed=3)
    # 어깨갑
    for (cx,sd) in ((4,4),(12,5)):
        pl=ell(cx,7.5,2.0,1.5); c.part(pl,'stone',5 if cx==4 else 4,seed=sd)
    # 투구 머리
    head=ell(8,4,2.6,2.8)|rect(6,4,10,6); c.part(head,'stone',4,seed=6)
    for x in range(6,11): c.put(x,4,D[0])
    c.put(7,4,T[2] if sp else D[1]); c.put(9,4,T[2] if sp else D[1])
    crest=line(6,1,10,1)|{(8,0)}; c.part(crest,'gold' if sp else 'stone',3 if sp else 5,sep=False)
    # 두 손으로 짚은 칼 (끝이 받침에 닿음)
    for y in range(13,22): c.put(8,y,RAMPS['blade'][2] if y%3 else RAMPS['blade'][3])
    c.put(7,14,RAMPS['blade'][1]); 
    for x in range(6,11): c.put(x,12,Gd[2] if sp else Gd[1])
    c.put(8,10,Gd[3]); c.put(8,11,Gd[2])
    hands=rect(7,10,9,11); c.part(hands,'stone',5,seed=7,sep=False)
    c.put(8,9,Gd[3] if sp else Gd[2])
    moss(c,head|body|robe,seed=8 if sp else 9,amount=0.5)
    cracks(c,robe,seed=10,n=1)
    return c.img()

def obelisk():
    c=Canvas(16,26)
    base=rect(3,22,12,25); c.part(base,'stone',3,seed=11)
    for x in range(3,13): c.put(x,22,S[4])
    step=rect(4,20,11,21); c.part(step,'stone',2,seed=12)
    shaft=poly([(5,5),(11,5),(11.6,20),(4.4,20)])
    c.part(shaft,'stone',3,rough=0.1,seed=13)
    cap=poly([(8,0),(11.5,5.5),(4.5,5.5)]); c.part(cap,'gold',2,seed=14,sep=False)
    c.put(8,1,Gd[4]); c.put(7,2,Gd[3])
    # 세로 룬 줄
    for y in range(7,19):
        if y%3!=0: c.put(8,y,T[2] if y%3==1 else T[1])
        if y%3==0: c.put(7,y,T[1]); c.put(9,y,T[1])
    moss(c,shaft|base,seed=15,amount=0.5)
    cracks(c,shaft,seed=16,n=1)
    return c.img()

def brazier():
    c=Canvas(16,22)
    base=rect(4,19,11,21); c.part(base,'stone',3,seed=21)
    col=rect(6,12,9,18); c.part(col,'stone',3,seed=22)
    for x in range(6,10): c.put(x,15,Gd[1])
    bowl=poly([(2.5,8),(13.5,8),(11.5,12.5),(4.5,12.5)]); c.part(bowl,'stone',4,seed=23)
    for x in range(3,13): c.put(x,8,Gd[2] if x%2 else Gd[3])
    # 청록 불꽃 (고정)
    fl=[(7,3),(8,2),(8,3),(6,5),(7,4),(8,4),(9,4),(9,5),(5,6),(6,6),(7,5),(8,5),(10,6),(6,7),(7,6),(8,6),(9,6),(7,7),(8,7),(9,7),(10,7),(5,7)]
    for (x,y) in fl:
        c.put(x,y,T[3] if (x,y) in ((8,5),(7,6),(8,6),(8,4)) else (T[2] if y>3 else T[1]))
    moss(c,base|col,seed=24,amount=0.4,drip=False)
    return c.img()

def place_tall(img, raised_id, over_id, flat_id, flat_img=None, bg=None):
    """img: 16xH 그림 (아래가 칸 바닥). 아래 16px → raised(바닥 위), 그 위 → overhang 칸 아래쪽"""
    H=img.height
    lower=img.crop((0,H-16,16,H)); upper=img.crop((0,max(0,H-32),16,H-16))
    bgt=(bg or floor0).copy(); bgt.alpha_composite(lower); paste(raised_id,bgt)
    ov=Image.new('RGBA',(16,16)); ov.alpha_composite(upper,(0,16-upper.height)); paste(over_id,ov)
    if flat_id is not None:
        f=(bg or floor0).copy()
        fi=flat_img or img.resize((16*14//H if False else 12, 14),Image.NEAREST)
        f.alpha_composite(fi,((16-fi.width)//2,16-fi.height)); paste(flat_id,f)

g=guardian(); gsp=guardian(True); ob=obelisk(); br=brazier()
place_tall(g,128,240,72,flat_img=g.resize((11,16),Image.NEAREST))
place_tall(gsp,129,241,73,flat_img=gsp.resize((11,16),Image.NEAREST))
place_tall(ob,130,242,74,flat_img=ob.resize((10,15),Image.NEAREST))
place_tall(br,131,243,75,flat_img=br.resize((12,15),Image.NEAREST))

# ---------- 받침대: 금 테 두른 제단석 ----------
def pedestal():
    im=floor0.copy(); c=Canvas(16,16)
    side=ell(8,11.5,5.6,2.6)|rect(2.4,7,13.6,11); c.part(side,'stone',2,seed=32)
    top=ell(8,7,5.6,3.4); c.part(top,'stone',4,seed=31)
    ring={p for p in top if ((p[0]-8)/4.4)**2+((p[1]-7)/2.4)**2>1.0}
    for p in ring: c.put(p[0],p[1],Gd[2] if p[1]<7 else Gd[1])
    c.put(7,7,T[2]); c.put(8,7,T[3]); c.put(9,7,T[2]); c.put(8,6,T[1]); c.put(8,8,T[1])
    for x in range(4,13,4): c.put(x,12,Gd[1])
    moss(c,side,seed=33,amount=0.15,drip=False)
    im.alpha_composite(c.img()); return im
paste(20,pedestal())

out.save('tiles_sanctuary.png')

# ---------- 물: 맑은 청록 웅덩이 ----------
w=Image.open(SRC+'water3.png').convert('RGBA'); px=w.load()
for y in range(w.height):
    for x in range(w.width):
        r_,g_,b_,a=px[x,y]
        l=lum((r_,g_,b_))
        px[x,y]=ramp_by_lum([(24,74,78),(32,100,102),(46,128,124),(72,164,152),(122,208,190),(198,244,230)],(r_,g_,b_),20,200)+(a,)
w.save('water_sanctuary.png')

# 미리보기
pv=Image.new('RGBA',(256*3+12,256*3),(40,40,40,255))
pv.alpha_composite(out.resize((768,768),Image.NEAREST))
pv.save('tiles_prev.png')
