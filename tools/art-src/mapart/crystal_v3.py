# 수정 광맥: GPT의 부채꼴 결정 무리(B7)·바닥 결정(B5)·방 예시 석상을 원작 동굴 수정 색 단계로 1픽셀 도트로
import sys; sys.path.insert(0,'.')
from px import *
import numpy as np
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
SH=Image.open(A+'tiles_crystal_vein.png').convert('RGBA')
import subprocess, io
raw=subprocess.run(['git','-C','/home/claude/shattered-pixel-dungeon','show','0157d14~1:core/src/main/assets/environment/tiles_crystal_vein.png'],capture_output=True).stdout
ORIG=Image.open(io.BytesIO(raw)).convert('RGBA')
def t(i,S=None): S=S or SH; return S.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def put(i,im): SH.paste(im,(i%16*16,i//16*16))
RAMP={'blue':dict(k='#141c44',D='#2a46a0',M='#3f78e0',L='#7cc4ff',H='#e0f6ff'),
      'green':dict(k='#0e2c1a',D='#1f6c36',M='#36a654',L='#6cdc8c',H='#e2ffe8'),
      'red':dict(k='#3a120c',D='#8c2a16',M='#d4562c',L='#ff9c5c',H='#fff0d4')}
def shard(c,tip,bx0,bx1,ybase):
    tx,ty=tip
    for y in range(ty,ybase+1):
        f=(y-ty)/max(1,(ybase-ty))
        l=tx+(bx0-tx)*f; r=tx+(bx1-tx)*f
        xs=list(range(int(round(l)),int(round(r))+1))
        n=len(xs)
        for k,x in enumerate(xs):
            if y<=ty+1: q='H'
            elif n<=2: q='L' if k==0 else 'M'
            else:
                p=k/(n-1)
                q='H' if (k==0 and y<ty+4) else ('L' if p<0.4 else ('M' if p<0.8 else 'D'))
            if y>=ybase-1 and q in 'LH': q='M'
            c.px(x,y,q)
def cluster(color, shards, extra=None):
    c=Canvas(16,16,RAMP[color])
    for s in shards: shard(c,*s)
    if extra: extra(c)
    im=outline(c.img(),c.pal['k'])
    return im
# (끝점, 밑 왼쪽 x, 밑 오른쪽 x, 밑 y) — 뒤쪽부터
PILLAR=[
 [((2,8),1,4,14),((13,7),11,14,14),((5,4),3,7,14),((10,3),8,12,14),((7,1),5,9,14)],
 [((3,6),1,5,14),((12,8),10,14,14),((9,2),6,11,14),((5,4),3,8,14),((13,11),12,14,14)],
]
BUSH=[
 [((4,9),3,6,14),((11,10),9,12,14),((7,7),6,9,14)],
 [((5,10),3,7,14),((10,8),8,12,14)],
]
STUB=[
 [((3,12),2,4,14),((7,11),6,9,14),((12,12),11,13,14)],
 [((5,12),4,6,14),((10,12),9,11,14)],
]
def pebbles(pts):
    def f(c):
        for (x,y) in pts: c.px(x,y,'D'); c.px(x+1,y,'M')
    return f
floor=t(0,ORIG)
def on_floor(im):
    l=floor.copy(); l.alpha_composite(im); return l
EMPTY=Image.new('RGBA',(16,16),(0,0,0,0))
for k,color in enumerate(('blue','green','red')):
    for v in (0,1):
        im=on_floor(cluster(color,PILLAR[v]))
        put(132+2*k+v,im)
        if v==0: put(76+k,im)
    put(244+k,EMPTY)
# 덤불(푸른): 바닥에서 돋은 작은 결정 무리 / 짓밟힌 덤불: 부러진 밑동과 조각
put(122,on_floor(cluster('blue',BUSH[0],pebbles([(1,13),(13,12)]))))
put(125,on_floor(cluster('blue',BUSH[1],pebbles([(12,13)]))))
def bits(pts):
    def f(c):
        for (x,y,q) in pts: c.px(x,y,q)
    return f
put(123,on_floor(cluster('blue',STUB[0],bits([(5,9,'L'),(6,9,'M'),(10,8,'H'),(11,8,'L'),(1,10,'L'),(14,9,'M')]))))
put(126,on_floor(cluster('blue',STUB[1],bits([(2,9,'L'),(3,9,'M'),(8,8,'L'),(13,9,'H')]))))
for i in (234,237,235,238): put(i,EMPTY)
put(66,t(122)); put(69,t(125)); put(67,t(123)); put(70,t(126))
# 수정 석상: 원래 석상(128·240) 밑동을 결정이 감싸고 오름 (GPT 방 예시처럼)
st=Image.new('RGBA',(16,32),(0,0,0,0)); st.paste(t(240,ORIG),(0,0))
low=t(128,ORIG)
st.alpha_composite(low,(0,16))
c=Canvas(16,32,RAMP['blue']); 
for s in [((2,22),1,4,31),((13,21),11,14,31),((4,25),2,7,31),((11,24),8,13,31),((8,27),6,10,31)]: shard(c,*s)
shards=outline(c.img(),c.pal['k'])
st.alpha_composite(shards)
lo=floor.copy(); lo.alpha_composite(st.crop((0,16,16,32)))
put(129,lo); put(73,lo); put(241,st.crop((0,0,16,16)))
SH.save('tiles_crystal_vein_v3.png')
