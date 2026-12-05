import sys
from PIL import Image
import mock16
WATER = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water2.png'
ROOM = [
    "##############################",
    "###DD###B####D###DD####D###D##",
    "##,.,..TTT..,##.,_.,.D#.,,...#",
    "#D,<....Tt...##..___..s...>.,#",
    "#D,.~~~.....,,R',.._.....,..,D",
    "##.~~~~~..\"\"\"..##.......#..,D#",
    "###..~~..\"\"\"\"..##+####'###+###",
    "####....S.\"\"..RRRR..T...X...D#",
    "#D,..P...W..,.,,,,.,TT.......##",
    "##..X....,...w.##...t...  ...#",
    "####+####D####+####L###c#..###",
    "##############################",
]
im = mock16.render(ROOM, 'tiles_crystal_vein16.png', WATER, 1, TS=16, carpet=False, water_k=1, seed=int(sys.argv[1]) if len(sys.argv) > 1 else 3)
im.save('room.png'); im.resize((im.width * 3, im.height * 3), Image.NEAREST).save('room3x.png')
im.crop((0, 0, 240, 112)).resize((1440, 672), Image.NEAREST).save('z1.png')
im.crop((208, 0, 480, 112)).resize((1632, 672), Image.NEAREST).save('z2.png')
im.crop((0, 96, 240, 192)).resize((1440, 576), Image.NEAREST).save('z3.png')
im.crop((208, 96, 480, 192)).resize((1632, 576), Image.NEAREST).save('z4.png')
print(im.size)
