/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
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

//모드: 침식된 암살자의 칼 (5티어) — 암살자의 칼 + 깊은 암흑의 뿌리. 원래 무기의 특성은 그대로, 맞힐 때마다 침식을 쌓음
public class ErodedAssassinsBlade extends AssassinsBlade {

	{
		image = ItemSpriteSheet.ERODED_ASSASSINS_BLADE;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.85f;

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
