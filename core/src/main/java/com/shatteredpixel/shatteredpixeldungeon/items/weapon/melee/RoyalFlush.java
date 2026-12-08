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
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

//로열 플러시 (5티어 검, 5성 뽑기 전용)
//칠 때마다 패를 한 장씩 받음 (10 → J → Q → K). 다섯 번째로 치면 에이스가 들어와
//로열 플러시: 그 공격의 피해가 3배. 기본 최대 피해는 조금 낮음 (24 + 강화당 6)
public class RoyalFlush extends MeleeWeapon {

	public static final int HAND = 5;
	public static final float FLUSH_MULT = 3f;

	private static final String[] CARDS = { "10", "J", "Q", "K" };

	{
		image = ItemSpriteSheet.ROYAL_FLUSH;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.1f;

		tier = 5;
		bones = false;
	}

	private int hand = 0;

	@Override
	public int max( int lvl ) {
		return 4 * (tier + 1) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		hand++;
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (hand >= HAND){
			hand = 0;
			damage = Math.round( damage * FLUSH_MULT );
			if (seen){
				defender.sprite.showStatus( 0xFFD45A, Messages.get( this, "flush" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STAR ), 8 );
				PixelScene.shake( 1, 0.25f );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
		} else if (attacker == Dungeon.hero && attacker.sprite != null){
			attacker.sprite.showStatus( 0xF2F2F2, CARDS[ hand - 1 ] );
		}
		updateQuickslot();
		return super.proc( attacker, defender, damage );
	}

	//퀵슬롯에 지금 손에 든 패 수
	@Override
	public String status() {
		if (isEquipped( Dungeon.hero ) && hand > 0){
			return hand + "/" + HAND;
		}
		return super.status();
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}

	private static final String HAND_KEY = "royal_hand";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( HAND_KEY, hand );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		hand = bundle.getInt( HAND_KEY );
	}
}
