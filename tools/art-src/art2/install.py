# 새 도트를 게임 그림 파일에 넣고, ItemSpriteSheet의 크기 정보도 맞춤
import re, sys
sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image
from items2 import I
import parfait24 as parfait, props2, props3
from newgoods import N
from drinks import D

REPO = '/home/claude/shattered-pixel-dungeon/core/src/main'
SPR = REPO + '/assets/sprites/'
ENV = REPO + '/assets/environment/custom_tiles/'
JAVA = REPO + '/java/com/shatteredpixel/shatteredpixeldungeon/sprites/ItemSpriteSheet.java'

ROW = {'FOOD': 32, 'WEAPON': 33, 'MISC': 34, 'FOOD2': 35, 'ARMOR': 36, 'MISC2': 37}
PLACE = {   # 이름: (줄, 칸, 자바 상수)
    'pudding': ('FOOD', 5, 'PUDDING'), 'bananamilk': ('FOOD', 6, 'BANANA_MILK'), 'butter': ('FOOD', 7, 'BUTTER'),
    'kimbap': ('FOOD', 8, 'TRIANGLE_KIMBAP'), 'ramen': ('FOOD', 9, 'CUP_RAMEN'), 'chocobar': ('FOOD', 10, 'CHOCO_BAR'),
    'water': ('FOOD', 11, 'BOTTLED_WATER'), 'iondrink': ('FOOD', 12, 'ION_DRINK'), 'latte': ('FOOD', 13, 'CAFE_LATTE'),
    'croissant': ('FOOD', 14, 'CROISSANT'), 'macaron': ('FOOD', 15, 'MACARON'),
    'crowbar': ('WEAPON', 1, 'CROWBAR'),
    'ticket': ('MISC', 0, 'DIMENSION_TICKET'), 'ticket_return': ('MISC', 1, 'DIMENSION_RETURN_TICKET'),
    'bandage': ('MISC', 2, 'BANDAGE'), 'painkiller': ('MISC', 3, 'PAINKILLER'), 'antidote': ('MISC', 4, 'ANTIDOTE'),
    'painpatch': ('MISC', 5, 'PAIN_PATCH'), 'eyedrops': ('MISC', 6, 'EYE_DROPS'), 'citymap': ('MISC', 7, 'CITY_MAP'),
    'encyclopedia': ('MISC', 8, 'ENCYCLOPEDIA'), 'workbook': ('MISC', 9, 'WORKBOOK'), 'comic': ('MISC', 10, 'COMIC_BOOK'),
    'flashlight': ('MISC', 11, 'FLASHLIGHT'), 'ducttape': ('MISC', 12, 'DUCT_TAPE'), 'extinguisher': ('MISC', 13, 'FIRE_EXTINGUISHER'),
    'whistle': ('MISC', 14, 'WHISTLE'), 'coin': ('MISC', 15, 'MODERN_COIN'),
    'bubbletea': ('FOOD2', 0, 'BUBBLE_TEA'),
    'hoodie': ('ARMOR', 0, 'HOODIE'), 'padded': ('ARMOR', 1, 'PADDED_JACKET'), 'leather': ('ARMOR', 2, 'LEATHER_JACKET'),
}
sheet = Image.open(SPR + 'items.png').convert('RGBA')
assert sheet.size == (256, 640), sheet.size
java = open(JAVA, encoding='utf-8').read()
def place(im, row, col, const):
    global java
    assert im.width <= 16 and im.height <= 16, (const, im.size)
    x, y = col * 16, ROW[row] * 16
    sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y))
    sheet.paste(im, (x, y))
    pat = re.compile(r'assignItemRect\(\s*' + const + r'\s*,\s*\d+\s*,\s*\d+\s*\)')
    assert pat.search(java), const
    java = pat.sub(f'assignItemRect({const}, {im.width}, {im.height})', java, count=1)
I['kimbap'] = D['kimbap']
for k, (row, col, const) in PLACE.items():
    place(I[k], row, col, const)
for col, (k, const) in enumerate((('barleytea', 'BARLEY_TEA'), ('cider', 'CIDER'), ('cola', 'COLA'), ('cancoffee', 'CAN_COFFEE'), ('sikhye', 'SIKHYE'), ('grape', 'GRAPE_JUICE')), start=2):
    place(D[k], 'FOOD2', col, const)
NEWP = {'hotbar': ('FOOD2', 8, 'HOT_BAR'), 'chips': ('FOOD2', 9, 'POTATO_CHIPS'), 'dosirak': ('FOOD2', 10, 'DOSIRAK'),
        'americano': ('FOOD2', 11, 'ICED_AMERICANO'), 'waffle': ('FOOD2', 12, 'WAFFLE'),
        'ointment': ('MISC2', 0, 'BURN_OINTMENT'), 'motionpill': ('MISC2', 1, 'MOTION_PILL'),
        'survivalguide': ('MISC2', 2, 'SURVIVAL_GUIDE'), 'crossword': ('MISC2', 3, 'CROSSWORD'),
        'handwarmer': ('MISC2', 4, 'HAND_WARMER'), 'hammer': ('WEAPON', 2, 'CLAW_HAMMER'),
        'tracksuit': ('ARMOR', 3, 'TRACKSUIT'), 'trenchcoat': ('ARMOR', 4, 'TRENCH_COAT')}
for k, (row, col, const) in NEWP.items():
    place(N[k], row, col, const)
from stalls import F as SF
for k, (row, col, const) in {'tteokbokki': ('FOOD2', 13, 'TTEOKBOKKI'), 'sundae': ('FOOD2', 14, 'SUNDAE'), 'odeng': ('FOOD2', 15, 'ODENG'),
        'gyeranppang': ('MISC2', 5, 'GYERANPPANG'), 'hotteok': ('MISC2', 6, 'HOTTEOK'), 'dakkochi': ('MISC2', 7, 'DAKKOCHI'),
        'sotteok': ('MISC2', 8, 'SOTTEOK'), 'sweetpotato': ('MISC2', 9, 'SWEET_POTATO'), 'chestnut': ('MISC2', 10, 'CHESTNUTS')}.items():
    place(SF[k], row, col, const)
place(parfait.SD, 'FOOD2', 1, 'PARFAIT')
sheet.save(SPR + 'items.png')
open(JAVA, 'w', encoding='utf-8').write(java)

hd = Image.new('RGBA', (256, 32), (0, 0, 0, 0))
hd.paste(parfait.HD, (0, 0))
hd.save(SPR + 'items_hd.png')

ps0, cs0 = props3.build()
import street, parking, stalls
from props2 import clerk as mkclerk
ps0 = street.build(ps0)
ps = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); ps.paste(ps0, (0, 0))
for c, (left, right) in enumerate(parking.cars()):
    i = 128 + c * 4
    ps.paste(left, ((i % 16) * 16, (i // 16) * 16)); ps.paste(right, (((i + 2) % 16) * 16, ((i + 2) // 16) * 16))
for t, im in enumerate(stalls.CARTS):
    i = 144 + t * 2; ps.paste(im, ((i % 16) * 16, (i // 16) * 16))
for k, i in (('fence', 160), ('barrier', 161), ('csign', 162), ('sandpile', 163), ('pipes', 164), ('mixer', 165), ('toilet', 166), ('dirt', 167)):
    ps.paste(stalls.CONSTRUCT[k], ((i % 16) * 16, (i // 16) * 16))
ps.paste(stalls.EXCAVATOR, ((168 % 16) * 16, (168 // 16) * 16))
cs = Image.new('RGBA', (28, 14 * 11), (0, 0, 0, 0)); cs.paste(cs0, (0, 0))
for r, (art, ex) in enumerate(stalls.VENDORS):
    cs.paste(mkclerk(art, ex, True), (0, (7 + r) * 14)); cs.paste(mkclerk(art, ex, False), (14, (7 + r) * 14))
import shutil
shutil.copy('/home/claude/work/art2/modern_floors.png', ENV + 'modern_floors.png')
shutil.copy('/home/claude/work/art2/modern_parking.png', ENV + 'modern_parking.png')
ps.save(ENV + 'modern_props.png')
cs.save(SPR + 'clerks.png')
Image.open('/home/claude/work/art2/modern_road5.png').save(ENV + 'modern_road.png')
import shutil
shutil.copy('/home/claude/work/art2/vending_ui.png', SPR + 'vending_ui.png')
shutil.copy('/home/claude/work/art2/modern_ui.png', SPR + 'modern_ui.png')
print('installed', len(PLACE) + 1, 'items; props', ps.size, 'clerks', cs.size)
