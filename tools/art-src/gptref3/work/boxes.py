import numpy as np, sys
from PIL import Image
from scipy import ndimage
def boxes(path, minsz=30):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    bg=a[5,5]
    d=np.abs(a-bg).sum(2)>40
    d=ndimage.binary_opening(d,iterations=2)
    lab,n=ndimage.label(d)
    out=[]
    for sl in ndimage.find_objects(lab):
        y0,y1=sl[0].start,sl[0].stop; x0,x1=sl[1].start,sl[1].stop
        if (x1-x0)>=minsz and (y1-y0)>=minsz: out.append((x0,y0,x1,y1))
    out.sort(key=lambda b:(b[1]//60,b[0]))
    return out
if __name__=='__main__':
    for b in boxes(sys.argv[1]): print(b, b[2]-b[0], b[3]-b[1])
