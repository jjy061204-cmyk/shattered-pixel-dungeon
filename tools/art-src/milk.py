from PIL import Image
P={'K':(0,0,0),'W':(253,254,253),'w':(205,205,202),'g':(151,141,151),'P':(251,156,184),'p':(241,129,140),'m':(221,100,123),
'r':(193,67,100),'R':(181,50,85),'d':(124,33,46),'G':(105,152,85),'h':(62,91,51),'l':(209,226,187),'s':(223,80,52),'S':(180,53,31),'c':(250,220,195)}
A="""
....KKKKKK...
...KWWWWwgK..
..KPPPPPPPmK.
.KPPPhGhPPpRK
.KPPPGlGPPmRK
.KpPPPhPPpmRK
.KWWWWWWWwRRK
.KWWWWWWWwwRK
.KWmmmmmWwGwK
.KWrrrrrWwhwK
.KWWWhWWWwwwK
.KWWsGsWWwwRK
.KWssSsSWwrRK
.KpmSsSmpRRdK
..KKKKKKKKKK.
"""
rows=[r for r in A.strip().split('\n')]
w=max(len(r) for r in rows)
im=Image.new('RGBA',(w,len(rows)))
for y,r in enumerate(rows):
    for x,ch in enumerate(r):
        if ch!='.': im.putpixel((x,y),P[ch]+(255,))
im.save('milk16.png')
o=Image.open('/mnt/user-data/uploads/11d965c3-image.png').convert('RGBA')
c=Image.new('RGBA',(340,170),(60,52,40,255)); c.paste(o.resize((160,160),Image.NEAREST),(0,5)); b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(180,10),b)
for i,s in enumerate([1,2]): pass

for i,sc in enumerate([1,2,3]):
    t=im.resize((im.width*sc,im.height*sc),Image.NEAREST); c.paste(t,(180+150+i*0,0),t) if False else None
c.save('milkcmp.png')
g=Image.new('RGBA',(120,60),(58,49,34,255))
for i,sc in enumerate([1,2,3]):
    t=im.resize((im.width*sc,im.height*sc),Image.NEAREST); g.paste(t,(5+[0,20,55][i],5),t)
g.resize((360,180),Image.NEAREST).save('milkscale.png'); print(im.size)
