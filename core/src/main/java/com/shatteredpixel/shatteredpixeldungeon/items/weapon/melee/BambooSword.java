/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 죽도 (1티어): 세 번째로 맞히는 공격마다 머리치기
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class BambooSword extends EastArm {

	public static final int EVERY = 3;

	{
		image = ItemSpriteSheet.BAMBOO_SWORD;
		hitSound = Assets.Sounds.HIT;
		hitSoundPitch = 1.4f;

		tier = 1;
	}

	private int hits = 0;

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //8 base, down from 10
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (++hits >= EVERY){
			hits = 0;
			damage = Math.round( damage * 1.5f );
			ArmsFX.hit( defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 1.4f );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 4 + lvl;
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		Rapier.lungeAbility( hero, target, 1, augment.damageFactor( boost( buffedLvl() ) ), this );
	}

	private static final String HITS = "hits";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( HITS, hits );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		hits = bundle.getInt( HITS );
	}
}
