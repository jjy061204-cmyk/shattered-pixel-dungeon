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
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//거울 단검 (3티어 투척 무기, 마스터 전용 4성)
//날에 평행세계가 비치는 투척 단검. 맞히면 30% 확률로 거울 너머의 단검이 한 번 더 찌름(피해 60% 더)
public class MirrorKnife extends MissileWeapon {

	public static final float ECHO_CHANCE = 0.30f;
	public static final float ECHO_RATIO = 0.6f;

	{
		image = ItemSpriteSheet.MIRROR_KNIFE;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1.15f;

		tier = 3;
		baseUses = 10;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 3;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		if (damage > 0 && Random.Float() < Gacha.luck( this, ECHO_CHANCE )){
			damage += Math.round( damage * ECHO_RATIO );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xC890FF, Messages.get( this, "echo" ) );
				defender.sprite.flash();
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STAB, 0.8f, 1.5f );
		}
		return super.proc( attacker, defender, damage );
	}
}
