from castle_tiles import *
F=[floor_tile(0),floor_tile(1),floor_tile(2)]
row1=[F[0],F[1],F[2],floor_deco(0),floor_deco(1),petals(F[0],0),petals(F[1],1),embers(F[0],0),carpet(0),carpet(1),img(ENTRANCE,P),img(EXIT,P),img(PEDESTAL,P)]
row2=[face('wall',False,False,False),face('wall',True,False,False),face('wall',False,True,True),face('window',False,False,False),face('tapestry',False,False,False),face('doorframe',False,False,False),face('bookshelf',False,False,False),face('bookshelf',True,False,False),door_img('closed'),door_img('locked'),door_img('crystal'),door_img('open')]
def tall(obj):
    im=blank(16,26); bg=Image.new('RGBA',(16,26),C('d')); bg.alpha_composite(obj,(0,26-obj.height)); return bg
row3=[tall(img(ARMOR,P)),tall(img(GARGOYLE,P)),tall(img(BUST,P)),tall(img(COLUMN,P)),tall(img(CAULDRON,P)),tall(img(BARRICADE,P)),tall(rose_bush(0)),tall(rose_bush(1)),tall(trampled(0)),tall(trampled(1))]
S=6
def strip(row,h=16):
    out=Image.new('RGBA',(len(row)*(16*S+6),h*S+6),(60,60,60,255))
    for i,t in enumerate(row):
        out.alpha_composite(zoom(t,S),(i*(16*S+6),3))
    return out
a=strip(row1);b=strip(row2);c=strip(row3,26)
W=max(a.width,b.width,c.width)
out=Image.new('RGBA',(W,a.height+b.height+c.height),(30,30,30,255))
out.alpha_composite(a,(0,0));out.alpha_composite(b,(0,a.height));out.alpha_composite(c,(0,a.height+b.height))
out.save('pieces.png'); print(out.size)
