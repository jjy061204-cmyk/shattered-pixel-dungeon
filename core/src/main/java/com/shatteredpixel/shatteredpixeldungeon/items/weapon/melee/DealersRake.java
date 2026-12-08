/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 4성 특수 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//딜러의 갈퀴 (4티어, 뽑기 전용)
//카지노 딜러가 칩을 긁어모으던 긴 갈퀴. 두 칸 앞까지 닿지만 느림.
//들고 있는 동안 쓰러뜨린 적은 행운 칩을 셀 때 두 마리로 침 (LuckyChips.onEnemySlain)
public class DealersRake extends MeleeWeapon {

	{
		image = ItemSpriteSheet.DEALERS_RAKE;
		hitSound = Assets.Sounds.HIT;
		hitSoundPitch = 0.9f;

		tier = 4;
		DLY = 1.5f; //0.67배 속도
		RCH = 2;    //두 칸
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 6.67f * (tier + 1) ) +     //33
				lvl * Math.round( 1.33f * (tier + 1) ); //+7
	}

	@Override
	public int proc( com.shatteredpixel.shatteredpixeldungeon.actors.Char attacker, com.shatteredpixel.shatteredpixeldungeon.actors.Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과 (끌어옴)
		if (masterForged) damage = ParallelGear.onHit( this, attacker, defender, damage );
		return super.proc( attacker, defender, damage );
	}
}
