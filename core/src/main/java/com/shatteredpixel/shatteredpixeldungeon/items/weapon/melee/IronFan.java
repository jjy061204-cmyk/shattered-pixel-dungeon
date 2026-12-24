/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 철선 (2티어): 막기 0-2, 넷에 한 번 적을 한 칸 밀어냄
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
import com.watabou.utils.Random;

public class IronFan extends EastArm {

	public static final float CHANCE = 0.25f;

	{
		image = ItemSpriteSheet.IRON_FAN;
		hitSound = Assets.Sounds.HIT;
		hitSoundPitch = 1.2f;

		tier = 2;
	}

	@Override
	public int max( int lvl ) {
		return  10 +            //10 base, down from 15
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int defenseFactor( Char owner ) {
		return 2;	//2 extra defence
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (Random.Float() < CHANCE){
			ArmsFX.slash( ArmsFX.WIND, attacker.sprite, defender.sprite );
			push( attacker, defender, 1 );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 0;
	}

	@Override
	public String targetingPrompt() {
		return null;    //맞닿은 적 모두라 대상을 고르지 않음
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		sweepAround( hero, 0, 3, ArmsFX.WIND_RING );
	}
}
