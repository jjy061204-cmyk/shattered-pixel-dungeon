#!/usr/bin/env python3
# Magic Knight subclass / talent / action icons (16x16 pixel art)
import sys
import numpy as np
from PIL import Image

K=(0,0,0); W=(250,244,255); S=(215,235,255); s=(150,158,180); sd=(96,104,130)
V=(196,164,255); v=(150,120,240); u=(96,70,170); P=(255,182,232)
G=(110,255,170); g=(40,160,110); C=(120,220,255); c=(60,150,210)
Y=(255,214,96); y=(200,150,50); B=(140,90,50); b=(100,64,36); R=(230,70,90)
BG_SUB=(40,36,92); BG_TAL=(44,44,90)

class Icon:
    def __init__(self, bg=None):
        self.a=np.zeros((16,16,4),np.uint8)
        if bg: self.a[:,:]=bg+(255,)
        self.bg=bg
    def p(self,x,y,col):
        if 0<=x<16 and 0<=y<16: self.a[y,x]=col+(255,)
    def isbg(self,x,y):
        if not(0<=x<16 and 0<=y<16): return False
        px=tuple(int(t) for t in self.a[y,x])
        return px[3]==0 or (self.bg and px[:3]==self.bg)
    def outline(self, mask_cols):
        # black outline (4-neighbour) around every non-bg pixel that is in mask
        pts=[(x,y) for y in range(16) for x in range(16) if not self.isbg(x,y) and tuple(int(t) for t in self.a[y,x][:3]) in mask_cols]
        add=[]
        for x,y in pts:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                if self.isbg(x+dx,y+dy): add.append((x+dx,y+dy))
        for x,y in add: self.p(x,y,K)
    def grid(self, rows, pal, ox=0, oy=0):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch in pal: self.p(ox+i,oy+j,pal[ch])

def sword(ic, x0, y0, length, blade=(S,W), guard=Y, hilt=B):
    # diagonal sword: tip at top-right, hilt bottom-left; (x0,y0) = guard centre
    for k in range(1,length+1):
        ic.p(x0+k,y0-k,blade[1]); ic.p(x0+k+1,y0-k,blade[0]) if k<length else None
        ic.p(x0+k,y0-k+1,blade[0])
    for d in (-2,-1,0,1,2): ic.p(x0+d,y0+d,guard)
    ic.p(x0-1,y0+1,hilt); ic.p(x0-2,y0+2,hilt)
    ic.p(x0-3,y0+3,guard)

def star4(ic,x,y,big=True,col=Y,core=W):
    ic.p(x,y,core)
    for d in ((1,0),(-1,0),(0,1),(0,-1)): ic.p(x+d[0],y+d[1],col)
    if big:
        for d in ((2,0),(-2,0),(0,2),(0,-2)): ic.p(x+d[0],y+d[1],col)

icons={}

# 67 starlight knight: aurora arc behind a sword, star at top-left
ic=Icon(BG_SUB)
for (x,yy),col in zip([(2,10),(2,9),(2,8),(3,7),(3,6),(4,5),(5,4),(6,3),(7,3),(8,2)],[V,V,v,C,C,C,G,G,G,G]):
    ic.p(x,yy,col); ic.p(x+1,yy+1,col if col!=G else g)
sword(ic,5,11,8)
ic.outline({S,W,Y,B})
star4(ic,3,3,big=True)
icons[67]=ic

# 68 form knight: violet clay blob turning into a hammer (left) and a sword (right)
ic=Icon(BG_SUB)
ic.grid([
"................",
"................",
"..KKKK.......K..",
"..KssK......KWK.",
"..KsSKK....KWSK.",
"..KKKsdK..KWSK..",
"......KsKKWSK...",
"......KsKWSK....",
"......KKvVK.....",
".....KvVVVvK....",
"....KvVPVVVvK...",
"....KvVVVVVuK...",
"....KuvVVvvuK...",
".....KuuuuuK....",
"......KKKKK.....",
"................",
],{'K':K,'s':s,'S':S,'d':sd,'W':W,'v':v,'V':V,'P':P,'u':u})
icons[68]=ic

# 69 phantom blade: three translucent blades fanned around a glow
ic=Icon(BG_SUB)
ic.grid([
"................",
".......K........",
"......KWK.......",
"..K...KSK...K...",
".KWK..KSK..KWK..",
".KSK..KSK..KSK..",
"..KSK.KSK.KSK...",
"..KSK.KSK.KSK...",
"...KSKKVKKSK....",
"...KYKVWVKYK....",
"....KKVWVKK.....",
"......KVK.......",
"......KYK.......",
"......KyK.......",
".......K........",
"................",
],{'K':K,'W':W,'S':V,'V':C,'Y':Y,'y':y})
icons[69]=ic

# 111 ether arts action icon (no background): star + aurora crescent
ic=Icon(None)
ic.grid([
"................",
"..........KK....",
"........KKGGK...",
".......KGGCCK...",
"......KGCCK.....",
".....KGCK.......",
".....KCVK....K..",
"....KCVK....KWK.",
"....KVK....KYWYK",
"....KVK.....KWK.",
"....KvVK.....K..",
".....KvVK.......",
"......KvVKK.....",
".......KKvvK....",
".........KK.....",
"................",
],{'K':K,'G':G,'C':C,'V':V,'v':v,'W':W,'Y':Y})
icons[111]=ic

tal={}
def T(): return Icon(BG_TAL)

# 316 ether reservoir: flask with starry violet liquid
ic=T(); ic.grid([
"................",
"......KKKK......",
"......KyyK......",
"......KSSK......",
".....KKSSKK.....",
"....KSSSSSWK....",
"...KSSSSSSSWK...",
"...KvvvvvvvSK...",
"..KvVvWvvvVvK...",
"..KvvvvvVvvvK...",
"..KvVvvvvvWvK...",
"..KvvvWvvvvvK...",
"...KvvvvvVvK....",
"....KKKKKKK.....",
"................",
"................"],{'K':K,'y':Y,'S':S,'W':W,'v':v,'V':V}); tal[316]=ic

# 317 starlight flow: a wave of stars
ic=T(); ic.grid([
"................",
"..........K.....",
".........KWK....",
"........KYWYK...",
".....C...KWK....",
"....CGC...K.....",
"...C...C........",
"..C.....C...C...",
".........C.CGC..",
"....K.....C...C.",
"...KWK..........",
"..KYWYK.....K...",
"...KWK.....KYK..",
"....K.......K...",
"................",
"................"],{'K':K,'W':W,'Y':Y,'C':C,'G':G}); tal[317]=ic

# 318 afterglow: sword with glowing trail
ic=T()
for i,col in enumerate([v,v,V,V,C,C,G,G]):
    ic.p(2+i,13-i//1 if False else 12-i//2,col)
for i in range(6): ic.p(1+i,14-i,V if i%2 else C)
sword(ic,6,11,7)
ic.outline({S,W,Y,B})
star4(ic,12,10,big=False,col=Y)
tal[318]=ic

# 319 form resonance: rings around a clay drop
ic=T(); ic.grid([
"................",
".....vvvvvv.....",
"...vv......vv...",
"..v...KKKK...v..",
".v...KVVVVK...v.",
".v..KVPVVVvK..v.",
"v...KVVVVVvK...v",
"v...KVVVVvvK...v",
"v...KvVVVvuK...v",
".v...KvvvuK...v.",
".v....KKKK....v.",
"..v..........v..",
"...vv......vv...",
".....vvvvvv.....",
"................",
"................"],{'K':K,'V':V,'P':P,'v':v,'u':u}); tal[319]=ic

# 320 shifting strike: circular arrow around a small blade
ic=T(); ic.grid([
"................",
"....GGGGG.......",
"...G.....G.K....",
"..G.......KWK...",
".G.......KWSK...",
".G......KWSK.G..",
".G.....KWSK..G..",
"GGG...KWSK...G..",
".G...KWSK....G..",
"....KYSK.....G..",
"...KYKK.....G...",
"..KBK......G....",
".KBK...GGGG.....",
"..K.....GG......",
"........G.......",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'G':G}); tal[320]=ic

# 321 ether circulation: heart with orbiting violet arrows
ic=T(); ic.grid([
"................",
"....vvv.........",
"...v....KK.KK...",
"..v....KRRKRRK..",
".v....KRWRRRRRK.",
"vvv...KRRRRRRRK.",
".v....KRRRRRRRK.",
"......KRRRRRRK..",
".......KRRRRK..v",
"........KRRK..vvv",
".........KK....v.",
"...............v",
"..............v.",
"..........vvvv..",
"................",
"................"],{'K':K,'R':R,'W':W,'v':V}); tal[321]=ic

# 322 blade genesis: small blade rising from a clay pool with a plus
ic=T(); ic.grid([
"................",
"..........K.....",
".........KWK....",
"...K....KWSK....",
"..KYK...KWSK....",
".KYYYK..KWSK....",
"..KYK...KWSK....",
"...K....KWSK....",
"........KYYK....",
"........KVVK....",
"...KKKKKVVVVKK..",
"..KvVVVVVVVVVvK.",
"..KvvVVVPVVVvvK.",
"...KuvvvvvvvuK..",
"....KKKKKKKKK...",
"................"],{'K':K,'W':W,'S':V,'Y':Y,'V':V,'v':v,'P':P,'u':u}); tal[322]=ic

# 323 keen phantoms: violet blade with a sharp white gleam
ic=T(); ic.grid([
"............K...",
"...........KWK..",
"..W.......KWVK..",
"..W......KWVK...",
"WWWWW...KWVK....",
"..W....KWVK.....",
"..W...KWVK......",
".....KWVK.......",
"....KWVK........",
"..KKWVK.........",
"..KYKK..........",
".KYYK...........",
"KBKKYK..........",
"KBK.KK..........",
".K..............",
"................"],{'K':K,'W':W,'V':V,'Y':Y,'B':B}); tal[323]=ic

# 324 shatter counter: blade breaking into shards flying back
ic=T(); ic.grid([
"................",
"..........K.....",
".........KWK..K.",
"........KWVK.KWK",
".......KWVK...K.",
"......KWVK..K...",
".....KKKK..KVK..",
"............K...",
"...K..KK........",
"..KVK.KVK.......",
"...K.KWVK.......",
"....KWVK........",
"..KKWVK.........",
"..KYKK..........",
".KYYK...........",
"KBKK............"],{'K':K,'W':W,'V':V,'Y':Y,'B':B}); tal[324]=ic


# ---- 에테르 기사 기술 아이콘 (배경 있음) ----
ic=Icon(BG_SUB); ic.grid([
"................",
"................",
"...........K....",
"..........KWK...",
".........KWWWK..",
"........KCWWWCK.",
".......vVKWWWK..",
"......vV..KWK...",
".....vV....K....",
"....vV..........",
"...vV...........",
"..vV............",
".vV.....W.......",
"vV.....WWW......",
".......W........",
"................"],{'K':K,'W':W,'C':C,'V':V,'v':v}); icons[144]=ic
ic=Icon(BG_SUB); ic.grid([
"................",
".KK.........KK..",
"KWWK.......KWWK.",
".KCWK.....KWCK..",
"..KCWK...KWCK...",
"...KCWK.KWCK....",
"....KCWKWCK.....",
"KKKKKKWWWKKKKKKK",
"WWWWWWWWWWWWWWWW",
"KKKKKKWWWKKKKKKK",
"....KCWKWCK.....",
"...KCWK.KWCK....",
"..KCWK...KWCK...",
".KCWK.....KWCK..",
"KWWK.......KWWK.",
".KK.........KK.."],{'K':K,'W':W,'C':C}); icons[145]=ic
ic=Icon(BG_SUB); ic.grid([
".......V........",
"...V...V...V....",
"....V.vvv.V.....",
".....vPPPv......",
"....vP...Pv.....",
"VVvvP..W..PvvVV.",
"....vP...Pv.....",
".....vPPPv......",
"....V.vvv.V.....",
"...V...V...V....",
".......V........",
"................",
"................",
"................",
"................",
"................"],{'V':C,'v':V,'P':P,'W':W},0,2); icons[146]=ic
ic=Icon(BG_SUB)
arc=[(3,13,V),(2,12,V),(2,11,v),(2,10,C),(2,9,C),(2,8,C),(3,7,C),(3,6,G),(4,5,G),(5,4,G),(6,3,G),(7,2,g),(8,2,g)]
for x,yv,col in arc:
    ic.p(x,yv,col); ic.p(x+1,yv,col); ic.p(x+2,yv,W if col in (C,) else col)
star4(ic,11,8,big=True,col=Y)
ic.p(13,3,W); ic.p(12,13,W); ic.p(6,13,Y)
icons[147]=ic

# ---- 비검 기사 ----
ic=Icon(BG_SUB)   # 69: flying sword with afterimages toward a target ring
ic.grid([
"................",
"..........RRR...",
".........R...R..",
".........R.K.R..",
".........R...R..",
"......K...RRR...",
".....KWK........",
"....KWSK........",
"..vKWSK.........",
".vKWSK..........",
"vKYSK...........",
"KYYK............",
"KBYK............",
"KBK.............",
".K..............",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'v':V,'R':V})
icons[69]=ic
ic=Icon(None)     # 112: throw (spinning blade + motion arcs)
ic.grid([
"................",
".........KK.....",
"........KWWK....",
".......KWSK.....",
"..v...KWSK......",
".v...KWSK.......",
"v...KWSK....V...",
"v..KYSK......V..",
"v.KYYK........V.",
".KBYK.........V.",
"KBK..........V..",
".K..........V...",
"................",
"................",
"................",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'v':V,'V':V},0,2); icons[112]=ic
ic=Icon(None)     # 113: recall (blade + returning arrow)
ic.grid([
"................",
"...........K....",
"..........KWK...",
".........KWSK...",
"........KWSK....",
".......KWSK.....",
"......KYSK......",
".....KYYK.......",
"....KBYK........",
"...KBK..........",
"....K...........",
"..V.........V...",
".VVV........V...",
"..V........V....",
"...VVVVVVVV.....",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'V':V}); icons[113]=ic

ic=T(); ic.grid([          # 322 pinning throw: blade stuck in ground with root lines
"................",
".......K........",
"......KYK.......",
".....KYYYK......",
"......KBK.......",
"......KYK.......",
"......KSK.......",
"......KWK.......",
"......KSK.......",
"......KWK.......",
"..g...KSK...g...",
"...g..KWK..g....",
"gg..g.KSK.g..gg.",
"..gggggKgggg....",
"bbbbbbbbbbbbbbbb",
"bbbbbbbbbbbbbbbb"],{'K':K,'Y':Y,'B':B,'S':S,'W':W,'g':G,'b':b}); tal[322]=ic
ic=T(); ic.grid([          # 323 whirling recall: blade inside a circular arrow
"................",
".....VVVVV......",
"...VV.....VV....",
"..V.......K.V...",
".V.......KWK.V..",
".V......KWSK.V..",
"V......KWSK...V.",
"V.....KWSK....V.",
"V....KYSK.....V.",
"V...KYYK......V.",
".V.KBYK......V..",
".VKBK.......VVV.",
"..VK.........V..",
"...VV.....VV....",
".....VVVVV......",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'V':V}); tal[323]=ic
ic=T(); ic.grid([          # 324 flash return: blade appearing in a burst of light
"......C.........",
"..C...C...C.....",
"...C..C..C......",
"....C...C...K...",
".........KKWK...",
"CCC.....KWSK....",
"........KWSK....",
".......KWSK.....",
"...C..KWSK......",
"..C..KYSK.......",
".C..KYYK........",
"....KBYK........",
"...KBK..........",
"...KK...........",
"................",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'C':C}); tal[324]=ic


# 313 clay riposte: blade sweeping back with a counter arc and a small spark
ic=T(); ic.grid([
"................",
"..VVV...........",
".V...V......K...",
"V.....V....KWK..",
"V.....V...KWSK..",
"V....VVV.KWSK...",
".V....V.KWSK....",
"..V....KWSK.....",
"......KWSK......",
"..W..KYSK.......",
".WWWKYYK........",
"..WKBYK.........",
"...KBK..........",
"..KBK...........",
"...K............",
"................"],{'K':K,'W':W,'S':S,'Y':Y,'B':B,'V':V}); tal[313]=ic

if __name__=='__main__':
    root=sys.argv[1]
    hi=Image.open(root+'/interfaces/hero_icons.png').convert('RGBA'); hw=hi.width//16
    for idx,ic in icons.items():
        im=Image.fromarray(ic.a,'RGBA')
        hi.paste(im,((idx%hw)*16,(idx//hw)*16))
    hi.save(root+'/interfaces/hero_icons.png')
    ti=Image.open(root+'/interfaces/talent_icons.png').convert('RGBA')
    rows_needed=max(tal)//32+1
    if ti.height<rows_needed*16:
        n=Image.new('RGBA',(ti.width,rows_needed*16),(0,0,0,0)); n.paste(ti,(0,0)); ti=n
    for idx,ic in tal.items():
        ti.paste(Image.fromarray(ic.a,'RGBA'),((idx%32)*16,(idx//32)*16))
    ti.save(root+'/interfaces/talent_icons.png')
    # preview
    allic=[icons[k] for k in sorted(icons)]+[tal[k] for k in sorted(tal)]
    pv=Image.new('RGBA',(len(allic)*17*6,16*6),(60,60,70,255))
    for i,ic in enumerate(allic):
        pv.alpha_composite(Image.fromarray(ic.a,'RGBA').resize((96,96),Image.NEAREST),(i*17*6,0))
    pv.save('/home/claude/work/mkicons/preview.png')
    print('ok', ti.size)
