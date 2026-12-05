from minirender import render
from compose import Sheet
from PIL import Image
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
GE=[
"####################",
"##D####B####D#######",
"#...,..U....,.F.,.##",
"#.T..T..\"\"\"......S.#",
"#..,....\"\"\"\".,..s..#",
"#.<...G.\"\"..._____.#",
"###'####PPP##_____.#",
"#..,.T..,....,..>..#",
"####################",
]
if __name__=='__main__':
    im=render(Sheet(A+'tiles_gnoll_empire.png',16),GE)
    im.save('ge_scene.png'); im.resize((im.width*3,im.height*3),Image.NEAREST).save('/tmp/ge_scene3.png')
