import sys; sys.path.insert(0,'.')
from px import *
import numpy as np
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
SH=Image.open(A+'tiles_crystal_vein.png').convert('RGBA')
ORIG=SH.copy()
def t(i,src=None): src=src or ORIG; return src.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(i,im): SH.paste(im,(i%16*16,i//16*16))
COL={'blue':['#121838','#24358a','#3d68d0','#6fb8ff','#dcf4ff'],
     'green':['#0e2a18','#1d6632','#33a04e','#62d886','#e0ffe6'],
     'red':['#2e0e0a','#862414','#d0502a','#ff9a56','#fff0d0']}
ROCK=dict(r='#3a3634',R='#55504c',s='#7a726c',S='#968c84')
def outline_px(c,col='k'):
    c.a=np.array(outline(c.img(),c.pal[col]))
def pal(color):
    o,d,m,l,h=COL[color]
    return dict(ROCK,k=o,D=d,M=m,L=l,H=h)

def shard(c,x,ybase,h,w=3,lean=0):
    for j in range(h):
        y=ybase-j
        off=round(lean*j/h)
        if j>=h-1: cols=['H']
        elif j>=h-3: cols=['H','L'] if w>=2 else ['L']
        else:
            cols={3:['L','L','M'],2:['L','M'],4:['H','L','M','D']}[w]
            if j<2: cols=[q if q!='L' else 'M' for q in cols][:-1]+['D']
        for i,q in enumerate(cols): c.px(x+off+i,y,q)
def rubble(c,x0,x1,ytop,ybot):
    # 결정 밑동의 바위 더미
    import random
    rnd=random.Random(x0*7+ytop)
    for y in range(ytop,ybot+1):
        span=(y-ytop)*2+2
        cx=(x0+x1)//2
        for x in range(max(x0,cx-span),min(x1,cx+span)+1):
            c.px(x,y,'R')
    # 둥근 돌 덩어리 하이라이트
    for (bx,by) in [(x0+2,ytop+2),((x0+x1)//2+1,ytop+1),(x1-3,ytop+3)]:
        c.px(bx,by,'s'); c.px(bx+1,by,'S'); c.px(bx,by+1,'s'); c.px(bx+1,by+1,'R'); c.px(bx+2,by+1,'r')
    c.hline(x0,x1,ybot,'r')

def pillar(color,var):
    c=Canvas(16,32,pal(color))
    if var==0:
        shard(c,6,28,13,4,0); shard(c,2,28,9,3,-2); shard(c,10,28,11,3,2); shard(c,13,29,6,2,1)
        rubble(c,1,14,25,31)
        c.px(2,30,'D'); c.px(3,29,'L')
    else:
        shard(c,5,28,12,3,-1); shard(c,9,27,11,3,1); shard(c,2,29,7,2,-1); shard(c,12,28,8,2,2)
        rubble(c,1,14,26,31)
        c.px(13,30,'L')
    outline_px(c,'k')
    return c.img()

def sprouts(color,var,broken=False):
    c=Canvas(16,32,pal(color))
    if not broken:
        if var==0:
            shard(c,2,29,5,2,-1); shard(c,5,29,8,3,0); shard(c,9,30,6,2,1); shard(c,12,29,4,2,1)
        else:
            shard(c,3,30,6,2,-1); shard(c,7,29,9,3,1); shard(c,11,30,5,2,1)
        for (x,y) in [(1,31),(8,31),(14,31)]: c.px(x,y,'R'); c.px(x+1,y,'s')
    else:
        for x,h in [(2,2),(5,3),(9,2),(12,2)]:
            for j in range(h): c.px(x,31-j,'L'); c.px(x+1,31-j,'D')
        for (x,y) in [(4,27),(8,28),(11,26),(14,29)]: c.px(x,y,'L'); c.px(x+1,y,'M')
        for (x,y) in [(1,30),(7,30),(13,31)]: c.px(x,y,'R'); c.px(x+1,y,'s')
    outline_px(c,'k')
    return c.img()

def compose(obj,floor):
    lo=floor.copy(); lo.alpha_composite(obj.crop((0,16,16,32)))
    return lo, obj.crop((0,0,16,16))

def crystal_statue():
    # 원래 석상(128+240)에 결정이 반쯤 덮임
    st=Image.new('RGBA',(16,32),(0,0,0,0))
    st.paste(t(240),(0,0)); st.paste(t(128),(0,16))
    c=Canvas(16,32,pal('blue')); c.a=np.array(st)
    # 오른쪽 어깨와 밑동을 결정이 뒤덮음
    shard(c,10,22,10,3,1); shard(c,12,24,7,2,2); shard(c,8,29,6,3,0)
    shard(c,1,30,5,2,-1); shard(c,3,30,7,3,0); shard(c,12,31,5,3,1)
    im=c.img(); return im

for color,(l1,top) in (('blue',(132,244)),('green',(134,245)),('red',(136,246))):
    floor=t(0)
    for var in (0,1):
        p=pillar(color,var)
        lo,up=compose(p,floor)
        put(l1+var,lo)
        if var==0: put(top,up)
    put(76+['blue','green','red'].index(color), compose(pillar(color,0),floor)[0])
fl=t(0)
for (lo_i,up_i,var,br) in ((122,234,0,False),(125,237,1,False),(123,235,0,True),(126,238,1,True)):
    lo,up=compose(sprouts('blue',var,br),fl); put(lo_i,lo); put(up_i,up)
put(66,t(122,SH)); put(69,t(125,SH)); put(67,t(123,SH)); put(70,t(126,SH))
cs=crystal_statue()
st_floor=t(129)  # 원래 칸 바닥색 유지용
lo=t(0).copy(); lo.alpha_composite(cs.crop((0,16,16,32))); put(129,lo); put(241,cs.crop((0,0,16,16)))
put(73,lo)
SH.save('tiles_crystal_vein_new.png')
pairs=[(122,234),(125,237),(123,235),(126,238),(128,240),(129,241),(132,244),(133,244),(134,245),(135,245),(136,246),(137,246)]
s=Image.new('RGBA',(len(pairs)*18+6*18,34),(30,30,36,255))
for k,(l,u) in enumerate(pairs): s.alpha_composite(t(u,SH),(k*18,0)); s.alpha_composite(t(l,SH),(k*18,16))
for k,i in enumerate([66,69,72,73,76,77]): s.alpha_composite(t(i,SH),((len(pairs)+k)*18,16))
s.resize((s.width*5,s.height*5),Image.NEAREST).save('/tmp/cv_new.png')
