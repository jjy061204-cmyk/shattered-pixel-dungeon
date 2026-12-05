# 놀 제국 몹 시트 (12x16 칸, 줄마다 11칸) — 원작 놀 그림을 바탕으로 색을 바꾸고 작은 장식을 더함
from PIL import Image
SP='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))

def frames(fn, w, h, row, n=11):
    im=Image.open(SP+fn).convert('RGBA')
    out=[]
    for i in range(n):
        f=im.crop((i*w,row*h,i*w+w,row*h+h))
        if h<16:
            g=Image.new('RGBA',(12,16),(0,0,0,0)); g.paste(f,(0,16-h)); f=g
        out.append(f)
    return out

def recolor(fr, mapping):
    m={hx(k):hx(v) for k,v in mapping.items()}
    out=[]
    for f in fr:
        f=f.copy(); px=f.load()
        for y in range(f.size[1]):
            for x in range(f.size[0]):
                p=px[x,y]
                if p[3]>0 and p[:3] in m: px[x,y]=m[p[:3]]+(p[3],)
        out.append(f)
    return out

# 0 척후병: 먼지빛 털 + 붉은 천
scout=recolor(frames('gnoll.png',12,15,0),{
 '#c79654':'#a8916a','#9d6c2a':'#806a46','#9b581c':'#735b38','#612e07':'#4c3b22','#f7c684':'#cdb98e','#804b1a':'#5e4a2c','#401603':'#2e2312',
 '#ddceb8':'#b0402f'})
# 1 투척병: 추방자 놀(창) 바탕, 따뜻한 갈색 털 + 붉은 전투 칠
jav=recolor(frames('gnoll.png',12,15,1),{
 '#868686':'#b8844c','#5f5f5f':'#93602f','#575757':'#86572b','#494949':'#6e4524','#313131':'#4c2d13','#202020':'#331c0b','#121212':'#1d0f05'})
# 2 고철 갑주 놀: 무장한 브루트 바탕, 녹슨 DM 장갑(누런 금속) + 어두운 기계 부품
scrap=recolor(frames('brute.png',12,16,1),{
 '#919191':'#e3b552','#6f6f6f':'#b9872f','#525252':'#8b5f1e','#4a4a4a':'#704b17','#303030':'#4b310d',
 '#cc1414':'#5b5852','#ff0202':'#827d73','#ff1919':'#827d73','#a30202':'#45423d','#6c0101':'#33302c'})
# 3 백부장: 브루트 바탕, 청동 투구 + 붉은 볏
cent=recolor(frames('brute.png',12,16,0),{
 '#919191':'#f2cc68','#6f6f6f':'#c99a3c','#4a4a4a':'#7a5418',
 '#525252':'#e0352a','#303030':'#951c14',
 '#ddceb8':'#a83a2c','#eba17e':'#cf5a44'})
# 4 문지기: 놀 경비병 바탕, 짙은 털
gate=recolor(frames('gnoll_guard.png',12,16,0),{
 '#be7350':'#8e6450','#964b28':'#704634','#8e3419':'#5e3424','#581606':'#3e2016','#3a0902':'#2a140c'})

def add_crest(fr):
    # 투구 꼭대기(가장 위의 칠해진 줄) 위에 붉은 볏 3칸
    out=[]
    for i,f in enumerate(fr):
        f=f.copy(); px=f.load()
        if i>=8: out.append(f); continue  # 쓰러지는 칸은 그대로
        top=None
        for y in range(16):
            xs=[x for x in range(12) if px[x,y][3]>0]
            if xs: top=(y,xs); break
        if top and top[0]>=1:
            y,xs=top; cx=(min(xs)+max(xs))//2
            for dx in (-1,0,1):
                if 0<=cx+dx<12: px[cx+dx,y-1]=hx('#d62a1e')+(255,)
            if y>=2: px[cx,y-2]=hx('#ff5a3c')+(255,)
        out.append(f)
    return out

rows=[scout,jav,scrap,cent,gate]
sheet=Image.new('RGBA',(12*16,16*len(rows)),(0,0,0,0))
for r,fr in enumerate(rows):
    for i,f in enumerate(fr): sheet.paste(f,(i*12,r*16))
sheet.save(SP+'gnoll_empire.png')

# 미리보기
S=5
prev=Image.new('RGBA',(11*12*S+10,len(rows)*16*S+10),(46,40,36,255))
for r,fr in enumerate(rows):
    for i,f in enumerate(fr):
        prev.alpha_composite(f.resize((12*S,16*S),Image.NEAREST),(5+i*12*S,5+r*16*S))
prev.save('/home/claude/work/ge/prev_mobs.png')
print('ok', sheet.size)
