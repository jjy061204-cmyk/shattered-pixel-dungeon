from PIL import Image
import numpy as np
im=np.array(Image.open('small.png').convert('RGBA')).astype(float)
x0,y0,x1,y1=400,430,830,930
reg=im[y0:y1,x0:x1]
def cost(px,py,ox,oy,ret=False):
    H,W=reg.shape[:2]; tot=0;n=0
    nx=int((W-ox)/px); ny=int((H-oy)/py)
    out=np.zeros((ny,nx,4),np.uint8)
    for j in range(ny):
        for i in range(nx):
            a=int(round(ox+i*px)); b=int(round(ox+(i+1)*px)); c=int(round(oy+j*py)); d=int(round(oy+(j+1)*py))
            cell=reg[c+2:d-2,a+2:b-2]
            if cell.size:
                tot+=cell[...,:3].std(axis=(0,1)).sum(); n+=1
                if ret: out[j,i]=np.median(cell.reshape(-1,4),axis=0)
    return (out if ret else tot/n)
if __name__=='__main__':
    best=[]
    for px in np.arange(11.8,12.25,0.05):
      for py in np.arange(11.2,11.65,0.05):
        for ox in range(0,12,1):
          for oy in range(0,12,1):
            best.append((cost(px,py,ox,oy),round(px,2),round(py,2),ox,oy))
    best.sort(); print(best[:5])
    c,px,py,ox,oy=best[0]
    g=cost(px,py,ox,oy,True)
    Image.fromarray(g).save('native.png'); print(g.shape)
    Image.fromarray(g).resize((g.shape[1]*12,g.shape[0]*12),Image.NEAREST).save('native_big.png')
