/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 방천화극 (5티어): 2칸까지 닿고, 떨어진 적을 찌를 때 방어력의 절반을 꿰뚫음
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

public class SkyHalberd extends EastArm {

	public static final float PIERCE = 0.5f;

	{
		image = ItemSpriteSheet.SKY_HALBERD;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.8f;

		tier = 5;
		RCH = 2;    //extra reach
	}

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //24 base, down from 30
				lvl*(tier);     //+5 per level, down from +6
	}

	@Override
	public float armorPierce( Char attacker, Char defender ) {
		return Dungeon.level.adjacent( attacker.pos, defender.pos ) ? 0f : PIERCE;
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (!Dungeon.level.adjacent( attacker.pos, defender.pos )) ArmsFX.thrust( attacker.sprite, defender.sprite );
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 9 + 2*lvl;
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		Spear.spikeAbility( hero, target, 1, augment.damageFactor( boost( buffedLvl() ) ), this );
	}
}
