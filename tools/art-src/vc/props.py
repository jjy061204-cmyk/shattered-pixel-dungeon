# 흡혈귀의 성 장치 그림 16x16 (원작 그림체: 같은 색의 어두운 테두리)
import sys, math
sys.path.insert(0,'/home/claude/work/arena')
from art import C, hx, BN0,BN1,BN2,BN3,BN4, GD1,GD2,GD3,GD4, MT1,MT2,MT3,MT4,MT5,MT6, RD0,RD1,RD2,RD3,RD4, WD1,WD2,WD3,WD4
from PIL import Image
IR0='#1c181e'; IR1='#2e2832'; IR2='#46404c'; IR3='#625a68'; IR4='#8a8290'
WX='#e8dcc0'; WX2='#c8b898'      # 초
FY='#fff2a0'; FO='#ffb040'; FR='#e05020'
OAK0='#2a1410'; OAK1='#40201a'; OAK2='#5a3024'; OAK3='#764030'

def flame(c,x,y,phase,big=False):
    h=4 if big else 3
    off=[0,1,-1][phase%3] if phase>=0 else 0
    c.p(x,y-h+ (1 if phase==1 else 0),FO); 
    for k in range(h):
        c.p(x+(off if k==0 else 0),y-k,FY if k<h-1 else FO)
    c.p(x-1,y,FR); c.p(x+1,y,FR)

def candelabra(lit, phase=0):
    c=C(16,16)
    # 받침과 기둥 (검은 쇠)
    c.rect(5,14,10,15,IR2); c.hl(5,10,14,IR3)
    c.vl(7,7,13,IR3); c.vl(8,7,13,IR2)
    # 세 갈래 팔
    c.hl(3,12,8,IR3); c.p(3,7,IR3); c.p(12,7,IR3); c.p(7,6,IR3); c.p(8,6,IR3)
    # 초 세 자루
    for x,top in ((3,4),(12,4),(7,3),(8,3)):
        c.vl(x,top,7 if x in (3,12) else 6,WX)
    c.p(8,3,WX2); c.p(8,4,WX2); c.p(8,5,WX2)
    if lit:
        for x,top in ((3,4),(12,4),(7,3)):
            flame(c, x if x!=7 else 7.5, top-1, phase)
    else:
        for x,top in ((3,4),(12,4),(7,3)): c.p(x,top-1,'#555050')
    c.outline(); return c

def brazier(lit, phase=0):
    c=C(16,16)
    c.line(4,15,6,10,IR2); c.line(11,15,9,10,IR2); c.vl(7,11,15,IR1)   # 세 다리
    c.rect(3,8,12,10,IR3); c.hl(3,12,8,IR4); c.hl(4,11,11,IR2)          # 그릇
    c.hl(4,11,7,IR1)
    if lit:
        for x in (5,7,9,10):
            h=3+((x+phase)%3)
            for k in range(h): c.p(x,6-k,FY if k<h-2 else FO)
            c.p(x+1,6,FR)
        c.hl(4,11,7,FR)
    else:
        c.hl(5,10,7,'#3a3434'); c.p(6,7,'#5a2a20'); c.p(9,7,'#5a2a20')
    c.outline(); return c

def coffin(state):
    c=C(16,16)
    # 위에서 내려다본 관 (육각형)
    pts=[(5,1),(10,1),(13,5),(11,15),(4,15),(2,5)]
    for y in range(16):
        for x in range(16):
            # 다각형 안
            inside=False; n=len(pts)
            for i in range(n):
                x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
                if (y1>y+0.5)!=(y2>y+0.5):
                    xi=x1+(y+0.5-y1)*(x2-x1)/(y2-y1)
                    if x+0.5<xi: inside=not inside
            if inside: c.p(x,y,OAK2 if x<8 else OAK1)
    # 뚜껑 테두리와 은 십자 장식 (뒤집힌)
    for y in range(3,14): c.p(7,y,OAK3)
    c.hl(5,10,5,IR4); c.vl(7,4,11,IR4); c.vl(8,4,11,IR3)
    if state==1:   # 뚜껑이 비껴 열림, 안쪽 어둠과 붉은 눈
        for y in range(2,8):
            for x in range(4,12): c.p(x,y,'#0e0808')
        c.p(6,5,RD4); c.p(9,5,RD4)
    if state==2:   # 부서짐
        for (x,y) in ((4,4),(5,9),(10,6),(9,12),(6,13)): c.p(x,y,'#0e0808'); c.p(x+1,y,'#0e0808')
        c.line(3,8,12,6,'#0e0808')
    c.outline(); return c

def chandelier(fallen=False, phase=0):
    c=C(16,16)
    if not fallen:
        # 매달린 고리 (위에서) + 초들
        c.vl(7,0,3,IR3); c.vl(8,0,3,IR2)
        for a in range(0,360,15):
            x=7.5+math.cos(math.radians(a))*5.5; y=8+math.sin(math.radians(a))*3
            c.p(x,y,GD2 if a<180 else GD1)
        for a in (0,60,120,180,240,300):
            x=7.5+math.cos(math.radians(a))*5.5; y=8+math.sin(math.radians(a))*3
            c.vl(int(round(x)),int(round(y))-2,int(round(y))-1,WX)
            c.p(int(round(x)),int(round(y))-3,FY if (a//60+phase)%2 else FO)
        c.line(7,3,3,8,IR2); c.line(8,3,12,8,IR2)
    else:
        for a in range(0,360,20):
            x=7.5+math.cos(math.radians(a))*6; y=11+math.sin(math.radians(a))*2.5
            c.p(x,y,GD1)
        for (x,y) in ((3,11),(6,9),(10,12),(12,10)): c.p(x,y,WX2)
        flame(c,7,10,phase,True); flame(c,11,11,phase+1)
    c.outline(); return c

def grail(used=False):
    c=C(16,16)
    # 돌 제단
    c.rect(2,9,13,15,'#5a5050'); c.hl(2,13,9,'#7d7068'); c.hl(2,13,15,'#3a3434')
    c.rect(3,10,12,10,'#6a6060')
    # 붉은 천
    c.rect(4,9,11,11,RD2); c.hl(4,11,9,RD3); c.p(4,12,RD1); c.p(11,12,RD1); c.p(4,13,RD1); c.p(11,13,RD1)
    if not used:
        # 성배 (금) + 핏물
        c.rect(6,3,9,5,GD3); c.hl(6,9,3,GD4); c.hl(7,8,4,RD3)
        c.vl(7,6,7,GD2); c.vl(8,6,7,GD2); c.hl(6,9,8,GD3)
    else:
        c.rect(6,6,9,8,GD1); c.hl(6,9,6,GD2)   # 쓰러진 성배
    c.outline(); return c

def lord_coffin(open_=False):
    c=coffin(1 if open_ else 0)
    # 붉은 띠 장식
    c.p(5,9,RD3); c.p(10,9,RD3); c.p(6,10,RD2); c.p(9,10,RD2)
    return c

def window(blood=False):
    c=C(16,16)
    G1,G2,G3=('#5a1018','#a02030','#e05060') if blood else ('#283c64','#4c70a8','#a8c8f0')
    # 아치형 틀
    for y in range(2,16):
        for x in range(3,13):
            top = 2 + (abs(x-7.5)>3.5)*2 + (abs(x-7.5)>2.5)
            if y>=top: c.p(x,y,G2 if (x+y)%3 else G1)
    # 납 틀 (십자와 원)
    c.vl(7,3,15,'#20181c'); c.vl(8,3,15,'#20181c'); c.hl(3,12,9,'#20181c')
    for (x,y) in ((5,6),(10,6),(5,12),(10,12)): c.p(x,y,G3)
    c.p(6,5,G3); c.p(9,5,G3)
    c.outline(); return c

def throne():
    c=C(16,16)
    c.rect(4,1,11,10,'#3a1018'); c.rect(5,2,10,9,RD1); c.rect(6,3,9,8,RD2)   # 등받이
    c.p(4,0,GD2); c.p(11,0,GD2); c.p(7,0,GD3); c.p(8,0,GD3)                    # 금 장식
    c.rect(3,10,12,12,'#3a1018'); c.hl(4,11,10,RD2); c.hl(4,11,11,RD1)        # 방석
    c.vl(3,8,15,GD1); c.vl(12,8,15,GD1); c.vl(4,13,15,'#2a0c10'); c.vl(11,13,15,'#2a0c10')
    c.hl(3,12,12,GD2)
    c.outline(); return c

frames=[candelabra(False)]+[candelabra(True,i) for i in range(3)] \
      +[brazier(False)]+[brazier(True,i) for i in range(3)] \
      +[coffin(0),coffin(1),coffin(2)] \
      +[chandelier(False,0),chandelier(False,1),chandelier(True,0)] \
      +[grail(False),grail(True)] \
      +[lord_coffin(False),lord_coffin(True),window(False),window(True),throne()]
sheet=Image.new('RGBA',(256,32),(0,0,0,0))
for i,f in enumerate(frames): sheet.alpha_composite(f.im,((i%16)*16,(i//16)*16))
sheet.save('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vc_props.png')
bg=Image.new('RGBA',sheet.size,(44,36,40,255)); bg.alpha_composite(sheet)
bg.resize((sheet.width*5,sheet.height*5),Image.NEAREST).save('/home/claude/work/vc/props_prev.png')
print(len(frames))
