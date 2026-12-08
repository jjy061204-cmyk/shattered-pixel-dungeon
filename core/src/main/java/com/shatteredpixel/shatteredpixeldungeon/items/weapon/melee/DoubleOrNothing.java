/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//더블 오어 낫싱 (5티어 큰 도끼, 5성 뽑기 전용)
//날마다 금화가 박힌 도끼. 칠 때마다 동전을 던짐: 앞면이면 피해 2배, 뒷면이면 절반.
//기본 최대 피해는 조금 낮음 (26 + 강화당 6)
public class DoubleOrNothing extends MeleeWeapon {

	public static final float WIN_MULT = 2f;
	public static final float LOSE_MULT = 0.5f;

	{
		image = ItemSpriteSheet.DOUBLE_OR_NOTHING;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.8f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 4.33f * (tier + 1) ) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (Random.Float() < Gacha.luck( this, 0.5f )){
			damage = Math.round( damage * WIN_MULT );
			if (seen){
				defender.sprite.showStatus( 0xFFD45A, Messages.get( this, "win" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.COIN ), 3 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.3f );
		} else {
			damage = Math.round( damage * LOSE_MULT );
			if (seen) defender.sprite.showStatus( 0xA0A0A0, Messages.get( this, "lose" ) );
		}
		return super.proc( attacker, defender, damage );
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
