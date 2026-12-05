# 놀 제국 타일·사물: GPT 그림(B·C 구역)의 무늬·모양을 게임 픽셀로, 바닥·벽은 갈색 유지
import sys; sys.path.insert(0,'.')
from px import *
import numpy as np, random
PAL={'k':'#1c100a','K':'#2a180e','w':'#3a2414','W':'#563820','o':'#7a5232','O':'#9c7048','P':'#c09060',
 'h':'#7e6048','i':'#b08565','I':'#d8a77a','J':'#efc8a0',
 'r':'#5a0713','R':'#7a1424','q':'#942030',
 'd':'#6e5a50','b':'#9b8379','B':'#cfbdae','H':'#efe9d1',
 'z':'#24242a','m':'#3c3c44','M':'#6a6a74','n':'#9a9aa4','N':'#c4c4cc',
 'a':'#8a4a1a','A':'#c87a30','e':'#e8a050',
 'f':'#c03818','F':'#f09030','y':'#ffd060','Y':'#fff0a0',
 's':'#4a4448','S':'#615b5d',
 '1':'#5b3c2a','2':'#7e6048','3':'#9f7a5d','4':'#b08565','5':'#d8a77a',
 '6':'#20140c','7':'#2c1e16','8':'#332219','9':'#37261c','0':'#3f2c21','!':'#4d372c','@':'#5a4232','x':'#120a08'}
SH=Image.open('/tmp/orig_gnoll.png').convert('RGBA')
ORIG=SH.copy()
def t(i,src=None): src=src or SH; return src.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(i,im): SH.paste(im,(i%16*16,i//16*16))
def C(w=16,h=16): return Canvas(w,h,PAL)

# ── 바닥 ──
def stone(c,x,y,w,h,body='9',hi='0',sh='8'):
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            corner=(yy in (y,y+h-1)) and (xx in (x,x+w-1))
            if corner: continue
            q=body
            if yy==y or xx==x: q=hi
            elif yy==y+h-1 or xx==x+w-1: q=sh
            c.px(xx,yy,q)
def floor(seed, stones, cracks=0, base='9'):
    c=C(); c.rect(0,0,15,15,base)
    rnd=random.Random(seed)
    for (x,y,w,h) in stones: stone(c,x,y,w,h)
    for _ in range(cracks):
        x=rnd.randint(2,12); y=rnd.randint(2,12)
        for k in range(rnd.randint(3,5)):
            c.px(x,y,'7'); x+=rnd.choice((0,1)); y+=1
    for _ in range(3):
        c.px(rnd.randint(1,14),rnd.randint(1,14),'8')
    return c.img()
F1=floor(1,[(2,3,5,4),(9,9,5,4),(10,2,3,3)])                          # B1 바닥
F2=floor(2,[(1,2,5,4),(9,1,5,4),(4,9,6,4),(12,10,3,3)])  # B2 자갈 깐 바닥
F3=floor(3,[(9,3,4,3)],cracks=3)                                      # B3 갈라진 바닥
def gravel(seed):
    c=C(); c.a=np.array(F1)
    rnd=random.Random(seed)
    for _ in range(9):
        x=rnd.randint(1,13); y=rnd.randint(1,13)
        c.px(x,y,'@'); c.px(x+1,y,'!'); c.px(x,y+1,'!'); c.px(x+1,y+1,'7')
    return c.img()
put(0,F1); put(6,F2); put(12,F3); put(1,gravel(4)); put(7,gravel(9))

# ── 벽면 (가로로 이어 붙어도 이음매 없음) ──
def wall_face(alt=False):
    c=C()
    c.hline(0,15,0,'4'); c.hline(0,15,1,'5'); c.hline(0,15,2,'3'); c.hline(0,15,3,'1')
    rows=[(4,8,(3,11) if not alt else (6,14)),(10,14,(7,15) if not alt else (2,10))]
    c.rect(0,4,15,15,'1')
    for (y0,y1,joints) in rows:
        cuts=[-1]+list(joints)+[16]
        cuts=sorted(set(cuts))
        for a,b in zip(cuts,cuts[1:]):
            x0,x1=a+1,b-1
            if x1<x0: continue
            for y in range(y0,y1+1):
                for x in range(x0,x1+1):
                    q='3'
                    if y==y0: q='4'
                    elif y==y1: q='2'
                    elif x==x0: q='4'
                    elif x==x1: q='2'
                    c.px(x%16,y,q)
    # 이음 앞뒤 칸이 이어지도록 맨 끝 열 정리
    if not alt: c.px(5,6,'2'); c.px(13,12,'2')
    else: c.px(9,7,'2'); c.px(4,12,'2')
    return c
def horned_skull(c,x,y):
    c.grid('''
k.......k
Bk.kkk.kB
kBkHBBkBk
.kBBBBBk.
.kBxBxBk.
..kBBBk..
..kbkbk..
...kkk...''',x,y)
WF=wall_face().img(); WA=wall_face(True).img()
for i in (80,81,82,83,88,89,90,91): put(i,WF)
for i in (96,97,98,99): put(i,WA)
put(48,WF); put(52,WA)
# B8: 나무 창살 판 + 뿔 해골
def deco_b8():
    c=wall_face(); 
    c.rect(2,5,10,14,'k'); c.rect(3,6,9,13,'x')
    for x in (4,6,8): c.vline(x,6,13,'W')
    c.hline(3,9,6,'o'); c.hline(3,9,13,'w')
    horned_skull(c,8,5)
    return c.img()
# B9: 붉은 가죽 깃 + 뿔 해골
def deco_b9():
    c=wall_face(True)
    c.rect(2,5,9,14,'k'); c.rect(3,5,8,13,'R'); c.vline(3,5,13,'q'); c.vline(8,5,13,'r')
    c.px(4,13,'~'); c.px(7,13,'k'); c.px(5,10,'q'); c.px(6,9,'q')
    horned_skull(c,7,5)
    return c.img()
# B10: 가죽 걸린 벽 (매달린 뼈 막대 · 가죽 · 해골)
def deco_b10(flip=False):
    c=wall_face()
    c.grid('''
.kk..........kk.
kBBk.......kkBBk
kbHk..kkk..kHBbk
.kBk.kiIik.kBBk.
.kBk.kiiik.kbBk.
.kbk.khiik.kBk..
.kBk.kiihk.kbk..
.kBk..kik..kBk..
.kbk..khk..kBk..
.kBk...k...kbk..
..k.........k...''',0,4,flip)
    c.grid('''
.kkk.
kHBBk
kxBxk
kBBbk
.kkk.''',11 if not flip else 0,2)
    return c.img()
B8=deco_b8(); B9=deco_b9()
for i in (84,85,86,87): put(i,B9)
for i in (100,101,102,103): put(i,B8)
put(49,B9); put(53,B8)
for i in (92,93,94,95): put(i,deco_b10())
for i in (108,109,110,111): put(i,deco_b10(True))
put(50,deco_b10()); put(54,deco_b10(True))

# ── 입구·출구 ──
def entrance():
    c=C(); c.a=np.array(F1)
    c.grid('''
..kk........kk..
.kOok......kOok.
.koWkkkkkkkkoWk.
.koWOOOOOOOOoWk.
.koWwwwwwwwwoWk.
.koWkkkkkkkkoWk.
.koWOOOOOOOOoWk.
.koWwwwwwwwwoWk.
.koWkkkkkkkkoWk.
.koWOOOOOOOOoWk.
.koWwwwwwwwwoWk.
.koWkkkkkkkkoWk.
.koWOOOOOOOOoWk.
.koWwwwwwwwwoWk.
.kwWk......kwWk.
..kk........kk..''',0,0)
    return c.img()
def exit_():
    c=C(); c.a=np.array(F1)
    c.grid('''
kkkkkkkkkkkkkkkk
kOOOOOOOOOOOOOOk
koWWWWWWWWWWWWwk
kwkkkkkkkkkkkkwk
koWkxxxxxxxxkoWk
koWkxxKxxKxxkoWk
koWkxxWxxWxxkoWk
koWkxxKKKKxxkoWk
koWkxxWxxWxxkoWk
koWkxxKKKKxxkoWk
koWkxxxxxxxxkoWk
koWk6666666kkoWk
koWkkkkkkkkkkoWk
kwWk........kwWk
.kk..........kk.
................''',0,0)
    return c.img()
put(16,entrance()); put(17,exit_())

# ── 땅 위 사물 (16x32: 아래 칸은 바닥 포함, 위 칸은 겹치는 부분) ──
def obj(grid, lower, upper, flatidx=None, floor_im=F1):
    full=grid_img(grid,PAL)
    can=Image.new('RGBA',(16,32),(0,0,0,0)); can.alpha_composite(full,(0,32-full.height))
    lo=floor_im.copy(); lo.alpha_composite(can.crop((0,16,16,32)))
    put(lower,lo); put(upper,can.crop((0,0,16,16)))
    if flatidx is not None:
        f=floor_im.copy(); f.alpha_composite(can.crop((0,14,16,30)).resize((16,16),Image.NEAREST)); put(flatidx,f)
TENT='''
...kk....kk.....
....kk..kk......
.....kWWk.......
.....kooK.......
....kkWwkk......
....kIk.kIk.....
...kIIIkIIik....
...kIIRiIiik....
..kIIiRRiIiik...
..kIIiiRRiiiik..
.kIIIiiiRRiiik..
.kIIiiiiiRRiiik.
kIIIiiiikRRiiik.
kIIRRiiikxkRiiik
kIRRiiikxxxkRRik
kRRiiiikxxxkiRRk
khhhhhhkxxxkhhhk
.kkkkkkkkkkkkkk.
'''
TENT2='''
...kk....kk.....
....kk..kk......
.....kWWk.......
.....kooK.......
....kkWwkk......
....kIk.kIk.....
...kIIRkRIik....
...kIIiRiiik....
..kIIIRiRiiik...
..kIIRiiiRiiik..
.kIIRiiiiiRiik..
.kIRiiiiiiiRiik.
kIIiiiikkkiiiik.
kIIiiiikxxkiiiik
kIIiiikxxxxkiiik
kIIiiikxxxxkiiik
khhhhhkxxxxkhhhk
.kkkkkkkkkkkkkk.
'''
TENT3='''
...kk....kk.....
....kk..kk......
.....kWWk.......
.....kooK.......
....kkWwkk......
....kIk.kIk.....
...kIIIkIIik....
...kIRRRRRik....
..kIIiiiiiiik...
..kIIiikkkiiik..
.kIIiikxxxkiik..
.kIIiikxIxkiiik.
kIIIiikxxxkiiik.
kIIiiiikkkiiiiik
kIRRRRRRRRRRRRik
kIIiiiiiiiiiiiik
khhhhhhhhhhhhhhk
.kkkkkkkkkkkkkk.
'''
obj(TENT,132,244); obj(TENT2,133,245); obj(TENT3,134,246)
TORCH='''
.......y........
......yFy.......
.....yFYFy......
.....fFYFf......
......fFf.......
....kkkkkkk.....
....kMnnnMk.....
.....kmMmk......
......kok.......
......kWk.......
......koWk......
......kWk.......
......kok.......
......kWk.......
......koWk......
......kWk.......
......kok.......
......kWk.......
.....kWowk......
....kWkokWk.....
...kWk.k.kWk....
...kk.....kk....
'''
obj(TORCH,128,240,72)
CAULDRON='''
.......SS.......
......sSs.......
.......s........
......y..y......
.....yFyFy......
....yFYYFFy.....
...fFFYYFFFf....
..kfFFFFFFFfk...
.kMnnnnnnnnnMk..
.kmMMMMMMMMMmk..
.kzmmmmmmmmmzk..
.kmMmmmmmmmMmk..
.kmmMMMMMMMmmk..
..kzmmmmmmmzk...
...kkzzzzzkk....
...kmk...kmk....
..kmk.....kmk...
..kk.......kk...
'''
obj(CAULDRON,129,241,73)
SCRAP1='''
......kkkk......
.....kNnnMk.....
....kNnkkMmk....
....knkxxkMk....
....kMmkkmmk....
...kkkMmmmkkk...
..kNnnAkkkaMnk..
.kNnkkAak.kNnMk.
.knkxxkak.knkxk.
.kMmkkmkkkkMmkk.
..kkmmkNnnMkkk..
.kNnnkNnkkMmk...
kNnkkMnkxxkMk...
knkxxkMmkkmmMk..
kMmkkmkkmmmkkMk.
kkmmmkkkkkkkMmk.
.kkkkkkkkkkkkk..
'''
SCRAP2='''
....kkkkkkkk....
...kNnnnnnMMk...
..kNkkkkkkkMmk..
..knkeAAAakkmk..
..knkAeAAakkmk..
..kMkAAaaakkmk..
..kMkaaaaakkmk..
..kMmkkkkkkMmk..
..kkmmmmmmmmkk..
.kNnnk.kNnnk....
kNnkkMkNnkkMk.k.
knkxxkknkxxkkkNk
kMmkkmkMmkkmkMnk
.kmmmk.kmmmkkMmk
kkkkkkkkkkkkkkkk
'''
obj(SCRAP1,130,242,74); obj(SCRAP2,131,243,75)
FENCE='''
.kk...kk...kk...
kOok.kOok.kOok..
koWk.koWk.koWk..
kkkkkkkkkkkkkkkk
OOOOOOOOOOOOOOOO
ooooooooooooooow
WWWWWWWWWWWWWWWw
kkkkkkkkkkkkkkkk
koWk.koWk.koWk..
koWk.koWk.koWk..
kkkkkkkkkkkkkkkk
OOOOOOOOOOOOOOOO
ooooooooooooooow
WWWWWWWWWWWWWWWw
kkkkkkkkkkkkkkkk
koWk.koWk.koWk..
koWk.koWk.koWk..
kwWk.kwWk.kwWk..
.kk...kk...kk...
'''
obj(FENCE,121,233,65)
SH.save('tiles_gnoll_empire_v3.png')
if __name__=='__main__':
    ids=[0,6,12,1,7,80,96,84,100,92,108,16,17]
    pairs=[(132,244),(133,245),(134,246),(128,240),(129,241),(130,242),(131,243),(121,233)]
    s=Image.new('RGBA',((len(ids)+len(pairs))*18,34),(30,30,36,255))
    for k,i in enumerate(ids): s.alpha_composite(t(i),(k*18,16))
    for k,(l,u) in enumerate(pairs):
        s.alpha_composite(t(u),((len(ids)+k)*18,0)); s.alpha_composite(t(l),((len(ids)+k)*18,16))
    s.resize((s.width*5,s.height*5),Image.NEAREST).save('/tmp/g3.png')
