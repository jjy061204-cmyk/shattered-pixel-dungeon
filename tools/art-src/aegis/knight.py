from eng import *
R['pl']=[(30,36,44),(54,64,74),(86,100,110),(126,142,148),(172,186,186),(214,224,218),(244,250,244)]
FW,FH=16,18
PL=R['pl']; GD=R['gd']; TL=R['tl']; CL=R['cl']
def knight(P=None, only=None):
    P=P or {}
    c=Cv(FW,FH)
    def on(n): return only is None or n in only
    by=P.get('by',0); lean=P.get('lean',0)
    fl=P.get('fl',(0,0)); bl=P.get('bl',(0,0))        # 앞다리/뒷다리 (x, 들기)
    hand=P.get('hand',(11,10)); cape=P.get('cape',0); hd=P.get('hd',0)
    # 망토
    if on('cape'):
        cp=poly([(4.5+lean,5.5+by),(8+lean,5.5+by),(6.5,12+by),(3.5-cape,15.5-abs(cape)*0.5),(1.5-cape*1.5,14.5-abs(cape)),(3-cape*0.5,9+by)])
        c.part(cp,'cl',2,grad=1.6,seed=1)
        for (x,y) in cp:
            if (x,y+1) not in cp and y>11: c.put(x,y,GD[2])
    # 뒷다리
    def leg(off,lift,base,seed):
        x0=6.5+off; top=11+by
        th=capsule(7.5,top,x0+0.8,14-lift*0.5,1.5,1.3); c.part(th,'pl',base,grad=1.2,seed=seed)
        sh=capsule(x0+0.8,14-lift*0.5,x0+0.6,16-lift,1.25,1.3); c.part(sh,'pl',base+1,grad=1.0,seed=seed+1)
        ft=rect(x0-0.4,16.6-lift,x0+2.6,17.4-lift); c.part(ft,'pl',base,grad=0.4,seed=seed+2)
        c.put(int(x0+1),int(14-lift*0.5),GD[3]); c.put(int(x0+2),int(17-lift),GD[2])
    if on('legs'):
        leg(bl[0]-0.6,bl[1],2,10)
        leg(fl[0]+0.8,fl[1],3,14)
        # 허리 갑옷 자락
        ta=poly([(5,10.5+by),(11,10.5+by),(11.5,13+by),(4.8,13+by)]); c.part(ta,'pl',3,grad=1.2,seed=20)
        for x in range(5,12): c.put(x,10+by+0.6,GD[2] if x%2 else GD[3])
        c.put(8,12+by,TL[2],True)
    # 흉갑
    if on('chest'):
        to=poly([(4.8+lean,5.5+by),(11+lean,5.5+by),(11.2+lean*0.5,8.5+by),(10.5,10.6+by),(5.4,10.6+by)])
        c.part(to,'pl',4,grad=2.0,seed=30)
        for (x,y,col) in ((9,7,TL[3]),(8,7,TL[1]),(10,7,TL[1]),(9,6,TL[1]),(9,8,TL[2])): c.put(x+lean,y+by,col,True)
        for x in (6,7,11): c.put(x+lean*0.5,9+by,GD[2])
        c.put(6+lean,6+by,GD[3])
    # 투구
    if on('helm'):
        hx=8.3+lean*1.3; hy=2.9+by+hd
        hm=ell(hx,hy,2.9,2.9)|rect(hx-2.2,hy,hx+2.6,hy+2.2)
        c.part(hm,'pl',4,grad=2.2,seed=40)
        for x in (0,1,2): c.put(hx+x,hy,(8,26,32)); 
        c.put(hx+1,hy,TL[3],True); c.put(hx+2,hy,TL[2],True)
        c.put(hx+1.6,hy+1.6,PL[1]); c.put(hx+0.4,hy+2,PL[2])
        # 금 볏과 깃
        cr=poly([(hx-2.5,hy-2.4),(hx+1.5,hy-3.2),(hx-0.5,hy-2.0),(hx-3.6,hy-0.4)]); c.part(cr,'gd',3,grad=1.2,sep=False)
        c.put(hx-3,hy-2,GD[4]); c.put(hx+2,hy-1.4,GD[3]); c.put(hx+2.4,hy+1,GD[2])
    # 어깨 + 팔
    if on('arm'):
        sh=(7.2+lean,6.8+by)
        el=ik(sh,hand,2.6,2.8,-1)
        ua=capsule(sh[0],sh[1],el[0],el[1],1.2,1.1); c.part(ua,'pl',3,grad=1.0,seed=50)
        fa=capsule(el[0],el[1],hand[0],hand[1],1.1,1.4); c.part(fa,'pl',4,grad=1.2,seed=51)
        c.put(int(hand[0]),int(hand[1]),GD[4]); c.put(int((el[0]+hand[0])/2),int((el[1]+hand[1])/2),GD[2])
    if on('pauldron'):
        pd=ell(6.6+lean,6.2+by,2.5,2.0); c.part(pd,'pl',5,grad=1.8,seed=60)
        for (x,y) in pd:
            if (x,y+1) not in pd: c.put(x,y,GD[3] if x<7 else GD[2])
        c.put(6+lean,5+by,PL[6]); c.put(7+lean,6+by,TL[2],True)
    c.spill(radius=1.6,amt=0.2)
    return c.img()

def frames():
    f=[]
    f.append(knight()); f.append(knight(dict(by=1,hand=(11,10.6),cape=0.4)))
    run=[((2.2,0),(-2.2,1)),((1.2,0),(-1,2)),((0,0),(0.8,1.5)),((-2.2,1),(2.2,0)),((-1,2),(1.2,0)),((0.8,1.5),(0,0))]
    for i,(a,b) in enumerate(run):
        f.append(knight(dict(fl=a,bl=b,by=[0,-1,0,0,-1,0][i],lean=1,cape=[1.6,2.2,1.8,1.6,2.2,1.8][i],
                             hand=[(12,9),(11,10),(9,10.5),(8,10),(9,9.5),(11,9)][i])))
    k=knight(dict(by=1,hd=1,lean=1,hand=(11,12)))
    f.append(knight(dict(by=1,hd=1,lean=1,hand=(11,12),cape=-0.5)))
    for p in (0.3,0.55,0.8,1.0): f.append(collapse(k,p,seed=5,cs=2))
    f.append(knight(dict(lean=-1,hand=(4.5,6),cape=-0.6)))
    f.append(knight(dict(lean=1.6,hand=(13.5,7),cape=1.5,fl=(1.5,0),bl=(-1,0))))
    f.append(knight(dict(lean=2,hand=(14.2,7.6),cape=2,fl=(2,0),bl=(-1.5,0))))
    f.append(knight(dict(hand=(12,10.5),lean=0.6))); f.append(knight(dict(hand=(12.4,11.6),lean=1,by=1)))
    f.append(knight(dict(by=-1,fl=(0.5,1.5),bl=(-0.5,0.5),cape=2.4,hand=(11,8))))
    f.append(knight(dict(hand=(11.5,6.5),hd=0))); f.append(knight(dict(hand=(11.5,6),hd=1)))
    assert len(f)==21
    return f
fs=frames()
sheet(fs,FW,FH,21).save('rune_aegis_hero.png')
parts=['legs','chest','arm','pauldron','cape','helm']
sheet([knight(None,only=[p]) for p in parts],FW,FH,6).save('rune_aegis_parts.png')
preview(sheet(fs,FW,FH,11),8).save('prev.png')
preview(sheet([knight(None,only=[p]) for p in parts],FW,FH,6),8).save('prev_parts.png')
