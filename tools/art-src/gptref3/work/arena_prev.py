import sys; sys.path.insert(0,'/home/claude/work/gptref3'); sys.path.insert(0,'/home/claude/work/gptref3/work')
from PIL import Image
from compose import Sheet
import minirender as mr
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
MAP=["#################################","############f.#EEE#.f############","############..#EEE#..############","############..,...,..############","############%.......%############","###############SSS###############","##===========##PPP##===========##","##=...........__T__...........=##","##=....,......_____......,....=##","##=..B.....................B..=##","#Gg.........,.......,.........gG#","##=......f......,......f......=##","##=...........................=##","##=...,...%...........%...,...=##","##=.,.......................,.=##","##=......f.............f......=##","#Gg.............,.............gG#","##=..B........,...,........B..=##","##=........,.........,........=##","##=...........................=##","##============#...#============##","################.################","################.################","##############.....##############","##############..<..##############","##############.....##############","#################################"]
PY,AH=144,60
import os
SHEET=os.environ.get('GSHEET',A+'tiles_gnoll_empire.png')
conv={'#':'#','S':'#','=':'P','P':'P','_':'_','T':'_','f':'F','%':'S','B':'.','G':'.','g':'.','E':'.','<':'<',',':',','.':'.'}
def render(arena_path, broken=False, rows=(0,27)):
    sh=Sheet(SHEET,16)
    m=[''.join(conv[c] for c in r) for r in MAP]
    base=mr.render(sh,m,floor=0)
    ar=Image.open(arena_path).convert('RGBA')
    S=16
    def put(tx,ty,w,h,x,y): base.alpha_composite(ar.crop((tx,ty,tx+w,ty+h)),(x,y))
    put(0,80,112,80,13*S,11*S)
    DEC=[(6,8,0),(25,12,1),(8,17,2),(27,14,3),(21,18,4),(5,12,5),(12,16,6),(20,9,0),(10,19,3),(24,8,6)]
    for d in DEC: put(112+16*d[2],PY,16,16,d[0]*S,d[1]*S)
    put(0,208,80,16,14*S,3*S); put(16,160,48,48,15*S,0); put(0,192,16,16,14*S,2*S); put(64,192,16,16,18*S,2*S)
    put(112 if broken else 0,0,112,64,13*S,6*S)
    for g in [(2,10),(2,16),(30,10),(30,16)]:
        put(112 if g[0]<16 else 128,80,16,32,g[0]*S,(g[1]-2)*S)
    put(112 if broken else 0,64,112,16,13*S,5*S)
    put(144,80,80,AH,14*S,21*S-AH)
    put(0,160,16,32,14*S,0); put(64,160,16,32,18*S,0)
    return base.crop((0,rows[0]*S,33*S,rows[1]*S))
if __name__=='__main__':
    p=sys.argv[1] if len(sys.argv)>1 else A+'custom_tiles/gnoll_arena.png'
    out=sys.argv[2] if len(sys.argv)>2 else 'work/prev.png'
    a=render(p,False,(0,13)); b=render(p,True,(0,13)); c=render(p,False,(13,27))
    W=a.width
    s=Image.new('RGBA',(W, a.height+b.height+c.height+20),(0,0,0,255))
    s.alpha_composite(a,(0,0)); s.alpha_composite(b,(0,a.height+10)); s.alpha_composite(c,(0,a.height+b.height+20))
    s=s.crop((8*16,0,25*16,s.height))
    s.resize((s.width*3,s.height*3),Image.NEAREST).save(out)
