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

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.ClericSpell;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;

//icons for hero subclasses and abilities atm, maybe add classes?
public class HeroIcon extends Image {

	private static TextureFilm film;
	private static final int SIZE = 16;

	//transparent icon
	public static final int NONE    = 127;

	public static final int CUSTOM_THRESHOLD = 10_000;
	public static final int CUST = CUSTOM_THRESHOLD; //shorthand that's quicker to use
	/***********************
	 * Hero icons added with spritesheet IDs beyond CUSTOM_THRESHOLD use Assets.Custom.HERO_ICONS_CUSTOM,
	 * instead of Assets.Interface.HERO_ICONS. This makes it easier for other devs to add new hero icons
	 * to Shattered without having to mess with the base icons file, and manage upstream changes
	 ***********************/

	//subclasses
	public static final int BERSERKER   = 0;
	public static final int GLADIATOR   = 1;
	public static final int BATTLEMAGE  = 2;
	public static final int WARLOCK     = 3;
	public static final int ASSASSIN    = 4;
	public static final int FREERUNNER  = 5;
	public static final int SNIPER      = 6;
	public static final int WARDEN      = 7;
	public static final int CHAMPION    = 8;
	public static final int MONK        = 9;
	public static final int PRIEST      = 10;
	public static final int PALADIN     = 11;
	public static final int CHANNELER   = 12;
	public static final int CURATOR     = 13;
	public static final int TRUE_ANCESTOR = 14;
	public static final int BLOOD_LORD  = 15;
	//모드: 정령사의 전직
	public static final int SPIRIT_ENCHANTER  = 38;
	public static final int SPIRIT_CONTRACTOR = 39;
	//모드: 마법 기사의 전직
	public static final int STARLIGHT_KNIGHT  = 67;
	public static final int FORM_KNIGHT       = 68;
	public static final int FLYING_BLADE      = 69;
	//모드: 테이머의 전직
	public static final int PACKMASTER        = 70;
	public static final int EXPLORER          = 71;
	public static final int COMMANDER         = 99;
	//모드: 도박사의 첫 번째 전직
	public static final int FATE_DEALER       = 100;
	//모드: 도박사의 두 번째 전직
	public static final int HIGH_ROLLER       = 102;
	//모드: 어나더 마스터의 전직 (tools/art-src/another/master_subs.py)
	public static final int CHIP_SHOOTER      = 116;
	public static final int EDGE_GAMBLER      = 117;
	//모드: 사냥꾼의 세 번째 전직 투척수와 투척 슬롯 버튼 (tools/art-src/thrower/thrower_art.py)
	public static final int THROWER           = 118;
	public static final int THROW_BELT        = 119;
	public static final int CUTTHROAT         = 120;   //자객 (tools/art-src/cutthroat/art.py)
	public static final int WANDWRIGHT        = 127;   //막대 장인 (tools/art-src/wandwright/craft.py)

	//abilities
	public static final int HEROIC_LEAP     = 16;
	public static final int SHOCKWAVE       = 17;
	public static final int ENDURE          = 18;
	public static final int ELEMENTAL_BLAST = 19;
	public static final int WILD_MAGIC      = 20;
	public static final int WARP_BEACON     = 21;
	public static final int SMOKE_BOMB      = 22;
	public static final int DEATH_MARK      = 23;
	public static final int SHADOW_CLONE    = 24;
	public static final int SPECTRAL_BLADES = 25;
	public static final int NATURES_POWER   = 26;
	public static final int SPIRIT_HAWK     = 27;
	public static final int CHALLENGE       = 28;
	public static final int ELEMENTAL_STRIKE= 29;
	public static final int FEINT           = 30;
	public static final int ASCENDED_FORM   = 31;
	public static final int TRINITY         = 32;
	public static final int POWER_OF_MANY   = 33;
	public static final int RATMOGRIFY      = 34;
	public static final int HEART_PIERCE    = 35;
	public static final int CRIMSON_CROWN   = 36;
	public static final int UNDYING_BLOOD   = 37;
	public static final int LIFELINE        = 115;   //혈검 개방 (12-21, tools/art-src/vamp/blood_sword.py)

	//cleric spells
	public static final int GUIDING_LIGHT   = 40;
	public static final int HOLY_WEAPON     = 41;
	public static final int HOLY_WARD       = 42;
	public static final int HOLY_INTUITION  = 43;
	public static final int SHIELD_OF_LIGHT = 44;
	public static final int RECALL_GLYPH    = 45;
	public static final int SUNRAY          = 46;
	public static final int DIVINE_SENSE    = 47;
	public static final int BLESS           = 48;
	public static final int CLEANSE         = 49;
	public static final int RADIANCE        = 50;
	public static final int HOLY_LANCE      = 51;
	public static final int HALLOWED_GROUND = 52;
	public static final int MNEMONIC_PRAYER = 53;
	public static final int SMITE           = 54;
	public static final int LAY_ON_HANDS    = 55;
	public static final int AURA_OF_PROTECTION = 56;
	public static final int WALL_OF_LIGHT   = 57;
	public static final int DIVINE_INTERVENTION = 58;
	public static final int JUDGEMENT       = 59;
	public static final int FLASH           = 60;
	public static final int BODY_FORM       = 61;
	public static final int MIND_FORM       = 62;
	public static final int SPIRIT_FORM     = 63;
	public static final int BEAMING_RAY     = 64;
	public static final int LIFE_LINK       = 65;
	public static final int STASIS          = 66;

	//all cleric spells have a separate icon with no background for the action indicator
	public static final int SPELL_ACTION_OFFSET      = 32;

	//action indicator visuals
	public static final int BERSERK         = 104;
	public static final int COMBO           = 105;
	public static final int PREPARATION     = 106;
	public static final int MOMENTUM        = 107;
	public static final int SNIPERS_MARK    = 108;
	public static final int WEAPON_SWAP     = 109;
	public static final int MONK_ABILITIES  = 110;
	public static final int ETHER_ARTS      = 111;   //모드: 에테르 기사의 에테르 기술
	public static final int CLAY_THROW      = 112;   //모드: 비검 기사의 투척
	public static final int CLAY_RECALL     = 113;   //모드: 비검 기사의 회수
	public static final int GACHA           = 101;   //모드: 운명의 딜러의 뽑기 버튼
	public static final int FATE_COIN       = 103;   //모드: 도박사 갑옷 기술 운명의 동전
	public static final int SLOTS           = 114;   //모드: 하이 롤러의 슬롯머신 버튼

	//모드: 정령사의 갑옷 능력
	public static final int SPIRIT_VOLLEY   = 148;
	public static final int SPIRIT_SURGE    = 149;
	public static final int SPIRIT_KING     = 150;

	//모드: 마법 기사의 갑옷 능력
	public static final int ETHER_ARMOR     = 155;
	public static final int ETHER_DEEPEN    = 156;

	//모드: 에테르 기사의 기술 (배경 있는 아이콘)
	public static final int ART_SPARK       = 144;
	public static final int ART_FLASH       = 145;
	public static final int ART_NOVA        = 146;
	public static final int ART_AURORA      = 147;

	//모드: 어나더 마법사 '마도사' (12-25) — 192~219는 비어 있음(마법 아이콘은 12-26에 interfaces/mage_spells.png로 옮김), 갑옷 능력
	public static final int MANA_RELEASE    = 220;
	//모드: 테이머·소환사 갑옷 능력 (tools/art-src/tamer_arts/icons.py)
	public static final int SHOWDOWN        = 192;   //모드: 도박사 쇼다운·야바위 (tools/art-src/poker/poker_px.py)
	public static final int SHELL_GAME      = 193;
	public static final int HEAVY_BLADE     = 194;   //모드: 변경 중검술 (12-29). 195~197 기술 셋(SwordArt.HEAVY_ICONS)
	public static final int STANCE_UNITY    = 198;   //기사단장 갑옷 능력 셋
	public static final int SECRET_ART      = 199;
	public static final int AURA_BLADE      = 200;
	public static final int BEAST_RIDE      = 121;
	public static final int STAMPEDE        = 122;
	public static final int HUNT_CALL       = 123;
	public static final int DIMENSION_GATE  = 124;
	public static final int FORCED_PACT     = 125;
	public static final int LEGEND_CALL     = 126;
	//모드: 어나더 전사 '기사단장' — 자세 둘, 224~235 검술 기술 12개(SwordArt.ICON_BASE)
	public static final int STANCE_ATTACK   = 221;
	public static final int STANCE_GUARD    = 222;
	//마도사의 학파 여섯과 기사단장의 검술 셋 (배경 있는 전직 아이콘)
	public static final int FIRE_SCHOOL     = 236;
	public static final int ICE_SCHOOL      = 237;
	public static final int STORM_SCHOOL    = 238;
	public static final int EARTH_SCHOOL    = 239;
	public static final int STEEL_SCHOOL    = 240;
	public static final int WIND_SCHOOL     = 241;
	public static final int SOUTH_SWIFT     = 242;
	public static final int EAST_IAI        = 243;
	public static final int ROYAL_GUARD     = 244;
	//서부 쌍검술 (12-26): 전직 아이콘과 그 뒤 188~190 기술 셋(SwordArt.TWIN_ICONS)
	public static final int TWIN_BLADES     = 187;
	//245~252도 비어 있음 (위와 같음)
	public static final int STAR_SCHOOL     = 253;
	public static final int ECLIPSE_SCHOOL  = 254;
	public static final int WATER_SCHOOL    = 255;
	public static final int MOON_SCHOOL     = 201;    //월광학파·태양학파·배틀메이지 (12-29)
	public static final int SUN_SCHOOL      = 202;
	public static final int BATTLE_MAGE     = 203;
	public static final int SWORD_SAINT     = 204;    //특수 전직 (12-29). 205~208 검성의 기술 넷(SwordArt.SAINT_ICONS)
	public static final int GRAND_MAGE      = 209;
	public static final int RELIC_UNLEASH   = 191;   //유물수집가 갑옷 능력 (12-30)
	public static final int RELIC_OVERLOAD  = 223;

	private static TextureFilm custFilm;

	public HeroIcon(HeroSubClass subCls){
		this(subCls.icon());
	}

	public HeroIcon(ArmorAbility abil){
		this(abil.icon());
	}

	public HeroIcon(ActionIndicator.Action action){
		this(action.actionIcon());
	}

	//모드: 뱀파이어의 핏빛 성배 기술
	public HeroIcon(com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.Skill skill){
		super( Assets.Interfaces.HERO_ICONS );
		if (film == null){
			film = new TextureFilm(texture, SIZE, SIZE);
		}
		frame(film.get(skill.icon()));
	}

	public HeroIcon(ClericSpell spell){
		this(spell.icon());
	}

	//번호로 바로 고르는 아이콘 (원작은 private, 모드에서는 여러 곳에서 씀)
	public HeroIcon(int icon){
		super();
		if (icon < CUSTOM_THRESHOLD){
			texture( Assets.Interfaces.HERO_ICONS );
			if (film == null){
				film = new TextureFilm(texture, SIZE, SIZE);
			}
			frame(film.get(icon));
		} else {
			texture( Assets.Custom.HERO_ICONS_CUSTOM );
			if (custFilm == null){
				custFilm = new TextureFilm(texture, SIZE, SIZE);
			}
			frame(custFilm.get(icon-CUSTOM_THRESHOLD));
		}
	}

}
