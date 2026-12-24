/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고룡대도 (6티어, 특대검 + 용의 뿔): 옆 칸까지 휩쓸고 세 번째마다 용의 불길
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonFlameBurst;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class GreatDragonBlade extends Greatsword {

	public static final float SIDE = 0.5f;
	public static final int EVERY = 3;

	{
		image = ItemSpriteSheet.GREAT_DRAGON_BLADE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.7f;

		tier = 6;
	}

	private int hits = 0;

	@Override
	public int min( int lvl ) {
		return 8 + lvl;
	}

	@Override
	public int max( int lvl ) {
		return 48 + 8*lvl;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (!defender.isAlive()) return damage;
		ArrayList<Char> struck = Dungeon.level.adjacent( attacker.pos, defender.pos ) ? EastArm.beside( attacker, defender ) : new ArrayList<Char>();
		boolean blaze = ++hits >= EVERY;
		if (blaze || !struck.isEmpty()) ArmsFX.slash( ArmsFX.DRAGON, attacker.sprite, defender.sprite );
		for (Char ch : struck) ch.damage( Math.round( damage * SIDE ), attacker );
		if (blaze){
			hits = 0;
			struck.add( defender );
			for (Char ch : struck){
				DragonFlameBurst.small( ch.pos, 0.05f );
				if (ch.isAlive()) Buff.affect( ch, Burning.class ).reignite( ch );
			}
			Sample.INSTANCE.play( Assets.Sounds.BURNING );
		}
		return damage;
	}

	private static final String HITS = "blaze_hits";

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
