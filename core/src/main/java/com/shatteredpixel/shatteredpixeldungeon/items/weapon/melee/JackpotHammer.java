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
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//잭팟 (5티어 망치, 5성 뽑기 전용)
//머리가 슬롯머신으로 된 망치. 칠 때마다 릴 세 개가 돔:
// - 셋이 같으면(1/36) 잭팟: 피해 3배, 맞은 자리에 금화가 쏟아짐
// - 둘이 같으면(15/36) 더블: 피해 1.3배
public class JackpotHammer extends MeleeWeapon {

	public static final int SYMBOLS = 6;
	public static final float JACKPOT_MULT = 3f;
	public static final float PAIR_MULT = 1.3f;

	{
		image = ItemSpriteSheet.JACKPOT_HAMMER;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 0.9f;

		tier = 5;
		bones = false;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		int a = Random.Int( SYMBOLS ), b = Random.Int( SYMBOLS ), c = Random.Int( SYMBOLS );
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (a == b && b == c){
			damage = Math.round( damage * JACKPOT_MULT );
			int gold = Random.NormalIntRange( 10, 30 ) * (1 + Dungeon.depth / 5);
			Dungeon.level.drop( new Gold( gold ), defender.pos ).sprite.drop();
			if (seen){
				defender.sprite.showStatus( 0xFFD45A, Messages.get( this, "jackpot" ) );
				CellEmitter.center( defender.pos ).burst( Speck.factory( Speck.COIN ), 12 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
		} else if (a == b || b == c || a == c){
			damage = Math.round( damage * PAIR_MULT );
			if (seen) defender.sprite.showStatus( 0xFFF2A8, Messages.get( this, "pair" ) );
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
