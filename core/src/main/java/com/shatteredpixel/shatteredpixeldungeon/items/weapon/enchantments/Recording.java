/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기록의 마법부여 (12-31, 사용자 요청): 책갈피로만 깃드는 전용 마법. 같은 적을 이어서 맞힐수록 피해가 커짐 (갑옷 쪽은 glyphs.Recording)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

public class Recording extends Weapon.Enchantment {

	private static final ItemSprite.Glowing SILK = new ItemSprite.Glowing( 0x40C8B0 );

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		//여섯 번째부터의 피해 증가 (앞의 다섯 번 동안 고르게 커짐)
		// lvl 0 - 25%
		// lvl 3 - 37%
		// lvl 10 - 54%
		float full = Math.min( 1f, (level + 4f) / (level + 16f) * procChanceMultiplier( attacker ) );
		return Math.round( damage * (1f + full * Buff.affect( attacker, Tally.class ).hit( defender, full )) );
	}

	@Override
	public ItemSprite.Glowing glowing() { return SILK; }

	public static class Tally extends Buff {

		public static final int MAX = 5;
		private static final int FADE = 10;

		private int who = -1, count = 0, left = FADE;
		private float full = 0;

		{
			type = buffType.POSITIVE;
		}

		//이번 공격 앞까지 쌓인 정도 (0~1)
		float hit( Char foe, float full ){
			this.full = full;
			if (foe.id() != who){
				who = foe.id();
				count = 0;
			}
			float k = count / (float) MAX;
			if (count < MAX) count++;
			left = FADE;
			BuffIndicator.refreshHero();
			return k;
		}

		//결투가의 원소 강타: 그 적의 기록을 한 번에 채움
		public void fill( Char foe ){
			who = foe.id();
			count = MAX;
			left = FADE;
		}

		public int count(){ return count; }

		@Override
		public boolean act() {
			if (--left <= 0) detach();
			else spend( TICK );
			return true;
		}

		@Override
		public int icon() { return BuffIndicator.MARK; }

		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 0.35f, 0.9f, 0.8f ); }

		@Override
		public float iconFadePercent() { return (FADE - left) / (float) FADE; }

		@Override
		public String iconTextDisplay() { return Integer.toString( count ); }

		@Override
		public String desc() {
			return Messages.get( this, "desc", count, MAX, Math.round( 100 * full * count / MAX ), left );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "who", who );
			bundle.put( "count", count );
			bundle.put( "left", left );
			bundle.put( "full", full );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			who = bundle.getInt( "who" );
			count = bundle.getInt( "count" );
			left = bundle.getInt( "left" );
			full = bundle.getFloat( "full" );
		}
	}
}
