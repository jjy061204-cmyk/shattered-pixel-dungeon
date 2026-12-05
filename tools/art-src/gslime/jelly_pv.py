# 거대 슬라임 젤리 변형 미리보기: 방 → 세로 복도 → 가로 복도 (게임 코드와 같은 규칙·스프링)
from PIL import Image, ImageDraw
import math
SP = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/giant_slime.png').convert('RGBA')
FR = [SP.crop((i*28,0,i*28+28,24)) for i in range(8)]
# 맵: # 벽, . 바닥
M = ["###########",
     "#####.#####",
     "#####.#####",
     "#####.#####",
     "#.........#",
     "#.........#",
     "#.........#",
     "###########"]
Wd, Ht = len(M[0]), len(M)
def blocked(x,y): return x<0 or y<0 or x>=Wd or y>=Ht or M[y][x]=='#'
CELL=16; BW,BH=24,14; K=230; DAMP=8.5
path=[(2,5),(3,5),(4,5),(5,5),(5,4),(5,3),(5,2),(5,1),(5,2),(5,3),(5,4),(6,4),(7,4),(8,4)]
# 가로 복도를 위해 4번 줄 위쪽은 벽(복도 3·2·1번 줄 x5 외) → (6..8,4)는 위가 벽이라 납작
st=dict(w=BW,h=BH,s=0,vw=0,vh=0,vs=0,t=0)
def fit(bw,L,R,want):
    lo=-(8+L)+bw/2; hi=(8+R)-bw/2
    return (R-L)/2 if lo>hi else max(lo,min(hi,want))
SC=4; frames=[]
def render(px,py,cell,moving,frame):
    x,y=cell; L=0 if blocked(x-1,y) else 7; R=0 if blocked(x+1,y) else 7
    up=blocked(x,y-1); dn=blocked(x,y+1)
    maxW=16+L+R; maxH=16 if up else 26
    tw,th=BW,BH
    if up and dn: th=BH*0.82; tw=BW*BH/th
    if tw>maxW: a=tw*th; tw=maxW; th=a/tw
    th=min(th,maxH)
    b=math.sin(st['t']*2.6); th*=1+0.035*b; tw*=1-0.025*b
    if moving: wb=math.sin(st['t']*18); tw*=1+0.03*wb; th*=1-0.03*wb
    ts=fit(tw,L,R,0)
    dt=0.05
    for k,tk in (('w',tw),('h',th),('s',ts)):
        v='v'+k; st[v]+=(K*(tk-st[k])-DAMP*st[v])*dt; st[k]+=st[v]*dt
    st['w']=max(BW*.45,min(st['w'],maxW+1.5)); st['h']=max(BH*.5,min(st['h'],maxH+1.5)); st['s']=fit(st['w'],L,R,st['s'])
    st['t']+=dt
    im=Image.new('RGBA',(Wd*CELL,Ht*CELL),(0,0,0,255)); d=ImageDraw.Draw(im)
    for yy in range(Ht):
        for xx in range(Wd):
            c=(70,62,58) if M[yy][xx]=='#' else (120,110,95)
            d.rectangle([xx*CELL,yy*CELL,xx*CELL+15,yy*CELL+15],fill=c,outline=(60,52,48) if M[yy][xx]=='#' else (110,100,86))
    sx,sy=st['w']/BW,st['h']/BH
    fr=FR[frame]; nw,nh=max(1,round(28*sx)),max(1,round(24*sy))
    f2=fr.resize((nw,nh),Image.NEAREST)
    cx=px*CELL+8+st['s']; by=(py+1)*CELL-6
    im.alpha_composite(f2,(int(round(cx-nw/2)),int(round(by-nh))))
    frames.append(im.resize((im.width*SC,im.height*SC),Image.NEAREST))
# 진행
for _ in range(10): render(*path[0],path[0],False,0)
fi=0
for a,b in zip(path,path[1:]):
    st['vw']+= 70 if a[1]==b[1] else -30; st['vh']+= -35 if a[1]==b[1] else 45
    for i in range(5):
        p=(a[0]+(b[0]-a[0])*i/5, a[1]+(b[1]-a[1])*i/5)
        render(p[0],p[1],b,True,[0,2,3,3,2][i])
    st['vh']-=60; st['vw']+=70
    for i in range(4): render(*b,b,False,[0,1,1,0][i])
for _ in range(12): render(*path[-1],path[-1],False,[0,1,1,0][_%4])
frames[0].save('jelly.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=2)
print(len(frames))
