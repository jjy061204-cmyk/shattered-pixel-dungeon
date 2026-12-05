from PIL import Image
OUT=(0x2a,0x1a,0x12)
P={'H':(0x8a,0x5a,0x2e),'h':(0x6a,0x42,0x20),'k':(0xb0,0x7c,0x44),   # 밀짚모자
   'S':(0xd8,0xbc,0x8a),'s':(0xb8,0x9a,0x68),'x':(0x3a,0x26,0x18),'m':(0x7a,0x52,0x30),  # 자루 머리
   'T':(0x5a,0x8a,0x4a),'t':(0x3e,0x6a,0x34),'P':(0xa8,0x5a,0x48),'p':(0xd8,0xc0,0x60),   # 낡은 윗옷, 덧댄 천
   'Y':(0xf0,0xd2,0x6a),'y':(0xc8,0xa4,0x40),   # 밀짚
   'W':(0x8a,0x60,0x3a),'w':(0x6a,0x46,0x28)}   # 나무 기둥
IDLE0=[
"................",
"......hHHk......",
".....hHHHHk.....",
"...hhHHHHHHkk...",
".....sSSSSS.....",
".....sxSSxS.....",
".....sSSSSS.....",
".....smmmmS.....",
"......sSSS......",
"..Yy.tTTTTTT.yY.",
".YyttTTTTTTTTtyY",
"..Y..tTPpTTT..Y.",
".....tTTTTPT....",
"......tTTTT.....",
".......yWwY.....",
".......wWw......",
]
def shift(g,dx,rows):
    out=[]
    for i,r in enumerate(g):
        if i in rows:
            r=('.'*dx+r)[:16] if dx>0 else (r[-dx:]+'.'*(-dx))
        out.append(r)
    return out
IDLE1=shift(IDLE0,1,range(0,9))            # 바람에 머리·모자가 한 칸 기울어짐
# 쓰러짐: 기울고, 눕고, 밀짚 더미
DIE1=shift(IDLE0,1,range(0,13))
DIE2=[
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"..Y..y..........",
".hHk.YtTTTTy....",
"hHHHksSSSStTTT..",
".hHk.sxSxSTPpTWW",
".....smmmStTTTww",
"..Y..y.Yy..yY...",
"................",
]
DIE3=[
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"....y.Y..yY.y...",
"..hHkYyYytTyYw..",
".hHHHkyYyYTTyWw.",
"................",
]
def render(g):
    im=Image.new('RGBA',(16,16))
    px={}
    for y,r in enumerate(g):
        assert len(r)==16,(y,r)
        for x,c in enumerate(r):
            if c!='.': px[(x,y)]=P[c]
    out={}
    for (x,y) in px:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if q not in px and 0<=q[0]<16 and 0<=q[1]<16: out[q]=OUT
    px.update(out)
    for (x,y),c in px.items(): im.putpixel((x,y),c+(255,))
    return im
frames=[render(g) for g in (IDLE0,IDLE1,DIE1,DIE2,DIE3)]
sheet=Image.new('RGBA',(16*len(frames),16))
for i,f in enumerate(frames): sheet.paste(f,(i*16,0))
sheet.save('/home/claude/work/dummy/training_dummy.png')
pv=Image.new('RGBA',(sheet.width,16),(60,60,70,255)); pv.alpha_composite(sheet)
pv.resize((pv.width*8,128),Image.NEAREST).save('/tmp/dummy.png')
# 소환 기기 아이콘
DEV=[
"................",
"..A.........A...",
"...ABBBBBBBBA...",
"..BDDDDDDDDDDEB.",
"..BFBBBBBBBBBEB.",
"..BFBGGGGGGGBEB.",
"..BFBGHGGGHGBEB.",
"..BFBGGGGGGGBEB.",
"..BFBGIHIHIGBEB.",
"..BFBGGGGGGGBEB.",
"..BFBBBBBBBBBEB.",
"..BFEEEEEEEEEJB.",
"..BFEKEEMEELEJB.",
"..BFEEEEEEEEEJB.",
"..BEJJJJJJJJJB..",
"...BBBBBBBBBBB..",
]
DP={'A':(0xa0,0x90,0xb8),'B':(0,0,0),'D':(0xc8,0xba,0xe0),'F':(0x9a,0x88,0xb8),'E':(0x5e,0x50,0x7a),'J':(0x38,0x2e,0x4a),
    'G':(0x3a,0x14,0x4a),'H':(0xff,0x6e,0xe0),'I':(0xff,0xd2,0xf4),'K':(0xe6,0x3c,0x3c),'L':(0x46,0x82,0xf0),'M':(0xfa,0xd2,0x3c)}
ic=Image.new('RGBA',(16,16))
for y,r in enumerate(DEV):
    assert len(r)==16
    for x,c in enumerate(r):
        if c!='.': ic.putpixel((x,y),DP[c]+(255,))
ic.save('/home/claude/work/dummy/dev_summoner.png')
pv2=Image.new('RGBA',(16,16),(60,60,70,255)); pv2.alpha_composite(ic); pv2.resize((128,128),Image.NEAREST).save('/tmp/devsum.png')
