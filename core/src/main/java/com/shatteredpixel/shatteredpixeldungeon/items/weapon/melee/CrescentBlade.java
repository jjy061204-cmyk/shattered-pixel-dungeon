/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 언월도 (4티어): 초승달 날이 대상 옆의 두 칸까지 벰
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
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

import java.util.ArrayList;

public class CrescentBlade extends EastArm {

	public static final float SIDE = 0.5f;

	{
		image = ItemSpriteSheet.CRESCENT_BLADE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.9f;

		tier = 4;
	}

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //20 base, down from 25
				lvl*(tier+1);   //scaling unchanged
	}

	private boolean spinning = false;

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (spinning || !Dungeon.level.adjacent( attacker.pos, defender.pos )) return damage;
		ArrayList<Char> sides = beside( attacker, defender );
		if (!sides.isEmpty()) ArmsFX.slash( ArmsFX.STEEL, attacker.sprite, defender.sprite );
		for (Char ch : sides) ch.damage( Math.round( damage * SIDE ), attacker );
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 3 + lvl;
	}

	@Override
	public String targetingPrompt() {
		return null;    //맞닿은 적 모두라 대상을 고르지 않음
	}

	//회전 베기: 도는 동안에는 옆 칸 베기가 겹치지 않음
	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		sweepAround( hero, augment.damageFactor( boost( buffedLvl() ) ), 0, ArmsFX.SPIN );
	}

	@Override
	protected void beforeAbilityUsed( Hero hero, Char target ) {
		super.beforeAbilityUsed( hero, target );
		spinning = true;
	}

	@Override
	protected void afterAbilityUsed( Hero hero ) {
		spinning = false;
		super.afterAbilityUsed( hero );
	}
}
