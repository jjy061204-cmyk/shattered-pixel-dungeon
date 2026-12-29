/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 마법사 '마도사'의 학파 (12-25): 대마법사의 마법서로 하나만 골라 익힘. 학파 하나 = 전직 하나(HeroSubClass)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;

//이름(12-26): 화염학파·빙결학파·뇌전학파(STORM)·대지학파·강철학파·폭풍학파(WIND)·성좌의 탑(STAR)·모래시계 결사(TIME). 차례는 이펙트 그림(FxSheet.circle)과 같음
//학파를 더할 때: HeroSubClass에 전직 하나, 여기 한 줄, MageSpell에 마법 넷, MageCast에 효과, 문구(herosubclass·magespell)와 아이콘
public enum School {

	FIRE ( HeroSubClass.FIRE_SCHOOL,  0xFF8A3C ),
	ICE  ( HeroSubClass.ICE_SCHOOL,   0x8ED8FF ),
	STORM( HeroSubClass.STORM_SCHOOL, 0xFFE95A ),
	EARTH( HeroSubClass.EARTH_SCHOOL, 0xD0A060 ),
	STEEL( HeroSubClass.STEEL_SCHOOL, 0xC4CEDC ),
	WIND ( HeroSubClass.WIND_SCHOOL,  0x9CDCCE ),
	STAR ( HeroSubClass.STAR_SCHOOL,  0x8CA6FF ),
	ECLIPSE( HeroSubClass.ECLIPSE_SCHOOL, 0xBC6CF8 ),
	WATER( HeroSubClass.WATER_SCHOOL, 0x40BCD8 ),        //수류학파 (12-26, 사용자 요청)
	//12-29, 사용자 요청: 월광학파(MageMoon)·태양학파(MageSun)·배틀메이지(MageBattle)
	MOON ( HeroSubClass.MOON_SCHOOL,   0xDCE2F8 ),
	SUN  ( HeroSubClass.SUN_SCHOOL,    0xFFC83C ),
	BATTLE( HeroSubClass.BATTLE_MAGE,  0xFF7CA4 ),
	//대마법사 (12-29, 사용자 요청, MageGrand): 배틀메이지를 뺀 모든 학파의 마법을 둘씩 쓰는 특수 전직. 언제나 맨 끝에 둘 것 (새 학파는 이 앞에)
	GRAND( HeroSubClass.GRAND_MAGE,    0xFFE6B0 );

	public final HeroSubClass sub;
	public final int color;

	School( HeroSubClass sub, int color ){
		this.sub = sub;
		this.color = color;
	}

	public static School of( Hero hero ){
		return hero == null ? null : of( hero.subClass );
	}

	public static School of( HeroSubClass sub ){
		for (School s : values()) if (s.sub == sub) return s;
		return null;
	}

	//마법서로 처음부터 고를 수 있는 학파
	public static School[] basics(){
		return java.util.Arrays.copyOf( values(), values().length - 1 );
	}

	//대마법사가 다루는 원소의 학파 (붙어서 싸우는 배틀메이지는 뺌)
	public static School[] elements(){
		return java.util.Arrays.copyOf( values(), BATTLE.ordinal() );
	}

	//이 학파의 마법을 쓸 수 있는 영웅인지
	public boolean knownBy( Hero hero ){
		School s = of( hero );
		return s == this || s == GRAND && ordinal() < BATTLE.ordinal();
	}

	public static HeroSubClass[] subClasses(){
		School[] basic = basics();
		HeroSubClass[] all = new HeroSubClass[basic.length];
		for (int i = 0; i < all.length; i++) all[i] = basic[i].sub;
		return all;
	}
}
