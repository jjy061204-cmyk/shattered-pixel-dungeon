/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (외계 기술)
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

//반중력 원반 (4티어 투척, 4성, 3개): 맞은 적을 2칸 밀어냄
public class GravityDisc extends MissileWeapon {

	{
		image = ItemSpriteSheet.GRAVITY_DISC;
		hitSound = Assets.Sounds.HIT;
		hitSoundPitch = 1.4f;
		tier = 4;
		baseUses = 12;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 3;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (attacker != null) ThemeFx.knockLater( defender, attacker.pos, 2, this );
		return super.proc( attacker, defender, damage );
	}
}
