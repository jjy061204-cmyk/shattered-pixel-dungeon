from PIL import Image
import colorsys
src='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
def remap(px):
    r,g,b,a=px
    if a==0: return px
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
    hd=h*360
    if s<0.08:
        # 무채색: 살짝 보랏빛 회색
        nh=262/360; ns=min(1,s+0.10); nv=v
    elif 15<=hd<=70:
        # 따뜻한 베이지 벽돌 → 창백한 라벤더 대리석
        nh=258/360; ns=s*0.55; nv=min(1,v*1.06)
    elif 180<=hd<=260:
        # 푸른 바닥 → 깊은 보라 남색 (공허)
        nh=270/360; ns=min(1,s*1.2+0.05); nv=min(1,v*0.95)
    elif 70<hd<180:
        # 풀/초록 → 청록 빛
        nh=180/360; ns=s; nv=v
    else:
        # 붉은 계열 → 자홍
        nh=300/360; ns=s*0.9; nv=v
    rr,gg,bb=colorsys.hsv_to_rgb(nh,ns,nv)
    return (int(rr*255),int(gg*255),int(bb*255),a)
for name,out in (('tiles_city.png','tiles_sanctuary.png'),('water4.png','water_sanctuary.png')):
    im=Image.open(src+name).convert('RGBA')
    px=im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            px[x,y]=remap(px[x,y])
    im.save(out)
# 물: 보라~청록 공허 웅덩이 느낌으로 한 번 더 조정
w=Image.open('water_sanctuary.png').convert('RGBA'); px=w.load()
for y in range(w.size[1]):
    for x in range(w.size[0]):
        r,g,b,a=px[x,y]
        h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
        rr,gg,bb=colorsys.hsv_to_rgb(268/360,min(1,s*1.1+0.1),v*0.9)
        px[x,y]=(int(rr*255),int(gg*255),int(bb*255),a)
w.save('water_sanctuary.png')
im=Image.open('tiles_sanctuary.png')
w=Image.new('RGBA',(512*2+16,512),(30,30,36,255))
w.alpha_composite(Image.open(src+'tiles_city.png').convert('RGBA').resize((512,512),Image.NEAREST),(0,0))
w.alpha_composite(im.resize((512,512),Image.NEAREST),(528,0)); w.save('tiles_prev.png')
