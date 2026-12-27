# 현대 도시 음식·편의점 상품 도트를 한 장으로 (12-28)
#   python3 food_sheet.py [write] [확인.png]
#   px_shop·px_stall·px_store.py의 원작식 도트(1배, 몸 14칸 + 둘레 외곽선)를 모아 sprites/items_food.png와 sprites/FoodSheet.java(자동으로 만드는 표)를 만듦
#   새 상품은 NEW 끝에 이름 하나(번호가 저장되지는 않음) + px_*.py에 g(이름, 격자)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main')
from food_px import ICON, Image, sheet
import px_shop, px_stall, px_store
#원래 있던 음식: ItemSpriteSheet의 이름. 파르페(PARFAIT)는 '유난히 정교하게 그려진' 것이 이 음식의 농담이라 예전 큰 그림(items_hd.png) 그대로 둠
OLD = '''
 HAMBURGER DOUBLE_CHEESEBURGER SHRIMP_BURGER CHICKEN_BURGER FRIED_CHICKEN SPICY_CHICKEN SOY_CHICKEN DAKGANGJEONG SCALLION_CHICKEN GARLIC_CHICKEN CHEESE_CHICKEN 
 FRENCH_FRIES ONION_RINGS CHICKEN_NUGGETS CHEESE_STICKS APPLE_PIE SOFT_CONE MILKSHAKE CHEESE_BALLS COLESLAW PICKLED_RADISH BANANA_MILK STRAWBERRY_MILK CUP_COFFEE 
 ICED_AMERICANO CAFE_LATTE BUBBLE_TEA MATCHA_LATTE LEMONADE STRAWBERRY_CAKE WAFFLE CROISSANT MACARON PUDDING CHEESECAKE SCONE TIRAMISU ENERGY_DRINK ION_DRINK 
 BOTTLED_WATER BARLEY_TEA CAN_COFFEE SIKHYE GRAPE_JUICE COLA CIDER TTEOKBOKKI SUNDAE ODENG FRIED_DUMPLINGS SEAWEED_ROLLS SQUID_FRITTERS RABOKKI MINI_GIMBAP BUNGEOPPANG 
 GYERANPPANG HOTTEOK CUSTARD_FISHBREAD WALNUT_CAKES FLOWER_BREAD PEANUT_BREAD SEED_HOTTEOK DAKKOCHI SOTTEOK RICECAKE_SKEWER LAMB_SKEWER BACON_TOMATO_SKEWER SHRIMP_SKEWER 
 PORK_SKEWER SWEET_POTATO CHESTNUTS GRILLED_CORN BUTTER_POTATOES GRILLED_RICECAKE GRILLED_FILEFISH GINKGO_SKEWER POPCORN NACHOS HOTDOG CARAMEL_POPCORN BUTTER_SQUID 
 CHURROS PRETZEL SLUSH APPLE BANANA STRAWBERRY GRAPES WATERMELON TANGERINE PEACH KIWI PINEAPPLE MANGO BLUEBERRIES CHERRIES LOLLIPOP COTTON_CANDY GUMMY_BEARS STAR_CANDY 
 DALGONA MINT_CANDY TANGHULU MARSHMALLOWS JELLY_BEANS CARAMELS TRUFFLES CHOCO_BAR ARMY_STEW_KIT GAMBAS_KIT CREAM_PASTA_KIT MALATANG_KIT STEAK_KIT NABE_KIT BIBIMBAP_KIT 
 SUNDUBU_KIT PAJEON_KIT GALBI_KIT TRIANGLE_KIMBAP GIMBAP DOSIRAK EGG_SANDWICH CUP_RAMEN HOT_BAR STEAMED_BUN BAKED_EGGS POTATO_CHIPS ICE_BAR BUTTER HAND_WARMER'''.split()
#새 상품: FoodSheet에 번호가 생김 (편의점 상품·생활용품·햄버거 세트)
NEW = '''
 TUNA_TRIANGLE BIBIM_TRIANGLE CUTLET_BOX PORK_CUP_RICE HAM_SANDWICH STORE_BURGER CANNED_HAM JJAJANG_CUP UDON_CUP FIRE_NOODLES RICE_NOODLE_CUP CUP_TTEOKBOKKI 
 FRIED_DRUMSTICK GRILLED_SAUSAGE CHEESE_CORNDOG SMOKED_CHICKEN MEAT_BUN FISHCAKE_CUP RED_BEAN_BREAD CREAM_BREAD SOBORO_BREAD PIZZA_BREAD CASTELLA SHRIMP_CHIPS CONE_CHIPS 
 TWIST_CHIPS CHOCO_STICKS CHOCO_PIE MIXED_NUTS BEEF_JERKY CHEWING_GUM GRAPE_JELLY ICE_SANDWICH NUT_CONE TUBE_ICE CHOCO_ICE_BAR BINGSU_CUP CHOCO_MILK SOY_MILK YOGURT_DRINK 
 STRING_CHEESE VITAMIN_DRINK ORANGE_JUICE MILK_TEA HANGOVER_TONIC WET_TISSUE DUST_MASK BATTERY LIGHTER VINYL_UMBRELLA SCRATCH_TICKET DISPOSABLE_CAMERA SET_HAMBURGER 
 SET_DOUBLE SET_SHRIMP SET_CHICKEN'''.split()
COLS, PITCH = 14, 18
def main():
    names = OLD + NEW; rows = (len(names) + COLS - 1) // COLS; W, H = COLS * PITCH, rows * PITCH
    s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); P = 'com.shatteredpixel.shatteredpixeldungeon.'
    j = '/*\n * Shattered Pixel Dungeon 모드: 현대 도시 음식·편의점 상품 그림 자리 (12-28)\n *  tools/art-src/market/food_sheet.py 가 만드는 파일 - 직접 고치지 말 것\n */\n\npackage %ssprites;\n\nimport com.watabou.utils.RectF;\n\n//items_food.png: 원작 아이템과 같은 1배 도트 (칸마다 그림 크기만큼)\npublic class FoodSheet {\n\n\tpublic static final int FIRST = 200000;\n\tprivate static final float TX_W = %df, TX_H = %df;\n\n' % (P, W, H)
    for i, n in enumerate(NEW): j += '\tpublic static final int %-18s= FIRST+%d;\n' % (n, i)
    j += '\n\tprivate static final java.util.HashMap<Integer, short[]> AT = new java.util.HashMap<>();\n\tprivate static void at( int image, int x, int y, int w, int h ){ AT.put( image, new short[]{ (short) x, (short) y, (short) w, (short) h } ); }\n\tstatic {\n'
    for i, n in enumerate(names):
        im = ICON[n]; assert im.width <= 16 and im.height <= 16, (n, im.size)
        x, y = i % COLS * PITCH + 1, i // COLS * PITCH + 1; s.paste(im, (x, y)); j += '\t\tat( %s%s, %d, %d, %d, %d );\n' % ('ItemSpriteSheet.' if n in OLD else '', n, x, y, *im.size)
    j += '\t}\n\n\tpublic static boolean has( int image ){\n\t\treturn AT.containsKey( image );\n\t}\n\tpublic static RectF rect( int image ){\n\t\tshort[] a = AT.get( image );\n\t\treturn new RectF( a[0]/TX_W, a[1]/TX_H, (a[0] + a[2])/TX_W, (a[1] + a[3])/TX_H );\n\t}\n}\n'
    if 'write' in sys.argv:
        s.save(os.path.join(ROOT, 'assets', 'sprites', 'items_food.png'))
        open(os.path.join(ROOT, 'java', *P.split('.')[:-1], 'sprites', 'FoodSheet.java'), 'w', encoding='utf8').write(j)
    out = [q for q in sys.argv[1:] if q.endswith('.png')]
    if out: sheet(names, 16, 6).save(out[0])
    print(len(names), s.size)
if __name__ == '__main__': main()
