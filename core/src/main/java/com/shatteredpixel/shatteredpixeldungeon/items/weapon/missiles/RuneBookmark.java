/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (낡은 도서관)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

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

//룬 책갈피 (5티어 투척, 5성, 2개): 25% 룬 폭발 — 둘레 적에게 피해 절반
public class RuneBookmark extends MissileWeapon {

	{
		image = ItemSpriteSheet.RUNE_BOOKMARK;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1.3f;
		tier = 5;
		baseUses = 12;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 2;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (Random.Float() < Gacha.luck( this, 0.25f )){
			ThemeFx.blast( attacker, defender.pos, 1, Math.round( damage * 0.5f ), this, defender );
			ThemeFx.say( defender, 0xB070FF, Messages.get( this, "rune" ) );
		}
		return super.proc( attacker, defender, damage );
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
