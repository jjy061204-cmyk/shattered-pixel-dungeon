import sys, random
sys.path.insert(0,'.')
from px import *
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
PAL=dict(k='#1c100a',K='#2a180e',w='#3a2414',W='#563820',o='#7a5232',O='#9c7048',
 r='#5a0713',R='#7a1424',q='#942030',Q='#b83a40',
 d='#6e5a50',b='#9b8379',B='#cfbdae',H='#efe9d1',
 s='#2e2a2c',S='#4a4448',t='#615b5d',T='#7d7068',U='#9a8e86',
 h='#7e6048',i='#b08565',I='#d8a77a',e='#c82818',E='#ff6a3a',x='#120a08',
 m='#3c3c44',M='#6a6a74',n='#9a9aa4',
 p='#5a2416',P='#6e3420')
SKULL='''
..kkkkk..
.kHHBBBk.
kHBBBBBbk
kBxxBxxbk
kBxxBxxbk
kBBBxBBbk
.kbBBBbk.
.kBkBkBk.
..kkkkk..
'''
SKULL_RED='''
..kkkkk..
.kHHBBBk.
kHBBBBBbk
kBxxBxxbk
kBxeBexbk
kBBBxBBbk
.kbBBBbk.
.kBkBkBk.
..kkkkk..
'''
HORNSKULL='''
kk.................kk
kBk...............kBk
kBBk.............kBbk
.kBBk...kkkkk...kBbk.
..kBBkkkHHHBBkkkBbk..
...kkBHHHBBBBBBbbkk..
....kHBBBBBBBBBBbk...
....kBxxxBBBBxxxbk...
....kBxexBBBBxexbk...
....kBxxxBBBBxxxbk...
.....kBBBBxxBBBbk....
.....kbBBBxxBBbbk....
......kbBBBBBBbk.....
......kBkBkBkBkk.....
.......kHkHkHkk......
........kkkkkk.......
'''
def skull(c,x,y,red=False,flip=False): c.grid(SKULL_RED if red else SKULL,x,y,flip)

def vlog(c,x,y0,y1,w=4,tip=False,dark=False):
    # 세로 통나무: 왼쪽 밝게
    cols=['k','o','W','w','k'] if w==5 else ['o','W','w','k'][:w] if w<5 else None
    if w==4: cols=['O','o','W','w']
    if w==3: cols=['o','W','w']
    if w==2: cols=['o','w']
    if dark: cols=[{'O':'o','o':'W','W':'w','w':'K'}[q] for q in cols]
    for j in range(y0,y1+1):
        for i,q in enumerate(cols): c.px(x+i,j,q)
    # 나뭇결
    for j in range(y0+3,y1,7): c.px(x+1,j,'W' if not dark else 'w')
    if tip:
        # 뾰족한 끝
        c.px(x+1,y0-1,cols[0]); c.px(x+2,y0-1,cols[1] if w>2 else cols[0])
        if w>=4: c.px(x+1,y0-2,'O'); c.px(x+2,y0-2,'o'); c.px(x+2,y0-3,'o')
def outline_px(c,col='k'):
    im=outline(c.img(),c.pal[col]); c.a=np.array(im)

def banner(c,x,y,h,torn=False,flip=False):
    w=12
    for j in range(h):
        for i in range(w):
            q='R'
            if i==0: q='q'
            if i>=w-2: q='r'
            c.px(x+i,y+j,q)
    # 가로 테두리
    c.hline(x,x+w-1,y,'r')
    # 문양: 발톱 세 줄
    for k in range(3):
        for j in range(5):
            c.px(x+3+k*2+(1 if j>2 else 0), y+4+j, 'B' if j<4 else 'b')
    # 찢어진 아래
    bot=y+h
    pat=[0,1,3,1,0,2,4,2,0,1,2,0] if not torn else [0,3,6,8,2,0,5,9,3,1,4,7]
    for i in range(w):
        for j in range(pat[i]):
            c.px(x+i,bot-1-j,'~')
    if torn:
        for (a,b) in [(4,6),(8,4)]:
            c.px(x+a,y+b,'~'); c.px(x+a,y+b+1,'~')

def pole_banner(c,x,y_top,y_bot,torn=False,lean=0):
    # 기둥 + 가로대 + 해골 + 깃발
    vlog(c,x,y_top+9,y_bot,w=3)
    c.rect(x-7,y_top+10,x+9,y_top+11,'W'); c.hline(x-7,x+9,y_top+10,'o'); c.hline(x-7,x+9,y_top+12,'w')
    c.px(x-7,y_top+10,'k'); c.px(x+9,y_top+10,'k')
    banner(c,x-6,y_top+13,15 if not torn else 11,torn)
    if lean==0: skull(c,x-3,y_top+1)
    else: pass

def throne_chair(c,cx,y,broken=False):
    x0=cx-12
    if not broken:
        for px_ in (x0+1,x0+19):
            vlog(c,px_,y+6,y+46,w=4)
            c.grid('''
.kk.
kHBk
kBbk
.kk.''',px_,y+2)
        c.rect(x0+5,y+8,x0+18,y+36,'R')
        c.vline(x0+5,y+8,y+36,'q'); c.vline(x0+18,y+8,y+36,'r'); c.vline(x0+17,y+8,y+36,'r')
        c.hline(x0+5,x0+18,y+36,'r')
        # 등받이 위 털가죽
        c.rect(x0+5,y+6,x0+18,y+9,'i'); c.hline(x0+5,x0+18,y+6,'I'); c.hline(x0+5,x0+18,y+9,'h')
        for i in range(x0+6,x0+18,3): c.px(i,y+10,'h'); c.px(i+1,y+10,'i'); c.px(i+1,y+11,'h')
        skull(c,cx-5,y+15,red=True)
        c.rect(x0+3,y+4,x0+20,y+5,'W'); c.hline(x0+3,x0+20,y+4,'o')
        for i in (x0+7,x0+11,x0+15):
            c.px(i,y+3,'B'); c.px(i,y+2,'H'); c.px(i+1,y+3,'b')
        # 좌석 붉은 방석
        c.rect(x0+3,y+37,x0+20,y+41,'R'); c.hline(x0+3,x0+20,y+37,'Q'); c.hline(x0+3,x0+20,y+38,'q'); c.hline(x0+3,x0+20,y+41,'r')
        # 좌석 앞 가로대
        c.rect(x0+1,y+42,x0+22,y+44,'W'); c.hline(x0+1,x0+22,y+42,'o'); c.hline(x0+1,x0+22,y+44,'w')
        # 팔걸이 (뼈 끝)
        for ax,fl in ((x0-3,False),(x0+20,True)):
            c.rect(ax,y+32,ax+6,y+34,'o'); c.hline(ax,ax+6,y+32,'O'); c.hline(ax,ax+6,y+34,'W')
            c.grid('''
Hk
Bk''',ax-1 if not fl else ax+6,y+31,fl)
            vlog(c,ax+1 if not fl else ax+3,y+35,y+44,w=3)
    else:
        # 부러진 기둥 그루터기
        vlog(c,x0+1,y+30,y+46,w=4); c.grid('''
.O..
Oo.o
oWoW''',x0+1,y+27)
        vlog(c,x0+19,y+35,y+46,w=4); c.grid('''
..o.
oWoO
WwWo''',x0+19,y+32)
        # 찢어진 방석 반쪽 (기울어짐)
        c.rect(x0+5,y+39,x0+13,y+42,'R'); c.hline(x0+5,x0+13,y+39,'q')
        c.px(x0+13,y+39,'~'); c.px(x0+12,y+39,'~')
        for i in range(x0+14,x0+19): c.px(i,y+41+(i-x0-14)//2,'R'); c.px(i,y+42+(i-x0-14)//2,'r')
        # 부러진 앞 가로대
        c.rect(x0+1,y+43,x0+10,y+45,'W'); c.hline(x0+1,x0+10,y+43,'o'); c.hline(x0+1,x0+10,y+45,'w')
        for i in range(6): c.px(x0+14+i,y+44+i//3,'o'); c.px(x0+14+i,y+45+i//3,'w')
def dais(c,x0,x1,y0,y1):
    # 통나무 단: 위는 판자, 앞은 통나무 끝면
    for y in range(y0,y1-6):
        for x in range(x0,x1+1):
            row=(y-y0)//4
            q='o' if (y-y0)%4==0 else ('W' if (y-y0)%4<3 else 'w')
            c.px(x,y,q)
        # 판자 이음
    for row in range((y1-6-y0)//4+1):
        yy=y0+row*4
        off=(row*7)%13
        for x in range(x0+off,x1,13):
            for j in range(1,4): c.px(x,yy+j,'w')
            c.px(x+1,yy+1,'O')
    # 앞면 통나무 끝
    fy=y1-5
    c.rect(x0,fy,x1,y1,'w'); c.hline(x0,x1,fy,'O'); c.hline(x0,x1,fy+1,'o')
    for x in range(x0+1,x1-2,5):
        c.grid('''
kWWk
WooW
WOoW
kWWk''',x,fy+2)
    c.vline(x0,y0,y1,'k'); c.vline(x1,y0,y1,'k')

def steps(c,x0,x1,y0):
    cols=[('O','o','W'),('o','W','w'),('W','w','K')]
    for n,(a,b,cc) in enumerate(cols):
        yy=y0+n*4; ex=n
        c.hline(x0-ex*2,x1+ex*2,yy,a); c.hline(x0-ex*2,x1+ex*2,yy+1,b); c.hline(x0-ex*2,x1+ex*2,yy+2,b); c.hline(x0-ex*2,x1+ex*2,yy+3,cc)
        c.vline(x0-ex*2,yy,yy+3,'k'); c.vline(x1+ex*2,yy,yy+3,'k')
        for x in range(x0-ex*2+5,x1+ex*2-2,9): c.px(x,yy+1,'w'); c.px(x,yy+2,'w')

def palisade(c,x0,x1,ytop,ybot,broken_cols=()):
    i=0
    for x in range(x0,x1,4):
        h=ytop+ (0,2,1,3)[i%4]
        if i in broken_cols: h=ybot-6-(i%3)*2
        vlog(c,x,h,ybot,w=4,tip=i not in broken_cols)
        i+=1
    # 가로 묶음 끈
    for yy in (ybot-12,ybot-5):
        for x in range(x0,x1):
            if c.a[yy,x,3]>0: c.px(x,yy,'h')

def throne(broken=False):
    c=Canvas(112,80,PAL)
    # 뒤 방책 (14열, 18열 · 6행)
    palisade(c,16,32,9,31)
    palisade(c,80,96,9,31)
    # 단 (14~18열 · 7~8행)
    dais(c,16,95,32,63)
    # 단 모서리 말뚝 + 뼈 끝
    for sx in (17,91):
        vlog(c,sx,36,58,w=3)
        c.grid('''
.H.
kBk
kbk''',sx,33)
    # 왕좌 앞 짐승 가죽 깔개 (한 덩어리)
    if not broken:
        c.grid('''
....hhiiiiiiiiiiiiiiiiiiiiiiiiiiiihh....
..hhiiIIIIIIIIIIIIIIIIIIIIIIIIIIIiiihh..
.hiiIIiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiih.
hiiIiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiih
.hiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiihh.
..hhhiiiiiiiiiiiiiiiiiiiiiiiiiiiiihh..
....hhhhhhhhhhhhhhhhhhhhhhhhhhhhhh....''',36,49)
    else:
        c.grid('''
....hhiiiiiiiiiiiiii......
..hhiiIIIIIIIIIIIiiihh....
.hiiIIiiiiiiiiiiiiiiiih...
hiiIiiiiiiiiiiiiiiiiiihh..
.hiiiiiiiiiiiiiiiiiihh....
..hhhhhhhhhhhhhhhhh.......''',34,50)
    # 계단 (9행)
    steps(c,40,71,64)
    # 깃대 (13열, 19열)
    if not broken:
        pole_banner(c,6,0,31); pole_banner(c,102,0,31)
    else:
        vlog(c,6,9,31,w=3); c.rect(0,10,15,11,'W'); c.hline(0,15,10,'o')
        banner(c,0,13,11,True)
        vlog(c,102,16,31,w=3); c.px(103,15,'o'); c.px(104,14,'W')  # 부러진 기둥
        c.rect(98,22,106,26,'R'); c.vline(98,22,26,'q')
        for x,dy in zip(range(98,107),[0,2,4,1,3,0,2,1,0]):
            for j in range(dy): c.px(x,26-j,'~')
        skull(c,92,52)  # 굴러떨어진 해골
    throne_chair(c,56,0,broken)
    if broken:
        # 부러진 등받이 조각이 단 위에 쓰러짐
        # 부러진 등받이 판이 단 위에 쓰러짐
        c.rect(62,49,84,52,'R'); c.hline(62,84,49,'q'); c.hline(62,84,52,'r')
        vlog_h=[(60,48),(85,48)]
        c.rect(59,47,61,54,'o'); c.vline(59,47,54,'O'); c.rect(85,47,87,54,'W')
        skull(c,24,38,red=True)
    outline_px(c)
    img=c.img()
    if broken:
        # 가운데 위 3칸(15~17열 · 5~6행)은 무너진 길이 보이도록 비움
        a=np.array(img); a[0:32,32:80]=0; img=Image.fromarray(a)
    return img

if __name__=='__main__':
    t=throne(False); b=throne(True)
    s=Image.new('RGBA',(240,90),(60,44,30,255)); s.alpha_composite(t,(0,0)); s.alpha_composite(b,(120,0))
    s.resize((s.width*5,s.height*5),Image.NEAREST).save('/tmp/throne.png')

import math
def ellipse_fill(c,cx,cy,rx,ry,fn):
    for y in range(int(cy-ry)-1,int(cy+ry)+2):
        for x in range(int(cx-rx)-1,int(cx+rx)+2):
            v=((x+0.5-cx)/rx)**2+((y+0.5-cy)/ry)**2
            if v<=1: c.px(x,y,fn(x,y,v))

def skull_exit():
    c=Canvas(80,64,PAL)
    # 문턱 (3행): 넓은 돌 디딤판 두 단
    c.rect(6,48,73,63,'t'); c.hline(6,73,48,'U'); c.hline(6,73,49,'T')
    c.hline(6,73,55,'S'); c.hline(6,73,56,'T'); c.hline(6,73,57,'t'); c.rect(6,61,73,63,'S'); c.hline(6,73,63,'s')
    for x in (19,37,58): c.vline(x,50,54,'S')
    for x in (12,30,47,66): c.vline(x,58,62,'S')
    c.vline(6,48,63,'k'); c.vline(73,48,63,'k')
    # 입 안쪽 어둠 + 내려가는 돌계단
    c.rect(14,20,65,47,'x')
    bands=[(44,'T','t'),(40,'t','S'),(36,'S','s'),(32,'s','K')]
    for yy,a,b in bands:
        inset=(44-yy)//4*2
        c.hline(16+inset,63-inset,yy,a); c.rect(16+inset,yy+1,63-inset,yy+3,b)
    # 옆 통나무 기둥 + 붉은 천
    for x,fl in ((1,False),(73,True)):
        vlog(c,x,18,50,w=5 if False else 4,tip=True)
        vlog(c,x+3 if not fl else x-3,26,50,w=3,tip=True)
    for x0,fl in ((6,False),(64,True)):
        pat=[22,26,24,30,27,23,25,20,24,21]
        for i in range(10):
            xx=x0+i if not fl else x0+9-i
            q='q' if i==0 else ('r' if i>=8 else 'R')
            if fl: q='r' if i==0 else ('q' if i>=8 else 'R')
            for y in range(12,12+pat[i]): c.px(xx,y,q)
    # 뿔
    horn=[(10,13),(8,11),(6,9),(5,7),(4,5),(4,3),(5,1),(6,0)]
    for k,(hx_,hy) in enumerate(horn):
        for d in range(3 if k<5 else 2):
            c.px(hx_+d,hy,'B' if d==0 else 'b'); c.px(79-hx_-d,hy,'B' if d==2 else 'b')
    # 머리뼈
    def bone(x,y,v):
        if v>0.82: return 'b' if (x>40 or y>12) else 'B'
        if y<5 and x<44: return 'H'
        if x>56 or y>15: return 'b'
        return 'B'
    ellipse_fill(c,40,11,29,11,bone)
    # 금
    for (x,y) in [(33,2),(34,3),(34,4),(35,5),(48,3),(47,4)]: c.px(x,y,'d')
    # 눈구멍
    for ex_ in (27,53):
        ellipse_fill(c,ex_,11,6,3.6,lambda x,y,v:'x')
        c.px(ex_-1,11,'e'); c.px(ex_,11,'E'); c.px(ex_,12,'e'); c.px(ex_-1,12,'e')
        c.hline(ex_-5,ex_+4,7,'d')
    # 콧구멍
    c.grid('''
xxxxx
.xxx.
.xxx.
..x..''',38,14)
    # 윗니 줄 + 송곳니
    c.rect(13,19,66,21,'B'); c.hline(13,66,19,'H'); c.hline(13,66,21,'b')
    fangs={17:9,62:9,24:4,29:5,34:4,39:5,44:4,49:5,54:4}
    for fx,L in fangs.items():
        w=3 if L>=9 else 2
        for j in range(L):
            ww=w if j<L-2 else max(1,w-1)
            for i in range(ww): c.px(fx+i,22+j,'B' if i==0 else 'b')
    outline_px(c)
    return c.img()

def arch():
    c=Canvas(80,40,PAL)
    for x in (2,70):
        vlog(c,x,9,39,w=4); vlog(c,x+4,12,39,w=3,dark=True)
        # 밧줄 묶음
        for yy in (14,15,30,31): 
            for xx in range(x,x+7): 
                if c.a[yy,xx,3]: c.px(xx,yy,'h')
    # 가로대 통나무
    c.rect(0,6,79,11,'W'); c.hline(0,79,6,'O'); c.hline(0,79,7,'o'); c.hline(0,79,10,'w'); c.hline(0,79,11,'K')
    for x in range(5,76,11): c.px(x,8,'w'); c.px(x+1,9,'w')
    c.grid('''
kWWk
WooW
WowW
kWWk''',-1,6)
    c.grid('''
kWWk
WooW
WowW
kWWk''',77,6)
    # 찢어진 붉은 천
    for x0,pat in ((12,[16,19,14,20,17,12,18,15,13,10]),(58,[10,13,16,18,12,20,15,19,17,14])):
        for i,L in enumerate(pat):
            for y in range(12,12+L): c.px(x0+i,y,'q' if i==0 else ('r' if i==9 else 'R'))
        for y in (16,17): c.px(x0+3,y,'r'); c.px(x0+6,y+5,'r')
    # 가운데 뿔 해골
    c.grid(HORNSKULL,29,0)
    outline_px(c)
    return c.img()

def skull_post(flip=False):
    c=Canvas(16,32,PAL)
    vlog(c,6,8,31,w=4)
    c.rect(4,29,11,31,'w'); c.hline(4,11,29,'W')
    skull(c,3,0)
    # 묶은 붉은 천
    cx=10 if not flip else 1
    for i,L in enumerate([9,12,8,11] if not flip else [11,8,12,9]):
        for y in range(10,10+L): c.px(cx+i,y,'R' if 0<i<3 else ('q' if i==0 else 'r'))
    c.hline(6,9,10,'h'); c.hline(6,9,11,'h')
    outline_px(c)
    return c.img()

PROPS=[
'''
................
................
................
...kk...........
..kHBk..........
..kBBBk.........
...kBbBk........
....kbBBk.......
.....kbBBk......
......kbBBk.....
.......kbBBk....
........kBBbk...
.........kbbk...
..........kk....
................
................''',
'''
................
................
..k.............
.kMk............
.knMk...........
..kMMk..........
...kMwk.........
....kWWk........
.....kWok.......
......kWok......
.......kWok.....
........kok.....
.........k......
...........kk...
..........kOWk..
...........kk...''',
'''
................
................
................
.......r........
....r.rRr.......
.....rRRRr......
...rrRRqRRr..r..
....rRRRRRr.....
...rRRRRRRRr....
.....rRRRRr.r...
....r.rRRr......
.......rr.......
..r.............
................
................
................''',
'''
................
................
.....kkkkkk.....
....kWooooWk....
...kWoOOOOoWk...
..kWoOmmmmOoWk..
..kWOmMnMMmOWk..
..kWOmnMMMmOWk..
..kWOmMMMMmoWk..
..kWOmmMMmmoWk..
...kWoOmmOoWk...
....kWoooWWk....
.....kkkkkk.....
................
................
................''',
'''
................
................
................
................
....kkkkkk......
...kHHBBBBk.....
..kHBBBBBBbk....
..kBxxBBxxbk....
..kBxxBBxxbk....
..kBBBxxBBbk....
...kbBBBBbk.....
...kBkBkBkk.....
....kkkkkk......
................
................
................''',
'''
................
................
................
....P......P....
.....P.....P..P.
.....p.P....P.P.
......pP....p.P.
......p.P...pp..
.......p.P...p..
.......p.p...p..
........pp......
.........p......
................
................
................
................''',
'''
................
................
................
..........kk....
.........kHBk...
...kk...kBbk....
..kHBk.kBbk.....
...kBbkBbk......
....kBBbk.......
....kBbBBk......
...kBbk.kBbk....
..kHBk...kBbk...
...kk.....kBk...
...........k....
................
................''',
]

def circle():
    c=Canvas(112,80,PAL)
    cx,cy=56,40
    for y in range(80):
        for x in range(112):
            d=math.hypot((x+0.5-cx),(y+0.5-cy))
            if 31<=d<33: c.px(x,y,'P')
            elif 33<=d<34: c.px(x,y,'p')
            elif 25.5<=d<26.5: c.px(x,y,'p')
    # 마름모
    pts=[(56,15),(81,40),(56,65),(31,40)]
    for k in range(4):
        x0,y0=pts[k]; x1,y1=pts[(k+1)%4]
        n=max(abs(x1-x0),abs(y1-y0))
        for t in range(n+1):
            x=round(x0+(x1-x0)*t/n); y=round(y0+(y1-y0)*t/n); c.px(x,y,'P'); c.px(x+(1 if x1>x0 else -1) if k%2==0 else x,y,'p')
    # 가운데 십자와 가로대
    # 가운데 놀 발자국
    ellipse_fill(c,56,45,7,5.5,lambda x,y,v:'P' if v<0.7 else 'p')
    for (tx,ty) in [(46,36),(52,32),(60,32),(66,36)]:
        ellipse_fill(c,tx,ty,2.6,3.2,lambda x,y,v:'P' if v<0.6 else 'p')
        c.px(tx+(1 if tx>56 else -1),ty-4,'p')
    # 네 방향 작은 표식
    for (x,y) in [(56,4),(56,75),(20,40),(92,40)]:
        c.rect(x-1,y-1,x+1,y+1,'P'); c.px(x,y,'p')
    # 튄 핏방울 몇 개
    for (x,y) in [(24,18),(88,62),(91,20),(19,63),(70,9)]:
        c.px(x,y,'p'); c.px(x+1,y,'P')
    return c.img()

def build():
    A2=A+'custom_tiles/gnoll_arena.png'
    old=Image.open(A2).convert('RGBA')
    out=Image.new('RGBA',(256,256),(0,0,0,0))
    for bx,br in ((0,False),(112,True)):
        t=throne(br)
        out.paste(t.crop((0,16,112,80)),(bx,0)); out.paste(t.crop((0,0,112,16)),(bx,64))
    out.paste(circle(),(0,80))
    out.paste(skull_post(False),(112,80)); out.paste(skull_post(True),(128,80))
    out.paste(arch(),(144,80))
    for i,g in enumerate(PROPS): out.paste(grid_img(g,PAL),(112+16*i,128))
    out.paste(skull_exit(),(0,160))
    return out
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='build':
    build().save('/home/claude/work/mapart/gnoll_arena_new.png')
