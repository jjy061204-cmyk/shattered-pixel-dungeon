/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 5성)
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
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//피스톤 건틀릿 (5티어 장갑, 매우 빠름, 5성 뽑기 전용 · 스팀펑크)
//주먹 뒤의 피스톤이 튀어나감. 칠 때마다 20% 확률로 적을 2칸 날려 보냄(벽에 부딪히면 더 아픔)
public class PistonGauntlet extends MeleeWeapon {

	public static final float PUNCH_CHANCE = 0.20f;

	{
		image = ItemSpriteSheet.PISTON_GAUNTLET;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1.2f;

		tier = 5;
		DLY = 0.5f;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 2.5f * (tier + 1) ) + lvl * Math.round( 0.5f * (tier + 1) );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (Random.Float() < Gacha.luck( this, PUNCH_CHANCE )){
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xF0B870, Messages.get( this, "punch" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 6 );
			}
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.5f, 1.6f );
			final Char target = defender;
			final Char user = attacker;
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act() {
					Actor.remove( this );
					if (target.isAlive()){
						Ballistica knock = new Ballistica( target.pos, Ballistica.beyond( user.pos, target.pos ), Ballistica.MAGIC_BOLT );
						if (knock.dist > 0) WandOfBlastWave.throwChar( target, knock, 2, false, true, PistonGauntlet.this );
					}
					return true;
				}
			} );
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
