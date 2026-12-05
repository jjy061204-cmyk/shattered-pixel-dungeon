from PIL import Image
C={'K':(0,0,0),'w':(255,255,255),'l':(206,212,224),'m':(138,146,166),'f':(96,110,150),
   'G':(240,210,90),'g':(196,156,40),'o':(132,100,20),'b':(60,110,220),'B':(150,200,255),
   'h':(44,52,96),'H':(78,92,150)}
px={}
# 칼날: 오른쪽 위 끝 (14,1) 부터 대각선으로 3칸 너비, 가운데 홈(f)
for i in range(9):
    y=1+i; a=13-i
    px[(a,y)]='w'; px[(a+1,y)]='f' if 1<i<8 else 'l'; px[(a+2,y)]='m'
px[(14,0)]='w' if False else None
px={k:v for k,v in px.items() if v}
px[(14,1)]='w'
# 십자 가드 (금, 가운데 파란 보석)
for (x,y) in [(1,7),(2,8),(3,9),(4,10),(5,11),(6,12),(7,13)]: px[(x,y)]='g'
for (x,y) in [(1,7),(2,8)]: px[(x,y)]='G'
px[(4,10)]='b'; px[(3,9)]='B' if False else px[(3,9)]
px[(7,13)]='o'
# 손잡이 (짙은 파랑 가죽)
for (x,y) in [(3,11),(2,12)]: px[(x,y)]='h'
px[(4,11)]='H' if (4,11) not in px else px[(4,11)]
px[(3,12)]='H' if (3,12) not in px else px[(3,12)]
# 금 손잡이 끝
px[(1,13)]='G'; px[(1,14)]='g'; px[(2,13)]='g' if (2,13) not in px else px[(2,13)]
im=Image.new('RGBA',(16,16),(0,0,0,0))
for (x,y),c in px.items():
    if 0<=x<16 and 0<=y<16: im.putpixel((x,y),C[c]+(255,))
out=im.copy()
for y in range(16):
    for x in range(16):
        if (x,y) in px: continue
        if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): out.putpixel((x,y),(0,0,0,255))
out.save('knight_sword.png'); print(out.getbbox())
ref=Image.open('longsword_ref.png')
w=Image.new('RGBA',(528,256))
for i,s in enumerate((out,ref)):
    bg=Image.new('RGBA',(16,16),(60,60,70,255)); bg.alpha_composite(s); w.paste(bg.resize((256,256),Image.NEAREST),(i*272,0))
w.save('preview.png')
