from PIL import Image
C = {'K':(24,10,40),'v':(58,24,100),'p':(126,66,212),'P':(190,134,255),'c':(120,238,255),'w':(246,240,255),
     'g':(118,108,150),'G':(206,200,230),'h':(56,34,68),'H':(104,74,124)}
GLOW = (150,120,255,150)
px, sid = {}, {}
def put(x,y,c,s): px[(x,y)] = c; sid[(x,y)] = s
# 칼날: 공간 파편 3조각
shards = [(0,2),(4,5),(7,8)]
for s,(i0,i1) in enumerate(shards):
    for i in range(i0,i1+1):
        a,b = 6+i, 9-i
        put(a,b,'P','s%d'%s); put(a+1,b,'v','s%d'%s)
        if i0 < i < i1 or (i1-i0==1 and i==i0): put(a,b-1,'p','s%d'%s)   #가운데 면
# 금빛 대신 청록 균열 빛
put(7,8,'c','s0'); put(11,3,'c','s1'); put(14,1,'w','s2'); put(13,2,'P','s2'); put(14,0,'w','s2') if False else None
# 가드와 손잡이
for k,(x,y) in enumerate([(3,8),(4,9),(5,10),(6,11),(7,12)]): put(x,y,'G' if k<2 else 'g','hilt')
for (x,y) in [(4,11),(3,12),(2,13)]: put(x,y,'h','hilt')
put(3,11,'H','hilt'); put(1,14,'c','hilt')
im = Image.new('RGBA',(16,16),(0,0,0,0))
for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
out = im.copy()
for y in range(16):
    for x in range(16):
        if (x,y) in px: continue
        near = set()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) in sid: near.add(sid[(x+dx,y+dy)])
        if not near: continue
        n8 = set()
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                if (x+dx,y+dy) in sid: n8.add(sid[(x+dx,y+dy)])
        blades = {n for n in n8 if n.startswith('s')}
        if len(blades) >= 2 or (blades and 'hilt' in near and len(near)>=2 and False):
            pass                               # 조각 사이 틈은 비워 둠
        else:
            out.putpixel((x,y),C['K']+(255,))
# 틈 한가운데 새어 나오는 빛
for (x,y) in ((9,6),(12,3)): out.putpixel((x,y),(150,230,255,200))
out.save('rift_dagger.png')
bg = Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(out)
big = bg.resize((256,256),Image.NEAREST)
bg2 = Image.new('RGBA',(16,16),(200,190,170,255)); bg2.alpha_composite(out)
w = Image.new('RGBA',(512+16,256)); w.paste(big,(0,0)); w.paste(bg2.resize((256,256),Image.NEAREST),(272,0)); w.save('preview.png')
