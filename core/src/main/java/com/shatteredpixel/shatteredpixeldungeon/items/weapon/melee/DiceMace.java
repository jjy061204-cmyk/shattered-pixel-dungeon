/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 4성 특수 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//주사위 철퇴 (4티어, 뽑기 전용)
//칠 때마다 주사위를 굴림: 6이면 피해 2배, 5면 1.5배. 대신 기본 최대 피해가 조금 낮음 (20 + 강화당 5)
public class DiceMace extends MeleeWeapon {

	public static final float SIX_MULT  = 2f;
	public static final float FIVE_MULT = 1.5f;

	{
		image = ItemSpriteSheet.DICE_MACE;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1.05f;

		tier = 4;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return 4 * (tier + 1) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		int roll = Random.IntRange( 1, 6 );
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (roll == 6){
			damage = Math.round( damage * SIX_MULT );
			if (seen){
				defender.sprite.showStatus( 0xFFD45A, Messages.get( this, "six" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STAR ), 4 );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 1.2f );
		} else if (roll == 5){
			damage = Math.round( damage * FIVE_MULT );
			if (seen) defender.sprite.showStatus( 0xFFF2A8, Messages.get( this, "five" ) );
		}
		return super.proc( attacker, defender, damage );
	}
}
