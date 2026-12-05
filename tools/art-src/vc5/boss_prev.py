import sys
from PIL import Image
import mock4
from hd import zoom
MAP = [
    "#######################",
    "#####w#####w#####w#####",
    "#L.......__T__.......L#",
    "#..P.....~~~~~.....P..#",
    "#.........~~~.........#",
    "#..P.......C.......P..#",
    "#.........~~~.........#",
    "#..P.....~~~~~.....P..#",
    "#L...................L#",
    "##########...##########",
    "##########...##########",
    "#########.....#########",
    "#########..<..#########",
    "#########.....#########",
    "#######################",
]
conv = {'w': '#', 'L': '_', 'T': '_', 'C': '_', 'P': 's'}
rows = [''.join(conv.get(c, c) for c in r) for r in MAP]
sheet = sys.argv[1] if len(sys.argv) > 1 else 'c4_sheet.png'
out = sys.argv[2] if len(sys.argv) > 2 else 'boss4.png'
im = mock4.render(rows, sheet, '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/water_blood.png', 1)
props = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vc_props.png').convert('RGBA')
def prop(i):
    return zoom(props.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16)), 2)
win = Image.open('vc_window_hd.png').crop((0, 0, 32, 32))
for y, r in enumerate(MAP):
    for x, c in enumerate(r):
        if c == 'w': im.alpha_composite(win, (x * 32, y * 32))
        if c == 'T': im.alpha_composite(prop(20), (x * 32, y * 32))
        if c == 'C': im.alpha_composite(prop(16), (x * 32, y * 32))
        if c == 'L': im.alpha_composite(prop(5), (x * 32, y * 32))
for wx in (5, 11, 17):
    for y in range(2, 9):
        if abs(wx - 11) <= 1 and abs(y - 5) <= 1: continue
        sh = Image.new('RGBA', (32, 32), (184, 208, 255, 33))
        im.alpha_composite(sh, (wx * 32, y * 32))
im.save(out)
