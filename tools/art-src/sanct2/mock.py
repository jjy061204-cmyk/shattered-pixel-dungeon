from PIL import Image
T=Image.open('tiles_sanctuary.png').convert('RGBA')
W=Image.open('water_sanctuary.png').convert('RGBA')
def t(i): return T.crop(((i%16)*16,(i//16)*16,(i%16)*16+16,(i//16)*16+16))
# 간단한 방 모형: 위 벽(윗면+앞면), 바닥, 석상, 오벨리스크, 특수바닥, 풀, 물
cols,rows=12,9
im=Image.new('RGBA',(cols*16,rows*16),(0,0,0,255))
def put(x,y,i): im.alpha_composite(t(i),(x*16,y*16))
for x in range(cols):
    put(x,0,144+0)   # 내부 벽 윗면
    put(x,1,80 if x%5 else 84)     # 앞면 (일부 룬)
for y in range(2,rows):
    for x in range(cols):
        put(x,y,[0,6,12,0,1][(x*7+y*3)%5])
for (x,y) in ((5,4),(6,4),(5,5),(6,5),(7,4),(7,5),(5,6),(6,6),(7,6)): put(x,y,4)
for (x,y) in ((1,6),(2,6),(1,7),(2,7)): put(x,y,2)
# 물
for (x,y) in ((9,6),(10,6),(9,7),(10,7)):
    im.alpha_composite(W.crop((0,0,16,16)),(x*16,y*16)); 
put(2,3,128); put(2,2,240)     # 석상
put(9,3,130); put(9,2,242)     # 오벨리스크
put(4,7,131); put(4,6,243)     # 화로
put(10,4,20)                   # 받침대
put(6,7,72)
im=im.resize((im.width*4,im.height*4),Image.NEAREST); im.save('mock.png')
