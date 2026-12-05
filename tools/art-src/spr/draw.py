from PIL import Image
def make(name, A, P):
    rows=A.strip('\n').split('\n'); w=max(map(len,rows))
    im=Image.new('RGBA',(w,len(rows)))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch!='.': im.putpixel((x,y),P[ch]+(255,))
    im.save(name+'.png'); return im
K=(30,16,10)
pud=make('pudding',"""
...KKKKKK...
..KhccccCK..
..KccccCCK..
..KyyyyYoK..
.KyyyyyYYoK.
.KyyyYYYYoK.
.KyyYYYYooK.
KyyYYYYYYooK
KKKKKKKKKKKK
KwwwwwwwwwgK
.KKKKKKKKKK.
""",{'K':K,'h':(196,120,50),'c':(140,72,22),'C':(98,46,12),'y':(255,236,160),'Y':(246,204,96),'o':(214,156,56),'w':(236,238,244),'g':(160,164,182)})
ban=make('bananamilk',"""
....KKKKKK...
...KWWWWwgK..
..KYYYYYYYoK.
.KYYYYyYYYoOK
.KYYYyyYYYoOK
.KoYYYYYYooOK
.KWWWWWWWwOOK
.KWWWWWWWwwOK
.KWooooWWwwwK
.KWWWWWWdwwwK
.KWWWWWYbwwOK
.KWWWWYYbwwOK
.KWYYYYbWwwOK
.KoBbbbooOOdK
..KKKKKKKKKK.
""",{'K':(0,0,0),'W':(253,254,250),'w':(205,205,198),'g':(151,145,140),'Y':(255,214,77),'y':(255,240,160),'o':(222,170,40),'O':(178,128,24),
     'd':(96,62,22),'b':(236,184,30),'B':(170,110,20)})
but=make('butter',"""
....KKKKKKKKK..
...KhhhhhhhhyK.
..KhyyyyyyyyYK.
.KhyyyyyyyyYYK.
.KyyyyyyyyYYOK.
.KYYYYYYYYYOOK.
.KYYYYYYYYYOK..
KwKKKKKKKKKKwK.
KwwwwwwwwwwwgK.
.KKKKKKKKKKKK..
""",{'K':(60,44,20),'h':(255,250,210),'y':(255,236,140),'Y':(244,210,96),'O':(214,170,60),'w':(220,226,240),'g':(150,160,186)})
card=make('ticket',"""
.KKKKKKKKKKK.
KbbbbbbbbbbbK
KbyyBbbbwbbbK
KbyyBwwwwwbbK
KbbbbbbbwbbbK
KcccccccccccK
KBBBBBBBBBBBK
.KKKKKKKKKKK.
""",{'K':(10,16,40),'b':(52,120,220),'B':(28,64,140),'y':(250,210,80),'c':(120,220,250),'w':(250,252,255)})
ret=make('ticket_return',"""
.KKKKKKKKKKK.
KbbbbbbbbbbbK
KbyyBbwbbbbbK
KbyyBwwwwwbbK
KbbbbbwbbbbbK
KcccccccccccK
KBBBBBBBBBBBK
.KKKKKKKKKKK.
""",{'K':(40,16,6),'b':(236,140,40),'B':(160,80,20),'y':(250,230,140),'c':(255,214,120),'w':(255,252,240)})
ims=[pud,ban,but,card,ret]
c=Image.new('RGBA',(5*170,170),(58,49,34,255))
for i,im in enumerate(ims):
    b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(i*170+5,5),b)
c.save('preview.png')
g=Image.new('RGBA',(5*20*3,22*3),(58,49,34,255))
for i,im in enumerate(ims):
    t=im.resize((im.width*3,im.height*3),Image.NEAREST); g.paste(t,(i*60+5,10),t)
g.save('preview3.png')
