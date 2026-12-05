import sys, importlib, time
sys.path.insert(0, '/home/claude/work/cv'); sys.path.insert(0, '/home/claude/work/vc5')
import build5 as B, mock5
from PIL import Image
WATER = '/home/claude/work/cv/water_crystal24.png'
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
def run(prefix='cv'):
    t = time.time()
    A = importlib.import_module('cv24_art')
    bun = A.bundle()
    s = B.build(bun)
    s.save(prefix + '_sheet.png')
    B.save_preview(s, prefix + '_sheet2x.png', 2)
    im = mock5.render(ROOM, prefix + '_sheet.png', WATER, 1, carpet=False, water_k=1.5)
    im.save(prefix + '_room.png')
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(prefix + '_room2x.png')
    print('built in %.1fs' % (time.time() - t), im.size)
if __name__ == '__main__':
    run()
