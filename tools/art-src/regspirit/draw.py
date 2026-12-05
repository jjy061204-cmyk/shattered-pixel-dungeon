from PIL import Image
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
K=(0,0,0)
def put(im,ox,oy,grid,pal):
    for y,r in enumerate(grid):
        for x,c in enumerate(r):
            if c!='.': im.putpixel((ox+x,oy+y),pal[c]+(255,))
def h(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
LIFE={'A':K,'B':h('ff6e8e'),'W':h('ffd6e0'),'C':h('c83e60')}
CRY={'blue':{'A':K,'W':h('cff2ff'),'B':h('6fb8ff'),'C':h('3a78d0')},
     'green':{'A':K,'W':h('c8ffd8'),'B':h('5fd884'),'C':h('2e9a52')},
     'red':{'A':K,'W':h('ffd0c8'),'B':h('ff6464'),'C':h('b83030')}}
LIFE_ICON=[
".AA.AA..",
"ABWABBA.",
"ABWBBCA.",
"ABBBBCA.",
".ABBCA..",
"..ACA...",
"...A....",
"........"]
CRY_ICON=[
"...AA...",
"..AWBA..",
".AWWBCA.",
".AWBBCA.",
".AWBBCA.",
".ABBCCA.",
"..AAAA..",
"........"]
# 볼트 (12x12, 북동쪽)
LIFE_BOLT=[
"............",
"........BBB.",
".......BWWWB",
"......BWWWWB",
"......BWWWWB",
"......CBWWB.",
".....C.CBB..",
"....C..C....",
"...C.C......",
"..C.........",
".C..........",
"............"]
LIFE_BOLT_PAL={'B':h('ff6e8e'),'W':h('ffe0e8'),'C':h('ff9fb4')}
CRY_BOLT=[
"............",
"..........W.",
".........WB.",
"........WBC.",
".......WBC..",
"......WBC...",
".....WBC....",
"....WBC.....",
"...BBC......",
"..BCC.......",
"..C.........",
"............"]
ic=Image.open(A+'sprites/item_icons.png').convert('RGBA')
it=Image.open(A+'sprites/items.png').convert('RGBA')
# Icons: SPIRITS2 = row 8 (y idx 7), ordinal-16 → col
for ordv,grid,pal in [(18,LIFE_ICON,LIFE),(19,CRY_ICON,CRY['blue']),(20,CRY_ICON,CRY['green']),(21,CRY_ICON,CRY['red'])]:
    col=ordv-16; x,y=col*8,7*8
    assert not ic.crop((x,y,x+8,y+8)).getbbox(), ordv
    put(ic,x,y,grid,pal)
for ordv,grid,pal in [(18,LIFE_BOLT,LIFE_BOLT_PAL),(19,CRY_BOLT,CRY['blue']),(20,CRY_BOLT,CRY['green']),(21,CRY_BOLT,CRY['red'])]:
    col=ordv-16; x,y=col*16,42*16
    assert not it.crop((x,y,x+16,y+16)).getbbox(), ordv
    put(it,x,y,grid,pal)
ic.save(A+'sprites/item_icons.png'); it.save(A+'sprites/items.png')
# text icons (7x8): 34 life, 35 crystal
ti=Image.open(A+'effects/text_icons.png').convert('RGBA')
LT=["AA.AA..","ABABBA.","ABBBCA.",".ABCA..","..AA...",".......",".......","......."]
LT=[".......",".AA.AA.","ABWABBA","ABBBBCA",".ABBCA.","..ACA..","...A...","......."]
CT=["...A...","..AWA..",".AWBCA.",".AWBCA.",".AWBCA.",".ABBCA.","..AAA..","......."]
for idx,g,pal in [(34,LT,LIFE),(35,CT,CRY['blue'])]:
    x,y=(idx%18)*7,(idx//18)*8
    assert not ti.crop((x,y,x+7,y+8)).getbbox()
    put(ti,x,y,g,pal)
ti.save(A+'effects/text_icons.png')
# preview
pv=Image.new('RGBA',(4*20+2*10,16),(60,60,70,255))
for k in range(4):
    pv.alpha_composite(ic.crop(((2+k)*8,56,(3+k)*8,64)),(k*20,0))
    pv.alpha_composite(it.crop(((2+k)*16,42*16,(3+k)*16,43*16)),(k*20+8,0))
pv.alpha_composite(ti.crop(((34%18)*7,8,(34%18)*7+14,16)),(82,0))
pv.resize((pv.width*8,pv.height*8),Image.NEAREST).save('/tmp/regspirit.png')
