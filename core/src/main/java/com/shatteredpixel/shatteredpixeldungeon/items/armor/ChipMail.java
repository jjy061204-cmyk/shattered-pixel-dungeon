/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 4성 특수 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//칩 갑옷 (4티어, 뽑기 전용)
//카지노 칩을 비늘처럼 엮은 갑옷. 맞을 때 15% 확률로 칩이 튀며 그 공격의 피해를 모두 막음
public class ChipMail extends Armor {

	public static final float BLOCK_CHANCE = 0.15f;

	{
		image = ItemSpriteSheet.CHIP_MAIL;
		bones = false;
	}

	public ChipMail() {
		super( 4 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (damage > 0 && Random.Float() < BLOCK_CHANCE){
			damage = 0;
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xFFC84A, Messages.get( this, "block" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.COIN ), 5 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.6f, 1.6f );
		}
		return damage;
	}
}
