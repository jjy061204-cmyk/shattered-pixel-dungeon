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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.utils.Random;

//모드: 찰나의 마법부여 (12-29) — 이따금 공격에 드는 시간이 3분의 1로 줄어듦
public class Swift extends Weapon.Enchantment {

	private static final ItemSprite.Glowing PALE = new ItemSprite.Glowing( 0xBFE8FF );

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		// lvl 0 - 14%
		// lvl 1 - 18%
		// lvl 2 - 22%
		float procChance = (level + 3f) / (level + 21f) * procChanceMultiplier( attacker );
		if (attacker.buff( Rush.class ) == null && Random.Float() < procChance) {
			Buff.affect( attacker, Rush.class, 0f );
			if (attacker.sprite != null) attacker.sprite.centerEmitter().burst( Speck.factory( Speck.LIGHT ), 3 );
		}
		return damage;
	}

	public static final float FASTER = 3f;

	//던진 무기는 걸리는 시간을 맞히기 전에 정해 두므로 쓸 때 줄임 (Item.cast)
	public static float hasten( Char ch, float delay ){
		return ch.buff( Rush.class ) != null ? delay / FASTER : delay;
	}

	//이 공격이 끝날 때까지만 붙어 있음 (Weapon.delayFactor가 봄)
	public static class Rush extends FlavourBuff {}

	@Override
	public ItemSprite.Glowing glowing() {
		return PALE;
	}
}
