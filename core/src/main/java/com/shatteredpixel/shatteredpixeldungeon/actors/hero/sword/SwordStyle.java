/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검술 갈래 (12-25): 북부 제식 검술(기본)에서 전직으로 다른 검술 하나로 바꿈
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;

//검술을 더할 때: HeroSubClass에 전직 하나, 여기 한 줄, SwordArt에 기술 셋, Swordsmanship에 고유 효과
public enum SwordStyle {

	NORTH( HeroSubClass.NONE,         0xC8D4E4, 6 ),   //북부 제식 검술
	SOUTH( HeroSubClass.SOUTH_SWIFT,  0xFFB45A, 7 ),   //남부 쾌검술
	EAST ( HeroSubClass.EAST_IAI,     0xB8A0F0, 7 ),   //동방 발도술
	ROYAL( HeroSubClass.ROYAL_GUARD,  0xF0D060, 5 ),   //왕실 근위 검술
	TWIN ( HeroSubClass.TWIN_BLADES,  0x62DCCC, 7 ),   //서부 쌍검술 (12-26, 사용자가 고름)
	HEAVY( HeroSubClass.HEAVY_BLADE,  0xE0A878, 7 ),   //변경 중검술 (12-29)
	//검성의 무극검 (12-29, 사용자 요청): 자세를 나누지 않는 공방일체의 검. 전직하지 않은 채 드워프 왕을 쓰러뜨리면 얻는 특수 전직
	SAINT( HeroSubClass.SWORD_SAINT,  0xBCE0FF, 5 );

	public final HeroSubClass sub;
	public final int color, focusTurns;

	SwordStyle( HeroSubClass sub, int color, int focusTurns ){
		this.sub = sub;
		this.color = color;
		this.focusTurns = focusTurns;
	}

	public static SwordStyle of( Hero hero ){
		if (hero != null) for (SwordStyle s : values()) if (s != NORTH && s.sub == hero.subClass) return s;
		return NORTH;
	}

	public String title(){ return Messages.get( SwordStyle.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	public String attackDesc(){ return Messages.get( SwordStyle.class, name().toLowerCase( java.util.Locale.ENGLISH ) + "_attack" ); }
	public String guardDesc(){ return Messages.get( SwordStyle.class, name().toLowerCase( java.util.Locale.ENGLISH ) + "_guard" ); }
}
