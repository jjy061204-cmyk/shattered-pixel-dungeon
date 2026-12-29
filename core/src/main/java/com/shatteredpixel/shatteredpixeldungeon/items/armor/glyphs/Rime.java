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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.utils.Random;

//모드: 서릿발의 상형문자 (12-29) — 공격한 적에게 한기가 스밈
public class Rime extends Armor.Glyph {

	private static final ItemSprite.Glowing ICE = new ItemSprite.Glowing( 0x66C8FF );

	@Override
	public int proc( Armor armor, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, armor.buffedLvl() );

		// lvl 0 - 20%
		// lvl 1 - 27%
		// lvl 2 - 33%
		float procChance = (level + 2f) / (level + 10f) * procChanceMultiplier( defender );
		if (attacker.alignment != defender.alignment && Random.Float() < procChance) {
			float powerMulti = Math.max( 1f, procChance );

			//차가운 마법부여처럼 3턴씩, 6턴까지 쌓임
			float turns = 3f * powerMulti;
			Chill existing = attacker.buff( Chill.class );
			if (existing != null) turns = Math.min( turns, 6f * powerMulti - existing.cooldown() );
			if (turns > 0) Buff.affect( attacker, Chill.class, turns );
			if (attacker.sprite != null) Splash.at( attacker.sprite.center(), 0xFFB2D6FF, 5 );
		}
		return damage;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return ICE;
	}
}
