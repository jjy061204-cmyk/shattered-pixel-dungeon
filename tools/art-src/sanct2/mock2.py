from PIL import Image, ImageDraw, ImageFont
T=Image.open('tiles_sanctuary.png').convert('RGBA')
WT=Image.open('water_sanctuary.png').convert('RGBA')
GOL=Image.open('sanctuary_golems.png').convert('RGBA')
COL=Image.open('sanctuary_colossus.png').convert('RGBA')
GATE=Image.open('sanctuary_gate.png').convert('RGBA')
RUNE=Image.open('sanctuary_rune.png').convert('RGBA')
def t(i): return T.crop(((i%16)*16,(i//16)*16,(i%16)*16+16,(i//16)*16+16))
cols,rows=14,10
im=Image.new('RGBA',(cols*16,rows*16),(0,0,0,255))
def put(x,y,i): im.alpha_composite(t(i),(x*16,y*16))
# 방 테두리: 위쪽 벽 두 줄, 양옆 벽
for x in range(cols):
    put(x,0,144); put(x,1,[80,81,82,83][x%4] if x%6 else 84)
for y in range(2,rows):
    for x in range(cols):
        put(x,y,[0,6,12,0,6,0,12,1][(x*5+y*3)%8])
# 특수 바닥 + 룬 원
for y in range(4,7):
    for x in range(6,9): put(x,y,4)
im.alpha_composite(RUNE,(6*16,4*16))
# 게이트
im.alpha_composite(GATE.crop((0,16,16,32)),(7*16,5*16)); im.alpha_composite(GATE.crop((0,0,16,16)),(7*16,4*16))
# 풀, 물
for (x,y) in ((1,7),(2,7),(1,8),(2,8),(3,8)): put(x,y,2)
put(2,6,66)
for (x,y) in ((11,7),(12,7),(11,8),(12,8)): im.alpha_composite(WT.crop((0,0,16,16)),(x*16,y*16))
# 석상, 오벨리스크, 화로, 받침대
put(1,3,128); put(1,2,240); put(12,3,129); put(12,2,241)
put(4,3,130); put(4,2,242); put(9,3,130); put(9,2,242)
put(3,6,131); put(3,5,243); put(10,6,131); put(10,5,243)
put(5,8,20)
# 몬스터
def mob(img,fx,fw,fh,row,x,y):
    im.alpha_composite(img.crop((fx*fw,row*fh,fx*fw+fw,row*fh+fh)),(x,y))
mob(GOL,0,20,20,0,4*16-2,6*16-4)
mob(GOL,6,20,20,1,8*16+6,7*16-4)
mob(GOL,0,20,20,2,10*16-2,3*16-6)
im.alpha_composite(COL.crop((0,0,32,32)),(6*16,7*16-16))
big=im.resize((im.width*4,im.height*4),Image.NEAREST)
big.save('scene_prev.png')
# 몬스터 시트 크게
fr=[]
pv=Image.new('RGBA',(9*24+40+9*36,3*24+8),(46,50,42,255))
for r in range(3):
    for i in range(9):
        pv.alpha_composite(GOL.crop((i*20,r*20,i*20+20,r*20+20)),(i*24,r*24+4))
for i in range(9):
    pv.alpha_composite(COL.crop((i*32,0,i*32+32,32)),(9*24+20+i*36,20))
pv=pv.resize((pv.width*4,pv.height*4),Image.NEAREST); pv.save('mobs_prev.png')
