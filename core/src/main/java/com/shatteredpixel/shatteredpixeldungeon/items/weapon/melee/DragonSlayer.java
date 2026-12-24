/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용살검 (5티어, 장검 + 용의 뿔): 강한 적과 용에게 특히 강한 검
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DragonNestMobs;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;

public class DragonSlayer extends Longsword {

	public static final float STRONG = 1.2f, DRAGON = 1.4f;   //12-25: 부가효과가 너무 세다고 하여 모두 절반으로 (1.4·1.8·0.3에서)
	public static final float PIERCE = 0.15f;

	{
		image = ItemSpriteSheet.DRAGON_SLAYER;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.9f;

		tier = 5;
	}

	public static boolean dragon( Char ch ){
		return ch instanceof RedDragon || ch instanceof RedDragon.Part || ch instanceof DragonNestMobs.Wyvern
				|| ch instanceof DragonNestMobs.Whelp || ch instanceof DragonNestMobs.BoneDragon || ch instanceof DragonNestMobs.BoneTail;
	}

	public static boolean strong( Char ch ){
		return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ) || !ch.buffs( ChampionEnemy.class ).isEmpty();
	}

	@Override
	public float armorPierce( Char attacker, Char defender ) {
		return PIERCE;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (!defender.isAlive()) return damage;
		float f = dragon( defender ) ? DRAGON : strong( defender ) ? STRONG : 1f;
		if (f > 1f){
			damage = Math.round( damage * f );
			ArmsFX.slash( ArmsFX.DRAGON, attacker.sprite, defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 1.1f );
		}
		return damage;
	}
}
