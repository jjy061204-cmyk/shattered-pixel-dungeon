/*
 * Shattered Pixel Dungeon 모드: 영화의 여운
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

//현대 도시 영화관에서 본 영화의 여운. 한 번에 하나만 (새 영화를 보면 바뀜).
//도시 안에서는 시간이 줄지 않고, 도시를 나온 뒤 300턴 동안 이어짐.
// 0 액션 「강철 심장 7」: 주는 물리 피해 +10%
// 1 코미디 「우리 집 고양이는 마왕」: 자연 회복 +50%
// 2 공포 「지하 26층」: 회피 +20%
// 3 SF 「별의 정원사」: 마법 막대 충전 +25%
public class MovieAfterglow extends Buff {

	public static final float DURATION = 300f;

	public static final float DAMAGE_MULT = 1.10f;
	public static final float REGEN_MULT  = 1.50f;
	public static final float EVASION_MULT = 1.20f;
	public static final float WAND_MULT   = 1.25f;

	{
		type = buffType.POSITIVE;
		announced = true;
	}

	public int genre = 0;
	private float left = DURATION;

	//새로 본 영화로 바꾸고 시간을 처음부터
	public static void watched( Char ch, int genre ){
		MovieAfterglow b = Buff.affect( ch, MovieAfterglow.class );
		b.genre = genre;
		b.left = DURATION;
		BuffIndicator.refreshHero();
	}

	private static MovieAfterglow get( Char ch, int genre ){
		if (ch == null) return null;
		MovieAfterglow b = ch.buff( MovieAfterglow.class );
		return b != null && b.genre == genre ? b : null;
	}

	public static float damageMult( Char ch ){ return get( ch, 0 ) != null ? DAMAGE_MULT : 1f; }
	public static float regenMult( Char ch ){ return get( ch, 1 ) != null ? REGEN_MULT : 1f; }
	public static float evasionMult( Char ch ){ return get( ch, 2 ) != null ? EVASION_MULT : 1f; }
	public static float wandMult( Char ch ){ return get( ch, 3 ) != null ? WAND_MULT : 1f; }

	private static boolean inCity(){
		return Dungeon.level instanceof ModernLevel;
	}

	@Override
	public boolean act() {
		if (!inCity()) left -= TICK;
		spend( TICK );
		if (left <= 0) detach();
		return true;
	}

	@Override
	public int icon() {
		switch (genre){
			case 0: default: return BuffIndicator.FURY;
			case 1: return BuffIndicator.HEART;
			case 2: return BuffIndicator.DUEL_EVASIVE;
			case 3: return BuffIndicator.RECHARGING;
		}
	}

	@Override
	public void tintIcon( Image icon ) {
		switch (genre){
			case 0: default: icon.hardlight( 1f, 0.55f, 0.2f ); break;
			case 1: icon.hardlight( 1f, 0.6f, 0.8f ); break;
			case 2: icon.hardlight( 0.5f, 0.9f, 0.55f ); break;
			case 3: icon.hardlight( 0.45f, 0.7f, 1f ); break;
		}
	}

	@Override
	public float iconFadePercent() {
		return Math.max( 0, (DURATION - left) / DURATION );
	}

	@Override
	public String iconTextDisplay() {
		return Integer.toString( (int) left );
	}

	@Override
	public String name() {
		return Messages.get( this, "name_" + genre );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc_" + genre ) + "\n\n"
				+ Messages.get( this, inCity() ? "paused" : "left", (int) left );
	}

	private static final String GENRE = "genre";
	private static final String LEFT = "left";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( GENRE, genre );
		bundle.put( LEFT, left );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		genre = bundle.getInt( GENRE );
		left = bundle.getFloat( LEFT );
	}
}
