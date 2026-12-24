/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 침식된 편곤: 편곤과 깊은 암흑의 뿌리로 합성한 5티어 무기
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Erosion;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//모드: 침식된 편곤 (5티어) — 편곤 + 깊은 암흑의 뿌리. 원래 무기의 특성은 그대로, 맞힐 때마다 침식을 쌓음
public class ErodedPyeongon extends Pyeongon {

	{
		image = ItemSpriteSheet.ERODED_PYEONGON;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1f;

		tier = 5;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		return damage + Erosion.stack( defender, damage );
	}

	@Override
	public String statsInfo() {
		String s = super.statsInfo();
		return (s.isEmpty() ? "" : s + "\n\n") + Messages.get( Erosion.class, "weapon" );
	}
}
