/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 편곤: 쇠고리로 이은 짧은 자편이 방패와 투구를 넘어 때리는 조선 기병의 무기 (4티어)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Daze;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

public class Pyeongon extends EastArm {

	public static final float PIERCE = 0.25f, CHANCE = 0.25f;
	public static final float DAZE = 3f;

	{
		image = ItemSpriteSheet.PYEONGON;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1.1f;

		tier = 4;
	}

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //20 base, down from 25
				lvl*(tier+1);   //scaling unchanged
	}

	private boolean threshing = false;

	//자편이 방패와 투구를 넘어 들어감. 도리깨질은 방어력을 모두 무시
	@Override
	public float armorPierce( Char attacker, Char defender ) {
		return threshing ? 1f : PIERCE;
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (!threshing && Random.Float() < CHANCE){
			Buff.prolong( defender, Daze.class, DAZE );
			ArmsFX.hit( defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.7f, 0.9f );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 5 + Math.round( 1.5f*lvl );
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		sureStrike( hero, target );
	}

	@Override
	protected void onSureHit( Hero hero, Char enemy ) {
		Buff.prolong( enemy, Daze.class, Daze.DURATION );
	}

	@Override
	protected void beforeAbilityUsed( Hero hero, Char target ) {
		super.beforeAbilityUsed( hero, target );
		threshing = true;
	}

	@Override
	protected void afterAbilityUsed( Hero hero ) {
		threshing = false;
		super.afterAbilityUsed( hero );
	}
}
