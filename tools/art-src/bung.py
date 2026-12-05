from PIL import Image
P={'K':(62,28,10),'y':(255,222,140),'Y':(232,166,64),'s':(190,112,38),'o':(146,76,24),'e':(30,12,4),'r':(120,40,30)}
A="""
...KKKKKKK.....
..KyyyYYYYKK.KK
.KyYYsYYsYYKKyK
KyYeYYsYYsYYyYK
KyYYYYYsYYsYYYK
KYYYsYYsYYsYoYK
KoYYYsYYsYYoKoK
.KooYYYYYooKKoK
..KKoooooKK..KK
....KKKKK......
"""
rows=A.strip().split('\n'); w=max(map(len,rows))
im=Image.new('RGBA',(w,len(rows)))
for y,r in enumerate(rows):
    for x,ch in enumerate(r):
        if ch!='.': im.putpixel((x,y),P[ch]+(255,))
im.save('bung16.png')
c=Image.new('RGBA',(330,140),(58,49,34,255)); b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(10,10),b)
for i,s in enumerate([1,2,3]):
    t=im.resize((im.width*s,im.height*s),Image.NEAREST); c.paste(t,(190,10+[0,15,40][i]),t)
c.save('bungcmp.png'); print(im.size)
