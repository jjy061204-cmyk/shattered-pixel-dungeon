from PIL import Image
import math
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'
it=Image.open(A).convert('RGBA')
orig=it.crop((8*16,33*16,9*16,34*16))
K=(0x26,0x18,0x12,255)
im=Image.new('RGBA',(16,16),(0,0,0,0))
# 지팡이 몸통·왼쪽 잎만 가져옴 (봉오리·오른쪽 잎은 버림)
for y in range(16):
    for x in range(16):
        p=orig.getpixel((x,y))
        if p[3]==0: continue
        if x>=8 and y<=5: continue      # 봉오리
        if x>=10 and 5<=y<=9: continue  # 오른쪽 잎
        im.putpixel((x,y),p)
# 꽃: 중심 (11,4)
cx,cy=11.0,4.0
cols=[(0xff,0x5a,0x6e),(0xff,0xa0,0x40),(0xff,0xe4,0x5a),(0x6e,0xe0,0x7a),(0x5a,0xb8,0xff),(0xb0,0x7a,0xff)]
light=[(0xff,0xb0,0xbc),(0xff,0xd0,0x9a),(0xff,0xf6,0xb8),(0xc0,0xff,0xc8),(0xb8,0xe4,0xff),(0xdc,0xc4,0xff)]
fill={}
for k in range(6):
    ang=-math.pi/2 + k*math.pi/3   # 위에서 시계방향
    px,py=cx+2.7*math.cos(ang), cy+2.7*math.sin(ang)
    for y in range(16):
        for x in range(16):
            d=math.hypot(x-px,y-py)
            if d<=1.75:
                # 중심 쪽에 가까울수록 밝게
                dc=math.hypot(x-cx,y-cy)
                fill[(x,y)]=light[k] if dc<2.6 else cols[k]
# 가운데 꽃술
for (x,y) in [(11,4),(10,4),(11,3),(10,3)]:
    fill[(x,y)]=(0xff,0xfb,0xe0)
fill[(11,4)]=(0xff,0xd6,0x60); fill[(10,4)]=(0xff,0xe8,0x90)
# 외곽선
out=set()
for (x,y) in fill:
    for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        q=(x+dx,y+dy)
        if q not in fill and 0<=q[0]<16 and 0<=q[1]<16: out.add(q)
for q in out:
    if 0<=q[0]<16 and 0<=q[1]<16: im.putpixel(q,K)
for (x,y),c in fill.items():
    if 0<=x<16 and 0<=y<16: im.putpixel((x,y),c+(255,))
im.save('/home/claude/work/bloom/bloom.png')
pv=Image.new('RGBA',(36,16),(60,60,70,255)); pv.alpha_composite(orig,(0,0)); pv.alpha_composite(im,(20,0))
pv.resize((36*10,160),Image.NEAREST).save('/tmp/bloom.png')
