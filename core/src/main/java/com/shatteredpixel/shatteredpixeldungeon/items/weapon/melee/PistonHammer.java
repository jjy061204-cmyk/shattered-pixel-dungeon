/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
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

//증기 피스톤 망치 (4티어 망치, 4성 뽑기 전용 · 스팀펑크)
//칠 때마다 압력이 오름. 세 번째 공격마다 증기를 뿜어 피해 1.5배 + 적을 2칸 밀어냄
public class PistonHammer extends MeleeWeapon {

	public static final int PRESSURE = 3;

	{
		image = ItemSpriteSheet.PISTON_HAMMER;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1f;

		tier = 4;
		bones = false;
	}

	private int pressure = 0;

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		pressure++;
		if (pressure >= PRESSURE){
			pressure = 0;
			damage = Math.round( damage * 1.5f );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xF0B870, Messages.get( this, "vent" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 8 );
			}
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.4f );
			final Char target = defender;
			final Char user = attacker;
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act() {
					Actor.remove( this );
					if (target.isAlive()){
						Ballistica knock = new Ballistica( target.pos, Ballistica.beyond( user.pos, target.pos ), Ballistica.MAGIC_BOLT );
						if (knock.dist > 0) WandOfBlastWave.throwChar( target, knock, 2, false, true, PistonHammer.this );
					}
					return true;
				}
			} );
		}
		updateQuickslot();
		return super.proc( attacker, defender, damage );
	}

	@Override
	public String status() {
		if (isEquipped( Dungeon.hero ) && pressure > 0){
			return pressure + "/" + PRESSURE;
		}
		return super.status();
	}

	private static final String KEY = "piston_pressure";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( KEY, pressure );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		pressure = bundle.getInt( KEY );
	}
}
