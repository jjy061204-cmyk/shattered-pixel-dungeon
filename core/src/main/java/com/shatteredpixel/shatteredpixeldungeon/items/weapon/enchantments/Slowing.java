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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.utils.Random;

//모드: 감속의 마법부여 (12-29, 사용자 요청) — 맞은 적의 모든 행동이 잠시 두 배 느려짐
public class Slowing extends Weapon.Enchantment {

	private static final ItemSprite.Glowing BLUE = new ItemSprite.Glowing( 0x0044FF );

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		// lvl 0 - 17%
		// lvl 1 - 23%
		// lvl 2 - 29%
		float procChance = (level + 2f) / (level + 12f) * procChanceMultiplier( attacker );
		if (Random.Float() < procChance) {
			float powerMulti = Math.max( 1f, procChance );
			Buff.prolong( defender, Slow.class, 3f * powerMulti );
			if (defender.sprite != null) defender.sprite.centerEmitter().burst( Speck.factory( Speck.LIGHT ), 3 );
		}
		return damage;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return BLUE;
	}
}
