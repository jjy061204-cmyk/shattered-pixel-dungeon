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
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//럭키 세븐 (5티어 언월도, 5성 뽑기 전용)
//날이 숫자 7 모양인 긴 창날. 두 칸 앞까지 닿지만 느림.
//칠 때마다 7% 확률로 '럭키 세븐': 피해 7배 (보스·중간 보스에게는 3배). 기본 최대 피해는 조금 낮음 (34 + 강화당 8)
public class LuckySeven extends MeleeWeapon {

	public static final int CHANCE_PERCENT = 7;
	public static final float LUCKY_MULT = 7f;
	public static final float BOSS_MULT = 3f;

	{
		image = ItemSpriteSheet.LUCKY_SEVEN;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.9f;

		tier = 5;
		DLY = 1.5f; //0.67배 속도
		RCH = 2;    //두 칸
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 5.67f * (tier + 1) ) +         //34
				lvl * Math.round( 1.33f * (tier + 1) );   //+8
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (Random.Float() * 100f < Gacha.luck( this, CHANCE_PERCENT )){
			boolean boss = Char.hasProp( defender, Char.Property.BOSS ) || Char.hasProp( defender, Char.Property.MINIBOSS );
			damage = Math.round( damage * (boss ? BOSS_MULT : LUCKY_MULT) );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xFF4A5A, Messages.get( this, "lucky" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STAR ), 7 );
				PixelScene.shake( 1, 0.3f );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.4f );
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
