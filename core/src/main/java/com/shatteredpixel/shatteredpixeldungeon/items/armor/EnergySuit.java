/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (외계 기술)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ThemeFx;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//에너지 장갑복 (4티어 갑옷, 4성): 맞을 때 25% 에너지 차폐 — 피해 3+강화 줄임
public class EnergySuit extends Armor {

	{
		image = ItemSpriteSheet.ENERGY_SUIT;
		bones = false;
	}

	public EnergySuit() {
		super( 4 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (damage > 0 && Random.Float() < 0.25f){
			damage = Math.max( 0, damage - (3 + buffedLvl()) );
			ThemeFx.say( defender, 0x60F0FF, Messages.get( this, "shield" ) );
		}
		return damage;
	}
}
