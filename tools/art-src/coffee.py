from PIL import Image
P={'K':(0,0,0),'W':(246,244,243),'w':(219,211,211),'g':(171,161,166),'G':(123,112,122),'c':(206,163,101),'b':(187,151,92),
'B':(135,92,41),'o':(241,151,3),'O':(159,90,0),'d':(79,37,3),'m':(61,7,35),'h':(233,228,227),'e':(118,69,50)}
A="""
...KKKKKK...
..KWWWWWwK..
.KWWWwwwwgK.
KWWWWWWWWwgK
KgwwwwwwwggK
.KGGGGGGGGK.
.KhcccbcbBK.
.KhcbBcbBBK.
.KhBBcBBeBK.
.KhoooooOOK.
.KhooooOOOK.
..KOoOOOOK..
..KdmddmdK..
...KKKKKK...
"""
rows=A.strip().split('\n'); w=max(map(len,rows))
im=Image.new('RGBA',(w,len(rows)))
for y,r in enumerate(rows):
    for x,ch in enumerate(r):
        if ch!='.': im.putpixel((x,y),P[ch]+(255,))
im.save('coffee16.png')
o=Image.open('/mnt/user-data/uploads/62037e37-image.png').convert('RGBA')
c=Image.new('RGBA',(330,170),(60,52,40,255)); c.paste(o.resize((160,160),Image.NEAREST),(0,5)); b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(190,10),b)
c.save('coffeecmp.png'); print(im.size)
