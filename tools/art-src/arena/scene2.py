import sys
sys.path.insert(0,'/home/claude/work/ge'); sys.path.insert(0,'/home/claude/work/arena')
from PIL import Image
exec(open('/home/claude/work/ge/scene.py').read())
import importlib, art
importlib.reload(art)

MAP = [
"#################################",
"############f.#EEE#.f############",
"############..#EEE#..############",
"############..,...,..############",
"############%.......%############",
"###############SSS###############",
"##===========##PPP##===========##",
"##=...........__T__...........=##",
"##=....,......_____......,....=##",
"##=..B.....................B..=##",
"#Gg.........,.......,.........gG#",
"##=......f......,......f......=##",
"##=...........................=##",
"##=...,...%...........%...,...=##",
"##=.,.......................,.=##",
"##=......f.............f......=##",
"#Gg.............,.............gG#",
"##=..B........,...,........B..=##",
"##=........,.........,........=##",
"##=...........................=##",
"##============#...#============##",
"################.################",
"################.################",
"##############.....##############",
"##############..<..##############",
"##############.....##############",
"#################################",
]
DECALS = {(6,8):0,(25,12):1,(8,17):2,(27,14):3,(21,18):4,(5,12):5,(12,16):6,(20,9):0,(10,19):3,(24,8):6}

def compose(broken=False, scale=3, warlord_frame=0):
    conv={'P':'=','S':'#','T':'_','G':',','g':'.','B':'.','E':'.'}
    rows=[''.join(conv.get(c,c) for c in r) for r in MAP]
    img=render(rows)
    tex=Image.open('/home/claude/work/arena/gnoll_arena.png').convert('RGBA')
    def T(x,y,w,h): return tex.crop((x,y,x+w,y+h))
    # 바닥 층 (몹 아래)
    img.alpha_composite(T(0,80,112,80),(13*16,11*16))                      # 문장
    for (cx,cy),k in DECALS.items(): img.alpha_composite(T(112+16*k,128,16,16),(cx*16,cy*16))
    img.alpha_composite(T(112 if broken else 0,0,112,64),(13*16,6*16))     # 왕좌 아래층
    for (gx,gy) in ((2,9),(2,15)): img.alpha_composite(T(112,80,16,32),(gx*16,(gy-1)*16))
    for (gx,gy) in ((30,9),(30,15)): img.alpha_composite(T(128,80,16,32),(gx*16,(gy-1)*16))
    # 몹
    wb=Image.open('/home/claude/work/arena/war_banner.png').convert('RGBA')
    for i,(bx,by) in enumerate(((5,9),(27,9),(5,17),(27,17))):
        f=wb.crop(((2 if i==0 else 0)*20,0,(3 if i==0 else 1)*20,30))
        img.alpha_composite(f,(bx*16-2, by*16+16-30))
    if not broken: put_sprite(img, warlord,24,20,warlord_frame,16,7)
    # 벽 위 층
    img.alpha_composite(T(112 if broken else 0,64,112,16),(13*16,5*16))    # 왕좌 위층
    img.alpha_composite(T(144,80,80,40),(14*16,20*16+16-40))                 # 입구 아치
    img.alpha_composite(T(0,160,80,64),(14*16,0))                              # 내려가는 곳
    return img.resize((img.width*scale,img.height*scale),Image.NEAREST)

if __name__=='__main__':
    compose(False).save('/home/claude/work/arena/scene.png')
    a=compose(False,4).crop((9*64,2*64,24*64,13*64)); a.save('/home/claude/work/arena/throne_zoom.png')
