import sys, importlib
sys.path.insert(0, '/home/claude/work/vc2'); sys.path.insert(0, '/home/claude/work/vc3')
import build3 as B, mock
from PIL import Image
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
    "##...........S...L....##",
    "####D####+#####B########",
    "########################",
]
def run(modname, out_prefix, water='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water_blood.png', room=None, scale=2):
    A = importlib.import_module(modname)
    s = B.build(A)
    s.save(out_prefix + '_sheet.png')
    B.save_preview(s, out_prefix + '_sheet3x.png', 3)
    im = mock.render(room or mock.ROOM, out_prefix + '_sheet.png', water, scale)
    im.save(out_prefix + '_mock.png')
    return s
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
