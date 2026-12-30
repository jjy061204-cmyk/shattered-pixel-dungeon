/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.RectF;

public class ItemSpriteSheet {

	public static final int SIZE = 16;

	public static final int TX_WIDTH = 256;
	//모드: 아래쪽에 모드 전용 줄(33줄~)을 붙여서 높이를 늘림
	private static final int TX_HEIGHT = 1024;   //60~63줄: 현대 도시 음식 60종 (tools/art-src/market/market_items2.py)   //58·59줄: 현대 상점가 음식 29종 (tools/art-src/market/market_items.py)   //54줄: 칩 슈터의 칩 케이스·칩 (tools/art-src/another/master_subs.py)   //53줄: 어나더 테이머 '소환사'(소환 주문서·계약 반지, tools/art-src/summoner/icons.py)   //51~52줄: 도박사 전용 상점(플래티넘) 물건   //47~48줄: 어나더 마스터의 4·5성 변형 장비 30종.   //39~41줄: 에테르 점토 무기 모양, 42~43줄: 정령 탄, 44줄: 모드 무기 둘째 줄(포커 카드), 45~46줄: 뽑기 테마 장비(폭풍의 성·스팀펑크)·카지노 음식
	//items.png 높이와 반드시 같아야 함 (다르면 모든 아이템 그림이 어긋남)

	private static final int WIDTH = TX_WIDTH / SIZE;

	public static TextureFilm film = new TextureFilm( TX_WIDTH, TX_HEIGHT, SIZE, SIZE );

	//Item sprites beyond this threshold will use a separate spritesheet file that Shattered will never touch
	// This makes it easier for games based on shattered to create their own sprites while also merging changes from upstream
	public static int CUSTOM_THRESHOLD = 10_000;
	public static int CUST = CUSTOM_THRESHOLD; //shorthand

	//We assume that the second spritesheet has the same width (16 items), but it can be taller or shorter
	private static final int CUST_TX_HEIGHT = 256;
	public static TextureFilm cust_film = new TextureFilm( TX_WIDTH, CUST_TX_HEIGHT, SIZE, SIZE );

	private static int xy(int x, int y){
		x -= 1; y -= 1;
		return x + WIDTH*y;
	}

	private static void assignItemRect( int item, int width, int height ){
		if (item < CUSTOM_THRESHOLD){
			int x = (item % WIDTH) * SIZE;
			int y = (item / WIDTH) * SIZE;
			film.add(item, x, y, x + width, y + height);
		} else {
			item -= CUSTOM_THRESHOLD;
			int x = (item % WIDTH) * SIZE;
			int y = (item / WIDTH) * SIZE;
			cust_film.add(item, x, y, x + width, y + height);
		}
	}

	public static String getTex(int item){
		if (item < CUSTOM_THRESHOLD){
			return Assets.Sprites.ITEMS;
		} else {
			return Assets.Custom.ITEMS_CUSTOM;
		}
	}

	public static TextureFilm getFilm(int item){
		if (item < CUSTOM_THRESHOLD){
			return film;
		} else {
			return cust_film;
		}
	}

	public static RectF getFrame(int item){
		if (item < CUSTOM_THRESHOLD){
			return film.get(item);
		} else {
			return cust_film.get(item-CUSTOM_THRESHOLD);
		}
	}

	private static final int PLACEHOLDERS   =                               xy(1, 1);   //18 slots
	//SOMETHING is the default item sprite at position 0. May show up ingame if there are bugs.
	public static final int SOMETHING       = PLACEHOLDERS+0;
	public static final int WEAPON_HOLDER   = PLACEHOLDERS+1;
	public static final int ARMOR_HOLDER    = PLACEHOLDERS+2;
	public static final int MISSILE_HOLDER  = PLACEHOLDERS+3;
	public static final int WAND_HOLDER     = PLACEHOLDERS+4;
	public static final int RING_HOLDER     = PLACEHOLDERS+5;
	public static final int ARTIFACT_HOLDER = PLACEHOLDERS+6;
	public static final int TRINKET_HOLDER  = PLACEHOLDERS+7;
	public static final int FOOD_HOLDER     = PLACEHOLDERS+8;
	public static final int BOMB_HOLDER     = PLACEHOLDERS+9;
	public static final int POTION_HOLDER   = PLACEHOLDERS+10;
	public static final int SEED_HOLDER     = PLACEHOLDERS+11;
	public static final int SCROLL_HOLDER   = PLACEHOLDERS+12;
	public static final int STONE_HOLDER    = PLACEHOLDERS+13;
	public static final int ELIXIR_HOLDER   = PLACEHOLDERS+14;
	public static final int SPELL_HOLDER    = PLACEHOLDERS+15;
	public static final int MOB_HOLDER      = PLACEHOLDERS+16;
	public static final int DOCUMENT_HOLDER = PLACEHOLDERS+17;
	static{
		assignItemRect(SOMETHING,       8,  13);
		assignItemRect(WEAPON_HOLDER,   14, 14);
		assignItemRect(ARMOR_HOLDER,    14, 12);
		assignItemRect(MISSILE_HOLDER,  15, 15);
		assignItemRect(WAND_HOLDER,     14, 14);
		assignItemRect(RING_HOLDER,     8,  10);
		assignItemRect(ARTIFACT_HOLDER, 15, 15);
		assignItemRect(TRINKET_HOLDER,  16, 11);
		assignItemRect(FOOD_HOLDER,     15, 11);
		assignItemRect(BOMB_HOLDER,     10, 13);
		assignItemRect(POTION_HOLDER,   12, 14);
		assignItemRect(SEED_HOLDER,     10, 10);
		assignItemRect(SCROLL_HOLDER,   15, 14);
		assignItemRect(STONE_HOLDER,    14, 12);
		assignItemRect(ELIXIR_HOLDER,   12, 14);
		assignItemRect(SPELL_HOLDER,    8,  16);
		assignItemRect(MOB_HOLDER,      15, 14);
		assignItemRect(DOCUMENT_HOLDER, 10, 11);
	}

	private static final int UNCOLLECTIBLE  =                               xy(3, 2);   //14 slots
	public static final int GOLD            = UNCOLLECTIBLE+0;
	public static final int ENERGY          = UNCOLLECTIBLE+1;

	public static final int DEWDROP         = UNCOLLECTIBLE+3;
	public static final int PETAL           = UNCOLLECTIBLE+4;
	public static final int SANDBAG         = UNCOLLECTIBLE+5;
	public static final int SPIRIT_ARROW    = UNCOLLECTIBLE+6;
	
	public static final int TENGU_BOMB      = UNCOLLECTIBLE+8;
	public static final int TENGU_SHOCKER   = UNCOLLECTIBLE+9;
	public static final int GEO_BOULDER     = UNCOLLECTIBLE+10;
	static{
		assignItemRect(GOLD,        15, 13);
		assignItemRect(ENERGY,      16, 16);

		assignItemRect(DEWDROP,     10,  9);
		assignItemRect(PETAL,        8,  8);
		assignItemRect(SANDBAG,     10, 10);
		assignItemRect(SPIRIT_ARROW,11, 11);
		
		assignItemRect(TENGU_BOMB,      10, 10);
		assignItemRect(TENGU_SHOCKER,   10, 10);
		assignItemRect(GEO_BOULDER,     16, 15);
	}

	private static final int CONTAINERS     =                               xy(1, 3);   //16 slots
	public static final int BONES           = CONTAINERS+0;
	public static final int REMAINS         = CONTAINERS+1;
	public static final int TOMB            = CONTAINERS+2;
	public static final int GRAVE           = CONTAINERS+3;
	public static final int CHEST           = CONTAINERS+4;
	public static final int LOCKED_CHEST    = CONTAINERS+5;
	public static final int CRYSTAL_CHEST   = CONTAINERS+6;
	public static final int EBONY_CHEST     = CONTAINERS+7;
	static{
		assignItemRect(BONES,           14, 11);
		assignItemRect(REMAINS,         14, 11);
		assignItemRect(TOMB,            14, 15);
		assignItemRect(GRAVE,           14, 15);
		assignItemRect(CHEST,           16, 14);
		assignItemRect(LOCKED_CHEST,    16, 14);
		assignItemRect(CRYSTAL_CHEST,   16, 14);
		assignItemRect(EBONY_CHEST,     16, 14);
	}

	private static final int MISC_CONSUMABLE =                              xy(1, 4);   //32 slots
	public static final int ANKH            = MISC_CONSUMABLE +0;
	public static final int STYLUS          = MISC_CONSUMABLE +1;
	public static final int SEAL            = MISC_CONSUMABLE +2;
	public static final int TORCH           = MISC_CONSUMABLE +3;
	public static final int BEACON          = MISC_CONSUMABLE +4;
	public static final int HONEYPOT        = MISC_CONSUMABLE +5;
	public static final int SHATTPOT        = MISC_CONSUMABLE +6;
	public static final int IRON_KEY        = MISC_CONSUMABLE +7;
	public static final int GOLDEN_KEY      = MISC_CONSUMABLE +8;
	public static final int CRYSTAL_KEY     = MISC_CONSUMABLE +9;
	public static final int WORN_KEY        = MISC_CONSUMABLE +10;
	public static final int MASK            = MISC_CONSUMABLE +11;
	public static final int CROWN           = MISC_CONSUMABLE +12;
	public static final int AMULET          = MISC_CONSUMABLE +13;
	public static final int MASTERY         = MISC_CONSUMABLE +14;
	public static final int KIT             = MISC_CONSUMABLE +15;
	public static final int SEAL_SHARD      = MISC_CONSUMABLE +16;
	public static final int BROKEN_STAFF    = MISC_CONSUMABLE +17;
	public static final int CLOAK_SCRAP     = MISC_CONSUMABLE +18;
	public static final int BOW_FRAGMENT    = MISC_CONSUMABLE +19;
	public static final int BROKEN_HILT     = MISC_CONSUMABLE +20;
	public static final int TORN_PAGE       = MISC_CONSUMABLE +21;
	public static final int TRINKET_CATA    = MISC_CONSUMABLE +22;

	static{
		assignItemRect(ANKH,            10, 16);
		assignItemRect(STYLUS,          12, 13);
		
		assignItemRect(SEAL,            13, 13);
		assignItemRect(TORCH,           12, 15);
		assignItemRect(BEACON,          16, 15);
		
		assignItemRect(HONEYPOT,        14, 12);
		assignItemRect(SHATTPOT,        14, 12);
		assignItemRect(IRON_KEY,        8,  14);
		assignItemRect(GOLDEN_KEY,      8,  14);
		assignItemRect(CRYSTAL_KEY,     8,  14);
		assignItemRect(WORN_KEY,        8,  14);
		assignItemRect(MASK,            11,  9);
		assignItemRect(CROWN,           13,  7);
		assignItemRect(AMULET,          16, 16);
		assignItemRect(MASTERY,         13, 16);
		assignItemRect(KIT,             16, 15);

		assignItemRect(SEAL_SHARD,      12, 12);
		assignItemRect(BROKEN_STAFF,    14, 10);
		assignItemRect(CLOAK_SCRAP,      9,  9);
		assignItemRect(BOW_FRAGMENT,    12,  9);
		assignItemRect(BROKEN_HILT,      9,  9);
		assignItemRect(TORN_PAGE,       11, 13);

		assignItemRect(TRINKET_CATA,    12, 11);
	}
	
	private static final int BOMBS          =                               xy(1, 6);   //16 slots
	public static final int BOMB            = BOMBS+0;
	public static final int DBL_BOMB        = BOMBS+1;
	public static final int FIRE_BOMB       = BOMBS+2;
	public static final int FROST_BOMB      = BOMBS+3;
	public static final int REGROWTH_BOMB   = BOMBS+4;
	public static final int SMOKE_BOMB      = BOMBS+5;
	public static final int FLASHBANG       = BOMBS+6;
	public static final int HOLY_BOMB       = BOMBS+7;
	public static final int WOOLY_BOMB      = BOMBS+8;
	public static final int NOISEMAKER      = BOMBS+9;
	public static final int ARCANE_BOMB     = BOMBS+10;
	public static final int SHRAPNEL_BOMB   = BOMBS+11;
	
	static{
		assignItemRect(BOMB,            10, 13);
		assignItemRect(DBL_BOMB,        14, 13);
		assignItemRect(FIRE_BOMB,       13, 12);
		assignItemRect(FROST_BOMB,      13, 12);
		assignItemRect(REGROWTH_BOMB,   13, 12);
		assignItemRect(SMOKE_BOMB,      13, 12);
		assignItemRect(FLASHBANG,       10, 13);
		assignItemRect(HOLY_BOMB,       10, 13);
		assignItemRect(WOOLY_BOMB,      10, 13);
		assignItemRect(NOISEMAKER,      10, 13);
		assignItemRect(ARCANE_BOMB,     10, 13);
		assignItemRect(SHRAPNEL_BOMB,   10, 13);
	}

	private static final int WEP_TIER1      =                               xy(1, 7);   //8 slots
	public static final int WORN_SHORTSWORD = WEP_TIER1+0;
	public static final int CUDGEL          = WEP_TIER1+1;
	public static final int GLOVES          = WEP_TIER1+2;
	public static final int RAPIER          = WEP_TIER1+3;
	public static final int DAGGER          = WEP_TIER1+4;
	public static final int MAGES_STAFF     = WEP_TIER1+5;
	static{
		assignItemRect(WORN_SHORTSWORD, 13, 13);
		assignItemRect(CUDGEL,          15, 15);
		assignItemRect(GLOVES,          12, 16);
		assignItemRect(RAPIER,          13, 14);
		assignItemRect(DAGGER,          12, 13);
		assignItemRect(MAGES_STAFF,     15, 16);
	}

	private static final int WEP_TIER2      =                               xy(9, 7);   //8 slots
	public static final int SHORTSWORD      = WEP_TIER2+0;
	public static final int HAND_AXE        = WEP_TIER2+1;
	public static final int SPEAR           = WEP_TIER2+2;
	public static final int QUARTERSTAFF    = WEP_TIER2+3;
	public static final int DIRK            = WEP_TIER2+4;
	public static final int SICKLE          = WEP_TIER2+5;
	static{
		assignItemRect(SHORTSWORD,      13, 13);
		assignItemRect(HAND_AXE,        12, 14);
		assignItemRect(SPEAR,           16, 16);
		assignItemRect(QUARTERSTAFF,    16, 16);
		assignItemRect(DIRK,            13, 14);
		assignItemRect(SICKLE,          15, 15);
	}

	private static final int WEP_TIER3      =                               xy(1, 8);   //8 slots
	public static final int SWORD           = WEP_TIER3+0;
	public static final int MACE            = WEP_TIER3+1;
	public static final int SCIMITAR        = WEP_TIER3+2;
	public static final int ROUND_SHIELD    = WEP_TIER3+3;
	public static final int SAI             = WEP_TIER3+4;
	public static final int WHIP            = WEP_TIER3+5;
	static{
		assignItemRect(SWORD,           14, 14);
		assignItemRect(MACE,            15, 15);
		assignItemRect(SCIMITAR,        13, 16);
		assignItemRect(ROUND_SHIELD,    16, 16);
		assignItemRect(SAI,             16, 16);
		assignItemRect(WHIP,            14, 14);
	}

	private static final int WEP_TIER4      =                               xy(9, 8);   //8 slots
	public static final int LONGSWORD       = WEP_TIER4+0;
	public static final int BATTLE_AXE      = WEP_TIER4+1;
	public static final int FLAIL           = WEP_TIER4+2;
	public static final int RUNIC_BLADE     = WEP_TIER4+3;
	public static final int ASSASSINS_BLADE = WEP_TIER4+4;
	public static final int CROSSBOW        = WEP_TIER4+5;
	public static final int KATANA          = WEP_TIER4+6;
	static{
		assignItemRect(LONGSWORD,       15, 15);
		assignItemRect(BATTLE_AXE,      16, 16);
		assignItemRect(FLAIL,           14, 14);
		assignItemRect(RUNIC_BLADE,     14, 14);
		assignItemRect(ASSASSINS_BLADE, 14, 15);
		assignItemRect(CROSSBOW,        15, 15);
		assignItemRect(KATANA,          15, 16);
	}

	private static final int WEP_TIER5      =                               xy(1, 9);   //8 slots
	public static final int GREATSWORD      = WEP_TIER5+0;
	public static final int WAR_HAMMER      = WEP_TIER5+1;
	public static final int GLAIVE          = WEP_TIER5+2;
	public static final int GREATAXE        = WEP_TIER5+3;
	public static final int GREATSHIELD     = WEP_TIER5+4;
	public static final int GAUNTLETS       = WEP_TIER5+5;
	public static final int WAR_SCYTHE      = WEP_TIER5+6;
	static{
		assignItemRect(GREATSWORD,  16, 16);
		assignItemRect(WAR_HAMMER,  16, 16);
		assignItemRect(GLAIVE,      16, 16);
		assignItemRect(GREATAXE,    12, 16);
		assignItemRect(GREATSHIELD, 12, 16);
		assignItemRect(GAUNTLETS,   13, 15);
		assignItemRect(WAR_SCYTHE,  14, 15);
	}

	                                                                                    //8 free slots

	private static final int MISSILE_WEP    =                               xy(1, 10);  //16 slots. 3 per tier + bow
	public static final int SPIRIT_BOW      = MISSILE_WEP+0;
	
	public static final int THROWING_SPIKE  = MISSILE_WEP+1;
	public static final int THROWING_KNIFE  = MISSILE_WEP+2;
	public static final int THROWING_STONE  = MISSILE_WEP+3;
	
	public static final int FISHING_SPEAR   = MISSILE_WEP+4;
	public static final int SHURIKEN        = MISSILE_WEP+5;
	public static final int THROWING_CLUB   = MISSILE_WEP+6;
	
	public static final int THROWING_SPEAR  = MISSILE_WEP+7;
	public static final int BOLAS           = MISSILE_WEP+8;
	public static final int KUNAI           = MISSILE_WEP+9;
	
	public static final int JAVELIN         = MISSILE_WEP+10;
	public static final int TOMAHAWK        = MISSILE_WEP+11;
	public static final int BOOMERANG       = MISSILE_WEP+12;
	
	public static final int TRIDENT         = MISSILE_WEP+13;
	public static final int THROWING_HAMMER = MISSILE_WEP+14;
	public static final int FORCE_CUBE      = MISSILE_WEP+15;
	
	static{
		assignItemRect(SPIRIT_BOW,      16, 16);
		
		assignItemRect(THROWING_SPIKE,  11, 10);
		assignItemRect(THROWING_KNIFE,  12, 13);
		assignItemRect(THROWING_STONE,  12, 10);
		
		assignItemRect(FISHING_SPEAR,   11, 11);
		assignItemRect(SHURIKEN,        12, 12);
		assignItemRect(THROWING_CLUB,   12, 12);
		
		assignItemRect(THROWING_SPEAR,  13, 13);
		assignItemRect(BOLAS,           15, 14);
		assignItemRect(KUNAI,           15, 15);
		
		assignItemRect(JAVELIN,         16, 16);
		assignItemRect(TOMAHAWK,        13, 13);
		assignItemRect(BOOMERANG,       14, 14);
		
		assignItemRect(TRIDENT,         16, 16);
		assignItemRect(THROWING_HAMMER, 12, 12);
		assignItemRect(FORCE_CUBE,      11, 12);
	}
	
	public static final int DARTS    =                                      xy(1, 11);  //16 slots
	public static final int DART            = DARTS+0;
	public static final int ROT_DART        = DARTS+1;
	public static final int INCENDIARY_DART = DARTS+2;
	public static final int ADRENALINE_DART = DARTS+3;
	public static final int HEALING_DART    = DARTS+4;
	public static final int CHILLING_DART   = DARTS+5;
	public static final int SHOCKING_DART   = DARTS+6;
	public static final int POISON_DART     = DARTS+7;
	public static final int CLEANSING_DART  = DARTS+8;
	public static final int PARALYTIC_DART  = DARTS+9;
	public static final int HOLY_DART       = DARTS+10;
	public static final int DISPLACING_DART = DARTS+11;
	public static final int BLINDING_DART   = DARTS+12;
	static {
		for (int i = DARTS; i < DARTS+16; i++)
			assignItemRect(i, 15, 15);
	}
	
	private static final int ARMOR          =                               xy(1, 12);  //16 slots
	public static final int ARMOR_CLOTH     = ARMOR+0;
	public static final int ARMOR_LEATHER   = ARMOR+1;
	public static final int ARMOR_MAIL      = ARMOR+2;
	public static final int ARMOR_SCALE     = ARMOR+3;
	public static final int ARMOR_PLATE     = ARMOR+4;
	public static final int ARMOR_WARRIOR   = ARMOR+5;
	public static final int ARMOR_MAGE      = ARMOR+6;
	public static final int ARMOR_ROGUE     = ARMOR+7;
	public static final int ARMOR_HUNTRESS  = ARMOR+8;
	public static final int ARMOR_DUELIST   = ARMOR+9;
	public static final int ARMOR_CLERIC    = ARMOR+10;
	//모드: 뱀파이어·정령사 전용 영웅 갑옷
	public static final int ARMOR_VAMPIRE   = ARMOR+11;
	public static final int ARMOR_ELEMENTALIST = ARMOR+12;
	public static final int ARMOR_MAGIC_KNIGHT = ARMOR+13;
	static{
		assignItemRect(ARMOR_CLOTH,     15, 12);
		assignItemRect(ARMOR_LEATHER,   14, 13);
		assignItemRect(ARMOR_MAIL,      14, 12);
		assignItemRect(ARMOR_SCALE,     14, 11);
		assignItemRect(ARMOR_PLATE,     12, 12);
		assignItemRect(ARMOR_WARRIOR,   12, 12);
		assignItemRect(ARMOR_MAGE,      15, 15);
		assignItemRect(ARMOR_ROGUE,     14, 12);
		assignItemRect(ARMOR_HUNTRESS,  13, 15);
		assignItemRect(ARMOR_DUELIST,   12, 13);
		assignItemRect(ARMOR_CLERIC,    13, 14);
		assignItemRect(ARMOR_VAMPIRE,   15, 15);
		assignItemRect(ARMOR_ELEMENTALIST, 15, 15);
		assignItemRect(ARMOR_MAGIC_KNIGHT, 15, 15);
	}

	                                                                                    //16 free slots

	private static final int WANDS              =                           xy(1, 14);  //16 slots
	public static final int WAND_MAGIC_MISSILE  = WANDS+0;
	public static final int WAND_FIREBOLT       = WANDS+1;
	public static final int WAND_FROST          = WANDS+2;
	public static final int WAND_LIGHTNING      = WANDS+3;
	public static final int WAND_DISINTEGRATION = WANDS+4;
	public static final int WAND_PRISMATIC_LIGHT= WANDS+5;
	public static final int WAND_CORROSION      = WANDS+6;
	public static final int WAND_LIVING_EARTH   = WANDS+7;
	public static final int WAND_BLAST_WAVE     = WANDS+8;
	public static final int WAND_CORRUPTION     = WANDS+9;
	public static final int WAND_WARDING        = WANDS+10;
	public static final int WAND_REGROWTH       = WANDS+11;
	public static final int WAND_TRANSFUSION    = WANDS+12;
	static {
		for (int i = WANDS; i < WANDS+16; i++)
			assignItemRect(i, 14, 14);
	}

	private static final int RINGS          =                               xy(1, 15);  //16 slots
	public static final int RING_GARNET     = RINGS+0;
	public static final int RING_RUBY       = RINGS+1;
	public static final int RING_TOPAZ      = RINGS+2;
	public static final int RING_EMERALD    = RINGS+3;
	public static final int RING_ONYX       = RINGS+4;
	public static final int RING_OPAL       = RINGS+5;
	public static final int RING_TOURMALINE = RINGS+6;
	public static final int RING_SAPPHIRE   = RINGS+7;
	public static final int RING_AMETHYST   = RINGS+8;
	public static final int RING_QUARTZ     = RINGS+9;
	public static final int RING_AGATE      = RINGS+10;
	public static final int RING_DIAMOND    = RINGS+11;
	public static final int RING_TURQUOISE  = RINGS+12;  //모드: 새 반지 둘의 보석
	public static final int RING_SUNSTONE   = RINGS+13;
	static {
		for (int i = RINGS; i < RINGS+16; i++)
			assignItemRect(i, 8, 10);
	}

	private static final int ARTIFACTS          =                            xy(1, 16);  //32 slots
	public static final int ARTIFACT_CLOAK      = ARTIFACTS+0;
	public static final int ARTIFACT_ARMBAND    = ARTIFACTS+1;
	public static final int ARTIFACT_CAPE       = ARTIFACTS+2;
	public static final int ARTIFACT_TALISMAN   = ARTIFACTS+3;
	public static final int ARTIFACT_HOURGLASS  = ARTIFACTS+4;
	public static final int ARTIFACT_TOOLKIT    = ARTIFACTS+5;
	public static final int ARTIFACT_SPELLBOOK  = ARTIFACTS+6;
	public static final int ARTIFACT_BEACON     = ARTIFACTS+7;
	public static final int ARTIFACT_CHAINS     = ARTIFACTS+8;
	public static final int ARTIFACT_HORN1      = ARTIFACTS+9;
	public static final int ARTIFACT_HORN2      = ARTIFACTS+10;
	public static final int ARTIFACT_HORN3      = ARTIFACTS+11;
	public static final int ARTIFACT_HORN4      = ARTIFACTS+12;
	public static final int ARTIFACT_CHALICE1   = ARTIFACTS+13;
	public static final int ARTIFACT_CHALICE2   = ARTIFACTS+14;
	public static final int ARTIFACT_CHALICE3   = ARTIFACTS+15;
	public static final int ARTIFACT_SANDALS    = ARTIFACTS+16;
	public static final int ARTIFACT_SHOES      = ARTIFACTS+17;
	public static final int ARTIFACT_BOOTS      = ARTIFACTS+18;
	public static final int ARTIFACT_GREAVES    = ARTIFACTS+19;
	public static final int ARTIFACT_ROSE1      = ARTIFACTS+20;
	public static final int ARTIFACT_ROSE2      = ARTIFACTS+21;
	public static final int ARTIFACT_ROSE3      = ARTIFACTS+22;
	public static final int ARTIFACT_TOME       = ARTIFACTS+23;
	public static final int ARTIFACT_KEY        = ARTIFACTS+24;
	static{
		assignItemRect(ARTIFACT_CLOAK,      9,  15);
		assignItemRect(ARTIFACT_ARMBAND,    16, 13);
		assignItemRect(ARTIFACT_CAPE,       16, 14);
		assignItemRect(ARTIFACT_TALISMAN,   15, 13);
		assignItemRect(ARTIFACT_HOURGLASS,  13, 16);
		assignItemRect(ARTIFACT_TOOLKIT,    15, 13);
		assignItemRect(ARTIFACT_SPELLBOOK,  13, 16);
		assignItemRect(ARTIFACT_BEACON,     16, 16);
		assignItemRect(ARTIFACT_CHAINS,     16, 16);
		assignItemRect(ARTIFACT_HORN1,      15, 15);
		assignItemRect(ARTIFACT_HORN2,      15, 15);
		assignItemRect(ARTIFACT_HORN3,      15, 15);
		assignItemRect(ARTIFACT_HORN4,      15, 15);
		assignItemRect(ARTIFACT_CHALICE1,   12, 15);
		assignItemRect(ARTIFACT_CHALICE2,   12, 15);
		assignItemRect(ARTIFACT_CHALICE3,   12, 15);
		assignItemRect(ARTIFACT_SANDALS,    16, 6 );
		assignItemRect(ARTIFACT_SHOES,      16, 6 );
		assignItemRect(ARTIFACT_BOOTS,      16, 9 );
		assignItemRect(ARTIFACT_GREAVES,    16, 14);
		assignItemRect(ARTIFACT_ROSE1,      14, 14);
		assignItemRect(ARTIFACT_ROSE2,      14, 14);
		assignItemRect(ARTIFACT_ROSE3,      14, 14);
		assignItemRect(ARTIFACT_TOME,       14, 16);
		assignItemRect(ARTIFACT_KEY,        8,  16);
	}

	private static final int TRINKETS        =                               xy(1, 18);  //32 slots
	public static final int RAT_SKULL       = TRINKETS+0;
	public static final int PARCHMENT_SCRAP = TRINKETS+1;
	public static final int PETRIFIED_SEED  = TRINKETS+2;
	public static final int EXOTIC_CRYSTALS = TRINKETS+3;
	public static final int MOSSY_CLUMP     = TRINKETS+4;
	public static final int SUNDIAL         = TRINKETS+5;
	public static final int CLOVER          = TRINKETS+6;
	public static final int TRAP_MECHANISM  = TRINKETS+7;
	public static final int MIMIC_TOOTH     = TRINKETS+8;
	public static final int WONDROUS_RESIN  = TRINKETS+9;
	public static final int EYE_OF_NEWT     = TRINKETS+10;
	public static final int SALT_CUBE       = TRINKETS+11;
	public static final int BLOOD_VIAL      = TRINKETS+12;
	public static final int OBLIVION_SHARD  = TRINKETS+13;
	public static final int CHAOTIC_CENSER  = TRINKETS+14;
	public static final int FERRET_TUFT     = TRINKETS+15;
	public static final int SPYGLASS        = TRINKETS+16;
	static{
		assignItemRect(RAT_SKULL,       16, 11);
		assignItemRect(PARCHMENT_SCRAP, 10, 14);
		assignItemRect(PETRIFIED_SEED,   9,  9);
		assignItemRect(EXOTIC_CRYSTALS, 15, 13);
		assignItemRect(MOSSY_CLUMP,     12, 11);
		assignItemRect(SUNDIAL,         16, 12);
		assignItemRect(CLOVER,          11, 15);
		assignItemRect(TRAP_MECHANISM,  13, 15);
		assignItemRect(MIMIC_TOOTH,     8,  15);
		assignItemRect(WONDROUS_RESIN,  12, 11);
		assignItemRect(EYE_OF_NEWT,     12, 12);
		assignItemRect(SALT_CUBE,       12, 13);
		assignItemRect(BLOOD_VIAL,      6,  15);
		assignItemRect(OBLIVION_SHARD,  7,  14);
		assignItemRect(CHAOTIC_CENSER,  13, 15);
		assignItemRect(FERRET_TUFT,     16, 15);
		assignItemRect(SPYGLASS,        15, 15);
	}

	private static final int SCROLLS        =                               xy(1, 20);  //16 slots
	public static final int SCROLL_KAUNAN   = SCROLLS+0;
	public static final int SCROLL_SOWILO   = SCROLLS+1;
	public static final int SCROLL_LAGUZ    = SCROLLS+2;
	public static final int SCROLL_YNGVI    = SCROLLS+3;
	public static final int SCROLL_GYFU     = SCROLLS+4;
	public static final int SCROLL_RAIDO    = SCROLLS+5;
	public static final int SCROLL_ISAZ     = SCROLLS+6;
	public static final int SCROLL_MANNAZ   = SCROLLS+7;
	public static final int SCROLL_NAUDIZ   = SCROLLS+8;
	public static final int SCROLL_BERKANAN = SCROLLS+9;
	public static final int SCROLL_ODAL     = SCROLLS+10;
	public static final int SCROLL_TIWAZ    = SCROLLS+11;

	public static final int ARCANE_RESIN    = SCROLLS+13;
	static {
		for (int i = SCROLLS; i < SCROLLS+16; i++)
			assignItemRect(i, 15, 14);
		assignItemRect(ARCANE_RESIN   , 12, 11);
	}
	
	private static final int EXOTIC_SCROLLS =                               xy(1, 21);  //16 slots
	public static final int EXOTIC_KAUNAN   = EXOTIC_SCROLLS+0;
	public static final int EXOTIC_SOWILO   = EXOTIC_SCROLLS+1;
	public static final int EXOTIC_LAGUZ    = EXOTIC_SCROLLS+2;
	public static final int EXOTIC_YNGVI    = EXOTIC_SCROLLS+3;
	public static final int EXOTIC_GYFU     = EXOTIC_SCROLLS+4;
	public static final int EXOTIC_RAIDO    = EXOTIC_SCROLLS+5;
	public static final int EXOTIC_ISAZ     = EXOTIC_SCROLLS+6;
	public static final int EXOTIC_MANNAZ   = EXOTIC_SCROLLS+7;
	public static final int EXOTIC_NAUDIZ   = EXOTIC_SCROLLS+8;
	public static final int EXOTIC_BERKANAN = EXOTIC_SCROLLS+9;
	public static final int EXOTIC_ODAL     = EXOTIC_SCROLLS+10;
	public static final int EXOTIC_TIWAZ    = EXOTIC_SCROLLS+11;
	static {
		for (int i = EXOTIC_SCROLLS; i < EXOTIC_SCROLLS+16; i++)
			assignItemRect(i, 15, 14);
	}
	
	private static final int STONES             =                           xy(1, 22);  //16 slots
	public static final int STONE_AGGRESSION    = STONES+0;
	public static final int STONE_AUGMENTATION  = STONES+1;
	public static final int STONE_FEAR          = STONES+2;
	public static final int STONE_BLAST         = STONES+3;
	public static final int STONE_BLINK         = STONES+4;
	public static final int STONE_CLAIRVOYANCE  = STONES+5;
	public static final int STONE_SLEEP         = STONES+6;
	public static final int STONE_DETECT        = STONES+7;
	public static final int STONE_ENCHANT       = STONES+8;
	public static final int STONE_FLOCK         = STONES+9;
	public static final int STONE_INTUITION     = STONES+10;
	public static final int STONE_SHOCK         = STONES+11;
	static {
		for (int i = STONES; i < STONES+16; i++)
			assignItemRect(i, 14, 12);
	}

	private static final int POTIONS        =                               xy(1, 23);  //16 slots
	public static final int POTION_CRIMSON  = POTIONS+0;
	public static final int POTION_AMBER    = POTIONS+1;
	public static final int POTION_GOLDEN   = POTIONS+2;
	public static final int POTION_JADE     = POTIONS+3;
	public static final int POTION_TURQUOISE= POTIONS+4;
	public static final int POTION_AZURE    = POTIONS+5;
	public static final int POTION_INDIGO   = POTIONS+6;
	public static final int POTION_MAGENTA  = POTIONS+7;
	public static final int POTION_BISTRE   = POTIONS+8;
	public static final int POTION_CHARCOAL = POTIONS+9;
	public static final int POTION_SILVER   = POTIONS+10;
	public static final int POTION_IVORY    = POTIONS+11;

	public static final int MANA_POTION     = POTIONS+12; //모드: 마도사의 마나 물약 (tools/art-src/another/mana_potion.py)
	public static final int LIQUID_METAL    = POTIONS+13;
	static {
		for (int i = POTIONS; i < POTIONS+16; i++)
			assignItemRect(i, 12, 14);
		assignItemRect(LIQUID_METAL,    8, 15);
	}
	
	private static final int EXOTIC_POTIONS =                               xy(1, 24);  //16 slots
	public static final int EXOTIC_CRIMSON  = EXOTIC_POTIONS+0;
	public static final int EXOTIC_AMBER    = EXOTIC_POTIONS+1;
	public static final int EXOTIC_GOLDEN   = EXOTIC_POTIONS+2;
	public static final int EXOTIC_JADE     = EXOTIC_POTIONS+3;
	public static final int EXOTIC_TURQUOISE= EXOTIC_POTIONS+4;
	public static final int EXOTIC_AZURE    = EXOTIC_POTIONS+5;
	public static final int EXOTIC_INDIGO   = EXOTIC_POTIONS+6;
	public static final int EXOTIC_MAGENTA  = EXOTIC_POTIONS+7;
	public static final int EXOTIC_BISTRE   = EXOTIC_POTIONS+8;
	public static final int EXOTIC_CHARCOAL = EXOTIC_POTIONS+9;
	public static final int EXOTIC_SILVER   = EXOTIC_POTIONS+10;
	public static final int EXOTIC_IVORY    = EXOTIC_POTIONS+11;
	static {
		for (int i = EXOTIC_POTIONS; i < EXOTIC_POTIONS+16; i++)
			assignItemRect(i, 12, 13);
	}

	private static final int SEEDS              =                           xy(1, 25);  //16 slots
	public static final int SEED_ROTBERRY       = SEEDS+0;
	public static final int SEED_FIREBLOOM      = SEEDS+1;
	public static final int SEED_SWIFTTHISTLE   = SEEDS+2;
	public static final int SEED_SUNGRASS       = SEEDS+3;
	public static final int SEED_ICECAP         = SEEDS+4;
	public static final int SEED_STORMVINE      = SEEDS+5;
	public static final int SEED_SORROWMOSS     = SEEDS+6;
	public static final int SEED_MAGEROYAL = SEEDS+7;
	public static final int SEED_EARTHROOT      = SEEDS+8;
	public static final int SEED_STARFLOWER     = SEEDS+9;
	public static final int SEED_FADELEAF       = SEEDS+10;
	public static final int SEED_BLINDWEED      = SEEDS+11;
	static{
		for (int i = SEEDS; i < SEEDS+16; i++)
			assignItemRect(i, 10, 10);
	}
	
	private static final int BREWS          =                               xy(1, 26);  //8 slots
	public static final int BREW_INFERNAL   = BREWS+0;
	public static final int BREW_BLIZZARD   = BREWS+1;
	public static final int BREW_SHOCKING   = BREWS+2;
	public static final int BREW_CAUSTIC    = BREWS+3;
	public static final int BREW_AQUA       = BREWS+4;
	public static final int BREW_UNSTABLE   = BREWS+5;
	
	private static final int ELIXIRS        =                               xy(9, 26);  //8 slots
	public static final int ELIXIR_HONEY    = ELIXIRS+0;
	public static final int ELIXIR_AQUA     = ELIXIRS+1;
	public static final int ELIXIR_MIGHT    = ELIXIRS+2;
	public static final int ELIXIR_DRAGON   = ELIXIRS+3;
	public static final int ELIXIR_TOXIC    = ELIXIRS+4;
	public static final int ELIXIR_ICY      = ELIXIRS+5;
	public static final int ELIXIR_ARCANE   = ELIXIRS+6;
	public static final int ELIXIR_FEATHER  = ELIXIRS+7;
	static{
		for (int i = BREWS; i < BREWS+16; i++)
			assignItemRect(i, 12, 14);

		assignItemRect(BREW_INFERNAL,   11, 13);
		assignItemRect(BREW_BLIZZARD,   11, 13);
		assignItemRect(BREW_UNSTABLE,   11, 13);
		assignItemRect(BREW_AQUA,        9, 11);
	}
	
	private static final int SPELLS         =                               xy(1, 27);  //16 slots
	public static final int WILD_ENERGY     = SPELLS+0;
	public static final int PHASE_SHIFT     = SPELLS+1;
	public static final int TELE_GRAB       = SPELLS+2;
	public static final int UNSTABLE_SPELL  = SPELLS+3;
	public static final int CURSE_INFUSE    = SPELLS+4;
	public static final int MAGIC_INFUSE    = SPELLS+5;
	public static final int ALCHEMIZE       = SPELLS+6;
	public static final int RECYCLE         = SPELLS+7;
	public static final int RECLAIM_TRAP    = SPELLS+8;
	public static final int RETURN_BEACON   = SPELLS+9;
	public static final int SUMMON_ELE      = SPELLS+10;
	public static final int SUMMON_ELE_FIRE = SPELLS+11;
	public static final int SUMMON_ELE_FROST= SPELLS+12;
	public static final int SUMMON_ELE_SHOCK= SPELLS+13;
	public static final int SUMMON_ELE_CHAOS= SPELLS+14;

	static{
		assignItemRect(WILD_ENERGY,     6, 15);
		assignItemRect(PHASE_SHIFT,     12, 10);
		assignItemRect(TELE_GRAB,       10, 10);
		assignItemRect(UNSTABLE_SPELL,  12, 13);

		assignItemRect(CURSE_INFUSE,    10, 16);
		assignItemRect(MAGIC_INFUSE,    10, 14);
		assignItemRect(ALCHEMIZE,       12, 12);
		assignItemRect(RECYCLE,         12, 13);

		assignItemRect(RECLAIM_TRAP,    14, 11);
		assignItemRect(RETURN_BEACON,    8, 16);
		assignItemRect(SUMMON_ELE,       8, 16);
		assignItemRect(SUMMON_ELE_FIRE,  8, 16);
		assignItemRect(SUMMON_ELE_FROST, 8, 16);
		assignItemRect(SUMMON_ELE_SHOCK, 8, 16);
		assignItemRect(SUMMON_ELE_CHAOS, 8, 16);
	}
	
	private static final int FOOD       =                                   xy(1, 28);  //16 slots
	public static final int MEAT            = FOOD+0;
	public static final int STEAK           = FOOD+1;
	public static final int STEWED          = FOOD+2;
	public static final int OVERPRICED      = FOOD+3;
	public static final int CARPACCIO       = FOOD+4;
	public static final int RATION          = FOOD+5;
	public static final int PASTY           = FOOD+6;
	public static final int MEAT_PIE        = FOOD+7;
	public static final int BLANDFRUIT      = FOOD+8;
	public static final int BLAND_CHUNKS    = FOOD+9;
	public static final int BERRY           = FOOD+10;
	public static final int PHANTOM_MEAT    = FOOD+11;
	public static final int SUPPLY_RATION   = FOOD+12;
	static{
		assignItemRect(MEAT,            15, 11);
		assignItemRect(STEAK,           15, 11);
		assignItemRect(STEWED,          15, 11);
		assignItemRect(OVERPRICED,      14, 11);
		assignItemRect(CARPACCIO,       15, 11);
		assignItemRect(RATION,          16, 12);
		assignItemRect(PASTY,           16, 11);
		assignItemRect(MEAT_PIE,        16, 12);
		assignItemRect(BLANDFRUIT,      9,  12);
		assignItemRect(BLAND_CHUNKS,    14,  6);
		assignItemRect(BERRY,           9,  11);
		assignItemRect(PHANTOM_MEAT,    15, 11);
		assignItemRect(SUPPLY_RATION,   16, 12);
	}

	private static final int HOLIDAY_FOOD   =                               xy(1, 29);  //16 slots
	public static final int STEAMED_FISH    = HOLIDAY_FOOD+0;
	public static final int FISH_LEFTOVER   = HOLIDAY_FOOD+1;
	public static final int CHOC_AMULET     = HOLIDAY_FOOD+2;
	public static final int EASTER_EGG      = HOLIDAY_FOOD+3;
	public static final int RAINBOW_POTION  = HOLIDAY_FOOD+4;
	public static final int SHATTERED_CAKE  = HOLIDAY_FOOD+5;
	public static final int PUMPKIN_PIE     = HOLIDAY_FOOD+6;
	public static final int VANILLA_CAKE    = HOLIDAY_FOOD+7;
	public static final int CANDY_CANE      = HOLIDAY_FOOD+8;
	public static final int SPARKLING_POTION= HOLIDAY_FOOD+9;
	static{
		assignItemRect(STEAMED_FISH,    16, 12);
		assignItemRect(FISH_LEFTOVER,   16, 12);
		assignItemRect(CHOC_AMULET,     16, 16);
		assignItemRect(EASTER_EGG,      12, 14);
		assignItemRect(RAINBOW_POTION,  12, 14);
		assignItemRect(SHATTERED_CAKE,  14, 13);
		assignItemRect(PUMPKIN_PIE,     16, 12);
		assignItemRect(VANILLA_CAKE,    14, 13);
		assignItemRect(CANDY_CANE,      13, 16);
		assignItemRect(SPARKLING_POTION, 7, 16);
	}

	private static final int QUEST  =                                       xy(1, 30);  //16 slots
	public static final int DUST    = QUEST+1;
	public static final int CANDLE  = QUEST+2;
	public static final int EMBER   = QUEST+3;
	public static final int PICKAXE = QUEST+4;
	public static final int ORE     = QUEST+5;
	public static final int TOKEN   = QUEST+6;
	public static final int BLOB    = QUEST+7;
	public static final int SHARD   = QUEST+8;
	public static final int ESCAPE  = QUEST+9;
	public static final int STATUE  = QUEST+10;
	static{
		assignItemRect(DUST,    12, 11);
		assignItemRect(CANDLE,  12, 12);
		assignItemRect(EMBER,   12, 11);
		assignItemRect(PICKAXE, 14, 14);
		assignItemRect(ORE,     15, 15);
		assignItemRect(TOKEN,   12, 12);
		assignItemRect(BLOB,    10,  9);
		assignItemRect(SHARD,    8, 10);
		assignItemRect(ESCAPE,   8, 16);
		assignItemRect(STATUE,  10, 16);
	}

	private static final int BAGS       =                                   xy(1, 31);  //16 slots
	public static final int WATERSKIN   = BAGS+0;
	public static final int BACKPACK    = BAGS+1;
	public static final int POUCH       = BAGS+2;
	public static final int HOLDER      = BAGS+3;
	public static final int BANDOLIER   = BAGS+4;
	public static final int HOLSTER     = BAGS+5;
	public static final int VIAL        = BAGS+6;
	public static final int FOOD_BAG    = BAGS+7;   //모드: 음식 바구니
	public static final int GEAR_CASE   = BAGS+8;   //모드: 장비 가방(운명의 딜러)
	public static final int GEAR_CASE_M = BAGS+9;   //모드: 장비 가방(마스터)
	static{
		assignItemRect(WATERSKIN,   16, 14);
		assignItemRect(BACKPACK,    16, 16);
		assignItemRect(POUCH,       14, 15);
		assignItemRect(HOLDER,      16, 16);
		assignItemRect(BANDOLIER,   15, 16);
		assignItemRect(HOLSTER,     15, 16);
		assignItemRect(VIAL,        12, 12);
		assignItemRect(FOOD_BAG,    16, 16);
		assignItemRect(GEAR_CASE,   16, 16);
		assignItemRect(GEAR_CASE_M, 16, 16);
	}

	private static final int DOCUMENTS  =                                   xy(1, 32);  //16 slots
	public static final int GUIDE_PAGE  = DOCUMENTS+0;
	public static final int ALCH_PAGE   = DOCUMENTS+1;
	public static final int SEWER_PAGE  = DOCUMENTS+2;
	public static final int PRISON_PAGE = DOCUMENTS+3;
	public static final int CAVES_PAGE  = DOCUMENTS+4;
	public static final int CITY_PAGE   = DOCUMENTS+5;
	public static final int HALLS_PAGE  = DOCUMENTS+6;
	static{
		assignItemRect(GUIDE_PAGE,  10, 11);
		assignItemRect(ALCH_PAGE,   10, 11);
		assignItemRect(SEWER_PAGE,  10, 11);
		assignItemRect(PRISON_PAGE, 10, 11);
		assignItemRect(CAVES_PAGE,  10, 11);
		assignItemRect(CITY_PAGE,   10, 11);
		assignItemRect(HALLS_PAGE,  10, 11);
	}

	/***********************
	 * Developers can place new item sprites here, using CUSTOM_THRESHOLD as a new start value
	 *
	 * for example:
	 * public static final int NEW_ITEM = CUSTOM_THRESHOLD;
	 * static {
	 *     assignItemRect(NEW_ITEM,  10, 10);
	 * }
	 ***********************/

	//===== 모드 전용 줄 (33줄부터) =====
	//원작 그림과 섞이지 않도록 모드 아이템은 이 아래에만 추가

	private static final int MOD_FOOD   =                                   xy(1, 33);  //16 slots
	public static final int STRAWBERRY_MILK = MOD_FOOD+0;
	public static final int CUP_COFFEE      = MOD_FOOD+1;
	public static final int ENERGY_DRINK         = MOD_FOOD+2;
	public static final int STRAWBERRY_CAKE = MOD_FOOD+3;
	public static final int BUNGEOPPANG     = MOD_FOOD+4;
	public static final int PUDDING         = MOD_FOOD+5;
	public static final int BANANA_MILK     = MOD_FOOD+6;
	public static final int BUTTER          = MOD_FOOD+7;
	static{
		assignItemRect(STRAWBERRY_MILK, 13, 15);
		assignItemRect(CUP_COFFEE,      12, 14);
		assignItemRect(ENERGY_DRINK,         10, 15);
		assignItemRect(STRAWBERRY_CAKE, 14, 13);
		assignItemRect(BUNGEOPPANG,     15, 10);
		assignItemRect(PUDDING, 14, 13);
		assignItemRect(BANANA_MILK, 14, 14);
		assignItemRect(BUTTER, 15, 10);
	}

	private static final int MOD_WEAPON =                                   xy(1, 34);  //16 slots
	//MOD_WEAPON+0: 우사기 토벌봉 자리 (삭제됨, 비워 둠)

	private static final int MOD_MISC   =                                   xy(1, 35);  //16 slots
	public static final int DIMENSION_TICKET        = MOD_MISC+0;
	public static final int DIMENSION_RETURN_TICKET = MOD_MISC+1;
	static{
		assignItemRect(DIMENSION_TICKET, 15, 9);
		assignItemRect(DIMENSION_RETURN_TICKET, 15, 9);
	}

	private static final int MOD_FOOD2  =                                   xy(1, 36);  //16 slots
	private static final int MOD_ARMOR  =                                   xy(1, 37);  //16 slots

	//(38~40줄은 앞으로 더 쓸 수 있도록 비워 둠)

	//현대 물품 (MOD_FOOD)
	public static final int TRIANGLE_KIMBAP   = MOD_FOOD+8;
	public static final int CUP_RAMEN         = MOD_FOOD+9;
	public static final int CHOCO_BAR         = MOD_FOOD+10;
	public static final int BOTTLED_WATER     = MOD_FOOD+11;
	public static final int ION_DRINK         = MOD_FOOD+12;
	public static final int CAFE_LATTE        = MOD_FOOD+13;
	public static final int CROISSANT         = MOD_FOOD+14;
	public static final int MACARON           = MOD_FOOD+15;
	static{
		assignItemRect(TRIANGLE_KIMBAP, 16, 14);
		assignItemRect(CUP_RAMEN, 14, 14);
		assignItemRect(CHOCO_BAR, 16, 7);
		assignItemRect(BOTTLED_WATER, 12, 15);
		assignItemRect(ION_DRINK, 12, 14);
		assignItemRect(CAFE_LATTE, 16, 14);
		assignItemRect(CROISSANT, 16, 10);
		assignItemRect(MACARON, 15, 12);
	}

	//현대 물품 (MOD_WEAPON)
	public static final int CROWBAR           = MOD_WEAPON+1;
	static{
		assignItemRect(CROWBAR, 16, 16);
	}

	//현대 물품 (MOD_MISC)
	public static final int BANDAGE           = MOD_MISC+2;
	public static final int PAINKILLER        = MOD_MISC+3;
	public static final int ANTIDOTE          = MOD_MISC+4;
	public static final int PAIN_PATCH        = MOD_MISC+5;
	public static final int EYE_DROPS         = MOD_MISC+6;
	public static final int CITY_MAP          = MOD_MISC+7;
	public static final int ENCYCLOPEDIA      = MOD_MISC+8;
	public static final int WORKBOOK          = MOD_MISC+9;
	public static final int COMIC_BOOK        = MOD_MISC+10;
	public static final int FLASHLIGHT        = MOD_MISC+11;
	public static final int DUCT_TAPE         = MOD_MISC+12;
	public static final int FIRE_EXTINGUISHER = MOD_MISC+13;
	public static final int WHISTLE           = MOD_MISC+14;
	public static final int MODERN_COIN       = MOD_MISC+15;
	static{
		assignItemRect(BANDAGE, 16, 7);
		assignItemRect(PAINKILLER, 16, 10);
		assignItemRect(ANTIDOTE, 10, 14);
		assignItemRect(PAIN_PATCH, 15, 8);
		assignItemRect(EYE_DROPS, 8, 13);
		assignItemRect(CITY_MAP, 15, 9);
		assignItemRect(ENCYCLOPEDIA, 14, 14);
		assignItemRect(WORKBOOK, 16, 11);
		assignItemRect(COMIC_BOOK, 14, 12);
		assignItemRect(FLASHLIGHT, 16, 7);
		assignItemRect(DUCT_TAPE, 13, 9);
		assignItemRect(FIRE_EXTINGUISHER, 13, 14);
		assignItemRect(WHISTLE, 15, 10);
		assignItemRect(MODERN_COIN, 12, 12);
	}

	//현대 물품 (MOD_FOOD2)
	public static final int BUBBLE_TEA        = MOD_FOOD2+0;
	//실험: 16x16보다 촘촘하게 그린 아이템. items.png에는 16x16으로 줄인 그림이 들어가고,
	//실제 화면에는 items_hd.png의 큰 그림이 같은 자리 크기로 촘촘하게 그려짐 (ItemSprite 참고)
	public static final int PARFAIT           = MOD_FOOD2+1;
	//자판기 음료
	public static final int BARLEY_TEA        = MOD_FOOD2+2;
	public static final int CIDER             = MOD_FOOD2+3;
	public static final int COLA              = MOD_FOOD2+4;
	public static final int CAN_COFFEE        = MOD_FOOD2+5;
	public static final int SIKHYE            = MOD_FOOD2+6;
	public static final int GRAPE_JUICE       = MOD_FOOD2+7;
	//가게 새 상품 (먹을 것)
	public static final int HOT_BAR           = MOD_FOOD2+8;
	public static final int POTATO_CHIPS      = MOD_FOOD2+9;
	public static final int DOSIRAK           = MOD_FOOD2+10;
	public static final int ICED_AMERICANO    = MOD_FOOD2+11;
	public static final int WAFFLE            = MOD_FOOD2+12;
	//먹자골목 노점 음식
	public static final int TTEOKBOKKI        = MOD_FOOD2+13;
	public static final int SUNDAE            = MOD_FOOD2+14;
	public static final int ODENG             = MOD_FOOD2+15;
	static{
		assignItemRect(BUBBLE_TEA, 15, 14);
		assignItemRect(PARFAIT, 16, 16);
		assignItemRect(BARLEY_TEA, 10, 15);
		assignItemRect(CIDER, 10, 14);
		assignItemRect(COLA, 10, 14);
		assignItemRect(CAN_COFFEE, 8, 13);
		assignItemRect(SIKHYE, 10, 14);
		assignItemRect(GRAPE_JUICE, 10, 14);
		assignItemRect(HOT_BAR, 14, 12);
		assignItemRect(POTATO_CHIPS, 13, 13);
		assignItemRect(DOSIRAK, 16, 11);
		assignItemRect(ICED_AMERICANO, 13, 14);
		assignItemRect(WAFFLE, 15, 11);
		assignItemRect(TTEOKBOKKI, 14, 10);
		assignItemRect(SUNDAE, 16, 8);
		assignItemRect(ODENG, 15, 12);
	}

	//모드: 에테르 점토가 빚은 무기 모양 (원래 무기 그림에 점토 빛깔을 입힘). EtherClay.FORM_IMAGES 순서와 같음
	private static final int ETHER_FORMS = xy(1, 39);   //48 slots
	public static final int ETHER_FORM_FIRST = ETHER_FORMS;
	static{
		assignItemRect(ETHER_FORMS+0, 13, 13);   //WornShortsword
		assignItemRect(ETHER_FORMS+1, 12, 13);   //Dagger
		assignItemRect(ETHER_FORMS+2, 12, 16);   //Gloves
		assignItemRect(ETHER_FORMS+3, 13, 14);   //Rapier
		assignItemRect(ETHER_FORMS+4, 15, 15);   //Cudgel
		assignItemRect(ETHER_FORMS+5, 13, 13);   //Shortsword
		assignItemRect(ETHER_FORMS+6, 12, 14);   //HandAxe
		assignItemRect(ETHER_FORMS+7, 16, 16);   //Spear
		assignItemRect(ETHER_FORMS+8, 16, 16);   //Quarterstaff
		assignItemRect(ETHER_FORMS+9, 13, 14);   //Dirk
		assignItemRect(ETHER_FORMS+10, 15, 15);   //Sickle
		assignItemRect(ETHER_FORMS+11, 14, 14);   //Sword
		assignItemRect(ETHER_FORMS+12, 15, 15);   //Mace
		assignItemRect(ETHER_FORMS+13, 13, 16);   //Scimitar
		assignItemRect(ETHER_FORMS+14, 16, 16);   //RoundShield
		assignItemRect(ETHER_FORMS+15, 16, 16);   //Sai
		assignItemRect(ETHER_FORMS+16, 14, 14);   //Whip
		assignItemRect(ETHER_FORMS+17, 15, 15);   //Longsword
		assignItemRect(ETHER_FORMS+18, 16, 16);   //BattleAxe
		assignItemRect(ETHER_FORMS+19, 14, 14);   //Flail
		assignItemRect(ETHER_FORMS+20, 14, 14);   //RunicBlade
		assignItemRect(ETHER_FORMS+21, 14, 15);   //AssassinsBlade
		assignItemRect(ETHER_FORMS+22, 15, 15);   //Crossbow
		assignItemRect(ETHER_FORMS+23, 15, 16);   //Katana
		assignItemRect(ETHER_FORMS+24, 16, 16);   //Greatsword
		assignItemRect(ETHER_FORMS+25, 16, 16);   //WarHammer
		assignItemRect(ETHER_FORMS+26, 16, 16);   //Glaive
		assignItemRect(ETHER_FORMS+27, 12, 16);   //Greataxe
		assignItemRect(ETHER_FORMS+28, 12, 16);   //Greatshield
		assignItemRect(ETHER_FORMS+29, 13, 15);   //Gauntlet
		assignItemRect(ETHER_FORMS+30, 14, 15);   //WarScythe
		assignItemRect(ETHER_FORMS+31, 16, 16);   //RiftDagger
		assignItemRect(ETHER_FORMS+32, 16, 16);   //KnightLongsword
		assignItemRect(ETHER_FORMS+33, 15, 15);   //BAMBOO_SWORD
		assignItemRect(ETHER_FORMS+34, 16, 16);   //IRON_FAN
		assignItemRect(ETHER_FORMS+35, 15, 16);   //HWANDO
		assignItemRect(ETHER_FORMS+36, 16, 16);   //WIND_FIRE_WHEELS
		assignItemRect(ETHER_FORMS+37, 16, 15);   //CHAIN_SICKLE
		assignItemRect(ETHER_FORMS+38, 16, 16);   //CRESCENT_BLADE
		assignItemRect(ETHER_FORMS+39, 15, 16);   //HORSE_CLEAVER
		assignItemRect(ETHER_FORMS+40, 16, 16);   //SKY_HALBERD
		assignItemRect(ETHER_FORMS+41, 16, 16);   //DANGPA
		assignItemRect(ETHER_FORMS+42, 16, 15);   //PYEONGON
		assignItemRect(ETHER_FORMS+43, 16, 16);   //FOUR_TIGER_SWORD
	}

	//현대 물품 2 (가게 새 상품)
	private static final int MOD_MISC2  =                                   xy(1, 38);  //16 slots
	public static final int BURN_OINTMENT     = MOD_MISC2+0;
	public static final int MOTION_PILL       = MOD_MISC2+1;
	public static final int SURVIVAL_GUIDE    = MOD_MISC2+2;
	public static final int CROSSWORD         = MOD_MISC2+3;
	public static final int HAND_WARMER       = MOD_MISC2+4;
	public static final int CLAW_HAMMER       = MOD_WEAPON+2;
	public static final int GYERANPPANG       = MOD_MISC2+5;
	public static final int HOTTEOK           = MOD_MISC2+6;
	public static final int DAKKOCHI          = MOD_MISC2+7;
	public static final int SOTTEOK           = MOD_MISC2+8;
	public static final int SWEET_POTATO      = MOD_MISC2+9;
	public static final int CHESTNUTS         = MOD_MISC2+10;
	public static final int DEV_REMOTE        = MOD_MISC2+11;   //테스터 리모컨
	public static final int GOLEM_HEART       = MOD_MISC2+12;   //성소 보스가 남기는 심장
	public static final int RUNE_CRYSTAL      = MOD_MISC2+13;   //성소 고유 투척 수정
	public static final int CRIMSON_GRAIL     = MOD_MISC2+15;   //뱀파이어의 핏빛 성배
	static{
		assignItemRect(BURN_OINTMENT, 13, 9);
		assignItemRect(MOTION_PILL, 12, 10);
		assignItemRect(SURVIVAL_GUIDE, 14, 14);
		assignItemRect(CROSSWORD, 14, 12);
		assignItemRect(HAND_WARMER, 12, 11);
		assignItemRect(CLAW_HAMMER, 16, 14);
	}

	//모드 무기: 차원 균열 단검
	public static final int RIFT_DAGGER       = MOD_WEAPON+3;
	public static final int KNIGHT_LONGSWORD  = MOD_WEAPON+4;
	public static final int EXCALIBUR         = MOD_WEAPON+5;
	public static final int SEALED_EXCALIBUR  = MOD_WEAPON+6;
	public static final int ORNAMENTAL_SWORD  = MOD_WEAPON+7;   //뱀파이어의 장식용 검
	public static final int FOREST_WAND       = MOD_WEAPON+8;   //정령사의 숲의 완드
	public static final int FOREST_BOLT       = MOD_WEAPON+9;   //숲의 완드가 쏘는 정령 탄

	//정령 탄: 깃든 정령마다 다른 모양 (ForestWand.Spirit 순서, 북동쪽을 향하게 그림)
	private static final int SPIRIT_BOLTS  =                                xy(1, 42);  //16 slots
	private static final int SPIRIT_BOLTS2 =                                xy(1, 43);  //16 slots
	public static int spiritBolt( int ordinal ){
		return ordinal < 16 ? SPIRIT_BOLTS + ordinal : SPIRIT_BOLTS2 + (ordinal - 16);
	}
	static{
		for (int i = 0; i < 32; i++) assignItemRect( spiritBolt( i ), 12, 12 );
	}
	public static final int ETHER_CLAY        = MOD_WEAPON+10;  //마법 기사의 에테르 점토
	public static final int FOREST_WAND_GRAND = MOD_WEAPON+11;  //대 정령사의 완드 (큰 그림은 items_hd.png)
	public static final int DEV_SUMMONER      = MOD_WEAPON+12;  //테스터 소환 기기 (무기 줄의 빈칸을 빌려 씀)
	public static final int TAMING_CAPSULE    = MOD_WEAPON+13;  //테이머의 테이밍 캡슐
	public static final int EXPLORER_TOOLBAG  = MOD_WEAPON+14;  //탐험가의 도구가방
	public static final int EXPLORER_PARCEL   = MOD_WEAPON+15;  //도구가방에서 던지는 꾸러미

	//모드 무기 둘째 줄
	private static final int MOD_WEAPON2 =                                  xy(1, 44);  //16 slots
	public static final int POKER_CARD        = MOD_WEAPON2+0;  //포커 카드 (5티어 투척 무기)
	public static final int GAMBLER_DECK      = MOD_WEAPON2+1;  //도박사의 카드덱
	public static final int TAROT_CARD        = MOD_WEAPON2+2;  //카드덱에서 던지는 타로 카드
	public static final int TRUMP_DECK        = MOD_WEAPON2+3;  //도박사의 고유 아이템 트럼프 덱
	//운명의 딜러 뽑기 전용 장비 (4성 특수 장비 3, 5성 전용 장비 3)
	public static final int DICE_MACE         = MOD_WEAPON2+4;  //주사위 철퇴
	public static final int DEALERS_RAKE      = MOD_WEAPON2+5;  //딜러의 갈퀴
	public static final int CHIP_MAIL         = MOD_WEAPON2+6;  //칩 갑옷
	public static final int JACKPOT_HAMMER    = MOD_WEAPON2+7;  //잭팟
	public static final int ROYAL_FLUSH       = MOD_WEAPON2+8;  //로열 플러시
	public static final int HIGH_ROLLER_SUIT  = MOD_WEAPON2+9;  //하이 롤러 수트
	public static final int ACE_OF_SPADES     = MOD_WEAPON2+10; //스페이드 에이스
	public static final int QUEEN_OF_HEARTS   = MOD_WEAPON2+11; //하트 퀸
	public static final int DOUBLE_OR_NOTHING = MOD_WEAPON2+12; //더블 오어 낫싱
	public static final int ROULETTE_SHIELD   = MOD_WEAPON2+13; //룰렛
	public static final int LUCKY_SEVEN       = MOD_WEAPON2+14; //럭키 세븐
	public static final int POKER_FACE        = MOD_WEAPON2+15; //포커 페이스
	static{
		assignItemRect( POKER_CARD, 10, 13 );
		assignItemRect( GAMBLER_DECK, 16, 16 );
		assignItemRect( TAROT_CARD, 10, 13 );
		assignItemRect( TRUMP_DECK, 15, 16 );
		assignItemRect( DICE_MACE, 16, 16 );
		assignItemRect( DEALERS_RAKE, 16, 16 );
		assignItemRect( CHIP_MAIL, 16, 16 );
		assignItemRect( JACKPOT_HAMMER, 16, 16 );
		assignItemRect( ROYAL_FLUSH, 16, 16 );
		assignItemRect( HIGH_ROLLER_SUIT, 16, 16 );
		assignItemRect( ACE_OF_SPADES, 16, 16 );
		assignItemRect( QUEEN_OF_HEARTS, 16, 16 );
		assignItemRect( DOUBLE_OR_NOTHING, 16, 16 );
		assignItemRect( ROULETTE_SHIELD, 16, 16 );
		assignItemRect( LUCKY_SEVEN, 16, 16 );
		assignItemRect( POKER_FACE, 16, 16 );
	}

	//운명의 딜러 뽑기: 폭풍의 성(다크 판타지)·스팀펑크 테마 장비
	private static final int MOD_WEAPON3 =                                  xy(1, 45);  //16 slots
	public static final int TEMPEST_BOW       = MOD_WEAPON3+0;  //폭풍 장궁
	public static final int RAVEN_BLADE       = MOD_WEAPON3+1;  //까마귀 투척검
	public static final int RAVEN_MAIL        = MOD_WEAPON3+2;  //까마귀 깃 갑옷
	public static final int STORMLORD_BLADE   = MOD_WEAPON3+3;  //폭풍 군주의 대검
	public static final int DUSK_HALBERD      = MOD_WEAPON3+4;  //황혼의 할버드
	public static final int STORM_PLATE       = MOD_WEAPON3+5;  //폭풍 군주의 판금
	public static final int PISTON_HAMMER     = MOD_WEAPON3+6;  //증기 피스톤 망치
	public static final int GEAR_SAW          = MOD_WEAPON3+7;  //톱니 회전검
	public static final int RIVET_ARMOR       = MOD_WEAPON3+8;  //황동 리벳 갑옷
	public static final int ENGINE_BLADE      = MOD_WEAPON3+9;  //엔진 대검
	public static final int PISTON_GAUNTLET   = MOD_WEAPON3+10; //피스톤 건틀릿
	public static final int CLOCKWORK_ARMOR   = MOD_WEAPON3+11; //태엽 갑옷
	public static final int STORM_ARROW       = MOD_WEAPON3+12; //폭풍 장궁의 화살
	public static final int FORTUNE_COOKIE    = MOD_WEAPON3+13; //포춘 쿠키 (카지노 3성 음식)
	public static final int CHOCO_COIN        = MOD_WEAPON3+14; //금박 초콜릿 코인
	public static final int VIP_STEAK         = MOD_WEAPON3+15; //VIP 스테이크
	static{
		for (int i = TEMPEST_BOW; i <= VIP_STEAK; i++) assignItemRect( i, 16, 16 );
	}

	private static final int MOD_WEAPON4 =                                  xy(1, 46);  //16 slots
	public static final int THUNDER_JAVELIN   = MOD_WEAPON4+0;  //뇌신의 투창
	public static final int STORM_AEGIS       = MOD_WEAPON4+1;  //폭풍 방벽
	public static final int SHADE_STILETTO    = MOD_WEAPON4+2;  //그림자 송곳
	public static final int FURNACE_AXE       = MOD_WEAPON4+3;  //용광로 도끼
	public static final int PRESSURE_LANCE    = MOD_WEAPON4+4;  //압력 랜스
	public static final int CLOCKWORK_EXOSKELETON = MOD_WEAPON4+5; //태엽식 강화 외골격
	public static final int HOUSE_OF_FORTUNE  = MOD_WEAPON4+6;  //하우스 오브 포춘 (마스터 6성)
	public static final int STORMBRINGER      = MOD_WEAPON4+7;  //스톰브링어 (마스터 6성)
	public static final int PRIME_MOVER       = MOD_WEAPON4+8;  //증기 거신 갑주 (마스터 6성)
	public static final int FORTUNA_COIN      = MOD_WEAPON4+9;  //포르투나의 금화 (마스터 6성)
	public static final int GILDED_SHURIKEN   = MOD_WEAPON4+10; //금화 표창 (마스터 4성)
	public static final int MIRROR_KNIFE      = MOD_WEAPON4+11; //거울 단검 (마스터 4성)
	public static final int RIFT_JAVELIN      = MOD_WEAPON4+12; //균열 투창 (마스터 4성)
	public static final int WAND_FORTUNE      = MOD_WEAPON4+13; //행운의 마법 막대 (마스터 4성)
	public static final int BROKEN_DECK       = MOD_WEAPON4+14; //망가진 카드덱 (마스터)
	//어나더 마스터의 4·5성 변형 장비 30종 (Gacha.MASTER_ORDER 차례, tools/art-src/another/master_items.py)
	public static final int AKASHIC_RECORD    =                     xy(15, 49); //아카식 레코드 (마스터 6성)
	public static final int EVENT_HORIZON     =                     xy(16, 49); //이벤트 호라이즌 (마스터 6성)
	public static final int MASTER_GEAR       =                     xy(1, 47);  //46 slots (47~49줄: 테마마다 4성 셋 → 5성, Gacha.masterOrder())
	//낡은 도서관 · 외계 기술 테마 장비 16종 (50줄)
	private static final int MOD_WEAPON5 =                                  xy(1, 50);  //16 slots
	public static final int QUILL_DAGGER      = MOD_WEAPON5+0;  //깃펜 단검
	public static final int TOME_MACE         = MOD_WEAPON5+1;  //고서 철퇴
	public static final int LIBRARIAN_ROBE    = MOD_WEAPON5+2;  //사서의 로브
	public static final int FORBIDDEN_GRIMOIRE= MOD_WEAPON5+3;  //금지된 마도서
	public static final int CANDLE_STAFF      = MOD_WEAPON5+4;  //촛대 지팡이
	public static final int BOOKMARK_RAPIER   = MOD_WEAPON5+5;  //책갈피 레이피어
	public static final int ARCHIVE_PLATE     = MOD_WEAPON5+6;  //봉인된 서고 갑옷
	public static final int RUNE_BOOKMARK     = MOD_WEAPON5+7;  //룬 책갈피
	public static final int PLASMA_CUTTER     = MOD_WEAPON5+8;  //플라스마 커터
	public static final int GRAVITY_DISC      = MOD_WEAPON5+9;  //반중력 원반
	public static final int ENERGY_SUIT       = MOD_WEAPON5+10; //에너지 장갑복
	public static final int PHOTON_BLADE      = MOD_WEAPON5+11; //광자 검
	public static final int GRAVITY_HAMMER    = MOD_WEAPON5+12; //중력 망치
	public static final int NANO_ARMOR        = MOD_WEAPON5+13; //나노 갑옷
	public static final int QUANTUM_SPEAR     = MOD_WEAPON5+14; //양자 창
	public static final int PLASMA_GRENADE    = MOD_WEAPON5+15; //플라스마 수류탄
	//모드: 도박사 전용 상점(플래티넘 칩) 물건 (51~52줄, tools/art-src/platinum/items.py)
	private static final int MOD_PLAT =                                     xy(1, 51);  //32 slots
	public static final int TONIC_REVERSAL    = MOD_PLAT+0;   //역전의 영약
	public static final int TONIC_FORTUNE     = MOD_PLAT+1;   //행운의 영약
	public static final int TONIC_LASTSTAND   = MOD_PLAT+2;   //배수진의 영약
	public static final int TONIC_FOCUS       = MOD_PLAT+3;   //필중의 영약
	public static final int ARCANA_CARD       = MOD_PLAT+4;   //1회용 아르카나 카드
	public static final int MINI_ANKH         = MOD_PLAT+5;   //미니 앙크
	public static final int CHARM_WHETSTONE   = MOD_PLAT+6;   //부착물 7종
	public static final int CHARM_FEATHER     = MOD_PLAT+7;
	public static final int CHARM_RIBBON      = MOD_PLAT+8;
	public static final int CHARM_CHIP        = MOD_PLAT+9;
	public static final int CHARM_BELL        = MOD_PLAT+10;
	public static final int CHARM_KNOT        = MOD_PLAT+11;
	public static final int CHARM_FANG        = MOD_PLAT+12;
	public static final int TALISMAN_FIRE     = MOD_PLAT+13;  //부적 5종
	public static final int TALISMAN_POISON   = MOD_PLAT+14;
	public static final int TALISMAN_PARALYSIS= MOD_PLAT+15;
	public static final int TALISMAN_FROST    = MOD_PLAT+16;
	public static final int TALISMAN_SHOCK    = MOD_PLAT+17;
	public static final int PLATINUM_CHIP     = MOD_PLAT+18;  //플래티넘 칩 (창에 그리는 그림)
	public static final int PLAT_STEAK        = MOD_PLAT+19;  //음식 4종 (12-20 저녁, tools/art-src/platinum/items4.py)
	public static final int PLAT_MACARON      = MOD_PLAT+20;
	public static final int PLAT_CAKE         = MOD_PLAT+21;
	public static final int PLAT_COCKTAIL     = MOD_PLAT+22;
	public static final int LUCKY_DIE         = MOD_PLAT+23;  //소모품 4종
	public static final int ESCAPE_CHIP       = MOD_PLAT+24;
	public static final int SMOKE_CARD        = MOD_PLAT+25;
	public static final int FIRST_AID         = MOD_PLAT+26;
	public static final int GOLD_CENSER       = MOD_PLAT+27;  //금화 장치 4종
	public static final int GOLD_SEAL         = MOD_PLAT+28;
	public static final int GOLD_HOURGLASS    = MOD_PLAT+29;
	public static final int GOLD_SCALES       = MOD_PLAT+30;
	static{
		for (int i = TONIC_REVERSAL; i <= GOLD_SCALES; i++) assignItemRect( i, 16, 16 );
	}
	//모드: 어나더 테이머 '소환사' (53줄)
	public static final int SUMMON_SCROLL     =                     xy(1, 53);  //소환 주문서
	public static final int CONTRACT_RING     =                     xy(2, 53);  //계약 반지
	public static final int SUMMON_VAULT      =                     xy(4, 53);  //소환사의 보관함 (예전)
	public static final int SUMMON_TOME       =                     xy(6, 53);  //『이차원 소환서』
	public static final int TIME_CRYSTAL      =                     xy(7, 53);  //시공의 결정 1~4성 (7~10칸)
	public static final int CONTRACT_SEAL     =                     xy(11, 53); //계약의 인장
	public static final int ADVENTURE_RECORD  =                     xy(12, 53); //모험의 기록 (장미의 유령 전용, tools/art-src/rose_spirit/gear_icons.py)
	public static final int JOURNEY_STEPS     =                     xy(13, 53); //여정의 발걸음
	public static final int ARCANE_BOW        =                     xy(14, 53); //영혼의 마법궁 (큰 그림은 items_hd.png 셋째 줄, tools/art-src/thrower/arcane_bow.py)
	public static final int ARCANE_ARROW      =                     xy(15, 53); //마법궁의 화살 (넷째 줄)
	//변형한 활의 화살 (tools/art-src/thrower/bow_arrows.py)
	public static final int SNIPER_ARROW      =                     xy(3, 53);
	public static final int WARDEN_ARROW      =                     xy(5, 53);
	public static final int THROWER_ARROW     =                     xy(16, 53);
	public static final int CHIP_CASE         =                     xy(1, 54);  //칩 케이스 여섯 (맨 위 칩 색: 흰·빨강·파랑·초록·검정·금)
	public static final int SHOT_CHIP         =                     xy(7, 54);  //날아가는 칩 여섯
	public static final int SUBCLASS_BOW      =                     xy(13, 54); //사냥꾼 전직별 활: 저격의 활·생명의 활·표적의 활 (tools/art-src/thrower/bows.py)
	//동양풍 무기와 합성 장비 (55줄, tools/art-src/eastern/icons.py)
	public static final int BAMBOO_SWORD        =                    xy(1, 55); //죽도
	public static final int IRON_FAN            =                    xy(2, 55); //철선
	public static final int HWANDO              =                    xy(3, 55); //환도
	public static final int WIND_FIRE_WHEELS            =                    xy(4, 55); //풍화륜
	public static final int CHAIN_SICKLE        =                    xy(5, 55); //사슬낫
	public static final int CRESCENT_BLADE      =                    xy(6, 55); //언월도
	public static final int HORSE_CLEAVER       =                    xy(7, 55); //참마도
	public static final int SKY_HALBERD         =                    xy(8, 55); //방천화극
	public static final int ANCIENT_RUNE_SWORD  =                    xy(9, 55); //고대 룬 대검
	public static final int HAUNTED_KATANA      =                    xy(10, 55); //귀신들린 장도
	public static final int DRAGON_SLAYER       =                    xy(11, 55); //용살검
	public static final int DRAGON_BREATH_STAFF =                    xy(12, 55); //용 숨결의 지팡이
	public static final int DRAGON_HORN         =                    xy(13, 55); //용의 뿔
	public static final int GREAT_DRAGON_BLADE  =                    xy(14, 55); //고룡대도 (큰 그림은 items_hd.png 첫 줄 넷째 칸)
	//요그제바 전리품과 그것으로 합성한 막대·침식된 장비 (56~57줄, tools/art-src/relics/relic_icons.py)
	public static final int LIGHT_DARK_SHARD    =                    xy(1, 56); //빛과 어둠의 파편
	public static final int EARTH_CORE          =                    xy(2, 56); //대지의 핵
	public static final int ABYSS_ROOT          =                    xy(3, 56); //깊은 암흑의 뿌리
	public static final int WAND_PRISM          =                    xy(4, 56); //프리즘의 마법 막대
	public static final int WAND_DESTRUCTION    =                    xy(5, 56); //파괴의 마법 막대
	public static final int WAND_LIGHT_DARK     =                    xy(6, 56); //빛과 어둠의 마법 막대 (빛 차례, 다음 칸은 어둠 차례)
	public static final int WAND_EARTH_CORE     =                    xy(8, 56); //대지의 마법 막대 (대지의 핵을 품은 것)
	public static final int WAND_WORLD_TREE     =                    xy(9, 56); //세계수의 마법 막대
	public static final int WAND_ABYSS          =                    xy(10, 56); //나락의 마법 막대
	public static final int OIL_KIT             =                    xy(12, 56); //자객: 기름 추출 세트 (tools/art-src/cutthroat/art.py)
	public static final int ANIMAL_OIL          =                    xy(13, 56);
	public static final int PLANT_OIL           =                    xy(14, 56);
	public static final int ARTIFACT_LANTERN    =                    xy(15, 56); //인도자의 랜턴 (tools/art-src/collector/lantern.py)
	public static final int ARTIFACT_LANTERN_LIT=                    xy(16, 56); //밝힌 모습
	//도서관장의 전리품과 그것으로 만드는 막대 (tools/art-src/librarian/loot.py)
	public static final int CHARGED_SPELLBOOK   =                    xy(3, 64); //축전의 주문책
	public static final int LIBRARIAN_TRACE     =                    xy(4, 64); //도서관장의 흔적
	public static final int BOOKMARK            =                    xy(5, 64); //책갈피
	public static final int WAND_OVERCHARGE     =                    xy(6, 64); //과충전의 마법 막대
	public static final int WAND_THUNDERCLOUD   =                    xy(7, 64); //뇌운의 마법 막대
	public static final int LIQUID_GOLD         =                    xy(8, 64); //유물수집가의 액체 황금 (tools/art-src/collector/gold.py)
	public static final int ARTIFACT_CONTRACT   =                    xy(1, 64); //악마 계약서 (tools/art-src/contract/contract.py)
	public static final int ARTIFACT_CONTRACT_LIT=                   xy(2, 64); //악마가 나와 있는 모습
	public static final int TIER4_HOLDER        =                    xy(11, 56); //안내서의 '4티어 장비' 자리
	public static final int ERODED_LONGSWORD    =                    xy(1, 57); //침식된 장검
	public static final int ERODED_BATTLE_AXE   =                    xy(2, 57); //침식된 전투 도끼
	public static final int ERODED_FLAIL        =                    xy(3, 57); //침식된 철퇴
	public static final int ERODED_RUNIC_BLADE  =                    xy(4, 57); //침식된 룬 검
	public static final int ERODED_ASSASSINS_BLADE=                    xy(5, 57); //침식된 암살자의 칼
	public static final int ERODED_CROSSBOW     =                    xy(6, 57); //침식된 쇠뇌
	public static final int ERODED_KATANA       =                    xy(7, 57); //침식된 도
	public static final int ERODED_CRESCENT_BLADE=                    xy(8, 57); //침식된 언월도
	public static final int ERODED_SCALE_ARMOR  =                    xy(9, 57); //침식된 미늘 갑옷
	public static final int ERODED_PYEONGON     =                    xy(10, 57); //침식된 편곤
	//조선 무기 (tools/art-src/eastern/icons.py)
	public static final int DANGPA              =                    xy(11, 57); //당파
	public static final int PYEONGON            =                    xy(12, 57); //편곤
	public static final int FOUR_TIGER_SWORD    =                    xy(13, 57); //사인검
	//모드: 어나더 마도사·기사단장 (tools/art-src/another/magus_items.py)
	public static final int ARCANE_TOME         =                    xy(14, 57); //마도서
	public static final int SCHOOL_GRIMOIRE     =                    xy(15, 57); //대마법사의 마법서
	public static final int COMPLETE_SEAL       =                    xy(16, 57); //완전한 인장
	//모드: 명멸검·이끼 낀 반지 열넷 (보석 차례는 RING_GARNET부터와 같음, tools/art-src/mossy/mossy.py)
	public static final int FLICKER_BLADE       =                    xy(13, 63);
	public static final int[] MOSSY_RINGS = {
			xy(9, 64), xy(10, 64), xy(11, 64), xy(12, 64), xy(13, 64), xy(14, 64), xy(15, 64), xy(16, 64),
			xy(11, 29), xy(12, 29), xy(13, 29), xy(14, 29), xy(15, 29), xy(16, 29) };
	static{
		assignItemRect( FLICKER_BLADE, 14, 15 );
		for (int i : MOSSY_RINGS) assignItemRect( i, 9, 10 );
		assignItemRect( LIGHT_DARK_SHARD, 14, 16 );
		assignItemRect( EARTH_CORE, 15, 16 );
		assignItemRect( ABYSS_ROOT, 15, 16 );
		assignItemRect( TIER4_HOLDER, 16, 16 );
		assignItemRect( ARTIFACT_CONTRACT, 14, 16 );
		assignItemRect( ARTIFACT_CONTRACT_LIT, 14, 16 );
		assignItemRect( ARTIFACT_LANTERN, 13, 16 );
		assignItemRect( ARTIFACT_LANTERN_LIT, 13, 16 );
		assignItemRect( OIL_KIT, 15, 16 );
		assignItemRect( ANIMAL_OIL, 16, 16 );
		assignItemRect( PLANT_OIL, 16, 16 );
		assignItemRect( WAND_PRISM, 16, 16 );
		assignItemRect( WAND_DESTRUCTION, 16, 16 );
		assignItemRect( WAND_LIGHT_DARK, 16, 16 );
		assignItemRect( WAND_LIGHT_DARK+1, 16, 16 );
		assignItemRect( WAND_EARTH_CORE, 16, 16 );
		assignItemRect( WAND_WORLD_TREE, 16, 16 );
		assignItemRect( WAND_ABYSS, 16, 16 );
		assignItemRect( CHARGED_SPELLBOOK, 16, 15 );
		assignItemRect( LIBRARIAN_TRACE, 15, 16 );
		assignItemRect( BOOKMARK, 16, 16 );
		assignItemRect( WAND_OVERCHARGE, 16, 16 );
		assignItemRect( WAND_THUNDERCLOUD, 16, 16 );
		assignItemRect( LIQUID_GOLD, 16, 15 );
		assignItemRect( ERODED_LONGSWORD, 15, 15 );
		assignItemRect( ERODED_BATTLE_AXE, 16, 16 );
		assignItemRect( ERODED_FLAIL, 15, 15 );
		assignItemRect( ERODED_RUNIC_BLADE, 14, 14 );
		assignItemRect( ERODED_ASSASSINS_BLADE, 14, 15 );
		assignItemRect( ERODED_CROSSBOW, 16, 15 );
		assignItemRect( ERODED_KATANA, 15, 16 );
		assignItemRect( ERODED_CRESCENT_BLADE, 16, 16 );
		assignItemRect( ERODED_SCALE_ARMOR, 15, 12 );
		assignItemRect( ERODED_PYEONGON, 16, 15 );
		assignItemRect( DANGPA, 16, 16 );
		assignItemRect( PYEONGON, 16, 15 );
		assignItemRect( FOUR_TIGER_SWORD, 16, 16 );
		assignItemRect( ARCANE_TOME, 15, 15 );
		assignItemRect( SCHOOL_GRIMOIRE, 16, 16 );
		assignItemRect( COMPLETE_SEAL, 13, 13 );
	}
	static{
		assignItemRect( BAMBOO_SWORD, 15, 15 );
		assignItemRect( IRON_FAN, 16, 16 );
		assignItemRect( HWANDO, 15, 16 );
		assignItemRect( WIND_FIRE_WHEELS, 16, 16 );
		assignItemRect( CHAIN_SICKLE, 16, 15 );
		assignItemRect( CRESCENT_BLADE, 16, 16 );
		assignItemRect( HORSE_CLEAVER, 15, 16 );
		assignItemRect( SKY_HALBERD, 16, 16 );
		assignItemRect( ANCIENT_RUNE_SWORD, 16, 16 );
		assignItemRect( HAUNTED_KATANA, 16, 16 );
		assignItemRect( DRAGON_SLAYER, 16, 16 );
		assignItemRect( DRAGON_BREATH_STAFF, 16, 15 );
		assignItemRect( DRAGON_HORN, 13, 16 );
		assignItemRect( GREAT_DRAGON_BLADE, 16, 16 );
	}
	static{
		assignItemRect( SUMMON_SCROLL, 15, 14 );
		assignItemRect( CONTRACT_RING, 8, 10 );
		assignItemRect( SUMMON_VAULT, 14, 13 );
		assignItemRect( SUMMON_TOME, 15, 15 );
		assignItemRect( CONTRACT_SEAL, 15, 15 );
		assignItemRect( ADVENTURE_RECORD, 15, 15 );
		assignItemRect( JOURNEY_STEPS, 14, 11 );
		for (int i = 0; i < 6; i++){
			assignItemRect( CHIP_CASE + i, 15, 14 );
			assignItemRect( SHOT_CHIP + i, 10, 10 );
		}
		for (int i = 0; i < 3; i++) assignItemRect( SUBCLASS_BOW + i, 16, 16 );
		assignItemRect( ARCANE_BOW, 16, 16 );
		assignItemRect( ARCANE_ARROW, 16, 16 );
		assignItemRect( SNIPER_ARROW, 11, 11 );
		assignItemRect( WARDEN_ARROW, 11, 11 );
		assignItemRect( THROWER_ARROW, 11, 11 );
		for (int k = 0; k < 4; k++) assignItemRect( TIME_CRYSTAL + k, 12, 14 );
	}
	static{
		for (int i = THUNDER_JAVELIN; i <= BROKEN_DECK; i++) assignItemRect( i, 16, 16 );
		for (int i = MASTER_GEAR; i < MASTER_GEAR + 48; i++) assignItemRect( i, 16, 16 );
		for (int i = QUILL_DAGGER; i <= PLASMA_GRENADE; i++) assignItemRect( i, 16, 16 );
	}
	static{
		assignItemRect(RIFT_DAGGER, 16, 16);
		assignItemRect(KNIGHT_LONGSWORD, 16, 16);
		assignItemRect(EXCALIBUR, 16, 16);
		assignItemRect(SEALED_EXCALIBUR, 16, 16);
		assignItemRect(ORNAMENTAL_SWORD, 16, 16);
		assignItemRect(FOREST_WAND, 16, 16);
		assignItemRect(ETHER_CLAY, 16, 16);
		assignItemRect(FOREST_WAND_GRAND, 16, 16);
		assignItemRect(DEV_SUMMONER, 16, 16);
		assignItemRect(TAMING_CAPSULE, 12, 12);
		assignItemRect(EXPLORER_TOOLBAG, 14, 13);
		assignItemRect(EXPLORER_PARCEL, 9, 9);
		assignItemRect(FOREST_BOLT, 9, 9);
		assignItemRect(GYERANPPANG, 14, 8);
		assignItemRect(HOTTEOK, 14, 9);
		assignItemRect(DAKKOCHI, 15, 12);
		assignItemRect(SOTTEOK, 15, 13);
		assignItemRect(SWEET_POTATO, 15, 9);
		assignItemRect(CHESTNUTS, 14, 9);
		assignItemRect(DEV_REMOTE, 16, 16);
		assignItemRect(GOLEM_HEART, 16, 16);
		assignItemRect(CRIMSON_GRAIL, 16, 16);
		assignItemRect(RUNE_CRYSTAL, 16, 16);
	}

	//==== 막대 장인이 조립한 마법 막대 (tools/art-src/wandwright/craft.py → items_craft.png) ====
	public static final int WAND_KIT = xy(15, 55);      //세공 도구 상자
	static{
		assignItemRect( WAND_KIT, 16, 16 );
	}
	public static class Craft {
		private static final int FIRST = 100000, PARTS = 24*64;
		private static final float TX_W = 1024f, TX_H = 432f;

		public static boolean has( int image ){
			return image >= FIRST && image < FoodSheet.FIRST;
		}
		public static int wand( com.shatteredpixel.shatteredpixeldungeon.items.wands.WandPart base, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandPart magic,
				com.shatteredpixel.shatteredpixeldungeon.items.wands.WandPart ornament ){
			return FIRST + base.ordinal()*117 + magic.ordinal()*9 + (ornament == null ? 0 : ornament.ornament);
		}
		//부품만: 0 자루, 1 장식, 2 마법 (WandKit의 자리 번호)
		public static int part( int slot, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandPart p ){
			return FIRST + PARTS + (slot == 0 ? p.ordinal() : slot == 2 ? 13 + p.ordinal() : 64 + p.ornament - 1);
		}
		public static RectF rect( int image ){
			int i = image - FIRST, x = i%64*16, y = i/64*16;
			return new RectF( x/TX_W, y/TX_H, (x + 14)/TX_W, (y + 14)/TX_H );
		}
	}

	//==== 촘촘한(고해상도) 아이템 ====
	//items_hd.png는 32x32 칸으로 나뉘고, 칸 안 왼쪽 위에 그림 크기(size x size)만큼 그려 둠
	public static class HD {
		private static final int CELL = 32;
		private static final int COLS = 8;
		private static final float TX_W = 256f, TX_H = 128f;
		private static final java.util.HashMap<Integer, int[]> SLOT = new java.util.HashMap<>();
		static {
			//그림 번호 -> { 칸 번호, 그림 크기, 프레임 수(움직이는 그림), 초당 프레임, (화면에 보이는 크기 — 없으면 16) }
			SLOT.put( PARFAIT, new int[]{ 0, 24, 1, 0 } );
			SLOT.put( EXCALIBUR, new int[]{ 1, 20, 1, 0 } );
			SLOT.put( SEALED_EXCALIBUR, new int[]{ 2, 20, 1, 0 } );
			//대 정령사의 완드: 무지갯빛 꽃잎 (둘째 줄 첫 칸)
			SLOT.put( FOREST_WAND_GRAND, new int[]{ 8, 24, 1, 0 } );
			//영혼의 마법궁과 그 화살: 줄이지 않고 원작과 같은 도트 굵기로 크게
			SLOT.put( ARCANE_BOW, new int[]{ 16, 21, 8, 7, 21 } );
			SLOT.put( ARCANE_ARROW, new int[]{ 24, 20, 4, 16, 20 } );
			SLOT.put( GREAT_DRAGON_BLADE, new int[]{ 3, 22, 1, 0, 22 } );
		}

		public static boolean has( int image ){
			return SLOT.containsKey( image );
		}
		public static int size( int image ){
			return SLOT.get( image )[1];
		}
		public static float shown( int image ){
			int[] s = SLOT.get( image );
			return s.length > 4 ? s[4] : 16f;
		}
		public static int frames( int image ){
			return SLOT.get( image )[2];
		}
		public static float fps( int image ){
			return SLOT.get( image )[3];
		}
		public static RectF rect( int image ){
			return rect( image, 0 );
		}
		public static RectF rect( int image, int frame ){
			int[] s = SLOT.get( image );
			int idx = s[0] + frame;
			float x = (idx % COLS) * CELL;
			float y = (idx / COLS) * CELL;
			return new RectF( x / TX_W, y / TX_H, (x + s[1]) / TX_W, (y + s[1]) / TX_H );
		}
	}

	//현대 물품 (MOD_ARMOR)
	public static final int HOODIE            = MOD_ARMOR+0;
	public static final int PADDED_JACKET     = MOD_ARMOR+1;
	public static final int LEATHER_JACKET    = MOD_ARMOR+2;
	public static final int TRACKSUIT         = MOD_ARMOR+3;
	public static final int TRENCH_COAT       = MOD_ARMOR+4;
	static{
		assignItemRect(HOODIE, 14, 12);
		assignItemRect(PADDED_JACKET, 14, 12);
		assignItemRect(LEATHER_JACKET, 14, 12);
		assignItemRect(TRACKSUIT, 14, 12);
		assignItemRect(TRENCH_COAT, 14, 13);
	}

	//영화관 매점·매표소 (MOD_ARMOR 줄 남는 칸)
	public static final int POPCORN           = MOD_ARMOR+8;
	//상점가 (12-27)
	private static final int MOD_MARKET       = xy(1, 58);  //32 slots
	public static final int FRIED_CHICKEN       = MOD_MARKET+0;
	public static final int SPICY_CHICKEN       = MOD_MARKET+1;
	public static final int SOY_CHICKEN         = MOD_MARKET+2;
	public static final int DAKGANGJEONG        = MOD_MARKET+3;
	public static final int PICKLED_RADISH      = MOD_MARKET+4;
	public static final int APPLE               = MOD_MARKET+5;
	public static final int BANANA              = MOD_MARKET+6;
	public static final int STRAWBERRY          = MOD_MARKET+7;
	public static final int GRAPES              = MOD_MARKET+8;
	public static final int WATERMELON          = MOD_MARKET+9;
	public static final int TANGERINE           = MOD_MARKET+10;
	public static final int PEACH               = MOD_MARKET+11;
	public static final int LOLLIPOP            = MOD_MARKET+12;
	public static final int COTTON_CANDY        = MOD_MARKET+13;
	public static final int GUMMY_BEARS         = MOD_MARKET+14;
	public static final int STAR_CANDY          = MOD_MARKET+15;
	public static final int DALGONA             = MOD_MARKET+16;
	public static final int MINT_CANDY          = MOD_MARKET+17;
	public static final int HAMBURGER           = MOD_MARKET+18;
	public static final int DOUBLE_CHEESEBURGER = MOD_MARKET+19;
	public static final int FRENCH_FRIES        = MOD_MARKET+20;
	public static final int ONION_RINGS         = MOD_MARKET+21;
	public static final int CHICKEN_NUGGETS     = MOD_MARKET+22;
	public static final int MILKSHAKE           = MOD_MARKET+23;
	public static final int ARMY_STEW_KIT       = MOD_MARKET+24;
	public static final int GAMBAS_KIT          = MOD_MARKET+25;
	public static final int CREAM_PASTA_KIT     = MOD_MARKET+26;
	public static final int MALATANG_KIT        = MOD_MARKET+27;
	public static final int STEAK_KIT           = MOD_MARKET+28;

	//12-28: 현대 도시 가게마다 음식 다섯 가지씩 더 (items/modern/ModernFoods)
	private static final int MOD_FOODS        = xy(1, 60);  //64 slots
	public static final int GIMBAP              = MOD_FOODS+0;
	public static final int EGG_SANDWICH        = MOD_FOODS+1;
	public static final int STEAMED_BUN         = MOD_FOODS+2;
	public static final int BAKED_EGGS          = MOD_FOODS+3;
	public static final int ICE_BAR             = MOD_FOODS+4;
	public static final int MATCHA_LATTE        = MOD_FOODS+5;
	public static final int LEMONADE            = MOD_FOODS+6;
	public static final int CHEESECAKE          = MOD_FOODS+7;
	public static final int SCONE               = MOD_FOODS+8;
	public static final int TIRAMISU            = MOD_FOODS+9;
	public static final int FRIED_DUMPLINGS     = MOD_FOODS+10;
	public static final int SEAWEED_ROLLS       = MOD_FOODS+11;
	public static final int SQUID_FRITTERS      = MOD_FOODS+12;
	public static final int RABOKKI             = MOD_FOODS+13;
	public static final int MINI_GIMBAP         = MOD_FOODS+14;
	public static final int CUSTARD_FISHBREAD   = MOD_FOODS+15;
	public static final int WALNUT_CAKES        = MOD_FOODS+16;
	public static final int FLOWER_BREAD        = MOD_FOODS+17;
	public static final int PEANUT_BREAD        = MOD_FOODS+18;
	public static final int SEED_HOTTEOK        = MOD_FOODS+19;
	public static final int RICECAKE_SKEWER     = MOD_FOODS+20;
	public static final int LAMB_SKEWER         = MOD_FOODS+21;
	public static final int BACON_TOMATO_SKEWER = MOD_FOODS+22;
	public static final int SHRIMP_SKEWER       = MOD_FOODS+23;
	public static final int PORK_SKEWER         = MOD_FOODS+24;
	public static final int GRILLED_CORN        = MOD_FOODS+25;
	public static final int BUTTER_POTATOES     = MOD_FOODS+26;
	public static final int GRILLED_RICECAKE    = MOD_FOODS+27;
	public static final int GRILLED_FILEFISH    = MOD_FOODS+28;
	public static final int GINKGO_SKEWER       = MOD_FOODS+29;
	public static final int CARAMEL_POPCORN     = MOD_FOODS+30;
	public static final int BUTTER_SQUID        = MOD_FOODS+31;
	public static final int CHURROS             = MOD_FOODS+32;
	public static final int PRETZEL             = MOD_FOODS+33;
	public static final int SLUSH               = MOD_FOODS+34;
	public static final int SCALLION_CHICKEN    = MOD_FOODS+35;
	public static final int GARLIC_CHICKEN      = MOD_FOODS+36;
	public static final int CHEESE_CHICKEN      = MOD_FOODS+37;
	public static final int CHEESE_BALLS        = MOD_FOODS+38;
	public static final int COLESLAW            = MOD_FOODS+39;
	public static final int KIWI                = MOD_FOODS+40;
	public static final int PINEAPPLE           = MOD_FOODS+41;
	public static final int MANGO               = MOD_FOODS+42;
	public static final int BLUEBERRIES         = MOD_FOODS+43;
	public static final int CHERRIES            = MOD_FOODS+44;
	public static final int TANGHULU            = MOD_FOODS+45;
	public static final int MARSHMALLOWS        = MOD_FOODS+46;
	public static final int JELLY_BEANS         = MOD_FOODS+47;
	public static final int CARAMELS            = MOD_FOODS+48;
	public static final int TRUFFLES            = MOD_FOODS+49;
	public static final int SHRIMP_BURGER       = MOD_FOODS+50;
	public static final int CHICKEN_BURGER      = MOD_FOODS+51;
	public static final int CHEESE_STICKS       = MOD_FOODS+52;
	public static final int APPLE_PIE           = MOD_FOODS+53;
	public static final int SOFT_CONE           = MOD_FOODS+54;
	public static final int NABE_KIT            = MOD_FOODS+55;
	public static final int BIBIMBAP_KIT        = MOD_FOODS+56;
	public static final int SUNDUBU_KIT         = MOD_FOODS+57;
	public static final int PAJEON_KIT          = MOD_FOODS+58;
	public static final int GALBI_KIT           = MOD_FOODS+59;
	public static final int NACHOS            = MOD_ARMOR+9;
	public static final int HOTDOG            = MOD_ARMOR+10;
	public static final int MOVIE_TICKET      = MOD_ARMOR+11;
	static{
		assignItemRect(POPCORN, 13, 16);
		assignItemRect(FRIED_CHICKEN, 16, 15);
		assignItemRect(SPICY_CHICKEN, 16, 15);
		assignItemRect(SOY_CHICKEN, 16, 15);
		assignItemRect(DAKGANGJEONG, 12, 16);
		assignItemRect(PICKLED_RADISH, 16, 13);
		assignItemRect(APPLE, 15, 13);
		assignItemRect(BANANA, 13, 13);
		assignItemRect(STRAWBERRY, 14, 14);
		assignItemRect(GRAPES, 13, 15);
		assignItemRect(WATERMELON, 16, 15);
		assignItemRect(TANGERINE, 15, 14);
		assignItemRect(PEACH, 15, 14);
		assignItemRect(LOLLIPOP, 15, 16);
		assignItemRect(COTTON_CANDY, 14, 16);
		assignItemRect(GUMMY_BEARS, 16, 16);
		assignItemRect(STAR_CANDY, 16, 15);
		assignItemRect(DALGONA, 14, 16);
		assignItemRect(MINT_CANDY, 16, 11);
		assignItemRect(HAMBURGER, 16, 14);
		assignItemRect(DOUBLE_CHEESEBURGER, 16, 16);
		assignItemRect(FRENCH_FRIES, 14, 16);
		assignItemRect(ONION_RINGS, 16, 15);
		assignItemRect(CHICKEN_NUGGETS, 16, 15);
		assignItemRect(MILKSHAKE, 14, 16);
		assignItemRect(ARMY_STEW_KIT, 16, 14);
		assignItemRect(GAMBAS_KIT, 16, 14);
		assignItemRect(CREAM_PASTA_KIT, 16, 14);
		assignItemRect(MALATANG_KIT, 16, 14);
		assignItemRect(STEAK_KIT, 16, 14);
		assignItemRect(GIMBAP, 16, 16);
		assignItemRect(EGG_SANDWICH, 16, 13);
		assignItemRect(STEAMED_BUN, 15, 15);
		assignItemRect(BAKED_EGGS, 15, 15);
		assignItemRect(ICE_BAR, 10, 16);
		assignItemRect(MATCHA_LATTE, 14, 16);
		assignItemRect(LEMONADE, 14, 16);
		assignItemRect(CHEESECAKE, 16, 14);
		assignItemRect(SCONE, 16, 11);
		assignItemRect(TIRAMISU, 16, 13);
		assignItemRect(FRIED_DUMPLINGS, 16, 13);
		assignItemRect(SEAWEED_ROLLS, 16, 13);
		assignItemRect(SQUID_FRITTERS, 16, 16);
		assignItemRect(RABOKKI, 16, 13);
		assignItemRect(MINI_GIMBAP, 16, 13);
		assignItemRect(CUSTARD_FISHBREAD, 16, 13);
		assignItemRect(WALNUT_CAKES, 16, 15);
		assignItemRect(FLOWER_BREAD, 16, 16);
		assignItemRect(PEANUT_BREAD, 16, 14);
		assignItemRect(SEED_HOTTEOK, 15, 16);
		assignItemRect(RICECAKE_SKEWER, 16, 16);
		assignItemRect(LAMB_SKEWER, 16, 16);
		assignItemRect(BACON_TOMATO_SKEWER, 16, 16);
		assignItemRect(SHRIMP_SKEWER, 16, 16);
		assignItemRect(PORK_SKEWER, 16, 16);
		assignItemRect(GRILLED_CORN, 15, 15);
		assignItemRect(BUTTER_POTATOES, 15, 15);
		assignItemRect(GRILLED_RICECAKE, 16, 16);
		assignItemRect(GRILLED_FILEFISH, 16, 15);
		assignItemRect(GINKGO_SKEWER, 16, 13);
		assignItemRect(CARAMEL_POPCORN, 14, 15);
		assignItemRect(BUTTER_SQUID, 12, 16);
		assignItemRect(CHURROS, 16, 15);
		assignItemRect(PRETZEL, 16, 13);
		assignItemRect(SLUSH, 14, 16);
		assignItemRect(SCALLION_CHICKEN, 16, 15);
		assignItemRect(GARLIC_CHICKEN, 16, 14);
		assignItemRect(CHEESE_CHICKEN, 16, 14);
		assignItemRect(CHEESE_BALLS, 16, 15);
		assignItemRect(COLESLAW, 16, 14);
		assignItemRect(KIWI, 16, 14);
		assignItemRect(PINEAPPLE, 11, 16);
		assignItemRect(MANGO, 15, 14);
		assignItemRect(BLUEBERRIES, 16, 14);
		assignItemRect(CHERRIES, 16, 15);
		assignItemRect(TANGHULU, 16, 16);
		assignItemRect(MARSHMALLOWS, 16, 16);
		assignItemRect(JELLY_BEANS, 16, 15);
		assignItemRect(CARAMELS, 16, 13);
		assignItemRect(TRUFFLES, 16, 15);
		assignItemRect(SHRIMP_BURGER, 16, 14);
		assignItemRect(CHICKEN_BURGER, 16, 14);
		assignItemRect(CHEESE_STICKS, 15, 16);
		assignItemRect(APPLE_PIE, 16, 14);
		assignItemRect(SOFT_CONE, 12, 16);
		assignItemRect(NABE_KIT, 16, 14);
		assignItemRect(BIBIMBAP_KIT, 16, 14);
		assignItemRect(SUNDUBU_KIT, 16, 14);
		assignItemRect(PAJEON_KIT, 16, 14);
		assignItemRect(GALBI_KIT, 16, 14);
		assignItemRect(NACHOS, 16, 14);
		assignItemRect(HOTDOG, 16, 9);
		assignItemRect(MOVIE_TICKET, 16, 11);
	}

	//for smaller 8x8 icons that often accompany an item sprite
	public static class Icons {

		private static final int WIDTH = 16;
		public static final int SIZE = 8;

		public static TextureFilm film = new TextureFilm( Assets.Sprites.ITEM_ICONS, SIZE, SIZE );
		//just like with items we assume the custom texture is the same width
		public static TextureFilm custFilm = new TextureFilm( Assets.Sprites.ITEM_ICONS, SIZE, SIZE );

		private static int xy(int x, int y){
			x -= 1; y -= 1;
			return x + WIDTH*y;
		}

		private static void assignIconRect( int item, int width, int height ){
			if (item < CUSTOM_THRESHOLD){
				int x = (item % WIDTH) * SIZE;
				int y = (item / WIDTH) * SIZE;
				film.add(item, x, y, x + width, y + height);
			} else {
				item -= CUSTOM_THRESHOLD;
				int x = (item % WIDTH) * SIZE;
				int y = (item / WIDTH) * SIZE;
				custFilm.add(item, x, y, x + width, y + height);
			}
		}

		public static String getTex(int item){
			if (item < CUSTOM_THRESHOLD){
				return Assets.Sprites.ITEM_ICONS;
			} else {
				return Assets.Custom.ITEM_ICONS_CUSTOM;
			}
		}

		public static RectF getFrame(int item){
			if (item < CUSTOM_THRESHOLD){
				return film.get(item);
			} else {
				return custFilm.get(item-CUSTOM_THRESHOLD);
			}
		}

		private static final int RINGS          =                            xy(1, 1);  //16 slots
		public static final int RING_ACCURACY   = RINGS+0;
		public static final int RING_ARCANA     = RINGS+1;
		public static final int RING_ELEMENTS   = RINGS+2;
		public static final int RING_ENERGY     = RINGS+3;
		public static final int RING_EVASION    = RINGS+4;
		public static final int RING_FORCE      = RINGS+5;
		public static final int RING_FUROR      = RINGS+6;
		public static final int RING_HASTE      = RINGS+7;
		public static final int RING_MIGHT      = RINGS+8;
		public static final int RING_SHARPSHOOT = RINGS+9;
		public static final int RING_TENACITY   = RINGS+10;
		public static final int RING_WEALTH     = RINGS+11;
		public static final int RING_AMBUSH     = RINGS+12;  //모드
		public static final int RING_FOCUS      = RINGS+13;
		static {
			assignIconRect( RING_ACCURACY,      7, 7 );
			assignIconRect( RING_ARCANA,        7, 7 );
			assignIconRect( RING_ELEMENTS,      7, 7 );
			assignIconRect( RING_ENERGY,        7, 5 );
			assignIconRect( RING_EVASION,       7, 7 );
			assignIconRect( RING_FORCE,         5, 6 );
			assignIconRect( RING_FUROR,         7, 6 );
			assignIconRect( RING_HASTE,         6, 6 );
			assignIconRect( RING_MIGHT,         7, 7 );
			assignIconRect( RING_SHARPSHOOT,    7, 7 );
			assignIconRect( RING_TENACITY,      6, 6 );
			assignIconRect( RING_WEALTH,        7, 6 );
			assignIconRect( RING_AMBUSH,        7, 7 );
			assignIconRect( RING_FOCUS,         7, 7 );
		}

		                                                                                //16 free slots

		private static final int SCROLLS        =                            xy(1, 3);  //16 slots
		public static final int SCROLL_UPGRADE  = SCROLLS+0;
		public static final int SCROLL_IDENTIFY = SCROLLS+1;
		public static final int SCROLL_REMCURSE = SCROLLS+2;
		public static final int SCROLL_MIRRORIMG= SCROLLS+3;
		public static final int SCROLL_RECHARGE = SCROLLS+4;
		public static final int SCROLL_TELEPORT = SCROLLS+5;
		public static final int SCROLL_LULLABY  = SCROLLS+6;
		public static final int SCROLL_MAGICMAP = SCROLLS+7;
		public static final int SCROLL_RAGE     = SCROLLS+8;
		public static final int SCROLL_RETRIB   = SCROLLS+9;
		public static final int SCROLL_TERROR   = SCROLLS+10;
		public static final int SCROLL_TRANSMUTE= SCROLLS+11;
		static {
			assignIconRect( SCROLL_UPGRADE,     7, 7 );
			assignIconRect( SCROLL_IDENTIFY,    4, 7 );
			assignIconRect( SCROLL_REMCURSE,    7, 7 );
			assignIconRect( SCROLL_MIRRORIMG,   7, 5 );
			assignIconRect( SCROLL_RECHARGE,    7, 5 );
			assignIconRect( SCROLL_TELEPORT,    7, 7 );
			assignIconRect( SCROLL_LULLABY,     7, 6 );
			assignIconRect( SCROLL_MAGICMAP,    7, 7 );
			assignIconRect( SCROLL_RAGE,        6, 6 );
			assignIconRect( SCROLL_RETRIB,      5, 6 );
			assignIconRect( SCROLL_TERROR,      5, 7 );
			assignIconRect( SCROLL_TRANSMUTE,   7, 7 );
		}

		private static final int EXOTIC_SCROLLS =                            xy(1, 4);  //16 slots
		public static final int SCROLL_ENCHANT  = EXOTIC_SCROLLS+0;
		public static final int SCROLL_DIVINATE = EXOTIC_SCROLLS+1;
		public static final int SCROLL_ANTIMAGIC= EXOTIC_SCROLLS+2;
		public static final int SCROLL_PRISIMG  = EXOTIC_SCROLLS+3;
		public static final int SCROLL_MYSTENRG = EXOTIC_SCROLLS+4;
		public static final int SCROLL_PASSAGE  = EXOTIC_SCROLLS+5;
		public static final int SCROLL_SIREN    = EXOTIC_SCROLLS+6;
		public static final int SCROLL_FORESIGHT= EXOTIC_SCROLLS+7;
		public static final int SCROLL_CHALLENGE= EXOTIC_SCROLLS+8;
		public static final int SCROLL_PSIBLAST = EXOTIC_SCROLLS+9;
		public static final int SCROLL_DREAD    = EXOTIC_SCROLLS+10;
		public static final int SCROLL_METAMORPH= EXOTIC_SCROLLS+11;
		static {
			assignIconRect( SCROLL_ENCHANT,     7, 7 );
			assignIconRect( SCROLL_DIVINATE,    7, 6 );
			assignIconRect( SCROLL_ANTIMAGIC,   7, 7 );
			assignIconRect( SCROLL_PRISIMG,     5, 7 );
			assignIconRect( SCROLL_MYSTENRG,    7, 5 );
			assignIconRect( SCROLL_PASSAGE,     5, 7 );
			assignIconRect( SCROLL_SIREN,       7, 6 );
			assignIconRect( SCROLL_FORESIGHT,   7, 5 );
			assignIconRect( SCROLL_CHALLENGE,   7, 7 );
			assignIconRect( SCROLL_PSIBLAST,    5, 6 );
			assignIconRect( SCROLL_DREAD,       5, 7 );
			assignIconRect( SCROLL_METAMORPH,   7, 7 );
		}

		                                                                                //16 free slots

		private static final int POTIONS        =                            xy(1, 6);  //16 slots
		public static final int POTION_STRENGTH = POTIONS+0;
		public static final int POTION_HEALING  = POTIONS+1;
		public static final int POTION_MINDVIS  = POTIONS+2;
		public static final int POTION_FROST    = POTIONS+3;
		public static final int POTION_LIQFLAME = POTIONS+4;
		public static final int POTION_TOXICGAS = POTIONS+5;
		public static final int POTION_HASTE    = POTIONS+6;
		public static final int POTION_INVIS    = POTIONS+7;
		public static final int POTION_LEVITATE = POTIONS+8;
		public static final int POTION_PARAGAS  = POTIONS+9;
		public static final int POTION_PURITY   = POTIONS+10;
		public static final int POTION_EXP      = POTIONS+11;
		static {
			assignIconRect( POTION_STRENGTH,    7, 7 );
			assignIconRect( POTION_HEALING,     6, 7 );
			assignIconRect( POTION_MINDVIS,     7, 5 );
			assignIconRect( POTION_FROST,       7, 7 );
			assignIconRect( POTION_LIQFLAME,    5, 7 );
			assignIconRect( POTION_TOXICGAS,    7, 7 );
			assignIconRect( POTION_HASTE,       6, 6 );
			assignIconRect( POTION_INVIS,       5, 7 );
			assignIconRect( POTION_LEVITATE,    6, 7 );
			assignIconRect( POTION_PARAGAS,     7, 7 );
			assignIconRect( POTION_PURITY,      5, 7 );
			assignIconRect( POTION_EXP,         7, 7 );
		}

		private static final int EXOTIC_POTIONS =                            xy(1, 7);  //16 slots
		public static final int POTION_MASTERY  = EXOTIC_POTIONS+0;
		public static final int POTION_SHIELDING= EXOTIC_POTIONS+1;
		public static final int POTION_MAGISIGHT= EXOTIC_POTIONS+2;
		public static final int POTION_SNAPFREEZ= EXOTIC_POTIONS+3;
		public static final int POTION_DRGBREATH= EXOTIC_POTIONS+4;
		public static final int POTION_CORROGAS = EXOTIC_POTIONS+5;
		public static final int POTION_STAMINA  = EXOTIC_POTIONS+6;
		public static final int POTION_SHROUDFOG= EXOTIC_POTIONS+7;
		public static final int POTION_STRMCLOUD= EXOTIC_POTIONS+8;
		public static final int POTION_EARTHARMR= EXOTIC_POTIONS+9;
		public static final int POTION_CLEANSE  = EXOTIC_POTIONS+10;
		public static final int POTION_DIVINE   = EXOTIC_POTIONS+11;
		static {
			assignIconRect( POTION_MASTERY,     7, 7 );
			assignIconRect( POTION_SHIELDING,   6, 6 );
			assignIconRect( POTION_MAGISIGHT,   7, 5 );
			assignIconRect( POTION_SNAPFREEZ,   7, 7 );
			assignIconRect( POTION_DRGBREATH,   7, 7 );
			assignIconRect( POTION_CORROGAS,    7, 7 );
			assignIconRect( POTION_STAMINA,     6, 6 );
			assignIconRect( POTION_SHROUDFOG,   7, 7 );
			assignIconRect( POTION_STRMCLOUD,   7, 7 );
			assignIconRect( POTION_EARTHARMR,   6, 6 );
			assignIconRect( POTION_CLEANSE,     7, 7 );
			assignIconRect( POTION_DIVINE,      7, 7 );
		}

		                                                                                //16 free slots

		//모드: 숲의 완드 정령 아이콘 (ForestWand.Spirit 순서, 16개는 5줄, 나머지는 8줄)
		private static final int SPIRITS        =                            xy(1, 5);  //16 slots
		private static final int SPIRITS2       =                            xy(1, 8);  //16 slots
		public static int spirit( int ordinal ){
			return ordinal < 16 ? SPIRITS + ordinal : SPIRITS2 + (ordinal - 16);
		}
		static {
			for (int i = 0; i < 32; i++) assignIconRect( spirit( i ), 8, 8 );
		}

		/***********************
		 * Just as with Item sprites, new icons can be added here using CUSTOM_THRESHOLD as a new start value
		 ***********************/



	}

}
