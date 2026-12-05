import sys, math
sys.path.insert(0,'/home/claude/work/arena')
from art import *

FW,FH=20,30
def base(c):
    # 해골을 괸 고철 받침
    c.rect(4,26,15,29,MT2); c.hl(4,15,26,MT3); c.hl(4,15,29,MT1)
    c.pmap(3,22,[".bbbb.","bwkkwb","bbbbbb",".nbbn."],{'b':BN3,'w':BN4,'k':MT0,'n':BN1})
    c.pmap(11,23,[".bbbb.","bkbbkb","bbbbbb"],{'b':BN2,'k':MT0})
def pole(c,top=6):
    c.vl(9,top,27,WD2); c.vl(10,top,27,WD3)
def topskull(c):
    sk=C(16,13); skull(sk,0,0)
    small=sk.im.resize((12,10),Image.NEAREST)
    c.im.alpha_composite(small,(4,0)); c.px=c.im.load()
def cloth(c, phase, active, wave=1.0, drop=0):
    red=(RD2,RD1,RD3) if active else (RD1,RD0,RD2)
    c.hl(3,16,9+drop,WD3)
    for y in range(10+drop,24+drop):
        off=int(round(math.sin(phase+ (y-10)*0.5)*wave*((y-9)/14)))
        for x in range(4,16):
            if x in (9,10): continue
            yy=y-drop
            if yy>=21 and abs(x-9.5)<(yy-20)*1.8: continue
            col=red[0]
            if x in (4,15): col=GD2 if active else red[1]
            elif (x+y)%7==0: col=red[1]
            c.p(x+off,y,col)
        # 발톱 문양
    for k in range(3):
        c.line(6+k*3,19+drop,8+k*3,12+drop,BN4 if active else BN2)

def frame(kind,i):
    c=C(FW,FH)
    if kind=='idle':
        pole(c); base(c); topskull(c)
        # 감긴 깃발 (늘어짐)
        for y in range(10,22):
            c.hl(8,11,y,RD1 if y%3 else RD0)
        c.hl(7,12,10,WD3)
    elif kind=='wave':
        pole(c); base(c); topskull(c)
        cloth(c, i*2.1, True, wave=1.4)
    elif kind=='die':
        # 기울며 쓰러짐
        tmp=C(FW,FH); pole(tmp); topskull(tmp); cloth(tmp,0,False,0)
        ang=[25,50,72][i]
        rot=tmp.im.rotate(-ang, resample=Image.NEAREST, center=(10,27))
        c.im.alpha_composite(rot); c.px=c.im.load(); base(c)
    c.outline(OUT)
    return c

frames=[frame('idle',0)]+[frame('wave',i) for i in range(3)]+[frame('die',i) for i in range(3)]
sheet=Image.new('RGBA',(FW*len(frames),FH))
for i,f in enumerate(frames): sheet.alpha_composite(f.im,(i*FW,0))
sheet.save('/home/claude/work/arena/war_banner.png')
bg=Image.new('RGBA',sheet.size,(55,40,30,255)); bg.alpha_composite(sheet)
bg.resize((sheet.width*6,sheet.height*6),Image.NEAREST).save('/home/claude/work/arena/war_banner_prev.png')
