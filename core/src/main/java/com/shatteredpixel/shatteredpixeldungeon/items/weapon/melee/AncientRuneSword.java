/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고대 룬 대검 (5티어, 룬 검 + 골렘의 심장): 네 번째로 맞히는 공격마다 룬 파동
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class AncientRuneSword extends RunicBlade {

	public static final int EVERY = 4;

	{
		image = ItemSpriteSheet.ANCIENT_RUNE_SWORD;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.8f;

		tier = 5;   //룬 검의 셈 그대로: 25 + 강화당 7
	}

	private int hits = 0;

	public static int shield( int lvl ){
		return 6 + 2*Math.max( 0, lvl );
	}

	@Override
	public String statsInfo() {
		return Messages.get( this, "stats_desc", shield( levelKnown ? buffedLvl() : 0 ) );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (!defender.isAlive() || ++hits < EVERY) return damage;
		hits = 0;
		damage = Math.round( damage * 1.5f );
		ArmsFX.ring( ArmsFX.RUNE, defender.sprite );
		Sample.INSTANCE.play( Assets.Sounds.ZAP, 0.8f, 0.8f );
		for (Char ch : EastArm.around( attacker, defender.pos )) ch.damage( Math.round( damage * 0.5f ), attacker );
		Buff.affect( attacker, Barrier.class ).setShield( shield( buffedLvl() ) );
		return damage;
	}

	private static final String HITS = "rune_hits";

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
