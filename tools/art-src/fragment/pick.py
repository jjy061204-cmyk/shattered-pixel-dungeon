from PIL import Image
import sys
im=Image.open('yog_fragment2.png')
idx=[int(a) for a in sys.argv[2:]]
sc=int(sys.argv[1])
out=Image.new('RGBA',(len(idx)*(64*sc+6),64*sc),(20,16,28,255))
for k,i in enumerate(idx):
    f=im.crop(((i%16)*64,(i//16)*64,(i%16)*64+64,(i//16)*64+64))
    b=Image.new('RGBA',(64,64),(40,34,54,255)); b.alpha_composite(f)
    out.paste(b.resize((64*sc,64*sc),Image.NEAREST),(k*(64*sc+6),0))
out.save('pick.png')
