/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (낡은 도서관)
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

//봉인된 서고 갑옷 (5티어 갑옷, 5성): 맞을 때 20% 공격자 2턴 속박
public class ArchivePlate extends Armor {

	{
		image = ItemSpriteSheet.ARCHIVE_PLATE;
		bones = false;
	}

	public ArchivePlate() {
		super( 5 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (attacker != null && attacker != defender && attacker.isAlive() && Random.Float() < Gacha.luck( this, 0.20f )){
			Buff.prolong( attacker, Roots.class, 2f );
			ThemeFx.say( attacker, 0xB070FF, Messages.get( this, "seal" ) );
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
