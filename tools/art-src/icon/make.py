from PIL import Image, ImageDraw, ImageFilter
import numpy as np
fg=np.load('fg.npy').copy(); bg=np.load('bg.npy').copy()
def hx(s): s=s.lstrip('#'); return (int(s[:2],16),int(s[2:4],16),int(s[4:],16))
MAP={'#dd9800':'#b9c6dc','#ffeb7b':'#eef4ff','#a77400':'#76839e','#ffffff':'#ffffff','#291e00':'#1c1236',
     '#0a3d0a':'#1b1f5a','#0e4f0e':'#283a86','#136c13':'#3a63c4','#1b9c1b':'#78bdf6'}
M={hx(k):hx(v) for k,v in MAP.items()}
out=np.zeros_like(fg)
for y in range(54):
    for x in range(54):
        p=tuple(int(v) for v in fg[y,x,:3])
        if fg[y,x,3]==0: continue
        out[y,x,:3]=M.get(p,p); out[y,x,3]=255
GL=hx('#78bdf6'); MID=hx('#3a63c4'); W=(255,255,255); PALE=hx('#c8e6ff')
# mirror glints: diagonal white/pale streaks across the glass panels (lid and body)
def glass(c): return c in (hx('#78bdf6'),hx('#3a63c4'),hx('#283a86'),hx('#1b1f5a'))
for (x0,y0,ln) in [(18,18,5),(20,18,3),(31,18,5),(33,18,3)]:
    for i in range(ln):
        x,y=x0+i,y0+ln-1-i+0
        for xx in (x,):
            if glass(tuple(out[y,xx,:3])): out[y,xx,:3]=W if i%2==0 else PALE
# shift chest up 3 rows to make room for the reflection
sh=np.zeros_like(out); sh[:-3]=out[3:]; out=sh
ys,xs=np.where(out[...,3]>0); top,bot=ys.min(),ys.max(); x0,x1=xs.min(),xs.max()
# mirror floor line
for x in range(x0-1,x1+2): out[bot+1,x]=(*PALE,200)
# reflection: flipped copy, tinted toward blue and fading
for i in range(1,9):
    sy=bot-(i-1); ty=bot+1+i
    if ty>=54: break
    a=int(150*(1-i/9.0)**1.2)
    for x in range(x0,x1+1):
        if out[sy,x,3]>0:
            c=np.array(out[sy,x,:3],float)*0.55+np.array([120,170,240])*0.45
            out[ty,x,:3]=c.astype(np.uint8); out[ty,x,3]=a
# sparkles (4-point stars) around
def star(cx,cy,big=False):
    pts=[(0,0,W),(1,0,PALE),(-1,0,PALE),(0,1,PALE),(0,-1,PALE)]
    if big: pts+=[(2,0,GL),(-2,0,GL),(0,2,GL),(0,-2,GL)]
    for dx,dy,c in pts:
        x,y=cx+dx,cy+dy
        if out[y,x,3]==0: out[y,x,:3]=c; out[y,x,3]=255
star(11,14,True); star(43,24); star(12,30); star(42,11)
# background: stones recoloured to night-violet
b=bg.astype(float)
lum=b[...,:3].mean(2,keepdims=True)/255
tint=np.array([0.62,0.66,1.0])
b[...,:3]=np.clip(b[...,:3]*tint*1.05 + np.array([6,4,22]),0,255)
bgo=b.astype(np.uint8)
np.save('fg_new.npy',out); np.save('bg_new.npy',bgo)
def up(a,s): return Image.fromarray(a,'RGBA').resize((a.shape[1]*s,a.shape[0]*s),Image.NEAREST)
F=up(out,8); B=up(bgo,16)
F.save('fg432.png'); B.save('bg432.png')
comp=B.copy(); comp.alpha_composite(F)
# circle mask preview
m=Image.new('L',(432,432),0); ImageDraw.Draw(m).ellipse([54,54,378,378],fill=255)
c2=Image.new('RGBA',(432,432),(255,255,255,255)); c2.paste(comp,(0,0),m)
prev=Image.new('RGBA',(432*2+10,432),(255,255,255,255)); prev.paste(comp,(0,0)); prev.paste(c2,(442,0)); prev.save('preview.png')
