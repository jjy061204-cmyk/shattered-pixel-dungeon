/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 풍화륜 (3티어): 둘에 한 번 다른 손의 륜이 뒤따라 한 번 더 벰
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
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

public class WindFireWheels extends EastArm {

	public static final float CHANCE = 0.5f;

	{
		image = ItemSpriteSheet.WIND_FIRE_WHEELS;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.4f;

		tier = 3;
	}

	@Override
	public int max( int lvl ) {
		return  5*(tier) +      //15 base, down from 20
				lvl*(tier);     //+3 per level, down from +4
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (damage > 0 && Random.Float() < CHANCE){
			damage += Math.max( 1, Math.round( damage * 0.5f ) );
			ArmsFX.slash( ArmsFX.STEEL, attacker.sprite, defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.7f );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 6 + lvl;
	}

	@Override
	protected void duelistAbility( Hero hero, Integer target ) {
		Sai.comboStrikeAbility( hero, target, 0, augment.damageFactor( boost( buffedLvl() ) ), this );
	}

	@Override
	public String abilityInfo() {
		return Messages.get( this, levelKnown ? "ability_desc" : "typical_ability_desc", augment.damageFactor( boost( levelKnown ? buffedLvl() : 0 ) ) );
	}

	@Override
	public String upgradeAbilityStat( int level ){
		return "+" + augment.damageFactor( boost( level ) );
	}
}
