import sys, importlib, time
sys.path.insert(0, '/home/claude/work/vc4')
import build4 as B, mock4
from PIL import Image
WATER = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water_blood.png'
ROOM2 = [
    "########################",
    "##D###B####D######B##D##",
    "##..,...\"\"...._s_.....##",
    "##.<...T.t....___..>..##",
    "##..W..w..P..A..X.....##",
    "#####+###L####c###'#####",
    "##S...~~~..R..r..#....##",
    "##...~~~~~....e..+....##",
    "##.\"\"\"..T....,...#..T.##",
    "##..___......S...L....##",
    "####D####+#####B########",
    "########################",
]
def run(modname, prefix, room=None, scale=1, water=WATER):
    t = time.time()
    A = importlib.import_module(modname)
    bun = A.bundle()
    s = B.build(bun)
    carpet = bun.carpet_edges() is not None
    s.save(prefix + '_sheet.png')
    B.save_preview(s, prefix + '_sheet2x.png', 2)
    im = mock4.render(room or ROOM2, prefix + '_sheet.png', water, scale, carpet=carpet)
    im.save(prefix + '_room.png')
    print('built in %.1fs' % (time.time() - t))
    return s, im
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
