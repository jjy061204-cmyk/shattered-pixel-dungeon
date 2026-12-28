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

package com.shatteredpixel.shatteredpixeldungeon.items.rings;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//모드: 급습의 반지 (12-29) — 기습 피해가 늘고 적에게 덜 들킴
public class RingOfAmbush extends Ring {

	{
		icon = ItemSpriteSheet.Icons.RING_AMBUSH;
		buffClass = Ambush.class;
	}

	private static float bonus( int lvl ){
		return lvl >= 0 ? 1f + 0.15f * lvl : (float) Math.pow( 0.85f, -lvl );
	}

	private static String percent( int lvl ){
		return Messages.decimalFormat( "#.##", 100f * (bonus( lvl ) - 1f) );
	}

	@Override
	public String statsInfo() {
		if (isIdentified()) {
			String info = Messages.get( this, "stats", percent( soloBuffedBonus() ) );
			if (isEquipped( Dungeon.hero ) && soloBuffedBonus() != combinedBuffedBonus( Dungeon.hero )) {
				info += "\n\n" + Messages.get( this, "combined_stats", percent( combinedBuffedBonus( Dungeon.hero ) ) );
			}
			return info;
		} else {
			return Messages.get( this, "typical_stats", percent( 1 ) );
		}
	}

	@Override
	public String upgradeStat1( int level ){
		if (cursed && cursedKnown) level = Math.min( -1, level - 3 );
		return percent( level + 1 ) + "%";
	}

	@Override
	protected RingBuff buff() {
		return new Ambush();
	}

	//맞는 순간에 물어봄 (Char.attack)
	public static float damageMultiplier( Char attacker, Char enemy ){
		int lvl = getBuffedBonus( attacker, Ambush.class );
		if (lvl == 0 || !(enemy instanceof Mob) || !((Mob) enemy).surprisedBy( attacker, true )) return 1;
		return bonus( lvl );
	}

	//강화 3마다 은신 +1 (흐릿함의 상형문자와 같은 자리, Char.stealth)
	public static float stealthBonus( Char ch ){
		return Math.max( 0, getBuffedBonus( ch, Ambush.class ) / 3f );
	}

	public class Ambush extends RingBuff {
	}
}
