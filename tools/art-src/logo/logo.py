from PIL import Image
import random
L={}
L['M']=["MMMM.......MMMM",
        "MMMMM.....MMMMM",
        ".MMMMM...MMMMM.",
        ".MMMMMM.MMMMMM.",
        ".MMM.MMMMM.MMM.",
        ".MMM..MMM..MMM.",
        ".MMM...M...MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        ".MMM.......MMM.",
        "MMMMM.....MMMMM",
        "MMMMM.....MMMMM"]
L['I']=["MMMMMMM",
        "MMMMMMM",
        "..MMM..",
        "..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..","..MMM..",
        "..MMM..",
        "MMMMMMM",
        "MMMMMMM"]
L['R']=["MMMMMMMMMM...",
        "MMMMMMMMMMMM.",
        ".MMM.....MMMM",
        ".MMM......MMM",
        ".MMM......MMM",
        ".MMM......MMM",
        ".MMM.....MMMM",
        ".MMMMMMMMMMM.",
        ".MMMMMMMMMM..",
        ".MMM...MMMM..",
        ".MMM....MMMM.",
        ".MMM.....MMM.",
        ".MMM.....MMMM",
        ".MMM......MMM",
        ".MMM......MMM",
        "MMMMM.....MMM",
        "MMMMM.....MMM"]
L['O']=["...MMMMMMM...",
        ".MMMMMMMMMMM.",
        "MMMM.....MMMM",
        "MMM.......MMM",
        "MMM.......MMM","MMM.......MMM","MMM.......MMM","MMM.......MMM","MMM.......MMM","MMM.......MMM","MMM.......MMM","MMM.......MMM",
        "MMM.......MMM",
        "MMM.......MMM",
        "MMMM.....MMMM",
        ".MMMMMMMMMMM.",
        "...MMMMMMM..."]
COL={'hi':(236,244,252),'lt':(198,214,230),'md':(150,170,194),'md2':(138,158,184),'sh':(102,118,146),'dk':(64,74,100)}
def word(text,gap=1):
    W=sum(len(L[c][0]) for c in text)+gap*(len(text)-1)
    H=17
    body={}
    x0=0
    for c in text:
        for y,row in enumerate(L[c]):
            for x,ch in enumerate(row):
                if ch!='.': body[(x0+x,y)]=True
        x0+=len(L[c][0])+gap
    pad=2
    im=Image.new('RGBA',(W+pad*2,H+pad*2+2),(0,0,0,0))
    rnd=random.Random(3)
    # 그림자 (아래로 2칸, 반투명)
    for (x,y) in body:
        for dy in (1,2,3):
            p=(x+pad,y+pad+dy)
            if im.getpixel(p)[3]==0: im.putpixel(p,(0,0,0,110))
    # 테두리
    for (x,y) in body:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                q=(x+dx,y+dy)
                if q not in body: im.putpixel((q[0]+pad,q[1]+pad),(10,12,20,255))
    for (x,y) in body:
        up=(x,y-1) not in body; up2=(x,y-2) not in body
        dn=(x,y+1) not in body; lf=(x-1,y) not in body
        if up: c='hi'
        elif up2 or lf: c='lt'
        elif dn: c='sh'
        elif (x,y+2) not in body: c='md2'
        else: c='md'
        # 거울 같은 사선 반사광
        if c in ('md','md2') and (x - y) % 11 in (0,1): c='lt'
        if c=='md' and rnd.random()<0.06: c='md2'
        im.putpixel((x+pad,y+pad),COL[c]+(255,))
    return im, body, pad
img,body,pad=word('MIRROR')
img.save('mirror_word.png'); print(img.size)
# 빛남 층: 각 글자를 가로지르는 사선 빛줄기
glow=Image.new('RGBA',img.size,(0,0,0,0))
for (x,y) in body:
    if (x - y) % 11 == 0: glow.putpixel((x+pad,y+pad),(150,230,255,255))
glow.save('mirror_glow.png')
bg=Image.new('RGBA',img.size,(20,20,30,255)); bg.alpha_composite(img); bg.resize((img.size[0]*6,img.size[1]*6),Image.NEAREST).save('word_prev.png')
