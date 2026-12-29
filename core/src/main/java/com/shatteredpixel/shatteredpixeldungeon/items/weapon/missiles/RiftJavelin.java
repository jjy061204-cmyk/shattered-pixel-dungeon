/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터 전용 4성 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//균열 투창 (4티어 투척 무기, 마스터 전용 4성)
//창끝에 차원 균열이 붙들린 투창. 맞은 적은 균열에 밀려 1칸 물러나고 3턴 동안 취약해짐
public class RiftJavelin extends MissileWeapon {

	{
		image = ItemSpriteSheet.RIFT_JAVELIN;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.8f;

		tier = 4;
		baseUses = 10;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 2;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		Buff.prolong( defender, Vulnerable.class, 3f );
		if (defender.isAlive() && attacker != null){
			Ballistica knock = new Ballistica( defender.pos, Ballistica.beyond( attacker.pos, defender.pos ), Ballistica.MAGIC_BOLT );
			if (knock.dist > 0) WandOfBlastWave.throwChar( defender, knock, 1, false, true, this );
		}
		return damage;
	}
}
