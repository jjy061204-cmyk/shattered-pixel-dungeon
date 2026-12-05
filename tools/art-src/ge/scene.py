from PIL import Image
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
tiles=Image.open(ROOT+'environment/tiles_gnoll_empire.png').convert('RGBA')
mobs=Image.open(ROOT+'sprites/gnoll_empire.png').convert('RGBA')
props=Image.open(ROOT+'sprites/gnoll_empire_props.png').convert('RGBA')
warlord=Image.open(ROOT+'sprites/gnoll_warlord.png').convert('RGBA')
brute=Image.open(ROOT+'sprites/brute.png').convert('RGBA')
shaman=Image.open(ROOT+'sprites/shaman.png').convert('RGBA')
def T(tx,ty): return tiles.crop(((tx-1)*16,(ty-1)*16,tx*16,ty*16))
OBJ={'=':((10,8),(10,15)),'^':((11,8),(11,15)),'v':((12,8),(12,15)),'t':((1,9),(1,16)),'f':((2,9),(2,16)),'%':((3,9),(3,16)),'&':((4,9),(4,16))}
BASE={'.':(1,1),',':(2,1),'_':(5,1),'"':(3,1),'<':(1,2),'>':(2,2),'#':(1,4),'B':(2,4),'+':(9,4)}
def render(rows):
    H=len(rows); W=len(rows[0])
    img=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for y,row in enumerate(rows):
        for x,ch in enumerate(row):
            img.paste(T(*BASE.get(ch,(1,1))),(x*16,y*16))
    for y,row in enumerate(rows):
        for x,ch in enumerate(row):
            if ch in OBJ:
                r,o=OBJ[ch]
                img.paste(T(*r),(x*16,y*16))
                if y>0: img.alpha_composite(T(*o),(x*16,(y-1)*16))
    return img
def put_sprite(img, sheet, fw, fh, frame, cx, cy, row=0, per_row=None, flip=False):
    per_row = per_row or (sheet.size[0]//fw)
    sx=(frame%per_row)*fw; sy=(row*fh) if row else (frame//per_row)*fh
    f=sheet.crop((sx,sy,sx+fw,sy+fh))
    if flip: f=f.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(f,(cx*16+(16-fw)//2, cy*16+16-fh))
