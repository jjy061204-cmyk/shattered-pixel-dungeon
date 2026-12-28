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
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//모드: 통솔의 반지 (12-29) — 곁에서 싸우는 동료가 더 세게 때리고 덜 다침
public class RingOfCommand extends Ring {

	{
		icon = ItemSpriteSheet.Icons.RING_COMMAND;
		buffClass = Command.class;
	}

	private static final float DMG = 1.08f, RESIST = 0.94f;

	private static String attack( int lvl ){
		return Messages.decimalFormat( "#.##", 100f * (Math.pow( DMG, lvl ) - 1f) );
	}

	private static String resist( int lvl ){
		return Messages.decimalFormat( "#.##", 100f * (1f - Math.pow( RESIST, lvl )) );
	}

	@Override
	public String statsInfo() {
		if (isIdentified()) {
			String info = Messages.get( this, "stats", attack( soloBuffedBonus() ), resist( soloBuffedBonus() ) );
			if (isEquipped( Dungeon.hero ) && soloBuffedBonus() != combinedBuffedBonus( Dungeon.hero )) {
				info += "\n\n" + Messages.get( this, "combined_stats", attack( combinedBuffedBonus( Dungeon.hero ) ), resist( combinedBuffedBonus( Dungeon.hero ) ) );
			}
			return info;
		} else {
			return Messages.get( this, "typical_stats", attack( 1 ), resist( 1 ) );
		}
	}

	@Override
	public String upgradeStat1( int level ){
		if (cursed && cursedKnown) level = Math.min( -1, level - 3 );
		return attack( level + 1 ) + "%";
	}

	@Override
	public String upgradeStat2( int level ){
		if (cursed && cursedKnown) level = Math.min( -1, level - 3 );
		return resist( level + 1 ) + "%";
	}

	@Override
	protected RingBuff buff() {
		return new Command();
	}

	//영웅의 편에서 싸우는 몹 (상인 같은 NPC는 빼되, 유령·거울상처럼 싸우는 것은 넣음)
	private static int level( Char ally ){
		if (Dungeon.hero == null || !(ally instanceof Mob) || ally.alignment != Char.Alignment.ALLY) return 0;
		if (ally instanceof NPC && ally.isInvulnerable( Char.class )) return 0;
		return getBuffedBonus( Dungeon.hero, Command.class );
	}

	public static float allyDamage( Char ally ){
		int lvl = level( ally );
		return lvl == 0 ? 1 : (float) Math.pow( DMG, lvl );
	}

	public static float allyResist( Char ally ){
		int lvl = level( ally );
		return lvl == 0 ? 1 : (float) Math.pow( RESIST, lvl );
	}

	public class Command extends RingBuff {
	}
}
