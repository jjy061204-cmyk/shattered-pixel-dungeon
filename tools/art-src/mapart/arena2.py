# GPT 그림(E1~E9)의 배치·비율·색을 재서 게임 픽셀로 다시 찍음
import sys; sys.path.insert(0,'.')
from gnoll_arena import PAL as P0, vlog, ellipse_fill, Canvas, outline_px, A
from px import *
import numpy as np, math
PAL=dict(P0, g='#c8a020', G='#876100', y='#f0d060', N='#c4c4cc')
SK='''
..kkkkkkk..
.kHHHBBBBk.
kHHBBBBBBbk
kHBBBBBBBbk
kBxxxBxxxbk
kBxxkBkxxbk
kBBBBxBBBbk
.kbBBBBBbk.
..kBkBkBk..
...kkkkk...
'''
def skull(c,x,y,flip=False): c.grid(SK,x,y,flip)
def crossbar(c,cx,y,half=11):
    c.rect(cx-half,y,cx+half,y+2,'W'); c.hline(cx-half,cx+half,y,'o'); c.hline(cx-half,cx+half,y+2,'w')
    for ex in (cx-half-1,cx+half+1): c.rect(ex,y-1,ex,y+3,'o'); c.px(ex,y-1,'O')
def banner(c,cx,y0,y1,torn=False):
    w=5
    for y in range(y0,y1+1):
        # 아래로 갈수록 좁아지는 깃발
        t=(y-y0)/(y1-y0)
        hw=w if t<0.75 else max(1,round(w*(1-(t-0.75)/0.25*0.8)))
        for x in range(cx-hw,cx+hw+1):
            q='R'
            if x==cx-hw: q='q'
            elif x>=cx+hw-1: q='r'
            c.px(x,y,q)
    c.hline(cx-w,cx+w,y0,'r')
    # 금빛 문양 (작은 마름모)
    ey=y0+7
    c.grid('''
..y..
.gGg.
yG.Gg
.gGg.
..g..''',cx-2,ey)
    if torn:
        for (dx,dy,h) in [(-4,y1-y0-9,9),(3,y1-y0-6,6),(-1,y1-y0-3,3)]:
            for j in range(h): c.px(cx+dx,y0+dy+j,'~'); c.px(cx+dx+1,y0+dy+j,'~')
def stake(c,x,y0,y1,w=3):
    vlog(c,x,y0+3,y1,w=w)
    c.px(x+1,y0,'H'); c.px(x,y0+1,'B'); c.px(x+1,y0+1,'H'); c.px(x+2,y0+1,'b')
    for i in range(w): c.px(x+i,y0+2,'B' if i<w-1 else 'b')
def block(c,x0,x1,y0,y1):
    # 통나무 기둥 + 가로 판자로 짠 나무 단 (GPT의 양옆 상자)
    c.rect(x0,y0,x1,y1,'K')
    for yy in (y0, (y0+y1)//2-1, y1-3):
        c.rect(x0,yy,x1,yy+3,'W'); c.hline(x0,x1,yy,'O'); c.hline(x0,x1,yy+1,'o'); c.hline(x0,x1,yy+3,'w')
        for xx in range(x0+3,x1,7): c.px(xx,yy+2,'w')
    for xx in (x0, (x0+x1)//2-1, x1-3):
        vlog(c,xx,y0,y1,w=4)
def throne_chair(c,cx,broken=False):
    L,R=cx-14,cx+13
    if not broken:
        # 꼭대기 볏
        c.grid('''
....kk....
...kOok...
..kOooWk..
.kOoWWWwk.''',cx-5,17)
        # 위 가로대
        c.rect(L+3,21,R-3,24,'W'); c.hline(L+3,R-3,21,'O'); c.hline(L+3,R-3,22,'o'); c.hline(L+3,R-3,24,'w')
        # 양 기둥 + 둥근 꼭지
        for px_ in (L,R-4):
            vlog(c,px_,24,62,w=5)
            c.grid('''
.kkk.
kOoWk
kooWk
.kWk.''',px_,20)
        # 붉은 등받이 (둥근 방패꼴)
        for y in range(26,47):
            t=(y-26)
            inset=3 if t<2 else (2 if t<4 else 1)
            if y>42: inset=1+(y-42)
            for x in range(L+5+inset,R-4-inset+1):
                q='R'
                if x<=L+6+inset: q='q'
                elif x>=R-5-inset: q='r'
                if y<=27: q='q'
                c.px(x,y,q)
        c.px(cx-4,31,'Q'); c.px(cx-3,30,'Q'); c.px(cx-4,32,'Q')
        # 팔걸이
        for ax,d in ((L-4,1),(R-1,-1)):
            c.rect(ax,40,ax+5,43,'o'); c.hline(ax,ax+5,40,'O'); c.hline(ax,ax+5,43,'W')
            c.grid('''
kk
Ok''' if d>0 else '''
kk
ko''',ax-1 if d>0 else ax+5,39)
            vlog(c,ax+1,44,52,w=3)
        # 좌석 방석 + 앞 가로대
        c.rect(L+4,46,R-4,50,'R'); c.hline(L+4,R-4,46,'Q'); c.hline(L+4,R-4,47,'q'); c.hline(L+4,R-4,50,'r')
        c.rect(L,51,R,54,'W'); c.hline(L,R,51,'O'); c.hline(L,R,52,'o'); c.hline(L,R,54,'w')
        for xx in range(L+4,R,6): c.px(xx,53,'w')
    else:
        # 왼쪽 기둥만 반쯤 남고, 오른쪽 기둥은 쓰러짐
        vlog(c,L,36,62,w=5)
        c.grid('''
.O...
OoW.o
oWoWW''',L,33)
        # 쓰러진 오른쪽 기둥 (비스듬히)
        for i in range(16):
            x=R-2-i; y=56-i//3
            c.px(x,y,'O'); c.px(x,y+1,'o'); c.px(x,y+2,'W'); c.px(x,y+3,'w')
        # 판자 더미 (GPT의 가운데 나무 무더기)
        c.grid('''
.......kkkk.........
....kkkOooWk..kk....
..kkOooWWWwWkkOoWk..
.kOoWWwkkWoooWWWwWk.
kOoWwwKKkWwWOoWWwwKk
kWWwKoOoWwKkWwwKKwWk
.kkkkkkkkkkkkkkkkkk.''',cx-10,45)
        # 찢어진 붉은 천 조각
        c.rect(cx-6,41,cx+2,44,'R'); c.hline(cx-6,cx+2,41,'q')
        c.px(cx-3,44,'~'); c.px(cx+1,43,'~'); c.px(cx+2,44,'~')
        c.rect(L,51,cx-4,54,'W'); c.hline(L,cx-4,51,'O'); c.hline(L,cx-4,52,'o'); c.hline(L,cx-4,54,'w')
    # 다리
    for lx in (L+1,R-4):
        vlog(c,lx,55,62,w=3)
def steps(c,x0,x1,y0):
    for n in range(3):
        yy=y0+n*4; e=n*2
        c.rect(x0-e,yy,x1+e,yy+3,'W'); c.hline(x0-e,x1+e,yy,'O'); c.hline(x0-e,x1+e,yy+1,'o'); c.hline(x0-e,x1+e,yy+3,'w')
        c.vline(x0-e,yy,yy+3,'k'); c.vline(x1+e,yy,yy+3,'k')
        for xx in range(x0-e+6,x1+e-3,8): c.px(xx,yy+2,'w')
def throne(broken=False):
    c=Canvas(112,80,PAL)
    block(c,9,36,46,72); block(c,76,103,46,72)
    stake(c,11,28,46); stake(c,98,28,46)
    stake(c,31,40,60); stake(c,78,40,60)
    for cx,flip in ((22,False),(90,True)):
        crossbar(c,cx,8)
        banner(c,cx,11,34,torn=broken and cx==22)
        if broken and cx==90:
            for y in range(28,35):
                for x in range(85,96): c.px(x,y,'~')
            c.px(88,28,'R'); c.px(89,29,'R'); c.px(92,28,'R')
        skull(c,cx-5,0)
    steps(c,44,68,62)
    throne_chair(c,56,broken)
    if broken:
        skull(c,72,52)
    outline_px(c)
    im=c.img()
    if broken:
        a=np.array(im); a[0:32,32:80]=0; im=Image.fromarray(a)
    return im

def skull_exit():
    c=Canvas(80,64,PAL)
    # 문턱: 돌 디딤판
    c.rect(14,50,65,63,'t'); c.hline(14,65,50,'U'); c.hline(14,65,51,'T'); c.hline(14,65,57,'S'); c.hline(14,65,58,'T'); c.rect(14,62,65,63,'S')
    for x in (26,40,54): c.vline(x,52,56,'S')
    for x in (20,33,47,60): c.vline(x,59,61,'S')
    # 입 안 어둠과 계단
    c.rect(17,18,62,49,'x')
    for n,(a,b) in enumerate([('T','t'),('t','S'),('S','s'),('s','K'),('K','x')]):
        yy=45-n*5; ins=n*2
        c.hline(20+ins,59-ins,yy,a); c.rect(20+ins,yy+1,59-ins,yy+4,b)
    # 안쪽 나무 문틀 기둥
    for x in (14,62):
        vlog(c,x,16,50,w=4)
    # 붉은 천 (해골 옆에서 늘어짐)
    for x0,fl in ((1,False),(66,True)):
        pat=[30,34,36,33,37,35,31,34,29,32,27,30,26]
        for i in range(13):
            xx=x0+i if not fl else x0+12-i
            q='q' if (i==0 and not fl) or (i==12 and fl) else ('r' if (i>=10 and not fl) or (i<=2 and fl) else 'R')
            for y in range(6,6+pat[i]): c.px(xx,y,q)
        c.px(x0+5,14,'r'); c.px(x0+5,15,'r'); c.px(x0+8,22,'r'); c.px(x0+8,23,'r')
    # 아래 모서리 말뚝 무더기
    for xs in ((0,5,10),(65,70,75)):
        for k,x in enumerate(xs):
            stake(c,x,36+(k%2)*4,58,w=4 if k==1 else 3)
    # 해골 (윗면 평평하고 넓게)
    def bone(x,y,v):
        if v>0.86: return 'b' if (x>40 or y>10) else 'B'
        if y<6 and x<42: return 'H'
        if x>58 or y>13: return 'b'
        return 'B'
    ellipse_fill(c,40,10,27,11,bone)
    c.rect(15,0,65,3,'~')
    c.rect(18,1,62,3,'B'); c.hline(20,52,1,'H'); c.hline(18,62,3,'B')
    # 눈구멍
    for ex in (29,51):
        ellipse_fill(c,ex,10,6,4.2,lambda x,y,v:'x')
        c.hline(ex-5,ex+4,5,'d')
    c.grid('''
.xxx.
xxxxx
.xxx.
..x..''',38,12)
    # 윗니 줄과 긴 이빨
    c.rect(15,17,64,19,'B'); c.hline(15,64,17,'H'); c.hline(15,64,19,'b')
    for fx,Lh in [(17,8),(22,6),(27,9),(32,6),(37,8),(42,6),(47,8),(52,6),(57,9),(61,6)]:
        for j in range(Lh):
            for i in range(2 if j<Lh-2 else 1): c.px(fx+i,20+j,'B' if i==0 else 'b')
    outline_px(c)
    return c.img()

def rune_circle():
    c=Canvas(112,80,PAL)
    x0,y0,x1,y1,r=22,5,89,74,15
    for y in range(80):
        for x in range(112):
            # 둥근 네모 테
            dx=max(x0+r-x,0,x-(x1-r)); dy=max(y0+r-y,0,y-(y1-r))
            d=math.hypot(dx,dy)
            inside=x0<=x<=x1 and y0<=y<=y1
            if inside and r-2.2<=d<r: c.px(x,y,'R')
            elif inside and r-3.2<=d<r-2.2: c.px(x,y,'r')
            if inside and (dx==0 and dy==0):
                if x in (x0,x0+1) or x in (x1,x1-1) or y in (y0,y0+1) or y in (y1,y1-1): c.px(x,y,'R')
    # 안쪽 마름모
    cx,cy=56,40
    pts=[(cx,cy-26),(cx+27,cy),(cx,cy+26),(cx-27,cy)]
    for k in range(4):
        (ax,ay),(bx,by)=pts[k],pts[(k+1)%4]
        n=max(abs(bx-ax),abs(by-ay))
        for t in range(n+1):
            x=round(ax+(bx-ax)*t/n); y=round(ay+(by-ay)*t/n); c.px(x,y,'R'); c.px(x+(1 if k in (0,3) else -1),y,'R'); c.px(x,y+1,'r')
    # 가운데 십자와 가로 날
    c.rect(cx-1,cy-15,cx,cy+15,'R'); c.vline(cx+1,cy-15,cy+15,'r')
    c.rect(cx-14,cy-1,cx+14,cy,'R'); c.hline(cx-14,cx+14,cy+1,'r')
    for yy in (cy-8,cy+8):
        c.hline(cx-6,cx+6,yy,'R'); c.hline(cx-6,cx+6,yy+1,'r')
    for xx in (cx-8,cx+8):
        c.vline(xx,cy-5,cy+5,'R'); c.vline(xx+1,cy-5,cy+5,'r')
    for (x,y) in [(cx-12,cy-12),(cx+12,cy-12),(cx-12,cy+12),(cx+12,cy+12)]: c.px(x,y,'R'); c.px(x+1,y,'r')
    for (x,y) in [(14,70),(98,72),(100,8),(12,9)]:
        c.px(x,y,'R'); c.px(x+1,y,'r'); c.px(x+2,y+1,'r'); c.px(x,y-2,'r')
    return c.img()

def arch():
    c=Canvas(80,60,PAL)
    # 두꺼운 기둥 + 받침
    for x in (0,71):
        vlog(c,x,14,52,w=5); vlog(c,x+4 if x==0 else x-4,18,52,w=4,dark=True)
        c.rect(x-1 if x==0 else x-5,51,x+8 if x==0 else x+9,59,'W'); c.hline(x if x==0 else x-5,x+8 if x==0 else x+9,51,'o')
        c.hline(x if x==0 else x-5,x+8 if x==0 else x+9,59,'w')
    # 가로 통나무
    c.rect(0,10,79,15,'W'); c.hline(0,79,10,'O'); c.hline(0,79,11,'o'); c.hline(0,79,14,'w'); c.hline(0,79,15,'K')
    for x in range(4,78,10): c.px(x,12,'w'); c.px(x+1,13,'w')
    # 찢어진 붉은 천 (비스듬한 아래)
    for x0,fl in ((7,False),(49,True)):
        for i in range(24):
            xx=x0+i if not fl else x0+23-i
            L=34-int(i*0.7)+(3 if i%5==2 else 0)-(2 if i%7==4 else 0)
            q='q' if i==0 else ('r' if i>=21 else 'R')
            for y in range(15,15+L): c.px(xx,y,q)
        c.px(x0+8 if not fl else x0+15,26,'r'); c.px(x0+8 if not fl else x0+15,27,'r'); c.px(x0+14 if not fl else x0+9,22,'r')
    # 뿔 해골
    c.grid('''
kk.....................kk
kBk...................kBk
kBBk.................kBbk
.kBBk...............kBbk.
..kBBk...kkkkkkk...kBbk..
...kBBkkkHHHBBBBkkkBbk...
....kkBHHHBBBBBBBBBbkk...
......kHBBBBBBBBBBbk.....
......kBxxxBBBBBxxxbk....
......kBxxxkBBBkxxxbk....
......kBBBBBBxBBBBBbk....
.......kbBBBxxxBBBbk.....
........kbBBBBBBBbk......
........kBkBkBkBkBk......
.........kHkHkHkHk.......
..........kkkkkkk........''',27,0)
    # 턱 아래 붉은 핏물
    for y in range(16,30): c.px(39,y,'R'); c.px(40,y,'r') if y<26 else None
    c.px(39,30,'r')
    outline_px(c)
    return c.img()

def skull_post(flip=False):
    c=Canvas(16,32,PAL)
    vlog(c,6,9,28,w=4)
    c.rect(3,27,12,31,'W'); c.hline(3,12,27,'o'); c.hline(3,12,31,'w')
    skull(c,2,0,flip)
    # 기둥을 감고 늘어진 붉은 천
    side=1 if not flip else -1
    for y in range(9,24):
        w=3 if y<13 else 2
        x=6 if y<13 else (9 if not flip else 4)
        for i in range(w if y<13 else 2): c.px((6+i) if y<13 else x+i,y,'R' if i==0 else 'r')
    c.hline(5,10,9,'R'); c.hline(5,10,10,'q')
    for y in (24,25): c.px(9 if not flip else 4,y,'R')
    outline_px(c)
    return c.img()

PROPS=[
'''
................
................
................
...........kk...
..........kHBk..
.........kBBk...
........kBbk....
.......kBbk.....
......kBbk......
.....kBbk.......
...kkBbk........
..kHBBk.........
...kBbk.........
....kk..........
................
................''',
'''
................
............kk..
...........knk..
..........knMk..
.........knMk...
........kMMk....
.......kWwk.....
......kWok......
.....kWok.......
....kWok........
...kWok.........
..kWok..........
..kok...........
...k............
................
................''',
'''
................
................
................
.......R........
....r..RR...r...
.....rRRRr......
...RRRRqRRRr....
..r.RRRRRRR.....
....rRRRRRRr..r.
...rRRRRRRRr....
.....RRrRR......
....r..R..r.....
..........r.....
................
................
................''',
'''
................
................
.....kkkkkk.....
....kWooooWk....
...kOoWWWWowk...
..kOWkkkkkkWwk..
..koWmMnMmMWwk..
..koWmnNnmMWwk..
..koWmMnMmmWwk..
..kWWkkkkkkWwk..
...kWoWWWWowk...
....kWooooWk....
.....kkkkkk.....
................
................
................''',
'''
................
................
................
.....kkkkk......
....kHHBBBk.....
...kHBBBBBbk....
...kBxxBxxbk....
...kBxxBxxbk....
...kBBBxBBbk....
....kbBBBbk.....
....kBkBkBk.....
.....kkkkk......
................
................
................
................''',
'''
................
................
................
...........r....
.......r..rR....
......rR.rR...r.
.....rR.rR...rR.
....rR.rR...rR..
...rR.rR...rR...
...R.rR...rR....
....rR...rR.....
....R...rR......
........R.......
................
................
................''',
'''
................
................
................
................
.........kk.....
........kHBk....
.......kHBbk....
......kBbk......
.....kBbk.......
....kBbk........
...kBBk.........
..kHbbk.........
...kkk..........
................
................
................''',
]

def build():
    out=Image.new('RGBA',(256,256),(0,0,0,0))
    for bx,br in ((0,False),(112,True)):
        t=throne(br)
        out.paste(t.crop((0,16,112,80)),(bx,0)); out.paste(t.crop((0,0,112,16)),(bx,64))
    out.paste(rune_circle(),(0,80))
    out.paste(skull_post(False),(112,80)); out.paste(skull_post(True),(128,80))
    out.paste(arch(),(144,80))
    for i,g in enumerate(PROPS): out.paste(grid_img(g,PAL),(112+16*i,144))
    out.paste(skull_exit(),(0,160))
    return out
if __name__=='__main__':
    build().save('gnoll_arena_v3.png')
