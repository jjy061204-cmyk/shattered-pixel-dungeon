/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (외계 기술)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ThemeFx;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//중력 망치 (5티어, 5성, 느림): 25% 중력 붕괴 — 대상 둘레 적에게 피해 절반
public class GravityHammer extends MeleeWeapon {

	{
		image = ItemSpriteSheet.GRAVITY_HAMMER;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 0.7f;
		tier = 5;
		DLY = 1.5f;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 6.67f * (tier + 1) ) + lvl * Math.round( 1.33f * (tier + 1) );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (Random.Float() < Gacha.luck( this, 0.25f )){
			ThemeFx.splash( attacker, defender.pos, Math.round( damage * 0.5f ), this, defender );
			ThemeFx.say( defender, 0xA080FF, Messages.get( this, "collapse" ) );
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
