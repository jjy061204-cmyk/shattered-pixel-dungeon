/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//하트 퀸 (5티어 홀, 5성 뽑기 전용)
//하트 여왕의 홀. 적에게 준 피해의 15%만큼 체력을 되찾음 (적의 남은 체력을 넘는 몫은 셈하지 않음).
//기본 최대 피해는 조금 낮음 (27 + 강화당 6)
public class QueenOfHearts extends MeleeWeapon {

	public static final float LIFESTEAL = 0.15f;

	{
		image = ItemSpriteSheet.QUEEN_OF_HEARTS;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1.2f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 4.5f * (tier + 1) ) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		int dealt = Math.min( damage, defender.HP + defender.shielding() );
		if (dealt > 0 && attacker.HP < attacker.HT){
			int heal = Math.min( attacker.HT - attacker.HP, Math.max( 1, Math.round( dealt * LIFESTEAL ) ) );
			attacker.HP += heal;
			if (attacker.sprite != null){
				attacker.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				attacker.sprite.emitter().burst( Speck.factory( Speck.HEART ), 2 );
			}
		}
		return damage;
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
