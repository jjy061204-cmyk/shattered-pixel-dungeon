import sys; sys.path.insert(0,'/home/claude/work/gs')
from kit import *
PAL={'hair':((24,64,160),(48,116,224),(112,182,255)),
     'skin':((150,196,232),(204,232,250),(238,249,255)),
     'body':((36,104,196),(78,156,240),(160,214,255)),
     'water':((40,118,210),(92,176,246),(186,232,255))}
OUT=(14,32,84)
def undine(bob=0, sway=0, curl=0, arm=0, lunge=0):
    c=C(); o=lambda pts:[(x+lunge, y+bob) for x,y in pts]
    lo=lambda pts,k=1:[(x+lunge+(sway*k if y>12 else 0), y+bob) for x,y in pts]
    # 뒤로 흘러내리는 긴 머리
    c.poly(lo([(11,3),(15,1),(20,2),(22,6),(21,11),(19,13),(15,15),(13,20),(11,25),(8,29),(5,28),(6,24),(8,17),(9,9)]),'hair')
    # 팔(뒤쪽)
    c.line(lo([(14,14),(12,18),(12,21)],0.5),'skin',2)
    # 몸(물빛 드레스)과 물결 치마
    c.poly(o([(14,13),(19,13),(20,17),(19,20),(14,20),(13,17)]),'body')
    c.poly([(x+(curl if y>24 else 0),y) for x,y in o([(14,19),(19,19),(22,23),(23,27),(21,30),(16,31),(12,30),(10,28),(13,28),(16,27),(17,25),(15,22)])],'water')
    # 목·얼굴
    c.poly(o([(16,11),(18,11),(18,14),(16,14)]),'skin')
    c.ell(17+lunge,8+bob,4.2,4.6,'skin')
    # 앞머리와 귀 옆으로 내려오는 머리
    c.poly(o([(12,6),(13,3),(16,2),(20,3),(22,5),(22,8),(21,7),(19,5),(17,6),(15,5),(14,7),(13,10)]),'hair')
    c.line(lo([(22,6),(22.5,11),(21.5,15)],0.5),'hair',2)
    # 앞쪽 팔
    c.line(o([(19,14),(21,17+arm),(22,19+arm*2)]),'skin',2)
    im=shade_render(c,PAL,OUT,alpha={'water':225})
    E=(26,46,120); Ei=(70,130,230); W=(255,255,255)
    H=(150,205,255)
    pts={(17+lunge,8+bob):E,(17+lunge,9+bob):Ei,(20+lunge,8+bob):E,(20+lunge,9+bob):Ei,(20+lunge,7+bob):(60,80,150),(17+lunge,7+bob):(60,80,150),
         (15+lunge,3+bob):H,(16+lunge,3+bob):H,(17+lunge,2+bob):H,(13+lunge,5+bob):H,
         (11+lunge,11+bob):H,(10+lunge+sway,15+bob):H,(10+lunge+sway,16+bob):H,(9+lunge+sway,21+bob):H,(8+lunge+sway,24+bob):H,
         (19+lunge,11+bob):(226,128,164),(21+lunge,10+bob):(244,190,214),(15+lunge,10+bob):(244,200,220),
         (17+lunge-1+sway,22+bob):W,(19+lunge,26+bob):W,(13+lunge,26+bob+0):(220,240,255),(10+sway+lunge,19+bob):(170,215,255)}
    return pix(im,pts)
if __name__=='__main__':
    preview([undine(),undine(-1,1,1),undine(0,-1,-1,-1),undine(0,0,0,0,2)],'/home/claude/work/gs/undine_pv.png',8)
