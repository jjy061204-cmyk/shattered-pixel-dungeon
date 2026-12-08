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
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.utils.Random;

//금화 표창 (2티어 투척 무기, 마스터 전용 4성)
//금화를 갈아 날을 세운 표창. 던지는 데 시간이 절반만 들고, 맞으면 소량의 황금 속성 피해를 더함
public class GildedShuriken extends MissileWeapon {

	{
		image = ItemSpriteSheet.GILDED_SHURIKEN;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1.3f;

		tier = 2;
		baseUses = 10;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 4;
	}

	@Override
	public float castDelay( Char user, int cell ) {
		return super.castDelay( user, cell ) * 0.5f;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		ElementalDamage.hit( defender, Random.NormalIntRange( 1, 3 + Dungeon.depth / 5 ), new ElementalDamage.Gold() );
		return super.proc( attacker, defender, damage );
	}
}
