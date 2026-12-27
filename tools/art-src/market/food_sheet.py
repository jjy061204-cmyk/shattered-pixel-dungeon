# 현대 도시 음식·편의점 상품의 정밀 도트를 한 장으로 (12-28, 사용자 요청: 음식 도트를 더 자세하게)
#   python3 food_sheet.py [write] [확인.png]
#   food1~5.py의 그림(32x32칸)을 모아 sprites/items_food.png와 sprites/FoodSheet.java(자동으로 만드는 표)를 만듦
#   게임에서는 0.5배로 그려 다른 아이템과 같은 16칸 자리에 들어감. 새 상품은 NEW 끝에 한 줄(번호가 저장되지는 않음)
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main')
from food_eng import make, sheet, Image
import food1 as a, food2 as b, food3 as c, food4 as d, food5 as e
#원래 있던 음식: ItemSpriteSheet의 이름 → 새 그림
OLD = {
 'HAMBURGER': a.hamburger, 'DOUBLE_CHEESEBURGER': a.doubleburger, 'SHRIMP_BURGER': a.shrimpburger, 'CHICKEN_BURGER': a.chickenburger,
 'FRIED_CHICKEN': a.friedchicken, 'SPICY_CHICKEN': a.spicychicken, 'SOY_CHICKEN': a.soychicken, 'DAKGANGJEONG': a.dakgangjeong, 'SCALLION_CHICKEN': a.scallionchicken, 'GARLIC_CHICKEN': a.garlicchicken, 'CHEESE_CHICKEN': a.cheesechicken,
 'FRENCH_FRIES': a.fries, 'ONION_RINGS': a.onionrings, 'CHICKEN_NUGGETS': a.nuggets, 'CHEESE_STICKS': a.cheesesticks, 'APPLE_PIE': a.applepie, 'SOFT_CONE': a.softcone, 'MILKSHAKE': a.milkshake, 'CHEESE_BALLS': a.cheeseballs, 'COLESLAW': a.coleslaw, 'PICKLED_RADISH': a.radish,
 'BANANA_MILK': b.bananamilk, 'STRAWBERRY_MILK': b.strawmilk, 'CUP_COFFEE': b.cupcoffee, 'ICED_AMERICANO': b.iced, 'CAFE_LATTE': b.latte, 'BUBBLE_TEA': b.bubbletea, 'MATCHA_LATTE': b.matchalatte, 'LEMONADE': b.lemonade,
 'STRAWBERRY_CAKE': b.strawcake, 'WAFFLE': b.waffle, 'CROISSANT': b.croissant, 'MACARON': b.macaron, 'PUDDING': b.pudding, 'PARFAIT': b.parfait, 'CHEESECAKE': b.cheesecake, 'SCONE': b.scone, 'TIRAMISU': b.tiramisu,
 'ENERGY_DRINK': b.energy, 'ION_DRINK': b.iondrink, 'BOTTLED_WATER': b.water, 'BARLEY_TEA': b.barleytea, 'CAN_COFFEE': b.cancoffee, 'SIKHYE': b.sikhye, 'GRAPE_JUICE': b.grapejuice, 'COLA': b.cola, 'CIDER': b.cider,
 'TTEOKBOKKI': c.tteokbokki, 'SUNDAE': c.sundae, 'ODENG': c.odeng, 'FRIED_DUMPLINGS': c.mandu, 'SEAWEED_ROLLS': c.gimmari, 'SQUID_FRITTERS': c.squidfry, 'RABOKKI': c.rabokki, 'MINI_GIMBAP': c.minigimbap,
 'BUNGEOPPANG': c.bungeo, 'GYERANPPANG': c.gyeran, 'HOTTEOK': c.hotteok, 'CUSTARD_FISHBREAD': c.custardfish, 'WALNUT_CAKES': c.walnut, 'FLOWER_BREAD': c.flowerbread, 'PEANUT_BREAD': c.peanutbread, 'SEED_HOTTEOK': c.seedhotteok,
 'DAKKOCHI': c.dakkochi, 'SOTTEOK': c.sotteok, 'RICECAKE_SKEWER': c.riceskewer, 'LAMB_SKEWER': c.lamb, 'BACON_TOMATO_SKEWER': c.bacontomato, 'SHRIMP_SKEWER': c.shrimpskewer, 'PORK_SKEWER': c.porkskewer,
 'SWEET_POTATO': c.sweetpotato, 'CHESTNUTS': c.chestnuts, 'GRILLED_CORN': c.corn, 'BUTTER_POTATOES': c.butterpotato, 'GRILLED_RICECAKE': c.garaetteok, 'GRILLED_FILEFISH': c.jwipo, 'GINKGO_SKEWER': c.ginkgo,
 'POPCORN': c.popcorn, 'NACHOS': c.nachos, 'HOTDOG': c.hotdog, 'CARAMEL_POPCORN': c.carapop, 'BUTTER_SQUID': c.buttersquid, 'CHURROS': c.churros, 'PRETZEL': c.pretzel, 'SLUSH': c.slush,
 'APPLE': d.apple, 'BANANA': d.banana, 'STRAWBERRY': d.strawberry, 'GRAPES': d.grapes, 'WATERMELON': d.watermelon, 'TANGERINE': d.tangerine, 'PEACH': d.peach, 'KIWI': d.kiwi, 'PINEAPPLE': d.pineapple, 'MANGO': d.mango, 'BLUEBERRIES': d.blueberry, 'CHERRIES': d.cherry,
 'LOLLIPOP': d.lollipop, 'COTTON_CANDY': d.cotton, 'GUMMY_BEARS': d.gummy, 'STAR_CANDY': d.starcandy, 'DALGONA': d.dalgona, 'MINT_CANDY': d.mintcandy, 'TANGHULU': d.tanghulu, 'MARSHMALLOWS': d.marsh, 'JELLY_BEANS': d.jellybeans, 'CARAMELS': d.caramels, 'TRUFFLES': d.truffles, 'CHOCO_BAR': d.chocobar,
 'ARMY_STEW_KIT': d.armykit, 'GAMBAS_KIT': d.gambaskit, 'CREAM_PASTA_KIT': d.pastakit, 'MALATANG_KIT': d.malakit, 'STEAK_KIT': d.steakkit, 'NABE_KIT': d.nabekit, 'BIBIMBAP_KIT': d.bibimkit, 'SUNDUBU_KIT': d.sundubukit, 'PAJEON_KIT': d.pajeonkit, 'GALBI_KIT': d.galbikit,
 'TRIANGLE_KIMBAP': e.tri_plain, 'GIMBAP': e.gimbap, 'DOSIRAK': e.dosirak, 'EGG_SANDWICH': e.eggsand, 'CUP_RAMEN': e.cupramen, 'HOT_BAR': e.hotbar, 'STEAMED_BUN': e.hoppang, 'BAKED_EGGS': e.bakedegg, 'POTATO_CHIPS': e.potatochips, 'ICE_BAR': e.icebar, 'BUTTER': e.butter, 'HAND_WARMER': e.handwarmer,
}
#새 상품: FoodSheet에 번호가 생김 (편의점 상품·생활용품·햄버거 세트)
NEW = [('TUNA_TRIANGLE', e.tri_tuna), ('BIBIM_TRIANGLE', e.tri_bibim), ('CUTLET_BOX', e.cutletbox), ('PORK_CUP_RICE', e.porkrice), ('HAM_SANDWICH', e.hamsand), ('STORE_BURGER', e.storeburger), ('CANNED_HAM', e.cannedham),
 ('JJAJANG_CUP', e.jjajang), ('UDON_CUP', e.udoncup), ('FIRE_NOODLES', e.firenoodle), ('RICE_NOODLE_CUP', e.ricenoodle), ('CUP_TTEOKBOKKI', e.cuptteok),
 ('FRIED_DRUMSTICK', e.drumstick), ('GRILLED_SAUSAGE', e.sausage), ('CHEESE_CORNDOG', e.corndog), ('SMOKED_CHICKEN', e.smokedchicken), ('MEAT_BUN', e.meatbun), ('FISHCAKE_CUP', e.fishcup),
 ('RED_BEAN_BREAD', e.redbean), ('CREAM_BREAD', e.creambread), ('SOBORO_BREAD', e.soboro), ('PIZZA_BREAD', e.pizzabread), ('CASTELLA', e.castella),
 ('SHRIMP_CHIPS', e.shrimpchips), ('CONE_CHIPS', e.conechips), ('TWIST_CHIPS', e.twistchips), ('CHOCO_STICKS', e.chocosticks), ('CHOCO_PIE', e.chocopie), ('MIXED_NUTS', e.mixednuts), ('BEEF_JERKY', e.jerky), ('CHEWING_GUM', e.gum), ('GRAPE_JELLY', e.jelly),
 ('ICE_SANDWICH', e.icesand), ('NUT_CONE', e.nutcone), ('TUBE_ICE', e.tubeice), ('CHOCO_ICE_BAR', e.chocoice), ('BINGSU_CUP', e.bingsu),
 ('CHOCO_MILK', e.chocomilk), ('SOY_MILK', e.soymilk), ('YOGURT_DRINK', e.yogurt), ('STRING_CHEESE', e.stringcheese),
 ('VITAMIN_DRINK', e.vitamin), ('ORANGE_JUICE', e.orangejuice), ('MILK_TEA', e.milktea), ('HANGOVER_TONIC', e.tonic),
 ('WET_TISSUE', e.wettissue), ('DUST_MASK', e.mask), ('BATTERY', e.battery), ('LIGHTER', e.lighter), ('VINYL_UMBRELLA', e.umbrella), ('SCRATCH_TICKET', e.lottery), ('DISPOSABLE_CAMERA', e.camera),
 ('SET_HAMBURGER', a.sethamburger), ('SET_DOUBLE', a.setdouble), ('SET_SHRIMP', a.setshrimp), ('SET_CHICKEN', a.setchicken)]
COLS, PITCH = 14, 36
def main():
    ims = [(n, make(f)) for n, f in OLD.items()] + [(n, make(f)) for n, f in NEW]
    rows = (len(ims) + COLS - 1) // COLS; W, H = COLS * PITCH + 2, rows * PITCH
    s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); P = 'com.shatteredpixel.shatteredpixeldungeon.'
    j = '/*\n * Shattered Pixel Dungeon 모드: 현대 도시 음식·편의점 상품 그림 자리 (12-28)\n *  tools/art-src/market/food_sheet.py 가 만드는 파일 - 직접 고치지 말 것\n */\n\npackage %ssprites;\n\nimport com.watabou.utils.RectF;\n\n//items_food.png: 32x32칸 도트를 0.5배로 그려 다른 아이템과 같은 16칸 자리에 넣음\npublic class FoodSheet {\n\n\tpublic static final int FIRST = 200000;\n\tpublic static final float SCALE = 0.5f;\n\tprivate static final float TX_W = %df, TX_H = %df;\n\n' % (P, W, H)
    for i, (n, f) in enumerate(NEW): j += '\tpublic static final int %-18s= FIRST+%d;\n' % (n, i)
    j += '\n\tprivate static final java.util.HashMap<Integer, short[]> AT = new java.util.HashMap<>();\n\tprivate static void at( int image, int x, int y, int w, int h ){ AT.put( image, new short[]{ (short) x, (short) y, (short) w, (short) h } ); }\n\tstatic {\n'
    for i, (n, im) in enumerate(ims):
        assert im.width <= 34 and im.height <= 34, (n, im.size)
        x, y = i % COLS * PITCH + 1, i // COLS * PITCH + 1; s.paste(im, (x, y)); j += '\t\tat( %s%s, %d, %d, %d, %d );\n' % ('ItemSpriteSheet.' if n in OLD else '', n, x, y, *im.size)
    j += '\t}\n\n\tpublic static boolean has( int image ){\n\t\treturn AT.containsKey( image );\n\t}\n\tpublic static RectF rect( int image ){\n\t\tshort[] a = AT.get( image );\n\t\treturn new RectF( a[0]/TX_W, a[1]/TX_H, (a[0] + a[2])/TX_W, (a[1] + a[3])/TX_H );\n\t}\n\t//화면에 보이는 높이\n\tpublic static float height( int image ){\n\t\treturn AT.get( image )[3] * SCALE;\n\t}\n}\n'
    if 'write' in sys.argv:
        s.save(os.path.join(ROOT, 'assets', 'sprites', 'items_food.png'))
        open(os.path.join(ROOT, 'java', *P.split('.')[:-1], 'sprites', 'FoodSheet.java'), 'w', encoding='utf8').write(j)
    out = [q for q in sys.argv[1:] if q.endswith('.png')]
    if out: sheet([im for n, im in ims], 16, 3).save(out[0])
    print(len(ims), s.size, '가장 큰', max(i.width for _, i in ims), max(i.height for _, i in ims))
if __name__ == '__main__': main()
