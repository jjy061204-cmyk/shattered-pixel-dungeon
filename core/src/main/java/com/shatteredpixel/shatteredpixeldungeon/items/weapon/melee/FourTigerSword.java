/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 사인검: 범의 해·달·날·시에 벼려 삿된 것을 물리치는 왕실의 검 (조선 무기, 5티어)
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
import com.shatteredpixel.shatteredpixeldungeon.items.BladeOil;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class FourTigerSword extends EastArm {

	public static final int EVERY = 4;      //범의 해·달·날·시
	public static final float BONUS = 1.5f, WARD = 2f;

	{
		image = ItemSpriteSheet.FOUR_TIGER_SWORD;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.9f;

		tier = 5;
	}

	private int hits = 0;

	@Override
	public int max( int lvl ) {
		return  5*(tier) +      //25 base, down from 30
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (++hits >= EVERY){
			hits = 0;
			boolean evil = Char.hasProp( defender, Char.Property.UNDEAD ) || Char.hasProp( defender, Char.Property.DEMONIC );
			damage = Math.round( damage * (evil ? WARD : BONUS) );
			BladeOil.washOne( attacker );
			ArmsFX.slash( ArmsFX.TIGER, attacker.sprite, defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 0.8f );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 3 + lvl;
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		sureStrike( hero, target );
	}

	//네 범의 기운을 한꺼번에 깨움: 이번 공격이 네 번째 공격이 됨
	@Override
	protected void beforeAbilityUsed( Hero hero, Char target ) {
		super.beforeAbilityUsed( hero, target );
		hits = EVERY - 1;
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
