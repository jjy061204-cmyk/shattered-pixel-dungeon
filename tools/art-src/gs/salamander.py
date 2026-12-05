import sys; sys.path.insert(0,'/home/claude/work/gs')
from kit import *
PAL={'skin':((150,30,12),(222,72,28),(255,140,60)),
     'far':((110,22,10),(170,46,18),(200,70,30)),
     'belly':((214,140,56),(255,196,90),(255,234,150)),
     'flame':((255,110,24),(255,194,56),(255,246,176))}
def OUT(m): return (176,46,8) if m=='flame' else (84,14,6)
def salamander(bob=0, step=0, flick=0, lunge=0, mouth=0):
    c=C(); o=lambda pts,dx=0,dy=0:[(x+lunge+dx,y+bob+dy) for x,y in pts]
    # 먼 쪽 다리
    c.line(o([(13,21),(14,26-(step==2))]),'far',2); c.line(o([(23,20),(25,25-(step==1))]),'far',2)
    # 꼬리: 왼쪽으로 뻗었다 위로 말림
    c.line(o([(10,19),(6,21),(3,19),(2,15)]),'skin',3)
    c.line(o([(2,15),(3,11)]),'skin',2)
    # 몸통·목·머리
    c.ell(15+lunge,19+bob,8,4.6,'skin')
    c.poly(o([(20,15),(24,12),(27,15),(24,21),(20,21)]),'skin')
    c.ell(25+lunge,14+bob,4.6,3.6,'skin')
    c.poly(o([(26,12),(30,14),(31,16-mouth),(27,17)]),'skin')
    if mouth: c.poly(o([(26,17),(30,18),(29,19),(26,19)]),'skin')
    # 배
    c.ell(15+lunge,21.5+bob,7,2.2,'belly',clip=lambda x,y:c.m.get((x,y))=='skin')
    # 가까운 쪽 다리
    c.line(o([(10,21),(8,26-(step==1))]),'skin',2); c.line(o([(20,21),(21,26-(step==2))]),'skin',2)
    # 등의 불꽃 볏과 꼬리 끝 불꽃 (flick: 일렁임)
    for i,(x,y) in enumerate([(9,14),(12,13),(15,13),(18,13),(21,12),(24,10)]):
        h=3+((i+flick)%2)
        c.poly(o([(x-1.5,y+1.5),(x+1.5,y+1.5),(x+0.5-((i+flick)%2),y+1.5-h)]),'flame')
    c.poly(o([(1,12),(5,12),(4,7-flick),(3,9),(2,5+flick)]),'flame')
    im=shade_render(c,PAL,OUT)
    pts={(26+lunge,13+bob):(255,236,120),(27+lunge,13+bob):(30,8,0),(30+lunge,15+bob):(120,24,8)}
    if mouth: pts.update({(31+lunge,18+bob):(255,240,170),(30+lunge,18+bob):(255,200,80)})
    return pix(im,pts)
if __name__=='__main__':
    preview([salamander(),salamander(0,1,1),salamander(-1,2,0),salamander(0,0,1,2,1)],'/home/claude/work/gs/sal_pv.png',8)
