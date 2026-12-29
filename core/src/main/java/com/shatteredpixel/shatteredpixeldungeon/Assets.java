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

package com.shatteredpixel.shatteredpixeldungeon;

public class Assets {

	public static class Effects {
		public static final String LIBRARY_SHELF = "effects/library_shelf.png";   //모드: 미끄러지는 서가 한 칸
		public static final String DRAGON_FX = "effects/dragon_fx.png";
		//영혼의 마법궁
		public static final String STILL_SAND     = "effects/still_sand.png";        //모드: 모래시계 '멈춘 자리' 48x48 여섯 장 (tools/art-src/collector/omens.py)
		public static final String VIOLET_RING    = "effects/violet_ring.png";       //모드: 소환사 갑옷 능력 (tools/art-src/saved_fx/arcane_big_ring 1판)
		public static final String DIMENSION_GATE = "effects/dimension_gate.png";    //모드: 이차원의 문 (tools/art-src/summoner/gate.py)
		public static final String ARCANE_HIT = "effects/arcane_hit.png";
		public static final String ARCANE_CRIT = "effects/arcane_crit.png";
		public static final String ARCANE_SHOT = "effects/arcane_shot.png";
		public static final String BOW_HITS = "effects/bow_hits.png";       //원래 영혼의 활의 명중과 동양풍 무기의 가는 찌르기
		//모드: 사냥꾼의 전직 활 셋 (tools/art-src/thrower/bow_fx.py)
		public static final String TIME_CIRCLE     = "effects/time_circle.png";
		public static final String BOW_SHOT        = "effects/bow/shot.png";
		public static final String BOW_BITS        = "effects/bow/bits.png";
		public static final String BOW_SNIPER      = "effects/bow/sniper_hit.png";
		public static final String BOW_SNIPER_CRIT = "effects/bow/sniper_crit.png";
		public static final String BOW_SNIPER_RING = "effects/bow/sniper_ring.png";
		public static final String BOW_WARDEN      = "effects/bow/warden_hit.png";
		public static final String BOW_THROWER     = "effects/bow/thrower_hit.png";
		public static final String BOW_THROWER_AIM = "effects/bow/thrower_aim.png";
		//모드: 검투사의 연계 기술 (tools/art-src/gladiator/fx.py)
		public static final String GLAD_CLOBBER = "effects/gladiator/clobber.png";
		public static final String GLAD_GUARD   = "effects/gladiator/guard.png";
		public static final String GLAD_RIPOSTE = "effects/gladiator/riposte.png";
		public static final String GLAD_FURY    = "effects/gladiator/fury.png";
		public static final String GLAD_SLAM    = "effects/gladiator/slam.png";
		public static final String GLAD_CRUSH   = "effects/gladiator/crush.png";
		public static final String ARMS_FX      = "effects/arms_fx.png"; //모드: 동양풍 무기·합성 장비의 타격 이펙트 (tools/art-src/eastern/fx.py)
		public static final String DRAGON_FLAME = "effects/dragon_flame.png";   //모드: 고룡의 불길 혀
		public static final String DRAGON_SWIPE = "effects/dragon_swipe.png";   //모드: 고룡의 할퀴기·꼬리 휩쓸기
		public static final String EFFECTS      = "effects/effects.png";
		public static final String FIREBALL     = "effects/fireball.png";
		public static final String SPECKS       = "effects/specks.png";
		public static final String SPELL_ICONS  = "effects/spell_icons.png";
		public static final String TEXT_ICONS   = "effects/text_icons.png";
		public static final String RIFT_SLASH   = "effects/rift_slash.png";
		public static final String SWORD_SLASH  = "effects/sword_slash.png";
		public static final String AURORA_SLASH = "effects/aurora_slash.png";   //모드: 에테르 기사의 오로라 참격
	}

	public static class Environment {
		public static final String TERRAIN_FEATURES = "environment/terrain_features.png";
		public static final String RAISED_TERRAIN = "environment/raised_terrain.png";

		public static final String VISUAL_GRID          = "environment/visual_grid.png";
		public static final String WALL_BLOCKING        = "environment/wall_blocking.png";
		public static final String OCCLUSION_SHADOWS    = "environment/occlusion_shadows.png";

		public static final String TILES_SEWERS = "environment/tiles_sewers.png";
		public static final String TILES_PRISON = "environment/tiles_prison.png";
		public static final String TILES_CAVES  = "environment/tiles_caves.png";
		public static final String TILES_CITY   = "environment/tiles_city.png";
		public static final String TILES_SANCTUARY = "environment/tiles_sanctuary.png";
		//모드: 왕도 (뒤집힌 던전의 지상)
		public static final String TILES_CITADEL       = "environment/tiles_citadel.png";
		public static final String CITADEL_STREET_LOW  = "environment/custom_tiles/citadel_street_low.png";
		public static final String CITADEL_STREET_HIGH = "environment/custom_tiles/citadel_street_high.png";
		public static final String CITADEL_SQUARE_LOW  = "environment/custom_tiles/citadel_square_low.png";
		public static final String CITADEL_SQUARE_HIGH = "environment/custom_tiles/citadel_square_high.png";
		public static final String WATER_SANCTUARY = "environment/water_sanctuary.png";
		public static final String SANCTUARY_RUNE  = "environment/custom_tiles/sanctuary_rune.png";
		public static final String SANCTUARY_GATE  = "environment/custom_tiles/sanctuary_gate.png";
		public static final String TILES_MODERN = "environment/tiles_modern.png";
		//모드: 갈림길 루트 - 놀 제국
		public static final String TILES_GNOLL_EMPIRE = "environment/tiles_gnoll_empire.png";
		public static final String GNOLL_ARENA        = "environment/custom_tiles/gnoll_arena.png";  //놀 대족장 투기장 장식
		//흡혈귀의 성: 11~12층 지하 묘지, 13~15층 성의 홀, 핏물 웅덩이
		public static final String TILES_VAMPIRE_CRYPT  = "environment/tiles_vampire_crypt.png";
		public static final String TILES_VAMPIRE_CASTLE = "environment/tiles_vampire_castle.png";
		public static final String WATER_BLOOD          = "environment/water_blood.png";
		//모드: 갈림길 테마 수정 광맥
		public static final String TILES_CRYSTAL_VEIN   = "environment/tiles_crystal_vein.png";
		public static final String TILES_HALLS  = "environment/tiles_halls.png";
		//모드: 지옥 갈림길 '고룡의 둥지' (흰 대리석·금)
		public static final String TILES_DRAGON_NEST = "environment/tiles_dragon_nest.png";
		public static final String WATER_DRAGON_NEST = "environment/water_dragon_nest.png";
		public static final String DRAGON_NEST_OVERLAY = "environment/custom_tiles/dragon_nest.png";
		//모드: 거대한 도서관
		public static final String TILES_LIBRARY = "environment/tiles_library.png";
		public static final String WATER_LIBRARY = "environment/water_library.png";
		public static final String CARPET_LIBRARY = "environment/custom_tiles/carpet_library.png";
		public static final String LIBRARY_PROPS = "environment/custom_tiles/library_props.png";
		//모드: 25층 고룡 보스 방 횃불 (벽 횃불·용암 화로 기둥, 꺼짐/켜짐)
		public static final String RIFT_FENCE   = "environment/custom_tiles/rift_fence.png";
		public static final String DRAGON_TORCH = "environment/custom_tiles/dragon_torch.png";

		public static final String TILES_CAVES_CRYSTAL  = "environment/tiles_caves_crystal.png";
		public static final String TILES_CAVES_GNOLL    = "environment/tiles_caves_gnoll.png";

		public static final String WATER_SEWERS = "environment/water0.png";
		public static final String WATER_PRISON = "environment/water1.png";
		public static final String WATER_CAVES  = "environment/water2.png";
		public static final String WATER_CITY   = "environment/water3.png";
		public static final String WATER_MODERN = "environment/water_modern.png";
		public static final String WATER_HALLS  = "environment/water4.png";

		public static final String CARPET           = "environment/custom_tiles/carpet.png";
		public static final String RAT_KING_ROOM    = "environment/custom_tiles/rat_king_room.png";
		public static final String WEAK_FLOOR       = "environment/custom_tiles/weak_floor.png";
		public static final String SEWER_BOSS       = "environment/custom_tiles/sewer_boss.png";
		public static final String PRISON_QUEST     = "environment/custom_tiles/prison_quest.png";
		public static final String PRISON_EXIT      = "environment/custom_tiles/prison_exit.png";
		public static final String CAVES_QUEST      = "environment/custom_tiles/caves_quest.png";
		public static final String CAVES_BOSS       = "environment/custom_tiles/caves_boss.png";
		public static final String CITY_QUEST       = "environment/custom_tiles/city_quest.png";
		public static final String MODERN_ROAD      = "environment/custom_tiles/modern_road.png";
		public static final String DIMENSION_RIFT  = "environment/custom_tiles/dimension_rift.png";
		//모드: 26~29층 깨어진 이차원 (원작 지역 타일에 보랏빛·반투명 진파랑 균열)
		public static final String DIMENSION_CRACKS = "environment/custom_tiles/dimension_cracks.png";
		public static final String TILES_DIM_SEWERS = "environment/tiles_dim_sewers.png";
		public static final String TILES_DIM_PRISON = "environment/tiles_dim_prison.png";
		public static final String TILES_DIM_CAVES  = "environment/tiles_dim_caves.png";
		public static final String TILES_DIM_CITY   = "environment/tiles_dim_city.png";
		public static final String WATER_DIM_SEWERS = "environment/water_dim_sewers.png";
		public static final String WATER_DIM_PRISON = "environment/water_dim_prison.png";
		public static final String WATER_DIM_CAVES  = "environment/water_dim_caves.png";
		public static final String WATER_DIM_CITY   = "environment/water_dim_city.png";
		public static final String MODERN_GROUND   = "environment/custom_tiles/modern_ground.png";
		public static final String MODERN_CITY     = "environment/custom_tiles/modern_city.png";
		public static final String MODERN_CITY_TOP = "environment/custom_tiles/modern_city_top.png";
		public static final String MODERN_FLOORS  = "environment/custom_tiles/modern_floors.png";
		public static final String MODERN_PARKING = "environment/custom_tiles/modern_parking.png";
		public static final String MODERN_PROPS     = "environment/custom_tiles/modern_props.png";
		public static final String CITY_BOSS        = "environment/custom_tiles/city_boss.png";
		public static final String HALLS_SP         = "environment/custom_tiles/halls_special.png";
	}
	
	//TODO include other font assets here? Some are platform specific though...
	public static class Fonts {
		public static final String PIXELFONT= "fonts/pixel_font.png";
	}

	public static class Interfaces {
		public static final String EXCALIBUR_SEAL = "interfaces/excalibur_seal.png";
		public static final String GACHA = "interfaces/gacha.png";
		public static final String FORESIGHT = "interfaces/foresight.png"; //모드: 예지의 부적 표식 9x9 두 장 — 맞음·빗나감 (tools/art-src/collector/omens.py)
		public static final String POKER = "interfaces/poker.png";         //모드: 쇼다운의 카드 (tools/art-src/poker/poker_px.py)
		public static final String COIN = "interfaces/coin.png";           //모드: 운명의 동전 44x44 16장 (앞면 태양 → 뒷면 달 → 앞면, tools/art-src/coin/coin_px.py)
		public static final String CASINO_UI = "interfaces/casino_ui.png"; //전구 빛무리·카지노 단추·결과 띠·펠트 판·그림자·작은 동전 (슬롯머신 창도 씀)
		public static final String SLOTS = "interfaces/slots.png";
		public static final String SLOT_MACHINE = "interfaces/slot_machine.png";   //모드: 슬롯머신 몸체·레버 3장 (사용자 GPT 그림을 도트로, tools/art-src/platinum/slot_machine.py)
		public static final String PLATINUM_SHOP = "interfaces/platinum_shop.png";     //모드: 플래티넘 라운지 창 나인패치
		public static final String PLATINUM_KEEPER = "interfaces/platinum_keeper.png"; //모드: 플래티넘 라운지 주인 (GPT 그림, 1/2로 그림)                   //모드: 하이 롤러 슬롯머신 릴 그림
		public static final String PLATINUM_LOUNGE = "interfaces/platinum_lounge.png"; //모드: 플래티넘 라운지 머리 판 배경(라운지 벽)
		public static final String DRAGON_HP = "interfaces/dragon_hp.png";   //모드: 붉은 고룡 전용 보스 체력바
		public static final String MASTER_UI = "interfaces/master_ui.png";     //모드: 어나더 마스터의 비단 창 틀·금실 수놓기
		public static final String MASTER_SILK = "interfaces/master_silk.png"; //모드: 마스터 창 안쪽 비단 무늬 (이어 깔림)
		public static final String TOOLBAR_MASTER = "interfaces/toolbar_master.png"; //모드: 마스터의 퀵슬롯 핫바 (비단 빛깔)   //모드: 운명의 딜러의 뽑기 창 (배너·카드·별)
		public static final String ARCS_BG  = "interfaces/arcs1.png";
		public static final String ARCS_FG  = "interfaces/arcs2.png";

		public static final String BANNERS  = "interfaces/banners.png";
		public static final String BADGES   = "interfaces/badges.png";
		public static final String LOCKED   = "interfaces/locked_badge.png";

		public static final String CHROME   = "interfaces/chrome.png";
		public static final String ICONS    = "interfaces/icons.png";
		public static final String STATUS   = "interfaces/status_pane.png";
		public static final String MANA_BAR = "interfaces/mana_bar.png";   //모드: 마도사의 마나 바 (tools/art-src/another/mana_bar.py)
		public static final String MENU     = "interfaces/menu_pane.png";
		public static final String MENU_BTN = "interfaces/menu_button.png";
		public static final String TOOLBAR  = "interfaces/toolbar.png";
		public static final String SHADOW   = "interfaces/shadow.png";
		public static final String BOSSHP   = "interfaces/boss_hp.png";

		public static final String SURFACE  = "interfaces/surface.png";

		public static final String BUFFS_SMALL      = "interfaces/buffs.png";
		public static final String BUFFS_LARGE      = "interfaces/large_buffs.png";

		public static final String TALENT_ICONS     = "interfaces/talent_icons.png";
		public static final String TALENT_BUTTON    = "interfaces/talent_button.png";

		public static final String HERO_ICONS       = "interfaces/hero_icons.png";
		public static final String MAGE_SPELLS      = "interfaces/mage_spells.png";   //모드: 마도사의 마법 아이콘

		public static final String RADIAL_MENU      = "interfaces/radial_menu.png";

		public static final String CHANGE_ICONS    = "interfaces/change_icons.png";
	}

	//these points to resource bundles, not raw asset files
	public static class Messages {
		public static final String ACTORS   = "messages/actors/actors";
		public static final String ITEMS    = "messages/items/items";
		public static final String JOURNAL  = "messages/journal/journal";
		public static final String LEVELS   = "messages/levels/levels";
		public static final String MISC     = "messages/misc/misc";
		public static final String PLANTS   = "messages/plants/plants";
		public static final String SCENES   = "messages/scenes/scenes";
		public static final String UI       = "messages/ui/ui";
		public static final String WINDOWS  = "messages/windows/windows";
	}

	public static class Music {
		public static final String THEME_1              = "music/theme_1.ogg";
		public static final String THEME_2              = "music/theme_2.ogg";
		public static final String THEME_FINALE         = "music/theme_finale.ogg";

		public static final String SEWERS_1             = "music/sewers_1.ogg";
		public static final String SEWERS_2             = "music/sewers_2.ogg";
		public static final String SEWERS_3             = "music/sewers_3.ogg";
		public static final String SEWERS_TENSE         = "music/sewers_tense.ogg";
		public static final String SEWERS_BOSS          = "music/sewers_boss.ogg";

		public static final String PRISON_1             = "music/prison_1.ogg";
		public static final String PRISON_2             = "music/prison_2.ogg";
		public static final String PRISON_3             = "music/prison_3.ogg";
		public static final String PRISON_TENSE         = "music/prison_tense.ogg";
		public static final String PRISON_BOSS          = "music/prison_boss.ogg";

		public static final String CAVES_1              = "music/caves_1.ogg";
		public static final String CAVES_2              = "music/caves_2.ogg";
		public static final String CAVES_3              = "music/caves_3.ogg";
		public static final String CAVES_TENSE          = "music/caves_tense.ogg";
		public static final String CAVES_BOSS           = "music/caves_boss.ogg";
		public static final String CAVES_BOSS_FINALE    = "music/caves_boss_finale.ogg";

		public static final String CITY_1               = "music/city_1.ogg";
		public static final String CITY_2               = "music/city_2.ogg";
		public static final String CITY_3               = "music/city_3.ogg";
		public static final String CITY_TENSE           = "music/city_tense.ogg";
		public static final String CITY_BOSS            = "music/city_boss.ogg";
		public static final String CITY_BOSS_FINALE     = "music/city_boss_finale.ogg";

		public static final String HALLS_1              = "music/halls_1.ogg";
		public static final String HALLS_2              = "music/halls_2.ogg";
		public static final String HALLS_3              = "music/halls_3.ogg";
		public static final String HALLS_TENSE          = "music/halls_tense.ogg";
		public static final String HALLS_BOSS           = "music/halls_boss.ogg";
		public static final String HALLS_BOSS_FINALE    = "music/halls_boss_finale.ogg";
	}

	public static class Sounds {
		public static final String CLICK    = "sounds/click.mp3";
		public static final String BADGE    = "sounds/badge.mp3";
		public static final String GOLD     = "sounds/gold.mp3";

		public static final String OPEN     = "sounds/door_open.mp3";
		public static final String UNLOCK   = "sounds/unlock.mp3";
		public static final String ITEM     = "sounds/item.mp3";
		public static final String DEWDROP  = "sounds/dewdrop.mp3";
		public static final String STEP     = "sounds/step.mp3";
		public static final String WATER    = "sounds/water.mp3";
		public static final String GRASS    = "sounds/grass.mp3";
		public static final String TRAMPLE  = "sounds/trample.mp3";
		public static final String STURDY   = "sounds/sturdy.mp3";

		public static final String HIT              = "sounds/hit.mp3";
		public static final String MISS             = "sounds/miss.mp3";
		public static final String HIT_SLASH        = "sounds/hit_slash.mp3";
		public static final String HIT_STAB         = "sounds/hit_stab.mp3";
		public static final String HIT_CRUSH        = "sounds/hit_crush.mp3";
		public static final String HIT_MAGIC        = "sounds/hit_magic.mp3";
		public static final String HIT_STRONG       = "sounds/hit_strong.mp3";
		public static final String HIT_PARRY        = "sounds/hit_parry.mp3";
		public static final String HIT_ARROW        = "sounds/hit_arrow.mp3";
		public static final String ATK_SPIRITBOW    = "sounds/atk_spiritbow.mp3";
		public static final String ATK_CROSSBOW     = "sounds/atk_crossbow.mp3";
		public static final String HEALTH_WARN      = "sounds/health_warn.mp3";
		public static final String HEALTH_CRITICAL  = "sounds/health_critical.mp3";

		public static final String DESCEND  = "sounds/descend.mp3";
		public static final String EAT      = "sounds/eat.mp3";
		public static final String READ     = "sounds/read.mp3";
		public static final String LULLABY  = "sounds/lullaby.mp3";
		public static final String DRINK    = "sounds/drink.mp3";
		public static final String SHATTER  = "sounds/shatter.mp3";
		public static final String ZAP      = "sounds/zap.mp3";
		public static final String LIGHTNING= "sounds/lightning.mp3";
		public static final String LEVELUP  = "sounds/levelup.mp3";
		public static final String DEATH    = "sounds/death.mp3";
		public static final String CHALLENGE= "sounds/challenge.mp3";
		public static final String CURSED   = "sounds/cursed.mp3";
		public static final String TRAP     = "sounds/trap.mp3";
		public static final String EVOKE    = "sounds/evoke.mp3";
		public static final String TOMB     = "sounds/tomb.mp3";
		public static final String ALERT    = "sounds/alert.mp3";
		public static final String MELD     = "sounds/meld.mp3";
		public static final String BOSS     = "sounds/boss.mp3";
		public static final String BLAST    = "sounds/blast.mp3";
		public static final String PLANT    = "sounds/plant.mp3";
		public static final String RAY      = "sounds/ray.mp3";
		public static final String BEACON   = "sounds/beacon.mp3";
		public static final String TELEPORT = "sounds/teleport.mp3";
		public static final String CHARMS   = "sounds/charms.mp3";
		public static final String MASTERY  = "sounds/mastery.mp3";
		public static final String PUFF     = "sounds/puff.mp3";
		public static final String ROCKS    = "sounds/rocks.mp3";
		public static final String BURNING  = "sounds/burning.mp3";
		public static final String FALLING  = "sounds/falling.mp3";
		public static final String GHOST    = "sounds/ghost.mp3";
		public static final String SECRET   = "sounds/secret.mp3";
		public static final String BONES    = "sounds/bones.mp3";
		public static final String BEE      = "sounds/bee.mp3";
		public static final String DEGRADE  = "sounds/degrade.mp3";
		public static final String MIMIC    = "sounds/mimic.mp3";
		public static final String DEBUFF   = "sounds/debuff.mp3";
		public static final String CHARGEUP = "sounds/chargeup.mp3";
		public static final String GAS      = "sounds/gas.mp3";
		public static final String CHAINS   = "sounds/chains.mp3";
		public static final String SCAN     = "sounds/scan.mp3";
		public static final String SHEEP    = "sounds/sheep.mp3";
		public static final String MINE    = "sounds/mine.mp3";

		public static final String[] all = new String[]{
				CLICK, BADGE, GOLD,

				OPEN, UNLOCK, ITEM, DEWDROP, STEP, WATER, GRASS, TRAMPLE, STURDY,

				HIT, MISS, HIT_SLASH, HIT_STAB, HIT_CRUSH, HIT_MAGIC, HIT_STRONG, HIT_PARRY,
				HIT_ARROW, ATK_SPIRITBOW, ATK_CROSSBOW, HEALTH_WARN, HEALTH_CRITICAL,

				DESCEND, EAT, READ, LULLABY, DRINK, SHATTER, ZAP, LIGHTNING, LEVELUP, DEATH,
				CHALLENGE, CURSED, TRAP, EVOKE, TOMB, ALERT, MELD, BOSS, BLAST, PLANT, RAY, BEACON,
				TELEPORT, CHARMS, MASTERY, PUFF, ROCKS, BURNING, FALLING, GHOST, SECRET, BONES,
				BEE, DEGRADE, MIMIC, DEBUFF, CHARGEUP, GAS, CHAINS, SCAN, SHEEP, MINE
		};
	}

	public static class Splashes {
		public static final String WARRIOR  = "splashes/warrior.jpg";
		public static final String MAGE     = "splashes/mage.jpg";
		//모드: 기사단장 = 도트판 (tools/art-src/another/knight_splash.py) · 마도사 = 사용자가 뽑은 그림을 원작 느낌으로 손봄 (tools/art-src/another/splash_paint/paint.py)
		public static final String WARRIOR_KNIGHT = "splashes/knight_commander.png";
		public static final String MAGE_MAGUS     = "splashes/magus.png";
		public static final String ROGUE    = "splashes/rogue.jpg";
		public static final String HUNTRESS = "splashes/huntress.jpg";
		public static final String DUELIST  = "splashes/duelist.jpg";
		public static final String CLERIC   = "splashes/cleric.jpg";
		public static final String TESTER   = "splashes/tester.jpg";
		public static final String COLLECTOR = "splashes/collector.png";
		public static final String VAMPIRE  = "splashes/vampire.png";
		public static final String ELEMENTALIST = "splashes/elementalist.png";
		public static final String MAGIC_KNIGHT = "splashes/magic_knight.png";
		public static final String TAMER = "splashes/tamer.png";
		public static final String GAMBLER = "splashes/gambler.png";
		public static final String GAMBLER_MASTER = "splashes/gambler_master.png";
		public static final String TAMER_SUMMONER = "splashes/summoner_robe.png";

		public static final String SEWERS   = "splashes/sewers.jpg";
		public static final String PRISON   = "splashes/prison.jpg";
		public static final String CAVES    = "splashes/caves.jpg";
		public static final String CITY     = "splashes/city.jpg";
		public static final String HALLS    = "splashes/halls.jpg";

		public static class Title {
			public static final String ARCHS         = "splashes/title/archs.png";
			public static final String BACK_CLUSTERS = "splashes/title/back_clusters.png";
			public static final String MID_MIXED     = "splashes/title/mid_mixed.png";
			public static final String FRONT_SMALL   = "splashes/title/front_small.png";
		}
	}

	public static class Sprites {
		public static final String ITEMS        = "sprites/items.png";
		//모드: 32x32로 그린 실험용 아이템 그림
		public static final String ITEMS_HD     = "sprites/items_hd.png";
		public static final String ITEMS_FOOD   = "sprites/items_food.png";    //모드: 현대 도시 음식·편의점 상품
		public static final String ITEMS_GILT = "sprites/items_gilt.png";   //모드: 액체 황금으로 도금한 유물
		public static final String ITEMS_CRAFT  = "sprites/items_craft.png";   //모드: 막대 장인이 조립한 마법 막대
		public static final String SANCTUARY_GOLEMS   = "sprites/sanctuary_golems.png";
		public static final String SANCTUARY_COLOSSUS = "sprites/sanctuary_colossus.png";
		public static final String YOG_FRAGMENT = "sprites/yog_fragment.png";
		public static final String YOG_HUMAN    = "sprites/yog_human.png";
		//모드: 놀 제국 몹과 장치(북·우리·바리케이드·깃발), 놀 대족장
		public static final String GNOLL_EMPIRE       = "sprites/gnoll_empire.png";
		public static final String GNOLL_EMPIRE_PROPS = "sprites/gnoll_empire_props.png";
		public static final String GNOLL_WARLORD      = "sprites/gnoll_warlord.png";
		public static final String WAR_BANNER         = "sprites/war_banner.png";
		//흡혈귀의 성 몹·장치
		public static final String VC_GHOUL_GNOLL     = "sprites/vc_ghoul_gnoll.png";
		public static final String VC_BLOOD_PRIEST    = "sprites/vc_blood_priest.png";
		public static final String VC_BLOOD_SPIDER    = "sprites/vc_blood_spider.png";
		//모드: 수정 광맥 몹 (원작 동굴 몹이 수정에 잠식된 그림)
		public static final String CV_BAT        = "sprites/cv_bat.png";
		public static final String CV_BRUTE      = "sprites/cv_brute.png";
		public static final String CV_SHAMAN     = "sprites/cv_shaman.png";
		public static final String CV_SPINNER    = "sprites/cv_spinner.png";
		public static final String CV_DM200      = "sprites/cv_dm200.png";
		public static final String CV_DM300      = "sprites/cv_dm300boss.png";
		public static final String VC_CASTLE_KNIGHT   = "sprites/vc_castle_knight.png";
		//모드: 왕도의 기사단과 직업별 보스
		public static final String CITADEL_KNIGHTS    = "sprites/citadel_knights.png";
		public static final String CITADEL_SWORDSMAN  = "sprites/citadel_swordsman.png";
		public static final String CITADEL_COMMANDER  = "sprites/citadel_commander.png";
		public static final String CITADEL_CHAMPIONS  = "sprites/citadel_champions.png";
		public static final String CITADEL_WYVERN     = "sprites/citadel_wyvern.png";
		public static final String CITADEL_ORB        = "sprites/citadel_orb.png";
		public static final String VC_VAMPIRE_BRIDE   = "sprites/vc_vampire_bride.png";
		public static final String VC_BLOOD_THRALL    = "sprites/vc_blood_thrall.png";
		public static final String VC_VAMPIRE_LORD    = "sprites/vc_vampire_lord.png";
		public static final String VC_PROPS           = "sprites/vc_props.png";
		public static final String VC_WINDOW_HD       = "sprites/vc_window_hd.png";
		//모드: 현대 세계 가게 화면, 자판기 화면 그림
		public static final String MODERN_UI    = "sprites/modern_ui.png";
		public static final String VENDING_UI   = "sprites/vending_ui.png";
		public static final String ITEM_ICONS   = "sprites/item_icons.png";

		public static final String WARRIOR  = "sprites/warrior.png";
		public static final String MAGE     = "sprites/mage.png";
		//모드: 기사단장·마도사 = 원작 전사·마법사 도트를 고쳐 찍음 (tools/art-src/another/knight_px.py·magus_px.py) · 갇힌 대마법사는 임시 그림 (temp_heroes.py)
		public static final String WARRIOR_KNIGHT = "sprites/knight_commander.png";
		public static final String MAGE_MAGUS     = "sprites/magus.png";
		public static final String ARCHMAGE       = "sprites/archmage.png";
		public static final String ROGUE    = "sprites/rogue.png";
		public static final String HUNTRESS = "sprites/huntress.png";
		public static final String DUELIST  = "sprites/duelist.png";
		public static final String CLERIC   = "sprites/cleric.png";
		public static final String TESTER   = "sprites/tester.png";
		public static final String COLLECTOR = "sprites/collector.png";
		public static final String VAMPIRE   = "sprites/vampire_hd.png";
		public static final String ELEMENTALIST = "sprites/elementalist_hd.png";
		public static final String MAGIC_KNIGHT = "sprites/magic_knight_hd.png";
		public static final String TAMER = "sprites/tamer_px.png";
		public static final String GAMBLER = "sprites/gambler_hd.png";
		public static final String FACE_CARD = "sprites/face_card.png";   //모드: 야바위의 엎어 둔 카드
		public static final String GAMBLER_MASTER = "sprites/gambler_master_hd.png";
		public static final String TAMER_SUMMONER = "sprites/summoner_px.png";
		public static final String AVATARS  = "sprites/avatars.png";
		public static final String PET      = "sprites/pet.png";
		public static final String AMULET   = "sprites/amulet.png";

		public static final String RAT      = "sprites/rat.png";
		public static final String BRUTE    = "sprites/brute.png";
		public static final String SPINNER  = "sprites/spinner.png";
		public static final String DM300    = "sprites/dm300.png";
		public static final String WRAITH   = "sprites/wraith.png";
		public static final String UNDEAD   = "sprites/undead.png";
		public static final String KING     = "sprites/king.png";
		public static final String PIRANHA  = "sprites/piranha.png";
		public static final String EYE      = "sprites/eye.png";
		public static final String GNOLL    = "sprites/gnoll.png";
		public static final String CRAB     = "sprites/crab.png";
		public static final String GOO      = "sprites/goo.png";
		public static final String SWARM    = "sprites/swarm.png";
		public static final String SKELETON = "sprites/skeleton.png";
		public static final String SHAMAN   = "sprites/shaman.png";
		public static final String THIEF    = "sprites/thief.png";
		public static final String TENGU    = "sprites/tengu.png";
		public static final String SHEEP    = "sprites/sheep.png";
		public static final String KEEPER   = "sprites/shopkeeper.png";
		public static final String SOMETHING = "sprites/something.png";   //모드: 수수께끼의 무언가 (검은 혼돈 정령)
		public static final String CLERK    = "sprites/clerk.png";
		public static final String CLERKS   = "sprites/clerks.png";
		public static final String BAT      = "sprites/bat.png";
		public static final String ELEMENTAL= "sprites/elemental.png";
		public static final String MONK     = "sprites/monk.png";
		public static final String WARLOCK  = "sprites/warlock.png";
		public static final String GOLEM    = "sprites/golem.png";
		public static final String STONE_GIANT = "sprites/stone_giant.png";   //모드: 대지학파의 바위 거인
		public static final String STATUE   = "sprites/statue.png";
		public static final String SUCCUBUS = "sprites/succubus.png";
		public static final String SCORPIO  = "sprites/scorpio.png";
		public static final String FISTS    = "sprites/yog_fists.png";
		public static final String YOG      = "sprites/yog.png";
		public static final String LARVA    = "sprites/larva.png";
		public static final String GHOST    = "sprites/ghost.png";
		public static final String ROSE_SPIRIT = "sprites/rose_spirit.png";
		public static final String MAKER    = "sprites/wandmaker.png";
		public static final String TROLL    = "sprites/blacksmith.png";
		public static final String IMP      = "sprites/imp.png";
		public static final String RATKING  = "sprites/ratking.png";
		public static final String BEE      = "sprites/bee.png";
		public static final String MIMIC    = "sprites/mimic.png";
		public static final String ROT_LASH = "sprites/rot_lasher.png";
		public static final String ROT_HEART= "sprites/rot_heart.png";
		public static final String GUARD    = "sprites/guard.png";
		public static final String WARDS    = "sprites/wards.png";
		public static final String GUARDIAN = "sprites/guardian.png";
		public static final String CORE_GUARDIAN = "sprites/core_guardian.png";   //대지의 핵을 품은 막대
		public static final String SLIME    = "sprites/slime.png";
		public static final String SNAKE    = "sprites/snake.png";
		public static final String NECRO    = "sprites/necromancer.png";
		public static final String GHOUL    = "sprites/ghoul.png";
		public static final String RIPPER   = "sprites/ripper.png";
		//모드: 고룡의 둥지 몹
		public static final String DN_PRIESTESS  = "sprites/dn_priestess.png";
		public static final String DN_WYVERN     = "sprites/dn_wyvern.png";
		public static final String DN_HUNTER     = "sprites/dn_hunter.png";
		public static final String DN_WHELP      = "sprites/dn_whelp.png";
		public static final String DN_BONE_DRAGON= "sprites/dn_bone_dragon.png";
		public static final String DRAGON_BOSS = "sprites/dragon_boss.png";
		public static final String DN_BONE_TAIL  = "sprites/dn_bone_tail.png";
		public static final String DN_EGG_NEST   = "sprites/dn_egg_nest.png";
		//모드: 거대한 도서관의 몹과 보스
		public static final String LIB_KEEPER    = "sprites/lib_keeper.png";
		public static final String LIB_LIBRARIAN = "sprites/lib_librarian.png";
		public static final String LIB_GRIMOIRE  = "sprites/lib_grimoire.png";
		public static final String LIB_SCRIBE    = "sprites/lib_scribe.png";
		public static final String LIB_WORM      = "sprites/lib_worm.png";
		public static final String LIB_NEST      = "sprites/lib_nest.png";
		public static final String LIB_WALKER    = "sprites/lib_walker.png";
		public static final String LIB_PRIMAL    = "sprites/lib_primal.png";
		public static final String SPAWNER  = "sprites/spawner.png";
		public static final String TRAINING_DUMMY = "sprites/training_dummy.png";   //모드: 테스터 소환 기기의 허수아비
		public static final String DM100    = "sprites/dm100.png";
		public static final String PYLON    = "sprites/pylon.png";
		public static final String DM200    = "sprites/dm200.png";
		public static final String LOTUS    = "sprites/lotus.png";
		public static final String WORLD_SAPLING = "sprites/world_sapling.png"; //세계수의 마법 막대
		public static final String NINJA_LOG        = "sprites/ninja_log.png";
		public static final String SPIRIT_HAWK      = "sprites/spirit_hawk.png";
		public static final String GREATER_SPIRITS  = "sprites/greater_spirits.png"; //모드: 정령 계약자의 상급 정령
		public static final String SPIRIT_KINGS     = "sprites/spirit_kings.png";    //모드: 정령사 갑옷 능력의 정령왕
		public static final String SENTRY           = "sprites/sentry.png";
		public static final String CRYSTAL_WISP     = "sprites/crystal_wisp.png";
		public static final String CRYSTAL_GUARDIAN = "sprites/crystal_guardian.png";
		public static final String CRYSTAL_SPIRE    = "sprites/crystal_spire.png";
		public static final String GNOLL_GUARD      = "sprites/gnoll_guard.png";
		public static final String GNOLL_SAPPER     = "sprites/gnoll_sapper.png";
		public static final String GNOLL_GEOMANCER  = "sprites/gnoll_geomancer.png";
		public static final String FUNGAL_SPINNER   = "sprites/fungal_spinner.png";
		public static final String FUNGAL_SENTRY    = "sprites/fungal_sentry.png";
		public static final String FUNGAL_CORE      = "sprites/fungal_core.png";
		public static final String VAULT_TOKENS_DOOR= "sprites/vault_tokens_door.png";
		public static final String VAULT_MIRROR     = "sprites/vault_mirror.png";
		public static final String VAULT_BOSS_ELEMENTAL= "sprites/vault_boss_elemental.png";
	}

	public static class Custom {
		public static final String ITEMS_CUSTOM = "custom/items_custom.png";
		public static final String ITEM_ICONS_CUSTOM = "custom/item_icons_custom.png";
		public static final String ICONS_CUSTOM = "custom/icons_custom.png";
		public static final String BADGES_CUSTOM = "custom/badges_custom.png";
		public static final String CHANGE_ICONS_CUSTOM = "custom/change_icons_custom.png";
		public static final String TALENT_ICONS_CUSTOM = "custom/talent_icons_custom.png";
		public static final String HERO_ICONS_CUSTOM = "custom/hero_icons_custom.png";
		public static final String BUFFS_SMALL_CUSTOM  = "custom/buffs_custom.png";
		public static final String BUFFS_LARGE_CUSTOM = "custom/large_buffs_custom.png";

		public static final String CUSTOM_MESSAGES   = "messages/custom/custom";
	}
}
