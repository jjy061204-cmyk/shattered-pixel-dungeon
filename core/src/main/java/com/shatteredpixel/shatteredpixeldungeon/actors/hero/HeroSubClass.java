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

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.watabou.noosa.Game;

public enum HeroSubClass {

	NONE(HeroIcon.NONE),

	BERSERKER(HeroIcon.BERSERKER),
	GLADIATOR(HeroIcon.GLADIATOR),

	BATTLEMAGE(HeroIcon.BATTLEMAGE),
	WARLOCK(HeroIcon.WARLOCK),
	
	ASSASSIN(HeroIcon.ASSASSIN),
	FREERUNNER(HeroIcon.FREERUNNER),
	
	SNIPER(HeroIcon.SNIPER),
	WARDEN(HeroIcon.WARDEN),

	CHAMPION(HeroIcon.CHAMPION),
	MONK(HeroIcon.MONK),

	PRIEST(HeroIcon.PRIEST),
	PALADIN(HeroIcon.PALADIN),

	//모드: 유물수집가의 전직
	CHANNELER(HeroIcon.CHANNELER),
	CURATOR(HeroIcon.CURATOR),

	//모드: 뱀파이어의 전직
	TRUE_ANCESTOR(HeroIcon.TRUE_ANCESTOR),
	BLOOD_LORD(HeroIcon.BLOOD_LORD),

	//모드: 정령사의 전직
	SPIRIT_ENCHANTER(HeroIcon.SPIRIT_ENCHANTER),
	SPIRIT_CONTRACTOR(HeroIcon.SPIRIT_CONTRACTOR),

	//모드: 마법 기사의 전직
	STARLIGHT_KNIGHT(HeroIcon.STARLIGHT_KNIGHT),
	FORM_KNIGHT(HeroIcon.FORM_KNIGHT),
	FLYING_BLADE(HeroIcon.FLYING_BLADE),
	//모드: 테이머의 전직
	PACKMASTER(HeroIcon.PACKMASTER),
	EXPLORER(HeroIcon.EXPLORER),     //예전 세이브용 (지금은 고를 수 없음)
	COMMANDER(HeroIcon.COMMANDER),
	//모드: 도박사의 전직 (행운 칩으로 뽑기를 돌림)
	FATE_DEALER(HeroIcon.FATE_DEALER),
	//모드: 도박사의 두 번째 전직 (적 10마리마다 룰렛을 돌려 전투 버프)
	HIGH_ROLLER(HeroIcon.HIGH_ROLLER),
	//모드: 어나더 마스터의 전직 (12-25) — 행운 칩을 적에게 쏘거나 자신에게 씀 / 뽑기에서 4성을 없앰
	CHIP_SHOOTER(HeroIcon.CHIP_SHOOTER),
	EDGE_GAMBLER(HeroIcon.EDGE_GAMBLER),
	//모드: 사냥꾼의 세 번째 전직 (12-25) — 아무 물건이나 투척 슬롯에 등록해 투척 무기로 던짐
	THROWER(HeroIcon.THROWER),
	//모드: 도적의 세 번째 전직 (12-25) — 무기에 기름과 씨앗을 섞어 바름
	CUTTHROAT(HeroIcon.CUTTHROAT),
	//모드: 마법사의 세 번째 전직 (12-28) — 마법 막대를 부품으로 나눠 새로 조립함
	WANDWRIGHT(HeroIcon.WANDWRIGHT),
	//모드: 어나더 마도사의 학파 (12-25) — 대마법사의 마법서로 하나만 익힘 (actors/hero/magic/School)
	FIRE_SCHOOL(HeroIcon.FIRE_SCHOOL),
	ICE_SCHOOL(HeroIcon.ICE_SCHOOL),
	STORM_SCHOOL(HeroIcon.STORM_SCHOOL),
	EARTH_SCHOOL(HeroIcon.EARTH_SCHOOL),
	STEEL_SCHOOL(HeroIcon.STEEL_SCHOOL),
	WIND_SCHOOL(HeroIcon.WIND_SCHOOL),
	STAR_SCHOOL(HeroIcon.STAR_SCHOOL),
	ECLIPSE_SCHOOL(HeroIcon.ECLIPSE_SCHOOL),
	WATER_SCHOOL(HeroIcon.WATER_SCHOOL),
	MOON_SCHOOL(HeroIcon.MOON_SCHOOL),
	SUN_SCHOOL(HeroIcon.SUN_SCHOOL),
	BATTLE_MAGE(HeroIcon.BATTLE_MAGE),
	//모드: 어나더 기사단장의 검술 (12-25, actors/hero/sword/SwordStyle)
	SOUTH_SWIFT(HeroIcon.SOUTH_SWIFT),
	EAST_IAI(HeroIcon.EAST_IAI),
	ROYAL_GUARD(HeroIcon.ROYAL_GUARD),
	TWIN_BLADES(HeroIcon.TWIN_BLADES),
	//변경 중검술 (12-29)
	HEAVY_BLADE(HeroIcon.HEAVY_BLADE),
	//특수 전직 (12-29, 사용자 요청): 전직하지 않은 채 드워프 왕을 쓰러뜨리면 고를 수 있음 (actors/buffs/Awakening)
	SWORD_SAINT(HeroIcon.SWORD_SAINT),
	GRAND_MAGE(HeroIcon.GRAND_MAGE);

	int icon;

	HeroSubClass(int icon){
		this.icon = icon;
	}
	
	//모드: 소환사(어나더 테이머)는 같은 전직도 다른 이름·설명으로
	private String key(){
		return (this == PACKMASTER || this == COMMANDER)
				&& com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother( HeroClass.TAMER ) ? "summoner_" + name() : name();
	}

	public String title() {
		return Messages.get(this, key());
	}

	public String shortDesc() {
		return Messages.get(this, key()+"_short_desc");
	}

	public String desc() {
		//Include the staff effect description in the battlemage's desc if possible
		if (this == BATTLEMAGE){
			String desc = Messages.get(this, name() + "_desc");
			if (Game.scene() instanceof GameScene){
				MagesStaff staff = Dungeon.hero.belongings.getItem(MagesStaff.class);
				if (staff != null && staff.wandClass() != null){
					desc += "\n\n" + Messages.get(staff.wandClass(), "bmage_desc");
					desc = desc.replaceAll("_", "");
				}
			}
			return desc;
		} else {
			return Messages.get(this, key() + "_desc");
		}
	}

	public int icon(){
		return icon;
	}

	//모드: 특수 전직인지 (기사단장·마도사도 이것은 이름으로 보임)
	public boolean special(){ return this == SWORD_SAINT || this == GRAND_MAGE; }


	//모드: 이름이 바뀐 전직 (12-26 모래시계 결사 → 월식 결사)
	public static HeroSubClass load( com.watabou.utils.Bundle bundle, String key ){
		if ("TIME_SCHOOL".equals( bundle.getString( key ) )) return ECLIPSE_SCHOOL;
		return bundle.getEnum( key, HeroSubClass.class );
	}
}
