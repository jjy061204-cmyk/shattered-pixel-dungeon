from px import *
W=H=28
def colossus(leg=0,bob=0,arm='rest',glow=False):
    g=G(W,H); y0=bob
    # 다리
    g.rect(8,21,11,27,'m'); g.rect(16,21,19,27,'m')
    if leg>0: g.rect(8,25,11,27,None); g.rect(6,25,10,27,'m')
    if leg<0: g.rect(16,25,19,27,None); g.rect(17,25,21,27,'m')
    g.rect(7,27,12,27,'d') if leg<=0 else None
    g.rect(15,27,20,27,'d') if leg>=0 else None
    # 골반, 몸통, 어깨
    g.rect(8,19+y0,19,21+y0,'m')
    g.rect(7,13+y0,20,19+y0,'m')
    g.rect(5,9+y0,22,12+y0,'m')
    # 머리와 왕관 같은 볏
    g.rect(11,3+y0,16,8+y0,'m')
    g.rect(11,1+y0,11,2+y0,'s'); g.rect(13,0+y0,14,2+y0,'s'); g.rect(16,1+y0,16,2+y0,'s'); g.put(11,1+y0,'g'); g.put(13,0+y0,'g'); g.put(14,0+y0,'g'); g.put(16,1+y0,'g')
    g.rect(12,6+y0,15,6+y0,'D'); g.rect(12,6+y0,15,6+y0,'C' if glow else 'c')
    # 오른쪽 그늘과 돌 금
    for (x,y),c in list(g.p.items()):
        if c=='m' and ((x>=18 and 9<=y-y0<=21) or (x>=15 and y-y0<=8 and y-y0>=3)): g.p[(x,y)]='d' if (x+y)%3==0 else 'm'
    for (x,y) in ((9,14),(10,15),(10,16),(18,12),(17,13),(12,4),(20,17)):
        if (x,y+y0) in g.p: g.p[(x,y+y0)]='d'
    g.shade(base=('m',))
    g.rect(8,19+y0,19,19+y0,'D')
    # 어깨 룬
    for x in (7,9,18,20): g.put(x,10+y0,'c' if not glow else 'C')
    # 가슴 핵
    g.ell(13.5,15+y0,3,2.6,'D'); g.ell(13.5,15+y0,1.8,1.5,'v'); g.rect(13,14+y0,14,15+y0,'C' if glow else 'V')
    # 몸 가운데 이음새
    for y in range(13,19): g.put(13 if y%2 else 14,y+y0,'d') if y>17 else None
    # 왼팔
    g.rect(1,9+y0,3,18+y0,'m'); g.rect(0,18+y0,4,23+y0,'s'); g.rect(0,23+y0,4,23+y0,'d'); g.put(2,20+y0,'c')
    # 오른팔
    if arm=='rest':
        g.rect(24,9+y0,26,18+y0,'m'); g.rect(23,18+y0,27,23+y0,'s'); g.rect(23,23+y0,27,23+y0,'d'); g.put(25,20+y0,'c')
    elif arm=='up':
        g.rect(23,4+y0,25,10+y0,'m'); g.rect(22,0,26,4,'s'); g.put(24,2,'C')
    elif arm=='slam':
        g.rect(23,11+y0,25,20+y0,'m'); g.rect(21,22,26,27,'s'); g.rect(21,27,26,27,'d'); g.put(23,24,'C')
    im=g.img()
    if arm=='slam':
        for x,y in ((19,27),(27,26),(20,25),(27,24)):
            im.putpixel((x,y),(220,255,255,200))
    return im
fr=[colossus(), colossus(glow=True), colossus(leg=1), colossus(bob=-1), colossus(leg=-1), colossus(bob=-1),
    colossus(arm='up'), colossus(arm='up',glow=True), colossus(arm='slam',glow=True)]
fr+=[crumble(fr[0],p,11) for p in (0.15,0.35,0.55,0.75,1.0)]
out=Image.new('RGBA',(28*14,28),(0,0,0,0))
for i,f in enumerate(fr): out.alpha_composite(f,(i*28,0))
out.save('sanctuary_colossus.png')
bg=Image.new('RGBA',out.size,(70,60,96,255)); bg.alpha_composite(out)
bg.resize((out.size[0]*3,28*3),Image.NEAREST).save('boss_prev.png')
