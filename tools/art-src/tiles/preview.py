# 현대 세계 지도를 대략적으로 그려 보는 미리보기 (게임과 완전히 같지는 않음)
from PIL import Image
T=Image.open('tiles_modern.png').convert('RGBA')
road=Image.open('modern_road.png').convert('RGBA')
def tile(c,r): return T.crop(((c-1)*16,(r-1)*16,c*16,r*16))
MAP=[
"#################################",
"#BBBBBBB#.......#.......#BBB.BBB#",
"#.......#.......#.......#.......#",
"#.......#.......#.......#.......#",
"#.......#.......#.......#.......#",
"##=#+#=###=#+#=###=#+#=###=#+#=##",
"#_L___V_L_____TL_______L_T___L_#",
"#,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,#",
"#,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,#",
"#_L___T_L_______________L_V___L_#",
"##=#+#=##_______________#=##+##=#",
"#.......#\"_____________\"#.......#",
"#.......#__\"___~~~___\"__#.......#",
"#.......#__\"___~~~___\"__#.......#",
"#.......#___b___@___b___#.......#",
"#.......#\"_____________\"#.......#",
"#################################"]
MAP[1]="#.......#.......#.......#BBB.BBB#"
W,H=len(MAP[0]),len(MAP)
img=Image.new('RGBA',(W*16,H*16+16),(0,0,0,255))
def at(x,y): 
    if 0<=y<H and 0<=x<len(MAP[y]): return MAP[y][x]
    return '#'
wallish='#=B'
over=[]
for y in range(H):
    for x in range(W):
        ch=at(x,y); X,Y=x*16,y*16+16
        if ch in ',': t=tile(1 if (x*7+y*3)%2 else 7,1)
        elif ch in '_': t=tile(2 if (x+y)%2 else 8,1)
        elif ch=='.': t=tile(5 if (x+y)%2 else 11,1)
        elif ch=='"': t=tile(3,1)
        elif ch=='~': t=Image.new('RGBA',(16,16),(80,150,220,255))
        elif ch=='+': t=tile(1,8)
        elif ch in 'LVTb':
            idx='LVTb'.index(ch); t=tile(1+idx,9); over.append((X,Y-16,tile(1+idx,16)))
        elif ch in wallish:
            below=at(x,y+1)
            if below not in wallish and below!='+':
                v=0
                if at(x+1,y) not in wallish: v|=1
                if at(x-1,y) not in wallish: v|=2
                if ch=='#': t=tile(1+v,6 if (x%2) else 7)
                elif ch=='=': t=tile(5+v,6 if (x//4)%2 else 7)
                else: t=tile(13,6)
                over.append((X,Y-16,tile(1,13)))
            else:
                t=Image.new('RGBA',(16,16),(0,0,0,255))
        else: t=Image.new('RGBA',(16,16),(255,0,255,255))
        img.paste(t,(X,Y),t)
img.paste(road,(16,7*16+16),road)
for X,Y,t in over: img.paste(t,(X,Y),t)
img=img.resize((img.width*2,img.height*2),Image.NEAREST)
img.save('map_preview.png'); print(img.size)
