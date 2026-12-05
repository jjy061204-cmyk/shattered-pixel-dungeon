# 지휘관 전직 아이콘(hero_icons 99) + 지휘관 특성 아이콘 3개(talent_icons 369~371)
import sys
sys.path.insert(0, '/home/claude/work/tamer/sub')
from draw import tile, paint, talent, CAP_PAL, CAPSULE, A, OUT
from PIL import Image
FLAG_PAL = {'k': (30, 20, 28), 'p': (110, 80, 50), 'P': (160, 120, 70), 'R': (220, 60, 50), 'r': (150, 34, 30), 'W': (250, 240, 220), 'b': (119, 203, 240)}
FLAG = [
    "kk.......",
    "kPkkkkkk.",
    "kPkRRRRRk",
    "kPkRWWRRk",
    "kPkRWbWRk",
    "kPkRRWRrk",
    "kPkRRRrk.",
    "kPkkkkk..",
    "kPk......",
    "kPk......",
    "kpk......",
    "kpk......",
    ".k.......",
]
def commander():
    t = tile((150, 70, 40), (128, 58, 32))
    paint(t, 3, 1, FLAG, FLAG_PAL)
    return t
SYMS = {
    'SIGNATURE_DRILL': (["W.W.W", ".WWW.", "WWwWW", ".WWW.", "W.W.W"], (190, 120, 20), (255, 240, 150), (255, 210, 90)),
    'QUICK_COMMAND':   ([".WWW.", "W.w.W", "W.wwW", "W...W", ".WWW."], (60, 110, 190), (220, 240, 255), (160, 200, 255)),
    'STEADY_GUARD':    (["WWWWW", "WwwwW", "WwwwW", ".WwW.", "..W.."], (60, 140, 70), (220, 255, 220), (150, 220, 150)),
}
icons = [commander()] + [talent(*SYMS[k]) for k in ('SIGNATURE_DRILL', 'QUICK_COMMAND', 'STEADY_GUARD')]
pv = Image.new('RGBA', (len(icons) * 104, 104), (40, 40, 48, 255))
for k, im in enumerate(icons):
    big = im.resize((96, 96), Image.NEAREST); pv.paste(big, (k * 104 + 4, 4), big)
pv.save(OUT + 'pv2.png')
if len(sys.argv) > 1:
    h = Image.open(A + 'interfaces/hero_icons.png').convert('RGBA')
    h.paste(icons[0], ((99 % 8) * 16, (99 // 8) * 16)); h.save(A + 'interfaces/hero_icons.png')
    t = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
    for k, im in enumerate(icons[1:]):
        idx = 369 + k; t.paste(im, ((idx % 32) * 16, (idx // 32) * 16))
    t.save(A + 'interfaces/talent_icons.png'); print('written')
