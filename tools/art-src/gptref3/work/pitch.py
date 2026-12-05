import numpy as np, sys
from PIL import Image
def pitch(path, box):
    a=np.asarray(Image.open(path).convert('L').crop(box),dtype=float)
    res=[]
    for axis in (1,0):
        g=np.abs(np.diff(a,axis=axis)).sum(axis=1-axis)
        g=g-g.mean()
        best=None
        for p10 in range(40,70):
            p=p10/10
            # score: phase-folded energy
            n=len(g); idx=np.arange(n)
            ph=(idx%p)/p
            hist=np.zeros(20)
            for k in range(n): hist[int(ph[k]*20)%20]+=g[k]
            sc=hist.max()-hist.mean()
            if best is None or sc>best[0]: best=(sc,p,int(np.argmax(hist)))
        res.append(best)
    return res
for box in [(123,63,370,305),(479,63,719,305),(123,392,370,627),(810,392,1065,630),(479,780,1000,862)]:
    print(box,pitch(sys.argv[1],box))
