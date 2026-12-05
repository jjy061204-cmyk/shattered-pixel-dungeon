# 놀 제국 장치 그림 (16x16 칸, 줄마다 8칸): 0 경보 북, 1 포로 우리, 2 고철 바리케이드, 3 전투 깃발
from PIL import Image
import math
SP='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
OUT=hx('1c1009')

class Canvas:
    def __init__(s): s.px={}
    def set(s,x,y,c):
        if 0<=x<16 and 0<=y<16: s.px[(x,y)]=hx(c) if isinstance(c,str) else c
    def rect(s,x0,y0,x1,y1,c):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1): s.set(x,y,c)
    def hline(s,x0,x1,y,c):
        for x in range(x0,x1+1): s.set(x,y,c)
    def vline(s,x,y0,y1,c):
        for y in range(y0,y1+1): s.set(x,y,c)
    def ellipse(s,cx,cy,rx,ry,c):
        for x in range(16):
            for y in range(16):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1.0: s.set(x,y,c)
    def image(s, outline=True):
        im=Image.new('RGBA',(16,16),(0,0,0,0)); p=im.load()
        for (x,y),c in s.px.items(): p[x,y]=c
        if outline:
            o=Image.new('RGBA',(16,16),(0,0,0,0)); q=o.load()
            for x in range(16):
                for y in range(16):
                    if p[x,y][3]==0:
                        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                            xx,yy=x+dx,y+dy
                            if 0<=xx<16 and 0<=yy<16 and p[xx,yy][3]>0 and p[xx,yy]!=OUT:
                                q[x,y]=OUT; break
            o.alpha_composite(im); im=o
        return im

# ── 경보 북 ──
WOOD_L,WOOD,WOOD_D='#9a6234','#74461f','#4d2c12'
HIDE_L,HIDE,HIDE_D='#efdfb4','#d4bd8a','#a88f60'
ROPE='#e2cf93'; RED='#b8302a'; RED_L='#d8483b'

def drum(beat=0, broken=0):
    c=Canvas()
    # 다리
    c.vline(4,14,15,WOOD_D); c.vline(11,14,15,WOOD_D)
    if broken<2:
        # 몸통
        c.rect(3,7,12,13,WOOD)
        c.vline(3,7,13,WOOD_D); c.vline(12,7,13,WOOD_D)
        c.vline(4,7,13,WOOD_L)
        c.hline(4,11,13,WOOD_D)
        # 가운데 붉은 띠 (부족 문양)
        c.hline(3,12,10,RED); c.hline(4,11,10,RED); c.set(5,10,RED_L); c.set(9,10,RED_L)
        # 가죽 끈 (지그재그)
        for i,x in enumerate(range(4,12)):
            c.set(x, 8 if i%2==0 else 9, ROPE)
            c.set(x, 12 if i%2==0 else 11, ROPE)
        # 윗면 가죽
        top=6 - (1 if beat==1 else 0)
        if broken==0:
            c.ellipse(7.5, top, 4.6, 1.6 if beat!=1 else 1.2, HIDE)
            c.hline(5,10,top-1 if beat!=1 else top,HIDE_L)
            c.hline(4,11,top+1,HIDE_D)
            if beat==1:
                c.set(7,top,HIDE_L); c.set(8,top,HIDE_L)
        else:
            # 찢어진 가죽
            c.ellipse(7.5, 6, 4.6, 1.6, '#2a1608')
            c.set(4,6,HIDE); c.set(5,5,HIDE); c.set(11,6,HIDE); c.set(10,7,HIDE_D); c.set(6,7,HIDE_D)
    else:
        # 무너진 몸통 조각
        c.rect(2,12,7,14,WOOD); c.hline(2,7,12,WOOD_L); c.hline(3,6,13,RED)
        c.rect(9,13,13,14,WOOD_D); c.set(10,12,WOOD); c.set(12,12,HIDE_D)
        c.set(8,14,ROPE); c.set(5,11,HIDE)
    if broken==0:
        # 북채 하나가 기대 있음
        c.set(13,4,WOOD_L); c.set(13,5,WOOD); c.set(14,6,WOOD); c.set(14,7,WOOD_D); c.set(13,3,HIDE_L)
    im=c.image()
    if beat==2:
        # 울림 선
        p=im.load()
        for (x,y) in ((1,3),(2,2),(14,2),(15,3),(0,6),(15,7)):
            p[x,y]=hx('fff3c4')
    return im

# ── 포로 우리 ──
BAR_L,BAR,BAR_D='#a06a38','#7a4b22','#53300f'
def cage(blink=False, broken=0):
    c=Canvas()
    if broken==0:
        c.rect(2,3,13,14,'#1a1210')     # 어두운 안쪽
        # 짐승의 눈
        if not blink:
            c.set(6,8,'#ffd84a'); c.set(9,8,'#ffd84a'); c.set(6,9,'#c98a1a'); c.set(9,9,'#c98a1a')
        else:
            c.hline(6,6,9,'#6a4a10'); c.hline(9,9,9,'#6a4a10')
        # 위·아래 틀
        c.hline(1,14,2,BAR); c.hline(1,14,3,BAR_D); c.hline(1,14,14,BAR); c.hline(1,14,15,BAR_D)
        c.hline(2,13,2,BAR_L)
        # 세로 창살
        for x in (1,4,7,10,13):
            c.vline(x,3,14,BAR); c.vline(x,4,13,BAR_L if x in (4,10) else BAR)
        c.vline(14,3,14,BAR_D)
        # 밧줄 묶음
        c.set(4,5,ROPE); c.set(10,5,ROPE); c.set(7,12,ROPE)
    else:
        # 부서진 창살 조각들
        k=broken
        c.hline(1,6,14,BAR); c.hline(9,14,15,BAR_D)
        c.set(3,13-k,BAR_L); c.set(4,12-k,BAR); c.set(11,13-k,BAR); c.set(12,12-k,BAR_L)
        c.vline(2,11,14,BAR_D); c.vline(13,12,14,BAR)
        c.set(7,14,ROPE); c.set(8,13,BAR_L)
    return c.image()

# ── 고철 바리케이드 ──
MY_L,MY,MY_D='#ecc361','#c08e33','#8b5f1e'
MG_L,MG,MG_D='#a29c90','#6e6a62','#45423d'
def scrap(damage=0, broken=0):
    c=Canvas()
    if broken==0:
        # 아래 큰 판
        c.rect(1,10,14,14,MG); c.hline(1,14,10,MG_L); c.hline(1,14,14,MG_D)
        # 기울어진 노란 장갑판
        for i in range(8):
            c.hline(2+i//3, 9+i//3, 4+i, MY if i>0 else MY_L)
        c.hline(3,9,11,MY_D)
        # 톱니바퀴
        c.ellipse(11,7,2.4,2.4,MG); c.set(11,7,MG_D); c.set(11,4,MG); c.set(14,7,MG); c.set(11,10,MG); c.set(8,7,MG)
        c.set(10,6,MG_L)
        # 볼트
        c.set(4,12,MY_L); c.set(8,12,MY_L); c.set(12,12,MY_L)
        # 줄무늬 경고 칠
        for x in range(2,14,3): c.set(x,13,'#2a2722')
        if damage:
            # 금 가고 판 하나가 떨어져 나감
            c.set(6,6,'#2a2722'); c.set(7,7,'#2a2722'); c.set(7,8,'#2a2722'); c.set(8,9,'#2a2722')
            c.rect(12,10,14,11,'#00000000')
            for (x,y) in ((12,10),(13,10),(14,10),(13,11),(14,11)): c.px.pop((x,y),None)
    else:
        k=broken
        c.rect(1,13,6,14,MG); c.hline(1,6,13,MG_L)
        c.rect(8,14-k//2,14,14,MY_D); c.hline(8,13,14-k//2,MY)
        c.set(4,12,MY); c.set(10,12-k//2,MG_L); c.set(12,13,MG_D)
    return c.image()

# ── 전투 깃발 ──
POLE_L,POLE='#b07a44','#6b4220'
FL_L,FL,FL_D='#e04a3a','#b8302a','#7a1c16'
EMB='#f3d58a'
def banner(phase=-1, fall=0):
    c=Canvas()
    if fall==0:
        # 받침과 장대
        c.rect(5,14,10,15,'#5a5a5a'); c.hline(5,10,14,'#8a8a8a')
        c.vline(7,1,13,POLE); c.vline(8,1,13,POLE_L)
        c.set(7,0,'#d8b04a'); c.set(8,0,'#f0d070')   # 장대 끝 장식
        if phase<0:
            # 늘어진 깃발
            for y in range(2,10):
                w=2 if y<8 else 1
                c.hline(9,9+w,y,FL_D if y%3==0 else FL)
            c.set(9,2,FL_L)
        else:
            # 펄럭이는 깃발 (오른쪽으로)
            off=[0,1,0][phase] if phase<3 else 0
            for y in range(2,9):
                wave=int(round(math.sin((y+phase*2)*0.9)))
                x1=14+wave
                c.hline(9,x1,y+ (1 if (phase==1 and y>5) else 0),FL)
            c.hline(9,13,2,FL_L)
            # 앞발 문양
            c.set(11,4,EMB); c.set(12,4,EMB); c.set(11,5,EMB); c.set(12,5,EMB); c.set(10,3,EMB); c.set(13,3,EMB); c.set(11,3,EMB)
            c.hline(9,14,8,FL_D)
    else:
        # 쓰러지는 깃발
        c.rect(5,14,10,15,'#5a5a5a'); c.hline(5,10,14,'#8a8a8a')
        if fall==1:
            for i in range(10):
                c.set(7+i//2, 13-i, POLE); c.set(8+i//2,13-i,POLE_L)
            c.rect(11,4,14,8,FL)
        elif fall==2:
            for i in range(8):
                c.set(8+i, 13-i//2, POLE); c.set(8+i,12-i//2,POLE_L)
            c.rect(12,7,15,10,FL_D)
        else:
            c.hline(3,14,13,POLE); c.hline(3,14,12,POLE_L)
            c.rect(10,13,14,14,FL_D); c.hline(11,13,13,FL)
    return c.image()

frames=[
    [drum(0), drum(1), drum(2), drum(0,1), drum(0,2), drum(0,2)],
    [cage(), cage(True), cage(broken=1), cage(broken=2), cage(broken=3)],
    [scrap(), scrap(1), scrap(broken=1), scrap(broken=2), scrap(broken=3)],
    [banner(), banner(0), banner(1), banner(2), banner(fall=1), banner(fall=2), banner(fall=3)],
]
sheet=Image.new('RGBA',(128,64),(0,0,0,0))
for r,row in enumerate(frames):
    for i,f in enumerate(row): sheet.paste(f,(i*16,r*16))
sheet.save(SP+'gnoll_empire_props.png')
S=6
prev=Image.new('RGBA',(8*16*S+10,4*16*S+10),(58,46,38,255))
for r,row in enumerate(frames):
    for i,f in enumerate(row): prev.alpha_composite(f.resize((16*S,16*S),Image.NEAREST),(5+i*16*S,5+r*16*S))
prev.save('/home/claude/work/ge/prev_props.png'); print('ok')
