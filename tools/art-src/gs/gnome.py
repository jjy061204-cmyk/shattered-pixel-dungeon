import sys; sys.path.insert(0,'/home/claude/work/gs')
from kit import *
PAL={'cap':((104,98,92),(158,150,138),(208,200,186)),
     'moss':((56,116,48),(98,164,68),(158,210,108)),
     'skin':((196,138,94),(232,184,136),(250,214,170)),
     'nose':((176,98,68),(212,128,94),(240,168,128)),
     'beard':((66,126,56),(114,178,82),(170,224,120)),
     'tunic':((98,62,32),(142,94,50),(184,130,80)),
     'boot':((58,38,22),(88,58,34),(120,84,52)),
     'wood':((98,68,38),(138,98,58),(178,138,88)),
     'stone':((96,92,90),(140,136,130),(190,186,178))}
OUT=(44,30,18)
def gnome(bob=0, step=0, swing=0, lunge=0, squash=0):
    c=C(); o=lambda pts,dx=0,dy=0:[(x+lunge+dx,y+bob+dy) for x,y in pts]
    # 망치 (swing: 0 들고 있음, 1 치켜듦, 2 내려침)
    hx,hy=[(25,18),(24,13),(28,21)][swing]
    c.line(o([(24,22),(hx,hy)]),'wood',1)
    c.poly(o([(hx-2,hy-2),(hx+2,hy-2),(hx+2,hy+1),(hx-2,hy+1)]),'stone')
    # 다리·장화 (step: 번갈아 디딤)
    c.poly(o([(11,26),(15,26),(15,30-(step==1)),(10,30-(step==1))]),'boot')
    c.poly(o([(18,26),(22,26),(23,30-(step==2)),(18,30-(step==2))]),'boot')
    # 몸통 튜닉
    c.poly(o([(9,19),(23,19),(24,25),(22,27),(10,27),(8,25)],0,squash),'tunic')
    # 손
    c.ell(24+lunge,22+bob,1.6,1.6,'skin')
    # 얼굴과 이끼 수염
    c.ell(16+lunge,15+bob+squash,5.5,3.8,'skin')
    c.poly(o([(10,15),(22,15),(23,19),(20,24),(16,26),(12,24),(9,19)],0,squash),'beard')
    c.ell(17.5+lunge,16.5+bob+squash,2.2,1.7,'nose')
    # 돌 모자: 끝이 살짝 뒤로 기운 원뿔 + 이끼 띠
    c.poly(o([(13,0),(15,1),(21,9),(24,12),(8,12),(11,8)],0,squash),'cap')
    c.poly(o([(7,11),(25,11),(25,13),(7,13)],0,squash),'moss')
    im=shade_render(c,PAL,OUT)
    K=(28,20,12); B=(120,112,104); G=(250,210,90)
    y=bob+squash
    pts={(14+lunge,14+y):K,(19+lunge,14+y):K,(13+lunge,13+y):B,(14+lunge,13+y):B,(19+lunge,13+y):B,(20+lunge,13+y):B,
         (16+lunge,24+bob):G,(12+lunge,5+y):(90,86,80),(15+lunge,7+y):(90,86,80),(16+lunge,8+y):(90,86,80),
         (10+lunge,12+y):(190,236,130),(18+lunge,12+y):(190,236,130),(13+lunge,20+y):(170,224,120),(19+lunge,21+y):(170,224,120)}
    return pix(im,pts)
if __name__=='__main__':
    preview([gnome(),gnome(0,1),gnome(0,0,1,1),gnome(0,0,2,2,1)],'/home/claude/work/gs/gnome_pv.png',8)
