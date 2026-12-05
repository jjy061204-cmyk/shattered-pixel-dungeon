from PIL import Image, ImageDraw, ImageFont
import glob
im=Image.open('yog_fragment.png')
fr=[im.crop(((i%16)*64,(i//16)*64,(i%16)*64+64,(i//16)*64+64)) for i in range(69)]
fonts=glob.glob('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')+glob.glob('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')+glob.glob('/usr/share/fonts/opentype/noto/*Sans*CJK*.ttc')
font=ImageFont.truetype(fonts[0],15,index=1) if fonts else ImageFont.load_default()
SC=4
seq=[]
def add(name,idx,ms=90,rep=1):
    for _ in range(rep):
        for i in idx: seq.append((name,i,ms))
I=list(range(0,8))
add('대기',I,110,2)
add('돌진',[8,9,10,11,10,11,12,13],70)
add('대기',I,110)
add('베기',[14,15,16,16,17,18,19,19,20,21,22],65)
add('대기',I[:4],110)
add('시공 화살 조준',[23,24]+[25,26]*4,90)
add('발사',[27,28,29,30],80)
add('시간의 원',[31,32]+[33,34,35,36]*2,90)
add('발판 붕괴',[37,38]+[39,38]*3+[40,41,42,43],85)
add('분열: 시공 왜곡',[44,45,46,47,48,49,50],80)
add('숨음',[51,52,53,54]*2,120)
add('귀환',[50,49,48,47,46,45,44],70)
add('대기',I,110)
add('쓰러짐',list(range(55,69)),110)
outs=[];durs=[]
for (name,i,ms) in seq:
    b=Image.new('RGBA',(64,64),(28,20,42,255))
    # 바닥 발판 느낌
    for x in range(64):
        for y in range(54,64):
            if (x//8+y//8)%2==0: b.putpixel((x,y),(38,30,56,255))
            else: b.putpixel((x,y),(34,26,50,255))
    b.alpha_composite(fr[i])
    big=b.resize((64*SC,64*SC),Image.NEAREST)
    d=ImageDraw.Draw(big)
    d.text((8,6),name,font=font,fill=(230,220,255))
    outs.append(big.convert('RGB').convert('P',palette=Image.ADAPTIVE,colors=128)); durs.append(ms)
outs[0].save('yog_fragment_preview.gif',save_all=True,append_images=outs[1:],duration=durs,loop=0,disposal=2)
print(len(outs))
