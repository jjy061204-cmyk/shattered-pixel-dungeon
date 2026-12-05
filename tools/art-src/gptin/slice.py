from PIL import Image
import numpy as np
from scipy import ndimage
def boxes(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    mag=(a[:,:,0]>200)&(a[:,:,1]<90)&(a[:,:,2]>200)
    lab,n=ndimage.label(~mag)
    out=[]
    for sl in ndimage.find_objects(lab):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if h>100 and w>100: out.append((sl[0].start,sl[1].start,h,w))
    out.sort(key=lambda b:(round(b[0]/150),b[1]))
    return a,out
def tile16(a,b):
    y0,x0,h,w=b
    t=np.zeros((16,16,3),int)
    for j in range(16):
        for i in range(16):
            ya=y0+int((j+0.25)*h/16); yb=y0+int((j+0.75)*h/16)+1
            xa=x0+int((i+0.25)*w/16); xb=x0+int((i+0.75)*w/16)+1
            reg=a[ya:yb,xa:xb].reshape(-1,3)
            t[j,i]=np.median(reg,axis=0)
    return t
res={}
for name in ('walls','floors','feats'):
    a,bs=boxes(name+'.png'); print(name,[ (b[2],b[3]) for b in bs])
    res[name]=[tile16(a,b) for b in bs]
np.save('tiles.npy',res,allow_pickle=True)
# preview raw
for name,ts in res.items():
    im=Image.new('RGB',(len(ts)*17,16),(255,0,255))
    for k,t in enumerate(ts): im.paste(Image.fromarray(t.astype('uint8')),(k*17,0))
    im.resize((im.width*8,im.height*8),Image.NEAREST).save('raw_'+name+'.png')
