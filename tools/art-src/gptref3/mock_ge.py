import sys
sys.path.insert(0,'/home/claude/work/cv16')
from PIL import Image
import mock16
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
GE_ROOM = [
    "##########################",
    "###D####B####D######D#####",
    "##,..,.TTT..,##..,..R.,..#",
    "#D,<....Tt...##.._._.r...#",
    "#D,.~~~.....,,R',.._.....D",
    "##.~~~~~..\"\"\"..##..S....D#",
    "###..~~..\"\"\"\"..##+####'###",
    "####....S.\"\"..RRRR..T...X#",
    "#D,..P...W..,.,,,,.,TT..##",
    "##..X....,...w.##...t..>.#",
    "####+####D####+####L######",
    "##########################",
]
im = mock16.render(GE_ROOM, A+'tiles_gnoll_empire.png', A+'water2.png', 1, TS=16, carpet=False, water_k=1, seed=3)
im.save('ge_room.png'); im.resize((im.width*3, im.height*3), Image.NEAREST).save('ge_room3x.png'); print(im.size)
