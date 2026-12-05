from PIL import Image, ImageDraw, ImageFont
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
S=4
items=Image.open(A+'sprites/items.png').convert('RGBA'); icons=Image.open(A+'sprites/item_icons.png').convert('RGBA')
chrome=Image.open(A+'interfaces/chrome.png').convert('RGBA')
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(pt): return ImageFont.truetype(F, int(pt*S*0.95), index=1)
W=126; PAD=6
img=Image.new('RGBA',((W+PAD*2)*S,330*S),(0,0,0,0)); d=ImageDraw.Draw(img)
def R(x,y,w,h,c,o=None): d.rectangle(((x+PAD)*S,(y+PAD)*S,(x+PAD+w)*S-1,(y+PAD+h)*S-1),fill=c,outline=o,width=S if o else 0)
def T(x,y,t,pt,c,center_w=None):
    f=font(pt); bb=d.textbbox((0,0),t,font=f)
    if center_w: x=x+(center_w-(bb[2]-bb[0])/S)/2
    d.text(((x+PAD)*S,(y+PAD)*S-bb[1]),t,font=f,fill=c); return (bb[3]-bb[1])/S
def spr(im,x,y,sc): img.alpha_composite(im.resize((im.width*sc*S,im.height*sc*S),Image.NEAREST),(int((x+PAD)*S),int((y+PAD)*S)))
def hexc(c): return ((c>>16)&255,(c>>8)&255,c&255)
def nine(x,y,w,h,sx,sy,sz,m):
    w=int(round(w)); h=int(round(h))
    p=chrome.crop((sx,sy,sx+sz,sy+sz))
    big=Image.new('RGBA',(w,h))
    for (ax,aw,bx,bw) in [(0,m,0,m),(m,sz-2*m,m,w-2*m),(sz-m,m,w-m,m)]:
        for (ay,ah,by,bh) in [(0,m,0,m),(m,sz-2*m,m,h-2*m),(sz-m,m,h-m,m)]:
            if bw>0 and bh>0: big.paste(p.crop((ax,ay,ax+aw,ay+ah)).resize((bw,bh),Image.NEAREST),(bx,by))
    img.alpha_composite(big.resize((w*S,h*S),Image.NEAREST),(int((x+PAD)*S),int((y+PAD)*S)))
H=0
def window(h): nine(-PAD,-PAD,W+PAD*2,h+PAD*2,0,0,20,6)
# layout pass collects draws; simple: draw window first with fixed height estimate
window(272)
y=2; T(0,y,'숲의 완드 · 정령',9,(255,255,68),W); y+=16
def header(t,hint,c,y):
    h=T(0,y,t,8,hexc(c)); f=font(8); tw=(d.textbbox((0,0),t,font=f)[2])/S
    R(tw+4,y+5,W-tw-4,1,hexc(c)+(140,))
    T(0,y+12,hint,6,(154,154,154)); return y+12+20
y=header('1. 깃들이기','둘레의 촉매에서 정령을 불러 완드에 담아요.\n빈칸을 눌러도 돼요.',0x9BE36A,y)
CARD=36;G=6;x0=(W-(CARD*3+G*2))/2
slots=[('FIRE',3,0xFF8833),('FLAME',8,0xFF3311),None]
for i,sp in enumerate(slots):
    cx=x0+i*(CARD+G)
    if sp is None:
        R(cx,y,CARD,CARD,(0x16,0x1c,0x14),(0x3e,0x5a,0x30)); T(cx,y+6,'+',12,(0x9b,0xe3,0x6a),CARD); T(cx,y+25,'빈칸',6,(0x88,0xaa,0x77),CARD)
    else:
        c=sp[2]; dimc=(((c>>16)&255)*30//100+10,((c>>8)&255)*30//100+10,(c&255)*30//100+14)
        R(cx,y,CARD,CARD,dimc,(255,233,160) if i==1 else (0x4a,0x4a,0x4a)); spr(icons.crop((sp[1]*8,32,sp[1]*8+8,40)),cx+6,y+6,3)
    T(cx,y+CARD+2,'발현' if i==1 else '저장',6,(255,233,160) if i==1 else (170,170,170),CARD)
y+=CARD+11
nine(0,y,W,20,0,9,9,4) if False else None
def button(x,y,w,h,label,col,iconim=None,grey=False,tint=None):
    if grey: nine(x,y,w,h,20,9,9,4)
    else:
        global chrome
        if tint:
            c0=chrome; t=chrome.crop((38,6,44,12)); px=t.load()
            for yy in range(6):
                for xx in range(6):
                    r_,g_,b_,a_=px[xx,yy]; px[xx,yy]=(r_*tint[0]//255,g_*tint[1]//255,b_*tint[2]//255,a_)
            chrome=chrome.copy(); chrome.paste(t,(38,6)); nine(x,y,w,h,38,6,6,2); chrome=c0
        else: nine(x,y,w,h,38,0,6,2)
    f=font(8 if h>=20 else 7); bb=d.textbbox((0,0),label,font=f); tw=(bb[2]-bb[0])/S
    total=tw+(18 if iconim else 0); sx=x+(w-total)/2
    if iconim: spr(iconim,sx,y+(h-16)/2,1); sx+=18
    T(sx,y+(h-(bb[3]-bb[1])/S)/2-0.5,label,8 if h>=20 else 7,col)
button(0,y,W,20,'깃들이기',(255,255,255),tint=(0x7f,0xcf,0x5a),iconim=items.crop((128,528,144,544)))
y+=28
y=header('2. 부여','완드에 담긴 정령을 무기나 갑옷으로 옮겨요.\n위에서 정령을 고르세요.',0xFFC860,y)
spr(icons.crop((8*8,32,8*8+8,40)),0,y,2); T(19,y+3,'화염의 정령',8,hexc(0xFF3311))
T(0,y+19,'화염 정령: 맞힐 때마다 온전한 불 피해와 함께 대상을\n불태우고, 둘레의 적들도 절반의 불 피해를 입습니다.',6,(255,255,255)); y+=19+22
button(0,y,W,20,'장비에 부여',(255,255,255),tint=(0xe8,0xb0,0x4a),iconim=items.crop((0,112,16,16+112)))
y+=22; bw=(W-2)/2
button(0,y,bw,16,'가운데로',(255,255,255),grey=True); button(bw+2,y,bw,16,'풀어 주기',(0xff,0x9a,0x8a),grey=True)
y+=24
button(0,y,W,16,'장비에서 정령 되돌리기',(255,255,255),grey=True); y+=17
img=img.crop((0,0,(W+PAD*2)*S,(y+PAD*2)*S))
img.save('wnd.png'); print(y)
