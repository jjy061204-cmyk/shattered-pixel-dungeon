from compose import *
from PIL import Image
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
def front(sheet, raised, over):
    base={}; top={}
    for x in range(3):
        base[(x,0)]=0; base[(x,2)]=0
    base[(0,1)]=80; base[(2,1)]=80; base[(1,1)]=raised
    top[(0,0)]=192; top[(2,0)]=192   #벽 위 테(벽 아래칸이 바닥인 칸 위)
    top[(1,0)]=over
    return scene(sheet,3,3,base,top)
def side(sheet, door_top, over):
    base={}; top={}
    for y in range(4):
        base[(0,y)]=0; base[(2,y)]=0
    base[(1,0)]=80; base[(1,1)]=88; base[(1,2)]=116; base[(1,3)]=80
    top[(1,0)]=144
    top[(1,1)]=over
    if door_top is not None: top[(1,2)]=door_top
    return scene(sheet,3,4,base,top)
def all_doors(sheet):
    f=[front(sheet,112,224), front(sheet,113,225), front(sheet,114,224)]
    s=[side(sheet,227,212), side(sheet,None,208), side(sheet,228,216)]
    return f,s
if __name__=='__main__':
    vc=Sheet(A+'tiles_vampire_castle.png',24); city=Sheet(A+'tiles_city.png',16)
    out=Image.new('RGBA',(6*80,100+70),(40,40,50,255))
    f,s=all_doors(vc)
    for k,im in enumerate(f+s): out.alpha_composite(im,(k*80,0))
    f,s=all_doors(city)
    for k,im in enumerate(f+s): out.alpha_composite(im,(k*80,100))
    out.resize((out.width*3,out.height*3),Image.NEAREST).save('/tmp/doors_test.png')
