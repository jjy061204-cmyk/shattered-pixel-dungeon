# 흡혈귀의 성 타일: 11~12층은 원작 동굴을 핏줄이 번진 검붉은 동굴로, 13~15층은 원작 드워프 도시를 검붉은 고딕 성으로
import colorsys
from PIL import Image
ENV='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'

def hsv(p):
    r,g,b=[v/255 for v in p[:3]]; h,s,v=colorsys.rgb_to_hsv(r,g,b); return h*360,s,v
def rgb(h,s,v,a):
    r,g,b=colorsys.hsv_to_rgb((h%360)/360,max(0,min(1,s)),max(0,min(1,v))); return (int(r*255),int(g*255),int(b*255),a)

def cave(p):
    h,s,v=hsv(p); a=p[3]
    if s>0.45 and 35<=h<=65 and v>0.5:          # 금맥 → 핏줄
        return rgb(352, 0.75, v*0.75, a)
    if 70<=h<=170 and s>0.2:                      # 풀 → 시든 검붉은 이끼
        return rgb(345, s*0.6, v*0.55, a)
    # 바위·흙: 어둡고 붉은 보랏빛
    return rgb(340, min(0.35, s*0.6+0.06), v*0.62, a)

def castle(p):
    h,s,v=hsv(p); a=p[3]
    if 170<=h<=265 and s>0.12:                    # 푸른 바닥 타일 → 진홍 카펫·돌
        return rgb(350, min(0.7, s*1.3+0.15), v*0.7, a)
    if 70<=h<=170 and s>0.2:                      # 풀 → 검붉은 이끼
        return rgb(345, s*0.6, v*0.5, a)
    if s>0.5 and 35<=h<=65 and v>0.55:            # 금빛 장식은 바랜 금
        return rgb(42, s*0.7, v*0.75, a)
    if 15<=h<=60 and s<0.5:                       # 황토빛 벽돌 → 검붉은 돌
        return rgb(348, 0.18, v*0.48, a)
    return rgb(h if s>0.1 else 345, s*0.8, v*0.6, a)

def convert(src, dst, fn):
    im=Image.open(ENV+src).convert('RGBA'); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            p=px[x,y]
            if p[3]==0: continue
            px[x,y]=fn(p)
    im.save(ENV+dst); return im

def blood(p):
    h,s,v=hsv(p); return rgb(352, 0.72, v*0.55, p[3])

a=convert('tiles_caves.png','tiles_vampire_cave.png',cave)
b=convert('tiles_city.png','tiles_vampire_castle.png',castle)
c=convert('water2.png','water_blood.png',blood)
out=Image.new('RGBA',(512+8,256),(30,30,36,255)); out.alpha_composite(a,(0,0)); out.alpha_composite(b,(264,0))
out.resize((out.width*2,out.height*2),Image.NEAREST).save('/home/claude/work/vc/tiles_prev.png')
