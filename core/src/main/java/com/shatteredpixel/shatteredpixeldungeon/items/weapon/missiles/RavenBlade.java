/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (폭풍의 성 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//까마귀 투척검 (4티어 투척 무기, 4성 뽑기 전용 · 폭풍의 성)
//까마귀 깃을 단 검은 쇠 투척검. 3자루가 한 벌, 잘 닳지 않음. 맞히면 30% 확률로 출혈
public class RavenBlade extends MissileWeapon {

	public static final float BLEED_CHANCE = 0.30f;

	{
		image = ItemSpriteSheet.RAVEN_BLADE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.15f;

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
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (damage > 0 && Random.Float() < BLEED_CHANCE){
			Buff.affect( defender, Bleeding.class ).set( Math.max( 1, Math.round( damage * 0.4f ) ) );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xC0304A, Messages.get( this, "bleed" ) );
			}
		}
		return super.proc( attacker, defender, damage );
	}
}
