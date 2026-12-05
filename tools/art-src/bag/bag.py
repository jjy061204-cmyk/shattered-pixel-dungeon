from PIL import Image
C={'K':(40,22,12),'h':(150,96,48),'H':(196,140,76),
   'b':(176,116,56),'B':(214,160,90),'d':(122,76,36),'D':(90,54,24),
   'r':(206,54,48),'R':(236,96,84),'w':(244,236,222),
   'y':(222,168,80),'Y':(246,206,124),'o':(176,112,44),
   'a':(200,40,40),'A':(240,90,80),'g':(70,150,60)}
def draw(W,H,spec):
    px={}
    for (x,y),c in spec.items():
        if 0<=x<W and 0<=y<H: px[(x,y)]=c
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    for (x,y),c in px.items(): im.putpixel((x,y),C[c]+(255,))
    out=im.copy()
    for y in range(H):
        for x in range(W):
            if (x,y) in px: continue
            if any((x+dx,y+dy) in px for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
                out.putpixel((x,y),C['K']+(255,))
    return out
# ---- 16x16 아이템: 손잡이 달린 바구니 + 체크 천 + 빵과 사과 ----
s={}
# 손잡이 (가는 아치, 안쪽은 비어 있음)
for (x,y) in [(2,6),(2,5),(2,4),(3,3),(4,2),(5,1),(6,1),(7,1),(8,1),(9,1),(10,1),(11,2),(12,3),(13,4),(13,5),(13,6)]: s[(x,y)]='h'
for (x,y) in [(5,1),(6,1),(7,1),(3,3)]: s[(x,y)]='H'
# 바구니 몸통 (아래로 좁아짐), 엮은 무늬
for y in range(9,15):
    inset = (y-9)//3
    for x in range(1+inset, 15-inset):
        c = 'b' if (x + (y//2)) % 2 == 0 else 'd'
        if y in (9,): c = 'B' if x%2 else 'b'      #테두리 위쪽 밝게
        if y == 14: c = 'D'
        s[(x,y)] = c
# 천 (빨강/흰 체크), 바구니 위로 살짝 덮임
for y in range(7,10):
    for x in range(2,14):
        if y==7 and x in (2,13): continue
        s[(x,y)] = 'r' if (x//2 + y)%2==0 else 'w'
s[(1,9)]='r'; s[(14,9)]='w'
# 빵 덩어리 (왼쪽)
for (x,y) in [(4,6),(5,6),(6,6),(7,6),(5,5),(6,5)]: s[(x,y)]='y'
s[(5,5)]='Y'; s[(6,5)]='Y'; s[(5,6)]='o'; s[(7,6)]='o'
# 사과 (오른쪽)
for (x,y) in [(9,5),(10,5),(11,5),(9,6),(10,6),(11,6)]: s[(x,y)]='a'
s[(9,5)]='A'; s[(10,4)]='g'
item=draw(16,16,s)
item.save('food_bag.png'); print('item', item.getbbox())
# ---- 10x10 탭 아이콘 ----
t={}
for (x,y) in [(2,3),(3,2),(4,1),(5,1),(6,2),(7,3)]: t[(x,y)]='h'
for y in range(5,9):
    ins=(y-5)//2
    for x in range(1+ins,9-ins): t[(x,y)]= 'b' if (x+y)%2==0 else 'd'
for x in range(1,9): t[(x,4)]='r' if x%2 else 'w'
t[(4,3)]='a'; t[(5,3)]='a'
icon=draw(10,10,t); icon.save('food_bag_icon.png'); print('icon', icon.getbbox())
w=Image.new('RGBA',(16*16+20+10*16,256),(60,60,70,255))
w.alpha_composite(item.resize((256,256),Image.NEAREST),(0,0)); w.alpha_composite(icon.resize((160,160),Image.NEAREST),(276,0))
w.save('preview.png')
