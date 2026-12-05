# 작은 도트 그리기 도구: 글자 격자 → RGBA
import numpy as np
from PIL import Image
def hx(h):
    h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)
class Canvas:
    def __init__(s,w,h,pal):
        s.a=np.zeros((h,w,4),np.uint8); s.pal={k:hx(v) for k,v in pal.items()}
    def px(s,x,y,c):
        if c in (None,'.',' '): return
        if 0<=x<s.a.shape[1] and 0<=y<s.a.shape[0]:
            s.a[y,x]=(0,0,0,0) if c=='~' else s.pal[c]
    def grid(s,g,x,y,flip=False):
        rows=[r for r in g.strip('\n').split('\n')]
        for j,r in enumerate(rows):
            r=r.rstrip()
            if flip: r=r[::-1]
            for i,c in enumerate(r): s.px(x+i,y+j,c)
    def rect(s,x0,y0,x1,y1,c):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): s.px(x,y,c)
    def hline(s,x0,x1,y,c): s.rect(x0,y,x1,y,c)
    def vline(s,x,y0,y1,c): s.rect(x,y0,x,y1,c)
    def get(s,x,y): return s.a[y,x]
    def img(s): return Image.fromarray(s.a,'RGBA')
def outline(im, col=(28,16,10,255), diag=False):
    a=np.array(im); op=a[:,:,3]>0; h,w=op.shape
    out=a.copy()
    nb=[(-1,0),(1,0),(0,-1),(0,1)]+([(-1,-1),(1,1),(-1,1),(1,-1)] if diag else [])
    for y in range(h):
        for x in range(w):
            if op[y,x]: continue
            for dx,dy in nb:
                xx,yy=x+dx,y+dy
                if 0<=xx<w and 0<=yy<h and op[yy,xx]: out[y,x]=col; break
    return Image.fromarray(out,'RGBA')
def grid_img(g,pal,flip=False):
    rows=[r.rstrip() for r in g.strip('\n').split('\n')]
    w=max(len(r) for r in rows); c=Canvas(w,len(rows),pal); c.grid(g,0,0,flip); return c.img()
