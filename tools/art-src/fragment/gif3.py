from PIL import Image, ImageDraw, ImageFont
import glob
im=Image.open('yog_fragment3.png')
N=(im.width//128)*(im.height//128)
fr=[im.crop(((i%16)*128,(i//16)*128,(i%16)*128+128,(i//16)*128+128)) for i in range(N)]
fonts=glob.glob('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
font=ImageFont.truetype(fonts[0],15,index=1) if fonts else ImageFont.load_default()
SC=2
seq=[]
def add(name,idx,fps,rep=1):
    for _ in range(rep):
        for i in idx: seq.append((name,i,int(1000/fps)))
R=lambda a,n: list(range(a,a+n))
IDLE=R(0,15)+[15,15]+R(16,8)
add('대기 (매달린 목각인형)',IDLE,10,2)
add('돌진 (1판 그대로)',[24,25,26,27,26,27,28,28,29],14)
add('대기',IDLE[:12],10)
add('베기',[30,31,31,32,33,34,35,36,37,36,37,38,39,40],18)
add('베기 뒤 흔들림',R(41,7),12)
add('시공 화살 조준',[48,49,49,50,51,51,52,53,53,54,55],14)
add('조준 유지',[56,57,58,59]*2,8)
add('발사',R(60,9),14)
add('시간의 원',R(69,9)+R(72,6)+R(78,5),12)
add('솟구침',R(83,6),12)
add('버팀 (붕괴 예고)',[89,90,91,92]*2,8)
add('내리꽂음',[93,94,95,96,97,97,98,99,100,101,102],13)
add('맞으면 움찔',R(119,6),16)
add('50%: 몸부림',[103,104,103,104,105,106,105,106,107,108,107,108,109,110,111,112,113,114,115,116,117,118],14)
add('벽을 부수고 돌진',[116,117,118,117,24,25,26,27,26,27,28,28,29],14)
add('25%: 줄이 풀려 틈으로',R(125,13),11)
add('숨음',[138,139,140,141]*2,6)
add('귀환',[137,136,135,134,133,132,131,142,143,144,145],12)
add('대기',IDLE[:10],10)
add('쓰러짐 (줄이 하나씩 끊어짐)',[146,147,148,149,150,151,152,153,154,155,156,157,158,158,159,160,160,161,162,163,164,165,166,167,168,169,170,171],10)
outs=[];durs=[]
for (name,i,ms) in seq:
    b=Image.new('RGBA',(128,128),(28,20,42,255))
    for x in range(128):
        for y in range(108,128):
            b.putpixel((x,y),(38,30,56,255) if (x//16+y//16)%2==0 else (34,26,50,255))
    b.alpha_composite(fr[i])
    big=b.resize((128*SC,128*SC),Image.NEAREST)
    d=ImageDraw.Draw(big)
    d.text((8,6),name,font=font,fill=(230,220,255))
    outs.append(big.convert('RGB').convert('P',palette=Image.ADAPTIVE,colors=128)); durs.append(ms)
outs[0].save('yog_fragment_128.gif',save_all=True,append_images=outs[1:],duration=durs,loop=0,disposal=2)
print(len(outs), sum(durs)/1000)
