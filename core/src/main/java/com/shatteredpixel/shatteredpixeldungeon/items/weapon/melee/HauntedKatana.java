/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 귀신들린 장도 (5티어, 도 + 저주받은 쇳조각): 넷에 한 번 칼에 깃든 귀신이 따라 벰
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

public class HauntedKatana extends Katana {

	public static final float CHANCE = 0.25f;
	public static final float HEX = 5f;

	{
		image = ItemSpriteSheet.HAUNTED_KATANA;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1f;

		tier = 5;   //도의 셈 그대로: 24 + 강화당 6
	}

	@Override
	public int defenseFactor( Char owner ) {
		return 5;	//5 extra defence
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (!defender.isAlive() || Random.Float() >= CHANCE) return damage;
		ArmsFX.slash( ArmsFX.GHOST, attacker.sprite, defender.sprite );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.6f, 1.5f );
		Buff.prolong( defender, Hex.class, HEX );
		//귀신의 칼은 갑옷을 지나침 (방어력을 빼지 않은 피해의 절반)
		defender.damage( Math.max( 1, Math.round( damageRoll( attacker ) * 0.5f ) ), attacker );
		return damage;
	}
}
