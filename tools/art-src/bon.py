from PIL import Image
P={'K':(0,0,0),'s':(217,222,232),'S':(143,153,175),'D':(89,96,116),'W':(254,255,254),'w':(215,218,226),'b':(43,44,48),'B':(70,68,82),
'y':(220,255,0),'g':(65,248,0),'G':(85,137,0),'e':(26,26,30)}
A="""
.KKKKKKKK.
KsWssSSDDK
KDSSSSSDDK
KBbbgybbbK
KBgybbbyGK
KBbWWWWbbK
KyWeWWeWgK
KBWWWWWWbK
KBbWWWWbGK
KBbWbWbbbK
KgybbbbygK
KBbGbbGbbK
KBbbgybbbK
KDSSSSSDDK
.KKKKKKKK.
"""
rows=A.strip().split('\n'); w=max(map(len,rows))
im=Image.new('RGBA',(w,len(rows)))
for y,r in enumerate(rows):
    for x,ch in enumerate(r):
        if ch!='.': im.putpixel((x,y),P[ch]+(255,))
im.save('bon16.png')
o=Image.open('/mnt/user-data/uploads/10d501dc-image.png').convert('RGBA')
c=Image.new('RGBA',(330,170),(60,52,40,255)); c.paste(o.resize((160,160),Image.NEAREST),(0,5)); b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(200,10),b)
c.save('boncmp.png'); print(im.size)
