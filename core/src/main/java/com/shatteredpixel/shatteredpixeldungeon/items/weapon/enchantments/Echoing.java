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

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//모드: 잔향의 마법부여 (12-29) — 두 턴 뒤 준 피해의 일부가 한 번 더 울림 (방어력 무시)
public class Echoing extends Weapon.Enchantment {

	private static final ItemSprite.Glowing TEAL = new ItemSprite.Glowing( 0x00CC99 );

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		// lvl 0 - 33%
		// lvl 1 - 50%
		// lvl 2 - 60%
		float procChance = (level + 1f) / (level + 3f) * procChanceMultiplier( attacker );
		if (damage > 0 && Random.Float() < procChance) {
			float powerMulti = Math.max( 1f, procChance );
			Buff.affect( defender, Echo.class ).add( Math.max( 1, Math.round( damage * 0.4f * powerMulti ) ) );
		}
		return damage;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return TEAL;
	}

	//두 턴 뒤에 울림. 그사이 또 맞으면 같은 울림에 더해짐
	public static class Echo extends Buff {

		private static final float DELAY = 2f;

		private int amount = 0;

		{
			type = buffType.NEGATIVE;
			announced = false;
		}

		public void add( int dmg ){
			if (amount == 0) {
				timeToNow();
				spend( DELAY );
			}
			amount += dmg;
		}

		@Override
		public boolean act() {
			if (amount > 0 && target.isAlive()) {
				int dmg = amount;
				amount = 0;
				if (target.sprite != null && target.sprite.visible) target.sprite.centerEmitter().burst( Speck.factory( Speck.NOTE ), 2 );
				target.damage( dmg, new Echoing() );
			}
			detach();
			return true;
		}

		@Override
		public int icon() {
			return BuffIndicator.TIME;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0.2f, 1f, 0.8f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (DELAY - visualcooldown()) / DELAY );
		}

		@Override
		public String iconTextDisplay() {
			return Integer.toString( amount );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", amount, dispTurns( visualcooldown() ) );
		}

		private static final String AMOUNT = "amount";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( AMOUNT, amount );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			amount = bundle.getInt( AMOUNT );
		}
	}
}
