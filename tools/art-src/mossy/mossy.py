# 이끼 낀 반지 14장(보석마다 하나)과 명멸검 (12-31) — python3 mossy.py [확인그림.png] [write]
#  items.png 64줄 9~16칸·29줄 11~16칸 : 이끼 낀 반지 (차례 = Ring.gems 차례, ItemSpriteSheet.MOSSY_RINGS)
#  items.png 63줄 13칸 : 명멸검. 원작 암살자의 칼 도트를 바탕으로 날의 왼쪽은 빛, 오른쪽은 어둠 (빛깔은 빛과 어둠의 파편과 같음)
#  반지의 보석 빛깔은 원작 반지 도트에서 그대로 가져옴 (고리만 빛바랜 금 + 이끼)
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'eastern'))
from icons import Icon, A
SHEET = Image.open(A + 'items.png').convert('RGBA')
CELLS = [(c, 64) for c in range(9, 17)] + [(c, 29) for c in range(11, 17)]
RING = ['..bc....',
        '.cccd.l.',
        '.lddfml.',
        'lmfgmmn.',
        'mg..gm..',
        'fg..fg..',
        'gmlffg..',
        '.nmmg...']
def ring(i):
    q = lambda x, y: '%02x%02x%02x' % SHEET.getpixel((i * 16 + x, 14 * 16 + y))[:3]
    p = dict(b=q(3, 1), c=q(4, 1), d=q(5, 2), f='d8ac48', g='a07028', l='b4dc58', m='6fa336', n='41701f')
    return Icon().grid(1, 1, p, RING).image()
SWORD = ['................',
         '............w...',
         '...........wv...',
         '..........wyd...',
         '.........wyvk...',
         '........wyvd....',
         '.......wyvk.....',
         '..v....yod......',
         '..dv..wyvk......',
         '...dvwyvd.......',
         '....vkdk........',
         '..gokdvv........',
         '.gonk..dv.......',
         '.onk............',
         '................',
         '................']
def sword():
    p = dict(w='fffbe0', y='ffe27a', o='f0b038', n='b87820', g='ffe27a', v='9468e0', d='5c3a9c', k='34205c')
    return Icon().grid(0, 0, p, SWORD).image()
def main(args):
    rings = [ring(i) for i in range(14)]; sw = sword()
    for a in args:
        if a.endswith('.png'):
            W = Image.new('RGBA', (16 * 9, 16 * 4), (74, 66, 58, 255))
            for i, r in enumerate(rings): W.alpha_composite(r, (i % 7 * 16, i // 7 * 16)); W.alpha_composite(SHEET.crop((i * 16, 224, i * 16 + 16, 240)), (i % 7 * 16, 32 + i // 7 * 16))
            W.alpha_composite(sw, (7 * 16 + 8, 0)); W.alpha_composite(SHEET.crop((192, 112, 208, 128)), (7 * 16 + 8, 24)); W.alpha_composite(SHEET.crop((0, 880, 16, 896)), (7 * 16 + 8, 48))
            W.resize((W.width * 7, W.height * 7), 0).save(a)
    if 'write' in args:
        for (c, r), im in zip(CELLS + [(13, 63)], rings + [sw]): SHEET.paste(im, ((c - 1) * 16, (r - 1) * 16))
        SHEET.save(A + 'items.png')
if __name__ == '__main__': main(sys.argv[1:])
