/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//톱니 회전검 (4티어 검, 4성 뽑기 전용 · 스팀펑크)
//날 대신 톱니가 도는 검. 맞히면 30% 확률로 출혈
public class GearSaw extends MeleeWeapon {

	public static final float BLEED_CHANCE = 0.30f;

	{
		image = ItemSpriteSheet.GEAR_SAW;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.2f;

		tier = 4;
		bones = false;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (damage > 0 && Random.Float() < BLEED_CHANCE){
			Buff.affect( defender, Bleeding.class ).set( Math.max( 1, Math.round( damage * 0.4f ) ) );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xC0304A, Messages.get( this, "shred" ) );
			}
		}
		return super.proc( attacker, defender, damage );
	}
}
