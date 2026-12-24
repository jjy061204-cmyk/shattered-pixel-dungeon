/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 참마도 (5티어): 아직 기운이 남은(체력이 절반 이상인) 적에게 강함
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

public class HorseCleaver extends EastArm {

	public static final float BONUS = 1.3f;

	{
		image = ItemSpriteSheet.HORSE_CLEAVER;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.8f;

		tier = 5;
	}

	@Override
	public int max( int lvl ) {
		return  5*(tier) +      //25 base, down from 30
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (defender.HP * 2 >= defender.HT){
			damage = Math.round( damage * BONUS );
			ArmsFX.slash( ArmsFX.AMBER, attacker.sprite, defender.sprite );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 8 + Math.round( 1.5f*lvl );
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		Mace.heavyBlowAbility( hero, target, 1, augment.damageFactor( boost( buffedLvl() ) ), this );
	}
}
