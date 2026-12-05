# 놀 대족장 투기장 장식 그림 (gnoll_arena.png)
from PIL import Image
import math, random

# 팔레트 (놀 제국 그림들과 같은 색)
# 원작 녹픽던 동굴·드워프 도시 그림에서 뽑은 차분한 팔레트 (채도 낮고 어둡게, 검은 테두리 대신 같은 색의 어두운 단계)
OUT='#24160e'; OUT2='#2a180c'
WD0='#2a180e'; WD1='#3a2414'; WD2='#563820'; WD3='#7a5232'; WD4='#9c7048'; WD5='#c8a878'
BN0='#6e5250'; BN1='#937171'; BN2='#b39b91'; BN3='#cfbdae'; BN4='#efe9d1'
RD0='#3a0510'; RD1='#5a0713'; RD2='#7a1424'; RD3='#942030'; RD4='#b03040'
GD0='#4a3400'; GD1='#6a4a00'; GD2='#876100'; GD3='#a48600'; GD4='#c8a830'
MT0='#1e1a1c'; MT1='#2e2a2c'; MT2='#3f3a3c'; MT3='#4a4448'; MT4='#615b5d'; MT5='#7f7a7d'; MT6='#a09ea4'
LT0='#3e2414'; LT1='#5a3820'
FL0='#37261c'; FL1='#332219'; FL2='#3b291f'
OCH0='#3e1810'; OCH1='#5a2416'; OCH2='#6e3420'
ST0='#3a3434'; ST1='#5a5050'; ST2='#7d7068'; ST3='#9b8379'; ST4='#b2988a'; ST5='#d0bca3'

def hx(c,a=255):
    c=c.lstrip('#'); return (int(c[0:2],16),int(c[2:4],16),int(c[4:6],16),a)

class C:
    def __init__(s,w,h):
        s.w=w; s.h=h; s.im=Image.new('RGBA',(w,h),(0,0,0,0)); s.px=s.im.load()
    def p(s,x,y,c,a=255):
        x=int(round(x)); y=int(round(y))
        if 0<=x<s.w and 0<=y<s.h: s.px[x,y]=hx(c,a)
    def get(s,x,y):
        if 0<=x<s.w and 0<=y<s.h: return s.px[x,y]
        return (0,0,0,0)
    def rect(s,x0,y0,x1,y1,c,a=255):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): s.p(x,y,c,a)
    def hl(s,x0,x1,y,c): s.rect(x0,y,x1,y,c)
    def vl(s,x,y0,y1,c): s.rect(x,y0,x,y1,c)
    def line(s,x0,y0,x1,y1,c,a=255):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for i in range(n+1):
            s.p(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n, c, a)
    def ell(s,cx,cy,rx,ry,c,a=255):
        for y in range(int(cy-ry)-1,int(cy+ry)+2):
            for x in range(int(cx-rx)-1,int(cx+rx)+2):
                if ((x+0.5-cx)/rx)**2+((y+0.5-cy)/ry)**2<=1: s.p(x,y,c,a)
    def ring(s,cx,cy,r0,r1,c,a=255):
        for y in range(int(cy-r1)-1,int(cy+r1)+2):
            for x in range(int(cx-r1)-1,int(cx+r1)+2):
                d=math.hypot(x+0.5-cx,y+0.5-cy)
                if r0<=d<=r1: s.p(x,y,c,a)
    def outline(s,c=None,only_new=True):
        #원작처럼 검은 선 대신 맞닿은 색을 어둡게 한 테두리
        src=s.im.copy(); sp=src.load()
        for y in range(s.h):
            for x in range(s.w):
                if sp[x,y][3]>0: continue
                for dx,dy in ((0,1),(1,0),(-1,0),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<s.w and 0<=yy<s.h and sp[xx,yy][3]>=200:
                        r,g,b,a=sp[xx,yy]
                        s.px[x,y]=(int(r*0.38)+6,int(g*0.34)+4,int(b*0.34)+4,255); break
    def pmap(s,ox,oy,rows,pal):
        for y,row in enumerate(rows):
            for x,ch in enumerate(row):
                if ch in pal and pal[ch] is not None:
                    col=pal[ch]
                    if isinstance(col,tuple): s.p(ox+x,oy+y,col[0],col[1])
                    else: s.p(ox+x,oy+y,col)
    def paste(s,other,ox,oy):
        s.im.alpha_composite(other.im,(ox,oy)); s.px=s.im.load()

# ───────── 뿔 달린 놀 해골 (정면, 16x13) ─────────
SKULL=[
"..h..........h..",
".hh..........hh.",
".hho........ohh.",
"..hoo.oooo.ooh..",
"...obbbbbbbbo...",
"..obwwbbbbwwbo..",
"..obkkwbbwkkbo..",
"..obkrwbbwrkbo..",
"...obbwwwwbbo...",
"....obbnnbbo....",
"....obbnnbbo....",
".....otttto.....",
"......oooo......",
]
SKULL_PAL={'o':BN0,'b':BN3,'w':BN4,'k':MT0,'r':RD3,'n':BN1,'t':BN2,'h':BN2}

def skull(c,ox,oy,horns=True):
    rows=SKULL if horns else [r.replace('h','.') for r in SKULL]
    c.pmap(ox,oy,rows,SKULL_PAL)

# ───────── 창 (대각선) ─────────
def spear(c,x0,y0,x1,y1,tip_len=4):
    c.line(x0,y0,x1,y1,WD3); c.line(x0+1,y0,x1+1,y1,WD2)
    # 촉
    dx=(x1-x0); dy=(y1-y0); n=math.hypot(dx,dy); ux,uy=dx/n,dy/n
    px_,py_=-uy,ux
    for i in range(tip_len+2):
        w=1 if i in (1,2,3) else 0
        for k in range(-w,w+1):
            c.p(x1+ux*i+px_*k, y1+uy*i+py_*k, MT5 if k<0 else MT4)
    c.p(x1+ux*(tip_len+2),y1+uy*(tip_len+2),MT5)
    # 붉은 술
    c.p(x1-ux*1+px_*1,y1-uy*1+py_*1,RD2); c.p(x1-ux*2+px_*1,y1-uy*2+py_*1,RD1)

# ───────── 왕좌 단 (아래층 112x64 + 위층 112x16) ─────────
def throne(broken=False):
    W,H=112,80   # 5줄: 5~9행 (위 16px 은 벽 위로 그리는 층)
    c=C(W,H)
    OY=16        # 6행이 시작하는 y
    # 단(받침): 14~18칸 → x 16..95, 7행 위쪽부터 9행 중간까지
    top0, top1 = OY+16, OY+44
    for y in range(top0, top1+1):
        for x in range(14, 98):
            band=(y-top0)//5
            col=[WD2,WD3,WD2,WD3,WD2,WD3][band%6]
            if (y-top0)%5==4: col=WD1
            # 판자 이음매
            if (x+band*13)%23==0: col=WD1
            c.p(x,y,col)
    # 앞면 (두께)
    c.rect(14, top1+1, 97, top1+6, WD1)
    c.hl(14, 97, top1+1, WD2)
    for x in range(16,97,9): c.vl(x, top1+2, top1+6, WD0)
    # 쇠 띠 + 징
    for x in (14,97): c.vl(x, top0, top1+6, MT2)
    for x in range(18,96,10):
        c.p(x, top1+3, MT4); c.p(x, top1+4, MT2)
    # 계단 두 칸 (가운데)
    c.rect(38, top1+7, 73, top1+10, WD3); c.hl(38,73,top1+7,WD4); c.rect(38,top1+11,73,top1+12,WD1)
    c.rect(34, top1+13, 77, top1+15, WD3); c.hl(34,77,top1+13,WD4)
    # 깔개: 왕좌에서 계단까지 붉은 깔개, 금빛 테두리, 검은 지그재그
    rx0, rx1 = 46, 65
    for y in range(OY+26, top1+16):
        for x in range(rx0, rx1+1):
            if c.get(x,y)[3]==0: continue
            col=RD2
            if x in (rx0, rx1): col=GD2
            elif x in (rx0+1, rx1-1): col=RD1
            else:
                k=(x-rx0-2+ (y//3)) % 6
                if k in (0,) and (y%6)<3: col=RD1
                zz=(y-(OY+26))%8
                mid=(rx0+rx1)/2
                if abs(x-mid) <= 3 and abs(abs(x-mid)-(zz if zz<4 else 8-zz))<0.6: col=GD2
            c.p(x,y,col)
    # 깔개 끝 술
    for x in range(rx0+1, rx1, 2): c.p(x, top1+16, GD3)
    # 단 위 흩어진 뼈·고철
    for (x,y) in ((22,top0+6),(23,top0+6),(24,top0+7),(88,top0+20),(89,top0+21),(90,top0+21)):
        c.p(x,y,BN3)
    c.rect(84,top0+4,88,top0+6,MT3); c.hl(84,88,top0+4,MT4); c.p(86,top0+5,MT1)
    c.rect(20,top0+22,23,top0+24,MT3); c.hl(20,23,top0+22,MT4)

    # 뒤 배경: DM 기계에서 뜯어 온 철판을 세운 담장 (6행, 끝이 뾰족하게 5행으로)
    for x in range(0,112):
        plate=x//8; xi=x%8
        if broken and 30<=x<=81: continue   # 무너진 가운데
        top=OY-3-(3 if plate%2 else 0)+(abs(xi-3.5)>2.5)*2
        for y in range(top, OY+17):
            col=MT3 if plate%2 else MT2
            if xi==0: col=MT1
            elif xi==1: col=MT4 if plate%2 else MT3
            if y in (OY+3,OY+11) and xi in (3,4): col=MT5
            if (y-OY)>=13: col=MT1
            c.p(x,y,col)
        if not broken or not (28<=x<=83):
            c.p(x, top, MT5 if xi in (3,4) else MT4)
    if broken:
        # 무너진 자리 가장자리 파편
        for (x,y) in ((29,OY+2),(30,OY+6),(82,OY+4),(83,OY+9),(31,OY+12),(80,OY+12)):
            c.rect(x-1,y,x+1,y+2,MT3); c.p(x,y,MT4)
    # 징 박은 쇠띠
    for x in range(0,112):
        if broken and 28<=x<=83: continue
        c.p(x,OY+8,MT5); c.p(x,OY+9,MT1)
        if x%6==3: c.p(x,OY+8,MT6)

    # 엇갈린 큰 창 두 자루 (등받이 뒤)
    if not broken:
        spear(c, 34, OY+14, 44, OY-12, 5)
        spear(c, 78, OY+14, 68, OY-12, 5)
    # 등받이: DM-300 철판을 덧댄 높은 등받이 (x 42..69)
    if not broken:
        bx0,bx1=42,69
        for y in range(OY-14, OY+27):
            # 위쪽은 뾰족한 아치
            half=(bx1-bx0)/2; mid=(bx0+bx1)/2
            if y < OY-4:
                w=half*((y-(OY-14))/10.0)**0.6
            else: w=half
            for x in range(int(mid-w), int(mid+w)+1):
                edge = (x<=mid-w+1.2) or (x>=mid+w-1.2)
                col=MT3
                if edge: col=GD2
                elif x < mid-w+4: col=MT4
                elif x > mid+w-4: col=MT2
                c.p(x,y,col)
        # 철판 이음매와 징
        for y in (OY-2, OY+8, OY+18):
            c.hl(46,65,y,MT2); c.hl(46,65,y+1,MT4)
            for x in (48,55,62): c.p(x,y-2,MT5); c.p(x,y-1,MT2)
        # 가운데: 떼어 온 DM-300 의 붉은 눈 (전리품)
        c.ell(56, OY+5, 5, 5, MT1); c.ell(56, OY+5, 4, 4, RD1); c.ell(56, OY+5, 2.6, 2.6, RD3)
        c.p(55, OY+3, RD4); c.p(54, OY+4, '#d88070')
        # 붉은 전투 문양 (세 줄 발톱) 아래쪽
        for k in range(3):
            c.line(49+k*6, OY+17, 51+k*6, OY+12, RD2)
        # 해골 왕관
        skull(c, 48, OY-16)
        # 해골 아래 금빛 띠
        c.hl(47,64,OY-3,GD3)
    else:
        # 부서진 등받이: 아래 밑동만 남고 파편이 흩어짐
        for x in range(42,70):
            hgt = 6 + (int(5*math.sin(x*1.7))+5)%7
            for y in range(OY+27-hgt, OY+27):
                col=MT3 if (x+y)%7 else MT2
                if x in (42,69): col=GD1
                c.p(x,y,col)
            c.p(x, OY+27-hgt, MT4)
        # 굴러떨어진 해골 왕관 (기울어짐)
        sk=C(16,13); skull(sk,0,0)
        rot=sk.im.rotate(-25, resample=Image.NEAREST, expand=True)
        c.im.alpha_composite(rot,(76,OY+16)); c.px=c.im.load()
        # 철판 조각
        for (x,y) in ((34,OY+30),(74,OY+34),(58,OY+38),(28,OY+40)):
            c.rect(x,y,x+3,y+1,MT3); c.hl(x,x+3,y,MT4)
    # 팔걸이: 뼈 덩어리 + 앞쪽 작은 해골
    for ax in (37, 66):
        # 다리뼈를 묶은 기둥
        for k in range(3):
            c.vl(ax+1+k*2, OY+18, OY+28, BN2 if k%2 else BN3)
        c.hl(ax, ax+8, OY+22, LT1); c.hl(ax, ax+8, OY+25, LT1)
        # 앞쪽 해골 손잡이 (조금 크게)
        c.pmap(ax, OY+11, [".bbbbbb.","bwwbbwwb","bkkbbkkb","bbbwwbbb",".bnbbnb.","..tttt.."],
               {'b':BN3,'w':BN4,'k':MT0,'n':BN1,'t':BN2})
    # 앉는 자리: 붉은 가죽
    c.rect(46, OY+20, 65, OY+28, RD2); c.hl(46,65,OY+20,RD3); c.hl(46,65,OY+28,RD1)
    # 양옆 전투 깃대 (13칸·19칸: x 0..15, 96..111), 5~6행
    for px_ in (7, 104):
        flip = px_>56
        c.vl(px_, 2, OY+15, WD2); c.vl(px_+1, 2, OY+15, WD3)
        # 꼭대기: 작은 뿔 해골
        c.pmap(px_-3, 0, [".o..o.",".hoo h".replace(' ','.'),"obwwbo","okbbko",".obbo.","..oo.."],
               {'o':OUT,'h':BN2,'b':BN3,'w':BN4,'k':MT0})
        # 가로대와 깃발 천 (제비꼬리)
        cx0 = px_-6 if not flip else px_-3
        c.hl(px_-6, px_+7, 7, WD3)
        for y in range(8, 26):
            for x in range(px_-5, px_+7):
                if x in (px_, px_+1): continue
                tail = y>=22 and abs(x-(px_+0.5)) < (y-21)*1.6
                if tail: continue
                col = RD2
                if x in (px_-5, px_+6): col=RD1
                if (x+y)%9==0: col=RD1
                c.p(x,y,col)
        # 깃발 문양: 뼈빛 세 줄 발톱
        for k in range(3):
            c.line(px_-3+k*3, 18, px_-1+k*3, 11, BN4)
        # 밑동: 철 고리
        c.rect(px_-1, OY+12, px_+2, OY+15, MT3); c.hl(px_-1,px_+2,OY+12,MT4)
    # 테두리
    c.outline(OUT)
    return c

def split(c):
    upper=c.im.crop((0,0,112,16)); lower=c.im.crop((0,16,112,80))
    return upper, lower

# ───────── 투기장 가운데 전쟁 문장 (112x80, 바닥에 칠한 붉은 흙물감) ─────────
def sigil():
    c=C(112,80)
    cx,cy=56,40
    A=120
    # 큰 고리 두 겹 + 발톱 자국 눈금
    c.ring(cx,cy,33,36,OCH1,A)
    c.ring(cx,cy,27.5,29,OCH0,A)
    for k in range(12):
        a=k*math.pi/6
        for t in range(0,6):
            r=29.5+t
            c.p(cx+math.cos(a)*r, cy+math.sin(a)*r*0.98, OCH1, A)
    # 납작하게 (원근: 세로 0.72)
    sq=c.im.resize((112,58),Image.NEAREST)
    c2=C(112,80); c2.im.alpha_composite(sq,(0,11)); c2.px=c2.im.load()
    c=c2; cy2=40
    # 가운데 엇갈린 창 두 자루 (칠)
    c.line(30,cy2+16,82,cy2-14,OCH2,A); c.line(30,cy2+17,82,cy2-13,OCH0,A)
    c.line(82,cy2+16,30,cy2-14,OCH2,A); c.line(82,cy2+17,30,cy2-13,OCH0,A)
    for (x,y,dx,dy) in ((82,cy2-14,1,-1),(30,cy2-14,-1,-1)):
        for i in range(4): c.p(x+dx*i, y+dy*i, OCH2, A)
    # 가운데 해골 (칠한 그림, 크게)
    sk=C(16,13); skull(sk,0,0)
    big=sk.im.resize((32,26),Image.NEAREST)
    # 물감처럼: 색을 황토·붉은빛으로
    bp=big.load(); W,H=big.size
    paint=Image.new('RGBA',(W,H),(0,0,0,0)); pp=paint.load()
    for y in range(H):
        for x in range(W):
            r,g,b,a=bp[x,y]
            if a==0: continue
            lum=(r+g+b)/3
            if lum<60: pp[x,y]=hx(OCH0,150)
            elif lum<170: pp[x,y]=hx(OCH1,135)
            else: pp[x,y]=hx(OCH2,135)
    c.im.alpha_composite(paint,(cx-16,cy2-14)); c.px=c.im.load()
    # 군데군데 닳은 자리 (발에 밟혀 지워짐)
    rnd=random.Random(7)
    for _ in range(170):
        x=rnd.randrange(112); y=rnd.randrange(80)
        if c.get(x,y)[3]>0: c.p(x,y,'#000000',0)
    return c

# ───────── 성문 해골 기둥 (16x32: 성문 틈 위 방책 두 칸) ─────────
def gate_post():
    c=C(16,32)
    c.rect(6,8,9,31,WD2); c.vl(6,8,31,WD1); c.vl(9,8,31,WD3)
    # 쇠 띠
    for y in (14,22,29): c.hl(5,10,y,MT3); c.p(5,y,MT2)
    # 가로대에 매단 사슬
    c.hl(1,14,11,WD3); c.hl(1,14,12,WD1)
    for y in range(13,20,2): c.p(2,y,MT4); c.p(13,y,MT4)
    skull(c,0,0)
    # 눈 부분은 따로 빛나게 (기본은 어두움)
    c.outline(OUT)
    return c

# ───────── 입구 아치 (80x40: 14~18칸, 19행 위쪽~20행) ─────────
def entrance_arch():
    c=C(80,40)
    # 두 기둥 (14칸·18칸: x 0..15, 64..79), 바닥은 20행 아래 끝(y 39)
    for x0 in (2, 66):
        c.rect(x0, 12, x0+11, 39, WD2)
        c.vl(x0, 12, 39, WD1); c.vl(x0+11, 12, 39, WD1)
        c.vl(x0+2, 12, 39, WD3); c.vl(x0+8, 12, 39, WD3)
        for y in (18, 27, 35): c.hl(x0, x0+11, y, MT3); c.hl(x0, x0+11, y+1, MT1)
        # 기둥 꼭대기 뾰족
        for i in range(4): c.hl(x0+i, x0+11-i, 11-i, WD3)
    # 상인방 (두 겹 통나무) y 8..15
    c.rect(4, 9, 75, 12, WD3); c.hl(4,75,9,WD4); c.hl(4,75,12,WD1)
    c.rect(6, 13, 73, 15, WD2); c.hl(6,73,15,WD0)
    for x in range(10,72,8): c.vl(x,9,15,WD1)
    # 매달린 붉은 천 두 장
    for x0 in (14, 56):
        for y in range(16, 27):
            for x in range(x0, x0+10):
                if y>=24 and abs(x-(x0+4.5))<(y-23)*1.5: continue
                c.p(x,y,RD2 if (x-x0) not in (0,9) else RD1)
        c.line(x0+3,24,x0+6,18,BN4)
    # 가운데 큰 해골
    sk=C(16,13); skull(sk,0,0)
    big=sk.im.resize((24,20),Image.NEAREST)
    c.im.alpha_composite(big,(28,0)); c.px=c.im.load()
    c.outline(OUT)
    return c

# ───────── 바닥 장식 16x16 ─────────
def decal_bones():
    c=C(16,16)
    c.line(3,11,10,8,BN3); c.line(3,12,10,9,BN1)
    for (x,y) in ((2,10),(2,12),(11,7),(11,9)): c.p(x,y,BN4)
    c.line(7,13,12,13,BN2); c.p(6,13,BN4); c.p(13,13,BN4)
    c.pmap(9,2,[".bb.","bkkb","bbbb",".bb."],{'b':BN3,'k':MT0})
    c.outline(OUT); return c
def decal_javelin(flip=False):
    c=C(16,16)
    # 비스듬히 꽂힌 투창 (꽂힌 자리 흙)
    c.line(4,14,12,2,WD3); c.line(5,14,13,2,WD2)
    c.p(12,1,MT4); c.p(13,1,MT5); c.p(13,0,MT5)
    c.hl(2,7,15,FL2); c.p(3,14,LT1); c.p(6,15,LT1)
    c.hl(9,11,5,RD2)   # 붉은 깃털 띠
    c.outline(OUT)
    if flip: c.im=c.im.transpose(Image.FLIP_LEFT_RIGHT); c.px=c.im.load()
    return c
def decal_blood():
    c=C(16,16)
    rnd=random.Random(3)
    c.ell(8,9,5,3,RD1,200); c.ell(7,9,3,2,RD0,220)
    for _ in range(6):
        x=rnd.randrange(2,14); y=rnd.randrange(4,14); c.p(x,y,RD1,200)
    return c
def decal_shield():
    c=C(16,16)
    c.ell(8,9,5,4,MT3); c.ell(8,9,3,2.5,MT2); c.p(8,9,MT4)
    c.line(4,6,9,12,MT0)   # 금
    c.outline(OUT); return c
def decal_skull():
    c=C(16,16); skull(c,0,2,horns=False); return c
def decal_claws():
    c=C(16,16)
    for k in range(3): c.line(3+k*4,13,7+k*4,3,'#000000',90)
    return c


# ───────── 내려가는 곳: 바위에 새긴 거대한 놀 해골의 입으로 이어진 큰 돌계단 (80x64, 14~18칸·0~3행) ─────────
def stone_noise(c, region, seed):
    rnd=random.Random(seed)
    xs=[(x,y) for (x,y) in region if c.get(x,y)[3]>0]
    for _ in range(len(xs)//22):
        x,y=rnd.choice(xs)
        r,g,b,a=c.get(x,y)
        dark=(int(r*0.72),int(g*0.72),int(b*0.72),255)
        c.px[x,y]=dark
        if rnd.random()<0.6 and c.get(x+1,y)[3]>0: c.px[x+1,y]=dark
        if rnd.random()<0.4 and c.get(x,y-1)[3]>0:
            r2,g2,b2,_=c.get(x,y-1); c.px[x,y-1]=(min(255,int(r2*1.12)),min(255,int(g2*1.12)),min(255,int(b2*1.12)),255)

def descent():
    W,H=80,64
    c=C(W,H)
    DARK=['#9b8379','#7d7068','#5a5050','#3a3434','#262020','#181414','#100c0c','#0a0808']
    RISE=['#5a5050','#3a3434','#2a2424','#1c1818','#141010','#0e0a0a','#0a0808','#060404']
    # 1) 입 안 계단: 위(깊은 곳)로 갈수록 빠르게 어두워짐
    for y in range(12, 48):
        depth=(47-y)/35.0
        k=min(7,int((depth**0.65)*8))
        step=(47-y)//4
        inset=int(step*0.8)
        for x in range(16+inset, 64-inset):
            tread=(47-y)%4 in (2,3)
            col=DARK[k] if tread else RISE[k]
            if x < 16+inset+2 or x >= 64-inset-2: col=RISE[min(7,k+1)]
            if tread and (47-y)%4==3 and k<3: col=ST4 if k==0 else DARK[k-1] if k>0 else col   # 디딤판 앞 모서리 빛
            c.p(x,y,col)
        for x in list(range(16, 16+inset))+list(range(64-inset, 64)): c.p(x,y,'#120e0e')
    # 2) 해골 정수리 (둥글게, 위에서 빛)
    for y in range(0, 30):
        for x in range(6, 74):
            d=((x+0.5-40)/33.0)**2 + ((y+0.5-12)/13.0)**2
            if d>1: continue
            if 16<=x<64 and y>=19: continue
            lit = 1-((y+0.5)/26.0) - max(0,d-0.55)*0.9
            col = ST5 if lit>0.62 else ST4 if lit>0.45 else ST3 if lit>0.28 else ST2 if lit>0.1 else ST1
            c.p(x,y,col)
    # 턱 양쪽 기둥
    for x0 in (4, 64):
        for y in range(16, 48):
            for x in range(x0, x0+12):
                if x0==4 and x>=16: continue
                if c.get(x,y)[3]>0 and y<19: continue
                col = ST3 if (x-x0) in (3,4,5) and x0==4 else ST2 if (x-x0) in (2,3,4,5,6) else ST1
                if (x0==4 and x==x0) or (x0==64 and x==x0+11): col=ST0
                c.p(x,y,col)
        for y in (26, 37): c.hl(x0+1, x0+10, y, ST0)
    stone_noise(c, [(x,y) for y in range(0,48) for x in range(0,80) if not (16<=x<64 and y>=19)], 11)
    # 눈구멍 + 희미한 붉은 불씨
    for ex in (27, 53):
        c.ell(ex, 11, 6.5, 4.2, '#1a1414'); c.ell(ex, 11.5, 4.5, 2.8, '#0a0808')
        c.p(ex, 12, RD4); c.p(ex-1, 12, RD2); c.p(ex+1, 12, RD2); c.p(ex,11,RD2)
        for x in range(ex-6, ex+7): c.p(x, 6, ST5)
    c.p(39,16,'#1a1414'); c.p(41,16,'#1a1414'); c.p(40,15,ST2)
    # 숫양처럼 옆으로 말린 뿔
    for side in (-1, 1):
        cx = 40 + side*31; cy = 11
        for t in range(0, 26):
            ang = math.radians(-80 + t*9) if side>0 else math.radians(260 - t*9)
            r = 7.5 - t*0.12
            x = cx + math.cos(ang)*r; y = cy + math.sin(ang)*r
            w = 2 if t < 14 else 1
            for k in range(-w, w+1):
                xx = x + math.cos(ang)*k*0.6; yy = y + math.sin(ang)*k*0.6
                c.p(xx, yy, BN3 if k<0 else BN2 if k==0 else BN1)
            if t%4==0: c.p(x, y, BN1)
    # 윗니
    for i,tx in enumerate(range(18, 62, 6)):
        ln = 6 if i in (0, 7) else 4
        for k in range(ln):
            w = max(0, 2 - k//2)
            for dx in range(-w, w+1):
                c.p(tx+dx, 19+k, BN4 if dx<0 else BN3 if dx==0 else BN2)
    # 3) 문턱: 닳은 돌판과 한 단 턱, 양쪽 아랫니
    for y in range(48, 64):
        for x in range(10, 70):
            if y >= 57 and (x < 14 or x > 65): continue
            col = ST4 if y == 48 else ST3 if y < 52 else ST2
            if y in (55, 56) and 16<=x<64: col = ST1 if y==55 else ST0
            c.p(x,y,col)
    stone_noise(c, [(x,y) for y in range(49,64) for x in range(10,70)], 5)
    for tx in (12, 66):
        for k in range(6):
            w = max(0, 2 - k//2)
            for dx in range(-w, w+1):
                c.p(tx+dx, 53-k, BN4 if dx<0 else BN3 if dx==0 else BN2)
    c.outline()
    return c

def build():
    tex=Image.new('RGBA',(256,256),(0,0,0,0))
    t=throne(False); tb=throne(True)
    up,lo=split(t); upb,lob=split(tb)
    tex.alpha_composite(lo,(0,0)); tex.alpha_composite(lob,(112,0))      # 112x64 아래층
    tex.alpha_composite(up,(0,64)); tex.alpha_composite(upb,(112,64))    # 112x16 위층
    tex.alpha_composite(sigil().im,(0,80))                               # 112x80
    g=gate_post().im
    tex.alpha_composite(g,(112,80)); tex.alpha_composite(g.transpose(Image.FLIP_LEFT_RIGHT),(128,80))  # 16x32
    tex.alpha_composite(entrance_arch().im,(144,80))                     # 80x40
    x=112
    for d in (decal_bones(),decal_javelin(),decal_javelin(True),decal_blood(),decal_shield(),decal_skull(),decal_claws()):
        tex.alpha_composite(d.im,(x,128)); x+=16
    tex.alpha_composite(descent().im,(0,160))                              # 80x64 내려가는 곳
    return tex

if __name__=='__main__':
    tex=build()
    tex.save('/home/claude/work/arena/gnoll_arena.png')
    bg=Image.new('RGBA',tex.size,(55,40,30,255)); bg.alpha_composite(tex)
    bg.resize((tex.width*4,tex.height*4),Image.NEAREST).save('/home/claude/work/arena/tex_preview.png')
