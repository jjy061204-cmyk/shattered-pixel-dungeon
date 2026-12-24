/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 당파: 세 갈래 창. 가지로 적의 무기를 걸어 약하게 함 (조선 무기, 3티어)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

public class Dangpa extends EastArm {

	public static final float CHANCE = 0.3f;
	public static final float WEAK = 3f, PIN = 3f, PIN_WEAK = 6f;

	{
		image = ItemSpriteSheet.DANGPA;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.9f;

		tier = 3;
	}

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //16 base, down from 20
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (Random.Float() < CHANCE){
			Buff.prolong( defender, Weakness.class, WEAK );
			ArmsFX.hit( defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.8f, 0.9f );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 4 + lvl;
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		sureStrike( hero, target );
	}

	//가지 사이에 끼워 바닥에 눌러 둠
	@Override
	protected void onSureHit( Hero hero, Char enemy ) {
		Buff.prolong( enemy, Roots.class, PIN );
		Buff.prolong( enemy, Weakness.class, PIN_WEAK );
	}
}
