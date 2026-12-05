from PIL import Image
P={'K':(41,4,10),'W':(254,251,240),'c':(234,208,175),'C':(201,171,146),'s':(205,128,81),'S':(126,65,49),'d':(96,48,48),
'r':(196,44,32),'R':(111,15,18),'g':(79,138,58)}
A="""
.....g....g...
....rrK..rrK..
..KKrRWWWrRKK.
.KWWWWWWWWWWWK
KWWWrrWWWWWWcK
KWWWrRWWWWWccK
KcWWWWWWWWccCK
KCcCcCcCcCcCCK
KsssssssssssSK
KWrWWrWWrWWrcK
KsssssssssssSK
KSSSSSSSSSSSdK
.KKKKKKKKKKKK.
"""
rows=A.strip().split('\n'); w=max(map(len,rows))
im=Image.new('RGBA',(w,len(rows)))
for y,r in enumerate(rows):
    for x,ch in enumerate(r):
        if ch!='.': im.putpixel((x,y),P[ch]+(255,))
im.save('cake16.png')
o=Image.open('/mnt/user-data/uploads/66bf4293-image.png').convert('RGBA')
c=Image.new('RGBA',(340,170),(60,52,40,255)); c.paste(o.resize((160,160),Image.NEAREST),(0,5)); b=im.resize((im.width*10,im.height*10),Image.NEAREST); c.paste(b,(190,20),b)
c.save('cakecmp.png'); print(im.size)
