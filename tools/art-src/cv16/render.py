import sys
sys.path.insert(0, '/home/claude/work/vc5')
import mock5
from PIL import Image
WATER = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water2.png'
ROOM = [
    "##########################",
    "###D####B####D###B########",
    "##..,..TTT...##..._..D####",
    "##.<....Tt..R##..___..>.##",
    "#D..~~~.....,..'..._..r..#",
    "##.~~~~~..\"\"\"..##.......##",
    "###..~~..\"\"\"\"R.##+####'###",
    "####....S.\"\"..###..T..s..#",
    "#D...P...W...,.....TT..A.#",
    "##..X....r...w.##...t....#",
    "####+####D####+####L###c##",
    "##########################",
]
im = mock5.render(ROOM, 'tiles_crystal_vein16.png', WATER, 1, TS=16, carpet=False, water_k=1)
im.save('room.png'); im.resize((im.width * 3, im.height * 3), Image.NEAREST).save('room3x.png')
print(im.size)
