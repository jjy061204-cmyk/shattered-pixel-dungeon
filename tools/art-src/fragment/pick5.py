from PIL import Image
import sys
im=Image.open('yog_fragment5.png'); F=192
idx=[int(a) for a in sys.argv[3:]]; sc=float(sys.argv[2]); cols=int(sys.argv[1])
rows=(len(idx)+cols-1)//cols
cw=int(F*sc)
out=Image.new('RGBA',(cols*(cw+4),rows*(cw+4)),(20,16,28,255))
for k,i in enumerate(idx):
    f=im.crop(((i%16)*F,(i//16)*F,(i%16)*F+F,(i//16)*F+F))
    b=Image.new('RGBA',(F,F),(40,34,54,255)); b.alpha_composite(f)
    out.paste(b.resize((cw,cw),Image.NEAREST),((k%cols)*(cw+4),(k//cols)*(cw+4)))
out.save('pick5.png')
