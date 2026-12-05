# 놀 제국 타일 시트: 동굴 타일을 따뜻한 흙빛으로 바꾸고, 천막·방책·토템·모닥불·고철 더미·부족 깃발을 새로 그림
from PIL import Image
import math, random
ENV='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
src=Image.open(ENV+'tiles_caves.png').convert('RGBA')
sheet=src.copy()
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
OUT=hx('20140c')

# 1) 전체를 따뜻한 흙빛으로
px=sheet.load()
for y in range(256):
    for x in range(256):
        r,g,b,a=px[x,y]
        if a==0: continue
        if (r,g,b) in ((255,212,0),(204,136,0),(153,64,0),(255,255,255)): continue  # 금맥은 나중에 바꿈
        px[x,y]=(min(255,int(r*1.16+4)),min(255,int(g*0.95)),min(255,int(b*0.74)),a)

def tile(tx,ty): return sheet.crop(((tx-1)*16,(ty-1)*16,tx*16,ty*16))
def put(img,tx,ty): sheet.paste(img,((tx-1)*16,(ty-1)*16))
FLOOR=tile(1,1)

class Cv:
    """가상 캔버스 16 x h. outline()으로 바깥 테두리"""
    def __init__(s,h): s.h=h; s.im=Image.new('RGBA',(16,h),(0,0,0,0)); s.p=s.im.load()
    def set(s,x,y,c):
        x=int(round(x)); y=int(round(y))
        if 0<=x<16 and 0<=y<s.h: s.p[x,y]=hx(c) if isinstance(c,str) else c
    def get(s,x,y): return s.p[x,y]
    def hline(s,x0,x1,y,c):
        for x in range(int(x0),int(x1)+1): s.set(x,y,c)
    def vline(s,x,y0,y1,c):
        for y in range(int(y0),int(y1)+1): s.set(x,y,c)
    def rect(s,x0,y0,x1,y1,c):
        for y in range(y0,y1+1): s.hline(x0,x1,y,c)
    def ell(s,cx,cy,rx,ry,c):
        for x in range(16):
            for y in range(s.h):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: s.set(x,y,c)
    def outline(s):
        o=Image.new('RGBA',(16,s.h),(0,0,0,0)); q=o.load(); p=s.p
        for x in range(16):
            for y in range(s.h):
                if p[x,y][3]==0:
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        xx,yy=x+dx,y+dy
                        if 0<=xx<16 and 0<=yy<s.h and p[xx,yy][3]>0 and p[xx,yy]!=OUT:
                            q[x,y]=OUT; break
        o.alpha_composite(s.im); return o

def install(drawfn, flat_xy, raised_xy, over_xy, **kw):
    """drawfn(cv, top, base) 로 물체를 그림. 세워 그린 것은 16x23(위 7줄은 윗칸으로 넘어감), 납작한 것은 16x16"""
    # 세워 그린 모습
    cv=Cv(23); drawfn(cv, **kw, mode='raised'); obj=cv.outline()
    raised=FLOOR.copy(); raised.alpha_composite(obj.crop((0,7,16,23)),(0,0))
    over=Image.new('RGBA',(16,16),(0,0,0,0)); over.alpha_composite(obj.crop((0,0,16,7)),(0,9))
    put(raised,*raised_xy); put(over,*over_xy)
    # 납작한 모습
    cv=Cv(16); drawfn(cv, **kw, mode='flat'); obj=cv.outline()
    flat=FLOOR.copy(); flat.alpha_composite(obj,(0,0)); put(flat,*flat_xy)

# ── 천막 (긴 풀) ──
HIDE_L,HIDE,HIDE_D,HIDE_DD='#b89a6a','#9c7c50','#76583a','#523a24'
RED,RED_L,RED_D='#7a1424','#942030','#5a0713'
POLE='#5a3818'
def tent(cv, mode, alt=False, torn=False):
    if mode=='raised': top,base=4,20
    else:              top,base=2,13
    if torn:
        # 무너진 천막: 낮게 깔린 가죽 더미와 부러진 장대
        t=base-5
        for y in range(t,base+1):
            hw=int(2+ (y-t)*1.3); cx=8
            cv.hline(cx-hw,cx+hw-1,y,HIDE if y%2 else HIDE_D)
        cv.hline(4,11,t,HIDE_L); cv.set(3,base,HIDE_DD); cv.set(12,base,HIDE_DD)
        cv.set(11,t-1,POLE); cv.set(12,t-2,POLE); cv.set(10,t+1,RED)
        return
    cx=7.5 if not alt else 8.5
    for y in range(top,base+1):
        f=(y-top)/(base-top)
        hw=0.6+f*6.6
        x0=int(round(cx-hw)); x1=int(round(cx+hw))
        for x in range(x0,x1+1):
            c = HIDE_L if x<cx-hw*0.35 else (HIDE if x<cx+hw*0.3 else HIDE_D)
            cv.set(x,y,c)
    # 붉은 부족 띠
    by=top+int((base-top)*0.55)
    f=(by-top)/(base-top); hw=0.6+f*6.6
    cv.hline(int(round(cx-hw)),int(round(cx+hw)),by,RED); cv.set(int(cx-hw*0.5),by,RED_L)
    # 솔기
    for k in (-0.5,0.5):
        for y in range(top+2,base-1):
            f=(y-top)/(base-top); hw=0.6+f*6.6
            if y%2==0: cv.set(cx+k*hw*1.1,y,HIDE_DD if k>0 else HIDE_D)
    # 입구 (가운데 아래 어두운 삼각형)
    dh=5 if mode=='raised' else 4
    for i in range(dh):
        y=base-dh+1+i; w=i//2
        cv.hline(int(cx)-w,int(cx)+w+ (1 if alt else 0),y,'#2c1a0c')
    cv.set(int(cx)-(dh//2)-1,base,HIDE_L)
    # 장대 끝과 작은 깃발
    cv.vline(int(cx),top-2,top,POLE)
    cv.set(int(cx)+1,top-2,RED); cv.set(int(cx)+2,top-2,RED_L); cv.set(int(cx)+1,top-1,RED_D)

# ── 나무 방책 ──
LOG_L,LOG,LOG_D,LOG_S='#8e6640','#6a4628','#4a2e18','#2e1c0e'
ROPE='#9c8458'
def palisade(cv, mode):
    if mode=='raised': base=18; tops=[3,1,4,2,3,1]
    else:              base=13; tops=[2,1,3,1,2,1]
    xs=[0,3,6,9,12,15]
    for i,x0 in enumerate(xs):
        t=tops[i]
        for x in range(x0,min(16,x0+3)):
            for y in range(t+1,base+1):
                c=LOG_L if x==x0 else (LOG if x==x0+1 else LOG_D)
                cv.set(x,y,c)
        # 뾰족한 끝
        if x0+1<16: cv.set(x0+1,t,LOG_L)
        if x0<16: cv.set(x0,t+1,LOG_L)
        if x0+2<16: cv.set(x0+2,t+1,LOG)
    # 통나무 사이 틈
    for x0 in xs[1:]:
        for y in range(5,base+1,3): cv.set(x0-1 if x0-1>=0 else 0,y,LOG_S)
    # 밧줄 두 줄
    for ry in ((base-9,base-3) if mode=='raised' else (base-7,base-3)):
        cv.hline(0,15,ry,ROPE)
        for x in range(1,16,3): cv.set(x,ry+1,'#7a6640')
    # 아래 그림자
    cv.hline(0,15,base,LOG_S)

# ── 놀 토템 (석상) ──
BONE_L,BONE,BONE_D='#efe9d1','#cfbdae','#937171'
def totem(cv, mode):
    if mode=='raised': top,base=1,16
    else:              top,base=1,13
    cv.vline(7,top+2,base,POLE); cv.vline(8,top+2,base,'#7a4e22')
    # 받침돌
    cv.rect(5,base-1,10,base,'#8a8076'); cv.hline(5,10,base-1,'#a89e92')
    # 해골 셋
    n=3 if mode=='raised' else 2
    step=(base-top-4)//n
    for k in range(n):
        y=top+k*step
        cv.rect(6,y,9,y+2,BONE); cv.hline(6,9,y,BONE_L)
        cv.set(6,y+1,'#20140c'); cv.set(9,y+1,'#20140c') if k%2 else cv.set(8,y+1,'#20140c')
        cv.set(7,y+1,'#20140c') if k%2==0 else None
        cv.hline(7,8,y+3,BONE_D)
    # 깃털
    cv.set(5,top+1,RED); cv.set(4,top,RED_L); cv.set(10,top+1,'#f0e8d0'); cv.set(11,top,'#c8c0a8')

# ── 모닥불 (특수 석상) ──
STONE_L,STONE,STONE_D='#a99c8c','#7f7468','#544b42'
FIRE_Y,FIRE_O,FIRE_R='#ffe36a','#ff9a2e','#d8462a'
def brazier(cv, mode):
    if mode=='raised': base=16; ft=3
    else:              base=13; ft=2
    # 둘러 놓은 돌
    for x,dy in ((3,0),(5,-1),(7,-1),(9,-1),(11,0),(12,1),(2,1)):
        cv.rect(x,base-3+dy,x+1,base-2+dy,STONE); cv.set(x,base-3+dy,STONE_L)
    cv.hline(3,12,base-1,STONE_D); cv.hline(4,11,base,STONE_D)
    # 장작
    cv.hline(5,10,base-3,'#6a4020'); cv.set(4,base-4,'#8c5a2c'); cv.set(11,base-4,'#8c5a2c')
    # 불꽃
    for y in range(ft,base-3):
        f=(y-ft)/max(1,(base-4-ft))
        hw=0.5+f*2.8
        for x in range(int(round(7.5-hw)),int(round(7.5+hw))+1):
            d=abs(x-7.5)/max(0.6,hw)
            c=FIRE_Y if d<0.35 and f>0.3 else (FIRE_O if d<0.75 else FIRE_R)
            cv.set(x,y,c)
    cv.set(9,ft+2,FIRE_O); cv.set(10,ft+3,FIRE_R); cv.set(5,ft+3,FIRE_O)

# ── 고철 더미 ──
MY_L,MY,MY_D='#c8a830','#a48600','#6a4a00'
MG_L,MG,MG_D='#7f7a7d','#615b5d','#3f3a3c'
def scrap(cv, mode, alt=False):
    if mode=='raised': top,base=5,17
    else:              top,base=3,13
    rnd=random.Random(7 if alt else 3)
    inside=lambda x,y: top<=y<=base and abs(x-7.5) <= 2+(y-top)/(base-top)*5.5
    # 바탕 (어두운 틈)
    for y in range(top,base+1):
        for x in range(16):
            if inside(x,y): cv.set(x,y,MG_D if alt else '#5a4220')
    # 판때기 조각들 (아래부터 위로 쌓음)
    for k in range(14):
        w=rnd.randint(2,4); h=rnd.randint(1,2)
        y=rnd.randint(top+1,base-1); x=rnd.randint(1,14-w)
        if alt: cols=[(MG_L,MG),(MG,MG_D),(MY,MY_D)][rnd.randint(0,2) if k%4 else 2]
        else:   cols=[(MY_L,MY),(MY,MY_D),(MG_L,MG)][rnd.randint(0,2) if k%3 else 0]
        for yy in range(y,y+h+1):
            for xx in range(x,x+w+1):
                if inside(xx,yy): cv.set(xx,yy,cols[0] if yy==y else cols[1])
        if inside(x+w//2,y) and k%3==0: cv.set(x+w//2,y,'#2a2018')   # 리벳 구멍
    if not alt:
        # 꼭대기에 부서진 DM 머리 (붉은 눈)
        cv.rect(6,top-2,9,top,MY); cv.hline(6,9,top-2,MY_L); cv.set(7,top-1,'#ff3a2a'); cv.set(8,top-1,'#b01a10')
    else:
        # 부러진 드릴
        cv.set(10,top-2,'#e4e6ee'); cv.set(11,top-3,'#9aa0aa'); cv.set(9,top-1,'#5a606a'); cv.set(10,top-1,'#9aa0aa')
    # 톱니
    gx,gy=(11,base-3) if not alt else (4,base-4)
    cv.ell(gx,gy,1.8,1.8,MG); cv.set(gx,gy,MG_D); cv.set(gx-2,gy,MG); cv.set(gx+2,gy,MG); cv.set(gx,gy-2,MG); cv.set(gx,gy+2,MG)

#천막은 광산 바위(채굴 층 전용) 칸 세 곳에. 긴 풀·짓밟힌 풀은 원작 동굴 그대로 둠
install(lambda cv,mode: tent(cv,mode), (13,5),(5,9),(5,16))
install(lambda cv,mode: tent(cv,mode,alt=True), (14,5),(6,9),(6,16))
install(lambda cv,mode: tent(cv,mode), (15,5),(7,9),(7,16))
for t in [(3,5),(4,5),(6,5),(7,5),(11,8),(12,8),(14,8),(15,8),(11,15),(12,15),(14,15),(15,15),(3,1),(9,1)]:
    pass  #전체 색 바꿈만 적용된 상태로 둠 (바닥색과 맞춤)
install(lambda cv,mode: palisade(cv,mode), (2,5),(10,8),(10,15))
install(lambda cv,mode: totem(cv,mode), (9,5),(1,9),(1,16))
install(lambda cv,mode: brazier(cv,mode), (10,5),(2,9),(2,16))
install(lambda cv,mode: scrap(cv,mode), (11,5),(3,9),(3,16))
install(lambda cv,mode: scrap(cv,mode,alt=True), (12,5),(4,9),(4,16))

# 2) 바닥: 이끼 → 짚, 금속판 → 나무 발판, 조약돌 → 뼛조각 섞임
def recolor_tile(tx,ty,m):
    t=tile(tx,ty); p=t.load()
    for y in range(16):
        for x in range(16):
            c=p[x,y]
            if c[3] and c[:3] in m: p[x,y]=m[c[:3]]+(c[3],)
    put(t,tx,ty)
def warm(c): return (min(255,int(c[0]*1.16+4)),min(255,int(c[1]*0.95)),min(255,int(c[2]*0.74)))
straw={warm((0x4f,0x4e,0x27)):(0x8e,0x6c,0x2c), warm((0x7d,0x8c,0x43)):(0xc9,0xa2,0x4c)}
#(풀은 원작 그대로)

def planks(tx,ty,alt=False):
    t=Image.new('RGBA',(16,16)); p=t.load()
    rnd=random.Random(tx*31+ty)
    for y in range(16):
        row=y//4
        for x in range(16):
            seam = (y%4==3) or ((x+row*5+(3 if alt else 0))%16==0)
            if seam: c=(0x3a,0x24,0x12)
            else:
                base=[(0x7a,0x4e,0x28),(0x86,0x58,0x2e),(0x70,0x46,0x22),(0x80,0x52,0x2a)][row]
                n=rnd.randint(-6,6); c=(base[0]+n,base[1]+n,base[2]+n//2)
            p[x,y]=c+(255,)
    p[3,1]=(0x50,0x30,0x14,255); p[11,9]=(0x50,0x30,0x14,255)
    put(t,tx,ty)
planks(5,1); planks(11,1,True)

# 3) 벽 장식: 금맥 → 붉은 부족 깃발과 해골
ORE=[(255,212,0),(204,136,0),(153,64,0),(255,255,255)]
def bannerize(tx,ty):
    t=tile(tx,ty); p=t.load()
    ore=lambda c: c[3] and (c[:3] in ORE or (c[0]>140 and c[2]<70 and c[0]-c[2]>100))
    pts=[(x,y) for y in range(16) for x in range(16) if ore(p[x,y])]
    if not pts: return
    xs=[x for x,_ in pts]; ys=[y for _,y in pts]
    cx=int(round(sum(xs)/len(xs))); cy=int(round(sum(ys)/len(ys)))
    # 금맥 자리를 둘레 바위색으로 메움 (안쪽까지 될 때까지 반복)
    left=set(pts)
    for _ in range(20):
        if not left: break
        nxt=set()
        for (x,y) in left:
            nb=[p[x+dx,y+dy] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<16 and 0<=y+dy<16 and (x+dx,y+dy) not in left and p[x+dx,y+dy][3]]
            if nb: p[x,y]=nb[0]
            else: nxt.add((x,y))
        left=nxt
    # 깃발: 가로대, 붉은 천 4x6(아래 갈라짐), 가운데 해골
    top=max(1,min(cy-3,16-8))
    for x in range(cx-2,cx+3):
        if 0<=x<16: p[x,top-1]=hx('#4a2c12')
    for y in range(top,top+6):
        for x in range(cx-1,cx+3):
            if 0<=x<16 and y<16:
                if y==top+5 and x in (cx,cx+1): continue
                p[x,y]=hx('#d84a3a') if x==cx-1 else (hx('#7a1c16') if x==cx+2 else hx('#b8302a'))
    for (x,y,c) in ((cx,top+2,'#f0e8d0'),(cx+1,top+2,'#f0e8d0'),(cx,top+3,'#9c8f70'),(cx+1,top+3,'#d2c6a6')):
        if 0<=x<16 and y<16: p[x,y]=hx(c)
    put(t,tx,ty)
for t in [(2,4),(6,4)]+[(x,6) for x in range(1,17)]+[(x,7) for x in range(1,17)]:
    bannerize(*t)

sheet.save(ENV+'tiles_gnoll_empire.png')
print('saved')
