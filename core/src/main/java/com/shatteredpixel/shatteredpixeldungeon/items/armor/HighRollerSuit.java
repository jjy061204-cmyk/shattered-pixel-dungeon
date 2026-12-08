/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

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

//하이 롤러 수트 (5티어 갑옷, 5성 뽑기 전용)
//큰판만 노리는 도박사의 정장. 맞을 때 20% 확률로 그 공격의 피해를 모두 막고,
//막은 피해를 그대로 공격한 적에게 되갚음
public class HighRollerSuit extends Armor {

	public static final float BLOCK_CHANCE = 0.20f;

	{
		image = ItemSpriteSheet.HIGH_ROLLER_SUIT;
		bones = false;
	}

	public HighRollerSuit() {
		super( 5 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (damage > 0 && Random.Float() < Gacha.luck( this, BLOCK_CHANCE )){
			int back = damage;
			damage = 0;
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xFFD45A, Messages.get( this, "reraise" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.COIN ), 6 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 0.8f );
			if (attacker != null && attacker != defender && attacker.isAlive()){
				attacker.damage( back, this );
				if (attacker.sprite != null && attacker.sprite.visible){
					attacker.sprite.burst( 0xFFD45A, 6 );
				}
			}
		}
		return damage;
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
