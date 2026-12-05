from PIL import Image, ImageDraw, ImageFont
import glob
im=Image.open('yog_fragment5.png'); F=192
N=(im.width//F)*(im.height//F)
fr=[im.crop(((i%16)*F,(i//16)*F,(i%16)*F+F,(i//16)*F+F)) for i in range(N)]
fonts=glob.glob('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
font=ImageFont.truetype(fonts[0],14,index=1)
SC=1.5
seq=[]
def add(name,idx,fps,rep=1):
    for _ in range(rep):
        for i in idx: seq.append((name,i,int(1000/fps)))
R=lambda a,n: list(range(a,a+n))
add('등장: 틈에서 조각이 모여 줄에 끌려 일어남',[137,136,135,134,133,132,131,130,129,128,127,126,125,142,143,143,144,145,146],12)
add('대기',R(0,24),9,2)
add('돌진 (1판 그대로)',[24,25,26,27,26,27,28,28,29],14)
add('베기',[30,31,31,32,33,34,34,35,36]+R(37,4)+R(41,7),16)
add('조준',R(48,8),14)
add('조준 유지',[56,57,58,59]*2,8)
add('발사',R(60,9),14)
add('시간의 원',R(69,10)+R(72,7)+R(79,4),12)
add('솟구침',R(83,6),12)
add('버팀 (붕괴 예고)',[89,90,91,92]*2,8)
add('내리꽂음',[93,94,95,96,96,97,98,99,100,101,102],13)
add('맞으면 움찔',R(119,6),16)
add('50%: 몸부림 (줄이 드러남)',[103,104,103,104,105,106,105,106,107,108,107,108,109,110,111,112,113,114,115,116,117,118],14)
add('벽을 부수고 돌진',[116,117,118,117,24,25,26,27,26,27,28,28,29],14)
add('25%: 허공 조각으로 풀려 틈으로',R(125,13),11)
add('숨음',[138,139,140,141]*2,6)
add('쓰러짐 (줄이 하나씩 끊어짐)',[147,148,149,150,151,152,153,154,155,156,157,158,159,159,160,161,161,162,163,164,165,166,167,168,169,170,171,172],10)
outs=[];durs=[]
W_=int(F*SC)
for (name,i,ms) in seq:
    b=Image.new('RGBA',(F,F),(28,20,42,255))
    for x in range(F):
        for y in range(162,F):
            b.putpixel((x,y),(38,30,56,255) if (x//24+y//24)%2==0 else (34,26,50,255))
    b.alpha_composite(fr[i])
    big=b.resize((W_,W_),Image.NEAREST)
    d=ImageDraw.Draw(big)
    d.text((6,4),name,font=font,fill=(230,220,255))
    outs.append(big.convert('RGB').convert('P',palette=Image.ADAPTIVE,colors=160)); durs.append(ms)
outs[0].save('yog_fragment_v3.gif',save_all=True,append_images=outs[1:],duration=durs,loop=0,disposal=2)
print(len(outs),sum(durs)/1000)
# 대표 정지 그림 (원래 크기·2배)
b=Image.new('RGBA',(F*3+20,F*2),(30,24,44,255))
t=Image.new('RGBA',(F,F),(30,24,44,255)); t.alpha_composite(fr[0])
b.paste(t,(0,F//2)); b.paste(t.resize((F*2,F*2),Image.NEAREST),(F+20,0))
b.save('yog_fragment_v3.png')
