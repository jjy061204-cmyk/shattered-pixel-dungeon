# 핏빛 성배 기술 아이콘 (hero_icons 112~114: 배경 있음, 120~122: 행동 표시용 배경 없음)
from PIL import Image
P = {'W': (244, 238, 246), 'S': (186, 180, 204), 'R': (230, 44, 66), 'r': (150, 16, 40), 'H': (255, 170, 180), 'K': (24, 4, 10)}
BG = (64, 8, 24)
DRAIN = [
"................",
"................",
".WWWWWWWWWWWWWW.",
"..WWW.SS.SS.WWW.",
"..WWW.......WWW.",
"..WWS.......SWW.",
"...WS.......SW..",
"...WS...R...SW..",
"...W...RRR...W..",
"...W...RHR...W..",
"......RRHRR.....",
"......RRRRR.....",
"......rRRRr.....",
".......rrr......",
"................",
"................"]
MIST = [
"................",
"................",
"..W..........W..",
".WW...W..W...WW.",
".WWW..WWWW..WWW.",
"WWWWW.WRRW.WWWWW",
"WWWWWWWWWWWWWWWW",
"WWSWWWWWWWWWWSWW",
"WS..WWWWWWWW..SW",
"S....WWSSWW....S",
"......S..S......",
"..SSS......SSS..",
"....SSSSSS......",
".......SSSSS....",
"................",
"................"]
MEND = [
"................",
"................",
"...RRR....RRR...",
"..RHRRR..RRRRR..",
"..RHRRRRRRRRRR..",
"..RRRRRWWRRRRr..",
"..RRRWWWWWWRRr..",
"...RRWWWWWWRr...",
"...RRRRWWRRRr...",
"....RRRWWRRr....",
".....RRRRRr.....",
"......RRRr......",
".......Rr.......",
"................",
"................",
"................"]
def draw(grid, bg):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    if bg:
        for y in range(16):
            for x in range(16):
                if (x in (0, 15)) and (y in (0, 15)): continue
                im.putpixel((x, y), BG + (255,))
    for y, row in enumerate(grid):
        assert len(row) == 16, (grid[0], y, len(row))
        for x, ch in enumerate(row):
            if ch in P: im.putpixel((x, y), P[ch] + (255,))
    return im
path = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/hero_icons.png'
sheet = Image.open(path).convert('RGBA')
pv = Image.new('RGBA', (16*6 + 14, 20), (60, 60, 70, 255))
for i, g in enumerate((DRAIN, MIST, MEND)):
    for off, bg in ((112, True), (120, False)):
        idx = off + i; im = draw(g, bg)
        x, y = (idx % 8)*16, (idx // 8)*16
        sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.paste(im, (x, y))
        pv.alpha_composite(im, (2 + (i + (0 if bg else 3))*18, 2))
sheet.save(path)
pv.resize((pv.width*8, pv.height*8), Image.NEAREST).save('icons_pv.png')
