from PIL import Image
import math
C = {'K':(24,10,40),'v':(60,26,104),'p':(128,68,214),'P':(192,138,255),'c':(120,238,255),'w':(246,240,255),
     'g':(118,108,150),'G':(206,200,230),'h':(56,34,68),'H':(104,74,124)}
S2 = math.sqrt(2)
U = (1/S2, -1/S2); N = (1/S2, 1/S2)
B = (6.0, 10.0)
def P(t, n): return (B[0] + U[0]*t + N[0]*n, B[1] + U[1]*t + N[1]*n)
def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x1,y1),(x2,y2) = poly[i], poly[i-1]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1) + x1: c = not c
    return c
def tn(x, y):
    dx, dy = x - B[0], y - B[1]
    return dx*U[0] + dy*U[1], dx*N[0] + dy*N[1]
# 조각들 (t 구간, 폭, 옆으로 어긋남)
shards = [
  [P(0.7,-1.5), P(3.7,-1.8), P(4.3,0.2), P(0.7,1.5)],
  [P(5.0,-1.9), P(7.7,-1.6), P(8.2,1.0), P(5.1,1.6)],
  [P(8.9,-1.7), P(12.1,0.0), P(9.2,1.5)],
]
px, sid = {}, {}
for s, poly in enumerate(shards):
    for y in range(16):
        for x in range(16):
            if inside(poly, x+0.5, y+0.5):
                t, n = tn(x+0.5, y+0.5)
                c = 'P' if n < -0.5 else ('p' if n < 0.45 else 'v')
                px[(x,y)] = c; sid[(x,y)] = 's%d' % s
# 날 윗면 모서리 빛
for (x,y),c in list(px.items()):
    if c == 'P' and (x, y-1) not in px and (x-1, y) not in px: px[(x,y)] = 'w'
# 각 조각 안 청록 금
for (x,y) in ((8,7),(10,4),(12,2)):
    if (x,y) in px: px[(x,y)] = 'c'
# 가드, 손잡이, 보석
for k,(x,y) in enumerate([(3,8),(4,9),(5,10),(6,11),(7,12)]): px[(x,y)] = 'G' if k<2 else 'g'; sid[(x,y)]='hilt'
for (x,y) in [(4,11),(3,12),(2,13)]: px[(x,y)] = 'h'; sid[(x,y)]='hilt'
px[(3,11)] = 'H'; px[(1,14)] = 'c'; sid[(3,11)] = sid[(1,14)] = 'hilt'
im = Image.new('RGBA',(16,16),(0,0,0,0))
for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
out = im.copy()
for y in range(16):
    for x in range(16):
        if (x,y) in px: continue
        n4 = {sid[(x+dx,y+dy)] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if (x+dx,y+dy) in sid}
        n8 = {sid[(x+dx,y+dy)] for dx in (-1,0,1) for dy in (-1,0,1) if (x+dx,y+dy) in sid}
        if not n4: continue
        if len({n for n in n8 if n.startswith('s')}) >= 2: continue
        out.putpixel((x,y),C['K']+(255,))
out.save('rift_dagger.png')
def prev(name):
    w = Image.new('RGBA',(528,256))
    for i,bgc in enumerate(((60,60,70,255),(200,190,170,255))):
        bg = Image.new('RGBA',(16,16),bgc); bg.alpha_composite(out); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
    w.save(name)
prev('preview.png')
