from PIL import Image
import sys
im=Image.open('yog_fragment.png')
fr=[im.crop(((i%16)*64,(i//16)*64,(i%16)*64+64,(i//16)*64+64)) for i in range(69)]
def grid(idx,name,sc=3,cols=8):
    rows=(len(idx)+cols-1)//cols
    out=Image.new('RGBA',(cols*64*sc+(cols-1)*4,rows*64*sc+(rows-1)*4),(20,16,28,255))
    for k,i in enumerate(idx):
        b=Image.new('RGBA',(64,64),(40,34,54,255)); b.alpha_composite(fr[i])
        out.paste(b.resize((64*sc,64*sc),Image.NEAREST),((k%cols)*(64*sc+4),(k//cols)*(64*sc+4)))
    out.save(name)
a,b=int(sys.argv[1]),int(sys.argv[2])
grid(list(range(a,b)),sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 3)
