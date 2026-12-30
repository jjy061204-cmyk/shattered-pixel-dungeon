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

package com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

//모드: 적응의 상형문자 (12-29) — 같은 적에게 이어서 맞을수록 받는 피해가 줄어듦
public class Adaptation extends Armor.Glyph {

	private static final ItemSprite.Glowing SAND = new ItemSprite.Glowing( 0xD8B060 );

	@Override
	public int proc( Armor armor, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, armor.buffedLvl() );

		//다섯 번 맞았을 때의 피해 감소
		// lvl 0 - 14%
		// lvl 1 - 20%
		// lvl 2 - 25%
		float full = Math.min( 0.75f, full( level ) * procChanceMultiplier( defender ) );
		return Math.round( damage * (1f - full * Buff.affect( defender, habit() ).meet( attacker )) );
	}

	//책갈피의 '기록'(Recording)이 바꿔 씀
	protected float full( int level ){ return (level + 2f) / (level + 14f); }

	protected Class<? extends Habit> habit(){ return Habit.class; }

	@Override
	public ItemSprite.Glowing glowing() {
		return SAND;
	}

	public static class Habit extends Buff {

		public static final int MAX = 5;
		private static final int FADE = 10;

		private int who = -1, count = 0, left = FADE;

		{
			type = buffType.POSITIVE;
		}

		//이번 공격 앞까지 익숙해진 정도 (0~1)
		float meet( Char attacker ){
			if (attacker.id() != who){
				who = attacker.id();
				count = 0;
			}
			float k = count / (float) MAX;
			if (count < MAX) count++;
			left = FADE;
			return k;
		}

		public int count(){ return count; }

		@Override
		public boolean act() {
			if (--left <= 0) detach();
			else spend( TICK );
			return true;
		}

		@Override
		public int icon() {
			return BuffIndicator.ARMOR;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 1f, 0.8f, 0.4f );
		}

		@Override
		public float iconFadePercent() {
			return (FADE - left) / (float) FADE;
		}

		@Override
		public String iconTextDisplay() {
			return Integer.toString( count );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", count, MAX, left );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "who", who );
			bundle.put( "count", count );
			bundle.put( "left", left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			who = bundle.getInt( "who" );
			count = bundle.getInt( "count" );
			left = bundle.getInt( "left" );
		}
	}
}
