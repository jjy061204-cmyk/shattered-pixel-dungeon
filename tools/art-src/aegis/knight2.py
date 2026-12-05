from PIL import Image
from eng import collapse, sheet, preview
FW,FH=20,24
PALc={'1':(30,36,54),'2':(58,70,98),'3':(98,116,150),'4':(176,198,226),'g':(120,84,30),'G':(214,168,70),'Y':(255,236,170),
     't':(18,110,120),'T':(54,214,210),'W':(212,255,250),'c':(20,120,130),'C':(70,226,220),'d':(8,14,24)}
OUT=(16,16,20,255)
def L(rows,y0=0):
    px={}
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch!='.': px[(i,y0+j)]=PALc[ch]
    return px
HELM=L([
".......T............",
"......tT.2334.......",
"......t.233344......",
"........2333344.....",
"........2dTWWWT.....",
"........12dTTT3.....",
".........12G33......"])
TORSO=L([
".........1GG1.......",
".......23333344.....",
".......23TWT334.....",
".......12TWT333.....",
"........12T333......",
"........1GTTG1......",
".......12T33T21.....",
".......12T33T21....."],7)
FLEG=L([
"..........2T33......",
"..........2T34......",
"..........1GG3......",
"..........12T3......",
"..........12T3......",
"..........12T3......",
"..........G22G......",
"..........1233T4...."],15)
BLEG=L([
"......12t2..........",
"......12t2..........",
"......1gG2..........",
"......11t2..........",
"......11t2..........",
"......11t2..........",
"......g11g..........",
"......1122t........."],15)
PAULD=L([
".....23344..........",
"....2334444.........",
"....12TWT34.........",
".....1GTG1.........."],7)
ARM=L([
".....12T3...........",
".....12T3...........",
".....G2TG...........",
".....12T4...........",
".....12T4...........",
".....GTTG...........",
"......2W4..........."],11)
ARM_FWD=L([
".........233G3344...",
".........122g2334..."],9)
ARM_BACK=L([
"..234...............",
"..G33...............",
"...233..............",
"....123............."],4)
ARM_OP=L([
".......123..........",
"........123.........",
".........G23........",
"..........234.......",
"...........34......."],11)
CAPE=L([
"..cC................",
".cCCc...............",
".cCWCc..............",
"..cCCC..............",
"...cC...............",
"....................",
"..cCc...............",
".cCWCc..............",
".cCCCc..............",
"..cCc...............",
"...c................"],5)
CAPE_FLY=L([
".cC.................",
"cCCc................",
"cCWCc...............",
".cCCC...............",
"..cC................",
"....................",
".cCc................",
"cCWCc...............",
"cCCCc...............",
".cCc................"],4)
def comp(layers, outline=True):
    px={}
    for lay,dx,dy in layers:
        for (x,y),c in lay.items(): px[(x+dx,y+dy)]=c
    im=Image.new('RGBA',(FW,FH),(0,0,0,0))
    for (x,y),c in px.items():
        if 0<=x<FW and 0<=y<FH: im.putpixel((x,y),c+(255,))
    if outline:
        o=im.copy()
        for y in range(FH):
            for x in range(FW):
                if (x,y) in px: continue
                if any((x+a,y+b) in px for a,b in ((1,0),(-1,0),(0,1),(0,-1))): o.putpixel((x,y),OUT)
        im=o
    return im
def pose(by=0,lean=0,fl=(0,0),bl=(0,0),arm=ARM,armd=(0,0),cape=CAPE,caped=(0,0),hd=(0,0)):
    return comp([(cape,caped[0],caped[1]+by),(BLEG,bl[0],bl[1]),(FLEG,fl[0],fl[1]),(TORSO,lean,by),(HELM,lean+hd[0],by+hd[1]),
                 (arm,armd[0]+lean,armd[1]+by),(PAULD,lean,by)])
def frames():
    f=[pose(), pose(by=1)]
    run=[((2,0),(-2,-1)),((1,0),(-1,-2)),((0,0),(1,-1)),((-2,-1),(2,0)),((-1,-2),(1,0)),((1,-1),(0,0))]
    for i,(a,b) in enumerate(run):
        f.append(pose(lean=1,by=[0,-1,0,0,-1,0][i],fl=a,bl=b,cape=CAPE_FLY if i%3!=0 else CAPE,caped=(-1,0) if i%3==0 else (0,0),
                      arm=ARM_OP if i in (0,5) else ARM, armd=(0,-1) if i in (0,5) else ((-1,0) if i in (2,3) else (0,0))))
    k=pose(by=1,hd=(1,1),lean=1)
    f.append(k)
    for p in (0.3,0.55,0.8,1.0): f.append(collapse(k,p,seed=5,cs=2))
    f.append(pose(lean=-1,arm=ARM_BACK,bl=(-1,0)))
    f.append(pose(lean=1,arm=ARM_FWD,armd=(0,0),fl=(1,0),cape=CAPE_FLY))
    f.append(pose(lean=2,arm=ARM_FWD,armd=(1,0),fl=(2,0),bl=(-1,0),cape=CAPE_FLY))
    f.append(pose(arm=ARM_OP)); f.append(pose(arm=ARM_OP,armd=(0,1),by=1))
    f.append(pose(by=-1,fl=(0,-1),bl=(1,-2),cape=CAPE_FLY,arm=ARM_OP,armd=(0,-2)))
    f.append(pose(arm=ARM_OP,armd=(0,-3))); f.append(pose(arm=ARM_OP,armd=(0,-3),hd=(0,1)))
    assert len(f)==21
    return f
if __name__=='__main__':
    fs=frames()
    sheet(fs,FW,FH,21).save('rune_aegis_hero.png')
    parts=[[(BLEG,0,0),(FLEG,0,0)],[(TORSO,0,0)],[(ARM,0,0)],[(PAULD,0,0)],[(CAPE,0,0)],[(HELM,0,0)]]
    sheet([comp(p) for p in parts],FW,FH,6).save('rune_aegis_parts.png')
    preview(sheet(fs,FW,FH,11),6).save('prev.png')
    preview(fs[0],16).save('prev0.png')
