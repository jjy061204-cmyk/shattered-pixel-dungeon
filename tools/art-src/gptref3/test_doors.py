from compose import *
from PIL import Image
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
def door_scenes(sheet):
    out=[]
    # 앞문 (가로 벽 가운데): 0행 벽 윗면(내부), 1행 벽면 + 문, 2행 바닥
    for raised, over in [(112,224),(113,225),(114,224)]:
        base={}; top={}
        for x in range(3):
            base[(x,0)]=144; base[(x,2)]=0
        base[(0,1)]=80; base[(2,1)]=80; base[(1,1)]=raised
        top[(1,0)]=over
        out.append(scene(sheet,3,3,base,top))
    # 옆문 (세로 벽 가운데): 가운데 열이 벽, 1행에 문
    for side, over in [(227,212),(None,208),(228,216)]:
        base={}; top={}
        for y in range(3):
            base[(0,y)]=0; base[(2,y)]=0
        base[(1,0)]=144+0; base[(1,2)]=80
        base[(1,1)]=116
        if side is not None: top[(1,1)]=side
        top[(1,0)]=over
        out.append(scene(sheet,3,3,base,top))
    return out
vc=Sheet(A+'tiles_vampire_castle.png',24)
city=Sheet(A+'tiles_city.png',16)
row=Image.new('RGBA',(6*80,72+60),(40,40,50,255))
for k,im in enumerate(door_scenes(vc)): row.alpha_composite(im,(k*80,0))
for k,im in enumerate(door_scenes(city)): row.alpha_composite(im,(k*80,80))
row.resize((row.width*3,row.height*3),Image.NEAREST).save('/tmp/doors_test.png')
