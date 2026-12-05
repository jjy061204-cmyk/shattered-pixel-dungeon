import colorsys, sys
from PIL import Image
SKIN={(255,218,191),(220,180,151),(184,151,120),(251,242,231)}
# gold ramp: dark -> bright
RAMP=[(48,30,4),(92,60,10),(150,104,18),(201,152,34),(236,196,66),(255,232,128),(255,248,200)]
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def gold(c):
    r,g,b=c
    l=(0.299*r+0.587*g+0.114*b)/255
    l=min(1,max(0,(l-0.12)/0.85))**1.15
    x=l*(len(RAMP)-1); i=min(int(x),len(RAMP)-2)
    return lerp(RAMP[i],RAMP[i+1],x-i)
def recolor(im):
    im=im.convert('RGBA'); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a==0: continue
            if (r,g,b) in SKIN: continue
            if max(r,g,b)<56: continue   # outlines
            nr,ng,nb=gold((r,g,b)); px[x,y]=(nr,ng,nb,a)
    return im
if __name__=='__main__':
    recolor(Image.open(sys.argv[1])).save(sys.argv[2])
