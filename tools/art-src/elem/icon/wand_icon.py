from PIL import Image
G = [
"................",
"..........ooo...",
".........oWGgo..",
"....oo..ocGGGo..",
"...oLlo.owcGgo..",
"...oLLlobwooo...",
"....olobwo.ooo..",
".....obwo.oLllo.",
"....obwo..oLLo..",
"...obwo....oo...",
"..obwo..........",
".obwo...........",
"obwo............",
"owo.............",
".o..............",
"................",
]
P = {'o': (38, 24, 18), 'b': (112, 70, 38), 'w': (184, 128, 70), 'c': (150, 100, 52), 'G': (84, 214, 124),
     'W': (226, 255, 226), 'g': (36, 140, 76), 'L': (76, 168, 58), 'l': (160, 222, 100)}
im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y, r in enumerate(G):
    assert len(r) == 16, (y, len(r))
    for x, ch in enumerate(r):
        if ch in P: im.putpixel((x, y), P[ch] + (255,))
im.save('forest_wand16.png')
bg = Image.new('RGBA', (16, 16), (60, 60, 70, 255)); bg.alpha_composite(im); bg.resize((160, 160), Image.NEAREST).save('fw_big.png')
