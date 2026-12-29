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

//모드: 응보의 상형문자 (12-29) — 받은 피해의 일부를 모아 다음 물리 공격에 실음
public class Retribution extends Armor.Glyph {

	private static final ItemSprite.Glowing BLOOD = new ItemSprite.Glowing( 0xE03818 );

	@Override
	public int proc( Armor armor, Char attacker, Char defender, int damage ) {
		if (attacker.alignment != defender.alignment) Buff.affect( defender, Tracker.class ).level = armor.buffedLvl();
		return damage;
	}

	public static void afterArmor( Char defender, int damage ){
		Tracker t = defender.buff( Tracker.class );
		if (t == null) return;
		t.detach();
		if (damage <= 0) return;
		int level = Math.max( 0, t.level );

		// lvl 0 - 33%
		// lvl 1 - 38%
		// lvl 2 - 43%
		float part = Math.min( 1f, (level + 4f) / (level + 12f) * genericProcChanceMultiplier( defender ) );
		Buff.affect( defender, Grudge.class ).add( damage * part );
	}

	//공격이 적중하면 모은 피해를 모두 실음
	public static int release( Char attacker, Char enemy, int damage ){
		Grudge g = attacker.buff( Grudge.class );
		if (g == null || enemy.alignment == attacker.alignment) return damage;
		int extra = (int) g.pool;
		g.detach();
		if (extra > 0 && enemy.sprite != null && enemy.sprite.visible) enemy.sprite.burst( 0xFFE03818, Math.min( 12, 4 + extra / 4 ) );
		return damage + extra;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return BLOOD;
	}

	public static class Tracker extends Buff {
		{
			actPriority = VFX_PRIO;
		}

		private int level = 0;

		@Override
		public boolean act() {
			detach();
			return true;
		}
	}

	public static class Grudge extends Buff {

		private static final int KEEP = 20;

		private float pool = 0;
		private int left = KEEP;

		{
			type = buffType.POSITIVE;
		}

		//최대 체력의 1/3까지
		public void add( float amount ){
			pool = Math.min( target.HT / 3f, pool + amount );
			left = KEEP;
		}

		public float pool(){ return pool; }

		@Override
		public boolean act() {
			if (--left <= 0) detach();
			else spend( TICK );
			return true;
		}

		@Override
		public int icon() {
			return pool >= 1 ? BuffIndicator.WEAPON : BuffIndicator.NONE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 1f, 0.35f, 0.2f );
		}

		@Override
		public float iconFadePercent() {
			return (KEEP - left) / (float) KEEP;
		}

		@Override
		public String iconTextDisplay() {
			return Integer.toString( (int) pool );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", (int) pool, left );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "pool", pool );
			bundle.put( "left", left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			pool = bundle.getFloat( "pool" );
			left = bundle.getInt( "left" );
		}
	}
}
