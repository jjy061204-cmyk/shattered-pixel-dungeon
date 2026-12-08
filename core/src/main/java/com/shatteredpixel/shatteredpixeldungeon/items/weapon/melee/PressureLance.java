/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 (스팀펑크 5성)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//압력 랜스 (5티어 창, 두 칸, 5성 뽑기 전용 · 스팀펑크)
//두 칸 앞까지 닿음. 기본 피해는 조금 낮지만, 두 칸 떨어진 적을 찌르면 증기 돌격으로 피해 1.5배
public class PressureLance extends MeleeWeapon {

	public static final float CHARGE_MULT = 1.5f;

	{
		image = ItemSpriteSheet.PRESSURE_LANCE;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.9f;

		tier = 5;
		RCH = 2;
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
		if (Dungeon.level.distance( attacker.pos, defender.pos ) >= 2){
			damage = Math.round( damage * CHARGE_MULT );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xF0B870, Messages.get( this, "charge" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 5 );
			}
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
