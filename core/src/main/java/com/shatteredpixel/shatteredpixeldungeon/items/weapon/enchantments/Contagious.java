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

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Daze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//모드: 전염의 마법부여 (12-29) — 맞은 적이 앓는 해로운 효과가 곁의 적에게 옮아감. 앓는 것이 없으면 약화를 심음
public class Contagious extends Weapon.Enchantment {

	private static final ItemSprite.Glowing OLIVE = new ItemSprite.Glowing( 0x99AA00 );

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		// lvl 0 - 20%
		// lvl 1 - 33%
		// lvl 2 - 43%
		float procChance = (level + 1f) / (level + 5f) * procChanceMultiplier( attacker );
		if (Random.Float() < procChance) {
			float powerMulti = Math.max( 1f, procChance );
			if (!sick( defender )) Buff.prolong( defender, Weakness.class, 3f * powerMulti );
			for (int i : PathFinder.NEIGHBOURS8) {
				Char ch = Actor.findChar( defender.pos + i );
				if (ch != null && ch != attacker && ch.isAlive() && ch.alignment == defender.alignment) {
					spread( defender, ch, 5f * powerMulti );
				}
			}
			if (defender.sprite != null) defender.sprite.centerEmitter().burst( Speck.factory( Speck.TOXIC ), 3 );
		}
		return damage;
	}

	//남은 시간만큼(길어도 max 턴) 옮아가는 효과들
	@SuppressWarnings("unchecked")
	private static final Class<? extends FlavourBuff>[] TIMED = new Class[]{
			Weakness.class, Vulnerable.class, Hex.class, Daze.class, Cripple.class, Chill.class,
			Slow.class, Blindness.class, Vertigo.class, Roots.class };

	private static boolean sick( Char ch ){
		for (Class<? extends FlavourBuff> c : TIMED) if (ch.buff( c ) != null) return true;
		return ch.buff( Poison.class ) != null || ch.buff( Bleeding.class ) != null || ch.buff( Burning.class ) != null
				|| ch.buff( Ooze.class ) != null || ch.buff( Corrosion.class ) != null;
	}

	//from이 앓는 것을 to에게도. 이미 더 오래 앓고 있으면 그대로 둠
	public static void spread( Char from, Char to, float max ){
		for (Class<? extends FlavourBuff> c : TIMED) {
			FlavourBuff b = from.buff( c );
			if (b != null && b.cooldown() > 0) Buff.prolong( to, c, Math.min( max, b.cooldown() ) );
		}
		Poison poison = from.buff( Poison.class );
		if (poison != null) Buff.affect( to, Poison.class ).set( Math.min( max, poison.left() ) );
		Bleeding bleed = from.buff( Bleeding.class );
		if (bleed != null) Buff.affect( to, Bleeding.class ).set( bleed.level() * 0.5f );
		if (from.buff( Burning.class ) != null && !Dungeon.level.water[to.pos]) Buff.affect( to, Burning.class ).reignite( to, max );
		if (from.buff( Ooze.class ) != null) Buff.affect( to, Ooze.class ).set( max );
		if (from.buff( Corrosion.class ) != null) Buff.affect( to, Corrosion.class ).set( max, 1 + Dungeon.scalingDepth() / 5 );
		if (to.sprite != null) to.sprite.centerEmitter().burst( Speck.factory( Speck.TOXIC ), 2 );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return OLIVE;
	}
}
