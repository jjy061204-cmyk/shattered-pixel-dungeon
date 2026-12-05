from PIL import Image
import sys
R='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
im=Image.open(R+sys.argv[1]).convert('RGBA'); px=im.load()
def lum(p): return (p[0]*3+p[1]*6+p[2])//10
chars=" .:-=+*#%@"
for i in map(int,sys.argv[2:]):
    X=(i%16)*16; Y=(i//16)*16
    print('tile',i)
    for y in range(16):
        row=''
        for x in range(16):
            p=px[X+x,Y+y]
            if p[3]==0: row+='~'
            elif p[0]+p[1]+p[2]<12: row+='K'
            else: row+=chars[min(9,lum(p)*10//256)]
        print(row)
