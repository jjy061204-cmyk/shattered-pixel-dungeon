from PIL import Image
P={'W':(244,238,246),'w':(190,180,200),'R':(232,48,72),'r':(150,20,40),'d':(90,10,24),'Y':(255,214,90),'y':(200,140,40),'K':(20,6,10),'p':(255,150,160)}
EDICT=[
"................",
"...Y..Y..Y..Y...",
"...YY.YY.YY.YY..",
"...YYYYYYYYYY...",
"...YRYYRYYRYY...",
"...yyyyyyyyyy...",
"................",
"..R..........R..",
".R..RR....RR..R.",
".R.R..R..R..R.R.",
"R..R...RR...R..R",
"R..R..........R.",
".R..R......R..R.",
"..R..RRRRRR..R..",
"...RR......RR...",
"................",
]
EDICT=[
"................",
"..Y...YY...Y....",
"..YY.YYYY.YY....",
"..YYYYYYYYYY....",
"..YRYYRRYYRY....",
"..yyyyyyyyyy....",
"................",
".....RRRR.......",
"...RR....RR.....",
"..R..RRRR..R....",
".R..R....R..R...",
".R.R..RR..R.R...",
".R.R..RR..R.R...",
".R..R....R..R...",
"..R..RRRR..R....",
"...RR....RR.....",
]
# shift right by 2 to center
EDICT=[('..'+r)[:16] for r in EDICT]
RETINUE=[
"......Y..Y......",
"......YYYY......",
"......yyyy......",
"................",
"R.R.......R.R...",
"RRR..R.R..RRR...",
"RWRRRRRRRRRWR...",
".RRRRpRpRRRR....",
"..RRRRRRRRR.....",
"....R...R.......",
"..........R.R...",
".......R.RRRR.R.",
".......RRRWRRRRR",
"........RRRpRpRR",
".........RRRRRR.",
"...........R..R.",
]
CATACLYSM=[
"W.......W.......",
".W.......W....W.",
"..R.......R....W",
"...R.......R....",
"....R.......R..R",
".....R.......R.R",
"......R.......R.",
".......R........",
"................",
"........R.......",
"...R...RRR..R...",
"..RRR.RRRRRRRR..",
".RRRRRRRRRRRRRR.",
"RRrrRRRrRRRrrRRR",
"rrrrrrrrrrrrrrrr",
"................",
]
THRONE=[
".....YYYYYY.....",
"....YRRRRRRY....",
"....YRRRRRRY....",
"....YRRYYRRY....",
"....YRRRRRRY....",
"....YRRRRRRY....",
"....YRRRRRRY....",
"..YYYYYYYYYYYY..",
"..YWWWWWWWWWWY..",
"..YyyyyyyyyyyY..",
"..Y..........Y..",
"..Y..........Y..",
"..y..........y..",
"..y..........y..",
"................",
"................",
]
def glyph(rows):
    im=Image.new('RGBA',(16,16),(0,0,0,0))
    for y,r in enumerate(rows):
        assert len(r)==16,(y,r,len(r))
        for x,c in enumerate(r):
            if c in P: im.putpixel((x,y),P[c]+(255,))
    # dark outline for readability on bg
    out=im.copy()
    for y in range(16):
        for x in range(16):
            if im.getpixel((x,y))[3]==0:
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<16 and 0<=yy<16 and im.getpixel((xx,yy))[3]>0:
                        out.putpixel((x,y),(20,4,8,255)); break
    return out
G=[glyph(r) for r in (EDICT,RETINUE,CATACLYSM,THRONE)]
def with_bg(g,bg):
    b=Image.new('RGBA',(16,16),bg+(255,)); b.alpha_composite(g); return b
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
hi=Image.open(A+'hero_icons.png').convert('RGBA')
for k,g in enumerate(G):
    for idx,img in ((151+k, with_bg(g,(64,8,24))), (183+k, g)):
        hi.paste(Image.new('RGBA',(16,16),(0,0,0,0)),((idx%8)*16,(idx//8)*16))
        hi.paste(img,((idx%8)*16,(idx//8)*16))
hi.save(A+'hero_icons.png')
ti=Image.open(A+'talent_icons.png').convert('RGBA')
for k,(g,bg) in enumerate(zip(G[1:],[(60,20,50),(90,30,50),(50,36,70)])):
    idx=334+k
    ti.paste(with_bg(g,bg),((idx%32)*16,(idx//32)*16))
ti.save(A+'talent_icons.png')
pv=Image.new('RGBA',(8*17*6,2*17*6),(30,30,30,255))
for k,g in enumerate(G):
    pv.alpha_composite(with_bg(g,(64,8,24)).resize((96,96),Image.NEAREST),(k*102,0))
for k,(g,bg) in enumerate(zip(G[1:],[(60,20,50),(90,30,50),(50,36,70)])):
    pv.alpha_composite(with_bg(g,bg).resize((96,96),Image.NEAREST),(k*102,102))
pv.save('pv.png')
