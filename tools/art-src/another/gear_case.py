# 장비 가방(도박사 운명의 딜러 / 마스터): 무기·갑옷 전용 가방
# 16x16 아이템 그림 2개(items.png 31줄 9·10칸) + 10x10 가방 탭 아이콘 2개(icons.png 236,80 / 246,80)
import sys
from PIL import Image
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
PAL = {
 'gambler': {'K':(36,20,14),'b':(120,62,36),'B':(156,88,50),'d':(84,40,24),'D':(60,28,18),
             'g':(46,120,72),'G':(80,168,104),'y':(214,164,60),'Y':(252,218,120),'o':(150,104,36),
             'h':(70,40,26),'H':(110,66,40),'s':(190,196,206),'S':(236,240,246),'w':(120,126,140)},
 'master':  {'K':(14,10,18),'b':(42,34,48),'B':(70,58,80),'d':(26,20,32),'D':(18,14,22),
             'g':(214,164,60),'G':(252,218,120),'y':(240,190,72),'Y':(255,236,160),'o':(160,110,30),
             'h':(30,24,36),'H':(60,50,70),'s':(200,170,230),'S':(240,226,255),'w':(130,100,170)},
}
def draw(W,H,spec,C):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    for (x,y),c in spec.items():
        if 0<=x<W and 0<=y<H: im.putpixel((x,y),C[c]+(255,))
    out=im.copy()
    for y in range(H):
        for x in range(W):
            if (x,y) in spec: continue
            if any((x+dx,y+dy) in spec for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
                out.putpixel((x,y),C['K']+(255,))
    return out
def item():
    s={}
    # 손잡이(가운데가 빈 고리)
    for x in range(6,10): s[(x,2)]='H'
    s[(5,3)]='H'; s[(10,3)]='H'; s[(5,4)]='h'; s[(10,4)]='h'
    # 뚜껑 틈으로 비죽 나온 칼자루(왼쪽 위): 폼멜·자루·날밑
    s[(3,0)]='y'; s[(3,1)]='h'; s[(3,2)]='h'
    for x in range(2,5): s[(x,3)]='s'
    s[(3,3)]='S'; s[(3,4)]='w'
    # 몸통 (가로 14, 세로 9)
    for y in range(5,14):
        for x in range(1,15):
            c='b'
            if y==5: c='B'
            elif y==13: c='D'
            elif x==14: c='d'
            elif x==1: c='B'
            s[(x,y)]=c
    for x in range(1,15): s[(x,7)]='d'          # 뚜껑 이음선
    for y in range(5,14):                       # 펠트 띠
        s[(4,y)]='G' if y<7 else 'g'; s[(11,y)]='G' if y<7 else 'g'
    for (x,y) in [(1,5),(14,5),(1,13),(14,13)]: s[(x,y)]='y'   # 모서리 금장식
    s[(2,5)]='Y'; s[(1,6)]='o'; s[(13,13)]='o'; s[(14,12)]='o'
    s[(7,7)]='Y'; s[(8,7)]='y'                  # 걸쇠
    # 스페이드 문장
    for (x,y) in [(8,9),(7,10),(8,10),(9,10),(6,11),(7,11),(8,11),(9,11),(10,11),(6,12),(8,12),(10,12)]: s[(x,y)]='y'
    s[(8,9)]='Y'; s[(7,10)]='Y'; s[(10,11)]='o'; s[(10,12)]='o'
    return s
def icon():
    t={}
    for x in range(4,6): t[(x,1)]='h'
    t[(3,2)]='h'; t[(6,2)]='h'
    for y in range(3,9):
        for x in range(1,9):
            t[(x,y)]='B' if y==3 else ('D' if y==8 else 'b')
    for y in range(3,9): t[(3,y)]='g'; t[(6,y)]='g'
    for x in range(1,9): t[(x,5)]='d'
    t[(4,5)]='y'; t[(5,5)]='Y'; t[(4,6)]='o'; t[(5,6)]='o'
    t[(1,3)]='y'; t[(8,3)]='y'; t[(1,8)]='y'; t[(8,8)]='y'
    return t
items=Image.open(f'{ROOT}/core/src/main/assets/sprites/items.png').convert('RGBA')
icons=Image.open(f'{ROOT}/core/src/main/assets/interfaces/icons.png').convert('RGBA')
prev=Image.new('RGBA',(16*2*12+20+10*2*12,16*12),(60,60,70,255))
for i,k in enumerate(('gambler','master')):
    it=draw(16,16,item(),PAL[k]); ic=draw(10,10,icon(),PAL[k])
    for x in range(6,10): it.putpixel((x,3),(0,0,0,0))   #손잡이 고리 안은 비움
    x0,y0=(8+i)*16,30*16
    items.paste(Image.new('RGBA',(16,16),(0,0,0,0)),(x0,y0)); items.alpha_composite(it,(x0,y0))
    icons.paste(Image.new('RGBA',(10,10),(0,0,0,0)),(236+10*i,80)); icons.alpha_composite(ic,(236+10*i,80))
    prev.alpha_composite(it.resize((192,192),Image.NEAREST),(192*i,0))
    prev.alpha_composite(ic.resize((120,120),Image.NEAREST),(404+120*i,0))
items.save(f'{ROOT}/core/src/main/assets/sprites/items.png')
icons.save(f'{ROOT}/core/src/main/assets/interfaces/icons.png')
prev.save('/tmp/gc/preview.png'); print('ok')
