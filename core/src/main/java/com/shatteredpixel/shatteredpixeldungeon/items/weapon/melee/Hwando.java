/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 환도 (2티어): 칼집에서 뽑으며 베는 첫 일격(발도)이 강함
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;

public class Hwando extends EastArm {

	public static final float DRAW = 1.5f;
	public static final float REST = 3f;     //이만큼 맞히지 않으면 칼이 칼집으로 돌아감

	{
		image = ItemSpriteSheet.HWANDO;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.2f;

		tier = 2;
	}

	@Override
	public int max( int lvl ) {
		return  4*(tier+1) +    //12 base, down from 15
				lvl*(tier+1);   //scaling unchanged
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (attacker.buff( Drawn.class ) == null){
			damage = Math.round( damage * DRAW );
			ArmsFX.slash( ArmsFX.STEEL, attacker.sprite, defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.5f );
		}
		Buff.prolong( attacker, Drawn.class, REST );
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 5 + Math.round( 1.5f*lvl );
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		Rapier.lungeAbility( hero, target, 1, augment.damageFactor( boost( buffedLvl() ) ), this );
	}

	//칼이 뽑혀 있는 동안 (아이콘 없음)
	public static class Drawn extends FlavourBuff {}
}
